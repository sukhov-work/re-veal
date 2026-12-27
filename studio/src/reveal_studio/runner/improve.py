"""The director at work: a request with what it needs made first, a proposal applied and shown by a run, and the rounds
of the chain `improve` (design note of 2026-12-27, sections 4 and 5).

A round applies the first open proposal, renders a 480 px draft and lets Claude look at it. The chain ends well, with
the reason in `stopped`:
- Claude calls the clip READY;
- no proposal is open: Claude proposed nothing, or nothing that the check takes;
- the first open proposal is a switch of technique, which opens another job and waits for his press;
- the cap of looks is reached. `caps.looks` counts every run of Claude in the chain, the first look of a clip nobody
  has looked at among them, and `caps.usd` is where each one is stopped. So a chain costs the two numbers on its button
  multiplied, at most, and the one reply that crosses a cap on top.
A look that reached its own cap gave no verdict: its record failed, and the chain ends with that.

Every round's draft stays as a clip of the job. The chain's file holds what he gave with the press under `given`: his
words, the clip on screen and the model.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.grades import write_request
from reveal_studio.jobs.marks import FILE as MARKS
from reveal_studio.jobs.proposals import apply_proposal, proposals_of
from reveal_studio.jobs.store import by_path, prep_dir
from reveal_studio.jobs.takes import looks
from reveal_studio.jobs.work import of_stage, read_work, record_of_clip
from reveal_studio.registry.flows import flow_def, stage_def
from reveal_studio.runner.argv import argv_for, coerce
from reveal_studio.runner.choosers import CHOOSERS, Choice, Stop, prepare, start
from reveal_studio.runner.first_cut import step
from reveal_studio.runner.tables import ensure_tables

if TYPE_CHECKING:
    from reveal_studio.runner.process import Runner

DRAFT = 480
GIVEN = ("brief", "clip", "model")
"""What a press on "let it improve the clip" sends beside the caps."""


# ------------------------------------------------------------------ a request


def ask(runner: Runner, d: Path, job: Json, kind: str, body: Json) -> Json:
    """Writes a request (jobs/grades.py) once what it speaks of is on disk: the layer tables of a director job that has
    marks, since the plan names their things by id, and a loop's line-up."""
    if kind == "plan" and job["flow"] == "loop" and not (prep_dir(runner.settings, job) / "prep.json").is_file():
        raise StudioError("the stills are not lined up yet: line them up first, since the plan is drawn on them", 409)
    if kind in ("plan", "skeptic") and job["flow"] == "director" and (by_path(job) or (d / MARKS).is_file()):
        ensure_tables(runner.settings, d, job)
    return write_request(runner.settings, d, job, kind, body)


# ------------------------------------------------------------------ a proposal, applied and shown


def stages_of(job: Json, changes: list[Json]) -> list[str]:
    """The stages to run so that a proposal's changes show, in the flow's order. The line-up of a loop changes no clip
    by itself, so the render follows it; a new match of a before and after shows in the comparator at once."""
    named = {str(c.get("stage")) for c in changes if c.get("target") in ("knob", "set")}
    if any(c.get("target") == "plan" for c in changes) or (job["flow"] == "loop" and named):
        named.add("render")
    return [s["name"] for s in flow_def(job["flow"])["stages"] if s["name"] in named]


def show_proposal(runner: Runner, d: Path, job: Json, p: Json) -> Json:
    """Starts what shows an applied proposal: {record, state, part, note}, or {chain} when more than one stage has to
    run. The draft is 480 px; the one step of a loop that the proposal names is rendered alone when that can be done.
    For two steps or more it is the whole clip: a part leaves the changes waiting and shows no hold between them."""
    turned = any(c.get("target") == "technique" for c in p["changes"])  # the recipe's start values wait in its place
    names = stages_of(job, read_work(d)["pending"] if turned else p["changes"])
    if len(names) > 1:
        from reveal_studio.runner.chain import start_chain  # it imports this module for the rounds

        return {"record": None, "chain": start_chain(runner, d, job, {"kind": "apply"})}
    stage = stage_def(job["flow"], names[0] if names else "render")
    drafts = any(k["key"] == "draft" for k in stage["knobs"])
    given: Json = {"draft": DRAFT} if drafts else {}
    steps, note = (p.get("render") or {}).get("steps"), ""
    choice: Choice | None = None
    with runner.starting(d):
        if steps and len(steps) == 1 and job["flow"] == "loop":
            try:
                choice = prepare(runner, d, job, stage, {**given, "steps": steps})
            except StudioError as e:
                note = f"The whole clip is rendered: {e}"
        rec = start(runner, d, job, stage, choice or prepare(runner, d, job, stage, given))
    return {"record": rec["id"], "chain": None, "state": rec["state"], "part": rec.get("part"), "note": note}


def apply_steps(runner: Runner, d: Path, job: Json, caps: Json) -> list[Json]:
    """The chain `apply`: every stage that holds pending changes, and a loop's draft after them."""
    pending = read_work(d)["pending"]
    names = [s["name"] for s in flow_def(job["flow"])["stages"] if of_stage(pending, s["name"])]
    if job["flow"] == "loop" and "render" not in names:
        names.append("render")
    drafts = {s["name"] for s in flow_def(job["flow"])["stages"] if any(k["key"] == "draft" for k in s["knobs"])}
    return [step(n, "as_it_stands", {"draft": DRAFT} if n in drafts else None) for n in names]


def as_it_stands(runner: Runner, d: Path, job: Json, st: Json) -> Choice | Stop:
    """A stage with the settings of now: the last run's, with the changes that wait."""
    return prepare(runner, d, job, stage_def(job["flow"], st["stage"]), st.get("knobs") or {})


# ------------------------------------------------------------------ the rounds


def improve(runner: Runner, d: Path, job: Json, caps: Json) -> list[Json]:
    """The steps of the rounds: a look first when nothing is open for the clip yet, then a draft and a look per round,
    up to the cap of looks."""
    if job["flow"] == "align":
        raise StudioError("a before and after has no draft to go round with: ask for a look at the exports", 409)
    if not _clips(runner, d, job):
        raise StudioError("there is no clip to improve yet: make a first cut, or let Claude plan one", 409)
    p, clip = _next(runner, d, job, None), (caps.get("given") or {}).get("clip") or {}
    about = (p or {}).get("clip") or {}
    ready = p is not None and (not clip or all(about.get(k) == clip.get(k) for k in ("kind", "name")))
    steps = [] if ready else [step("look", "next_look")]
    for _ in range(caps["looks"] - len(steps)):
        steps += [step("render", "next_change", {"draft": DRAFT}), step("look", "next_look")]
    return steps


def _chain(d: Path) -> Json:
    """The chain under way, which the caller has just written."""
    return read_json(d / "chain.json") or {}


def _clips(runner: Runner, d: Path, job: Json) -> list[Json]:
    """The job's takes, oldest first: the editor's previews and the renders of some steps alone are none."""
    aside = looks(runner.settings, d)
    rows = [c for c in candidates(runner.settings, d, job) if (c["kind"], c["name"]) not in aside]
    return sorted(rows, key=lambda c: str(c["mtime"]))


def _round(c: Json) -> int:
    """The number of the round the cursor stands in: how many drafts the chain has come to."""
    return sum(s["stage"] == "render" for s in c["steps"][: c["cursor"] + 1])


def _last_look(d: Path, c: Json) -> tuple[str | None, Json]:
    """The request of the chain's last finished look and its answer."""
    done = [s for s in c.get("steps") or [] if s["stage"] == "look" and s["state"] == "done"]
    request = ((done[-1].get("knobs") or {}).get("request")) if done else None
    return request, (read_json(d / "answers" / f"{request}.json") or {}) if request else {}


def _next(runner: Runner, d: Path, job: Json, request: str | None) -> Json | None:
    """The first open proposal: of that look, or, before the first one, of the job's newest answer."""
    rows = [p for p in proposals_of(runner.settings, d, job, coerce) if p["source"] == "director"]
    newest = request or (rows[0]["request"] if rows else None)
    return next((p for p in rows if p["request"] == newest and p["state"] == "open"), None)


def _verdict(answer: Json) -> Json:
    """The one verdict of a round's look; {} without one."""
    return next(iter((answer.get("candidates") or {}).values()), {})


def _ready(answer: Json) -> Stop | None:
    v = _verdict(answer)
    if v.get("verdict") != "READY":
        return None
    return Stop(f"Claude calls the clip READY: {v.get('note') or 'it found no fault'}", done=True)


def next_look(runner: Runner, d: Path, job: Json, st: Json) -> Choice | Stop:
    """A look at the chain's newest draft; before the first one, at the clip that was on screen, else the newest."""
    c, clips = _chain(d), _clips(runner, d, job)
    given: Json = c.get("given") or {}
    made = [s["record"] for s in c["steps"][: c["cursor"]] if s["stage"] == "render" and s["state"] == "done"]
    mine = [x for x in clips if (record_of_clip(d, x) or {}).get("id") in made[-1:]]
    shown = given.get("clip") or {}
    asked = [x for x in clips if (x["kind"], x["name"]) == (shown.get("kind"), shown.get("name"))]
    clip = [*clips, *asked, *mine][-1]
    body = {
        "brief": given.get("brief") or "",
        "candidates": [f"{clip['kind']}:{clip['name']}"],
        "caps": {"usd": c["caps"]["usd"]},
    }
    request = ask(runner, d, job, "skeptic", body)["name"].removesuffix(".json")
    model = {"model": given["model"]} if given.get("model") else {}
    which = f"Round {_round(c)}: Claude" if _round(c) else "Claude"
    note = f"{which} looks at {clip['name']}, for ${c['caps']['usd']:.2f} at most."
    return Choice({"request": request, "usd": c["caps"]["usd"], **model}, note)


def next_change(runner: Runner, d: Path, job: Json, st: Json) -> Choice | Stop:
    """The round's change: the first open proposal of the last look goes into the settings, and a draft shows it."""
    c = _chain(d)
    request, answer = _last_look(d, c)
    ready = _ready(answer)
    if ready is not None:
        return ready
    p = _next(runner, d, job, request)
    if p is None:
        said = _verdict(answer).get("note")
        return Stop("Claude proposes no further change." + (f" It says: {said}" if said else ""), done=True)
    if any(x["target"] == "technique" for x in p["changes"]):
        return Stop(
            f"Claude proposes another technique, “{p['title']}”. It opens a job of its own: press it.", done=True
        )
    apply_proposal(runner.settings, d, job, p, coerce)
    stage = stage_def(job["flow"], "render")
    got = prepare(runner, d, job, stage, st.get("knobs") or {})
    folder = argv_for(runner.settings, runner.flags, stage, d, job, got.knobs, d / "stages" / "a_name")[1].name
    note = f"Round {_round(c)}: “{p['title']}” is applied, and the draft {folder} shows it."
    return Choice(got.knobs, note, got.extra, got.saved)


def last_word(d: Path, c: Json) -> str | None:
    """Why the rounds ended when every step ran: the last look's verdict, or the cap."""
    _, answer = _last_look(d, c)
    ready = _ready(answer)
    if ready is not None:
        return ready.reason
    n = sum(s["stage"] == "look" for s in c["steps"])
    said = _verdict(answer).get("note")
    looks = "One look was" if n == 1 else f"{n} looks were"
    return f"{looks} the cap." + (f" Claude still sees: {said}" if said else "")


ROUNDS: dict[str, Callable[..., Any]] = {
    "as_it_stands": as_it_stands,
    "next_look": next_look,
    "next_change": next_change,
}
CHOOSERS.update(ROUNDS)
