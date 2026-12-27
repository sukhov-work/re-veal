"""The start screen's routes and the first cut's reason (2026-12-27); spliced into server/routes.ROUTES before the two
fallbacks.

GET /api/picked/<id>             what a pick holds: {name, stills: [{name, url}], count, sequences}. A photo is one
                                 still; a folder lists its JPGs, the first SHOWN of them, and the photo sets
                                 of an older run folder (`in/<name>/prep.json`)
                                 `url` is null for a format cv2 does not read (HEIC, RAW)
GET /api/picked/<id>/<n>.jpg     still n as a small picture; 404 for a format cv2 does not read
GET /api/jobs/<id>/choice        the recipe the clip was made with, and the others that fit (runner/first_cut.py)

A pick is named by the id that POST /api/pick answered with. The server keeps its path in memory (server/pick.py), so
these routes show what its own dialog returned since it started and nothing else: a path in a request is never read.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.jobs.store import list_stills, load_job
from reveal_studio.media.picked import small_picture
from reveal_studio.media.pictures import PHOTO_SUFFIXES
from reveal_studio.runner.first_cut import choice_view
from reveal_studio.server.pick import picked_path
from reveal_studio.server.route import JOB, Route, _r

if TYPE_CHECKING:
    from reveal_studio.server.handler import Handler

SHOWN = 12
"""How many stills of a folder get a picture; the count says how many there are."""


def _stills(p: Path) -> list[Path]:
    """The photos of a pick, as a job would take them."""
    try:
        return list_stills(p) if p.is_dir() else [p]
    except OSError:
        return []


def _sequences(p: Path) -> list[str]:
    """The photo sets an older run folder holds, by their folder under in/."""
    try:
        return sorted(f.parent.name for f in p.glob("in/*/prep.json"))
    except OSError:
        return []


def get_picked(h: Handler, m: re.Match[str], body: Json) -> None:
    p, stills = picked_path(m.group(1)), _stills(picked_path(m.group(1)))
    rows: list[Json] = []
    for i, s in enumerate(stills[:SHOWN]):
        shows = s.suffix.lower() in PHOTO_SUFFIXES
        rows.append({"name": s.name, "url": f"/api/picked/{m.group(1)}/{i}.jpg" if shows else None})
    sets = _sequences(p) if p.is_dir() else []
    h._send(200, {"name": p.name, "stills": rows, "count": len(stills), "sequences": sets})


def get_picked_photo(h: Handler, m: re.Match[str], body: Json) -> None:
    stills, i = _stills(picked_path(m.group(1))), int(m.group(2))
    pic = small_picture(stills[i]) if i < min(len(stills), SHOWN) else None
    if pic is None:
        raise StudioError("this format shows its picture after the first run", 404)
    h._send(200, pic, "image/jpeg")


def get_choice(h: Handler, m: re.Match[str], body: Json) -> None:
    d, job = load_job(h.app.settings, m.group(1))
    h._send(200, choice_view(d, job))


ROUTES: list[Route] = [
    _r("GET", r"^/api/picked/([A-Za-z0-9_-]+)$", get_picked),
    _r("GET", r"^/api/picked/([A-Za-z0-9_-]+)/(\d+)\.jpg$", get_picked_photo),
    _r("GET", JOB + r"/choice$", get_choice),
]
