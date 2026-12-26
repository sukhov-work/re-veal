"""An align job's pictures: the size of a still read from its header, the change mask as an overlay, and a completed
export's photos cut to one of its three views.

The mask is the tool's own (change_mask.png of `reveal.py align --emit`, the region metrics.json counts in
`changed_pct`): white where the photos differ, on the frame of before.jpg. The overlay is that mask at the size of
preview_before.jpg, magenta where it is white and transparent elsewhere, so the page lays it over a preview with an
opacity of its own. A cut is a rectangle of a completed export's still, at most FIT_LONG px long for the fitted view or
at full size for 1:1 and 2x; the layer `filled` is before_coverage.png turned the same way: magenta where the export
filled BEFORE in. cv2 is imported inside the functions, as media/pictures.py does.
"""

from __future__ import annotations

import os
import struct
import threading
from contextlib import AbstractContextManager, nullcontext
from pathlib import Path

from reveal_studio.errors import StudioError

MAGENTA = (255, 0, 255)
"""BGR, the colour media/overlays.py draws a matte in."""
FIT_LONG = 1400
"""The long edge of a fitted cut: reveal.py's own previews' (CFG preview_long)."""
LAYERS = {"after.jpg": "after.png", "before.jpg": "before_aligned.png", "filled.png": "before_coverage.png"}
"""A cut's file name and the still of a completed export it is cut from."""


def picture_size(p: Path) -> list[int] | None:
    """[w, h] of a JPEG or PNG from its header, so a polled view decodes no 45-megapixel still; None when the file is
    missing or is neither."""
    try:
        with open(p, "rb") as f:
            head = f.read(24)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return list(struct.unpack(">II", head[16:24]))
            if head[:2] != b"\xff\xd8":
                return None
            f.seek(2)
            while True:  # the segments of a JPEG up to its frame header (SOF0 to SOF15, less DHT, JPG and DAC)
                marker, length = struct.unpack(">HH", f.read(4))
                if 0xFFC0 <= marker <= 0xFFCF and marker not in (0xFFC4, 0xFFC8, 0xFFCC):
                    h, w = struct.unpack(">xHH", f.read(5))
                    return [w, h]
                f.seek(length - 2, os.SEEK_CUR)
    except (OSError, struct.error):  # absent, or cut before its frame header
        return None


def mask_overlay(folder: Path, name: str, lock: AbstractContextManager[object] | None = None) -> Path:
    """align/<mode>/overlays/<name>: the folder's change mask as a transparent PNG, made once per run (a rerun
    replaces the folder and its overlays with it). `lock` is the Runner's state lock, under which a rerun replaces the
    folder: it is held for the read and for the write, never for the encode, since every record write of every job waits
    for it (review N5). A mask that is another one by the time of the write is dropped with a 409."""
    lock = lock or nullcontext()
    dest, src = folder / "overlays" / name, folder / "change_mask.png"
    with lock:
        if dest.is_file():
            return dest
        data = src.read_bytes() if src.is_file() else b""
        size = picture_size(folder / "preview_before.jpg")
    import cv2
    import numpy as np

    mask = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE) if data else None
    if mask is None or size is None:
        raise StudioError("this alignment wrote no change mask: run it again", 404)
    small = cv2.resize(mask, (size[0], size[1]), interpolation=cv2.INTER_AREA)
    out = np.zeros((*small.shape[:2], 4), np.uint8)
    out[..., :3] = MAGENTA
    out[..., 3] = small
    ok, buf = cv2.imencode(".png", out)
    if not ok:
        raise StudioError("cannot encode the change mask", 500)
    with lock:
        if not src.is_file() or src.read_bytes() != data:
            raise StudioError("the alignment ran again while its mask was drawn: ask for it again", 409)
        dest.parent.mkdir(exist_ok=True)
        tmp = dest.with_name(f"{dest.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        tmp.write_bytes(buf.tobytes())
        os.replace(tmp, dest)
    return dest


def cut_size(rect: list[int], full: bool) -> list[int]:
    """[w, h] of a cut: the rectangle's own size, or that size reduced to FIT_LONG px on the long edge."""
    w, h = rect[2], rect[3]
    s = 1.0 if full else min(1.0, FIT_LONG / max(w, h))
    return [max(1, round(w * s)), max(1, round(h * s))]


def cut_picture(export: Path, layer: str, rect: list[int], full: bool, dest: Path) -> Path:
    """`rect` (x, y, w, h in AFTER px) of a completed export's still as the file `dest`, made once: a JPEG of a photo,
    a transparent PNG for the layer `filled`. A completed export is never written again, so a cut never goes stale."""
    if dest.is_file():
        return dest
    import cv2
    import numpy as np

    filled = layer == "filled.png"
    src = cv2.imread(str(export / LAYERS[layer]), cv2.IMREAD_GRAYSCALE if filled else cv2.IMREAD_COLOR)
    if src is None:
        raise StudioError(f"this export holds no {LAYERS[layer]}", 404)
    x, y, w, h = rect
    size = cut_size(rect, full)
    im = src[y : y + h, x : x + w]
    if size != [w, h]:
        im = cv2.resize(im, (size[0], size[1]), interpolation=cv2.INTER_AREA)
    if filled:
        out = np.zeros((*im.shape[:2], 4), np.uint8)
        out[..., :3] = MAGENTA
        out[..., 3] = 255 - im
        ok, buf = cv2.imencode(".png", out)
    else:
        ok, buf = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise StudioError(f"cannot encode {layer}", 500)
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(f"{dest.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_bytes(buf.tobytes())
    os.replace(tmp, dest)
    return dest
