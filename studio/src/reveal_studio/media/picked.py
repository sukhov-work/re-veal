"""A small picture of a photo picked in the file dialog, before any job holds it (2026-12-27). It is made in memory and
written nowhere: the photo has no job folder yet, and most picks are changed once before one is made."""

from __future__ import annotations

from pathlib import Path

from reveal_studio.media.pictures import PHOTO_SUFFIXES

LONG = 220


def small_picture(src: Path) -> bytes | None:
    """The photo as a JPEG of at most LONG px, its EXIF turn applied; None for a format cv2 does not read (HEIC, RAW)
    and for a file that is gone."""
    if src.suffix.lower() not in PHOTO_SUFFIXES or not src.is_file():
        return None
    import cv2

    im = cv2.imread(str(src))
    if im is None:
        return None
    h, w = im.shape[:2]
    s = min(1.0, LONG / max(h, w))
    im = cv2.resize(im, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return bytes(buf) if ok else None
