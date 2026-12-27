"""The working state of a job: `<job>/work.json`, the changes that wait for a render and what they are applied to.

  {"base": {"plan": "job:<name>" | "frozen:<name>" | null, "records": {"render": "<record id>"}},
   "pending": [change, ...]}

- `base.plan` is the plan the plan changes are applied to. While it is null the job's own plan is taken, as the strip's
  next step does: a plan saved after the last render, else the last render's, else (a director job) the newest frozen
  plan of its pair.
- `base.records` names the record a stage's settings start from, once he went on from an older clip; a stage without a
  row starts from its last run, else from the registry's defaults.
- `pending` holds one change per target and key (jobs/changes.py), applied in order. A change that replaces an earlier
  one stands at the end, and a change of a whole list or plan drops the ones under it. Adding an element to a list or
  removing one is kept as a change of the whole list, since the numbers of the elements after it move.

A job without the file behaves as it did before 2026-12-27. The file is written whole through `work.json.part`; a
read-change-write holds a lock on the job's folder, so two requests, or two servers, never lose one another's change.

A run takes its stage's changes with it (`run_started`): they are in its record then, under `took`. A run that ends
without its result gives them back (`run_ended`), and a stage's settings start from its last run that ended well, so a
value that broke a draft is a change he can still take back. Two runs are looks and take
nothing: a run of some steps alone (`cut_plan`), since the whole clip does not hold the changes yet, and a preview the
page started after a changed setting (`preview: true` in its record, server/routes_preview.py), so the changes can
still be taken back one by one. No stage's settings start from such a run, but for a preview he went on from. A preview
he keeps is a take from then on, as if he had asked for that draft (`made_take`).
"""

from __future__ import annotations

import contextlib
import copy
import fcntl
import os
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, read_json, write_json
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.changes import (
    Coerce,
    Problem,
    added,
    address,
    applied,
    as_list_change,
    bad,
    concept_of,
    id_of,
    index_of,
    key_problem,
    knob_of,
    knob_value,
    plan_problems,
    pointer,
    read_change,
    same,
    set_default,
    set_parts,
    set_value,
    shown,
    tokens,
    value_at,
    whole,
)
from reveal_studio.jobs.plans import VALIDATORS, resolve_plan, save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import director_plans_of, prep_dir
from reveal_studio.jobs.takes import clip_of, looks
from reveal_studio.registry.flows import flow_def
from reveal_studio.registry.hints_start import say
from reveal_studio.registry.recipes import BY_ID, start_of
from reveal_studio.registry.rulings import knob_hits, plan_hits
from reveal_studio.registry.signals import signals_for

FILE = "work.json"
CARDS = "proposals.json"
"""jobs/proposals.py FILE, whose rows hold the title of each card he applied."""
PLAN_FLOWS = frozenset(VALIDATORS)
"""The flows whose render reads a plan: the loop, the director and the sequence, whose plan is its list of items."""
AUTHOR_OF = {"owner": "owner", "marks": "owner", "director": "director", "recipe": "generator", "rule": "generator"}
"""A saved plan's author by who wrote its changes; the marks are his. Changes of more than one author make a plan of the
owner's: he put them together."""


GAVE_BACK = ("failed", "refused", "lost", "cancelled")
"""The ends of a run that leave no result."""


# ------------------------------------------------------------------ the file


@contextlib.contextmanager
def locked(folder: Path) -> Iterator[None]:
    """One at a time for whoever changes a file of this folder, between threads and between servers. The lock is the
    folder's own, so no lock file is left in a job; it never holds twice in one thread."""
    fd = os.open(folder, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        os.close(fd)  # which drops the lock


def write_whole(p: Path, obj: Json) -> None:
    """A file of the working state, written as every record is (fs.py write_json)."""
    write_json(p, obj)


def read_work(d: Path) -> Json:
    w = read_json(d / FILE)
    w = w if isinstance(w, dict) else {}
    base = w.get("base") or {}
    return {
        "base": {"plan": base.get("plan"), "records": dict(base.get("records") or {})},
        "pending": list(w.get("pending") or []),
    }


def free_name(base: str, taken: set[str], limit: int = 60) -> str:
    """`base`, else base_2, base_3 (js/next.js freeName), inside a name's 60 characters."""
    name, k = base[:limit], 1
    while name in taken:
        k += 1
        name = f"{base[: limit - len(str(k)) - 1]}_{k}"
    return name


def next_plan_name(name: str, taken: set[str]) -> str:
    """The name of a plan's next copy: angel_a2, angel_a2_v2, angel_a2_v3 (js/plan.js nextPlan)."""
    m = re.fullmatch(r"(.*?)_v(\d+)", name)
    base, k = (m.group(1), int(m.group(2))) if m else (name, 1)
    while True:
        k += 1
        new = f"{base[: 58 - len(str(k))]}_v{k}"
        if new not in taken:
            return new


def plan_names(d: Path) -> set[str]:
    return {p.stem for p in (d / "plans").glob("*.json")}


# ------------------------------------------------------------------ the state: a base and what is applied to it


class Working:
    """A job's working state as read from disk once. Every method takes the list of pending changes, so a check can ask
    what the state would be with another list. `fresh` leaves the last runs out: the base is the registry's defaults."""

    def __init__(self, settings: Settings, d: Path, job: Json, fresh: bool = False) -> None:
        self.settings, self.d, self.job = settings, d, job
        self.flow = str(job["flow"])
        self.stages: dict[str, Json] = {s["name"]: s for s in flow_def(self.flow)["stages"]}
        work = read_work(d)
        self.base: Json = work["base"]
        self.pending: list[Json] = work["pending"]
        self.runs: list[Json] = [r for r in records(d) if not r.get("part")]
        self.recs: list[Json] = [r for r in self.runs if not r.get("preview")]
        self.fresh = fresh

    # ---- the base

    def record_of(self, stage: str) -> Json | None:
        """The record a stage's settings start from: the one he went on from, else its last run that ended well or
        still goes on. A run that failed gave its changes back (`run_ended`)."""
        mine = [r for r in self.recs if r["stage"] == stage and r["state"] not in GAVE_BACK]
        named = self.base["records"].get(stage)
        kept = next((r for r in self.runs if r["id"] == named and r["stage"] == stage), None)
        return kept or (mine[-1] if mine else None)

    def _saved_after(self, started: str) -> str | None:
        """The newest plan saved in the job after that time."""
        rows = []
        for p in (self.d / "plans").glob("*.json"):
            prov = (read_json(p) or {}).get("provenance") or {}
            if not prov.get("part"):
                rows.append((str(prov.get("at") or ""), p.stem))
        at, name = max(rows, default=("", ""))
        return f"job:{name}" if name and at >= started else None

    def _own_plan(self) -> str | None:
        """The plan of a job whose work.json names none."""
        last = self.record_of("render")
        ref = ((last or {}).get("knobs") or {}).get("plan")
        found = self._saved_after(str((last or {}).get("started") or "")) or ref or self._saved_after("")
        if found or self.flow != "director":
            return found
        rounds = [(int(m.group(1)) if (m := re.search(r"_r(\d+)$", p.stem)) else 8, p.stem) for p, _ in self._frozen()]
        return f"frozen:{max(rounds)[1]}" if rounds else None

    def _frozen(self) -> list[tuple[Path, Json]]:
        return director_plans_of(self.settings, str(self.job.get("pair")))

    def plan_ref(self, pending: list[Json]) -> str | None:
        """The base plan: the one a pending change of the render's plan names, else the base's, else the job's own."""
        if self.flow not in PLAN_FLOWS:
            return None
        named = [p["to"] for p in pending if address(p) == ("knob", "render", "plan")]
        return named[-1] if named else self.base["plan"] or self._own_plan()

    def base_plan(self, ref: str | None) -> Json | None:
        """The plan `ref` names, without its provenance; None when there is none."""
        if not ref:
            return None
        try:
            plan = read_json(resolve_plan(self.settings, self.d, ref, self.flow))
        except StudioError:
            return None
        return {k: v for k, v in plan.items() if k != "provenance"} if isinstance(plan, dict) else None

    # ---- the base with a list of changes applied

    def plan(self, pending: list[Json]) -> Json | None:
        plan = self.base_plan(self.plan_ref(pending))
        for p in pending:
            if p["target"] == "plan":
                plan = applied(plan, tokens(p["path"]), p["to"])
        return plan

    def knobs(self, pending: list[Json]) -> dict[str, Json]:
        """Every stage's settings. A run's name is never carried over, since a finished render keeps its own. The
        director's resolve shows what its render will do, so the two share the concept and the `--set` table."""
        out: dict[str, Json] = {}
        for name, stage in self.stages.items():
            if not stage["knobs"]:
                continue
            vals = {k["key"]: copy.deepcopy(k["default"]) for k in stage["knobs"]}
            last = None if self.fresh else self.record_of(name)
            held = (last or {}).get("knobs") or {}
            vals |= {k: copy.deepcopy(v) for k, v in held.items() if k in vals and k != "name"}
            if self.flow in PLAN_FLOWS and "plan" in vals:
                vals["plan"] = self.plan_ref(pending) or ""
            vals |= {p["key"]: p["to"] for p in pending if p["target"] == "knob" and p["stage"] == name}
            out[name] = vals
        if self.flow == "director":
            table = self.set_table(pending, out["render"])
            out["render"]["set"] = table
            out["resolve"]["set"] = copy.deepcopy(table)
            if not any(address(p) == ("knob", "resolve", "concept") for p in pending):
                out["resolve"]["concept"] = out["render"]["concept"]
        return out

    def set_table(self, pending: list[Json], render: Json) -> Json:
        """The director's `--set` table: the last render's while it is of this plan and concept, with the changes. An
        index lands in the whole list, which is what the renderer takes."""
        last: Json = {"concept": "", **((self.record_of("render") or {}).get("knobs") or {})}
        mine = not self.fresh and (last.get("plan"), last["concept"]) == (render["plan"], render["concept"])
        table: Json = copy.deepcopy(last.get("set") or {}) if mine else {}
        for p in pending:
            if p["target"] != "set":
                continue
            key, i = set_parts(p["key"])
            if i is not None:
                table[key] = applied(self.set_present(pending, render, table, key), [str(i)], p["to"])
            elif p["to"] is None:
                table.pop(key, None)
            else:
                table[key] = copy.deepcopy(p["to"])
        return table

    def concept(self, pending: list[Json], render: Json) -> Json:
        plan = self.plan(pending)
        if plan is None:
            raise StudioError("this job has no director plan yet", 409)
        return concept_of(plan, render["concept"])

    def set_present(self, pending: list[Json], render: Json, table: Json, key: str) -> Any:
        """A `--set` key's value now: the table's, else the plan's own, else the code's default."""
        return table[key] if key in table else set_default(self.concept(pending, render), key)

    def stills(self) -> int:
        """How many stills the job's loop has: the prep's, else the ones it was made from."""
        prep = read_json(prep_dir(self.settings, self.job) / "prep.json") or {}
        return len(prep.get("frames") or self.job.get("inputs") or [])

    def present(self, pending: list[Json], change: Json) -> Any:
        """What a change's `from` is compared with: the value now, null for a plan key that is absent."""
        if change["target"] == "plan":
            return value_at(self.plan(pending), tokens(change["path"]))[1]
        knobs = self.knobs(pending)
        if change["target"] == "knob":
            return knobs[change["stage"]][change["key"]]
        key, i = set_parts(change["key"])
        value = self.set_present(pending, knobs["render"], knobs["render"]["set"], key)
        if i is None:
            return value
        if not isinstance(value, list) or i >= len(value):
            raise bad(f"{change['key']} names no value of a list: {key} is {shown(value)}")
        return value[i]


# ------------------------------------------------------------------ the effective state and its view


def effective(settings: Settings, d: Path, job: Json, fresh: bool = False) -> Json:
    """{base, plan, knobs, set}: the base with the pending changes applied. Reads only. `plan` is None for a flow
    without plans and for a job that has none yet; `set` is the director's table, {} for every other flow."""
    w = Working(settings, d, job, fresh)
    knobs = w.knobs(w.pending)
    return {
        "base": {**w.base, "plan": w.plan_ref(w.pending)},
        "plan": w.plan(w.pending),
        "knobs": knobs,
        "set": copy.deepcopy((knobs.get("render") or {}).get("set") or {}),
    }


def warnings_of(state: Json) -> list[Json]:
    """The ruled-out values the effective state holds, its settings' and its plan's (registry/rulings.py): they warn and
    never refuse. A ruling that holds under a condition only warns when the run starts (jobs/plans.py run_warnings)."""
    hits = [h for stage, knobs in state["knobs"].items() for h in knob_hits(stage, knobs)]
    if state["plan"] is not None:
        hits += plan_hits(state["plan"])
    return [dict(h) for h in hits]


def _last_runs(d: Path) -> dict[str, Json]:
    return {r["stage"]: r for r in records(d) if not r.get("part") and not r.get("preview")}


def _came_back(change: Json, last: dict[str, Json]) -> Json:
    """{failed: {record, state, reason}} for a change that the stage's last run took and gave back."""
    r = last.get(change.get("stage") or "render") or {}
    if r.get("state") not in GAVE_BACK:
        return {}
    same_one = any(address(c) == address(change) and same(c["to"], change["to"]) for c in _took(r))
    return {"failed": {"record": r["id"], "state": r["state"], "reason": r.get("reason")}} if same_one else {}


def _card(change: Json, cards: dict[str, Json]) -> Json:
    row = cards.get(str(change.get("proposal"))) or {}
    title = row.get("title") or (row.get("proposal") or {}).get("title")
    return {"card": title} if title else {}


def _took(rec: Json) -> list[Json]:
    return list((rec.get("took") or {}).get("changes") or [])


def work_view(settings: Settings, d: Path, job: Json) -> Json:
    """GET /api/jobs/<id>/work: {base, pending, effective: {plan, knobs, set}, warnings}. A pending row carries its
    `id`, which `discard` takes, `failed` when the last run took it and ended without a result, and `card`, the title of
    the proposal it came from."""
    state = effective(settings, d, job)
    rows, last = read_work(d)["pending"], _last_runs(d) if (d / FILE).exists() else {}
    held = read_json(d / CARDS) if any(p.get("proposal") for p in rows) else None
    cards: dict[str, Json] = (held if isinstance(held, dict) else {}).get("rows") or {}
    return {
        "base": state["base"],
        "pending": [{"id": id_of(p), **p, **_came_back(p, last), **_card(p, cards)} for p in rows],
        "effective": {k: state[k] for k in ("plan", "knobs", "set")},
        "warnings": warnings_of(state),
    }


def work_brief(settings: Settings, d: Path, job: Json) -> Json:
    """The job view's `work`: how many changes wait, and the base. `looks` names the clips that are only looks, the
    previews and the parts he did not keep (jobs/takes.py), as `draft:<name>`, `on` the clip he went on from
    (`base_on`), and `from` the clip the render's settings start from, which is that one or the newest take; each is
    absent without one."""
    w = Working(settings, d, job)
    out: Json = {"pending": len(w.pending), "base": {**w.base, "plan": w.plan_ref(w.pending)}}
    aside = looks(settings, d)
    if aside:
        out["looks"] = [f"{kind}:{name}" for kind, name in aside]
    on = next((r for r in w.runs if r["id"] == w.base["records"].get("render")), None)
    for key, rec in (("on", on), ("from", w.record_of("render"))):
        if rec and rec.get("out_final"):
            out[key] = ":".join(clip_of(rec))
    return out


# ------------------------------------------------------------------ adding changes


def _place(w: Working, pending: list[Json], change: Json, coerce: Coerce, force: bool) -> list[Json]:
    """The pending list with one more change, or the reason it is refused."""
    target = change["target"]
    if target == "technique":  # checked here, applied by `switch`: it is never a pending change
        from reveal_studio.jobs.siblings import check  # it imports jobs/marks.py, which imports this module

        check(w.job, change["to"])
        return pending
    if target == "knob":
        _knob_target(w, change)
    elif target == "set" and (w.flow != "director" or change["stage"] != "render"):
        raise bad("the target `set` is a key of the director's render")
    elif target == "plan":
        _plan_target(w, pending, change)
    present = w.present(pending, change)
    if not force and not same(change["from"], present):
        raise StudioError(
            f"{id_of(change).split(':', 1)[1]} is {shown(present)} now, not {shown(change['from'])}",
            409,
            {"present": present},
        )
    if target == "knob":
        stage = w.stages[change["stage"]]
        held = w.knobs(pending)[change["stage"]]
        change = {**change, "to": knob_value(stage, change["key"], change["to"], held, coerce)}
        if address(change) == ("knob", "render", "plan"):
            pending = _other_plan(w, pending, change, force)
    elif target == "set":
        _set_target(w, pending, change)
    else:
        toks, plan = tokens(change["path"]), w.plan(pending)
        toks, to = as_list_change(plan, toks, change["to"])
        applied(plan, toks, to)  # refuses a place the plan does not hold
        change = {**change, "path": pointer(toks), "to": to}
    at = address(change)
    rest = [p for p in pending if address(p)[: len(at)] != at]
    change = {**change, "from": w.present(rest, change)}
    # back at the base's own value: nothing waits any more
    return rest if same(w.present([*rest, change], change), change["from"]) else [*rest, change]


def _knob_target(w: Working, change: Json) -> None:
    stage = w.stages.get(change["stage"])
    if stage is None:
        raise bad(f"the {w.flow} flow has no stage {change['stage']!r}; its stages are {list(w.stages)}")
    if knob_of(stage, change["key"])["type"] == "object":
        raise bad(f"{change['key']} is changed key by key, with the target `set`")


def _plan_target(w: Working, pending: list[Json], change: Json) -> None:
    if w.flow not in PLAN_FLOWS:
        raise bad(f"a {w.flow} job has no plan to change")
    toks, plan = tokens(change["path"]), w.plan(pending)
    if plan is None and toks:
        raise StudioError("this job has no plan yet: make a first plan, then change it", 409)
    if not toks and not isinstance(change["to"], dict):
        raise bad("a whole plan is a JSON object; it can be replaced, not removed")
    there, parent = value_at(plan, toks[:-1])
    odd = isinstance(parent, list) and toks[-1] != "-" and index_of(toks[-1]) is None
    if toks and (odd or (not there and toks[:-1] != ["effects"])):
        raise bad(f"the plan holds nothing at {change['path']}")
    why = key_problem(plan, toks) if w.flow == "loop" and change["to"] is not None else None
    if why:
        raise bad(f"{why} ({change['path']})")


def _other_plan(w: Working, pending: list[Json], change: Json, force: bool) -> list[Json]:
    """The pending list for another base plan: the changes of the old plan and its `--set` keys mean nothing there."""
    resolve_plan(w.settings, w.d, change["to"], w.flow)
    tied = [p for p in pending if p["target"] in ("plan", "set")]
    if tied and not force:
        raise StudioError(f"{len(tied)} pending changes belong to the plan of now: render or discard them first", 409)
    return [p for p in pending if p not in tied]


def _set_target(w: Working, pending: list[Json], change: Json) -> None:
    render = w.knobs(pending)["render"]
    concept = w.concept(pending, render)
    key, i = set_parts(change["key"])
    if i is not None:
        if change["to"] is None:
            raise bad(f"{change['key']} is one value of a list: put the whole {key} back with a change of {key}")
        set_value(concept, key, applied(w.set_present(pending, render, render["set"], key), [str(i)], change["to"]))
    elif change["to"] is not None:
        set_value(concept, key, change["to"])


def _plan_faults(w: Working, pending: list[Json]) -> list[Problem]:
    """What is wrong with the effective plan of this pending list."""
    plan = w.plan(pending)
    if plan is None:
        return []
    if w.flow == "loop":
        return plan_problems(plan, w.stills())
    if w.flow == "sequence":
        from reveal_studio.jobs.sequence import plan_faults  # it imports this module

        return plan_faults(w.d, w.job, plan)
    try:
        VALIDATORS[w.flow](plan)
    except StudioError as e:
        return [("", str(e))]
    if plan["pair"] != w.job.get("pair"):
        return [("/pair", f"the plan's pair is {plan['pair']}, and this job's is {w.job.get('pair')}")]
    return []


def _culprit(changes: list[Json], ptr: str) -> int:
    """Which of the changes a fault at `ptr` came with: the last that shares its place, else the last plan change."""
    at = [i for i, c in enumerate(changes) if c["target"] == "plan"]
    near = [
        i
        for i in at
        if (ptr + "/").startswith(changes[i]["path"] + "/") or (changes[i]["path"] + "/").startswith(ptr + "/")
    ]
    return (near or at or [0])[-1]


def _checked(w: Working, body: Json, coerce: Coerce) -> tuple[list[Json], list[Json]]:
    """The new pending list and the refusals, one per change that cannot be taken: {index, key, reason, code}. The
    changes of one body are placed one after another, and the plan they end in is checked once, whole."""
    raw = body.get("changes")
    if not isinstance(raw, list) or not raw:
        raise bad("the body names one change or more under `changes`")
    by, proposal, force = body.get("by") or "owner", body.get("proposal"), body.get("force") is True
    pending, read, refused = w.pending, [], []
    for i, r in enumerate(raw):
        change: Json | None = None
        try:
            change = read_change(r, by, proposal)
            pending = _place(w, pending, change, coerce, force)
        except StudioError as e:
            name = id_of(change) if change and change["target"] != "technique" else None
            refused.append({"index": i, "key": name, "reason": str(e), "code": e.code, **e.extra})
            change = None
        read.append(change or {"target": None})
    if not refused:
        for ptr, text in added(_plan_faults(w, w.pending), _plan_faults(w, pending)):
            i = _culprit(read, ptr)
            refused.append({"index": i, "key": id_of(read[i]), "reason": f"{text} ({ptr or '/'})", "code": 400})
    if not refused:
        try:  # a plan without the transform that a pending `--set` key names
            w.knobs(pending)
        except StudioError as e:
            refused.append({"index": len(read) - 1, "key": id_of(read[-1]), "reason": str(e), "code": e.code})
    return pending, refused


def refusals(settings: Settings, d: Path, job: Json, body: Json, coerce: Coerce) -> list[Json]:
    """What `add_changes` would refuse of this body, with nothing stored: empty when every change can be applied."""
    return _checked(Working(settings, d, job), body, coerce)[1]


def add_changes(settings: Settings, d: Path, job: Json, body: Json, coerce: Coerce) -> Json:
    """POST work/changes: checks every change of {changes, by, proposal, force} and stores them; one that cannot be
    taken refuses the whole body, with a reason per change under `refused`. `force` skips the comparison with `from`
    and no other check. Answers the new work view. A change of technique is `switch`'s, and stands alone in its body."""
    rows = body.get("changes")
    turn = [c for c in rows if isinstance(c, dict) and c.get("target") == "technique"] if isinstance(rows, list) else []
    if turn:
        return switch(settings, d, job, body, coerce)
    with locked(d):
        w = Working(settings, d, job)
        pending, refused = _checked(w, body, coerce)
        if refused:
            codes = {r["code"] for r in refused}
            code = next(c for c in (400, 501, 404, 409) if c in codes or c == 409)
            more = f" ({len(refused)} of the changes are refused)" if len(refused) > 1 else ""
            raise StudioError(refused[0]["reason"] + more, code, {"refused": refused})
        write_whole(d / FILE, {"base": w.base, "pending": pending})
    log(f"{d.name}: {len(body['changes'])} change(s) by {body.get('by') or 'owner'}, {len(pending)} pending")
    return work_view(settings, d, job)


def switch(settings: Settings, d: Path, job: Json, body: Json, coerce: Coerce) -> Json:
    """A change of technique (jobs/siblings.py). Another flow opens a job of the same photos and leaves this one as it
    is; the same flow puts the recipe's start values into this job's pending changes. Answers this job's work view with
    `technique`: {job, flow, recipe, opened, marks, stored, missing, note}, where `job` is the one to open, `stored` how
    many start values wait there, `missing` what the recipe still needs from him, and `note` a sentence for him or null.
    A director plan that makes another kind of clip keeps its own values, and the recipe's name does not go on it."""
    from reveal_studio.jobs.siblings import (  # as in `_place`
        answer_of,
        keep_answer,
        leads,
        open_sibling,
        plan_for,
        pressed,
    )

    if len(body["changes"]) != 1:
        raise bad("a change of technique stands alone: send the other changes after it")
    refused = refusals(settings, d, job, body, coerce)
    if refused:
        raise StudioError(refused[0]["reason"], refused[0]["code"], {"refused": refused})
    to = body["changes"][0]["to"]
    flow, recipe = to["flow"], to.get("recipe")
    fit = pressed(d, job, recipe)
    if flow == job["flow"]:
        fits = plan_for(recipe, effective(settings, d, job)) if flow == "director" else "takes"
        if fits != "takes":
            raise StudioError(say("cut.held_plan" if fits == "held" else "cut.other_plan"), 409)
        said: Json = {"job": job["id"], "flow": flow, "recipe": recipe, "opened": False, "marks": None, "note": None}
        said |= _start(settings, d, job, recipe, coerce)
        keep_answer(d, recipe, fit)
    elif flow == "director" and recipe is not None and not leads(settings, d, job):
        # his marks make the plan, and there are none: his press is kept here, and no empty job is made
        said = {"job": job["id"], "flow": flow, "recipe": recipe, "opened": False, "stored": 0, "missing": ["marks"]}
        said |= {"marks": {"copied": 0, "left": [], "kept": False}, "note": say("cut.needs_marks")}
        keep_answer(d, recipe, fit)
    else:
        sd, sibling, said = open_sibling(settings, d, job, flow, recipe)
        said |= {"stored": 0, "missing": [], "note": None}
        before = answer_of(d)
        if recipe is None and before and BY_ID[before]["flow"] == flow and answer_of(sd) is None:
            keep_answer(sd, before, pressed(d, job, before))  # he pressed it here, before he painted what it needs
        fits = plan_for(recipe, effective(settings, sd, sibling)) if flow == "director" and recipe else "takes"
        # a job an earlier press opened keeps what he changed there, unless this press names another recipe
        new = said["opened"] or answer_of(sd) != recipe
        if fits == "other":
            said |= {"missing": ["marks"], "note": say("cut.other_plan")}
        else:
            if recipe is not None and fits == "takes" and new:
                said |= _start(settings, sd, sibling, recipe, coerce, quiet=True)
            keep_answer(sd, recipe, fit)
    return {**work_view(settings, d, job), "technique": said}


def _start(settings: Settings, d: Path, job: Json, recipe: str, coerce: Coerce, quiet: bool = False) -> Json:
    """Stores a recipe's start values as pending changes: {stored, missing}. `quiet` leaves out what a new job cannot
    take yet, in place of refusing it."""
    signals = {**signals_for(d, job), "kind": BY_ID[recipe]["kind"]}
    state = effective(settings, d, job)
    got = start_of(recipe, signals, state)
    changes: list[Json] = got["changes"]
    if got["plan"] is not None:
        plan = {"seq": job["seq"], **got["plan"]}
        changes = [*changes, {"target": "plan", "path": "", "from": state["plan"], "to": plan}]
    if changes:
        try:
            add_changes(settings, d, job, {"changes": changes, "by": "recipe", "force": True}, coerce)
        except StudioError as e:
            if not quiet and got["missing"]:
                needs, title = " and ".join(got["missing"]), BY_ID[recipe]["title"]
                raise StudioError(f"{title}: it needs {needs} first", 409, {"missing": got["missing"]}) from e
            if not quiet:
                raise
            changes = []
    return {"stored": len(changes), "missing": got["missing"]}


def discard(settings: Settings, d: Path, job: Json, body: Json) -> Json:
    """POST work/discard: {all: true}, or {keys: [id, ...]} with the ids of the view's pending rows. A change that the
    others need stays, with the reason."""
    with locked(d):
        w = Working(settings, d, job)
        if body.get("all") is True:
            rest: list[Json] = []
        else:
            keys = body.get("keys")
            if not isinstance(keys, list) or not keys:
                raise bad("say which pending changes to discard: {all: true} or {keys: [...]}")
            gone = [k for k in keys if k not in {id_of(p) for p in w.pending}]
            if gone:
                raise StudioError(f"no pending change {gone[0]}", 404, {"unknown": gone})
            rest = [p for p in w.pending if id_of(p) not in keys]
            _still_sound(w, rest)
        write_whole(d / FILE, {"base": w.base, "pending": rest})
    if any(p["by"] == "recipe" for p in w.pending) and not any(p["by"] == "recipe" for p in rest):
        from reveal_studio.jobs.siblings import drop_answer  # as in `_place`

        drop_answer(d)
    log(f"{d.name}: {len(w.pending) - len(rest)} pending change(s) discarded, {len(rest)} left")
    return work_view(settings, d, job)


def _still_sound(w: Working, rest: list[Json]) -> None:
    try:
        w.knobs(rest)
        faults = [text for _, text in added(_plan_faults(w, w.pending), _plan_faults(w, rest))]
    except StudioError as e:
        faults = [str(e)]
    if faults:
        raise StudioError(f"another pending change needs this one: {faults[0]}", 409)


# ------------------------------------------------------------------ the base


def record_of_clip(d: Path, c: Json) -> Json | None:
    """The finished run that made a candidate."""
    return next((r for r in reversed(records(d)) if r["state"] == "done" and r.get("out_final") == c["path"]), None)


def base_on(settings: Settings, d: Path, job: Json, body: Json) -> Json:
    """POST work/base {kind, name, discard}: "go on from this clip". The plan it was made from is the base plan and its
    record's settings are the stage's, so a change made while an older clip is shown lands on that clip. 409 while
    changes are pending, unless `discard` is true. Answers the new work view."""
    c = candidate(settings, d, job, str(body.get("kind")), str(body.get("name") or ""))
    rec = record_of_clip(d, c)
    if rec is None:
        raise StudioError(f"{c['name']} was not made by a run of this job, so its settings are not known", 409)
    with locked(d):
        work = read_work(d)
        if work["pending"] and body.get("discard") is not True:
            n = len(work["pending"])
            raise StudioError(f"{n} pending changes: render or discard them first", 409, {"pending": n})
        base = work["base"]
        base["records"][rec["stage"]] = rec["id"]
        if job["flow"] in PLAN_FLOWS:
            base["plan"] = (rec.get("knobs") or {}).get("plan") or None
        write_whole(d / FILE, {"base": base, "pending": []})
    log(f"{d.name}: the base is {rec['id']} ({c['kind']} {c['name']})")
    return work_view(settings, d, job)


def set_base_plan(d: Path, ref: str) -> None:
    with locked(d):
        work = read_work(d)
        work["base"]["plan"] = ref
        write_whole(d / FILE, work)


def of_stage(pending: list[Json], stage: str) -> list[Json]:
    """The pending changes a run of the stage takes with it: its settings, and for a render the plan's changes too."""
    return [p for p in pending if p.get("stage") == stage or (p["target"] == "plan" and stage == "render")]


def _plan_of_run(job: Json, rec: Json) -> str | None:
    """The plan a render was started with, for a flow that has plans."""
    return (rec.get("knobs") or {}).get("plan") if rec["stage"] == "render" and job["flow"] in PLAN_FLOWS else None


def takes(d: Path, job: Json, rec: Json) -> Json:
    """What a run is about to take out of the working state, as `took` in its record: {changes, plan, record}. `plan` is
    the base plan before it (a chooser names it in `was`), `record` the one he went on from. {} when it takes
    nothing."""
    if rec.get("part") or rec.get("preview") or not (d / FILE).exists():
        return {}
    work = read_work(d)
    mine = rec["changes"] if "changes" in rec else of_stage(work["pending"], rec["stage"])
    held = work["base"]["records"].get(rec["stage"])
    if not mine and not held:
        return {}
    return {"took": {"changes": mine, "plan": rec.get("was") or work["base"]["plan"], "record": held}}


def run_ended(d: Path, rec: Json) -> None:
    """Puts back what a run took when it ends without its result: its changes, before the ones he made meanwhile, and
    the plan and the record they were applied to. A newer change of the same place wins. Nothing comes back once he went
    on from another clip or another plan, since the changes were not made there. Called twice, it does the same once."""
    took, stage = rec.get("took"), rec["stage"]
    if rec["state"] not in GAVE_BACK or not took:
        return
    with locked(d):
        work = read_work(d)
        job: Json = read_json(d / "job.json") or {}
        plan, base = _plan_of_run(job, rec), work["base"]
        if stage in base["records"] or (plan and base["plan"] not in (plan, took["plan"])):
            return
        newer = [address(p) for p in work["pending"]]
        back = [c for c in took["changes"] if not any(address(c)[: len(n)] == n for n in newer)]
        if not took["plan"]:  # his first plan: it stays the plan of the job
            back = [c for c in back if c["target"] != "plan"]
        elif plan:
            base["plan"] = took["plan"]
        if took["record"]:
            base["records"][stage] = took["record"]
        work["pending"] = [*back, *work["pending"]]
        write_whole(d / FILE, work)
    if back:
        log(f"{d.name} {rec['id']}: {len(back)} change(s) wait again")


def run_started(d: Path, job: Json, rec: Json) -> None:
    """What a run changes in the working state, whoever started it: its stage's pending changes leave, since the record
    holds them now, and a render that names a plan makes it the base. A record with `changes` took those and no others:
    one stored while it was being started stays. A run of a part and a preview change nothing."""
    if rec.get("part") or rec.get("preview"):
        return
    stage, plan = rec["stage"], _plan_of_run(job, rec)
    if not plan and not (d / FILE).exists():
        return
    with locked(d):
        work = read_work(d)
        taken = rec["changes"] if "changes" in rec else of_stage(work["pending"], stage)
        work["pending"] = [p for p in work["pending"] if p not in taken]
        work["base"]["records"].pop(stage, None)
        if plan:
            work["base"]["plan"] = plan
        write_whole(d / FILE, work)


def made_take(settings: Settings, d: Path, job: Json, rec: Json) -> None:
    """A preview he keeps becomes the draft he would have asked for: its record is no preview's any more, so every
    reader counts it as a take (the bar, a request for a second look, the rules, a sequence). As the newest take it is
    what the render's settings start from, and the changes it holds wait no longer; the others go on waiting."""
    folder, stage = d / "stages" / rec["id"], rec["stage"]
    with locked(folder):
        fresh: Json = read_json(folder / "stage.json") or {}
        if not fresh.pop("preview", None):
            return
        write_json(folder / "stage.json", fresh | {"kept_preview": True})
    with locked(d):
        w = Working(settings, d, job)
        w.base["records"].pop(stage, None)
        if fresh.get("part") or (w.record_of(stage) or {}).get("id") != rec["id"] or not (d / FILE).exists():
            return
        held, rest = w.knobs([])[stage], []
        for p in w.pending:
            mine = p["target"] == "knob" and p["stage"] == stage
            if not mine:
                rest.append(p)
            elif not same(held[p["key"]], p["to"]):
                rest.append({**p, "from": held[p["key"]]})
        write_whole(d / FILE, {"base": w.base, "pending": rest})


# ------------------------------------------------------------------ plans made from the state


def save_effective(settings: Settings, d: Path, job: Json) -> tuple[str | None, Path | None]:
    """The plan a run of the effective state reads: the base plan itself while no plan change is pending, else a new
    plan of the job under a free name, and its file. Its author follows who wrote the changes."""
    w = Working(settings, d, job)
    ref = w.plan_ref(w.pending)
    mine = [p for p in w.pending if p["target"] == "plan"]
    if not mine:
        return ref, None
    authors = {AUTHOR_OF[p["by"]] for p in mine}
    taken = plan_names(d)
    name = next_plan_name(ref.split(":", 1)[1], taken) if ref else free_name(str(job["seq"]), taken)
    if any(p["path"] == "" and p["by"] == "recipe" for p in mine):  # another recipe's plan is no copy of this one
        from reveal_studio.jobs.siblings import answer_of  # as in `_place`

        name = free_name(answer_of(d) or str(job["seq"]), taken)
    saved = save_plan(
        settings,
        d,
        job,
        name,
        w.plan(w.pending),
        ref,
        "; ".join(dict.fromkeys(p["why"] for p in mine if p.get("why"))),
        authors.pop() if len(authors) == 1 else "owner",
    )
    return saved["ref"], d / "plans" / f"{name}.json"


def cut_plan(plan: Json, steps: Any) -> Json:
    """The named steps of a loop plan as a plan of their own: a hold of one frame on the still a leg starts from, then
    the leg. The frames of a leg are then the ones of the whole clip (measured 2026-12-27 on a RIFE leg, largest
    difference 0); the plan's effects are left out, because they run over the whole clip."""
    rows: list[Json] = plan["timeline"]
    if not isinstance(steps, list) or not steps or not all(whole(i) and 0 <= i < len(rows) for i in steps):
        raise bad(f"steps lists steps of the plan by number, 0 to {len(rows) - 1}, not {shown(steps)}")
    starts: list[Any] = []
    cur: Any = None
    for st in rows:
        starts.append(cur)
        cur = st["key"] if "key" in st else st["to"]
    out: list[Json] = []
    at: Any = None
    for i in sorted(set(steps)):
        st = rows[i]
        if "key" not in st:
            _alone(i, st)
            if at is None or at != starts[i]:
                out.append({"key": starts[i], "hold": 1})
        out.append(copy.deepcopy(st))
        at = st["key"] if "key" in st else st["to"]
    return {**{k: v for k, v in plan.items() if k != "effects"}, "timeline": out}


def _alone(i: int, st: Json) -> None:
    """Refuses a leg that cannot be shown alone."""
    method = st.get("method", "rife")
    if method == "rewind":
        raise bad(f"step {i} is a rewind: it plays the frames before it, so it cannot be rendered alone")
    if method == "cut" or (method != "slices" and not st.get("n")):
        raise bad(f"step {i} has no frame of its own, so there is nothing to render alone")


def save_part(settings: Settings, d: Path, job: Json, steps: Any) -> tuple[str, Path, Json]:
    """The effective plan's steps as a plan of the job, with what the record says about them: the plan they are cut from
    (`of`), how many pending changes they hold, and the effects left out."""
    w = Working(settings, d, job)
    plan = w.plan(w.pending)
    if w.flow != "loop" or plan is None:
        raise bad("some steps alone can be rendered for a loop with a plan only")
    cut = cut_plan(plan, steps)
    ref = w.plan_ref(w.pending)
    alone = [str(i) for i in sorted(set(steps))]
    tail = ("_s" + "_".join(alone))[:20]
    base = (ref.split(":", 1)[1] if ref else str(job["seq"]))[: 60 - len(tail)]
    name = free_name(base + tail, plan_names(d))
    part: Json = {
        "steps": sorted(set(steps)),
        "of": ref,
        "plan": f"job:{name}",
        "changes": len(of_stage(w.pending, "render")),
        "left_out": [e.get("kind") for e in plan.get("effects") or []],
    }
    cut["title"] = f"a part: step {', '.join(alone)} of {base}"
    save_plan(settings, d, job, name, cut, ref, author="generator", part=part)
    return f"job:{name}", d / "plans" / f"{name}.json", part


def plan_file(rec: Json) -> Json | None:
    """The plan a finished run read, as {ref, sha256}: the file as it was then. None for a run that read no plan."""
    ref = (rec.get("part") or {}).get("plan") or (rec.get("knobs") or {}).get("plan")
    if not ref:
        return None
    name = f"{ref.split(':', 1)[-1]}.json"
    sha = next((i.get("sha256") for i in rec.get("inputs") or [] if Path(str(i.get("path"))).name == name), None)
    return {"ref": ref, "sha256": sha}
