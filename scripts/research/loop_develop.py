#!/usr/bin/env python3
"""Develop a mixed set of stills for `loop_seq.py prep` (2026-12-13, the fir loop).

`loop_seq.py prep` reads JPEGs and scales every still to one long edge before it registers them. A set shot with
two framings (one wide 48 MP still among tight 12 MP ones) then loses half the wide still's resolution, and a
still from another lens pipeline carries another tone. This script writes one JPEG per source into OUT:
  - the wide still cropped to the footprint of the tight stills (their union in its pixels, plus `--margin`),
    found by a SIFT + MAGSAC fit on proxies, so every still reaches prep at about the same scale;
  - the wide still's tone matched to `--ref` on the pixels the two share and that did not change: one monotone
    curve per channel (quantile matching), then a smooth gain field per channel (a normalized blur of the ratio).
The sources are read in place and never written. OUT/develop.json records the crop, the fit and the tone residuals.

  loop_develop.py SRC --out OUT --wide 1.HEIC --ref 3.HEIC [--margin 0.01] [--no-tone]
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import transitions as T  # noqa: E402  (the loader: sRGB, EXIF orientation applied)

EXTS = (".heic", ".heif", ".jpg", ".jpeg", ".png")
PROXY_WIDE, PROXY_TIGHT = 3200, 1600      # the fit's proxies (long edge, px)
TONE_LONG = 1600                          # the tone match is estimated at this long edge
STATIC_LAB = 12.0                         # a pixel is unchanged when the matched stills differ by less (Lab, 2 px blur)
GAIN_SIGMA = 0.04                         # the gain field's blur, as a fraction of the long edge
GAIN_CLIP = (0.75, 1.35)


def _proxy(im, long):
    s = long / max(im.shape[:2])
    return cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), s


def fit_into(wide, tight):
    """The homography tight -> wide in native px (SIFT + MAGSAC on proxies), with the inlier count and the scale."""
    pw, sw = _proxy(wide, PROXY_WIDE); pt, st = _proxy(tight, PROXY_TIGHT)
    sift = cv2.SIFT_create(8000)
    kw, dw = sift.detectAndCompute(cv2.cvtColor(pw, cv2.COLOR_BGR2GRAY), None)
    kt, dt = sift.detectAndCompute(cv2.cvtColor(pt, cv2.COLOR_BGR2GRAY), None)
    good = [a for a, b in cv2.BFMatcher().knnMatch(dt, dw, k=2) if a.distance < 0.75 * b.distance]
    src = np.float32([kt[g.queryIdx].pt for g in good]) / st
    dst = np.float32([kw[g.trainIdx].pt for g in good]) / sw
    H, inl = cv2.findHomography(src, dst, cv2.USAC_MAGSAC, 3.0)
    if H is None or int(inl.sum()) < 40:
        sys.exit(f"FAILED: the tight still does not register in the wide one ({0 if inl is None else int(inl.sum())} inliers)")
    return H, int(inl.sum()), float(np.sqrt(abs(np.linalg.det(H[:2, :2]))))


def _lab(im):
    return cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 2), cv2.COLOR_BGR2LAB).astype(np.float32)


def _quantile_lut(src, ref):
    """A monotone 256-entry curve that maps src's distribution onto ref's (one channel, the shared static pixels)."""
    q = np.linspace(0, 100, 257)
    lut = np.interp(np.arange(256), np.percentile(src, q), np.percentile(ref, q))
    return np.maximum.accumulate(cv2.GaussianBlur(lut.reshape(1, -1).astype(np.float32), (0, 0), 3).ravel())


def tone_match(crop, ref_in_crop, valid):
    """The crop's tone matched to the reference warped into its frame. Returns the matched crop and the record."""
    s = TONE_LONG / max(crop.shape[:2])
    a = cv2.resize(crop, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    b = cv2.resize(ref_in_crop, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)
    v = cv2.resize(valid, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_NEAREST) > 0
    static = v.copy(); luts = None; a2 = a
    before = float(np.linalg.norm(_lab(a) - _lab(b), axis=2)[v].mean())
    for _ in range(3):                                   # the curve and the static mask settle together
        luts = [_quantile_lut(a[..., c][static], b[..., c][static]) for c in range(3)]
        a2 = np.dstack([luts[c][a[..., c]] for c in range(3)]).clip(0, 255).astype(np.uint8)
        d = np.linalg.norm(_lab(a2) - _lab(b), axis=2)
        static = cv2.erode(((d < STATIC_LAB) & v).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    sig = GAIN_SIGMA * max(a.shape[:2])
    m = static.astype(np.float32)
    den = cv2.GaussianBlur(m, (0, 0), sig) + 1e-4
    gains = []
    for c in range(3):                                   # a normalized blur of each still, then their ratio
        num_b = cv2.GaussianBlur(b[..., c].astype(np.float32) * m, (0, 0), sig) / den
        num_a = cv2.GaussianBlur(a2[..., c].astype(np.float32) * m, (0, 0), sig) / den
        gains.append(np.clip((num_b + 1.0) / (num_a + 1.0), *GAIN_CLIP))
    g = np.dstack(gains)
    a3 = (a2.astype(np.float32) * g).clip(0, 255).round().astype(np.uint8)
    after = float(np.linalg.norm(_lab(a3) - _lab(b), axis=2)[static].mean())
    mid = float(np.linalg.norm(_lab(a2) - _lab(b), axis=2)[static].mean())
    gfull = cv2.resize(g, (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_CUBIC)
    out = np.dstack([luts[c][crop[..., c]] for c in range(3)]).astype(np.float32) * gfull
    rec = {"static_share": round(float(static.mean()), 4), "lab_mean_before_valid": round(before, 2),
           "lab_mean_after_curve_static": round(mid, 2), "lab_mean_after_gain_static": round(after, 2),
           "gain_range": [round(float(g.min()), 3), round(float(g.max()), 3)], "gain_sigma_px_at_tone_long": round(sig, 1),
           "curve_at_64_128_192": [[round(float(l[k]), 1) for k in (64, 128, 192)] for l in luts]}
    return out.clip(0, 255).round().astype(np.uint8), rec


LIT_SIGMA = (0.0025, 0.008, 0.03)         # the bloom's radii, as fractions of the width
LIT_TINT = (0.55, 0.86, 1.0)              # B, G, R: the bloom keeps the lights' warm colour


def lit_still(im, box, gains, warm=40):
    """The still with the warm lights inside `box` (canvas fractions) bloomed: the pixels that are bright and warm
    (R above 225, G above 180, R - B above `warm`: a fairy light and its halo, never the white snow) are blurred at
    the three LIT_SIGMA radii and screened back at `gains` through a soft knee (1 - exp(-x)), so a dense cluster of
    lights does not sum to one flat blob. No pixel moves and nothing outside the lights' reach changes. Returns the still and the light mask's share of the box."""
    H, W = im.shape[:2]
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)
    f = im.astype(np.float32)
    B, G, R = f[..., 0], f[..., 1], f[..., 2]
    m = np.zeros((H, W), np.float32)
    m[y0:y1, x0:x1] = ((R > 225) & (G > 180) & (R - B > warm))[y0:y1, x0:x1]
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    light = f * m[..., None]
    bloom = sum(g * cv2.GaussianBlur(light, (0, 0), s * W) for g, s in zip(gains, LIT_SIGMA))
    add = 1.0 - np.exp(-bloom * np.float32(LIT_TINT) / 255.0)         # a soft knee: a dense cluster of lights does not sum to one blob
    out = 255.0 - (255.0 - f) * (1.0 - add)                           # a screen: a bright pixel saturates softly
    return out.round().clip(0, 255).astype(np.uint8), float(m[y0:y1, x0:x1].mean())


def cmd_lit(a):
    """`lit PREP_DIR --still i --box x0,y0,x1,y1 --index j`: writes PREP_DIR/k<j>.png, the registered still i with
    the lights inside the box bloomed, copies depth_k<i>.npy to depth_k<j>.npy when it exists, and records the call
    in PREP_DIR/lit.json. prep's own files stay as they are."""
    prep = Path(a.prep_dir)
    src = prep / f"k{a.still}.png"; dst = prep / f"k{a.index}.png"
    if not src.exists():
        sys.exit(f"FAILED: {src} is missing")
    if dst.exists() and not a.force:
        sys.exit(f"FAILED: {dst} exists (pass --force to write it again)")
    box = [float(v) for v in a.box.split(",")]; gains = [float(v) for v in a.gains.split(",")]
    out, share = lit_still(cv2.imread(str(src)), box, gains, a.warm)
    cv2.imwrite(str(dst), out)
    d = prep / f"depth_k{a.still}.npy"
    if d.exists():
        (prep / f"depth_k{a.index}.npy").write_bytes(d.read_bytes())
    rec_p = prep / "lit.json"
    rec = json.loads(rec_p.read_text()) if rec_p.exists() else {}
    rec[f"k{a.index}"] = {"from": f"k{a.still}", "box": box, "gains": gains, "warm": a.warm, "sigma": list(LIT_SIGMA),
                          "tint_bgr": list(LIT_TINT), "light_share_of_box": round(share, 4)}
    rec_p.write_text(json.dumps(rec, indent=1))
    print(json.dumps({"wrote": str(dst), **rec[f"k{a.index}"]}))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "lit":
        ap = argparse.ArgumentParser(prog="loop_develop.py lit", description=cmd_lit.__doc__)
        ap.add_argument("prep_dir"); ap.add_argument("--still", type=int, required=True)
        ap.add_argument("--index", type=int, required=True, help="the new still's index (k<index>.png)")
        ap.add_argument("--box", required=True, help="x0,y0,x1,y1 in canvas fractions: where the lights are")
        ap.add_argument("--gains", default="1.3,3.2,2.6", help="the bloom's gain at each of the three radii")
        ap.add_argument("--warm", type=float, default=40, help="R - B above this marks a warm light")
        ap.add_argument("--force", action="store_true")
        return cmd_lit(ap.parse_args(sys.argv[2:]))
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("src"); ap.add_argument("--out", required=True)
    ap.add_argument("--wide", required=True, help="the file name of the wide still (cropped to the others' footprint)")
    ap.add_argument("--ref", required=True, help="the file name of the tight still whose tone the wide one takes")
    ap.add_argument("--margin", type=float, default=0.01, help="the crop's margin around the footprint, as a fraction of its sides")
    ap.add_argument("--no-tone", action="store_true", help="crop only; leave the wide still's tone as shot")
    ap.add_argument("--quality", type=int, default=97)
    a = ap.parse_args()
    src, out = Path(a.src), Path(a.out); out.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTS)
    names = [p.name for p in files]
    for n in (a.wide, a.ref):
        if n not in names:
            sys.exit(f"FAILED: {n} is not in {src} ({', '.join(names)})")
    ims = {p.name: cv2.cvtColor(T.load_image_rgb(p), cv2.COLOR_RGB2BGR) for p in files}
    wide = ims[a.wide]; Hw, Ww = wide.shape[:2]
    fits, quads = {}, []
    for n in names:
        if n == a.wide:
            continue
        H, inl, sc = fit_into(wide, ims[n])
        h, w = ims[n].shape[:2]
        q = cv2.perspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2), H).reshape(-1, 2)
        fits[n] = {"H": H, "inliers": inl, "scale": round(sc, 4), "quad": np.round(q, 1).tolist()}; quads.append(q)
        print(f"develop: {n} in {a.wide}: {inl} inliers, scale {sc:.4f}", file=sys.stderr)
    allq = np.vstack(quads)
    x0, y0, x1, y1 = allq[:, 0].min(), allq[:, 1].min(), allq[:, 0].max(), allq[:, 1].max()
    mw, mh = a.margin * (x1 - x0), a.margin * (y1 - y0)
    c = [int(max(0, x0 - mw)), int(max(0, y0 - mh)), int(min(Ww, x1 + mw)), int(min(Hw, y1 + mh))]
    crop = np.ascontiguousarray(wide[c[1]:c[3], c[0]:c[2]])
    rec = {"src": str(src), "wide": a.wide, "ref": a.ref, "margin": a.margin, "crop_native_px": c,
           "crop_size": [c[2] - c[0], c[3] - c[1]], "fits": {n: {k: v for k, v in f.items() if k != "H"} for n, f in fits.items()},
           "tone": None, "quality": a.quality}
    if not a.no_tone:
        Hc = np.array([[1, 0, -c[0]], [0, 1, -c[1]], [0, 0, 1.0]]) @ fits[a.ref]["H"]       # the reference -> the crop's px
        size = (crop.shape[1], crop.shape[0])
        ref_in = cv2.warpPerspective(ims[a.ref], Hc, size, flags=cv2.INTER_AREA)
        valid = cv2.warpPerspective(np.full(ims[a.ref].shape[:2], 255, np.uint8), Hc, size, flags=cv2.INTER_NEAREST)
        crop, rec["tone"] = tone_match(crop, ref_in, valid)
        print(f"develop: tone of {a.wide} to {a.ref}: {rec['tone']}", file=sys.stderr)
    for n in names:
        im = crop if n == a.wide else ims[n]
        cv2.imwrite(str(out / (Path(n).stem + ".jpg")), im, [cv2.IMWRITE_JPEG_QUALITY, a.quality])
    (out / "develop.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({"out": str(out), "crop": c, "tone": rec["tone"]}))


if __name__ == "__main__":
    main()
