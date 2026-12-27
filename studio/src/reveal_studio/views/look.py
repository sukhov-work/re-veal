"""The second look as the page reads it: whether a run can start on this laptop, and each request's newest run.

GET /api/jobs/<id> `look`:

  {"off": "" | why no run can start (the page then keeps the sentence for a session),
   "stamp": <changes when a proposal may have changed: an answer, a dismissal, the settings, a new clip>,
   "runs": [{"id", "request", "kind", "model", "usd", "state", "started", "wall_s", "reason", "log_bytes", "progress",
             "line"}]}

One entry per request that a run was started for, in start order. `progress` and `line`, the transcript's last plain
line, are read while the run lives. `kind` is `skeptic` for a look at clips and `plan` for a first plan; `usd` is the
run's cap. The page asks for the proposals (views/proposals.py) again when `stamp` is another one. The page reads the
whole transcript from the file route, stages/<id>/log.txt, by byte ranges; `log_bytes` tells it when there is more.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.fs import Json, tail_lines
from reveal_studio.jobs.proposals import FILE
from reveal_studio.jobs.records import progress_of
from reveal_studio.jobs.work import FILE as WORK
from reveal_studio.runner.argv_common import no_claude


def last_line(rec_dir: Path) -> str:
    """The newest line of the transcript that is not the progress count."""
    rows = [ln for ln in tail_lines(rec_dir / "log.txt", 40) if ln.strip() and not ln.startswith("PROGRESS ")]
    return rows[-1].removeprefix("> ") if rows else ""


def stamp_of(d: Path, recs: list[Json]) -> str:
    """The files a proposal's state is read from, by their times, and the runs that ended."""
    files = [d / FILE, d / WORK, d / "marks" / "marks.json", *sorted((d / "answers").glob("*.json"))]
    parts = [f"{f.name}:{f.stat().st_mtime_ns}" for f in files if f.is_file()]
    parts += [f"{r['id']}:{r['state']}" for r in recs if r["stage"] != "look"]
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:12]


def look_view(settings: Settings, d: Path, recs: list[Json]) -> Json:
    newest: dict[str, Json] = {}
    for r in recs:
        if r["stage"] == "look":
            request = str((r.get("knobs") or {}).get("request"))
            newest.pop(request, None)  # so that a second attempt stands where it started
            newest[request] = r
    runs = []
    for request, r in newest.items():
        live = r["state"] in ("running", "cancelling")
        rec_dir = d / "stages" / r["id"]
        runs.append(
            {
                "id": r["id"],
                "request": request,
                "kind": request.partition("_")[0],
                "usd": (r.get("knobs") or {}).get("usd"),
                "model": (r.get("knobs") or {}).get("model"),
                "state": r["state"],
                "started": r["started"],
                "wall_s": r.get("wall_s"),
                "reason": r.get("reason"),
                "log_bytes": log.stat().st_size if (log := rec_dir / "log.txt").is_file() else 0,
                "progress": progress_of(rec_dir) if live else None,
                "line": last_line(rec_dir) if live else "",
            }
        )
    return {"off": no_claude(settings), "stamp": stamp_of(d, recs), "runs": runs}
