"""The align flow's routes, spliced into server/routes.ROUTES after the shared rows and before the two fallback rows.

  GET  /api/jobs/<id>/align                    the align view (views/align.py)
  GET  /api/jobs/<id>/align/mask/<mode>.png    the change mask as a transparent PNG at the preview's size
  GET  /api/jobs/<id>/align/cut/<export>/<view>/<fit or large>/<after.jpg, before.jpg or filled.png>
                                               a completed export's still cut to one of its three views
  GET  /api/jobs/<id>/annotations              the shapes drawn on the photos (jobs/annotations.py)
  POST /api/jobs/<id>/annotations              {"annotations": [...]}, the whole list; 400 with the reason

A job route loads its job first and answers 404 for a job of another flow. The request for a copied pair's catalogue
row goes through the shared POST /api/jobs/<id>/requests/import (jobs/grades.write_import_request).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.annotations import load, save
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.store import job_root, load_job
from reveal_studio.media.align import cut_picture, mask_overlay
from reveal_studio.registry.align import MODES
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.align import align_view
from reveal_studio.views.finish import view_rects

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler


def _align_job(h: Handler, jid: str) -> tuple[Path, Json]:
    d, job = load_job(h.app.settings, jid)
    if job.get("flow") != "align":
        raise StudioError(f"{jid} is a {job.get('flow')} job; this route serves align jobs", 404)
    return d, job


def get_align(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _align_job(h, m.group(1))
    h._send(200, align_view(h.app.settings, d, job))


def get_mask(h: Handler, m: re.Match[str], body: Json) -> None:
    _d, job = _align_job(h, m.group(1))
    mode = m.group(2)
    folder = job_root(h.app.settings, job) / "align" / mode
    if mode not in MODES or not folder.is_dir():
        raise StudioError(f"no alignment in the mode {mode} yet", 404)
    with h.app.runner.state_lock:  # a rerun replaces the folder under this lock (Runner.finalize)
        png = mask_overlay(folder, "change_mask.png")
    h._file(png, cacheable=True)


def get_cut(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _align_job(h, m.group(1))
    name, view, size, layer = m.group(2, 3, 4, 5)
    c = candidate(h.app.settings, d, job, "full", name)
    if c["stage"] != "finish":
        raise StudioError(f"{name} is a plain export: it has no views", 404)
    rect = view_rects(read_json(c["dir"] / "render.json"))[view]
    dest = d / "cache" / "cuts" / f"{name}_{(c['md5_mp4'] or 'x')[:8]}" / f"{view}_{size}_{layer}"
    h._file(cut_picture(c["dir"], layer, rect, size == "large", dest), cacheable=True)


def get_annotations(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _align_job(h, m.group(1))
    h._send(200, load(d, job))


def post_annotations(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = _align_job(h, m.group(1))
    h._send(200, {"ok": True, "annotations": save(d, job, body)})


ROUTES: list[Route] = [
    _r("GET", JOB + r"/align$", get_align),
    _r("GET", JOB + r"/align/mask/([a-z]+)\.png$", get_mask),
    _r("GET", JOB + r"/align/cut/([^/]+)/(full|real|4x5)/(fit|large)/(after\.jpg|before\.jpg|filled\.png)$", get_cut),
    _r("GET", JOB + r"/annotations$", get_annotations),
    _r("POST", JOB + r"/annotations$", post_annotations),
]
