#!/usr/bin/env python3
"""Painted marks -> the layer tables director_render.py reads, with no model and no weights.

The renderer finds the things of a photo in a layer table: <layers>/<pair>_S/layers.json and layers.npz for the start
photo, <pair>_F for the finish photo. The catalogued tables came from a segmentation model whose weights are gone from
this laptop (backlog T166). This script writes the same two files from the masks he painted in the studio.

Usage: marks_to_layers.py PAIR OUT --photo-a A.jpg --photo-b B.jpg [--marks <job>/marks/marks.json]
                          [--base-layers DIR] [--base-mattes DIR] [--max-long 1920]

It writes, into the new folder OUT:
  layers/<pair>_S/layers.{json,npz}, layers/<pair>_F/...   the tables; `element` is one unsigned 16-bit id per pixel
  mattes/<pair>_S/el_<id>.png, ...                         links to the base mattes; a painted element has none
  tables.json                                              what became of every mark: its element, its fits, its light

The rules (benchmarks/runs/2026-12-27/studio/agents/e_select_video.md, part 2, "Six traps"):
- The canvas belongs to the pair: transitions.common_canvas(A, B, 1920, "finish"), then the centred cover crop. A mask
  at the photo's size passes the same crop with nearest-neighbour sampling; `outside_share` is what the crop cut off.
- One id per pixel. The later mark wins, with one exception: a surface is laid first, whatever its place in the list. A
  surface is a mark over half of the canvas or more, or a mark whose partner is one, so a man painted before the wall
  behind him is not lost.
- With --base-layers a photo that has a table of the same canvas keeps it. The painted ids start above the highest id of
  both photos, so an id at or above `first_id` is a painted one on either side. The mark m7 is the element
  first_id + 6 for good: a mark painted again keeps its element, and a plan that names it takes the new shape.
- `group` comes from the words of the label, else from the meaning. director_render.py puts the groups person, furniture,
  ceiling, wall and object in front of a container; a surface without a label is an `opening`, which it does not.
- A container is a shape, so each mark is fitted by four corners (clockwise from the top left, convex) and by a circle.
  The fit is made to the convex hull of the mark without its thin spurs, and `overlap` is measured against the mark
  itself (the shared area over the joint area). `best` names the larger one.
- `light` measures a bright disc inside a mark: the luma at which its area changes least from one level to the next, the
  radius there and how round it is. A plan writes that luma as `min_L` and `blob_L`.

Marks on a frame of a clip, and the meanings that say nothing to this renderer, are left out by name in `skipped`. A mark
whose photo changed since he painted it ends the run with a FAILED: line and nothing written.
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys
import time
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import transitions as T  # noqa: E402

SIDES = {"A": "S", "B": "F"}
MEANINGS = ("becomes", "stays in front")
SURFACE_SHARE = 0.5
"""A mark over this share of the canvas is a surface: the thing the others stand before."""
FIT_LONG = 320
"""The long side in px at which the four corners are searched; the corners themselves are kept in canvas px."""
GROUP_WORDS = (
    ("person", "person people man men woman women boy girl child children kid crowd face figure guy lady friend friends"),
    ("opening", "window windows pane panes door doorway screen mirror glass opening arch gate portal frame"),
    ("ceiling", "ceiling roof"),
    ("wall", "wall walls bricks brick fence"),
    ("luminary", "sun moon"),
    ("light", "light lights lamp lantern bulb glow"),
    ("cloud", "cloud clouds"),
    ("sky", "sky heaven"),
    ("water", "water sea river lake reflection"),
    ("building", "building buildings house houses city skyline tower bridge"),
    ("tree", "tree trees forest"),
    ("vegetation", "bush bushes grass leaves plant plants flower flowers"),
    ("vehicle", "car cars bus truck bike bicycle boat train"),
    ("animal", "dog cat bird horse animal"),
    ("furniture", "sofa chair table bench bed desk couch"),
    ("picture", "painting poster mural graffiti picture photo"),
    ("floor", "floor"),
    ("ground", "ground road street pavement sand"),
)


class Failed(Exception):
    """The run cannot go on; the message is the FAILED: line."""


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ the marks
def side_of(mark):
    """A or B for a mark on a photo of the pair, None for one on a frame of a clip."""
    on = mark.get("on") or {}
    if on.get("kind") != "photo":
        return None
    role = on.get("role") or {0: "A", 1: "B"}.get(on.get("index"))
    return role if role in SIDES else None


def number_of(mid):
    """The number in a mark's id: 7 for m7."""
    n = re.fullmatch(r"m([1-9]\d{0,3})", str(mid))
    if not n:
        raise Failed(f"a mark's id is m1 to m9999, not {mid!r}")
    return int(n[1])


def group_of(label, surface):
    """The layer group of a mark: the first group with a word of the label, else `opening` for a surface, `object` for
    a thing."""
    words = set(re.findall(r"[a-z]+", str(label or "").lower()))
    for group, names in GROUP_WORDS:
        if words & set(names.split()):
            return group
    return "opening" if surface else "object"


def cover_nn(m, W, H):
    """transitions.cover with nearest-neighbour sampling: the crop of a mask is the crop of its photo."""
    h, w = m.shape
    s = max(W / w, H / h)
    r = cv2.resize(m, (max(W, round(w * s)), max(H, round(h * s))), interpolation=cv2.INTER_NEAREST)
    y, x = (r.shape[0] - H) // 2, (r.shape[1] - W) // 2
    return r[y:y + H, x:x + W]


def box_of(m):
    x, y, w, h = cv2.boundingRect(m)
    return [x, y, x + w, y + h]


def crop_of(w, h, W, H):
    """The part of a w x h photo that the canvas shows, [x0, y0, x1, y1] in the photo's px."""
    s = max(W / w, H / h)
    x, y = (max(W, round(w * s)) - W) // 2, (max(H, round(h * s)) - H) // 2
    return [round(x / s, 1), round(y / s, 1), round((x + W) / s, 1), round((y + H) / s, 1)]


# ------------------------------------------------------------------ the fits
def solid(m):
    """The mark without its thin spurs and its crumbs: an opening by a hundredth of its box, then every part of at least
    a twentieth of the whole. A mark thinner than that stays as it is."""
    x, y, w, h = cv2.boundingRect(m)
    k = max(3, int(0.02 * math.hypot(w, h))) | 1
    o = cv2.morphologyEx(cv2.copyMakeBorder(m, k, k, k, k, cv2.BORDER_REPLICATE), cv2.MORPH_OPEN,
                         cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))[k:-k, k:-k]
    if o.sum() < 0.5 * m.sum():
        return m
    n, lab, st, _ = cv2.connectedComponentsWithStats(o, 8)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 0.05 * o.sum()]
    return np.isin(lab, keep).astype(np.uint8)


def overlap(a, b):
    """The shared area of two masks over their joint area."""
    joint = float((a | b).sum())
    return float((a & b).sum()) / joint if joint else 0.0


def clockwise(q):
    """Four corners in clockwise order as the picture shows them (y runs down), from the top left one."""
    q = np.asarray(q, np.float64)
    c = q.mean(0)
    q = q[np.argsort(np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0]))]
    return np.roll(q, -int(np.argmin(q.sum(1))), axis=0)


def convex(q):
    """Whether four corners in clockwise order make a convex shape with four real corners."""
    d = np.roll(q, -1, axis=0) - q
    cross = d[:, 0] * np.roll(d[:, 1], -1) - d[:, 1] * np.roll(d[:, 0], -1)
    return bool((cross > 1e-6).all())


def fit_quad(hull, W, H):
    """The four corners that overlap the hull best. Three first guesses (OpenCV's four-sided polygon around it, the
    turned box, the upright box), then each corner is moved while the overlap grows, by 32 px of the search size and
    halved down to 1. A corner stays inside the canvas."""
    s = min(1.0, FIT_LONG / max(W, H))
    w, h = max(8, round(W * s)), max(8, round(H * s))
    sx, sy = w / W, h / H
    pts = (hull.reshape(-1, 2) * [sx, sy]).astype(np.float32)
    target = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(target, np.round(pts).astype(np.int32), 1)

    def score(q):
        m = np.zeros((h, w), np.uint8)
        cv2.fillConvexPoly(m, np.round(q * 16).astype(np.int32), 1, shift=4)
        return overlap(m, target)

    x, y, bw, bh = cv2.boundingRect(pts)
    guesses = [np.array([[x, y], [x + bw, y], [x + bw, y + bh], [x, y + bh]], np.float64), cv2.boxPoints(cv2.minAreaRect(pts))]
    if len(pts) > 4:
        guesses.append(cv2.approxPolyN(pts, 4, ensure_convex=True).reshape(-1, 2))
    best, top = None, -1.0
    for g in guesses:
        if len(g) != 4:
            continue
        q = clockwise(np.clip(g, 0, [w - 1, h - 1]))
        if not convex(q):
            continue
        v = score(q)
        step = 32.0
        while step >= 1.0:
            moved = False
            for i in range(4):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                    c = q.copy()
                    c[i] = np.clip(c[i] + [dx * step, dy * step], 0, [w - 1, h - 1])
                    if convex(c) and (vc := score(c)) > v + 1e-6:
                        q, v, moved = c, vc, True
            if not moved:
                step /= 2.0
        if v > top:
            best, top = q, v
    if best is None:
        return None
    # the search's last pixel is the canvas's last pixel, so a mark that reaches the frame's edge gets a corner on it
    return clockwise(best / [w - 1, h - 1] * [W - 1, H - 1])


def fits_of(m):
    """The four corners, the circle and the upright box of a mark, each with its overlap with the mark itself."""
    H, W = m.shape
    core = solid(m)
    ys, xs = np.nonzero(core)
    hull = cv2.convexHull(np.stack([xs, ys], 1).astype(np.int32))
    out = {}
    if len(hull) >= 3 and (q := fit_quad(hull, W, H)) is not None:
        d = np.zeros((H, W), np.uint8)
        cv2.fillConvexPoly(d, np.round(q).astype(np.int32), 1)
        out["quad"] = {"points": [[round(float(v), 1) for v in p] for p in q], "overlap": round(overlap(d, m), 3)}
    (cx, cy), r = cv2.minEnclosingCircle(hull.astype(np.float32))
    d = np.zeros((H, W), np.uint8)
    cv2.circle(d, (round(cx), round(cy)), round(r), 1, -1)
    out["disc"] = {"center": [round(cx, 1), round(cy, 1)], "radius": round(r, 1), "overlap": round(overlap(d, m), 3)}
    x, y, w, h = cv2.boundingRect(hull)
    d = np.zeros((H, W), np.uint8)
    d[y:y + h, x:x + w] = 1
    out["rect"] = {"box": [x, y, x + w, y + h], "overlap": round(overlap(d, m), 3)}
    out["best"] = max((k for k in ("quad", "disc") if k in out), key=lambda k: out[k]["overlap"])
    return out


def light_of(L, m):
    """The bright disc inside a mark. For each luma level the largest blob at or above it inside the mark (grown by a
    tenth of its size) has an area; at a real edge the area hardly moves from one level to the next. The level in the
    middle of the longest steady run is the cut. None when the mark holds no steady blob."""
    x, y, w, h = cv2.boundingRect(m)
    g = max(3, int(0.1 * max(w, h))) | 1
    region = cv2.dilate(m, np.ones((g, g), np.uint8)).astype(bool)
    x, y, w, h = cv2.boundingRect(region.astype(np.uint8))
    sub, reg = L[y:y + h, x:x + w], region[y:y + h, x:x + w]
    peak = float(sub[reg].max())
    rows = []
    for lev in range(int(peak) - 2, max(20, int(np.median(sub[reg]))), -4):
        n, lab, st, cen = cv2.connectedComponentsWithStats(((sub >= lev) & reg).astype(np.uint8), 8)
        if n < 2:
            continue
        k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        a = int(st[k, cv2.CC_STAT_AREA])
        if a < 12:
            continue
        pts = np.stack(np.nonzero(lab == k)[::-1], 1).astype(np.int32)
        rows.append({"level": lev, "area": a, "center": cen[k], "round": a / (math.pi * max(1.0, cv2.minEnclosingCircle(pts)[1]) ** 2)})
    runs, start = [], 0
    for i in range(1, len(rows) + 1):
        if i == len(rows) or rows[i]["area"] > 1.12 * rows[i - 1]["area"]:       # the blob grew by over 6 % of its radius in 4 levels
            runs.append((i - start, start))
            start = i
    if not runs or max(runs)[0] < 3:
        return None
    n, i0 = max(runs, key=lambda t: (t[0], -t[1]))
    r = rows[i0 + n // 2]
    return {"center": [round(float(r["center"][0]) + x, 1), round(float(r["center"][1]) + y, 1)],
            "radius": round(math.sqrt(r["area"] / math.pi), 1), "cut_L": int(r["level"]), "peak_L": round(peak, 1),
            "steady_levels": 4 * (n - 1), "roundness": round(r["round"], 3)}


# ------------------------------------------------------------------ the tables
def base_table(root, photo, W, H):
    """A photo's catalogued table when it stands on this pair's canvas: (layers.json, the arrays of the npz), else the
    reason it is not used."""
    d = Path(root) / photo
    if not (d / "layers.json").is_file() or not (d / "layers.npz").is_file():
        return None, None, "no table"
    doc = json.loads((d / "layers.json").read_text())
    if list(doc.get("canvas") or []) != [W, H]:
        return None, None, f"its canvas is {doc.get('canvas')}, this pair's is {[W, H]}"
    with np.load(d / "layers.npz") as z:
        arrays = {k: z[k] for k in z.files}
    return doc, arrays, None


def read_marks(path, photos, sizes):
    """The marks on photo A and B in their order, each with its mask at the photo's size; the others by name."""
    doc = json.loads(Path(path).read_text())
    rows = doc["marks"] if isinstance(doc, dict) else doc
    job = Path(path).resolve().parent.parent
    used, skipped = [], []
    for m in rows:
        side = side_of(m)
        if side is None:
            skipped.append({"mark": m.get("id"), "why": "it stands on a frame of a clip, not on a photo"})
            continue
        if m.get("meaning") not in MEANINGS:
            skipped.append({"mark": m.get("id"), "why": f"the meaning {m.get('meaning')!r} sets nothing in a directed clip"})
            continue
        want = (m.get("image") or {}).get("sha256")
        if want and want != photos[side]["sha256"]:
            raise Failed(f"the mark {m.get('id')} was painted on another file than {photos[side]['path']}: paint it again")
        f = job / str(m.get("mask"))
        im = cv2.imread(str(f), cv2.IMREAD_GRAYSCALE) if f.is_file() else None
        if im is None:
            raise Failed(f"the mask {m.get('mask')} of the mark {m.get('id')} cannot be read")
        if im.shape != sizes[side]:
            raise Failed(f"the mask of the mark {m.get('id')} is {im.shape[1]} x {im.shape[0]}, its photo {sizes[side][1]} x {sizes[side][0]}")
        used.append({**m, "side": side, "im": im})
    return used, skipped


def write_table(out, base, photo, side, canvas, marks, layers, sources):
    """One photo's table: the base's arrays with the marks laid over them in the given order. `sources`: the roots of the
    base mattes and of the new ones."""
    W, H = canvas
    doc, arrays, why = base
    arrays = dict(arrays or {})
    el = arrays.get("element")
    el = np.zeros((H, W), np.uint16) if el is None else el.astype(np.uint16).copy()
    for m in marks:
        el[m["canvas_mask"] > 0] = m["element"]
    counts = np.bincount(el.ravel(), minlength=65536)
    rows = []
    for e in (doc or {}).get("elements") or []:
        rows.append({**e, "area_share": round(float(counts[int(e["id"])]) / (W * H), 6)} if marks else dict(e))
    for m in marks:
        box = box_of((el == m["element"]).astype(np.uint8))
        rows.append({"id": m["element"], "label": m.get("label") or f"{m.get('colour')} mark", "group": m["group"], "route": "painted",
                     "mark": m["id"], "area_share": round(float(counts[m["element"]]) / (W * H), 6), "box": box})
    d = layers / photo
    d.mkdir(parents=True)
    arrays["element"] = el
    np.savez_compressed(d / "layers.npz", **arrays)
    new = {**(doc or {}), "photo": photo, "canvas_mode": "pair", "canvas": [W, H], "elements": rows}
    (d / "layers.json").write_text(json.dumps(new, indent=1))
    base_mattes, mattes = sources
    n = 0
    if doc is not None and base_mattes:
        (mattes / photo).mkdir(parents=True, exist_ok=True)
        for f in sorted((Path(base_mattes) / photo).glob("el_*.png")):
            os.symlink(f.resolve(), mattes / photo / f.name)
            n += 1
    return {"base": doc is not None, "why_no_base": why, "elements": len(rows), "painted": len(marks), "mattes": n}


def build(a):
    t0 = time.time()
    out = Path(a.out)
    if out.exists():
        raise Failed(f"{out} exists: a set of tables is never overwritten")
    files = {"A": a.photo_a, "B": a.photo_b}
    full = {s: T.load_image_rgb(p) for s, p in files.items()}
    photos = {s: {"path": str(p), "sha256": sha256(p)} for s, p in files.items()}
    sizes = {s: im.shape[:2] for s, im in full.items()}
    W, H = T.common_canvas(full["A"], full["B"], a.max_long, "finish")
    marks, skipped = read_marks(a.marks, photos, sizes) if a.marks else ([], [])
    base = {s: base_table(a.base_layers, f"{a.pair}_{x}", W, H) if a.base_layers else (None, None, "none was named") for s, x in SIDES.items()}
    first = 1 + max([0] + [int(b[1]["element"].max()) for b in base.values() if b[1] is not None]
                    + [int(e["id"]) for b in base.values() if b[0] for e in b[0].get("elements") or []])
    for m in marks:
        m["canvas_mask"] = (cover_nn(m["im"], W, H) > 127).astype(np.uint8)
        m["share"] = float(m["canvas_mask"].mean())
        whole = float((m["im"] > 127).mean())
        x0, y0, x1, y1 = crop_of(sizes[m["side"]][1], sizes[m["side"]][0], W, H)
        kept = m["share"] * (x1 - x0) * (y1 - y0) / float(m["im"].size)
        m["outside"] = max(0.0, 1.0 - kept / whole) if whole > 0 else 1.0
    big = {m["id"] for m in marks if m["share"] >= SURFACE_SHARE}
    for m in marks:
        m["surface"] = m["id"] in big or m.get("partner") in big
        m["group"] = group_of(m.get("label"), m["surface"])
    order = [m for m in marks if m["surface"]] + [m for m in marks if not m["surface"]]
    on_canvas = []
    for m in order:
        if m["canvas_mask"].sum() < 64:
            skipped.append({"mark": m["id"], "why": "it lies outside the part of the photo that the clip shows"})
        else:
            m["element"] = first + number_of(m["id"]) - 1
            on_canvas.append(m)
    part = out.with_name(out.name + f".{os.getpid()}.tmp")
    layers, mattes = part / "layers", part / "mattes"
    mattes.mkdir(parents=True)
    L = {s: cv2.cvtColor(T.cover(im, W, H), cv2.COLOR_RGB2LAB)[..., 0].astype(np.float32) for s, im in full.items()}
    tables, seen = {}, {}
    for s, x in SIDES.items():
        photo = f"{a.pair}_{x}"
        mine = [m for m in on_canvas if m["side"] == s]
        tables[s] = {"photo": photo, **write_table(part, base[s], photo, s, (W, H), mine, layers, (a.base_mattes, mattes))}
        seen[s] = np.load(layers / photo / "layers.npz")["element"]
    rows = []
    for m in on_canvas:
        cm = m["canvas_mask"]
        left = float((seen[m["side"]] == m["element"]).mean())
        rows.append({"mark": m["id"], "side": m["side"], "element": m["element"], "group": m["group"], "label": m.get("label") or "",
                     "colour": m.get("colour"), "meaning": m["meaning"], "partner": m.get("partner"), "surface": m["surface"],
                     "share": round(m["share"], 4), "outside_share": round(m["outside"], 4), "covered_share": round(max(0.0, 1.0 - left / m["share"]), 4),
                     "box": [int(v) for v in box_of(cm)], "mean_L": round(float(L[m["side"]][cm > 0].mean()), 1), "fit": fits_of(cm), "light": light_of(L[m["side"]], cm)})
        if m["outside"] > 0.02:
            print(f"INFO marks: {100 * m['outside']:.0f} % of the mark {m['id']} lies outside the part of the photo that the clip shows")
    for r in rows:
        # what stands before a pane: the share of the thing's own pixels that lie inside the pane's four corners
        r["inside"] = {}
        for t in rows:
            if t["surface"] and t["side"] == r["side"] and t["mark"] != r["mark"] and not r["surface"] and "quad" in t["fit"]:
                q = np.zeros((H, W), np.uint8)
                cv2.fillConvexPoly(q, np.round(np.array(t["fit"]["quad"]["points"])).astype(np.int32), 1)
                own = seen[r["side"]] == r["element"]
                r["inside"][t["mark"]] = round(float(q[own].mean()), 4) if own.any() else 0.0
    for s, x in SIDES.items():
        if a.base_layers and not tables[s]["base"]:
            print(f"INFO marks: no catalogued table for {a.pair}_{x} ({tables[s]['why_no_base']}); its table holds the painted marks only")
    doc = {"pair": a.pair, "canvas": [W, H], "max_long": a.max_long, "first_id": first, "photos": photos, "sizes": {s: [v[1], v[0]] for s, v in sizes.items()},
           "crop": {s: crop_of(v[1], v[0], W, H) for s, v in sizes.items()}, "tables": tables, "marks": rows, "skipped": skipped,
           "marks_sha256": sha256(a.marks) if a.marks else None, "script_md5": hashlib.md5(Path(__file__).read_bytes()).hexdigest(), "wall_s": round(time.time() - t0, 2)}
    (part / "tables.json").write_text(json.dumps(doc, indent=1))
    os.replace(part, out)
    print(json.dumps({"out": str(out), "canvas": [W, H], "painted": len(rows), "skipped": len(skipped), "wall_s": doc["wall_s"]}))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("pair", help="the pair's name: the tables are <pair>_S and <pair>_F, as director_render.py names them")
    ap.add_argument("out", help="the folder to make; one that exists is refused")
    ap.add_argument("--photo-a", required=True, help="the start photo's file")
    ap.add_argument("--photo-b", required=True, help="the finish photo's file")
    ap.add_argument("--marks", default="", help="the job's marks/marks.json; without it the tables hold the base elements, or none")
    ap.add_argument("--base-layers", default="", help="a root of layer tables whose elements stay under the painted ones")
    ap.add_argument("--base-mattes", default="", help="the root of the mattes of those elements")
    ap.add_argument("--max-long", type=int, default=1920, help="the canvas's long side in px")
    try:
        build(ap.parse_args())
    except (Failed, T.TransitionError) as e:
        print(f"FAILED: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
