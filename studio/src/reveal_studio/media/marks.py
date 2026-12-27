"""The size of a photo no file on disk states yet, for the marks (2026-12-27): decoded once per server, never written.

`GET marks` writes nothing into a job, so the size of a photo the page has not opened is measured in memory here;
jobs/marks.py `known_sizes` answers from the job's files first.
"""

from __future__ import annotations

import threading
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log
from reveal_studio.jobs.marks import developed, known_sizes
from reveal_studio.media.pictures import PHOTO_SUFFIXES

_measured: dict[tuple[str, int, int], list[int] | None] = {}
"""[w, h] by the file's path, bytes and mtime; None for a file cv2 does not read."""
_lock = threading.Lock()


def photo_sizes(settings: Settings, d: Path, job: Json) -> list[list[int] | None]:
    """Every photo's [w, h] after EXIF; None for an original that is gone or that nothing here reads. A HEIC or RAW
    photo is developed first (jobs/marks.py `developed`): the page then shows that, and the selection reads it."""
    out = known_sizes(settings, d, job)
    for i, size in enumerate(out):
        if size is None:
            out[i] = _measure(settings, job["inputs"][i]) or _developed_size(settings, d, job, i)
    return out


def _developed_size(settings: Settings, d: Path, job: Json, i: int) -> list[int] | None:
    try:
        made = developed(settings, d, job, i)
    except StudioError as e:
        log(f"{d.name}: {e}")
        return None
    return list(made["size"]) if made else None


def _measure(settings: Settings, row: Json) -> list[int] | None:
    p = (settings.root / row["link"]) if row.get("link") else Path(str(row.get("path")))
    if Path(str(row.get("name", ""))).suffix.lower() not in PHOTO_SUFFIXES or not p.is_file():
        return None
    st = p.stat()
    key = (str(p.resolve()), st.st_size, st.st_mtime_ns)
    with _lock:
        if key not in _measured:
            import cv2

            im = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)  # the EXIF turn is applied, as the tools apply it
            _measured[key] = None if im is None else [im.shape[1], im.shape[0]]
        return _measured[key]
