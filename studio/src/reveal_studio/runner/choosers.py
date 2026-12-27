"""What a run is given when nobody types it: the settings of a run of the working state, and the choosers of a chain.

`prepare` turns the working state into one run: the plan it reads (a new one when plan changes are pending), the size, a
free name. The route `work/render` and the chain's `defaults` both go through it.

A chooser is a function named in a chain's step (`choose`). It gets the runner, the job's folder, the job and the step,
and answers with a `Choice` (the knobs and one sentence that says why), a `Pass` (this step is not needed), a `Wait`
(another job does it) or a `Stop` (the reason the chain ends here, and the ways on that the page offers as buttons). A
step's own `knobs` win over what its chooser returns.

- `defaults`: the registry's defaults, with the changes that wait for this stage. A stage that needs a plan takes the
  job's base plan (jobs/work.py).
- `starter_plan` gives what js/plan.js `starterPlan` gives; tests/test_chain.py holds the page's own JSON for 2 and for
  5 stills. The first cut takes it only where no recipe fits.

The choosers of the first cut, which read the recipes, are in runner/first_cut.py.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, rel
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import prep_dir
from reveal_studio.jobs.work import (
    PLAN_FLOWS,
    effective,
    free_name,
    of_stage,
    plan_names,
    read_work,
    save_effective,
    save_part,
)
from reveal_studio.registry.align import FINISH_PREFIX
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.argv import argv_for, coerce

if TYPE_CHECKING:
    from reveal_studio.runner.process import Runner

NAMED = ("render", "finish")
"""The stages whose `name` is the folder of a clip, so an empty one takes a free name."""


@dataclass(frozen=True)
class Choice:
    """What a chooser chose: the knobs, and one sentence that says why."""

    knobs: Json
    note: str
    extra: Json = field(default_factory=dict)
    """Keys the run's record gets (runner/process.py start_stage)."""
    saved: Path | None = None
    """A plan this choice wrote; it goes again when the run is refused."""


@dataclass(frozen=True)
class Stop:
    """Why a chain ends here. `done` true ends it well: the clip is ready, or a cap is reached."""

    reason: str
    done: bool = False
    ways: tuple[str, ...] = ()
    """The ways on, as keys of registry/hints_start.py without `way.`; the chain keeps them for the page."""


@dataclass(frozen=True)
class Pass:
    """Why a step is not needed: the chain skips it and goes on."""

    note: str


@dataclass(frozen=True)
class Wait:
    """Another job does this step's work: the step stays running, and the chain asks `what` (runner/chain.py WAITS)
    how it goes each time it is moved."""

    note: str
    what: str


# ------------------------------------------------------------------ one run of the working state


def prepare(
    runner: Runner, d: Path, job: Json, stage: Json, given: Json, *, fresh: bool = False, prefix: str = ""
) -> Choice:
    """One run of the stage from the working state: the effective settings (`fresh`: the defaults with the pending
    changes), then the ones in `given`: `draft`, `name`, and `steps`, the plan's steps to render alone. `prefix` stands
    before the free name a run without one takes."""
    state = effective(runner.settings, d, job, fresh)
    declared = {k["key"] for k in stage["knobs"]}
    if stage["kind"] != "script" or stage["name"] == "page":
        raise StudioError(f"the {stage['name']} stage is not started here", 400)
    if given.get("draft") and "draft" not in declared:
        raise StudioError(f"the {stage['title']} has no draft size: leave `draft` out", 400)
    pending = of_stage(read_work(d)["pending"], stage["name"])
    typed = next((p["to"] for p in pending if p.get("key") == "name"), "")
    knobs: Json = {**state["knobs"].get(stage["name"], {}), "draft": 0, "name": typed}
    knobs |= {k: v for k, v in given.items() if k != "steps" and v is not None}
    knobs = {k: v for k, v in knobs.items() if k in declared}
    extra: Json = {"changes": pending, "was": state["base"]["plan"]}
    saved: Path | None = None
    if given.get("steps") is not None:
        if stage["name"] != "render":
            raise StudioError("steps are rendered by the stage render", 400)
        knobs["plan"], saved, part = save_part(runner.settings, d, job, given["steps"])
        # the record's settings name the whole plan: the next run, here or in the strip, starts from that one
        extra = {"part": part, "knobs": {**coerce(stage, knobs), "plan": part["of"] or ""}}
    elif "plan" in declared and job["flow"] in PLAN_FLOWS:
        ref, saved = save_effective(runner.settings, d, job)
        if not ref:
            raise StudioError("this job has no plan yet: make a first plan", 409)
        knobs["plan"] = ref
    try:
        knobs = coerce(stage, knobs)
        if stage["name"] in NAMED and not knobs.get("name"):
            knobs["name"] = free_run_name(runner, d, job, stage, knobs, prefix)
    except StudioError:
        drop(saved)
        raise
    return Choice(knobs, _note(stage, knobs, len(pending)), extra, saved)


def drop(saved: Path | None) -> None:
    """Takes back a plan that was written for a run nobody could start."""
    if saved is not None:
        saved.unlink(missing_ok=True)


def start(runner: Runner, d: Path, job: Json, stage: Json, choice: Choice, extra: Json | None = None) -> Json:
    """Starts the run a choice describes and returns its record."""
    try:
        return runner.start_stage(d, job, stage, choice.knobs, {**choice.extra, **(extra or {})})
    except StudioError:
        drop(choice.saved)
        raise


def run_now(
    runner: Runner, d: Path, job: Json, stage: Json, given: Json, extra: Json | None = None, fresh: bool = False
) -> Json:
    """One press on a run of the working state: `prepare` and `start` under the job's start lock. A second press for a
    run that goes on with the same settings is refused; a chain's step is none, and takes a free name beside it."""
    with runner.starting(d):
        choice = prepare(runner, d, job, stage, given, fresh=fresh)
        twin = None if given.get("name") or choice.extra.get("part") else _twin(d, stage, choice.knobs)
        if twin is not None:
            drop(choice.saved)
            raise StudioError(f"this run goes on already ({twin['id']})", 409, {"record": twin["id"]})
        return start(runner, d, job, stage, choice, extra)


def _twin(d: Path, stage: Json, knobs: Json) -> Json | None:
    """The run of these very settings, its name aside, that has not ended yet; a look (a preview, a part) is none."""

    def bare(k: Json) -> Json:
        return {x: v for x, v in k.items() if x != "name"}

    live = [r for r in records(d) if r["stage"] == stage["name"] and r["state"] in ("running", "cancelling")]
    return next((r for r in live if not (r.get("preview") or r.get("part")) and bare(r["knobs"]) == bare(knobs)), None)


def free_run_name(runner: Runner, d: Path, job: Json, stage: Json, knobs: Json, prefix: str = "") -> str:
    """The run's name when nobody typed one: empty while the script's own default is free, else default_2, default_3.
    A director's render carries a tag, so it takes v2, v3 (js/director.js dTagFor). The stage's own argv says where a
    name lands, so no rule of a flow is written twice. With a `prefix` (a preview's) the name is never empty, and one
    that any run of the job had is taken: an old preview is cleared, and the browser may still hold its pictures."""
    live = {r.get("out_final") for r in records(d) if prefix or r["state"] in ("running", "cancelling")}

    def lands(name: str) -> tuple[str, bool]:
        at = {**knobs, "name": name}
        _, out, _, _ = argv_for(runner.settings, runner.flags, stage, d, job, at, d / "stages" / "a_name")
        return out.name, out.exists() or rel(out, runner.settings.root) in live

    base, taken = lands("")
    if not taken and not prefix:
        return ""
    base = base.removeprefix(FINISH_PREFIX) if stage["name"] == "finish" else base
    base = f"{prefix}{base}"[:53]
    if prefix and not lands(base)[1]:
        return base
    names = (f"v{k}" if job["flow"] == "director" else f"{base[: 53 - len(str(k))]}_{k}" for k in itertools.count(2))
    return next(n for n in names if not lands(n)[1])


def _note(stage: Json, knobs: Json, changes: int) -> str:
    title = str(stage["title"])
    what = title if title[:1].isupper() else f"The {title}"  # "Reveal's verdict" is a name already
    what = f"A {knobs['draft']} px draft" if knobs.get("draft") else what
    plan = f" of the plan {str(knobs['plan']).split(':', 1)[-1]}" if knobs.get("plan") else ""
    own = f"your {changes} change{'' if changes == 1 else 's'}" if changes else "the settings it starts from"
    return f"{what}{plan} with {own}."


# ------------------------------------------------------------------ the choosers

Chooser = Callable[["Runner", Path, Json, Json], Choice | Pass | Stop | Wait]


def defaults(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Stop:
    return prepare(runner, d, job, stage_def(job["flow"], step["stage"]), step.get("knobs") or {}, fresh=True)


def starter_words(n: int) -> str:
    if n < 3:
        return "holds of 12, 8 in-betweens each way"
    return f"one motion through the {n} stills and back, {8 * n} in-betweens"


def starter_plan(seq: str, n: int) -> Json:
    """The playbook's first recipe (loops.md section 4) as a plan. Two stills: holds of 12 and a RIFE leg of 8
    in-betweens each way. More: one chain through every still and back, with a hold at the loop's ends only."""

    def leg(to: int) -> Json:
        return {"to": to, "n": 8, "method": "rife", "ease": "sine"}

    chain: Json = {
        "to": 0,
        "through": list(range(1, n)),
        "n": 8 * n,
        "method": "rife",
        "ease": "linear",
        "soft": 0.5,
        "knot_margin": 0.04,
    }
    rows = [leg(1), {"key": 1, "hold": 12}, leg(0)] if n < 3 else [chain]
    return {"seq": seq, "title": f"starter: {starter_words(n)}", "timeline": [{"key": 0, "hold": 12}, *rows]}


def save_starter(runner: Runner, d: Path, job: Json) -> Choice:
    """The playbook's first plan as a plan of the job, where no recipe fits the stills."""
    n = len(job.get("inputs") or []) or len((_prep(runner, job)).get("frames") or [])
    name = free_name("starter", plan_names(d))
    words = f"starter: the playbook's first recipe for {n} stills"
    save_plan(runner.settings, d, job, name, starter_plan(str(job["seq"]), n), words=words, author="generator")
    return Choice({"plan": f"job:{name}"}, f"The playbook's first plan for {n} stills: {starter_words(n)}.")


CHOOSERS: dict[str, Chooser] = {"defaults": defaults}
"""The choosers by the name a chain's step carries. runner/first_cut.py adds the first cut's, and the director's rounds
add theirs from runner/chain.py."""


# ------------------------------------------------------------------ the stop rule after a registration


def _prep(runner: Runner, job: Json) -> Json:
    return read_json(prep_dir(runner.settings, job) / "prep.json") or {}


def not_lined_up(runner: Runner, job: Json) -> Stop | None:
    """A registration that found no fit for a still keeps it where it was (`identity`, not trusted) and still ends
    `done`: on his own job of 2026-11-08 a loop was rendered over it. A still joined by a cut is meant to stay as is."""
    if job["flow"] != "loop":
        return None
    prep = _prep(runner, job)
    for i, f in enumerate(prep.get("frames") or []):
        if str(f.get("method")).startswith("identity") and f.get("trusted") is False:
            names = [str(x.get("name")) for x in job.get("inputs") or []]
            who = f"Still {i}" + (f", {names[i]}," if i < len(names) else "")
            return Stop(
                f"{who} did not line up with the others: no fit held, so it was left where it was. "
                "A loop over it would jump. Change the registration's settings and run it again.",
                ways=("transition",) if len(names) == 2 else (),
            )
    return None
