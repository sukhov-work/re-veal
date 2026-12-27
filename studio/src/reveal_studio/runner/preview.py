"""Single frames of a director clip, without the clip (2026-12-27).

director_render.py computes a frame from its own time alone, so `--frames 45` writes the picture that frame 45 of the
whole draft would hold, in 2 to 5 s in place of 10 to 19 s. The editor asks for one after a changed setting.

What is rendered is the job's effective state (jobs/work.py: the base plan and the last run's settings with the pending
changes applied), or what the body names in its place. A picture is kept under cache/frames/<key>/, the key a hash of
the plan, the settings, the length, the size, the layer tables and the renderer, so the same question is answered from
disk. The argv and what the renderer said stand beside the pictures in run.json. A cache is derived: no record is made,
nothing is a candidate, and the folder may be deleted.

One preview at a time per job. A question that waited while a newer one came is not rendered: it is answered 409 with
`superseded`, which is what a dragged slider needs.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, md5_file, read_json, rel, write_json
from reveal_studio.jobs.changes import set_value
from reveal_studio.jobs.takes import KEEP_PREVIEWS
from reveal_studio.jobs.work import effective
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.argv import coerce, script_rel
from reveal_studio.runner.argv_director import (
    MIN_FRAMES,
    check_pair,
    check_set,
    concept_of,
    director_plan,
    roots_flags,
    roots_of,
)
from reveal_studio.runner.argv_director import set_flags as set_flags_of

LONG = 480
"""The long side in px: a draft's size, which the measured times are of."""
LONGEST = 960
MOST = 9
"""The most frames of one question; nine take about as long as half a draft."""
LIMIT_S = 180.0
KEY_RE = re.compile(r"[0-9a-f]{16}")
LOCKS: dict[str, threading.Lock] = {}
NEWEST: dict[str, int] = {}
_COUNT = threading.Lock()


def _numbers(body: Json, n: int) -> list[int]:
    got = body.get("frames")
    ok = isinstance(got, list) and got and all(isinstance(x, int) and not isinstance(x, bool) for x in got)
    if not ok:
        raise StudioError("frames is a list of frame numbers, such as [45]", 400, {"field": "frames"})
    frames = sorted(set(got or []))
    if len(frames) > MOST:
        raise StudioError(f"a preview renders {MOST} frames at most, not {len(frames)}", 400, {"field": "frames"})
    if frames[0] < 0 or frames[-1] > n - 1:
        raise StudioError(f"the clip has the frames 0 to {n - 1}", 400, {"field": "frames"})
    return frames


def _state(settings: Settings, d: Path, job: Json, body: Json) -> tuple[Json, Json]:
    """The plan and the render's settings: the effective ones, each replaced by what the body names."""
    state = effective(settings, d, job)
    given = {k: body[k] for k in ("concept", "seconds", "fps", "set") if body.get(k) is not None}
    if not isinstance(given.get("set") or {}, dict):
        raise StudioError("set is an object of --set keys", 400, {"field": "set"})
    typed = coerce(stage_def("director", "render"), given)
    knobs = {**state["knobs"]["render"], **{k: typed[k] for k in given}}
    plan = state["plan"]
    if body.get("plan"):
        _, plan = director_plan(settings, d, body["plan"])
    if not isinstance(plan, dict):
        raise StudioError("this job has no director plan yet: make one from your marks, or ask the director", 409)
    return {k: v for k, v in plan.items() if k != "provenance"}, knobs


def _long(body: Json) -> int:
    v = body.get("max_long", LONG)
    if not isinstance(v, int) or isinstance(v, bool) or not 160 <= v <= LONGEST:
        raise StudioError(f"max_long is a size from 160 to {LONGEST} px", 400, {"field": "max_long"})
    return v


def preview_frames(settings: Settings, d: Path, job: Json, body: Json) -> Json:
    """POST /api/jobs/<id>/director/frames: {key, n, frames: [{frame, url, made}], seconds, argv, same}. `n` is the
    clip's number of frames; `seconds` what this answer took to render, 0 when every picture was on disk; `same` whether
    the pictures equal those of the question before (null when it asked for other frames)."""
    plan, knobs = _state(settings, d, job, body)
    check_pair(plan, job)
    concept = concept_of(plan, Path("the effective plan"), knobs.get("concept"))
    check_set(knobs, concept)
    for key, v in (body.get("set") or {}).items():
        set_value(concept, key, v)  # as a stored change is checked
    seconds, fps = float(knobs.get("seconds") or 3.0), int(knobs.get("fps") or 30)
    n = round(seconds * fps)
    if n < MIN_FRAMES:
        raise StudioError(f"{seconds:g} s at {fps} fps is {n} frames; a clip has {MIN_FRAMES} or more", 400)
    frames, long_side = _numbers(body, n), _long(body)
    with _COUNT:
        mine = NEWEST[str(d)] = NEWEST.get(str(d), 0) + 1
    with LOCKS.setdefault(str(d), threading.Lock()):
        if NEWEST[str(d)] != mine:
            raise StudioError("a newer preview was asked for while this one waited", 409, {"superseded": True})
        roots = roots_of(settings, d, job, concept, knobs.get("set") or {})
        parts = [plan, concept["id"], knobs.get("set") or {}, seconds, fps, long_side, str(roots.layers)]
        parts.append(md5_file(settings.director_render))
        key = hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:16]
        folder = d / "cache" / "frames" / key
        missing = [i for i in frames if not (folder / f"f{i:04d}.png").is_file()]
        took, argv = 0.0, list((read_json(folder / "run.json") or {}).get("argv") or [])
        if missing:
            folder.mkdir(parents=True, exist_ok=True)
            write_json(folder / "plan.json", plan)
            argv = [
                str(settings.python),
                script_rel(settings, "director_render"),
                rel(folder / "plan.json", settings.root),
                rel(folder / "part", settings.root),
                "--concept",
                str(concept["id"]),
                "--max-long",
                str(long_side),
                "--seconds",
                str(seconds),
                "--fps",
                str(fps),
                *set_flags_of(stage_def("director", "render"), knobs),
                "--frames",
                ",".join(str(i) for i in missing),
                *roots_flags(settings, roots),
            ]
            took = _render(settings, argv, folder, missing)
        same = _same_as_before(d, folder, frames)
        _clear(d)
    url = f"/api/jobs/{job['id']}/file/{folder.relative_to(d)}"
    rows = [{"frame": i, "url": f"{url}/f{i:04d}.png", "made": i in missing} for i in frames]
    return {"key": key, "n": n, "frames": rows, "seconds": took, "argv": argv, "same": same}


def _asked(d: Path) -> list[Path]:
    """The folders of the questions answered so far, the newest last. The decoded clips lie beside them under names
    with a kind in front, and are none."""
    rows = [p for p in (d / "cache" / "frames").iterdir() if KEY_RE.fullmatch(p.name) and (p / "run.json").is_file()]
    return sorted(rows, key=lambda p: (p / "run.json").stat().st_mtime_ns)


def _same_as_before(d: Path, folder: Path, frames: list[int]) -> bool | None:
    """Whether every picture equals the one of the question before; None when that one did not hold these frames."""
    before = [p for p in _asked(d) if p != folder][-1:]
    names = [f"f{i:04d}.png" for i in frames]
    if not before or not all((before[0] / x).is_file() for x in names):
        return None
    return all(md5_file(before[0] / x) == md5_file(folder / x) for x in names)


def _clear(d: Path) -> None:
    """The five newest questions of a job stay on disk, as its previews do (jobs/takes.py)."""
    for p in _asked(d)[:-KEEP_PREVIEWS]:
        shutil.rmtree(p, ignore_errors=True)


def _render(settings: Settings, argv: list[str], folder: Path, frames: list[int]) -> float:
    """Runs the renderer and moves its pictures into the folder; a failure is its last line."""
    part = folder / "part"
    shutil.rmtree(part, ignore_errors=True)
    env: dict[str, str] = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    t0 = time.time()
    code: Any = None
    try:
        # 2026-12-27: S603: the argv is a list of the studio's own words and paths of the job
        p = subprocess.run(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=LIMIT_S,
            cwd=str(settings.root),
            env=env,
        )
        code, said = p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        said = f"stopped after {LIMIT_S:g} s"
    took = round(time.time() - t0, 2)
    write_json(folder / "run.json", {"argv": argv, "exit_code": code, "wall_s": took, "log": said[-4000:]})
    names = [f"f{i:04d}.png" for i in frames]
    if code != 0 or not all((part / x).is_file() for x in names):
        shutil.rmtree(part, ignore_errors=True)
        last = ([x for x in said.splitlines() if x.strip()] or ["no output"])[-1]
        log(f"preview: exit {code}: {last}")
        raise StudioError(f"the preview did not render: {last[-300:]}", 409)
    for x in names:
        os.replace(part / x, folder / x)
    shutil.rmtree(part, ignore_errors=True)
    return took
