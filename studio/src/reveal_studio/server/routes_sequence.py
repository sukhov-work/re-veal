"""The sequence flow's routes (2026-12-27); spliced into server/routes.ROUTES before the two fallback rows.

  POST /api/jobs/<id>/sequence/add {files, after}   puts picked photos and clips into the sequence after the item that
                                                    `after` names, as one pending change, and reads the new ones;
                                                    answers {changes, item, note, stored, work, reading}

A new sequence is POST /api/jobs {flow: "sequence", files: [path, …], seq}, and its list is changed through
POST …/timeline/op (`remove`, `move`) and …/work/changes, as every flow's plan is.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.jobs.store import load_job
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.sequence import add_items

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler


def post_add(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    if job["flow"] != "sequence":
        raise StudioError(f"a {job['flow']} job has no sequence to add to", 400)
    h._send(200, add_items(h.app.runner, d, job, body))


ROUTES: list[Route] = [_r("POST", JOB + r"/sequence/add$", post_add)]
