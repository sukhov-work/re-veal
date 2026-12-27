"""The proposals' routes (2026-12-27), spliced into server/routes.ROUTES beside the editor's.

- GET /api/jobs/<id>/proposals: every proposal with its state and its changes in words (views/proposals.py).
- POST .../proposals/<pid>/apply {render: true | false}: stores the changes as pending ones; with `render` it starts
  what shows them, a 480 px draft or the steps the proposal names (runner/improve.py show_proposal). Answers the
  proposals, the work view, and `run` {record, chain, state, part, note}, or `not_started` with the reason when the
  changes are stored and the run was refused. A switch to another flow answers `technique` {job, ...}: the job to open.
- POST .../proposals/<pid>/dismiss: the card is put away; the answer keeps it.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.jobs.proposals import apply_proposal, dismiss_proposal, proposal_named
from reveal_studio.jobs.store import load_job
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.chain import CAPS
from reveal_studio.runner.improve import show_proposal
from reveal_studio.runner.tables import settled
from reveal_studio.server.route import JOB, Route, _r
from reveal_studio.views.proposals import proposals_view

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler

ONE = JOB + r"/proposals/([A-Za-z0-9_.-]+)"


def get_proposals(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, proposals_view(h.app.settings, d, job, coerce, CAPS))


def post_apply(h: Handler, m: re.Match[str], body: Json) -> None:
    settings = h.app.settings
    d, job = load_job(settings, m.group(1))
    p = proposal_named(settings, d, job, m.group(2), coerce)
    view = apply_proposal(settings, d, job, p, coerce)
    settled(settings, view, "director")
    out: Json = {"work": view, "technique": view.get("technique"), "run": None, "not_started": ""}
    if body.get("render") is True and (out["technique"] or {"job": job["id"]})["job"] == job["id"]:
        try:
            out["run"] = show_proposal(h.app.runner, d, job, p)
        except StudioError as e:  # the changes are stored, and the page says both
            out["not_started"] = str(e)
    h._send(200, {**proposals_view(settings, d, job, coerce, CAPS), **out})


def post_dismiss(h: Handler, m: re.Match[str], body: Json) -> None:
    settings = h.app.settings
    d, job = load_job(settings, m.group(1))
    dismiss_proposal(d, proposal_named(settings, d, job, m.group(2), coerce))
    h._send(200, proposals_view(settings, d, job, coerce, CAPS))


ROUTES: list[Route] = [
    _r("GET", JOB + r"/proposals$", get_proposals),
    _r("POST", ONE + r"/apply$", post_apply),
    _r("POST", ONE + r"/dismiss$", post_dismiss),
]
