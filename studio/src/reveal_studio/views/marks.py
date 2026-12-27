"""The marks of a job as the page draws them (GET /api/jobs/<id>/marks), and what they would set (GET marks/changes).
Both read only: a job without marks gets no file."""

from __future__ import annotations

from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.marks import load
from reveal_studio.jobs.marks_changes import changes_from_marks
from reveal_studio.jobs.marks_space import DIRECTOR_LONG, covers, still_on
from reveal_studio.jobs.store import prep_dir
from reveal_studio.jobs.work import effective
from reveal_studio.media.marks import photo_sizes
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.marks import COLOURS, ENGINES, MEANINGS, TOOLS


def marks_view(settings: Settings, d: Path, job: Json) -> Json:
    """{marks, palette, meanings, tools, engines, photos}. `photos` holds one row per photo of the job: `on`, `size`
    ([w, h] after EXIF, null when nothing here reads the photo, which then takes no mark) and `crop`, the part a render
    shows: four corners, clockwise from the top left, in the photo's pixels; null when the whole photo is shown or the
    part is not known yet."""
    sizes = photo_sizes(settings, d, job)
    crops = _crops(settings, d, job, sizes)
    rows = job.get("inputs") or []
    return {
        "marks": load(settings, d, job),
        "palette": COLOURS,
        "meanings": [{**m, "what": HINTS[m["hint"]]["what"]} for m in MEANINGS],
        "tools": list(TOOLS),
        "engines": list(ENGINES),
        "photos": [
            {
                "on": {"kind": "photo", "index": i, "role": r.get("role"), "name": r.get("name")},
                "size": sizes[i],
                "crop": crops[i],
            }
            for i, r in enumerate(rows)
        ],
    }


def _crops(settings: Settings, d: Path, job: Json, sizes: list[list[int] | None]) -> list[list[list[float]] | None]:
    """The part of each photo that a render of this job shows."""
    if job["flow"] == "loop":
        prep = read_json(prep_dir(settings, job) / "prep.json")
        stills = [still_on(prep, i) for i in range(len(sizes))]
        return [s.corners() if s else None for s in stills]
    if job["flow"] not in ("pair", "director") or len(sizes) != 2 or None in sizes:
        return [None] * len(sizes)
    long, policy = DIRECTOR_LONG, "finish"
    if job["flow"] == "pair":
        knobs = effective(settings, d, job)["knobs"]["render"]
        long, policy = int(knobs["draft"] or knobs["max_long"]), str(knobs["canvas"])
    a, b = sizes
    whole = [[[0.0, 0.0], [w, 0.0], [w, h], [0.0, h]] for w, h in (a or [], b or [])]
    corners = [c.corners() for c in covers(a or [], b or [], long, policy)]
    return [None if c == w else c for c, w in zip(corners, whole, strict=True)]


def marks_changes_view(settings: Settings, d: Path, job: Json) -> Json:
    return changes_from_marks(settings, d, job, photo_sizes(settings, d, job))
