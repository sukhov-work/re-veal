"""Where a point of a photo lies on the canvas a render draws on. Marks are stored in a photo's full pixels after EXIF;
every other space is computed when something is built from them.

- A pair, a directed clip: the two photos share one canvas, each scaled to fill it and cut at the centre
  (transitions.py `common_canvas` and `cover`, copied here in their integer steps, since the package never imports the
  tool; tests/integration/test_marks_space.py compares them with the tool's own and with recorded renders).
- A loop: the registration's canvas (`k<i>.png`), by the maps prep.json holds.

A pixel is named by its centre, as cv2 names it.

`anchors_text` writes a pair's matched points in the two photos' own pixels, with the photos' sizes and sha256s in
front; `anchors_for_run` turns it into the `--anchors` string of one run, on the canvas that run will have. So one set
of points serves a 480 px draft, a full render and either canvas mode, and a string typed by hand passes unchanged.
"""

from __future__ import annotations

import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json

Point = Sequence[float]
Size = Sequence[int]
DIRECTOR_LONG = 1920
"""The long side of a director's canvas, which its layer tables share (e_select_video.md, part 2, trap 1)."""


@dataclass(frozen=True)
class Cover:
    """One photo on a pair's canvas: scaled by (sx, sy), then cut by (ox, oy) px from the left and the top."""

    sx: float
    sy: float
    ox: int
    oy: int
    size: tuple[int, int]
    """The canvas."""

    def to_canvas(self, p: Point) -> tuple[float, float]:
        return (p[0] + 0.5) * self.sx - 0.5 - self.ox, (p[1] + 0.5) * self.sy - 0.5 - self.oy

    def to_photo(self, p: Point) -> tuple[float, float]:
        return (p[0] + self.ox + 0.5) / self.sx - 0.5, (p[1] + self.oy + 0.5) / self.sy - 0.5

    def corners(self) -> list[list[float]]:
        """The part of the photo the canvas keeps: four corners, clockwise from the top left."""
        x0, y0 = self.ox / self.sx, self.oy / self.sy
        x1, y1 = (self.ox + self.size[0]) / self.sx, (self.oy + self.size[1]) / self.sy
        return [[round(x, 1), round(y, 1)] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def common_canvas(a: Size, b: Size, long: int = 0, policy: str = "finish") -> tuple[int, int]:
    """transitions.py common_canvas on two photo sizes [w, h]."""
    if policy == "common":
        w, h = float(min(a[0], b[0])), float(min(a[1], b[1]))
    else:
        r = b[0] / b[1]
        w = min(a[0], a[1] * r, b[0])
        h = w / r
    if long and max(h, w) > long:
        s = long / max(h, w)
        h, w = h * s, w * s
    return max(2, round(w) & ~1), max(2, round(h) & ~1)


def cover(photo: Size, canvas: Size) -> Cover:
    """transitions.py cover on a photo size [w, h]."""
    (W, H), (w, h) = photo, canvas
    if [*photo] == [*canvas]:
        return Cover(1.0, 1.0, 0, 0, (w, h))
    s = max(w / W, h / H)
    rw, rh = max(w, round(W * s)), max(h, round(H * s))
    return Cover(rw / W, rh / H, (rw - w) // 2, (rh - h) // 2, (w, h))


def covers(a: Size, b: Size, long: int, policy: str) -> tuple[Cover, Cover]:
    canvas = common_canvas(a, b, long, policy)
    return cover(a, canvas), cover(b, canvas)


# ------------------------------------------------------------------ a pair's matched points, free of a render's size

SAME = "="
"""In a row `ax,ay,=` or `=,bx,by`: the other photo's point stands at the same place of the canvas."""
PHOTO_RE = r"(\d+)x(\d+)@([0-9a-f]{8})"
ANCHORS_RE = re.compile(rf"\s*A={PHOTO_RE} B={PHOTO_RE}:(.*)", re.DOTALL)


def _n(v: float) -> str:
    return f"{round(v, 1):g}" if abs(v) < 1e5 else str(round(v, 1))


def anchors_text(images: Sequence[Json], rows: Sequence[tuple[Point | None, Point | None]]) -> str:
    """The knob's value: `A=3893x2775@c0bb68c6 B=3024x4032@b2a1dd82: ax,ay,bx,by; ax,ay,=; ...`. `images` holds each
    photo's {w, h, sha256}; a row with None on one side names one point, which keeps its place on the canvas."""
    head = " ".join(f"{r}={i['w']}x{i['h']}@{i['sha256'][:8]}" for r, i in zip("AB", images, strict=True))

    def side(p: Point | None) -> str:
        return SAME if p is None else f"{_n(p[0])},{_n(p[1])}"

    return f"{head}: " + "; ".join(f"{side(a)},{side(b)}" for a, b in rows)


def anchors_for_run(text: str, job: Json, long: int, policy: str) -> str:
    """The `--anchors` string of a run at `long` px with this canvas mode. A string without the photos in front is in
    canvas pixels already and passes as it is. Points of other photos than the job's are refused."""
    m = ANCHORS_RE.fullmatch(text or "")
    if m is None:
        return text
    g = m.groups()
    held = {i.get("role"): str(i.get("sha256"))[:8] for i in job.get("inputs") or []}
    if (held.get("A"), held.get("B")) != (g[2], g[5]):
        raise StudioError("the matched points were made on other photos than this job's: use the marks again", 409)
    on = covers((int(g[0]), int(g[1])), (int(g[3]), int(g[4])), long, policy)
    return ";".join(",".join(_n(v) for v in _canvas_row(row, on)) for row in g[6].split(";") if row.strip())


def _canvas_row(row: str, on: tuple[Cover, Cover]) -> tuple[float, ...]:
    v = [x.strip() for x in row.split(",")]
    try:
        if len(v) == 3 and v[2] == SAME:
            a = on[0].to_canvas((float(v[0]), float(v[1])))
            return (*a, *a)
        if len(v) == 3 and v[0] == SAME:
            b = on[1].to_canvas((float(v[1]), float(v[2])))
            return (*b, *b)
        ax, ay, bx, by = map(float, v)
    except ValueError:
        raise StudioError(
            f"the matched point {row.strip()!r} is not ax,ay,bx,by, nor one point and an =", 400
        ) from None
    return (*on[0].to_canvas((ax, ay)), *on[1].to_canvas((bx, by)))


# ------------------------------------------------------------------ a loop's canvas

Matrix = list[list[float]]
EYE: Matrix = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]


def _through(m: Matrix, x: float, y: float) -> tuple[float, float]:
    a, b, c = (r[0] * x + r[1] * y + r[2] for r in m)
    return a / c, b / c


def _inverse(m: Matrix) -> Matrix:
    (a, b, c), (d, e, f), (g, h, i) = m
    adj = [
        [e * i - f * h, c * h - b * i, b * f - c * e],
        [f * g - d * i, a * i - c * g, c * d - a * f],
        [d * h - e * g, b * g - a * h, a * e - b * d],
    ]
    det = a * adj[0][0] + b * adj[1][0] + c * adj[2][0]
    return [[v / det for v in r] for r in adj]


@dataclass(frozen=True)
class Still:
    """One photo on the loop's canvas: shrunk by (sx, sy), through the registration's map, less the crop's corner."""

    sx: float
    sy: float
    m: Matrix
    crop: tuple[float, float]
    size: tuple[int, int]
    """The canvas."""

    def to_canvas(self, p: Point) -> tuple[float, float]:
        x, y = _through(self.m, (p[0] + 0.5) * self.sx - 0.5, (p[1] + 0.5) * self.sy - 0.5)
        return x - self.crop[0], y - self.crop[1]

    def to_photo(self, p: Point) -> tuple[float, float]:
        x, y = _through(_inverse(self.m), p[0] + self.crop[0], p[1] + self.crop[1])
        return (x + 0.5) / self.sx - 0.5, (y + 0.5) / self.sy - 0.5

    def corners(self) -> list[list[float]]:
        """The part of the photo the canvas shows, clockwise from the top left: a tilted frame for a turned still."""
        w, h = self.size[0] - 0.5, self.size[1] - 0.5
        pts = (self.to_photo(p) for p in ((-0.5, -0.5), (w, -0.5), (w, h), (-0.5, h)))
        return [[round(x + 0.5, 1), round(y + 0.5, 1)] for x, y in pts]  # an edge lies half a pixel from a centre


def still_on(prep: Any, i: int) -> Still | None:
    """Photo `i` on the canvas of a registration (prep.json); None when the file holds no map for it (a prep that was
    not made by `loop_seq.py prep`).

    `H_to_canvas` starts from the still scaled to `--long`. When the still is more than 2 % larger than the canvas shows
    it, prep shrinks it by `scale_to_canvas` first and stores the map of the shrunk picture (loop_seq.py cmd_prep),
    which then scales by about 1. The reference still has no map: it is the canvas."""
    try:
        src, row = prep["sources"][i], prep["frames"][i]
        (nw, nh), (w, h) = src["native"], src["scaled"]
        x0, y0 = prep["crop"][:2]
        size = (int(prep["canvas"][0]), int(prep["canvas"][1]))
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    m = row.get("H_to_canvas")
    if m is None:
        return Still(w / nw, h / nh, EYE, (x0, y0), size) if prep.get("reference") == i else None
    s = float(row.get("scale_to_canvas") or 1.0)
    own = math.sqrt(abs(m[0][0] * m[1][1] - m[0][1] * m[1][0]))
    k = s if abs(own - 1) < abs(own - s) else 1.0
    return Still(w / nw * k, h / nh * k, m, (x0, y0), size)
