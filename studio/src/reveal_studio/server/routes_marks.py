"""The marks' routes, for a job of any flow (2026-12-27); spliced into server/routes.ROUTES before the two fallbacks.

GET  /api/jobs/<id>/marks                  the marks, the colours, the meanings, and each photo's size and visible part
POST /api/jobs/<id>/marks                  a stroke: {on, size, colour, label, meaning, tool, strokes: [{pts, r, not}],
                                           mark, engine, tolerance} -> {mark, too_much, marks};
                                           201 for a new mark, 200 when
                                           `mark` names the one it goes on with; {mark, drop_last: true} takes the
                                           last stroke back
POST /api/jobs/<id>/marks/<mid>            {label, meaning, colour} -> {mark, marks}
POST /api/jobs/<id>/marks/<mid>/remove     -> {marks}
GET  /api/jobs/<id>/marks/<mid>/mask.png   the mask, 0 or 255 in one channel, at the photo's full size
GET  /api/jobs/<id>/marks/changes          what the marks would set: {changes, notes, annotations}; nothing is applied
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from reveal_studio.fs import Json
from reveal_studio.jobs.marks import edit_mark, load, mask_file, remove_mark, save_mark
from reveal_studio.jobs.store import load_job
from reveal_studio.media.pictures import frames_dir
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.marks import marks_changes_view, marks_view

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler

MARK = JOB + r"/marks/(m\d+)"
"""An id is m and a number, so `changes` is never one."""


def get_marks(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, marks_view(h.app.settings, d, job))


def post_marks(h: Handler, m: re.Match[str], body: Json) -> None:
    s = h.app.settings
    d, job = load_job(s, m.group(1))
    row = save_mark(s, d, job, body, lambda c: frames_dir(d, c))
    answer = {"mark": row, "too_much": row["too_much"], "marks": load(s, d, job)}
    h._send(200 if body.get("mark") else 201, answer)


def post_mark_edit(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    row = edit_mark(d, job, m.group(2), body)
    h._send(200, {"mark": row, "marks": load(h.app.settings, d, job)})


def post_mark_remove(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    remove_mark(d, job, m.group(2))
    h._send(200, {"marks": load(h.app.settings, d, job)})


def get_mark_mask(h: Handler, m: re.Match[str], body: Json) -> None:
    d, _job = load_job(h.app.settings, m.group(1))
    h._file(mask_file(d, m.group(2)))


def get_marks_changes(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, marks_changes_view(h.app.settings, d, job))


ROUTES: list[Route] = [
    _r("GET", JOB + r"/marks$", get_marks),
    _r("GET", JOB + r"/marks/changes$", get_marks_changes),
    _r("GET", MARK + r"/mask\.png$", get_mark_mask),
    _r("POST", JOB + r"/marks$", post_marks),
    _r("POST", MARK + r"$", post_mark_edit),
    _r("POST", MARK + r"/remove$", post_mark_remove),
]
