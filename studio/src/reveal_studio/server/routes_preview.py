"""The look a changed setting gets by itself (the editor's switch "live", 2026-12-27); spliced into server/routes.ROUTES
before the two fallback rows.

  POST /api/jobs/<id>/work/preview {keys, at}

`keys` are the ids of the changes the page just stored, as `GET .../work` names them (`plan:/timeline/1/n`), the newest
last; empty after a change was taken back. `at` is the playhead's place in the clip, 0 to 1. The effective state decides
what is shown, and the answer says it in `what`:

- `have`: a clip of this job holds these settings already: {clip: {kind, name}}. Nothing runs.
- `draft`: a draft of the whole clip was started (a pair, about 3 s): {record, clip}.
- `part`: a draft of the changed leg alone was started (a loop, about 5 s): {record, clip, steps, left_out}.
- `frames`: the frames to ask `director/frames` for: {n, frames: [{frame, of}]}, `of` playhead, start, middle or end.
- `wait`: only his press can show it: {why}, one of WAITS; the sentence is the hint `preview.<why>`.

A run started here is a normal draft with `preview: true` in its record and `preview_` before its name. It takes no
pending change and no stage's settings start from it (jobs/work.py), and since it always has a draft's size the review
page, which lists full renders, never shows it. When it ends, its record says in `same` whether it is byte for byte the
clip before it, and the job's older previews are cleared (jobs/takes.py). One run at a time: while a render of the job
runs, the answer is `wait`, `busy`. The page holds back a newer change until the last look has ended and asks for the
newest one only (js/live.js).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, md5_file
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import load_job
from reveal_studio.jobs.takes import PREFIX
from reveal_studio.jobs.work import cut_plan, effective
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.choosers import prepare, start
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.timeline import timeline_view

if TYPE_CHECKING:
    from reveal_studio.runner.process import Runner
    from reveal_studio.server.handler import Handler

LONG = 480
"""A preview's long side in px: a draft's size."""
WAITS = ("whole", "length", "parts", "several", "alone", "step", "busy")
"""Why a change shows on his press only: it acts on the whole clip; it is a length, which the timeline shows already;
the parts themselves changed; several of them did at once ("20 % faster"); the leg plays or cuts its neighbours'
frames; the setting is an earlier step's; a render of this job is running."""
LEG = re.compile(r"plan:/timeline/(\d+)/(\w+)")
RUNNING = ("running", "cancelling")


def _wait(why: str) -> Json:
    return {"what": "wait", "why": why}


def look_at(settings: Settings, d: Path, job: Json, keys: list[str], at: float) -> Json:
    """What a look at these changes is: {what: draft}, {what: part, steps}, {what: frames, ...} or {what: wait, why}."""
    key = keys[-1] if keys else ""
    flow = str(job["flow"])
    if key.startswith("knob:") and not key.startswith("knob:render."):
        return _wait("step")
    if flow == "pair":
        return {"what": "draft"}
    if flow == "director":
        return _frames_of(settings, d, job, key, at)
    if flow == "sequence":  # a trim, a hold, an item more: the timeline has it already
        return _wait("length")
    return _leg_of(settings, d, job, keys) if flow == "loop" else _wait("whole")


def _leg_of(settings: Settings, d: Path, job: Json, keys: list[str]) -> Json:
    """The changed leg of a loop, when one leg changed and it can stand alone."""
    key = keys[-1] if keys else ""
    if len({m.group(1) for k in keys if (m := LEG.match(k))}) > 1:
        return _wait("several")
    if key in ("plan:/timeline", "plan:/effects", "plan:"):
        return _wait("parts")
    m = LEG.match(key)
    plan = effective(settings, d, job)["plan"]
    if not m or not plan:
        return _wait("whole")
    i = int(m.group(1))
    if i >= len(plan["timeline"]):
        return _wait("parts")
    if "key" in plan["timeline"][i]:
        return _wait("length" if m.group(2) == "hold" else "parts")
    try:
        cut_plan(plan, [i])
    except StudioError:
        return _wait("alone")
    return {"what": "part", "steps": [i]}


def _frames_of(settings: Settings, d: Path, job: Json, key: str, at: float) -> Json:
    """The frame under the playhead and one of the changed beat: its middle, or the end that moved when the playhead
    stands on the middle."""
    if key in ("knob:render.seconds", "knob:render.fps"):
        return _wait("length")
    model = timeline_view(settings, d, job)
    n = int(model["frames"])
    rows = [{"frame": round(at * (n - 1)), "of": "playhead"}]
    name = re.sub(r"\[\d+\]$", "", key.removeprefix("set:render."))
    clips = next(t for t in model["tracks"] if t["id"] == "clips")["items"]
    pointer = key.removeprefix("plan:")
    beat = next(
        (
            it
            for it in clips
            if name in it["select"]["keys"] or (key.startswith("plan:") and pointer.startswith(it["select"]["pointer"]))
        ),
        None,
    )
    if beat:
        a, z = min(int(beat["a"]), n - 1), max(0, min(int(beat["b"]), n) - 1)
        places = [((a + z) // 2, "middle"), (a, "start") if key.endswith("[0]") else (z, "end")]
        rows += [{"frame": f, "of": of} for f, of in places if f != rows[0]["frame"]][:1]
    return {"what": "frames", "n": n, "frames": rows}


def made_before(settings: Settings, d: Path, knobs: Json) -> Json | None:
    """The newest clip of the job that a render with these settings made, its name and its size aside, with the script
    as it is now."""
    want = {k: v for k, v in knobs.items() if k not in ("name", "draft")}
    for r in reversed(records(d)):
        held = {k: v for k, v in (r.get("knobs") or {}).items() if k not in ("name", "draft")}
        if r["stage"] != "render" or r["state"] != "done" or r.get("part") or held != want:
            continue
        script = settings.root / r["argv"][1]
        if (settings.root / r["out_final"]).is_dir() and script.is_file() and md5_file(script) == r["script_md5"]:
            return _clip(r)
    return None


def _clip(rec: Json) -> Json:
    return {"kind": "draft" if (rec.get("knobs") or {}).get("draft") else "full", "name": Path(rec["out_final"]).name}


def preview(runner: Runner, d: Path, job: Json, body: Json) -> tuple[int, Json]:
    keys, at = _asked(body)
    look = look_at(runner.settings, d, job, keys, at)
    if look["what"] == "wait":
        return 200, look
    with runner.starting(d):
        if any(r["stage"] == "render" and r["state"] in RUNNING for r in records(d)):
            return 200, _wait("busy")
        if look["what"] == "frames":
            return 200, look
        stage = stage_def(job["flow"], "render")
        choice = prepare(runner, d, job, stage, {"draft": LONG, "steps": look.get("steps"), "name": ""}, prefix=PREFIX)
        have = made_before(runner.settings, d, choice.knobs) if look["what"] == "draft" else None
        if have:
            return 200, {"what": "have", "clip": have}
        rec = start(runner, d, job, stage, choice, {"preview": True})
    part = rec.get("part") or {}
    left = {"left_out": part.get("left_out") or []} if part else {}
    return 202, {**look, "record": rec["id"], "clip": _clip(rec), "warnings": rec["warnings"], **left}


def _asked(body: Json) -> tuple[list[str], float]:
    keys: Any = body.get("keys", [])
    if not isinstance(keys, list) or not all(isinstance(k, str) for k in keys):
        raise StudioError("keys lists the ids of changes, such as knob:render.seconds", 400, {"field": "keys"})
    at: Any = body.get("at", 0)
    if isinstance(at, bool) or not isinstance(at, int | float) or not 0 <= at <= 1:
        raise StudioError("at is a place in the clip, from 0 to 1", 400, {"field": "at"})
    return keys, float(at)


def post_preview(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(*preview(h.app.runner, d, job, body))


ROUTES: list[Route] = [_r("POST", JOB + r"/work/preview$", post_preview)]
