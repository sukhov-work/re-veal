"""Thumbnails and JPEG frames for the page, cached under the job's cache/ folder (derived; safe to delete).

cv2 is imported inside the functions, so `reveal-studio check` and the unit tests that never decode run without it.
"""

from __future__ import annotations

import threading
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, read_json, rel, write_json
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.store import prep_dir

PHOTO_SUFFIXES = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff")
"""The originals cv2 reads. A HEIC or a RAW photo has no picture before a tool's first run writes one."""
PHOTO_LONG = 1400
"""The long edge of a photo's picture: reveal.py's own previews' (CFG preview_long)."""
DECODE_LOCKS: dict[str, threading.Lock] = {}
"""One lock per decode cache folder, so two requests for one render's frames decode it once."""


def jpeg_thumb(settings: Settings, src: Path, dest: Path, long: int = 160) -> Path:
    """A JPEG of `src` with its long edge at most `long` px (downscale only, INTER_AREA), quality 85."""
    import cv2

    im = cv2.imread(str(src))
    if im is None:
        raise StudioError(f"cannot read {rel(src, settings.root)}", 500)
    h, w = im.shape[:2]
    s = long / max(h, w)
    if s < 1:
        im = cv2.resize(im, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)
    dest.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(dest), im, [cv2.IMWRITE_JPEG_QUALITY, 85])
    return dest


def photo_picture(settings: Settings, d: Path, job: Json, i: int) -> Json | None:
    """An original as a picture of at most PHOTO_LONG px, made once under cache/photos/: {file, w, h, size}; `size` is
    the whole photo's [w, h] with its EXIF turn applied, as the tools read it, so a shape drawn on the picture is
    saved in the photo's own pixels. None for a format cv2 does not read, or an original that is gone."""
    row = job["inputs"][i]
    dest = d / "cache" / "photos" / f"{i}_{str(row['sha256'])[:8]}.jpg"
    whole = dest.with_name(f"{dest.stem}_full.jpg")  # the marks developed this HEIC or RAW photo (jobs/marks.py)
    if Path(str(row.get("name", ""))).suffix.lower() not in PHOTO_SUFFIXES and not whole.is_file():
        return None
    with DECODE_LOCKS.setdefault(str(dest), threading.Lock()):
        known = read_json(dest.with_suffix(".json"))
        if isinstance(known, dict) and dest.is_file():
            return {**known, "file": dest}
        import cv2

        link = row.get("link")
        im = cv2.imread(str(whole if whole.is_file() else (link and settings.root / link) or row["path"]))
        if im is None:
            return None
        h, w = im.shape[:2]
        s = min(1.0, PHOTO_LONG / max(h, w))
        small = (max(1, round(w * s)), max(1, round(h * s)))
        dest.parent.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(dest), cv2.resize(im, small, interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 90])
        known = {"w": small[0], "h": small[1], "size": [w, h]}
        write_json(dest.with_suffix(".json"), known)
    return {**known, "file": dest}


def frames_dir(d: Path, c: Json) -> Path:
    """The render's JPEG frames: its own frames/ when the script wrote it, else a decode of the candidate's own mp4
    (`mp4`: loop.mp4 for the loop, transition.mp4 for a pair or a director render) cached by the mp4's md5 (one
    decode per render, under a lock per cache folder)."""
    own: Path = c["dir"] / "frames"
    if (own / "f0000.jpg").exists():
        return own
    cache = d / "cache" / "frames" / f"{c['kind']}_{c['name']}_{(c['md5_mp4'] or 'x')[:8]}"
    if (cache / "done").exists():
        return cache
    lock = DECODE_LOCKS.setdefault(str(cache), threading.Lock())
    with lock:
        if (cache / "done").exists():
            return cache
        import cv2

        cache.mkdir(parents=True, exist_ok=True)
        cap = cv2.VideoCapture(str(c["dir"] / c.get("mp4", "loop.mp4")))
        i = 0
        while True:
            ok, f = cap.read()
            if not ok:
                break
            cv2.imwrite(str(cache / f"f{i:04d}.jpg"), f, [cv2.IMWRITE_JPEG_QUALITY, 90])
            i += 1
        (cache / "done").write_text(str(i))
        log(f"{d.name}: decoded {i} frames of {c['kind']}/{c['name']} into the cache")
    return cache


def _first_frame(d: Path, c: Json, dest: Path) -> Path:
    """Frame 0 of a render: the decoded one when the page opened the clip before, else read from the clip alone. The
    list of jobs asks for one picture a job, and a decode of every frame of every job would take minutes."""
    folder = c["dir"] / "frames"
    decoded = d / "cache" / "frames" / f"{c['kind']}_{c['name']}_{(c['md5_mp4'] or 'x')[:8]}"
    for p in (folder / "f0000.jpg", decoded / "f0000.jpg"):
        if p.exists():
            return p
    import cv2

    cap = cv2.VideoCapture(str(c["dir"] / c.get("mp4", "loop.mp4")))
    ok, frame = cap.read()
    cap.release()
    if not ok:
        raise StudioError("no frame 0", 404)
    dest.parent.mkdir(parents=True, exist_ok=True)
    whole = dest.with_name(f"{dest.stem}_f0.png")
    cv2.imwrite(str(whole), frame)
    return whole


def thumb_path(settings: Settings, d: Path, job: Json, what: str, a: str, b: str | None = None) -> Path:
    """The cached thumbnail of a registered still (still/<i>), an original (raw/<i>) or a render's frame 0."""
    cache = d / "cache" / "thumbs"
    if what == "still":
        i = int(a)
        src = prep_dir(settings, job) / f"k{i}.png"
        if not src.exists():
            raise StudioError(f"no k{i}.png", 404)
        dest = cache / f"still_{i}_{int(src.stat().st_mtime)}.jpg"
    elif what == "raw":
        i = int(a)
        if i < 0 or i >= len(job["inputs"]):
            raise StudioError("no such still", 404)
        link = job["inputs"][i].get("link")
        src = Path((link and settings.root / link) or job["inputs"][i]["path"])
        if not src.exists():
            raise StudioError("the original is not reachable", 404)
        dest = cache / f"raw_{i}_{job['inputs'][i]['sha256'][:8]}.jpg"
    elif what == "render":
        c = candidate(settings, d, job, a, b or "")
        dest = cache / f"render_{c['kind']}_{c['name']}_{(c['md5_mp4'] or 'x')[:8]}.jpg"
        src = dest if dest.exists() else _first_frame(d, c, dest)
    elif what == "canvas":
        # a director job's photo as the latest resolve cropped it (canvas_A.png or canvas_B.png): the import tile's
        # picture whatever the photo's format, since cv2 reads no HEIC (phase B, builder D, 2026-11-05)
        if a not in ("A", "B"):
            raise StudioError("a canvas is A or B", 404)
        done = sorted(p for p in (d / "resolve").glob(f"*/canvas_{a}.png") if not p.parent.name.endswith(".part"))
        if not done:
            raise StudioError("no resolve yet: run the resolve stage", 404)
        src = done[-1]
        dest = cache / f"canvas_{a}_{src.parent.name}_{src.stat().st_mtime_ns}.jpg"
    else:
        raise StudioError("a thumb is still/<i>, raw/<i>, render/<kind>/<name> or canvas/<A|B>", 404)
    if not dest.exists():
        jpeg_thumb(settings, src, dest, 192)
        if src.name == f"{dest.stem}_f0.png":
            src.unlink(missing_ok=True)
    return dest
