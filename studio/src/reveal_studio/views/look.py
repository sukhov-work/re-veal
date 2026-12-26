"""The second look as the page reads it: whether a run can start on this laptop, and each request's newest run.

GET /api/jobs/<id> `look`:

  {"off": "" | why no run can start (the page then keeps the sentence for a session),
   "runs": [{"id", "request", "model", "state", "started", "wall_s", "reason", "log_bytes", "progress", "line"}]}

One entry per request that a run was started for, in start order. `progress` and `line`, the transcript's last plain
line, are read while the run lives. The page reads the whole transcript from the file route, stages/<id>/log.txt, by
byte ranges; `log_bytes` tells it when there is more to read.
"""

from __future__ import annotations

from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.fs import Json, tail_lines
from reveal_studio.jobs.records import progress_of
from reveal_studio.runner.argv_common import no_claude


def last_line(rec_dir: Path) -> str:
    """The newest line of the transcript that is not the progress count."""
    rows = [ln for ln in tail_lines(rec_dir / "log.txt", 40) if ln.strip() and not ln.startswith("PROGRESS ")]
    return rows[-1].removeprefix("> ") if rows else ""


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
    return {"off": no_claude(settings), "runs": runs}
