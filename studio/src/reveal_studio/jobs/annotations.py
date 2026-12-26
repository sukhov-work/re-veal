"""What he draws on a job's photos: annotations.json at the job's root, read and written whole (STUDIO.md section 4).

  [{"id", "still": "A" | "B", "kind": "polygon" | "box", "role": "subject" | "keep",
    "pts": [[x, y], ...], "image": {"sha256", "w", "h"}, "label", "at"}]

`pts` are full-resolution pixels of the source photo after EXIF: a polygon's corners, or a box's two opposite corners.
The align flow uses two roles: one `subject` polygon on BEFORE (A) at most, which the surface mode fits inside, and any
number of `keep` boxes on AFTER (B), which no crop may cut. `image` names the photo the shape was drawn on. When its
sha256 is no longer the job's input, `load` marks the annotation `stale`, and nothing computes with it.
"""

from __future__ import annotations

import datetime as dt
import math
import re
from pathlib import Path
from typing import Any

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json, write_json
from reveal_studio.registry.schema import NAME_RE

FILE = "annotations.json"
KEYS = frozenset({"id", "still", "kind", "role", "pts", "image", "label", "at"})
ROLES = {"subject": ("A", "polygon"), "keep": ("B", "box")}
"""Each role's photo and shape."""
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
LABEL_MAX = 200
TIME_MAX = 32


def _input_sha(job: Json, still: str) -> str | None:
    return next((i.get("sha256") for i in job.get("inputs") or [] if i.get("role") == still), None)


def load(d: Path, job: Json) -> list[Json]:
    """The job's annotations, each with `stale`: drawn on another photo than the job's input."""
    saved = read_json(d / FILE)
    return [
        {**a, "stale": (a.get("image") or {}).get("sha256") != _input_sha(job, str(a.get("still")))}
        for a in (saved if isinstance(saved, list) else [])
        if isinstance(a, dict)
    ]


def subject(d: Path, job: Json) -> Json | None:
    """The subject polygon drawn on the job's own BEFORE, or None (none drawn, or drawn on another photo)."""
    return next((a for a in load(d, job) if a.get("role") == "subject" and not a["stale"]), None)


def polygon_arg(pts: list[Any]) -> str:
    """The polygon as `reveal.py align --subject` reads it: "x,y;x,y;x,y", at most two decimals, whole numbers bare."""

    def n(v: float) -> str:
        r = round(float(v), 2)
        return str(int(r)) if r == int(r) else str(r)

    return ";".join(f"{n(x)},{n(y)}" for x, y in pts)


def inside(x: float, y: float, pts: list[Any]) -> bool:
    """Whether the point lies in the polygon (the even-odd rule, so a polygon may be concave)."""
    hit = False
    x1, y1 = pts[-1]
    for x2, y2 in pts:
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            hit = not hit
        x1, y1 = x2, y2
    return hit


def _known_size(d: Path, still: str) -> list[int] | None:
    """The photo's full-resolution size as the latest alignment measured it (geometry.json), or None before one ran."""
    done = sorted((d / "align").glob("*/geometry.json"), key=lambda p: p.stat().st_mtime)
    size = (read_json(done[-1]) or {}).get("size_a" if still == "A" else "size_b") if done else None
    return size if isinstance(size, list) else None


def _number(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def _area(pts: list[Any]) -> float:
    twice = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1], strict=True))
    return float(abs(twice)) / 2


def _image(raw: Any, d: Path, job: Json, still: str, where: str) -> Json:
    """The photo the shape was drawn on. Its size must be the photo's own: a shape sent in the pixels of the reduced
    picture on the screen would sit in the photo's corner and still look valid."""
    if not isinstance(raw, dict):
        raise StudioError(f"{where}: image is an object with w and h, the photo's full size in px", 400)
    sha = raw.get("sha256") or _input_sha(job, still)
    if not isinstance(sha, str) or not SHA_RE.match(sha):
        raise StudioError(f"{where}: image.sha256 is the photo's sha256", 400)
    w, h = raw.get("w"), raw.get("h")
    if type(w) is not int or type(h) is not int or w < 1 or h < 1:
        raise StudioError(f"{where}: image needs w and h, the photo's full size in px", 400)
    known = _known_size(d, still)
    if known and sha == _input_sha(job, still) and [w, h] != known:
        raise StudioError(
            f"{where}: image says {w}×{h}, but photo {still} is {known[0]}×{known[1]} px: "
            "the points are pixels of the full photo, not of the picture on the screen",
            400,
        )
    return {"sha256": sha, "w": w, "h": h}


def _points(raw: Any, kind: str, image: Json, where: str) -> list[list[float]]:
    need = "three points or more" if kind == "polygon" else "two opposite corners"
    if not isinstance(raw, list) or not (len(raw) >= 3 if kind == "polygon" else len(raw) == 2):
        raise StudioError(f"{where}: a {kind} has {need}, as [[x, y], ...]", 400)
    for p in raw:
        if not isinstance(p, list) or len(p) != 2 or not all(_number(v) for v in p):
            raise StudioError(f"{where}: a point is [x, y], two numbers, not {p!r}", 400)
        if not (0 <= p[0] <= image["w"] and 0 <= p[1] <= image["h"]):
            raise StudioError(f"{where}: the point {p} is outside the photo ({image['w']}×{image['h']} px)", 400)
    pts = [list(p) for p in raw]
    size = _area(pts) if kind == "polygon" else abs((pts[1][0] - pts[0][0]) * (pts[1][1] - pts[0][1]))
    if size < 1:
        raise StudioError(f"{where}: the {kind} holds no area", 400)
    return pts


def _time(raw: Any) -> str:
    """When the shape was drawn, as an ISO time; anything else becomes now (review N4)."""
    try:
        dt.datetime.fromisoformat(raw)
    except (TypeError, ValueError):
        return now_iso()
    return str(raw) if len(raw) <= TIME_MAX else now_iso()


def _where(rows: list[Any], i: int) -> str:
    """The shape as the page names it: the outline, a box to keep by its place among them, else its place here."""
    role = rows[i].get("role") if isinstance(rows[i], dict) else None
    if role == "subject":
        return "the outline"
    if role == "keep":
        return f"box {sum(isinstance(a, dict) and a.get('role') == 'keep' for a in rows[: i + 1])} to keep"
    return f"shape {i + 1}"


def _check(raw: Any, where: str, d: Path, job: Json, taken: set[str]) -> Json:
    if not isinstance(raw, dict):
        raise StudioError(f"{where} is an object", 400)
    unknown = sorted(set(raw) - KEYS - {"stale"})  # `stale` comes back from a page that sends what it read
    if unknown:
        raise StudioError(f"{where}: no key {', '.join(unknown)}; the keys are {sorted(KEYS)}", 400)
    role, still, kind = raw.get("role"), raw.get("still"), raw.get("kind")
    if not isinstance(role, str) or role not in ROLES:
        raise StudioError(f"{where}: a role is one of {list(ROLES)}, not {role!r}", 400)
    if (still, kind) != ROLES[role]:
        want = "a polygon on BEFORE (still A)" if role == "subject" else "a box on AFTER (still B)"
        raise StudioError(f"{where}: a {role} is {want}", 400)
    given = raw.get("id")
    if given is None:
        k = 1
        while f"{role}_{k}" in taken:
            k += 1
        given = f"{role}_{k}"
    if not isinstance(given, str) or not NAME_RE.match(given):
        raise StudioError(f"{where}: an id is letters, digits, dash and underscore", 400)
    if given in taken:
        raise StudioError(f"{where}: the id {given} is used twice", 400)
    taken.add(given)
    label = raw.get("label") or ""
    if not isinstance(label, str) or len(label) > LABEL_MAX:
        raise StudioError(f"{where}: a label is text, {LABEL_MAX} characters at most", 400)
    image = _image(raw.get("image"), d, job, str(still), where)
    return {
        "id": given,
        "still": still,
        "kind": kind,
        "role": role,
        "pts": _points(raw.get("pts"), str(kind), image, where),
        "image": image,
        "label": label,
        "at": _time(raw.get("at")),
    }


def save(d: Path, job: Json, body: Json) -> list[Json]:
    """Replaces the job's annotations with the body's `annotations` after a check of every one (400 with the reason,
    and the file stays as it was). An id or a time left out is filled in. Returns the list as `load` reads it."""
    raw = body.get("annotations")
    if not isinstance(raw, list):
        raise StudioError("the body is {annotations: [...]}, the whole list", 400)
    # the ids that are given come first, so a new shape never takes one of them
    given = {a["id"] for a in raw if isinstance(a, dict) and isinstance(a.get("id"), str)}
    out: list[Json] = []
    taken: set[str] = set()
    for i, a in enumerate(raw):
        fresh = not (isinstance(a, dict) and a.get("id") is not None)
        seen = taken | given if fresh else taken
        checked = _check(a, _where(raw, i), d, job, seen)
        taken.add(checked["id"])
        out.append(checked)
    if sum(a["role"] == "subject" for a in out) > 1:
        raise StudioError("one subject polygon at most: the surface mode fits one surface", 400)
    write_json(d / FILE, out)
    log(f"{d.name}: {len(out)} annotation(s) saved")
    return load(d, job)
