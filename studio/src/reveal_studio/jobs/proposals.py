"""The proposals of a job: what the director wrote in its answers and what the numbers on disk suggest by rule, each
with its state (design note of 2026-12-27, sections 2 and 5).

  {"id": "skeptic_20261227-160000.p1", "source": "director" | "rule", "state": "open" | "applied" | "dismissed" |
   "refused" | "stale", "reason": "", "refused": [{"index", "reason"}], "title", "why", "expect", "confidence",
   "changes": [...], "frames": [first, last] | null, "render": {"draft": 480, "steps": [...]},
   "clip": {"kind", "name", "md5"} | null, "request": "<the request>" | null, "at", "record": "<the run>" | null,
   "opened": "<the job a switch of technique leads to>" | null}

- The director's come from answers/<request>.json, newest answer first; `<request>.<p1>` names one across the job. A
  change without `from` gets the value its request listed, since that is the value its writer saw.
- The rules' come from registry/faults.py `rule_proposals` on the newest clip. Their name holds what they change and no
  clip, so one he dismissed stays dismissed on the next draft.
- `applied` is read, not only written: a pending change or a run's record names the proposal its change came from. When
  he takes the change back before a run, the proposal is open again.
- `stale`: a value it starts from is another one now. `refused`: the check of jobs/changes.py says no, with the reason
  per change; a proposal the script could not read, and a plan the renderer could not place, are refused too.

`<job>/proposals.json` holds what no other file says: {"rows": {"<id>": {"state": "dismissed" | "applied", "at",
"opened", "clip", "proposal"}}}. A rule's proposal is kept there whole, because the rule no longer fires on the clip
that follows it.

`coerce` is runner/argv.py's, handed in because jobs may not import the runner.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.changes import Coerce, set_parts, tokens, value_at
from reveal_studio.jobs.records import records
from reveal_studio.jobs.work import GAVE_BACK, add_changes, locked, read_work, refusals, work_view, write_whole
from reveal_studio.registry.faults import rule_proposals
from reveal_studio.registry.signals import signals_for

FILE = "proposals.json"
LAST = 3
"""The answers whose proposals are listed, newest first; an older look speaks of clips he has gone on from."""
WORDS_ONLY = ("called", "now", "what", "type", "range")
"""Fields of a `targets` row that a change may carry along; they set nothing."""


def read_rows(d: Path) -> dict[str, Json]:
    held = read_json(d / FILE)
    return dict((held if isinstance(held, dict) else {}).get("rows") or {})


# ------------------------------------------------------------------ what was proposed


def seen(asked: Json, change: Json) -> Any:
    """The value a request listed for the setting a change names: what its writer saw."""
    if change["target"] == "plan":
        path = change.get("path") or ""
        return value_at(asked.get("plan"), tokens(path))[1] if isinstance(path, str) and path else asked.get("plan")
    at = set_parts(str(change.get("key")))[0] if change["target"] == "set" else change.get("key")
    row: Json = next(
        (
            t
            for t in asked.get("targets") or []
            if (t.get("target"), t.get("key")) == (change["target"], at) and t.get("stage") == change.get("stage")
        ),
        {},
    )
    now = row.get("now")
    i = set_parts(str(change["key"]))[1] if change["target"] == "set" else None
    return now[i] if i is not None and isinstance(now, list) and i < len(now) else now


def completed(asked: Json, job: Json, raw: Json) -> Json:
    """A change as the studio's check reads it: the stage of a `--set` key, the value it starts from, and in a whole
    plan the name of the job's sequence or pair, which its writer cannot choose."""
    change = {k: v for k, v in raw.items() if k not in WORDS_ONLY}
    if change.get("target") == "set":
        change.setdefault("stage", "render")
    whole = change.get("target") == "plan" and change.get("path") in ("", None)
    if whole:
        change["path"] = ""
        if isinstance(change.get("to"), dict):
            own = {"seq": job["seq"]} if job["flow"] == "loop" else {"pair": job.get("pair")}
            change["to"] = {**own, **change["to"]}
    if change.get("target") != "technique" and (whole or "from" not in change):
        try:
            change["from"] = seen(asked, change)
        except StudioError:  # a key that is none: the check names it
            change["from"] = None
    return change


def _clip_of(asked: Json, name: Any) -> Json | None:
    c = next((c for c in asked.get("candidates") or [] if c.get("name") == name), None)
    return {"kind": c.get("kind") or "full", "name": c["name"], "md5": c.get("md5_mp4")} if c else None


def from_answers(d: Path, job: Json) -> list[Json]:
    """The director's proposals of the last answers, newest answer first, in the order it wrote them."""
    out: list[Json] = []
    files = [p for p in (d / "answers").glob("*.json") if p.name.startswith(("skeptic_", "plan_"))]
    for f in sorted(files, key=lambda p: p.stem.split("_", 1)[1], reverse=True)[:LAST]:
        got, asked = read_json(f) or {}, read_json(d / "requests" / f.name) or {}
        for p in got.get("proposals") or []:
            if not isinstance(p, dict):
                continue
            changes = [completed(asked, job, c) for c in p.get("changes") or [] if isinstance(c, dict)]
            out.append(
                {
                    "id": f"{f.stem}.{p.get('id')}",
                    "source": "director",
                    "request": f.stem,
                    "at": got.get("at"),
                    "clip": _clip_of(asked, p.get("clip")),
                    **{k: p.get(k) for k in ("title", "why", "expect", "confidence", "frames", "problem", "resolve")},
                    "changes": changes,
                    "render": p.get("render") or {"draft": 480},
                }
            )
    return out


def _rule_id(p: Json) -> str:
    said = [[c.get(k) for k in ("target", "path", "stage", "key", "to")] for c in p["changes"]]
    return f"{p['id']}-{hashlib.sha256(json.dumps(said, sort_keys=True).encode()).hexdigest()[:6]}"


def from_rules(settings: Settings, d: Path, job: Json) -> list[Json]:
    """What the rules say of the job's newest clip."""
    out = []
    fired = rule_proposals(str(job["flow"]), signals_for(d, job))
    md5_of = {(c["kind"], c["name"]): c["md5_mp4"] for c in candidates(settings, d, job)} if fired else {}
    for p in fired:
        clip = p.get("clip") or {}
        key = (str(clip.get("kind")), str(clip.get("name")))
        out.append(
            {
                "id": _rule_id(p),
                "source": "rule",
                "request": None,
                "at": None,
                "clip": {"kind": key[0], "name": key[1], "md5": md5_of.get(key)} if clip else None,
                **{k: p.get(k) for k in ("title", "why", "expect", "confidence", "frames")},
                "problem": None,
                "resolve": None,
                "changes": p["changes"],
                "render": p.get("render") or {"draft": 480},
            }
        )
    return out


# ------------------------------------------------------------------ the state


def holders(d: Path) -> dict[str, str | None]:
    """The proposals whose changes the job holds: the run that took one, or None while its change waits for a run."""
    out: dict[str, str | None] = {p["proposal"]: None for p in read_work(d)["pending"] if p.get("proposal")}
    for r in records(d):  # a run without a result gave its changes back (jobs/work.py run_ended)
        if r["state"] not in GAVE_BACK:
            out |= {c["proposal"]: r["id"] for c in r.get("changes") or [] if c.get("proposal")}
    return out


def unfit(job: Json, p: Json) -> str | None:
    """Why a proposal can never be applied, before any value of now is asked; None when it may be."""
    if p.get("problem"):
        return str(p["problem"])
    if job["flow"] != "director":
        return None
    for c in p["changes"]:
        if c.get("target") == "plan" and c.get("path"):
            return "a directed clip's plan is changed by its settings, or replaced whole"
        if c.get("target") == "plan" and p["source"] == "director" and not (p.get("resolve") or {}).get("ok"):
            return str((p.get("resolve") or {}).get("said") or "the renderer has not read this plan")
    return None


def _state(settings: Settings, d: Path, job: Json, p: Json, held: Json, taken: Json, coerce: Coerce) -> Json:
    """The proposal with its state, its reason and the run that took it."""
    row: Json = held.get(p["id"]) or {}
    out = {**p, "refused": [], "reason": "", "record": taken.get(p["id"]), "opened": row.get("opened")}
    md5 = (p.get("clip") or {}).get("md5")
    if p["id"] in taken and (p["source"] == "director" or (row.get("clip") or {}).get("md5") == md5):
        return {**out, "state": "applied"}
    if row.get("state") == "dismissed" or row.get("opened"):
        return {**out, "state": "applied" if row.get("opened") else "dismissed"}
    why = unfit(job, p)
    if why is not None:
        return {**out, "state": "refused", "reason": why}
    body = {"changes": p["changes"], "by": writer_of(p), "proposal": p["id"]}
    rows = refusals(settings, d, job, body, coerce) if p["changes"] else []
    if not rows:
        return {**out, "state": "open"}
    late = all("present" in r for r in rows)
    if late and (wrong := refusals(settings, d, job, {**body, "force": True}, coerce)):
        late, rows = False, wrong  # a value nobody can set says more than one that moved
    out["refused"] = [{"index": r["index"], "reason": r["reason"]} for r in rows]
    done = late and all(r["present"] == p["changes"][r["index"]].get("to") for r in rows)
    reason = "this is set already" if done else rows[0]["reason"]
    return {**out, "state": "stale" if late else "refused", "reason": reason}


def writer_of(p: Json) -> str:
    return "director" if p["source"] == "director" else "rule"


def proposals_of(settings: Settings, d: Path, job: Json, coerce: Coerce) -> list[Json]:
    """Every proposal of the job with its state: the director's newest answer first, then the rules', then the rules' he
    applied or dismissed on an earlier clip."""
    held, taken = read_rows(d), holders(d)
    found = from_answers(d, job) + from_rules(settings, d, job)
    names = {p["id"] for p in found}
    kept = [r["proposal"] for k, r in held.items() if k not in names and isinstance(r.get("proposal"), dict)]
    return [_state(settings, d, job, p, held, taken, coerce) for p in [*found, *kept]]


def proposal_named(settings: Settings, d: Path, job: Json, pid: str, coerce: Coerce) -> Json:
    for p in proposals_of(settings, d, job, coerce):
        if p["id"] == pid:
            return p
    raise StudioError(f"this job has no proposal {pid}", 404)


# ------------------------------------------------------------------ what he does with one


def _keep(d: Path, p: Json, row: Json) -> None:
    with locked(d):
        rows = read_rows(d)
        bare = {k: v for k, v in p.items() if k not in ("state", "reason", "refused", "record", "opened")}
        rows[p["id"]] = {**row, "at": now_iso(), "clip": p.get("clip"), "title": p.get("title")} | (
            {"proposal": bare} if p["source"] == "rule" else {}
        )
        write_whole(d / FILE, {"rows": rows})


SAID = {
    "applied": "it is applied already",
    "dismissed": "you dismissed it",
    "stale": "a setting it starts from has changed since",
}


def apply_proposal(settings: Settings, d: Path, job: Json, p: Json, coerce: Coerce) -> Json:
    """Stores the proposal's changes as pending ones, through the path every change takes. Answers the work view, with
    `technique` when the proposal opened another job (jobs/work.py `switch`). 409 for one that is not open."""
    if p["state"] not in ("open", "dismissed"):
        said = SAID.get(p["state"], "the check refuses it")
        raise StudioError(f"{said}: {p['reason']}" if p["reason"] else said, 409, {"state": p["state"]})
    view = add_changes(settings, d, job, {"changes": p["changes"], "by": writer_of(p), "proposal": p["id"]}, coerce)
    # a switch of technique leaves no pending change that names its proposal, so the job it led to says that it was made
    _keep(d, p, {"state": "applied", "opened": (view.get("technique") or {}).get("job")})
    log(f"{d.name}: the proposal {p['id']} is applied ({len(p['changes'])} change(s))")
    return {**view, **work_view(settings, d, job)}  # with the card's title on its changes, which `_keep` just wrote


def dismiss_proposal(d: Path, p: Json) -> None:
    if p["state"] == "applied":
        raise StudioError("it is applied already: take its changes back in the list of changes", 409)
    _keep(d, p, {"state": "dismissed"})
