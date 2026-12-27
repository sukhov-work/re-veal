#!/usr/bin/env python3
"""Painted strokes on a photo to a region, for the studio's marks (2026-12-27; `jobs/marks.py` starts it per stroke).

  select_region.py select  REQUEST.json    the strokes of one mark to one mask PNG at the photo's full size
  select_region.py overlay REQUEST.json    a photo with the outlines of its marks, a number each and a legend, as JPEG
  select_region.py fold    REQUEST.json    how far each set of matched points folds the picture
  select_region.py develop REQUEST.json    a HEIC or RAW photo as a JPEG of all its pixels, upright

Each command reads one JSON file (`-` is stdin) and prints one JSON object. A picture is written through a `.part` file. A request it
cannot answer prints {"ok": false, "error": "<why>"} and exits 2. It imports cv2 and numpy only (`develop` alone also
Pillow with pillow-heif, or rawpy), loads no model and opens no connection. The engines and their settings are the ones measured on 2026-12-27 (`e_select_video.md`, part 1).

select: {"photo", "out", "engine", "strokes": [{"tool", "pts", "r", "not"}], "others": [strokes], "tolerance", "long",
         "table": "<a photo's layer-table folder>" | null}
  A stroke is points in the photo's full pixels (after EXIF) with a radius: `brush` a line, `click` a point, `polygon`
  and `box` a filled shape, `whole` the whole photo (no points). Later strokes win over earlier ones; a stroke with `not` is surely outside the region, and so
  are the strokes of the other marks (`others`).
  engine: `elements` the elements of the photo's layer table under the stroke; `grabcut` the region that grows from the
  stroke, on a crop of the photo at `long` px (960); `exact` what was painted; `flood` the pixels like the clicked one,
  within `tolerance` in Lab; `auto` the first of them that fits (see `choose`).
overlay: {"photo", "out", "long", "marks": [{"n", "rgb", "at", "outline", "parts", "text"}]}; `at` is the number's place
develop: {"photo", "out"} -> {"size": [w, h]}: the pixels that transitions.py and reveal.py work on, by their own
  readers' calls
fold: {"canvas": [W, H], "entries": [{"pairs", "soft", "sigma", "gain", "soft_a", "soft_b", "gain_slide"}], "falloff"}
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import cv2
import numpy as np

LONG = 960                      # the long edge the grabcut and flood engines work at (more pixels cost time, not overlap)
HIT = 0.12                      # an element counts when it holds this share of the stroke's pixels
NEAR = 2.0                      # a "not this" stroke cuts within this many times its radius beside what it painted
RIM = 0.08                      # a region with this share of its outline at its reach is cut off there and reaches further
FOLD_DET = 0.15                 # loop_pin.py's bar: a place whose determinant is below it folds, or nearly does


class Refused(Exception):
    """The request has no answer; the message says why, for the page."""


# ---- strokes ----

def filled(tool):
    return tool in ("polygon", "box", "whole")


def draw(m, st, s, value=1):
    """One stroke into the mask `m`, its full pixels scaled by `s`."""
    if st.get("tool") == "whole":
        m[:] = value
        return
    p = np.float64(st["pts"]) * s
    if st.get("tool") == "box":
        (x0, y0), (x1, y1) = p.min(0), p.max(0)
        p = np.float64([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    q = np.round(p).astype(np.int32)
    if filled(st.get("tool")):
        cv2.fillPoly(m, [q.reshape(-1, 1, 2)], value)
        return
    r = max(0.5, float(st.get("r") or 1) * s)
    if len(q) > 1:
        cv2.polylines(m, [q.reshape(-1, 1, 2)], False, value, max(1, int(round(2 * r))))
    else:
        cv2.circle(m, tuple(int(v) for v in q[0]), max(1, int(round(r))), value, -1)


def raster(strokes, shape, s):
    """What the strokes say about each pixel: 1 painted, 2 painted as "not this", 0 nothing. The later stroke wins."""
    m = np.zeros(shape, np.uint8)
    for st in strokes:
        draw(m, st, s, 2 if st.get("not") else 1)
    return m


def scaled(im, long):
    s = min(1.0, long / max(im.shape[:2]))
    if s >= 1:
        return im, 1.0
    return cv2.resize(im, (max(1, round(im.shape[1] * s)), max(1, round(im.shape[0] * s))), interpolation=cv2.INTER_AREA), s


# ---- the engines: each returns a mask at the photo's full size ----

def tidy(m, stroke):
    """The components the stroke touches, holes under 1 % of the region filled."""
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) | stroke.astype(np.uint8)
    _, lab = cv2.connectedComponents(m)
    keep = np.unique(lab[stroke])
    m = np.isin(lab, keep[keep > 0])
    n, lab, st, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
    small = [i for i in range(1, n) if st[i, 4] < .01 * m.sum()]
    return m | np.isin(lab, small)


def upsized(m, size):
    """A mask at the photo's size: enlarged between the pixels and cut at one half, so its edge is a line, not steps."""
    if m.shape[::-1] == tuple(size):
        return m.astype(bool)
    return cv2.resize(m.astype(np.uint8) * 255, tuple(size), interpolation=cv2.INTER_LINEAR) > 127


def cut(im, mine, sure, away, r):
    """One grabCut on the crop within 2 r px of the strokes: up to r probably the subject, further off probably not, the
    crop's rim surely not. Returns the region, tidied, and the share of its edge that lies on that rim."""
    H, W = mine.shape
    ys, xs = np.nonzero(mine)
    crop = (slice(max(0, ys.min() - 2 * r), min(H, ys.max() + 2 * r)), slice(max(0, xs.min() - 2 * r), min(W, xs.max() + 2 * r)))
    far = cv2.distanceTransform((~mine).astype(np.uint8), cv2.DIST_L2, 5)
    d = far[crop]
    m = np.where(d < r, cv2.GC_PR_FGD, np.where(d < 2 * r, cv2.GC_PR_BGD, cv2.GC_BGD)).astype(np.uint8)
    if not sure.any():                                    # shapes only: outside the drawn shape is probably not the subject
        m[(d > 0) & (d < r)] = cv2.GC_PR_BGD
    m[away[crop]] = cv2.GC_BGD
    m[sure[crop]] = cv2.GC_FGD
    if not np.isin(m, (cv2.GC_BGD, cv2.GC_PR_BGD)).any():
        raise Refused("the stroke fills its whole surroundings: paint less, or use exactly what was painted")
    b, f = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.setRNGSeed(0)
    cv2.grabCut(im[crop].copy(), m, None, b, f, 5, cv2.GC_INIT_WITH_MASK)
    o = np.zeros((H, W), bool)
    o[crop] = (m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)
    o = tidy(o, sure if sure.any() else mine)
    edge = o & ~cv2.erode(o.astype(np.uint8), np.ones((3, 3), np.uint8), borderValue=1).astype(bool)
    return o & ~away, float((far[edge] > 2 * r - 3).mean()) if edge.any() else 0.0


def grabcut(photo, strokes, others, long):
    """The region that grows from the strokes. Its reach starts at 30 % of the strokes' shorter side. A region that ends
    at the reach and not at an edge of its own (RIM of its outline there) gets 1.7 times the reach, three times at most.
    The reach is looked for at half the size, a quarter of the work, and the last cut runs at `long` px."""
    im, s = scaled(photo, long)

    def said(q):
        shape, k = (im.shape[0] // q, im.shape[1] // q), s / q
        say = raster(strokes, shape, k)
        brush = raster([x for x in strokes if not filled(x.get("tool")) or x.get("not")], shape, k)
        mine = say == 1                                   # a filled shape is probably the subject inside, a stroke surely is
        return mine, mine & (brush == 1), (raster(others, shape, k) > 0) & ~mine | (say == 2)

    mine, sure, away = said(1)
    if not mine.any():
        raise Refused("nothing is left of the stroke: every painted pixel is also painted as not this")
    ys, xs = np.nonzero(mine)
    r = max(12, int(.30 * max(min(np.ptp(xs) + 1, np.ptp(ys) + 1), .06 * max(im.shape[:2]))))
    small = said(2)
    if small[0].any() and min(im.shape[:2]) >= 64:
        half = cv2.resize(im, small[0].shape[::-1], interpolation=cv2.INTER_AREA)
        for _ in range(3):
            if cut(half, *small, max(6, r // 2))[1] < RIM:
                break
            r = int(r * 1.7)
    return upsized(cut(im, mine, sure, away, r)[0], photo.shape[1::-1])


def exact(photo, strokes):
    return raster(strokes, photo.shape[:2], 1.0) == 1


def flood(photo, strokes, tolerance, long):
    """From each clicked point the connected pixels within `tolerance` of it in Lab; a "not this" click takes its own
    pixels away again."""
    im, s = scaled(photo, long)
    H, W = im.shape[:2]
    lab = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 1.2), cv2.COLOR_BGR2LAB)
    t = float(tolerance)
    out = np.zeros((H, W), bool)
    for st in strokes:
        x, y = (int(np.clip(round(v * s), 0, n - 1)) for v, n in zip(st["pts"][0], (W, H)))
        m = np.zeros((H + 2, W + 2), np.uint8)
        flags = 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (1 << 8)
        cv2.floodFill(lab, m, (x, y), 0, (t * 2, t, t), (t * 2, t, t), flags)
        got = m[1:-1, 1:-1] > 0
        out = out & ~got if st.get("not") else out | got
    return upsized(out, photo.shape[1::-1])


class Table:
    """A photo's layer table: one element id per pixel of the pair's canvas, a centred cover crop of the photo."""

    def __init__(self, folder, size):
        folder = Path(folder)
        self.names = {int(e["id"]): e.get("label", "") for e in json.loads((folder / "layers.json").read_text())["elements"]}
        self.el = np.load(folder / "layers.npz")["element"]
        ch, cw = self.el.shape
        fw, fh = size
        s = max(cw / fw, ch / fh)
        self.big = (max(ch, round(fh * s)), max(cw, round(fw * s)))
        self.s, self.at = self.big[1] / fw, ((self.big[0] - ch) // 2, (self.big[1] - cw) // 2)
        self.size = size

    def crop(self, m):
        y, x = self.at
        return m[y:y + self.el.shape[0], x:x + self.el.shape[1]]

    def under(self, strokes):
        """The ids that hold HIT or more of the strokes' pixels inside the canvas."""
        m = np.zeros(self.big, np.uint8)
        for st in strokes:
            draw(m, st, self.s)
        ids, n = np.unique(self.el[self.crop(m) > 0], return_counts=True)
        return {int(i) for i, c in zip(ids, n) if i > 0 and c >= HIT * n.sum()}

    def mask(self, ids):
        m = np.zeros(self.big, np.uint8)
        self.crop(m)[:] = np.isin(self.el, sorted(ids))
        return upsized(m, self.size)


def elements(table, strokes):
    """(the ids under the strokes less those under a "not this" stroke, whether one element holds both kinds)"""
    yes, no = ([x for x in strokes if bool(x.get("not")) is k] for k in (False, True))
    hit = table.under(yes)
    cut = set().union(*(table.under([x]) for x in no)) if no else set()
    return hit - cut, bool(hit & cut)


def cut_near(whole, again, strokes):
    """The region `whole` less what the "not this" strokes painted, and less what they made the engine give up beside
    them (`again`, None when it was not asked): a stroke cuts where it lies, and the rest of the thing stays."""
    H, W = whole.shape
    painted = raster(strokes, (H, W), 1.0) == 2
    if again is not None:
        reach = max((float(x.get("r") or 1) for x in strokes if x.get("not")), default=1.0) * NEAR
        near = cv2.distanceTransform((~painted).astype(np.uint8), cv2.DIST_L2, 5) <= reach
        whole = whole & ~(near & ~again)
    return whole & ~painted


def choose(req, photo):
    """The mask, the engine that made it and the elements it took. `auto`: a drawn shape is taken as drawn; a stroke or a
    click takes the elements of the photo's table under it; else a stroke grows by grabcut and a click floods. A "not
    this" stroke takes a whole element away when no other stroke lies on it; on the thing itself it cuts near the stroke
    alone."""
    strokes, asked = req["strokes"], req.get("engine") or "auto"
    yes = [x for x in strokes if not x.get("not")]
    if not yes:
        raise Refused("no stroke says what the region is: every stroke is painted as not this")
    long = int(req.get("long") or LONG)
    if asked == "auto" and all(filled(x.get("tool")) for x in yes):
        asked = "exact"
    if asked in ("auto", "elements"):
        if req.get("table"):
            t = Table(req["table"], photo.shape[1::-1])
            ids, split = elements(t, strokes)
            if split:                                     # the element stays, less what he painted out
                ids |= t.under(yes)
            if ids:
                m = t.mask(ids)
                if split:
                    m = cut_near(m, None, strokes)
                return m, "elements", [{"id": i, "label": t.names.get(i, "")} for i in sorted(ids)]
        if asked == "elements":
            raise Refused("this photo has no table of elements, or none lies under the stroke: let the region grow from the stroke")
        asked = "flood" if all(x.get("tool") == "click" for x in yes) else "grabcut"
    if asked == "exact":
        return exact(photo, strokes), "exact", []
    if asked == "flood":
        return flood(photo, strokes, req.get("tolerance") or 12, long), "flood", []
    if asked == "grabcut":
        others = req.get("others") or []
        m = grabcut(photo, strokes, others, long)
        if len(yes) < len(strokes):                       # the region of what is this, cut near what is not
            m = cut_near(grabcut(photo, yes, others, long), m, strokes) | (exact(photo, strokes) & m)
        return m, "grabcut", []
    raise Refused(f"the engine is one of auto, elements, grabcut, exact and flood, not {asked!r}")


# ---- what the studio keeps of a mask ----

def pt(p):
    return [round(float(p[0]), 1), round(float(p[1]), 1)]


def simplified(c, long):
    """A contour with corners only: the coarsest line that stays within 0.1 % of the photo's long side, 400 corners at most."""
    eps = max(1.0, .001 * long)
    while True:
        q = cv2.approxPolyDP(c, eps, True).reshape(-1, 2)
        if len(q) <= 400:
            return [[int(x), int(y)] for x, y in q]
        eps *= 1.5


def landmarks(m):
    """Points two marks of one thing can be matched by: the centre, the ends of the longer and the shorter axis (the
    first and the last hundredth of the region along it), and the four extremes, a hundredth in from each side."""
    ys, xs = np.nonzero(m)
    if len(xs) > 200000:                                  # a sample: every k-th pixel of the region
        k = len(xs) // 200000 + 1
        ys, xs = ys[::k], xs[::k]
    p = np.stack([xs, ys], 1).astype(np.float64)
    c = p.mean(0)
    _, vec = np.linalg.eigh(np.cov((p - c).T) + np.eye(2) * 1e-9)
    out = {"centroid": pt(c)}
    for name, u in (("long", vec[:, 1]), ("short", vec[:, 0])):
        if (u[1], u[0]) < (0, 0):                         # one direction for every region: downward, else to the right
            u = -u
        lo, hi = np.percentile((p - c) @ u, [1, 99])
        out[name] = [pt(c + u * lo), pt(c + u * hi)]
    x0, x1 = np.percentile(xs, [1, 99]); y0, y1 = np.percentile(ys, [1, 99])
    out["left"], out["right"] = pt((x0, ys[xs <= x0].mean())), pt((x1, ys[xs >= x1].mean()))
    out["top"], out["bottom"] = pt((xs[ys <= y0].mean(), y0)), pt((xs[ys >= y1].mean(), y1))
    return out


def described(m):
    m8 = m.astype(np.uint8)
    n = int(m8.sum())
    if n < 9:
        raise Refused("the region is empty: paint on the thing itself, not beside it")
    x, y, w, h = cv2.boundingRect(m8)
    cs, _ = cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cs = sorted(cs, key=cv2.contourArea, reverse=True)
    parts = [simplified(c, max(m.shape)) for c in cs[:20] if cv2.contourArea(c) >= .005 * n or c is cs[0]]
    return {"bbox": [x, y, x + w, y + h], "outline": parts[0], "parts": [p for p in parts[1:] if len(p) >= 3],
            "area_share": round(n / m.size, 6), "points": landmarks(m)}


def read_photo(path):
    im = cv2.imread(str(path))                            # upright: cv2 applies the EXIF turn
    if im is None:
        raise Refused(f"{Path(path).name} cannot be read here: a HEIC or RAW photo needs a developed copy (JPG, PNG or TIFF)")
    return im


def written(path, im, params):
    """The picture through a `.part` twin, so a reader never finds half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, buf = cv2.imencode(path.suffix, im, params)
    if not ok:
        raise Refused(f"{path.name} could not be written")
    part = path.with_name(path.name + ".part")
    part.write_bytes(buf.tobytes())
    os.replace(part, path)


def cmd_select(req):
    t0 = time.perf_counter()
    photo = read_photo(req["photo"])
    t1 = time.perf_counter()
    m, engine, ids = choose(req, photo)
    t2 = time.perf_counter()
    if m.all() and engine in ("grabcut", "flood"):        # a drawn shape may be the whole photo; a grown one never found its edge
        raise Refused("the region grew over the whole photo, so it found no edge to stop at: paint what is not this too, "
                      "or press the whole photo if you mean all of it")
    painted = round(float(exact(photo, req["strokes"]).mean()), 6)   # what he painted, as a share of the photo
    out = {"engine": engine, "elements": ids, "size": [photo.shape[1], photo.shape[0]], "stroke_share": painted, **described(m)}
    written(req["out"], m.astype(np.uint8) * 255, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    t3 = time.perf_counter()
    return {**out, "timing": {"read_s": round(t1 - t0, 3), "select_s": round(t2 - t1, 3), "write_s": round(t3 - t2, 3)}}


# ---- a photo that cv2 does not read ----

def cmd_develop(req):
    """The two calls are transitions.py's `load_image_rgb` (2026-12-27). rawpy turns the picture by itself, so the EXIF
    turn is applied to a HEIC alone. The colour profile is left as it is: a selection reads edges, not colours."""
    p = Path(req["photo"])
    try:
        if p.suffix.lower() in (".dng", ".arw"):
            import rawpy
            with rawpy.imread(str(p)) as raw:
                rgb = raw.postprocess(use_camera_wb=True, output_bps=8, no_auto_bright=False)
        else:
            import pillow_heif
            from PIL import Image, ImageOps
            pillow_heif.register_heif_opener()
            with Image.open(p) as im:
                rgb = np.asarray(ImageOps.exif_transpose(im).convert("RGB"))
    except Refused:
        raise
    except Exception as e:                                # a missing reader, a broken file
        raise Refused(f"{p.name} could not be developed: {type(e).__name__}: {e}")
    written(req["out"], cv2.cvtColor(np.ascontiguousarray(rgb), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
    return {"size": [rgb.shape[1], rgb.shape[0]]}


# ---- the overlay of a photo's marks ----

def cmd_overlay(req):
    im, s = scaled(read_photo(req["photo"]), int(req.get("long") or 1600))
    H, W = im.shape[:2]
    out = im.copy()
    font = cv2.FontFace("sans")                           # carries Cyrillic, unlike the Hershey fonts
    th, size = max(2, round(max(H, W) / 500)), max(14, round(max(H, W) / 55))
    marks = [(m, tuple(int(v) for v in reversed(m["rgb"]))) for m in req["marks"]]
    for m, bgr in marks:
        rings = [np.round(np.float64(p) * s).astype(np.int32).reshape(-1, 1, 2) for p in [m["outline"], *m.get("parts", [])]]
        cv2.polylines(out, rings, True, (0, 0, 0), th + 2, cv2.LINE_AA)
        cv2.polylines(out, rings, True, bgr, th, cv2.LINE_AA)
    for m, bgr in marks:                                  # the numbers after every line, so none is crossed out
        x, y = (int(round(v * s)) for v in m["at"])
        cv2.circle(out, (x, y), size, (0, 0, 0), -1, cv2.LINE_AA)
        cv2.circle(out, (x, y), size, bgr, th, cv2.LINE_AA)
        text = str(m["n"])
        cv2.putText(out, text, (x - round(size * .3 * len(text)), y + round(size * .38)), (255, 255, 255), font, size, 700)
    row = round(size * 1.7)
    strip = np.full((row * len(marks) + size, W, 3), 24, np.uint8)
    for i, (m, bgr) in enumerate(marks):
        y = row * (i + 1)
        cv2.rectangle(strip, (size, y - size), (2 * size, y), bgr, -1)
        cv2.putText(strip, m["text"], (3 * size, y - 1), (235, 235, 235), font, size, 400)
    written(req["out"], np.vstack([out, strip]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return {"size": [W, H + strip.shape[0]], "photo_size": [W, H], "scale": round(s, 6)}


# ---- fold: the test `loop_pin.py anchors` runs, on the fields loop_seq.py and transitions.py build from the points ----
# mls_affine and border_weight are copied from transitions.py (2026-09-14), anchor_fields' arithmetic and soft_field from
# loop_seq.py (2026-12-24); studio/tests/integration/test_select_region.py compares them with the originals.

def mls_affine(p_src, p_dst, h, w, stride):
    p, q = np.asarray(p_src, np.float64), np.asarray(p_dst, np.float64)
    gx, gy = np.meshgrid(np.arange(0, w, stride, dtype=np.float64), np.arange(0, h, stride, dtype=np.float64))
    v = np.stack([gx, gy], -1).reshape(-1, 2)
    wgt = 1.0 / (((v[:, None, :] - p[None, :, :]) ** 2).sum(-1) + 1e-6)
    ws = wgt.sum(1, keepdims=True)
    ps, qs = (wgt @ p) / ws, (wgt @ q) / ws
    ph, qh = p[None, :, :] - ps[:, None, :], q[None, :, :] - qs[:, None, :]
    M = np.einsum("mn,mni,mnj->mij", wgt, ph, ph) + np.eye(2)[None] * 1e-6
    T = np.linalg.solve(M, np.einsum("mn,mni,mnj->mij", wgt, ph, qh))
    f = np.einsum("mi,mij->mj", v - ps, T) + qs
    return cv2.resize((f - v).reshape(*gx.shape, 2).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)


def border_weight(h, w, falloff):
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    dist = np.minimum(np.minimum(gx, w - 1 - gx), np.minimum(gy, h - 1 - gy))
    t = np.clip(dist / max(1.0, falloff * min(h, w)), 0.0, 1.0)
    return (t * t * (3.0 - 2.0 * t)).astype(np.float32)


def soft_field(pts, disp, h, w, sigma, stride=8):
    gx, gy = np.meshgrid(np.arange(0, w, stride, dtype=np.float32), np.arange(0, h, stride, dtype=np.float32))
    wgt = np.exp(-((gx[..., None] - pts[:, 0]) ** 2 + (gy[..., None] - pts[:, 1]) ** 2) / (2.0 * sigma * sigma))
    f = (wgt[..., None] * disp[None, None]).sum(2) / (wgt.sum(2) + float(np.exp(-2.5 ** 2 / 2)))[..., None]
    return cv2.resize(f.astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)


def fields(e, h, w, px, stride=4):
    """A leg's two displacement fields, A toward B and B toward A, on a grid `px` times the canvas."""
    a = np.float32(e["pairs"]).reshape(-1, 4) * px
    if len(a) < 3:
        raise Refused("matched points need three rows or more")
    both, sa, sb = (np.float32(e.get(k) or []).reshape(-1, 4) * px for k in ("soft", "soft_a", "soft_b"))
    gain, sigma = float(e.get("gain", 1.0)), float(e.get("sigma", 140.0)) * px
    slide = float(e.get("gain_slide", gain))
    out = []
    for src, dst, soft, one in ((a[:, :2], a[:, 2:], both, sa), (a[:, 2:], a[:, :2], both[:, [2, 3, 0, 1]], sb)):
        d = mls_affine(src, dst, h, w, stride)
        rows = np.vstack([soft, one])
        if len(rows):
            g = np.r_[np.full(len(soft), gain, np.float32), np.full(len(one), slide, np.float32)][:, None]
            y, x = (np.clip(rows[:, k].round().astype(int), 0, n - 1) for k, n in ((1, h), (0, w)))
            d = d + soft_field(rows[:, :2], g * (rows[:, 2:] - rows[:, :2] - d[y, x]), h, w, sigma)
        out.append(d)
    return out


def folded(d):
    """The shares of the picture where the field folds or nearly does and where it turns over, and the smallest determinant."""
    jx, jy = np.gradient(d[..., 0], axis=1), np.gradient(d[..., 0], axis=0)
    kx, ky = np.gradient(d[..., 1], axis=1), np.gradient(d[..., 1], axis=0)
    det = (1 + jx) * (1 + ky) - jy * kx
    return float((det < FOLD_DET).mean()), float((det < 0).mean()), float(det.min())


def cmd_fold(req):
    """Per entry the worse of the two directions, on a grid of a quarter of the canvas, as loop_pin.py measures it."""
    W, H = req["canvas"]
    q = max(1.0, max(W, H) / 480)                         # loop_pin's quarter of 1920 px, whatever the canvas
    h, w = max(8, int(H / q)), max(8, int(W / q))
    bw = border_weight(h, w, float(req["falloff"]))[..., None] if req.get("falloff") else None
    out = []
    for e in req["entries"]:
        ds = [d if bw is None else d * bw for d in fields(e, h, w, 1 / q)]
        each = [folded(d) for d in ds]
        out.append({"fold_share": round(max(e[0] for e in each), 5), "turned_share": round(max(e[1] for e in each), 5),
                    "det_min": round(min(e[2] for e in each), 3),
                    "max_move_px": round(max(float(np.hypot(d[..., 0], d[..., 1]).max()) for d in ds) * q, 1)})
    return {"entries": out}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    for name, what in (("select", "strokes to a mask PNG"), ("overlay", "a photo with its marks drawn"), ("fold", "how far matched points fold the picture"),
                       ("develop", "a HEIC or RAW photo to a JPEG")):
        sp.add_parser(name, help=what).add_argument("request", help="the request, a JSON file")
    a = ap.parse_args()
    try:
        req = json.loads(sys.stdin.read() if a.request == "-" else Path(a.request).read_text())
        print(json.dumps({"ok": True, **{"select": cmd_select, "overlay": cmd_overlay, "fold": cmd_fold, "develop": cmd_develop}[a.cmd](req)}))
    except Refused as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        sys.exit(2)


if __name__ == "__main__":
    main()
