"""The first cut: what a new job runs after one press, per flow, until a clip stands there or a question only the owner
can answer (design note of 2026-12-27, section 6).

  loop       the registration, a plan by recipe, a 480 px draft. A still that no fit held ends it (choosers.py)
  pair       Reveal's verdict, the relation at 1920 px, then the recipe that fits, as a 480 px draft. Two photos that
             share no geometry end it: a preset on them is no result
  align      the strict match, the loose one after a refusal, then the clip with its defaults. With an outline drawn the
             surface fit comes first
  director   a plan from his marks when the job has none, the scene check, a 480 px draft of the plan's first concept
  sequence   the files, the frames at the joints, each joint's transition in a job of its own, all of it joined at 480
  px
             (runner/joints.py)

A step that a run of the job has answered already is passed over. A change that waits for a stage goes with its run and
wins over a recipe's start value.

`<job>/choice.json` keeps what the page says about the clip: `made`, the recipe the last first cut chose with the
numbers that called for it, beside `answer`, the one he pressed (jobs/siblings.py). `choice_view` adds the other recipes
that fit, read anew from the job's files each time.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, now_iso, read_json, write_json
from reveal_studio.jobs.marks_changes import changes_from_marks
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.siblings import CHOICE, answer_of
from reveal_studio.jobs.store import prep_dir
from reveal_studio.jobs.work import effective, free_name, of_stage, plan_names, read_work
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.hints_start import say
from reveal_studio.registry.recipes import BY_ID, choose, no_fit, open_recipes, start_of
from reveal_studio.registry.recipes import Choice as Fit
from reveal_studio.registry.signals import Signals, full_read, relation_signals, signals_for
from reveal_studio.runner.choosers import CHOOSERS, Choice, Pass, Stop, prepare, save_starter
from reveal_studio.runner.joints import sequence_steps
from reveal_studio.runner.tables import plan_from_marks

if TYPE_CHECKING:
    from reveal_studio.runner.process import Runner

DRAFT = 480
ON_SUBJECT = 0.1
"""Under this share of the points on the outlined subject a wipe is not made; views/align.py SUBJECT_FLOOR
(tests/test_first_cut.py compares the two, since this layer reads no view)."""


def step(
    stage: str, choose: str | None, knobs: Json | None = None, done: bool = False, refusal_ok: str | None = None
) -> Json:
    """One step of a chain. `done`: the job has this already, so the chain passes over it. `refusal_ok`: a refused run
    is an answer, and this is the note it leaves."""
    note = "The job has this already." if done else ""
    state = "skipped" if done else "waiting"
    out: Json = {"stage": stage, "knobs": knobs, "choose": choose, "record": None, "state": state, "note": note}
    return out | ({"refusal_ok": refusal_ok} if refusal_ok else {})


# ------------------------------------------------------------------ what the job has


def _has(runner: Runner, d: Path, job: Json, stage: str) -> bool:
    """Whether the job holds a stage's result and nothing waits to change it: the registration's prep (an adopted job
    has one and no record), else a finished run whose output still stands."""
    if of_stage(read_work(d)["pending"], stage):
        return False
    if job["flow"] == "loop" and stage == "registration":
        return (prep_dir(runner.settings, job) / "prep.json").is_file()
    root = runner.settings.root
    return any(r["stage"] == stage and r["state"] == "done" and (root / r["out_final"]).exists() for r in records(d))


def _answered(d: Path, stage: str) -> bool:
    """Whether the stage's last run ended with a result or a refusal."""
    last = next((r for r in reversed(records(d)) if r["stage"] == stage), None)
    return last is not None and last["state"] in ("done", "refused")


def _related(d: Path) -> bool:
    """Whether the relation was read at a size its class can be trusted at: a job made before 2026-12-27 holds one at
    480 px, where three of 21 pairs read as unrelated that are not."""
    return full_read(relation_signals(read_json(d / "relation/report.json")))


def signals_of(d: Path, job: Json) -> Signals:
    """The job's signals, with the technique he pressed as the answer to its question."""
    got, answer = signals_for(d, job), answer_of(d)
    return got | {"kind": BY_ID[answer]["kind"]} if answer else got


# ------------------------------------------------------------------ the steps per flow


def first_cut(runner: Runner, d: Path, job: Json, caps: Json) -> list[Json]:
    """The steps from the job as it stands (runner/chain.py KINDS)."""
    draft = {"draft": DRAFT}
    if job["flow"] == "loop":
        planned = bool(effective(runner.settings, d, job)["plan"])
        return [
            step("registration", "defaults", done=_has(runner, d, job, "registration")),
            step("plan", "loop_starter_plan", done=planned),
            step("render", "defaults", draft),
        ]
    if job["flow"] == "pair":
        return [
            step("verdict", "defaults", done=_answered(d, "verdict"), refusal_ok=say("cut.verdict_refused")),
            step("relation", "defaults", done=_related(d)),
            step("render", "pair_recipe", draft),
        ]
    if job["flow"] == "align":
        return [
            step("align", "align_match", refusal_ok="The match found too little detail on these photos."),
            step("align", "loose_after_refusal", refusal_ok="The loose match found too little detail too."),
            step("render", "align_clip"),
        ]
    if job["flow"] == "sequence":
        return sequence_steps(runner, d, job, DRAFT)
    planned = bool(effective(runner.settings, d, job)["plan"])
    return [
        *([] if planned else [step("plan", "marks_plan")]),
        step("resolve", "defaults", done=planned and _has(runner, d, job, "resolve")),
        step("render", "defaults", draft),
    ]


# ------------------------------------------------------------------ what was chosen, for the page


def keep_made(d: Path, fit: Fit) -> None:
    held = read_json(d / CHOICE)
    write_json(d / CHOICE, {**(held if isinstance(held, dict) else {}), "made": {**fit, "at": now_iso()}})


def _row(fit: Fit | Json, job: Json) -> Json:
    """A recipe as the bar shows it: its choice, how he graded it, and whether it stays in this job."""
    return {**fit, "says": say(f"recipe.{fit['recipe']}"), "here": fit["flow"] == job["flow"]}


def choice_view(d: Path, job: Json) -> Json:
    """GET /api/jobs/<id>/choice: {now, note, chips}. `now` is the recipe of the last first cut, or the one he pressed
    since; null in a job that has neither, and then nothing is offered. `note` is what a first cut without a recipe says
    of its clip: the match that holds, or the plan it took. `chips` are the others the photos allow: the ones that
    fit, then the ones a yes to their question would make fit."""
    held = read_json(d / CHOICE)
    held = held if isinstance(held, dict) else {}
    s = signals_of(d, job)
    fits = choose(job["flow"], s)
    rows = [*fits, *open_recipes(job["flow"], s)]
    now, answer = held.get("made"), answer_of(d)
    if answer and (now is None or str(held.get("at")) > str(now["at"])):
        fresh = next((r for r in rows if r["recipe"] == answer), None)
        now = held.get("fit") or fresh
        if now and fresh:  # its numbers are those of the job of the press; what it still needs is read here and now
            now = {**now, "missing": fresh["missing"], "asks": fresh["asks"]}
    c = read_json(d / "chain.json") or {}
    cut = c.get("state") if c.get("kind") == "first_cut" else None
    note = c["steps"][-1]["note"] if now is None and cut == "done" else None
    if now is not None and "measured" not in now:  # written before 2026-12-27's evening, with clauses nobody measured
        again: Json = dict(next((r for r in rows if r["recipe"] == now["recipe"]), None) or {})
        now = {**now, "why": again.get("why", ""), "measured": again.get("measured", []), "asks": again.get("asks")}
    if now is None and cut != "failed":
        return {"now": None, "note": note, "chips": []}
    chips = [_row(r, job) for r in rows if now is None or r["recipe"] != now["recipe"]]
    return {"now": _row(now, job) if now else None, "note": note, "chips": chips}


def _said(fit: Fit) -> str:
    why = f"{fit['title']}: {fit['why']}." if fit["why"] else f"{fit['title']}."
    return why + (f" {fit['caution']}" if fit["caution"] else "")


# ------------------------------------------------------------------ the choosers


def loop_starter_plan(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Stop:
    """The first plan by recipe: the one that fits the stills, else the playbook's own start."""
    s = signals_of(d, job)
    fit = next(iter(choose("loop", s)), None)
    if fit is None:
        return save_starter(runner, d, job)
    if fit["missing"]:
        return Stop(f"{fit['title']}. {say('cut.needs_marks')}", ways=("marks",))
    plan = start_of(fit["recipe"], s, effective(runner.settings, d, job))["plan"]
    name = free_name(fit["recipe"], plan_names(d))
    save_plan(runner.settings, d, job, name, {"seq": str(job["seq"]), **plan}, words=_said(fit), author="generator")
    keep_made(d, fit)
    return Choice({"plan": f"job:{name}"}, _said(fit))


def _anchored(runner: Runner, d: Path, job: Json) -> Json:
    """The matched points his marks give the morph; a point he set by hand stands in the pending changes and wins."""
    rows = changes_from_marks(runner.settings, d, job)["changes"]
    return {c["key"]: c["to"] for c in rows if c.get("target") == "knob" and c.get("key") == "anchors"}


def pair_recipe(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Stop:
    """The recipe that fits the two photos, with its start values. None fits two photos without shared geometry: a
    preset on them is a crossfade or a smear, so the chain ends there with the two ways on."""
    s = signals_of(d, job)
    fits = choose("pair", s)
    fit = next((f for f in fits if f["flow"] == "pair"), None)
    if fit is None:
        if fits:
            why = f"{fits[0]['title']} fits these photos: {fits[0]['why']}. It is another kind of clip."
            return Stop(why, ways=("recipe",))
        return Stop(no_fit("pair", s), ways=("marks", "director"))
    points = _anchored(runner, d, job) if "marks" in BY_ID[fit["recipe"]]["needs"] else {}
    if fit["missing"] or ("marks" in BY_ID[fit["recipe"]]["needs"] and not points):
        return Stop(f"{fit['title']}. {say('cut.needs_marks')}", ways=("marks", "director"))
    state = effective(runner.settings, d, job, fresh=True)
    start = {c["key"]: c["to"] for c in start_of(fit["recipe"], s, state)["changes"] if c.get("stage") == "render"}
    waits = {p.get("key") for p in of_stage(read_work(d)["pending"], "render")}
    # the job of a sequence's joint starts from what the sequence asks of it, over the recipe (runner/joints.py)
    held: Json = job.get("start") or {}
    given = {k: v for k, v in {**start, **points, **held}.items() if k not in waits} | (step.get("knobs") or {})
    got = prepare(runner, d, job, stage_def("pair", "render"), given, fresh=True)
    look = start.get("preset", "morph")  # the registry's default, which a recipe's changes do not repeat
    if held.get("preset", look) != look:  # another technique: not this recipe's name
        return Choice(got.knobs, "The settings of the transition that stood here before.", got.extra, got.saved)
    keep_made(d, fit)
    return Choice(got.knobs, _said(fit), got.extra, got.saved)


def _held(runner: Runner, d: Path) -> list[Json]:
    """The finished alignments, the oldest first."""
    root = runner.settings.root
    return [
        r for r in records(d) if r["stage"] == "align" and r["state"] == "done" and (root / r["out_final"]).exists()
    ]


def align_match(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Pass | Stop:
    """The first match: the surface fit when the subject is outlined, else the strict one, else what he set."""
    s = signals_of(d, job)
    waits = {p.get("key"): p["to"] for p in of_stage(read_work(d)["pending"], "align")}
    mode = str(waits.get("mode") or ("surface" if s.get("outline") else "reshot"))
    if mode == "surface" and not s.get("outline"):
        return Stop(say("cut.needs_outline"), ways=("outline",))
    if not waits and any(r["knobs"]["mode"] == mode for r in _held(runner, d)):
        return Pass("The job has this already.")
    if mode == "surface" and (fit := next(iter(choose("align", s)), None)):
        keep_made(d, fit)
    got = prepare(runner, d, job, stage_def("align", "align"), {"mode": mode}, fresh=True)
    word = {"reshot": "The strict match", "loose": "The loose match", "surface": "The surface fit"}[mode]
    return Choice(got.knobs, f"{word}: {len(waits)} of your changes go with it." if waits else f"{word}.", got.extra)


def loose_after_refusal(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Pass | Stop:
    if _held(runner, d):
        weak = (signals_for(d, job).get("reveal") or {}).get("state") == "weak"
        return Pass(say("cut.strict_weak" if weak else "cut.strict_holds"))
    got = prepare(runner, d, job, stage_def("align", "align"), {"mode": "loose"}, fresh=True)
    return Choice(got.knobs, say("cut.after_refusal"), got.extra, got.saved)


def align_clip(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Pass | Stop:
    """The clip of the newest match that holds, with the export's defaults."""
    held = _held(runner, d)
    if not held:
        return Stop(say("cut.no_alignment"), ways=("transition", "outline"))
    mode, reveal = held[-1]["knobs"]["mode"], signals_for(d, job).get("reveal") or {}
    if mode != "surface" and reveal.get("on_subject", 1) < ON_SUBJECT:
        return Stop(say("cut.points_miss"), ways=("outline",))
    got = prepare(runner, d, job, stage_def("align", "render"), {"mode": mode}, fresh=True)
    k = got.knobs
    word = {"reshot": "strict match", "loose": "loose match", "surface": "surface fit"}[mode]
    clip = f"A {k['style']} of {k['seconds']:g} s, {k['aspect']}."
    below = "" if reveal.get("state") == "passed" else " and is below its bar: look at the edges"
    note = f"The {word} rests on {reveal.get('points', 0)} points{below}. {clip}"
    return Choice(k, note, got.extra, got.saved)


def marks_plan(runner: Runner, d: Path, job: Json, step: Json) -> Choice | Stop:
    """A directed clip's first plan, by rule from his marks (runner/tables.py). Its recipe's start values are in it."""
    if not signals_for(d, job).get("marks"):
        return Stop(say("cut.no_marks"), ways=("marks", "director"))
    try:
        got = plan_from_marks(runner.settings, d, job)
    except StudioError as e:
        return Stop(f"{str(e)[:1].upper()}{str(e)[1:]}", ways=("marks", "director"))
    # the marks may decide another recipe than the one he pressed, and the clip is made by theirs
    r = BY_ID[got["recipe"]]
    fit: Fit = {
        "recipe": r["id"],
        "title": r["title"],
        "flow": r["flow"],
        "status": r["status"],
        "level": "named",
        "why": str(got["why"]).rstrip("."),
        "measured": [str(got["why"]).rstrip(".")],
        "caution": None,
        "asks": None,
        "missing": [],
    }
    keep_made(d, fit)
    return Choice({"plan": got["ref"]}, f"{got['title']}: {got['why']}")


CHOOSERS |= {
    "loop_starter_plan": loop_starter_plan,
    "pair_recipe": pair_recipe,
    "align_match": align_match,
    "loose_after_refusal": loose_after_refusal,
    "align_clip": align_clip,
    "marks_plan": marks_plan,
}
