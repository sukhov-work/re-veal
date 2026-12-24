#!/usr/bin/env python3
"""Pin a sequence of stills on one object (2026-12-24, the snowman loop).

`loop_seq.py prep` registers stills on their background by one homography. A set shot from many spots with two
cameras over two weeks has no shared background to fit: the object the clip is about must stay put instead.
This script writes a prep folder (`k<i>.png`, `prep.json`) that `loop_seq.py render` reads as is, from a table of
readings (one row per still: the object's floor contact point, a scale, a roll).

  loop_pin.py develop SRC --out RUN --order "1,1-2,2,..."   upright JPEGs `raw/NN_<name>.jpg`, gridded proxies
                                                           `read/NN_<name>.jpg`, `develop.json` (size, camera, date)
  loop_pin.py pin RUN --readings A.json,B.json --cfg CFG.json --out PREP [--canvas 1080x1620] [--pivot 0.55,0.90] [--fill]
                                                           one similarity per still about the pivot (scale from the
                                                           readings' yardsticks), then the cfg's steps: a floor-plane
                                                           map between stills that show the same tiles, a feature
                                                           polish, tone anchors, registered donors for uncovered
                                                           canvas; `k<i>.png`, `cover<i>.png`, `pin.json`, `strip.jpg`
  loop_pin.py page RUN --seq NAME --notes NOTES.json       `RUN/index.html`: the clips, the numbers, the pinned stills

The sources are read in place and never written.
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps

READ_LONG = 2000                 # the gridded proxies' long edge


def log(m):
    print(m, file=sys.stderr, flush=True)


def load_upright(p):
    """BGR pixels with the EXIF orientation applied, and the EXIF facts a reader of the set needs."""
    im = Image.open(p)
    ex = im.getexif()
    sub = ex.get_ifd(0x8769) if ex else {}
    facts = {"camera": ex.get(272), "date": ex.get(306), "orientation": ex.get(274),
             "focal_35": sub.get(0xA405), "focal": float(sub[0x920A]) if 0x920A in sub else None}
    im = ImageOps.exif_transpose(im).convert("RGB")
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR), facts


def grid(im, long=READ_LONG):
    """A proxy with a labelled grid every tenth of each side (the labels are fractions of the side)."""
    s = long / max(im.shape[:2])
    g = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = g.shape[:2]
    for i in range(1, 10):
        x, y = int(round(w * i / 10)), int(round(h * i / 10))
        cv2.line(g, (x, 0), (x, h - 1), (0, 255, 255), 1); cv2.line(g, (0, y), (w - 1, y), (0, 255, 255), 1)
        for org, txt in (((x + 3, 22), f".{i}"), ((3, y - 5), f".{i}")):
            cv2.putText(g, txt, org, 0, 0.7, (0, 0, 0), 4); cv2.putText(g, txt, org, 0, 0.7, (0, 255, 255), 2)
    return g


def cmd_develop(a):
    src, out = Path(a.src), Path(a.out)
    (out / "raw").mkdir(parents=True, exist_ok=True); (out / "read").mkdir(exist_ok=True)
    files = {p.stem.lower(): p for p in src.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")}
    rows = []
    for i, name in enumerate(a.order.split(",")):
        p = files.get(name.strip().lower())
        if p is None:
            sys.exit(f"FAILED: no still named {name} in {src}")
        im, facts = load_upright(p)
        stem = f"{i:02d}_{name.strip()}"
        cv2.imwrite(str(out / "raw" / f"{stem}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 97])
        cv2.imwrite(str(out / "read" / f"{stem}.jpg"), grid(im), [cv2.IMWRITE_JPEG_QUALITY, 88])
        rows.append({"i": i, "name": name.strip(), "source": str(p), "size": [im.shape[1], im.shape[0]], **facts})
        log(f"develop: {stem} {im.shape[1]}x{im.shape[0]} {facts}")
    (out / "develop.json").write_text(json.dumps(rows, indent=1))


# ---- pin: one similarity per still about the object's floor contact point ----

YARD_W = {"tile": 1.0, "table": 1.0, "ball": 1.0, "head": 0.3}     # the weights of the yardsticks in the scale fit


def plane_scale(quad_px, nx, ny, at_px):
    """A quad that images an nx-by-ny block of unit squares on a plane: the px per unit at image point `at_px`
    (the larger singular value of the plane-to-image map there: the scale across the view; the smaller one is
    foreshortened by the camera's pitch)."""
    src = np.float32([[0, 0], [nx, 0], [nx, ny], [0, ny]])
    H = cv2.getPerspectiveTransform(src, np.float32(quad_px)).astype(np.float64)
    q = np.linalg.inv(H) @ np.array([at_px[0], at_px[1], 1.0]); u, v = q[0] / q[2], q[1] / q[2]

    def f(a, b):
        r = H @ np.array([a, b, 1.0]); return r[:2] / r[2]
    e = 1e-3
    J = np.column_stack([(f(u + e, v) - f(u - e, v)) / (2 * e), (f(u, v + e) - f(u, v - e)) / (2 * e)])
    sv = np.linalg.svd(J, compute_uv=False)
    return float(sv[0]), float(sv[1])


def horizon_roll(quad_px, nx, ny, w):
    """The tilt (degrees, positive when it falls to the right) of the vanishing line of the plane a tile block lies in."""
    H = cv2.getPerspectiveTransform(np.float32([[0, 0], [nx, 0], [nx, ny], [0, ny]]), np.float32(quad_px)).astype(np.float64)
    la, lb, lc = np.linalg.inv(H).T @ np.array([0.0, 0.0, 1.0])
    y_at = lambda x: -(la * x + lc) / lb                                              # noqa: E731
    return float(np.degrees(np.arctan2(y_at(w) - y_at(0.0), w)))


def yard_readings(rd, sizes, groups):
    """(still, yardstick, px) rows from the readers' table. `groups`: name -> the stills that show one same body."""
    rows = []
    for i, (w, h) in enumerate(sizes):
        r = rd.get(f"{i:02d}") or {}
        px = lambda pt: (pt[0] * w, pt[1] * h)                                       # noqa: E731
        piv = px(r["pivot"]) if r.get("pivot") else None
        if not r.get("tiles") and r.get("floor_tile_fit"):         # a reader's computed tile (a camera model fitted to the joints)
            r["tiles"] = {"quad": r["floor_tile_fit"], "nx": 1, "ny": 1, "fitted": True}
        if r.get("tiles") and r["tiles"].get("quad"):
            q = [px(c) for c in r["tiles"]["quad"]]
            s1, _ = plane_scale(q, r["tiles"].get("nx", 1), r["tiles"].get("ny", 1), np.mean(q, axis=0))
            rows.append((i, "tile", s1))
        if r.get("table") and piv:
            q = [px(c) for c in r["table"]]
            s_p, _ = plane_scale(q, 1, 1, piv); s_c, _ = plane_scale(q, 1, 1, np.mean(q, axis=0))
            rows.append((i, "table", s_p if 0.4 < s_p / s_c < 2.5 else s_c))        # an unstable extrapolation falls back to the table's own centre
        b = r.get("body")
        if b and b.get("left") is not None and b.get("right") is not None:
            for g, members in groups.items():
                if i in members:
                    rows.append((i, f"ball:{g}", abs(b["right"] - b["left"]) * w))
        if r.get("people"):
            rows.append((i, "head", float(np.mean([abs(bx[3] - bx[1]) * h for bx in r["people"]]))))
    return rows


def fit_scales(rows, n, gauge="tile"):
    """log px(i, y) = log s_i + log m_y by weighted least squares, m_gauge = 1. Stills with no reading and
    yardsticks the gauge does not reach are returned as None (the caller interpolates along the sequence)."""
    yards = sorted({y for _, y, _ in rows})
    col = {y: n + k for k, y in enumerate(yards)}
    A, b = [], []
    for i, y, v in rows:
        w = YARD_W[y.split(":")[0]]; a = np.zeros(n + len(yards)); a[i] = w; a[col[y]] = w
        A.append(a); b.append(w * np.log(v))
    a = np.zeros(n + len(yards)); a[col[gauge]] = 1e3; A.append(a); b.append(0.0)
    A = np.array(A); b = np.array(b)
    reach, grew = {gauge}, True                        # what the gauge reaches through shared stills
    while grew:
        grew = False
        for i in range(n):
            ys = {y for j, y, _ in rows if j == i}
            if ys & reach and not ys <= reach:
                reach |= ys; grew = True
    x = np.linalg.lstsq(A, b, rcond=None)[0]
    s = [float(np.exp(x[i])) if any(j == i and y in reach for j, y, _ in rows) else None for i in range(n)]
    m = {y: (float(np.exp(x[col[y]])) if y in reach else None) for y in yards}
    res = [(i, y, round(float(np.log(v) - x[i] - x[col[y]]), 3)) for i, y, v in rows if y in reach]
    return s, m, res


def fill_gaps(s, rows, m):
    """Scales the fit left open: first from a yardstick shared with a solved still (a same-body group), then by
    interpolating log-scale along the loop."""
    s = list(s); n = len(s)
    for _ in range(4):
        for y in sorted({y for _, y, _ in rows}):
            have = [(i, v) for i, yy, v in rows if yy == y]
            known = [np.log(v) - np.log(s[i]) for i, v in have if s[i] is not None]
            if known:
                my = float(np.mean(known))
                for i, v in have:
                    if s[i] is None:
                        s[i] = float(np.exp(np.log(v) - my))
    idx = [i for i in range(n) if s[i] is not None]
    for i in range(n):
        if s[i] is None:
            lo = max([j for j in idx if j < i] or [idx[-1] - n]); hi = min([j for j in idx if j > i] or [idx[0] + n])
            t = (i - lo) / (hi - lo)
            s[i] = float(np.exp((1 - t) * np.log(s[lo % n]) + t * np.log(s[hi % n])))
    return s


def white_gains(im, strength, white, clip=(0.6, 2.4)):
    """Per-channel gains that bring the brightest twentieth of the still (snow or overcast sky) to `white`, its
    colour pulled toward neutral by `strength`."""
    sm = cv2.resize(im, None, fx=400 / max(im.shape[:2]), fy=400 / max(im.shape[:2]), interpolation=cv2.INTER_AREA).astype(np.float32)
    y = sm @ np.float32([0.114, 0.587, 0.299])
    top = sm[y >= np.percentile(y, 95)]
    mc = top.mean(axis=0); my = float(mc @ np.float32([0.114, 0.587, 0.299]))
    g = (white / my) * (my / mc) ** strength
    return np.clip(g, *clip)


def pin_matrix(piv, k, roll_deg, P):
    """The 3x3 map of a still onto the canvas: pivot `piv` (px) to canvas point P at magnification k, rolled about the pivot."""
    M = cv2.getRotationMatrix2D(piv, roll_deg, k)
    M[0, 2] += P[0] - piv[0]; M[1, 2] += P[1] - piv[1]
    return np.vstack([M, [0, 0, 1]])


def warp_raw(im, M3, W, H):
    """The still through M3 onto the canvas (an area-filtered reduction first, then a near-unit cubic warp) and its coverage."""
    s = float(np.sqrt(abs(np.linalg.det(M3[:2, :2]))))
    if s < 0.9:
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); M3 = M3 @ np.diag([1 / s, 1 / s, 1.0])
    out = cv2.warpPerspective(im, M3, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    refl = cv2.warpPerspective(im, M3, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    cov = cv2.warpPerspective(np.full(im.shape[:2], 255, np.uint8), M3, (W, H), flags=cv2.INTER_NEAREST, borderValue=0)
    return out, cv2.erode(cov, np.ones((5, 5), np.uint8)), refl


def similarity_onto(can_i, can_j, box, min_inliers=30):
    """The similarity (shift, scale, turn) that carries pinned canvas i onto pinned canvas j, fitted on SIFT matches
    inside `box` (canvas fractions x0, y0, x1, y1) of both: the object itself, where a plane's map has no meaning."""
    H, W = can_i.shape[:2]
    m = np.zeros((H, W), np.uint8); m[int(box[1] * H):int(box[3] * H), int(box[0] * W):int(box[2] * W)] = 255
    sift = cv2.SIFT_create(8000)
    ki, di = sift.detectAndCompute(cv2.cvtColor(can_i, cv2.COLOR_BGR2GRAY), m)
    kj, dj = sift.detectAndCompute(cv2.cvtColor(can_j, cv2.COLOR_BGR2GRAY), m)
    good = [a for a, b in cv2.BFMatcher().knnMatch(di, dj, k=2) if a.distance < 0.75 * b.distance]
    info = {"method": "sift + similarity (ransac 3 px) inside a box", "matches": len(good), "inliers": 0}
    if len(good) < min_inliers:
        return None, info
    A, inl = cv2.estimateAffinePartial2D(np.float32([ki[g.queryIdx].pt for g in good]), np.float32([kj[g.trainIdx].pt for g in good]),
                                         method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=5000, confidence=0.999)
    info["inliers"] = int(inl.sum()) if inl is not None else 0
    if A is None or info["inliers"] < min_inliers:
        return None, info
    info["scale"] = round(float(np.hypot(A[0, 0], A[1, 0])), 4); info["turn_deg"] = round(float(np.degrees(np.arctan2(A[1, 0], A[0, 0]))), 2)
    return np.vstack([A, [0, 0, 1]]), info


def refine_onto(can_i, can_j, band_i, band_j, min_inliers=None):
    """The homography that carries pinned canvas i onto pinned canvas j, fitted on the keypoints inside each canvas's
    band [y0, y1] (fractions: the floor, so the fit is the floor plane's and the far field's parallax stays out)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    import loop_seq as L
    if min_inliers:                                    # this process only: loop_seq.py's own bar (40) is for a whole registration
        L.MIN_INLIERS = int(min_inliers)
    H, W = can_i.shape[:2]
    mk = lambda b: cv2.rectangle(np.zeros((H, W), np.uint8), (0, int(b[0] * H)), (W - 1, int(b[1] * H)), 255, -1)    # noqa: E731
    Hm, info = L.register_sift(can_j, can_i, mask_ref=mk(band_j), mask=mk(band_i))
    info.pop("_pts_ref", None)
    return Hm, info


def pyr_blend(a, b, m, levels=6):
    """A Laplacian-pyramid blend of a (where m is 1) and b (where m is 0): low frequencies cross the edge over a
    wide band and detail over a narrow one, so a tone step between two photos does not draw a line."""
    a, b, m = a.astype(np.float32), b.astype(np.float32), m.astype(np.float32)
    ga, gb, gm = [a], [b], [m]
    for _ in range(levels):
        ga.append(cv2.pyrDown(ga[-1])); gb.append(cv2.pyrDown(gb[-1])); gm.append(cv2.pyrDown(gm[-1]))
    out = gm[-1][..., None] * ga[-1] + (1 - gm[-1][..., None]) * gb[-1]
    for l in range(levels - 1, -1, -1):
        sz = (ga[l].shape[1], ga[l].shape[0])
        la = ga[l] - cv2.pyrUp(ga[l + 1], dstsize=sz); lb = gb[l] - cv2.pyrUp(gb[l + 1], dstsize=sz)
        out = cv2.pyrUp(out, dstsize=sz) + gm[l][..., None] * la + (1 - gm[l][..., None]) * lb
    return np.clip(out, 0, 255)


def fill_holes(cans, donors_of, feather):
    """Canvas a still does not cover, taken from donors registered onto it (`donors_of[i]`: canvases with their coverage,
    each brought to the recipient's tone by the median ratio per channel on the pixels both cover), then from the still's
    own edge, mirrored; joined by a pyramid blend whose edge lies inside the covered area. Returns the filled canvases
    and the share each source filled."""
    out, used = {}, {}
    f = max(3, int(round(feather)))
    for i, (can, cov, refl) in cans.items():
        if (cov == 0).mean() < 1e-4:
            out[i] = can; used[i] = {}; continue
        inner = cv2.erode(cov, np.ones((6 * f + 1, 6 * f + 1), np.uint8))                           # a donor reaches 3 f inside the still's edge,
        mid = cv2.erode(cov, np.ones((4 * f + 1, 4 * f + 1), np.uint8))                             # and the blend's edge lies 2 f inside: both photos are real under it
        fill = refl.astype(np.float32)                                                           # the fallback: the still's own edge, mirrored
        have = np.zeros(can.shape[:2], bool); used[i] = {}
        for label, cj, vj in donors_of.get(i, []):
            take = (vj > 0) & ~have & (inner == 0)
            if take.sum() < 50:
                continue
            both = (cov > 0) & (vj > 0)
            a_, b_ = can[both].astype(np.float32)[::5], cj[both].astype(np.float32)[::5]
            ok = (a_.min(1) > 30) & (a_.max(1) < 240) & (b_.min(1) > 30) & (b_.max(1) < 240)
            gain = np.clip(np.median((a_[ok] + 1) / (b_[ok] + 1), axis=0), 0.6, 1.6) if ok.sum() > 500 else 1.0
            px = cj[take].astype(np.float32) * gain
            fill[take] = np.where(px > 225, 225 + (px - 225) * 0.35, px).clip(0, 255); have |= take      # a knee: a matched sky does not burn out
            used[i][label] = round(float(take.mean()), 4)
        used[i]["own edge, mirrored"] = round(float(((inner == 0) & ~have & (cov == 0)).mean()), 4)
        out[i] = pyr_blend(can, fill, cv2.GaussianBlur(mid.astype(np.float32) / 255, (0, 0), f / 2)).round().astype(np.uint8)
    return out, used


def cover_k(size, piv, P, W, H):
    """The smallest magnification at which the still covers the whole canvas with its pivot at P."""
    w, h = size
    return max(P[0] / max(piv[0], 1e-6), (W - P[0]) / max(w - piv[0], 1e-6), P[1] / max(piv[1], 1e-6), (H - P[1]) / max(h - piv[1], 1e-6))


def cmd_pin(a):
    run, out = Path(a.run), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    dev = json.loads((run / "develop.json").read_text()); n = len(dev)
    rd = {}
    for p in a.readings.split(","):
        rd.update(json.loads(Path(p).read_text()))
    cfg = json.loads(Path(a.cfg).read_text()) if a.cfg else {}
    for key, over in cfg.get("override", {}).items():          # hand corrections on top of the readers' table
        rd.setdefault(key, {}).update(over)
    sizes = [tuple(d["size"]) for d in dev]
    groups = {g: [int(x) for x in v] for g, v in cfg.get("groups", {}).items()}
    rows = yard_readings(rd, sizes, groups)
    s_fit, m, res = fit_scales(rows, n, cfg.get("gauge", "tile"))
    sig = fill_gaps(s_fit, rows, m)                            # px of the still per unit at the pivot
    W, H = (int(x) for x in a.canvas.split("x")); P = (float(a.pivot.split(",")[0]) * W, float(a.pivot.split(",")[1]) * H)
    piv = [(rd[f"{i:02d}"]["pivot"][0] * sizes[i][0], rd[f"{i:02d}"]["pivot"][1] * sizes[i][1]) for i in range(n)]
    kc = [cover_k(sizes[i], piv[i], P, W, H) for i in range(n)]
    C = [sig[i] * kc[i] for i in range(n)]                     # the canvas px per unit at which still i covers the canvas
    if cfg.get("scale"):                                       # canvas px per unit, per still (the zoom curve, chosen by hand)
        S = [float(x) for x in cfg["scale"]]
    else:                                                      # a first curve: the cover scales, smoothed around the loop
        lc = np.log(np.clip(C, np.median(C) / 1.6, np.median(C) * 1.6)); ker = np.float64([1, 2, 3, 2, 1]); ker /= ker.sum()
        S = list(np.exp(np.convolve(np.concatenate([lc[-2:], lc, lc[:2]]), ker, mode="valid")))
    rolls = []
    for i in range(n):
        r = rd[f"{i:02d}"]; w, h = sizes[i]; ang = 0.0
        if r.get("tiles") and (r["tiles"].get("fitted") or r["tiles"].get("nx", 1) > 1):      # a grid-fitted block: the floor's own horizon
            ang = horizon_roll([(c[0] * w, c[1] * h) for c in r["tiles"]["quad"]], r["tiles"].get("nx", 1), r["tiles"].get("ny", 1), w)
        elif r.get("level"):
            (x0, y0), (x1, y1) = sorted(r["level"]); ang = np.degrees(np.arctan2((y1 - y0) * h, (x1 - x0) * w))
        elif r.get("vertical"):
            (x0, y0), (x1, y1) = sorted(r["vertical"], key=lambda q: q[1]); ang = -np.degrees(np.arctan2((x1 - x0) * w, (y1 - y0) * h))
        ang = float(r.get("roll", ang))
        rolls.append(ang if a.roll_min <= abs(ang) <= 8.0 else 0.0)
    report, tiles, toned, M3s, cans = [], [], [], [], {}
    for i in range(n):
        im = cv2.imread(str(run / "raw" / f"{i:02d}_{dev[i]['name']}.jpg"))
        g = white_gains(im, a.tone, a.white) if a.tone >= 0 else np.ones(3, np.float32)
        toned.append((np.clip(im.astype(np.float32) * g, 0, 255).round().astype(np.uint8), g))
        nd = cfg.get("nudge", {}).get(str(i), [0, 0])              # a hand correction of the reading, in canvas px
        M3s.append(pin_matrix(piv[i], S[i] / sig[i], rolls[i], (P[0] + nd[0], P[1] + nd[1])))
        cans[i] = warp_raw(toned[i][0], M3s[i], W, H)
    fits = {}
    qpx = lambda i: np.float32([[c[0] * sizes[i][0], c[1] * sizes[i][1]] for c in rd[f"{i:02d}"]["tiles"]["quad"]])    # noqa: E731
    for rf in cfg.get("refine", []):                           # in order: a still fitted onto an already final neighbour
        i, j = int(rf["still"]), int(rf["onto"])
        if rf.get("by") == "tiles":                            # the two stills show one same block of tiles: the floor plane's map
            Hm = M3s[j] @ cv2.getPerspectiveTransform(qpx(i), qpx(j)).astype(np.float64) @ np.linalg.inv(M3s[i])
            info = {"method": "the same tile block in both stills"}
        elif rf.get("by") == "body":                           # the object itself in both stills: a similarity on its own texture
            Hm, info = similarity_onto(cans[i][0], cans[j][0], rf["box"], rf.get("min_inliers", 30))
        elif rf.get("by") == "raw":                            # the two stills as shot (one standing spot): fitted before any warp
            Hr, info = refine_onto(toned[i][0], toned[j][0], rf.get("band", [0.0, 1.0]), rf.get("band_onto", rf.get("band", [0.0, 1.0])), rf.get("min_inliers", 40))
            Hm = None if Hr is None else M3s[j] @ Hr @ np.linalg.inv(M3s[i])
        else:
            Hm, info = refine_onto(cans[i][0], cans[j][0], rf.get("band", [0.3, 1.0]), rf.get("band_onto", rf.get("band", [0.3, 1.0])), rf.get("min_inliers", 40))
        if Hm is None:
            log(f"pin: refine {i} onto {j} FAILED {info}; the pinned similarity stays"); fits.setdefault(i, []).append({"onto": j, "failed": True, **info}); continue
        q = Hm @ np.array([P[0], P[1], 1.0]); off = float(np.hypot(q[0] / q[2] - P[0], q[1] / q[2] - P[1]))
        M3s[i] = Hm @ M3s[i]; cans[i] = warp_raw(toned[i][0], M3s[i], W, H)
        fits.setdefault(i, []).append({"onto": j, "pivot_moved_px": round(off, 1), **info})
        log(f"pin: refine {i} onto {j} ({info.get('method')}): {info.get('inliers')} inliers, residual {info.get('residual_px')} px, the pivot moved {off:.1f} px")
    def retone(i, g2):
        px = toned[i][0].astype(np.float32) * g2
        px = np.where(px > 232, 232 + (px - 232) * 0.4, px)          # a knee: a raised sky or snow cap does not burn out
        toned[i] = (np.clip(px, 0, 255).round().astype(np.uint8), toned[i][1] * g2)
        cans[i] = warp_raw(toned[i][0], M3s[i], W, H)

    st = cfg.get("snow_tone")
    if st:                                                     # the snow's mid tone, levelled across the snowy stills
        def anchor(i):
            c = cans[i][0][cans[i][1] > 0].reshape(-1, 3).astype(np.float32)[::7]
            y = c @ np.float32([0.114, 0.587, 0.299]); sat = (c.max(1) - c.min(1)) / np.maximum(c.max(1), 1.0)
            lo, hi = np.percentile(y, [40, 90])
            return np.median(c[(y >= lo) & (y <= hi) & (sat < 0.3)], axis=0)
        med = {i: anchor(i) for i in st["stills"]}; target = np.median(np.array(list(med.values())), axis=0)
        target = target.mean() + float(st.get("tint", 0.3)) * (target - target.mean())            # the shared target, pulled toward grey
        for i in st["stills"]:
            retone(i, np.clip((target / np.maximum(med[i], 1.0)) ** float(st.get("strength", 0.7)), 0.7, 1.6).astype(np.float32))
        log(f"pin: snow tone target {np.round(target, 1)}; anchors " + " ".join(f"{i}:{np.round(med[i]).astype(int).tolist()}" for i in st["stills"]))
    ft = cfg.get("floor_tone")
    if ft:                                                     # the floor-mapped stills, matched to the reference still on the pixels they share:
        y0 = int(float(ft.get("from_y", 0.6)) * H)             # the median ratio per channel over the lower part (a moved chair or the lump is a minority)
        rc, rv = cans[int(ft["ref"])][:2]
        for i in ft["stills"]:
            ci, vi = cans[i][:2]
            a_, b_ = rc[y0:].astype(np.float32), ci[y0:].astype(np.float32)
            ok = (rv[y0:] > 0) & (vi[y0:] > 0) & (a_.min(2) > 50) & (a_.max(2) < 235) & (b_.min(2) > 30) & (b_.max(2) < 245)
            g2 = np.clip(np.median((a_[ok] + 1) / (b_[ok] + 1), axis=0), 0.7, 1.5).astype(np.float32)
            retone(i, g2); log(f"pin: floor tone {i}: gains {np.round(g2, 3)} on {int(ok.sum())} px")
    lv = cfg.get("level")
    if lv:                                                     # the mean luminance below the sky band, smoothed around the loop; only the listed stills move
        y0 = int(0.12 * H)
        ym = lambda i: float((cans[i][0][y0:].astype(np.float32) @ np.float32([0.114, 0.587, 0.299]))[cans[i][1][y0:] > 0].mean())    # noqa: E731
        for _ in range(2):
            Y = np.array([ym(i) for i in range(n)]); sg = float(lv.get("sigma", 2.5))
            d = np.minimum(np.abs(np.arange(n)[:, None] - np.arange(n)[None]), n - np.abs(np.arange(n)[:, None] - np.arange(n)[None]))
            wgt = np.exp(-0.5 * (d / sg) ** 2); target = (wgt * Y[None]).sum(1) / wgt.sum(1)
            for i in lv["stills"]:
                retone(i, np.float32([np.clip((target[i] / Y[i]) ** float(lv.get("strength", 1.0)), 0.7, 1.4)] * 3))
        log("pin: level, mean luminance per still " + " ".join(f"{i}:{ym(i):.0f}" for i in range(n)))
    donors_of = {}
    for key, specs in cfg.get("donors", {}).items():           # registered donors for the canvas a still does not cover
        i = int(key)
        for sp in specs:
            j = int(sp["from"])
            if sp.get("fit") == "none":                        # the donor's canvas as pinned (a strip of floor under the same pivot and scale)
                dv = cans[j][1].copy(); r0, r1 = sp.get("rows", [0.0, 1.0])       # `rows`: the canvas rows this donor may fill
                dv[:int(r0 * H)] = 0; dv[int(r1 * H):] = 0
                donors_of.setdefault(i, []).append((f"still {j} (as pinned)", cans[j][0], dv))
                continue
            Hm, info = refine_onto(cans[j][0], cans[i][0], sp.get("band_from", sp.get("band", [0.0, 1.0])), sp.get("band", [0.0, 1.0]), sp.get("min_inliers", 20))
            if Hm is None:
                log(f"pin: donor {j} for {i} FAILED {info}"); continue
            dc, dv, _ = warp_raw(toned[j][0], Hm @ M3s[j], W, H)
            donors_of.setdefault(i, []).append((f"still {j} ({info.get('inliers')} inliers)", dc, dv))
            log(f"pin: donor {j} registered onto {i}: {info.get('inliers')} inliers, residual {info.get('residual_px')} px")
    filled, donors = fill_holes(cans, donors_of, a.feather * W) if a.fill else ({i: c[0] for i, c in cans.items()}, {})
    for i in range(n):
        can, cov = filled[i], cans[i][1]; g = toned[i][1]; k = float(np.sqrt(abs(np.linalg.det(M3s[i][:2, :2]))))
        cv2.imwrite(str(out / f"k{i}.png"), can); cv2.imwrite(str(out / f"cover{i}.png"), cov)
        hole = float((cov == 0).mean())
        report.append({"i": i, "name": dev[i]["name"], "pivot_px": [round(piv[i][0], 1), round(piv[i][1], 1)], "unit_px": round(sig[i], 1),
                       "cover_k": round(kc[i], 3), "k": round(k, 3), "canvas_px_per_unit": round(S[i], 1), "cover_scale": round(C[i], 1),
                       "roll_deg": round(rolls[i], 2), "hole_share": round(hole, 4), "gains_bgr": [round(float(x), 3) for x in g],
                       "yards": {y: round(v, 1) for j, y, v in rows if j == i}, "refine": fits.get(i), "donors": donors.get(i), "M3": [[round(float(x), 6) for x in r] for r in M3s[i]]})
        log(f"pin: {i:02d} {dev[i]['name']:>4} unit {sig[i]:7.1f} px  k {k:.3f} (cover {kc[i]:.3f})  S {S[i]:6.1f} (cover {C[i]:6.1f})  roll {rolls[i]:+.1f}  hole {hole:.3f}  gains {np.round(g, 2)}")
        t = cv2.resize(can, (320, int(round(320 * H / W))), interpolation=cv2.INTER_AREA)
        if not a.fill:
            t[cv2.resize(cov, (t.shape[1], t.shape[0]), interpolation=cv2.INTER_NEAREST) == 0] //= 3
        c = (int(P[0] * 320 / W), int(P[1] * 320 / W))
        cv2.line(t, (0, c[1]), (319, c[1]), (0, 255, 255), 1); cv2.line(t, (c[0], 0), (c[0], t.shape[0] - 1), (0, 255, 255), 1)
        cv2.putText(t, f"{i} [{dev[i]['name']}] k{k:.2f}", (6, 24), 0, 0.7, (0, 0, 0), 4); cv2.putText(t, f"{i} [{dev[i]['name']}] k{k:.2f}", (6, 24), 0, 0.7, (0, 255, 255), 2)
        tiles.append(t)
    per = (n + 1) // 2
    while len(tiles) % per:
        tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(str(out / "strip.jpg"), np.vstack([np.hstack(tiles[r:r + per]) for r in range(0, len(tiles), per)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    (out / "pin.json").write_text(json.dumps({"canvas": [W, H], "pivot": list(P), "yardsticks": m, "residuals_log": res, "stills": report}, indent=1))
    (out / "prep.json").write_text(json.dumps({"seq": out.name, "canvas": [W, H], "method": "loop_pin.py pin (one similarity per still about the pivot)",
                                               "frames": [{"source": d["source"], "k": r["k"], "roll_deg": r["roll_deg"]} for d, r in zip(dev, report)]}, indent=1))
    log(f"pin: yardsticks {json.dumps({y: (round(v, 3) if v else None) for y, v in m.items()})}")
    log(f"pin: residuals (log) {res}")

def cmd_page(a):
    """One page for the pinned sequence's renders: the pinned stills, each candidate's clip and numbers, what to look at."""
    import html
    run = Path(a.run); notes = json.loads(Path(a.notes).read_text()); e = html.escape
    pin = json.loads((run / "in" / a.seq / "pin.json").read_text())
    h = ["<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
         f"<title>{e(notes['title'])}</title><style>:root{{--bg:#fafaf8;--fg:#1b1b1b;--mut:#666;--card:#fff;--line:#ddd}}",
         "@media (prefers-color-scheme:dark){:root{--bg:#141414;--fg:#eee;--mut:#aaa;--card:#1e1e1e;--line:#333}}",
         "body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif;margin:0 auto;padding:16px;max-width:1500px}",
         ".c{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;margin:18px 0}.m{display:flex;gap:14px;flex-wrap:wrap;align-items:flex-start}",
         "video,img.g{max-height:720px;max-width:100%}img.k{max-width:100%;height:auto}td,th{padding:2px 10px 2px 0;text-align:left;font-variant-numeric:tabular-nums;vertical-align:top}",
         "p.mut{color:var(--mut)}code{font-size:13px}h2{margin:4px 0 6px}</style></head><body>",
         f"<h1>{e(notes['title'])}</h1><p>{e(notes['intro'])}</p>"]
    for v in notes["variants"]:
        d = run / a.seq / v["name"]; m = json.loads((d / "measure.json").read_text()); rel = f"{a.seq}/{v['name']}"
        h.append(f"<section class='c'><h2>{e(v['name'])}: {e(v['head'])}</h2>")
        for label in ("What to look at", "What is generated or filled", "The skeptic"):
            if v.get(label):
                h.append(f"<p><b>{e(label)}.</b> {e(v[label])}</p>")
        h.append(f"<div class='m'><video src='{rel}/loop.mp4' autoplay loop muted playsinline controls></video><img class='g' src='{rel}/loop.gif' alt='the loop as a gif'></div>")
        h.append("<table><tr><th>frames</th><th>seconds</th><th>size</th><th>generated frames</th><th>step mean / max (at frame)</th><th>step into frame 0</th><th>gif</th><th>md5 of the mp4</th></tr>"
                 f"<tr><td>{m['frames']}</td><td>{m['seconds']}</td><td>{m['canvas'][0]}×{m['canvas'][1]}</td><td>{m['generated_frames']} ({m['generated_share']:.0%})</td>"
                 f"<td>{m['step_mean']} / {m['step_max']} ({m['step_max_at']})</td><td>{m['seam_step']}</td><td>{m['gif_bytes'] / 1e6:.1f} MB</td><td><code>{m['md5_mp4'][:8]}</code></td></tr></table>")
        h.append(f"<p class='mut'><a href='{rel}/sheet.jpg'>contact sheet</a> (a red g marks a generated frame) · <a href='{rel}/measure.json'>measure.json</a> · <a href='{rel}/plan.json'>plan.json</a></p></section>")
    h.append(f"<section class='c'><h2>The 18 stills as pinned</h2><p>{e(notes['stills'])}</p><img class='k' src='in/{a.seq}/strip.jpg' alt='the pinned stills'>")
    h.append("<table><tr><th>still</th><th>file</th><th>px per floor tile on the canvas</th><th>magnification</th><th>roll, degrees</th><th>canvas the still does not cover</th><th>filled from</th></tr>")
    for st in pin["stills"]:
        don = "; ".join(f"{k} {v:.1%}" for k, v in (st.get("donors") or {}).items() if v > 0) or "–"
        h.append(f"<tr><td>{st['i']}</td><td>{e(st['name'])}</td><td>{st['canvas_px_per_unit']}</td><td>{st['k']}</td><td>{st['roll_deg']}</td><td>{st['hole_share']:.1%}</td><td>{e(don)}</td></tr>")
    h.append(f"</table></section><p class='mut'>{e(notes['footer'])}</p></body></html>")
    out = run / "index.html"; out.write_text("\n".join(h))
    import hashlib
    print(json.dumps({"page": str(out), "md5": hashlib.md5(out.read_bytes()).hexdigest()}))


def cmd_anchors(a):
    """Matching points per leg of a plan's RIFE chain (`leg_anchors`): the object's outline from the readers' table,
    background points from anchor readers, and the canvas border held in place. Writes them into the plan."""
    run = Path(a.run); prep = run / "in" / a.seq
    pin = json.loads((prep / "pin.json").read_text()); dev = json.loads((run / "develop.json").read_text())
    rd = json.loads(Path(a.readings).read_text()); cfg = json.loads(Path(a.cfg).read_text()).get("anchors", {})
    W, H = pin["canvas"]; n = len(dev)
    bg = {}
    for f in (a.bg.split(",") if a.bg else []):           # in the order given: an earlier file's pairs are tried first
        for k, v in json.loads(Path(f).read_text()).items():
            bg.setdefault(k, []).extend(v)

    def body(i):                                           # the outline's points on the canvas, or None where the still has no body
        r = rd[f"{i:02d}"]; b = r.get("body") or {}
        if b.get("left") is None:
            return None
        w, h = dev[i]["size"]; M = np.array(pin["stills"][i]["M3"])
        f = lambda x, y: (M @ [x * w, y * h, 1.0])[:2] / (M @ [x * w, y * h, 1.0])[2]      # noqa: E731
        L, R = f(b["left"], b["wide_y"]), f(b["right"], b["wide_y"]); Pv = f(*r["pivot"])
        cx, wd = 0.5 * (L[0] + R[0]), R[0] - L[0]; top = f(0.5 * (b["left"] + b["right"]), b["top"])
        bt = cfg.get("ball_top", {}).get(str(i))            # where a small figure stands on the ball, the ball's own top (a fraction of the still's height)
        ball_top = f(0.5 * (b["left"] + b["right"]), bt) if bt is not None else (top if b["what"] == "ball" else np.array([cx, Pv[1] - float(cfg.get("base_height", 0.8)) * wd]))
        if str(i) in cfg.get("top_xy", {}):                # a hand-read top (canvas px) where the body leans
            top = np.array(cfg["top_xy"][str(i)], np.float64); cxt = top[0]
        else:
            cxt = cx
        return {"L": L, "R": R, "cL": np.array([cx - 0.3 * wd, Pv[1]]), "cR": np.array([cx + 0.3 * wd, Pv[1]]), "top": np.array([cxt, top[1]]),
                "ball_top": np.array([cx, ball_top[1]]), "P": Pv, "figure": bt is not None}

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    import transitions as T

    def folds(rows):                                       # the warp's worst stretch on a quarter-size grid: the share of it that folds or nearly does
        pts = np.float32(rows) / 4.0
        d = T.mls_affine(pts[:, :2], pts[:, 2:], H // 4, W // 4, stride=4)
        jx, jy = np.gradient(d[..., 0], axis=1), np.gradient(d[..., 0], axis=0); kx, ky = np.gradient(d[..., 1], axis=1), np.gradient(d[..., 1], axis=0)
        det = (1 + jx) * (1 + ky) - jy * kx
        return float((det < 0.15).mean()), float(det.min()), float(np.hypot(d[..., 0], d[..., 1]).max() * 4)

    soft_bg = [json.loads(Path(f).read_text()) for f in (a.soft.split(",") if a.soft else [])]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    plan = json.loads(Path(a.plan).read_text())
    legs_on = set(cfg.get("legs", [])); rep = []; chains = []; cur_still = None
    for st in plan["timeline"]:                              # every chain step, from the still the timeline stands on
        if "key" in st:
            cur_still = int(st["key"]); continue
        if "through" in st:
            chains.append((st, [cur_still] + [int(k) for k in st["through"]] + [int(st["to"])]))
        cur_still = int(st["to"])
    outline = json.loads(Path(cfg["outline_file"]).read_text()) if cfg.get("outline_file") else {}
    for step, knots in chains:
      out = []
      for i, j in zip(knots[:-1], knots[1:]):
        key = f"{i}_{j}"
        if key not in legs_on:
            out.append(None); continue
        A, B = body(i), body(j); rows, still = [], None
        oa, ob = outline.get(str(i)), outline.get(str(j))
        if oa and ob and key in cfg.get("outline_legs", []):   # a precise reading of the same body in both stills: every landmark both have, exactly
            skip = set(cfg.get("outline_skip", [])) | {"hidden", "err", "chest"}
            rows += [[*oa[k], *ob[k]] for k in oa if k in ob and k not in skip]
        elif A and B:
            names = ["L", "R", "cL", "cR", "ball_top"] + (["top"] if (A["figure"] or A["top"][1] < A["ball_top"][1] - 5) and key not in cfg.get("no_top", []) else [])
            rows += [[*A[k], *B[k]] for k in names]
        elif B and not A:                                  # the body appears: it swells out of a small disc of floor at the pivot
            Pv, rr = B["P"], float(cfg.get("seed_px", 25)); still = None if key in cfg.get("two_sided", []) else "a"
            rows += [[Pv[0] - rr, Pv[1], *B["L"]], [Pv[0] + rr, Pv[1], *B["R"]], [Pv[0], Pv[1] - rr, *B["top"]], [Pv[0] - 0.3 * rr, Pv[1] + 2, *B["cL"]], [Pv[0] + 0.3 * rr, Pv[1] + 2, *B["cR"]]]
        elif A and not B:                                  # the body vanishes: it sinks into a small disc of floor at the pivot; the still without it is not warped
            Pv, rr = A["P"], float(cfg.get("seed_px", 25)); still = None if key in cfg.get("two_sided", []) else "b"
            rows += [[*A["L"], Pv[0] - rr, Pv[1]], [*A["R"], Pv[0] + rr, Pv[1]], [*A["top"], Pv[0], Pv[1] - rr], [*A["cL"], Pv[0] - 0.3 * rr, Pv[1] + 2], [*A["cR"], Pv[0] + 0.3 * rr, Pv[1] + 2]]
        if key in cfg.get("ring", []) and (A or B):         # a ring of held points around the body: the warp stays inside it, the floor beyond does not move
            pts = np.array([q for S_ in (A, B) if S_ for q in (S_["L"], S_["R"], S_["top"], S_["cL"], S_["cR"])])
            c0, half = 0.5 * (pts.min(0) + pts.max(0)), 0.5 * (pts.max(0) - pts.min(0)) * float(cfg.get("ring_scale", 1.4)) + 30
            ringp = [[c0[0] + half[0] * np.cos(th), c0[1] + half[1] * np.sin(th)] for th in np.linspace(0, 2 * np.pi, 12, endpoint=False)]
            ring_rows = [[x, y, x, y] for x, y in ringp if 0 <= x < W and 0 <= y < H]
        else:
            ring_rows = []
        rows += [list(map(float, e)) for e in cfg.get("extra", {}).get(key, [])]      # hand-read pairs for this leg (canvas px)
        nb = len(rows)
        free_top = key in cfg.get("free_top", [])           # a body that grows to the frame's top: the top border is left free, so the wall above it slides out of the frame
        rows += ring_rows + [[x, y, x, y] for x, y in [[0, H / 2], [W - 1, H / 2], [0, H - 1], [W / 2, H - 1], [W - 1, H - 1]] + ([] if free_top else [[0, 0], [W / 2, 0], [W - 1, 0]])]
        base = folds(rows) if nb else (0.0, 1.0, 0.0)
        on_outline = bool(oa and ob and key in cfg.get("outline_legs", []))
        own = tuple(cfg.get("outline_exclude", [])) if on_outline else ()     # the other readers' points on the body itself: left out where the outline reading rules
        cand = [q for q in bg.get(key, []) if float(q.get("sure", 1.0)) >= a.min_sure and key not in cfg.get("no_background", []) and not q["what"].startswith(own or ("\0",))]
        groups = {}                                         # a mass's points join or stay out together (the text before the colon names the mass)
        for q in cand:
            groups.setdefault(q["what"].split(":")[0], []).append(q)
        kept, cur, cap = 0, base, base[0] + float(cfg.get("fold_cap", 0.01))
        for name, qs in (groups.items() if (still is None or key in cfg.get("two_sided", [])) else []):
            if max(np.hypot(q["a"][0] - q["b"][0], q["a"][1] - q["b"][1]) for q in qs) > float(cfg.get("max_move", 400)):
                continue
            trial = rows + [[*q["a"], *q["b"]] for q in qs]
            f = folds(trial)
            if f[0] <= min(cur[0] + float(cfg.get("fold_step", 0.002)), cap) and f[1] >= min(cur[1], 0.05) - 0.05:
                rows, cur, kept = trial, f, kept + len(qs)
        rows = [[round(float(v), 1) for v in r_] for r_ in rows]
        soft, soft_a, soft_b = [], [], []
        like_sure, like_move, slide = float(cfg.get("like_sure", 0.85)), float(cfg.get("like_move", 300)), float(cfg.get("slide_px", 380))

        def out_of_frame(pt, half):                         # the move that takes a mass out through the nearest of the left, right and top edges by `slide_clear` of the leg
            x, y = pt; d = {"l": x, "r": W - 1 - x, "t": y}; e = min(d, key=d.get)
            far = (d[e] + half[1 if e == "t" else 0]) / float(cfg.get("slide_clear", 0.7))
            return np.array([-far, 0.0]) if e == "l" else np.array([far, 0.0]) if e == "r" else np.array([0.0, -far])

        def near_body(pt):                                  # a mass on or beside the body stays: sliding it would drag the body's edge
            for S_ in (A, B):
                if S_:
                    top_y = min(S_["top"][1], S_["ball_top"][1]); cy = 0.5 * (top_y + S_["P"][1]); cx = 0.5 * (S_["L"][0] + S_["R"][0])
                    rx, ry = 0.5 * (S_["R"][0] - S_["L"][0]) * 1.25, 0.5 * (S_["P"][1] - top_y) * 1.25
                    if ((pt[0] - cx) / rx) ** 2 + ((pt[1] - cy) / ry) ** 2 < 1.0:
                        return True
            return False
        if key not in cfg.get("no_soft", []):
            for f_ in soft_bg:
                grp = {}
                for q in f_.get(key, []):
                    if not q["what"].startswith(own or ("\0",)):
                        grp.setdefault(q["what"].split(":")[0], []).append(q)
                for name, qs in grp.items():                # a mass and its partner: the same thing a short way off moves there; anything else slides out and in
                    mv = float(np.hypot(*(np.mean([q["b"] for q in qs], axis=0) - np.mean([q["a"] for q in qs], axis=0))))     # how far the mass's centre is from its partner's
                    same = [x.strip() for x in name.split("->")]            # "yellow chair -> yellow chair": the same thing by its name on both sides
                    if (min(float(q.get("sure", 1.0)) for q in qs) >= like_sure or (len(same) == 2 and same[0] == same[1])) and mv <= like_move:
                        soft += [[*q["a"], *q["b"]] for q in qs]
                    else:
                        pa, pb = np.array([q["a"] for q in qs], float), np.array([q["b"] for q in qs], float)
                        ca, cb = pa.mean(0), pb.mean(0)
                        if not near_body(ca):
                            va = out_of_frame(ca, 0.5 * (pa.max(0) - pa.min(0)))
                            soft_a += [[*q["a"], q["a"][0] + va[0], q["a"][1] + va[1]] for q in qs if 0 <= q["a"][0] < W and 0 <= q["a"][1] < H]
                        if not near_body(cb):
                            vb = out_of_frame(cb, 0.5 * (pb.max(0) - pb.min(0)))
                            soft_b += [[*q["b"], q["b"][0] + vb[0], q["b"][1] + vb[1]] for q in qs if 0 <= q["b"][0] < W and 0 <= q["b"][1] < H]
        if (soft or soft_a or soft_b) and on_outline:       # the shield of a precisely read body: a grid inside its silhouette that keeps the exact fit's own move
            order = ["contact_l", "base_l", "neck1_l", "mid_l", "neck2_l", "head_l", "wreath_l", "wreath_top", "wreath_r", "head_r", "neck2_r", "mid_r", "neck1_r", "base_r", "contact_r"]
            poly = np.float32([oa[k] for k in order if k in oa]).reshape(-1, 1, 2)
            ex = np.float32(rows); xAB = T.mls_affine(ex[:, :2], ex[:, 2:], H, W)
            x0, y0, x1, y1 = poly[:, 0, 0].min(), poly[:, 0, 1].min(), poly[:, 0, 0].max(), poly[:, 0, 1].max()
            stepg = float(cfg.get("shield_step", 40))
            segs = [(np.float32(o_[u]), np.float32(o_[v])) for o_ in (oa, ob) for u, v in cfg.get("shield_gaps", []) if u in o_ and v in o_]

            def near_seg(pt):                                # a thing slung across the body (the gun) keeps a lane free of shield points, so it can move
                for u, v in segs:
                    w_ = v - u; tt = float(np.clip(np.dot(pt - u, w_) / max(float(np.dot(w_, w_)), 1e-6), 0, 1))
                    if np.hypot(*(pt - (u + tt * w_))) < float(cfg.get("shield_gap_px", 70)):
                        return True
                return False
            for gy in np.arange(y0, y1 + 1, stepg):
                for gx in np.arange(x0, x1 + 1, stepg):
                    if near_seg(np.float32([gx, gy])):
                        continue
                    if cv2.pointPolygonTest(poly, (float(gx), float(gy)), True) >= -12 and 0 <= gx < W and 0 <= gy < H:
                        d = xAB[int(gy), int(gx)]
                        soft.append([float(gx), float(gy), float(gx + d[0]), float(gy + d[1])])
        elif (soft or soft_a or soft_b) and A and B:        # a shield: points inside the body that keep its own move, so the drift of things around it stays out of it
            def inside(S_):
                top_y = min(S_["top"][1], S_["ball_top"][1]); cy = 0.5 * (top_y + S_["P"][1]); cx = 0.5 * (S_["L"][0] + S_["R"][0])
                rx, ry = 0.5 * (S_["R"][0] - S_["L"][0]), 0.5 * (S_["P"][1] - top_y)
                return [[cx + rx * rr * np.cos(th), cy + ry * rr * np.sin(th)] for rr in (0.0, 0.4, 0.75, 1.0, 1.12) for th in np.linspace(0, 2 * np.pi, 1 if rr == 0 else 12, endpoint=False)]
            soft += [[*u, *v] for u, v in zip(inside(A), inside(B))]
        if on_outline:
            soft += [[*oa[k], *ob[k]] for k in cfg.get("outline_soft", []) if k in oa and k in ob]      # landmarks that move far (a gun re-slung): followed on average, not exactly
            for g in cfg.get("grow", {}).get(key, []):       # {"names": [...], "from": "chest"}: those landmarks of the second still start at one point of the first
                soft_b += [[*ob[k], *oa[g["from"]]] for k in g["names"] if k in ob and g["from"] in oa]
        rnd = lambda L_: [[round(float(v), 1) for v in r_] for r_ in L_]      # noqa: E731
        entry = {"pairs": rows}
        if still:
            entry["still"] = still
        gain_used = None; seed_leg = bool(A) != bool(B)
        if soft or soft_a or soft_b:                        # followed on average, at the largest gain that keeps both warps from folding
            import loop_seq as LS

            def share_of(d):
                d = d[::4, ::4] / 4.0
                jx, jy = np.gradient(d[..., 0], axis=1), np.gradient(d[..., 0], axis=0); kx, ky = np.gradient(d[..., 1], axis=1), np.gradient(d[..., 1], axis=0)
                return float((((1 + jx) * (1 + ky) - jy * kx) < (0.0 if seed_leg else 0.15)).mean())      # a body that swells from a disc compresses hard without folding
            base_cap = (0.0 if seed_leg else cur[0])
            for g in (1.0, 0.8, 0.6, 0.45, 0.3):              # first the like pairs and the shield, then the slides at their own gain and a wider cap
                entry.update({"soft": rnd(soft), "sigma": float(cfg.get("soft_sigma", 140)), "gain": g}); entry.pop("soft_a", None); entry.pop("soft_b", None)
                fA, fB = LS.anchor_fields(entry, (H, W), 1.0)
                if max(share_of(fA), share_of(fB)) <= base_cap + float(cfg.get("soft_fold_cap", 0.01)):
                    gain_used = g; break
            else:
                gain_used = 0.3; entry["gain"] = 0.3
            slide_gain = None
            for gsl in ((1.0, 0.85, 0.7, 0.55, 0.4) if (soft_a or soft_b) else ()):
                entry.update({"soft_a": rnd(soft_a), "soft_b": rnd(soft_b), "gain_slide": gsl})
                fA, fB = LS.anchor_fields(entry, (H, W), 1.0)
                slide_fold = max(share_of(fA), share_of(fB))
                if slide_fold <= base_cap + float(cfg.get("slide_fold_cap", 0.08)):
                    slide_gain = gsl; break
            else:
                if soft_a or soft_b:
                    slide_gain = 0.4
            if slide_gain is not None:
                log(f"anchors: {key} slides: {len(soft_a)} + {len(soft_b)} rows at gain {slide_gain}, fold share {slide_fold:.3f}")
        soft = soft + soft_a + soft_b
        fin = folds(rows)
        rep.append({"leg": key, "body": nb, "background_kept": kept, "background_offered": len(cand), "soft_pairs": len(soft) if gain_used else 0, "soft_gain": gain_used,
                    "max_move_px": round(fin[2], 1), "det_min": round(fin[1], 2), "fold_share": round(fin[0], 4), "still": still, "free_top": free_top})
        log(f"anchors: {rep[-1]}")
        out.append(entry if len(entry) > 1 else rows)
      if any(e is not None for e in out):
          step["leg_anchors"] = out
      else:
          step.pop("leg_anchors", None)
    Path(a.plan).write_text(json.dumps(plan, indent=1))
    (prep / "anchors.json").write_text(json.dumps({"legs": rep, "plan": a.plan}, indent=1))


def cmd_zoom(a):
    """A copy of a pinned still scaled about the pivot (`k<index>.png`): the far end of a hold that keeps moving."""
    prep = Path(a.prep); pin = json.loads((prep / "pin.json").read_text()); W, H = pin["canvas"]; P = pin["pivot"]
    im = cv2.imread(str(prep / f"k{a.still}.png"))
    M = np.float32([[a.z, 0, P[0] * (1 - a.z)], [0, a.z, P[1] * (1 - a.z)]])
    cv2.imwrite(str(prep / f"k{a.index}.png"), cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101))
    rec = prep / "zoom.json"; d = json.loads(rec.read_text()) if rec.exists() else {}
    d[str(a.index)] = {"from": a.still, "z": a.z, "about": P}; rec.write_text(json.dumps(d, indent=1))
    log(f"zoom: k{a.index}.png = k{a.still}.png scaled {a.z} about {P}")



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("develop"); p.add_argument("src"); p.add_argument("--out", required=True)
    p.add_argument("--order", required=True, help="the stills' names without extension, in sequence order")
    p = sp.add_parser("pin"); p.add_argument("run"); p.add_argument("--out", required=True)
    p.add_argument("--readings", required=True, help="the readers' JSON files, comma-separated (keys 00, 01, ...)")
    p.add_argument("--cfg", help="JSON: groups (same-body stills), override (per-still corrections), scale (canvas px per unit per still)")
    p.add_argument("--canvas", default="1080x1620"); p.add_argument("--pivot", default="0.55,0.90", help="the pivot's place on the canvas (fractions)")
    p.add_argument("--tone", type=float, default=0.8, help="how far the brightest twentieth is pulled to neutral (0 to 1); below 0 leaves the tone as shot")
    p.add_argument("--fill", action="store_true", help="fill uncovered canvas from the registered donors of the cfg, then from the still's own mirrored edge")
    p.add_argument("--feather", type=float, default=0.02, help="the fill's blend edge, as a fraction of the canvas width")
    p.add_argument("--white", type=float, default=236.0); p.add_argument("--roll-min", type=float, default=0.7)
    p = sp.add_parser("page"); p.add_argument("run"); p.add_argument("--seq", required=True); p.add_argument("--notes", required=True)
    p = sp.add_parser("zoom"); p.add_argument("prep"); p.add_argument("--still", type=int, required=True); p.add_argument("--index", type=int, required=True)
    p.add_argument("--z", type=float, required=True)
    p = sp.add_parser("anchors"); p.add_argument("run"); p.add_argument("--seq", required=True); p.add_argument("--plan", required=True)
    p.add_argument("--readings", required=True); p.add_argument("--cfg", required=True); p.add_argument("--bg", default="", help="anchor readers' JSON files, comma-separated")
    p.add_argument("--min-sure", type=float, default=0.6)
    p.add_argument("--soft", default="", help="pairing readers' JSON files: forced pairs of unlike masses, followed on average")
    a = ap.parse_args()
    {"develop": cmd_develop, "pin": cmd_pin, "page": cmd_page, "anchors": cmd_anchors, "zoom": cmd_zoom}[a.cmd](a)


if __name__ == "__main__":
    main()
