"""The editor's timeline, for a job of any flow; spliced into server/routes.ROUTES before the two fallback rows.

  GET  /api/jobs/<id>/timeline?kind=&name=   the model (views/timeline.py): for the render `kind` and `name` name, else
                                             for the job's effective state. It carries the flow's slider ranges and the
                                             table of what a setting acts on under `tables`.
  POST /api/jobs/<id>/timeline/op            one structure edit of a loop plan, {op, item, args}, stored as a pending
                                             change; answers {changes, item, note, stored, work}

The two tables ride on this route and not on GET /api/registry, whose keys tests/test_views.py pins as a set.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlsplit

from reveal_studio.fs import Json
from reveal_studio.jobs.store import load_job
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.timeline import timeline_op, timeline_view

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler


def get_timeline(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    asked = {k: v[-1] for k, v in parse_qs(urlsplit(h.path).query).items()}
    h._send(200, timeline_view(h.app.settings, d, job, asked.get("kind"), asked.get("name")))


def post_timeline_op(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, timeline_op(h.app.settings, d, job, body))


ROUTES: list[Route] = [
    _r("GET", JOB + r"/timeline$", get_timeline),
    _r("POST", JOB + r"/timeline/op$", post_timeline_op),
]
