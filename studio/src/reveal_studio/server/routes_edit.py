"""The editor's routes (2026-12-27): the job's working state, its chain and the clip he keeps. Spliced into
server/routes.ROUTES after the shared rows and before the fallbacks, as a flow's list is.

- GET /api/jobs/<id>/work: the base, the pending changes, the effective state and its warnings (jobs/work.py).
- POST .../work/changes {changes, by, proposal, force}: checks and stores; one bad change refuses the whole body.
- POST .../work/discard {all: true} or {keys: [...]}; POST .../work/base {kind, name, discard}: go on from a clip.
- POST .../work/render {stage, draft, steps, name}: one run of the effective state (runner/choosers.py prepare).
- POST .../chain {kind, caps}, POST .../chain/cancel and POST .../chain/resume, his press on a paused one
  (runner/chain.py).
- POST .../keep {kind, name}: a picks file with that clip as the best and acceptable (jobs/grades.py).
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.jobs.grades import keep_clip
from reveal_studio.jobs.store import load_job
from reveal_studio.jobs.work import add_changes, base_on, discard, work_view
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.chain import cancel_chain, resume_chain, start_chain
from reveal_studio.runner.choosers import run_now
from reveal_studio.runner.tables import settled
from reveal_studio.server.route import JOB, Route, _r

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler


def get_work(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, work_view(h.app.settings, d, job))


def post_changes(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    view = add_changes(h.app.settings, d, job, body, coerce)
    settled(h.app.settings, view, str(body.get("by") or "owner"))
    h._send(200, view)


def post_discard(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, discard(h.app.settings, d, job, body))


def post_base(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, base_on(h.app.settings, d, job, body))


def post_work_render(h: Handler, m: re.Match[str], body: Json) -> None:
    """Answers what the run route answers, with the knobs the run got and, for some steps alone, its `part`."""
    d, job = load_job(h.app.settings, m.group(1))
    stage = stage_def(job["flow"], str(body.get("stage") or "render"))
    given = {k: body.get(k) for k in ("draft", "name", "steps")}
    if not isinstance(given["draft"] or 0, int):
        raise StudioError("draft is 0 or a long edge in px", 400)
    rec = run_now(h.app.runner, d, job, stage, given)
    answer = {k: rec.get(k) for k in ("state", "argv", "warnings", "knobs", "part")}
    h._send(202, {"record": rec["id"], **answer})


def post_chain(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(202, start_chain(h.app.runner, d, job, body))


def post_chain_cancel(h: Handler, m: re.Match[str], body: Json) -> None:
    d, _job = load_job(h.app.settings, m.group(1))
    h._send(200, cancel_chain(h.app.runner, d))


def post_chain_resume(h: Handler, m: re.Match[str], body: Json) -> None:
    d, _job = load_job(h.app.settings, m.group(1))
    h._send(202, resume_chain(h.app.runner, d))


def post_keep(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, keep_clip(h.app.settings, d, job, body))


ROUTES: list[Route] = [
    _r("GET", JOB + r"/work$", get_work),
    _r("POST", JOB + r"/work/changes$", post_changes),
    _r("POST", JOB + r"/work/discard$", post_discard),
    _r("POST", JOB + r"/work/base$", post_base),
    _r("POST", JOB + r"/work/render$", post_work_render),
    _r("POST", JOB + r"/chain$", post_chain),
    _r("POST", JOB + r"/chain/cancel$", post_chain_cancel),
    _r("POST", JOB + r"/chain/resume$", post_chain_resume),
    _r("POST", JOB + r"/keep$", post_keep),
]
