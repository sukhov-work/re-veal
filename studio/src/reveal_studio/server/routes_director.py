"""The director flow's routes (builder D), spliced into server/routes.ROUTES after the shared rows and before the two
fallback rows, so a row here answers before the fallbacks' 404.

- GET /api/pairs: the fixture pairs a director plan names, with their plans and each photo's layer and matte status.
- GET /api/plans/director/<stem>: a frozen director plan as the plan panel reads it (views/director.plan_view).
- GET /api/jobs/<id>/director/plans/<name>: a plan saved in a director job, in the same shape.
- GET /api/jobs/<id>/overlay/<A|B>/<kind>.png: an overlay of the layer table, kinds base, elements, disparity and
  matte_<id>, cached under the job's cache/overlays/ (media/overlays.py).
- GET /api/jobs/<id>/thumb/canvas/<A|B>: the latest resolve's canvas as a thumbnail, for the import tile.
- POST /api/jobs/<id>/director/tables: the layer tables of the marks as they are now, made when they changed
  (runner/tables.py): {made, key, canvas, crop, first_id, marks, skipped}.
- POST /api/jobs/<id>/director/plan_from_marks, body {name}: the plan the marks decide by rule, saved in the job
  (jobs/marks_plan.py); 409 with the reason and `undecided` when they decide none.
- POST /api/jobs/<id>/director/frames, body {frames, plan, concept, set, seconds, fps, max_long}: single frames of the
  effective plan as pictures (runner/preview.py); only `frames` is needed.

A job route loads its job first and refuses (400) a job of another flow.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.jobs.store import load_job
from reveal_studio.media.overlays import overlay_png
from reveal_studio.media.pictures import thumb_path
from reveal_studio.runner.preview import preview_frames
from reveal_studio.runner.tables import ensure_tables, plan_from_marks
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.director import director_view, pairs_view, plan_view

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler


def _director_job(h: Handler, jid: str) -> tuple[Path, Json]:
    d, job = load_job(h.app.settings, jid)
    if job.get("flow") != "director":
        raise StudioError(f"{jid} is a {job.get('flow')} job; this route serves director jobs", 400)
    return d, job


def get_pairs(h: Handler, m: re.Match[str], body: Json) -> None:
    h._send(200, pairs_view(h.app.settings))


def get_director_plan(h: Handler, m: re.Match[str], body: Json) -> None:
    h._send(200, plan_view(h.app.settings, None, f"frozen:{m.group(1)}"))


def get_job_director_plan(h: Handler, m: re.Match[str], body: Json) -> None:
    d, _job = _director_job(h, m.group(1))
    h._send(200, plan_view(h.app.settings, d, f"job:{m.group(2)}"))


def get_overlay(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _director_job(h, m.group(1))
    side, kind = m.group(2), m.group(3)
    if kind == "disparity" and not director_view(h.app.settings, d, job)["photos"][side]["disparity"]:
        raise StudioError("a table made from your marks holds no depth: there is no disparity to show", 404)
    h._file(overlay_png(h.app.settings, d, job, m.group(2), m.group(3)), cacheable=True)


def get_canvas_thumb(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _director_job(h, m.group(1))
    h._file(thumb_path(h.app.settings, d, job, "canvas", m.group(2)), cacheable=True)


def post_tables(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _director_job(h, m.group(1))
    t = ensure_tables(h.app.settings, d, job)
    held = {k: t.doc.get(k) for k in ("canvas", "crop", "first_id", "marks", "skipped")}
    h._send(200, {"made": t.made, "key": t.folder.name, **held})


def post_plan_from_marks(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _director_job(h, m.group(1))
    h._send(201, plan_from_marks(h.app.settings, d, job, body.get("name")))


def post_frames(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _director_job(h, m.group(1))
    h._send(200, preview_frames(h.app.settings, d, job, body))


ROUTES: list[Route] = [
    _r("GET", r"^/api/pairs$", get_pairs),
    _r("GET", r"^/api/plans/director/([^/]+)$", get_director_plan),
    _r("GET", JOB + r"/director/plans/([^/]+)$", get_job_director_plan),
    _r("GET", JOB + r"/overlay/(A|B)/([^/]+)\.png$", get_overlay),
    _r("GET", JOB + r"/thumb/canvas/(A|B)$", get_canvas_thumb),
    _r("POST", JOB + r"/director/tables$", post_tables),
    _r("POST", JOB + r"/director/plan_from_marks$", post_plan_from_marks),
    _r("POST", JOB + r"/director/frames$", post_frames),
]
