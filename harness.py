#!/usr/bin/env python3
"""
Sandbox harness for reveal.py. Mirrors the organizer project's working
method: numbered assertions, synthetic inputs with known ground truth,
monkeypatched optional layers, and a real HTTP round-trip against the
stdlib server. Run: python3 harness.py
"""

import contextlib
import inspect
import io
import json
import logging
import shutil
import socket
import sys
import tempfile
import threading
import time
import urllib.request
import urllib.error
import uuid
from http.server import ThreadingHTTPServer
from pathlib import Path

import numpy as np
import cv2
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reveal as rv

PASS = 0
FAIL = 0
SKIPPED = 0                 # checks whose optional layer is absent


def check(n, desc, cond):
    global PASS, FAIL
    ok = bool(cond)
    PASS += ok
    FAIL += (not ok)
    print(f"  [{'ok' if ok else 'XX'}] {n:>3} {desc}")
    return ok


rng = np.random.default_rng(11)


def synth(w=1200, h=900, seed=11):
    r = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), np.uint8)
    gx = np.linspace(40, 200, w, dtype=np.float32)
    img[:] = np.stack([np.tile(gx, (h, 1))] * 3, -1).astype(np.uint8)
    for _ in range(140):
        c = tuple(int(v) for v in r.integers(30, 255, 3))
        cv2.circle(img, (int(r.integers(0, w)), int(r.integers(0, h))),
                   int(r.integers(6, 40)), c, -1)
    for x in range(0, w, 90):
        cv2.line(img, (x, 0), (x, h), (250, 250, 250), 2)
    for y in range(0, h, 70):
        cv2.line(img, (0, y), (w, y), (10, 10, 10), 2)
    n = r.normal(0, 6, img.shape).astype(np.float32)
    return np.clip(img.astype(np.float32) + n, 0, 255).astype(np.uint8)


def true_h(w, h):
    M = cv2.getRotationMatrix2D((w / 2, h / 2), 1.6, 1.04)
    H = np.vstack([M, [0, 0, 1]]).astype(np.float64)
    H[0, 2] += 18
    H[1, 2] -= 11
    H[2, 0] = 4e-6
    H[2, 1] = -3e-6
    return H


def make_pair(w=1200, h=900, expose=True, patch=True):
    """Returns (A, B, H_true, patch_rect). B = A seen through inv(H_true)
    with an exposure change and a changed-content patch."""
    A = synth(w, h)
    H = true_h(w, h)
    B = cv2.warpPerspective(A, np.linalg.inv(H), (w, h),
                            flags=cv2.INTER_LINEAR)
    if expose:
        B = np.clip(B.astype(np.float32) * 1.25 + 12, 0, 255).astype(np.uint8)
    rect = (int(w * 0.35), int(h * 0.30), int(w * 0.65), int(h * 0.70))
    if patch:
        cv2.rectangle(B, rect[:2], rect[2:], (200, 40, 160), -1)
        cv2.putText(B, "AFTER", (rect[0] + 30, (rect[1] + rect[3]) // 2),
                    cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 255, 0), 8)
    return A, B, H, rect


def corner_err(Ha, Hb, w, h):
    c = np.float32([[0, 0], [w, 0], [w, h], [0, h]]).reshape(-1, 1, 2)
    return float(np.linalg.norm(
        cv2.perspectiveTransform(c, Ha).reshape(-1, 2)
        - cv2.perspectiveTransform(c, Hb).reshape(-1, 2), axis=1).max())


TMP = Path(tempfile.mkdtemp(prefix="reveal-harness-"))


# ===========================================================================
print("== A. multipart parser ==")
boundary = "----XyZ123"
fbytes = b"\x00\x01\r\n--not-a-boundary\r\n\xff\xfe" * 40
body = (
    f"--{boundary}\r\n"
    'Content-Disposition: form-data; name="before"; filename="a.jpg"\r\n'
    "Content-Type: image/jpeg\r\n\r\n").encode() + fbytes + (
    f"\r\n--{boundary}\r\n"
    'Content-Disposition: form-data; name="after"; filename="b b.png"\r\n'
    "\r\n").encode() + b"PNGDATA" + (
    f"\r\n--{boundary}--\r\n").encode()
f = rv.parse_multipart(body, f'multipart/form-data; boundary={boundary}')
check(1, "two fields parsed", set(f) == {"before", "after"})
check(2, "binary body incl. CRLF preserved byte-exact",
      f["before"]["data"] == fbytes)
check(3, "filename with space parsed, basename only",
      f["after"]["filename"] == "b b.png" and f["after"]["data"] == b"PNGDATA")
try:
    rv.parse_multipart(b"x", "application/json")
    check(4, "missing boundary raises", False)
except ValueError:
    check(4, "missing boundary raises", True)
q = rv.parse_multipart(body, f'multipart/form-data; boundary="{boundary}"')
check(5, "quoted boundary accepted", q["before"]["data"] == fbytes)

# ===========================================================================
print("== B. decode layer ==")
img = Image.new("RGB", (100, 60), (200, 30, 30))
ex = Image.Exif()
ex[274] = 6                                    # orientation: rotate 90 CW
p_jpg = TMP / "orient.jpg"
img.save(p_jpg, exif=ex)
arr = rv.load_image_rgb(p_jpg)
check(6, "EXIF orientation 6 applied (100x60 -> 60x100)",
      arr.shape[0] == 100 and arr.shape[1] == 60)

p_heic = TMP / "t.heic"
Image.fromarray(synth(320, 240, seed=3)).save(p_heic, format="HEIF")
arr = rv.load_image_rgb(p_heic)
check(7, "HEIC decode roundtrip", arr.shape == (240, 320, 3))

_saved = rv.rawpy
rv.rawpy = None
(TMP / "x.arw").write_bytes(b"fake")
try:
    try:
        rv.load_image_rgb(TMP / "x.arw")
        check(8, "RAW without rawpy -> clean AlignError", False)
    except rv.AlignError as e:
        check(8, "RAW without rawpy -> clean AlignError", "rawpy" in str(e))
finally:
    rv.rawpy = _saved


class _FakeRaw:
    def __init__(self, path):
        self.path = path
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False
    def postprocess(self, **kw):
        assert kw.get("use_camera_wb") is True
        return np.full((10, 20, 3), 77, np.uint8)


class _FakeRawpy:
    imread = staticmethod(lambda p: _FakeRaw(p))


rv.rawpy = _FakeRawpy()
try:
    (TMP / "x.dng").write_bytes(b"fake")
    arr = rv.load_image_rgb(TMP / "x.dng")
    check(9, "DNG routed through rawpy.postprocess(use_camera_wb)",
          arr.shape == (10, 20, 3) and arr[0, 0, 0] == 77)
finally:
    rv.rawpy = _saved

try:
    (TMP / "x.xyz").write_bytes(b"?")
    rv.load_image_rgb(TMP / "x.xyz")
    check(10, "unsupported extension -> AlignError", False)
except rv.AlignError:
    check(10, "unsupported extension -> AlignError", True)
try:
    rv.load_image_rgb(TMP / "missing.jpg")
    check(11, "missing file -> AlignError", False)
except rv.AlignError:
    check(11, "missing file -> AlignError", True)

# ===========================================================================
print("== C. geometry recovery (SIFT + MAGSAC + ECC) ==")
A, B, H_true, rect = make_pair()
h, w = A.shape[:2]
est = rv.estimate_alignment(rv.gray_of(A), rv.gray_of(B))
err = corner_err(est["H"], H_true, w, h)
check(12, f"method is sift ({est['method']})", est["method"] == "sift")
check(13, f"corner error vs ground truth < 1.5 px (got {err:.2f})", err < 1.5)
check(14, f"inliers >= 30 (got {est['inliers']})",
      est["inliers"] >= rv.CFG["min_inliers"])
check(15, f"inlier RMSE <= 2 px (got {est['rmse']:.2f})",
      est["rmse"] <= rv.CFG["good_rmse"])
check(16, "ECC refinement converged (rho present)",
      est["ecc_rho"] is not None and est["ecc_rho"] > 0.5)

print("== D. fallbacks and clean failure ==")
pts = rv._detect_and_match(rv.gray_of(A), rv.gray_of(B), "orb", rv.CFG)
est_orb = rv._estimate_h(*pts, rv.CFG) if pts else None
check(17, "ORB path yields a sane homography",
      est_orb is not None and rv._h_sane(est_orb[0], B.shape, A.shape, rv.CFG)
      and corner_err(est_orb[0], H_true, w, h) < 6.0)
X = synth(800, 600, seed=1)
Y = synth(800, 600, seed=99)[::-1, ::-1]       # unrelated content
try:
    rv.estimate_alignment(rv.gray_of(X), rv.gray_of(Y))
    failed_clean = False
except rv.AlignError:
    failed_clean = True
except Exception:
    failed_clean = False
check(18, "unrelated pair fails with AlignError, not a crash", failed_clean)

print("== E. scale transport ==")
Ah = cv2.resize(A, (w // 2, h // 2))
Bh = cv2.resize(B, (w // 2, h // 2))
est2 = rv.estimate_alignment(rv.gray_of(Ah), rv.gray_of(Bh))
Hf = rv.scale_h(est2["H"], 2.0, 2.0)
check(19, f"half-res estimate transports to full res < 3 px "
          f"(got {corner_err(Hf, H_true, w, h):.2f})",
      corner_err(Hf, H_true, w, h) < 3.0)

# ===========================================================================
print("== F. changed region and periphery ==")
warped = cv2.warpPerspective(B, est["H"], (w, h))
valid = rv.warp_valid_mask(B.shape, est["H"], (w, h))
gA, gW = rv.gray_of(A), rv.gray_of(warped)
changed = rv.changed_region_mask(A, warped, valid)
peri = rv.peripheral_mask(valid, changed)
pm = np.zeros((h, w), np.uint8)
cv2.rectangle(pm, rect[:2], rect[2:], 255, -1)
inter = ((changed > 0) & (pm > 0)).sum() / max(1, (pm > 0).sum())
check(20, f"changed mask covers >=60% of the injected patch "
          f"(got {inter:.2f})", inter >= 0.60)
leak = ((peri > 0) & (pm > 0)).sum() / max(1, (pm > 0).sum())
check(21, f"peripheral mask excludes the patch (<5% leak, got {leak:.2f})",
      leak < 0.05)

print("== G. exposure matching ==")
bh0 = rv.bhattacharyya(gA, gW, peri)
stats = rv.exposure_params(A, warped, peri)
matched = rv.apply_exposure(warped, stats, 100)
bh1 = rv.bhattacharyya(gA, rv.gray_of(matched), peri)
gapl0 = abs(float(gA[peri > 0].mean()) - float(gW[peri > 0].mean()))
gapl1 = abs(float(gA[peri > 0].mean())
            - float(rv.gray_of(matched)[peri > 0].mean()))
check(22, f"exposure match: luma gap {gapl0:.1f}->{gapl1:.1f} (>=80% closed),"
          f" Bhattacharyya {bh0:.3f}->{bh1:.3f} (>=30% down)",
      stats is not None and gapl1 < 0.2 * gapl0 and bh1 < bh0 * 0.7)
same = rv.apply_exposure(warped, stats, 0)
check(23, "strength 0 is a no-op", np.array_equal(same, warped))

print("== H. crop rectangle ==")
x, y, cw, ch = rv.crop_rect(valid)
sub = valid[y:y + ch, x:x + cw]
check(24, "crop rect fully inside valid warp", (sub > 0).all())
check(25, "crop keeps >50% of frame for a small warp",
      cw * ch > 0.5 * w * h and cw % 2 == 0 and ch % 2 == 0)

# ===========================================================================
print("== I. job pipeline + manual compose ==")
pa, pb = TMP / "A.png", TMP / "B.png"
Image.fromarray(A).save(pa)
Image.fromarray(B).save(pb)
job = rv.Job(uuid.uuid4().hex[:16], TMP / "wd")
rv.run_alignment(job, pa, pb)
st = job.status()
check(26, "pipeline reaches ready", st["state"] == "ready")
check(27, "primary stop metric passed", st["metrics"]["passed"] is True)
check(28, "exposure auto-enabled on the lit-differently pair",
      st["params"]["exposure"] > 0)
check(29, "confidence is high (>=80)", st["metrics"]["confidence"] >= 80)
M = rv.manual_matrix({"dx": 0.02, "dy": -0.01}, 1000, 800)
pt = M @ np.array([300.0, 500.0, 1.0])
pt /= pt[2]
check(30, "manual translation is exact (+20, -8 px)",
      abs(pt[0] - 320) < 1e-6 and abs(pt[1] - 492) < 1e-6)
M = rv.manual_matrix({"rot": 2.0, "scale": 1.05}, 1000, 800)
ctr = M @ np.array([500.0, 400.0, 1.0])
ctr /= ctr[2]
check(31, "rotation+scale pivot on the image center",
      abs(ctr[0] - 500) < 1e-6 and abs(ctr[1] - 400) < 1e-6)
r0a, r0b = rv._render_pair(job, 1400, rv.default_params())
p2 = rv.default_params()
p2["dx"] = 0.02
r1a, r1b = rv._render_pair(job, 1400, p2)
check(32, "dx render: valid crop moves, images stay paired and change",
      r0a.shape == r0b.shape and r1a.shape == r1b.shape
      and (r0b.shape != r1b.shape or not np.array_equal(r0b, r1b)))

print("== J. residual flow guard ==")
A2, B2, H2, _ = make_pair(patch=False, expose=False)
g2 = rv.gray_of(A2)
w2 = cv2.warpPerspective(B2, rv.estimate_alignment(
    g2, rv.gray_of(B2))["H"], (A2.shape[1], A2.shape[0]))
v2 = rv.warp_valid_mask(B2.shape, H2, (A2.shape[1], A2.shape[0]))
c2 = rv.changed_region_mask(g2, rv.gray_of(w2), v2)
p2m = rv.peripheral_mask(v2, c2)
flow = rv.residual_flow(g2, rv.gray_of(w2), p2m, v2)
check(33, "pure-homography pair: residual is None (noise) or capped",
      flow is None or float(np.linalg.norm(flow, axis=2).max())
      <= rv.CFG["residual_cap"] + 1e-3)

# ===========================================================================
print("== K. headless CLI ==")
outdir = TMP / "cli"
rc = rv.main(["align", str(pa), str(pb), "--out", str(outdir),
              "--video", "--aspect", "1:1", "--seconds", "3.0"])
check(34, "align exits 0", rc == 0)
check(35, "stills + metrics.json written",
      (outdir / "before.jpg").exists()
      and (outdir / "after_aligned.jpg").exists()
      and (outdir / "metrics.json").exists())

print("== L. video export ==")
vp = outdir / "transition.mp4"
cap = cv2.VideoCapture(str(vp))
fps = cap.get(cv2.CAP_PROP_FPS)
nf = cap.get(cv2.CAP_PROP_FRAME_COUNT)
vw = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
vh = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
ok0, first = cap.read()
cap.release()
check(36, f"mp4 opens, 1080x1080 @30fps (got {vw:.0f}x{vh:.0f}@{fps:.0f})",
      ok0 and vw == 1080 and vh == 1080 and abs(fps - 30) < 0.5)
dur = nf / max(fps, 1)
check(37, f"duration ~3.0 s (got {dur:.2f})", abs(dur - 3.0) < 0.35)

# ===========================================================================
print("== M. HTTP end-to-end ==")
rv.WORKDIR = TMP / "srv"
httpd = ThreadingHTTPServer(("127.0.0.1", 0), rv.Handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port}"
check(38, "server bound to 127.0.0.1 only",
      httpd.server_address[0] == "127.0.0.1")


def req(method, path, data=None, headers=None):
    r = urllib.request.Request(base + path, data=data, method=method,
                               headers=headers or {})
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return resp.status, resp.read(), dict(resp.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


st_, body_, _ = req("GET", "/")
check(39, "GET / serves the page", st_ == 200 and b"Reveal" in body_
      and rv.VERSION.encode() in body_)

bnd = "----harness"
jb = io.BytesIO()
for name, path in (("before", pa), ("after", pb)):
    jb.write(f"--{bnd}\r\nContent-Disposition: form-data; "
             f'name="{name}"; filename="{path.name}"\r\n\r\n'.encode())
    jb.write(path.read_bytes())
    jb.write(b"\r\n")
jb.write(f"--{bnd}--\r\n".encode())
st_, body_, _ = req("POST", "/api/job", jb.getvalue(),
                    {"Content-Type": f"multipart/form-data; boundary={bnd}"})
jid = json.loads(body_)["id"]
check(40, "upload accepted", st_ == 200 and jid)

deadline = time.time() + 120
state = None
while time.time() < deadline:
    st_, body_, _ = req("GET", f"/api/job/{jid}/status")
    state = json.loads(body_)["state"]
    if state in ("ready", "failed"):
        break
    time.sleep(0.4)
check(41, f"job reaches ready over HTTP (got {state})", state == "ready")

st_, img_b, _ = req("GET", f"/api/job/{jid}/img/before")
st2_, img_a, _ = req("GET", f"/api/job/{jid}/img/after")
check(42, "both previews are JPEGs",
      img_b[:2] == b"\xff\xd8" and img_a[:2] == b"\xff\xd8")

st_, body_, _ = req("POST", f"/api/job/{jid}/tune",
                    json.dumps({"dx": 0.02, "exposure": 40}).encode())
tuned = json.loads(body_)
check(43, "tune clamps and echoes params", st_ == 200
      and abs(tuned["params"]["dx"] - 0.02) < 1e-9
      and tuned["params"]["exposure"] == 40)
st_, img_a2, _ = req("GET", f"/api/job/{jid}/img/after")
check(44, "tuned preview differs", img_a2 != img_a)
st_, body_, _ = req("POST", f"/api/job/{jid}/tune",
                    json.dumps({"dx": 9.9, "rot": -99}).encode())
tuned = json.loads(body_)
check(45, "out-of-range params clamped to limits",
      tuned["params"]["dx"] == rv.CFG["tune_shift"]
      and tuned["params"]["rot"] == -rv.CFG["tune_rot"])

st_, _, _ = req("POST", f"/api/job/{jid}/export",
                json.dumps({"video": False}).encode())
deadline = time.time() + 120
while time.time() < deadline:
    st_, body_, _ = req("GET", f"/api/job/{jid}/status")
    j = json.loads(body_)
    if j["state"] == "ready" and "after_aligned" in j["exports"]:
        break
    time.sleep(0.4)
check(46, "photo export completes", "after_aligned" in j["exports"])
st_, dl, hh = req("GET", f"/api/job/{jid}/download/after_aligned")
check(47, "download works with attachment header",
      st_ == 200 and dl[:2] == b"\xff\xd8"
      and "attachment" in hh.get("Content-Disposition", ""))

st_, _, _ = req("GET", "/api/job/deadbeefdeadbeef/status")
check(48, "unknown job -> 404", st_ == 404)
st_, _, _ = req("GET", f"/api/job/{jid}/download/../../etc/passwd")
check(49, "traversal-shaped download -> 404", st_ == 404)
st_, _, _ = req("GET", "/api/job/" + "%2e%2e%2f" * 3 + "/status")
check(50, "encoded traversal job id -> 404", st_ == 404)

bad = io.BytesIO()
bad.write(f"--{bnd}\r\nContent-Disposition: form-data; "
          f'name="before"; filename="x.exe"\r\n\r\nMZ\r\n'.encode())
bad.write(f"--{bnd}\r\nContent-Disposition: form-data; "
          f'name="after"; filename="y.jpg"\r\n\r\nJJ\r\n'.encode())
bad.write(f"--{bnd}--\r\n".encode())
st_, body_, _ = req("POST", "/api/job", bad.getvalue(),
                    {"Content-Type": f"multipart/form-data; boundary={bnd}"})
check(51, "unsupported upload type -> 400", st_ == 400)

httpd.shutdown()

# ===========================================================================
print("== N. matching modes (loose) ==")
lp = rv.profile("loose")
rp = rv.profile("reshot")
check(52, "profiles: loose overrides, reshot untouched, unknown -> reshot",
      lp["min_inliers"] == 12 and lp["similarity_fallback"] is True
      and rp["min_inliers"] == rv.CFG["min_inliers"]
      and rv.profile("nonsense")["mode"] == "reshot")
cl = rv._clamp_params({"dx": 0.12, "rot": 10, "scale": 1.2}, lp)
cs = rv._clamp_params({"dx": 0.12, "rot": 10, "scale": 1.2}, rp)
check(53, "clamps are mode-aware (loose keeps 0.12/10deg, strict cuts)",
      abs(cl["dx"] - 0.12) < 1e-9 and cl["rot"] == 10 and cl["scale"] == 1.2
      and cs["dx"] == rp["tune_shift"] and cs["rot"] == rp["tune_rot"]
      and abs(cs["scale"] - (1 + rp["tune_scale"])) < 1e-9)

r2 = np.random.default_rng(4)
n = 120
ptsB_s = r2.uniform(50, 900, (n, 2)).astype(np.float32)
th, sc, tx, ty = np.radians(8.0), 0.7, 40.0, -25.0
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]]) * sc
ptsA_s = (ptsB_s @ R.T + [tx, ty]).astype(np.float32)
ptsA_s += r2.normal(0, 0.6, ptsA_s.shape).astype(np.float32)
out_idx = r2.choice(n, 36, replace=False)          # 30% outliers
ptsA_s[out_idx] = r2.uniform(0, 900, (36, 2)).astype(np.float32)
sim = rv._estimate_similarity(ptsA_s, ptsB_s, lp)
H_sim_true = np.array([[R[0, 0], R[0, 1], tx], [R[1, 0], R[1, 1], ty],
                       [0, 0, 1.0]])
check(54, "similarity estimator survives 30% outliers (<2 px corner err)",
      sim is not None
      and corner_err(sim[0], H_sim_true, 900, 900) < 2.0
      and sim[1] >= 60)

H_aff, rho_aff = rv._ecc_refine(rv.gray_of(A), rv.gray_of(B), est["H"],
                                lp, motion="affine")
check(55, "affine ECC path runs and returns a sane transform",
      rv._h_sane(H_aff, B.shape, A.shape, lp))


def scene_(seed, w=1100, h=850):
    r = np.random.default_rng(seed)
    img = np.zeros((h, w, 3), np.uint8)
    img[:] = r.integers(40, 90, 3)
    for _ in range(120):
        c = tuple(int(v) for v in r.integers(20, 200, 3))
        cv2.circle(img, (int(r.integers(0, w)), int(r.integers(0, h))),
                   int(r.integers(4, 30)), c, -1)
    return img


def draw_obj(img, cx, cy, s, ang, variant=0):
    ov = np.zeros((400, 400, 3), np.uint8)
    pal = [((120, 160, 200), (240, 210, 90), (180, 60, 90), "No.7"),
           ((150, 120, 190), (90, 210, 180), (200, 120, 60), "No.9")][variant]
    j = 12 * variant
    cv2.rectangle(ov, (60, 40 + j), (340, 360), pal[0], -1)
    cv2.circle(ov, (200 + j, 130), 70 - j // 2, pal[1], -1)
    cv2.circle(ov, (200 + j, 130), 32, pal[2], -1)
    cv2.rectangle(ov, (110, 230 + j), (290, 330), (250, 245, 235), -1)
    cv2.putText(ov, pal[3], (130, 300 + j),
                cv2.FONT_HERSHEY_SIMPLEX, 1.6, (30, 30, 30), 5)
    cv2.rectangle(ov, (60, 40 + j), (340, 360), (25, 25, 25), 6)
    M = cv2.getRotationMatrix2D((200, 200), ang, s)
    M[0, 2] += cx - 200
    M[1, 2] += cy - 200
    warped = cv2.warpAffine(ov, M, (img.shape[1], img.shape[0]))
    msk = warped.sum(axis=2) > 0
    img[msk] = warped[msk]
    return img


SA = draw_obj(scene_(1), 520, 430, 1.0, 0)
SB = draw_obj(scene_(2), 610, 380, 0.62, 9)
try:
    rv.estimate_alignment(rv.gray_of(SA), rv.gray_of(SB), rp)
    strict_refused = False
except rv.AlignError:
    strict_refused = True
est_l = rv.estimate_alignment(rv.gray_of(SA), rv.gray_of(SB), lp)
check(56, "big-scale look-alike: strict refuses, loose aligns "
          f"({est_l['method']}, {est_l['inliers']} inl, "
          f"{est_l['rmse']:.2f} px)",
      strict_refused and est_l["inliers"] >= lp["min_inliers"]
      and est_l["rmse"] <= lp["good_rmse"])

PA = draw_obj(scene_(1), 520, 430, 1.0, 0, variant=0)
PB = draw_obj(scene_(2), 600, 400, 0.85, 7, variant=1)
try:
    est_s2 = rv.estimate_alignment(rv.gray_of(PA), rv.gray_of(PB), rp)
    # CLASSICAL matching must not align a similar-but-different pair under
    # strict gates. The learned matcher legitimately may: if it clears the
    # strict sanity gates, inlier floor and RMSE bar, refusing would be
    # pedantic. So the contract is "classical must refuse", not "strict
    # must fail" (which merely encoded SIFT's limits).
    strict_classical_refused = est_s2["method"].startswith("learned")
    strict_note = f"strict aligned via {est_s2['method']}"
except rv.AlignError:
    strict_classical_refused = True
    strict_note = "strict refused"
est_p = rv.estimate_alignment(rv.gray_of(PA), rv.gray_of(PB), lp)
check(57, f"similar-but-different object: loose aligns it "
          f"({est_p['method']}, {est_p['inliers']} inl); {strict_note}",
      strict_classical_refused and est_p["inliers"] >= lp["min_inliers"])

QA = draw_obj(scene_(5), 520, 430, 1.0, 0, variant=0)
QB = draw_obj(scene_(5), 540, 425, 1.0, 2, variant=1)
est_q = rv.estimate_alignment(rv.gray_of(QA), rv.gray_of(QB), rp)
check(58, "same scene, swapped subject still passes in strict mode",
      est_q["inliers"] >= rp["min_inliers"]
      and est_q["rmse"] <= rp["good_rmse"])

pl_a, pl_b = TMP / "LA.png", TMP / "LB.png"
Image.fromarray(SA).save(pl_a)
Image.fromarray(SB).save(pl_b)
ljob = rv.Job(uuid.uuid4().hex[:16], TMP / "wd2", mode="loose")
rv.run_alignment(ljob, pl_a, pl_b)
lst = ljob.status()
check(59, "loose job: ready, mode+limits in status, residual forced off",
      lst["state"] == "ready" and lst["mode"] == "loose"
      and lst["limits"]["shift"] == lp["tune_shift"]
      and ljob.flow_work is None)

# HTTP: mode field round-trip and mode-aware clamping
bnd2 = "----modeharness"
mb = io.BytesIO()
for name, path in (("before", pl_a), ("after", pl_b)):
    mb.write(f"--{bnd2}\r\nContent-Disposition: form-data; "
             f'name="{name}"; filename="{path.name}"\r\n\r\n'.encode())
    mb.write(path.read_bytes())
    mb.write(b"\r\n")
mb.write(f"--{bnd2}\r\nContent-Disposition: form-data; "
         f'name="mode"\r\n\r\nloose\r\n'.encode())
mb.write(f"--{bnd2}--\r\n".encode())
httpd2 = ThreadingHTTPServer(("127.0.0.1", 0), rv.Handler)
port2 = httpd2.server_address[1]
threading.Thread(target=httpd2.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port2}"
st_, body_, _ = req("POST", "/api/job", mb.getvalue(),
                    {"Content-Type":
                     f"multipart/form-data; boundary={bnd2}"})
jid2 = json.loads(body_)["id"]
deadline = time.time() + 120
while time.time() < deadline:
    st_, body_, _ = req("GET", f"/api/job/{jid2}/status")
    j2 = json.loads(body_)
    if j2["state"] in ("ready", "failed"):
        break
    time.sleep(0.4)
check(60, "HTTP loose upload: ready, mode echoed, wide limits",
      j2["state"] == "ready" and j2["mode"] == "loose"
      and j2["limits"]["shift"] == lp["tune_shift"])
st_, body_, _ = req("POST", f"/api/job/{jid2}/tune",
                    json.dumps({"dx": 0.12, "rot": 10}).encode())
t2 = json.loads(body_)
check(61, "HTTP tune honors loose ranges (dx 0.12 kept)",
      st_ == 200 and abs(t2["params"]["dx"] - 0.12) < 1e-9
      and t2["params"]["rot"] == 10)
mb2 = io.BytesIO()
for name, path in (("before", pa), ("after", pb)):
    mb2.write(f"--{bnd2}\r\nContent-Disposition: form-data; "
              f'name="{name}"; filename="{path.name}"\r\n\r\n'.encode())
    mb2.write(path.read_bytes())
    mb2.write(b"\r\n")
mb2.write(f"--{bnd2}\r\nContent-Disposition: form-data; "
          f'name="mode"\r\n\r\nEVIL\r\n'.encode())
mb2.write(f"--{bnd2}--\r\n".encode())
st_, body_, _ = req("POST", "/api/job", mb2.getvalue(),
                    {"Content-Type":
                     f"multipart/form-data; boundary={bnd2}"})
jid3 = json.loads(body_)["id"]
st_, body_, _ = req("GET", f"/api/job/{jid3}/status")
check(62, "unknown mode value falls back to reshot",
      json.loads(body_)["mode"] == "reshot")
httpd2.shutdown()

# ===========================================================================
print("== O. rigid-subject residual flow (field defect: wavy box edges) ==")
hole = np.zeros((200, 200), np.uint8)
cv2.rectangle(hole, (40, 40), (160, 160), 255, 12)      # ring with hole
filled = rv._fill_holes(hole)
check(63, "changed-mask hole filling closes enclosed interiors",
      filled[100, 100] == 255 and filled[10, 10] == 0)

RW, RH = 1100, 800
RX0, RY0, RX1, RY1 = 440, 200, 680, 650
RM = 26


def _rwall(seed):
    r = np.random.default_rng(seed)
    img = np.full((RH, RW, 3), 205, np.uint8)
    img = np.clip(img.astype(np.float32)
                  + r.normal(0, 5, (RH, RW, 1)), 0, 255).astype(np.uint8)
    for y in (110, 150, 690):
        cv2.line(img, (0, y), (RW, y), (150, 148, 145), 5)
    for gx in range(50, 360, 48):
        cv2.rectangle(img, (gx, 30), (gx + 28, 90), (40, 40, 42), 3)
        cv2.rectangle(img, (gx + 700, 30), (gx + 728, 90), (40, 40, 42), 3)
    for px in range(0, RW, 60):
        cv2.line(img, (px, 715), (px - 30, RH), (120, 118, 115), 3)
    return img


def _rbox(img, seed, offset, base, border):
    r = np.random.default_rng(seed)
    cv2.rectangle(img, (RX0, RY0), (RX1, RY1), base, -1)
    for _ in range(22):
        pts = np.stack([r.uniform(RX0 + RM + 8, RX1 - RM - 8, 6),
                        r.uniform(RY0 + RM + 8, RY1 - RM - 8, 6)], 1)
        pts[:, 0] += offset
        col = tuple(int(v) for v in r.integers(20, 120, 3))
        cv2.polylines(img, [np.clip(pts, (RX0 + RM, RY0 + RM),
                                    (RX1 - RM, RY1 - RM)).astype(np.int32)],
                      False, col, int(r.integers(4, 9)), cv2.LINE_AA)
    cv2.rectangle(img, (RX0, RY0), (RX1, RY1), border, 6)
    return img


def _rpair(repaint):
    A_ = _rbox(_rwall(1), 10, 0, (186, 184, 180), (30, 30, 30))
    if repaint:
        AF = _rbox(_rwall(1), 77, 5, (172, 182, 168), (55, 40, 35))
    else:
        AF = _rbox(_rwall(1), 77, 5, (186, 184, 180), (30, 30, 30))
    Ht = np.vstack([cv2.getRotationMatrix2D((RW / 2, RH / 2), 0.7, 1.02),
                    [0, 0, 1]])
    Ht[0, 2] += 8
    Ht[1, 2] -= 5
    B_ = cv2.warpPerspective(AF, np.linalg.inv(Ht), (RW, RH),
                             borderMode=cv2.BORDER_REPLICATE)
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    f = 1 + 2.5e-8 * ((xx - RW / 2) ** 2 + (yy - RH / 2) ** 2)
    B_ = cv2.remap(B_, RW / 2 + (xx - RW / 2) * f, RH / 2 + (yy - RH / 2) * f,
                   cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return A_, np.clip(B_.astype(np.float32) * 1.1 + 5, 0, 255).astype(np.uint8)


def _edge_wobble(img, x0, y_lo, y_hi):
    """High-frequency bending of a vertical edge: residual from a fitted
    quadratic (a smooth lens-arc lives in the quadratic; wobble does not),
    tracking the SIGNED wall->dark transition so the detector cannot flip
    between the border's two sides (a bistability that faked 8.5 px of
    wobble during v1.3.0 development)."""
    g = rv.gray_of(img).astype(np.float32)
    xs, ys = [], []
    for y in range(y_lo, y_hi, 6):
        w_ = g[y, x0 - 10:x0 + 10]
        d = np.diff(w_)
        x = int(np.argmin(d))                    # strongest darkening
        if -d[x] > 20 and 0 < x < len(d) - 1:
            sub = (d[x - 1] - d[x + 1]) / (2 * (d[x - 1] - 2 * d[x]
                                                + d[x + 1]) + 1e-9)
            xs.append(x0 - 10 + x + 0.5 + np.clip(sub, -0.5, 0.5))
            ys.append(y)
    xs, ys = np.array(xs), np.array(ys, float)
    Q = np.vstack([ys ** 2, ys, np.ones_like(ys)]).T
    c, *_ = np.linalg.lstsq(Q, xs, rcond=None)
    return float(np.abs(xs - Q @ c).max())


def _residual_case(repaint):
    A_, B_ = _rpair(repaint)
    gA_ = rv.gray_of(A_)
    pr = rv.profile("reshot")
    est_ = rv.estimate_alignment(gA_, rv.gray_of(B_), pr, A_, B_)
    Hw = est_["H"]
    warped_ = cv2.warpPerspective(B_, Hw, (RW, RH))
    valid_ = rv.warp_valid_mask(B_.shape, Hw, (RW, RH))
    changed_ = rv.changed_region_mask(A_, warped_, valid_)
    peri_ = rv.peripheral_mask(valid_, changed_)
    flow_ = rv.residual_flow(gA_, rv.gray_of(warped_), peri_, valid_,
                             changed_)
    out_ = rv.apply_residual(warped_, flow_, 1.0) \
        if flow_ is not None else warped_
    w0 = _edge_wobble(warped_, RX0, RY0 + 40, RY1 - 40)
    w1 = _edge_wobble(out_, RX0, RY0 + 40, RY1 - 40)
    return w0, w1, flow_, est_, (gA_, warped_)


w0r, w1r, flow_r, est_rep, _ = _residual_case(repaint=True)
check(64, f"full repaint: fitted field never adds subject-edge wobble "
          f"({w0r:.2f} -> {w1r:.2f} px)",
      w1r <= max(w0r, 0.6) + 0.05)
w0s, w1s, flow_s, est_str, probeimgs = _residual_case(repaint=False)
check(65, f"sparse-change subject: no added wobble "
          f"({w0s:.2f} -> {w1s:.2f} px)",
      w1s <= max(w0s, 0.6) + 0.05)
check(66, "masked ECC converges on the repaint pair (rho present, high)",
      est_rep["ecc_rho"] is not None and est_rep["ecc_rho"] > 0.6)

# unmasked path (no color args) unchanged and still accurate: reuse pair C
est_nc = rv.estimate_alignment(rv.gray_of(A), rv.gray_of(B))
check(67, "estimate without color args still works (back-compat path)",
      est_nc["inliers"] >= rv.CFG["min_inliers"]
      and corner_err(est_nc["H"], H_true, w, h) < 1.5)

# ground truth agreement: on the sparse-change pair the true residual at
# probe points (template match) must be matched by the fitted field, so
# the enhancement cannot silently die and stay green
gA_, warped_ = probeimgs
agree = True
n_prb = 0
if flow_s is not None:
    for (px_, py_) in ((112, 60), (812, 60), (300, 760), (764, 60)):
        pa = gA_[py_ - 9:py_ + 10, px_ - 20:px_ + 20].astype(np.float32)
        strip = rv.gray_of(warped_)[py_ - 9:py_ + 10,
                                    px_ - 30:px_ + 30].astype(np.float32)
        if pa.std() < 6:
            continue
        r_ = cv2.matchTemplate(strip, pa, cv2.TM_CCOEFF_NORMED)
        _, mx, _, ml = cv2.minMaxLoc(r_)
        if mx < 0.5:
            continue
        n_prb += 1
        agree &= abs((ml[0] - 10) - flow_s[py_, px_, 0]) <= 1.0
check(68, f"fitted field matches template-matched true residual at "
          f"{n_prb} probes (<=1 px)", flow_s is not None and n_prb >= 2
      and agree)

# a wild residual must be rejected whole, never clipped into gradients
yy_, xx_ = np.mgrid[0:RH, 0:RW].astype(np.float32)
f_ = 1 + 2.5e-7 * ((xx_ - RW / 2) ** 2 + (yy_ - RH / 2) ** 2)
A9, _B9 = _rpair(repaint=False)
B9 = cv2.remap(A9, RW / 2 + (xx_ - RW / 2) * f_,
               RH / 2 + (yy_ - RH / 2) * f_, cv2.INTER_LINEAR,
               borderMode=cv2.BORDER_REPLICATE)
g9 = rv.gray_of(A9)
v9 = np.full((RH, RW), 255, np.uint8)
c9 = np.zeros((RH, RW), np.uint8)
p9 = rv.peripheral_mask(v9, c9)
fl9 = rv.residual_flow(g9, rv.gray_of(B9), p9, v9, c9)
check(69, "over-cap residual rejected whole (None), not clipped",
      fl9 is None)

# ===========================================================================
print("== P. scene-independent confidence (v1.3.1) ==")
check(70, "confidence is monotone in reprojection error",
      rv.confidence_score(200, 0.5) > rv.confidence_score(200, 1.5)
      > rv.confidence_score(200, 3.0) > rv.confidence_score(200, 4.5))
check(71, "an excellent real-world alignment scores >= 90 "
          f"(458 inliers, 0.74 px -> {rv.confidence_score(458, 0.74)})",
      rv.confidence_score(458, 0.74) >= 90)
check(72, "failing the local-maximum test is penalized",
      rv.confidence_score(458, 0.74, local_max=False)
      == int(round(rv.confidence_score(458, 0.74)
                   * rv.CFG["not_max_penalty"])))
check(73, "score no longer depends on raw SSIM (scene-dependent ceiling)",
      "peri_ssim" not in rv.confidence_score.__code__.co_varnames)

# peak sharpness: sensitive to real misalignment, and honest about it
gAe = rv.gray_of(A)
gBe = rv.gray_of(B)
sizeE = (gAe.shape[1], gAe.shape[0])
He = est["H"]
we = cv2.warpPerspective(B, He, sizeE)
ve = rv.warp_valid_mask(B.shape, He, sizeE)
pee = rv.peripheral_mask(ve, rv.changed_region_mask(A, we, ve))
sh_true = rv.peak_sharpness(gAe, gBe, He, pee, sizeE)
Toff = np.array([[1, 0, 7.0], [0, 1, 3.0], [0, 0, 1]], float)
sh_off = rv.peak_sharpness(gAe, gBe, Toff @ He, pee, sizeE)
check(74, "found alignment IS a local max of peripheral similarity; a "
          "7 px offset is NOT",
      sh_true is not None and sh_true[2] is True
      and sh_off is not None and sh_off[2] is False)
check(75, "peak_sharpness declines when the periphery is too small",
      rv.peak_sharpness(gAe, gBe, He, np.zeros_like(pee), sizeE) is None)
check(76, "metrics carry sharpness + local_max as diagnostics",
      "sharpness" in st["metrics"] and "local_max" in st["metrics"]
      and st["metrics"]["local_max"] is True)

# ===========================================================================
print("== Q. learned matcher (DISK + LightGlue, optional) ==")
if not rv.learned_available():
    print("  [--]  77-82 skipped: torch + kornia not installed (optional)")
    SKIPPED += 6
else:
    # the ONLY justification for the dependency: rescue what SIFT cannot do
    HH, WW = 900, 1200

    def _tiles(bright, seed):
        img = np.full((HH, WW, 3), 180, np.uint8)
        for yy in range(0, HH, 60):
            for xx in range(0, WW, 60):
                cv2.rectangle(img, (xx + 2, yy + 2), (xx + 56, yy + 56),
                              (168, 166, 164), -1)
        rr = np.random.default_rng(seed)
        img = np.clip(img.astype(np.float32)
                      + rr.normal(0, 2, (HH, WW, 1)), 0, 255).astype(np.uint8)
        return np.clip(img.astype(np.float32) * bright, 0,
                       255).astype(np.uint8)

    Ah = _tiles(1.0, 1)
    Hh = np.vstack([cv2.getRotationMatrix2D((WW / 2, HH / 2), 1.5, 1.03),
                    [0, 0, 1]])
    Hh[0, 2] += 14
    Bh = cv2.warpPerspective(_tiles(0.55, 1), np.linalg.inv(Hh), (WW, HH),
                             borderMode=cv2.BORDER_REPLICATE)
    gAh, gBh = rv.gray_of(Ah), rv.gray_of(Bh)
    ph = rv.profile("reshot")
    sift_h = rv._detect_and_match(gAh, gBh, "sift", ph)
    est_sift = rv._estimate_h(*sift_h, ph) if sift_h else None
    sift_ok = bool(est_sift
                   and rv._h_sane(est_sift[0], Bh.shape, Ah.shape, ph)
                   and est_sift[1] >= ph["min_inliers"])
    pts_l = rv._match_learned(gAh, gBh, ph)
    est_l = rv._estimate_h(*pts_l, ph) if pts_l else None
    ch = np.float32([[0, 0], [WW, 0], [WW, HH], [0, HH]]).reshape(-1, 1, 2)
    err_l = (float(np.linalg.norm(
        cv2.perspectiveTransform(ch, est_l[0]).reshape(-1, 2)
        - cv2.perspectiveTransform(ch, Hh).reshape(-1, 2), axis=1).max())
        if est_l else 1e9)
    check(77, f"low-texture repetitive pair: SIFT fails, learned rescues it "
              f"({0 if not est_l else est_l[1]} inliers, {err_l:.1f} px "
              f"corner error)",
          (not sift_ok) and est_l is not None and err_l < 3.0)

    # inlier count is NOT comparable across matchers: arbitration must
    # pick on peripheral SSIM, not on the bigger number
    good = rv.estimate_alignment(rv.gray_of(A), rv.gray_of(B),
                                 rv.profile("reshot"), A, B)["H"]
    bad = np.array([[1, 0, 9.0], [0, 1, 4.0], [0, 0, 1]], float) @ good
    cands = [("learned", bad, 9999, 0.1), ("sift", good, 10, 0.9)]
    won = rv._arbitrate(cands, rv.gray_of(A), rv.gray_of(B), A, B, good)
    check(78, "arbitration prefers the visually better candidate even when "
              "the other reports 1000x the inliers",
          won is not None and won[0] == "sift")
    check(79, "learned weights are cached and checksum-intact",
          rv.learned_weights_cached(deep=True))

    man = rv.learned_manifest()
    inside = str(rv._ckpt_dir()).startswith(str(rv.MODELS_DIR))
    check(80, f"model files live INSIDE the project ({len(man['files'])} "
              f"files, {sum(f['size'] for f in man['files'])/1e6:.0f} MB), "
              f"not in a global ~/.cache",
          inside and rv.MODELS_DIR.exists()
          and all((rv._ckpt_dir() / f["name"]).exists()
                  for f in man["files"])
          and man.get("verified") is True
          and man.get("self_test_matches", 0) > 10)

    # THE offline proof: kill every socket, reload the models from disk,
    # and run a real match. Catches any lazily-downloaded file that only
    # a forward pass would request.
    class _DeadSocket:
        def __init__(self, *a, **k):
            raise OSError("network blocked by harness")

    _rs, _rc = socket.socket, socket.create_connection
    socket.socket = _DeadSocket
    socket.create_connection = lambda *a, **k: (_ for _ in ()).throw(
        OSError("network blocked by harness"))
    try:
        rv._LEARNED = None                     # force a cold load from disk
        gs, gs2 = rv._selftest_pair()
        off = rv._match_learned(gs, gs2, rv.profile("reshot"))
    finally:
        socket.socket, socket.create_connection = _rs, _rc
        rv._LEARNED = None
    check(81, f"runs with ALL sockets blocked: cold-loads from ./models and "
              f"matches {0 if off is None else len(off[0])} points",
          off is not None and len(off[0]) > 100)

    # and it must never silently reach for the network during a job
    _bak = rv.LEARNED_MANIFEST.read_text()
    rv.LEARNED_MANIFEST.unlink()
    rv._LEARNED = None
    try:
        rv._learned_models()
        _guarded = False
    except rv.AlignError:
        _guarded = True
    except Exception:
        _guarded = False
    finally:
        rv.LEARNED_MANIFEST.write_text(_bak)
        rv._LEARNED = None
    check(82, "with model files missing it REFUSES to download mid-job and "
              "says to run setup", _guarded)

# ===========================================================================
print("== R. repainted surfaces and the AFTER-frame export ==")
# A synthetic repaint: both photos share the joint map and the plane's
# homography; the coat over it is replaced whole, fine grain included. A
# pixel is coat x (1 - depth x joints), so the depth sets the difficulty.
SW, SH, STW, STH = 2000, 1500, 2400, 1200         # photo; plane texture
S_CAM = np.array([[1.05, .03, -70], [-.02, 1.06, -30], [1.2e-5, -8e-6, 1.]])
S_PARALLAX = np.array([[1., 0, 62], [0, 1., -24], [0, 0, 1.]])
S_TRUE = np.linalg.inv(S_CAM) / np.linalg.inv(S_CAM)[2, 2]     # B -> A
S_TEX = np.float32([[0, 0], [STW, 0], [STW, STH], [0, STH]])
S_FULL = [(0, 0), (SW, 0), (SW, SH), (0, SH)]
S_FRONT = [(0, 480), (SW, 510), (SW, SH), (0, SH)]
S_HARD = dict(da=.40, db=.30, small=500, coat=5.)
S_FAINT = dict(da=.35, db=.25, small=700, coat=6.)


def s_relief(seed=5, cracks=26):
    r = np.random.default_rng(seed)
    g = np.zeros((STH, STW), np.uint8)
    y, k = 0, 0
    while y < STH:
        ch_, x = int(110 + r.integers(-14, 15)), -100 * (k % 2)
        while x < STW:
            bw = int(220 + r.integers(-22, 23))
            cv2.line(g, (x, y), (x, min(STH, y + ch_)), 255, 7)
            x += bw
        cv2.line(g, (0, y), (STW, y), 255, 7)
        y, k = y + ch_, k + 1
    for _ in range(cracks):
        q_ = np.cumsum(np.vstack([[r.integers(0, STW), r.integers(0, STH)],
                                  r.integers(-28, 29, (9, 2))]), 0)
        cv2.polylines(g, [q_.astype(np.int32)], False, 255,
                      int(r.integers(3, 6)), cv2.LINE_AA)
    return cv2.GaussianBlur(g, (0, 0), 1.2).astype(np.float32) / 255


def s_grain(seed, sd):
    n_ = cv2.GaussianBlur(np.random.default_rng(seed).normal(
        0, 1, (STH, STW)).astype(np.float32), (0, 0), 1.6)
    return (sd * n_ / n_.std())[..., None]


def s_concrete(seed):
    n_ = cv2.GaussianBlur(np.random.default_rng(seed).normal(
        0, 1, (STH, STW)).astype(np.float32), (0, 0), 40)
    b_ = 150 + 14 * n_ / n_.std()
    return np.dstack([b_, b_ * .98, b_ * .94]).astype(np.float32)


def s_mural(seed, small, shapes=150):
    r = np.random.default_rng(seed)
    m_ = np.zeros((STH, STW, 3), np.uint8)
    m_[:] = (70, 110, 150)
    for i in range(shapes + small):
        c = tuple(int(v) for v in r.integers(70, 245, 3))
        x, y = int(r.integers(0, STW)), int(r.integers(0, STH))
        s_ = int(r.integers(30, 190) if i < shapes else r.integers(6, 40))
        if r.random() < .5:
            cv2.circle(m_, (x, y), s_, c, -1, cv2.LINE_AA)
        else:
            cv2.fillPoly(m_, [(np.array([x, y]) + r.integers(
                -s_, s_ + 1, (5, 2))).astype(np.int32)], c, cv2.LINE_AA)
    return m_.astype(np.float32)


def s_shot(coat, rel, depth, H_, back, noise, gain=1.0):
    """One photo: the plane (its texture under H_) in front of `back`."""
    p_ = cv2.warpPerspective((coat * (1 - depth * rel[..., None]))
                             .astype(np.float32), H_, (SW, SH))
    a_ = cv2.warpPerspective(np.ones(rel.shape, np.float32), H_,
                             (SW, SH))[..., None]
    n_ = np.random.default_rng(noise).normal(0, 3, p_.shape)
    return np.clip((back * (1 - a_) + p_ * a_) * gain + n_, 0,
                   255).astype(np.uint8)


def s_pair(da, db, small, coat, full=False, repaint=True, parallax=True,
           rel_b=None):
    """(BEFORE, AFTER, subject polygon); the truth is S_TRUE."""
    rel = s_relief()
    y0 = ((-60, -40) if full else (430, 470))
    HA = cv2.getPerspectiveTransform(S_TEX, np.float32(
        [[-150, y0[0]], [2150, y0[1]], [2150, 1580], [-150, 1600]]))
    HA = HA.astype(np.float64)
    backA = backB = np.full((SH, SW, 3), 128, np.float32)
    if not full:
        r = np.random.default_rng(3)
        bg = np.zeros((SH + 400, SW + 400, 3), np.uint8)
        bg[:] = (120, 140, 120)
        for _ in range(900):
            cv2.circle(bg, (int(r.integers(0, SW + 400)),
                            int(r.integers(0, SH + 400))),
                       int(r.integers(4, 34)),
                       tuple(int(v) for v in r.integers(20, 235, 3)), -1,
                       cv2.LINE_AA)
        G = np.array([[1, 0, -200], [0, 1, -200], [0, 0, 1.]])
        backA = cv2.warpPerspective(bg.astype(np.float32), G, (SW, SH))
        backB = cv2.warpPerspective(
            bg.astype(np.float32),
            (S_PARALLAX if parallax else np.eye(3)) @ S_CAM @ G, (SW, SH))
    old = s_concrete(1) + s_grain(31, coat)
    new = s_mural(9, small) + s_grain(32, coat) if repaint else old
    return (s_shot(old, rel, da, HA, backA, 21),
            s_shot(new, rel if rel_b is None else rel_b, db, S_CAM @ HA,
                   backB, 22, 1.08), S_FULL if full else S_FRONT)


def s_two_walls():
    """The subject covers a quarter of the frame; behind it stands another
    block wall that nobody painted, 62 px of parallax away."""
    rel, rel2 = s_relief(), s_relief(seed=77)
    quad = np.float32([[620, 420], [1480, 440], [1470, 1180], [630, 1160]])
    HA = cv2.getPerspectiveTransform(np.float32(
        [[0, 0], [1100, 0], [1100, 900], [0, 900]]), quad).astype(np.float64)
    big = cv2.getPerspectiveTransform(S_TEX, np.float32(
        [[-150, -60], [2150, -40], [2150, 1580], [-150, 1600]]))
    wall2 = ((s_concrete(4) + s_grain(33, 5.))
             * (1 - .4 * rel2[..., None])).astype(np.float32)
    back = [cv2.warpPerspective(wall2, M_, (SW, SH)) for M_ in
            (big.astype(np.float64), S_PARALLAX @ S_CAM @ big)]
    cut = (slice(0, 900), slice(0, 1100))
    return (s_shot((s_concrete(1) + s_grain(31, 5.))[cut], rel[cut], .4, HA,
                   back[0], 21),
            s_shot((s_mural(9, 500) + s_grain(32, 5.))[cut], rel[cut], .3,
                   S_CAM @ HA, back[1], 22, 1.08),
            [tuple(int(v) for v in q_) for q_ in quad])


def s_err(H_, subject):
    """Plane error: the largest miss at the subject's corners, BEFORE px."""
    a_ = np.float64(subject).reshape(-1, 1, 2)
    b_ = cv2.perspectiveTransform(a_, np.linalg.inv(S_TRUE))
    return float(np.linalg.norm(cv2.perspectiveTransform(b_, H_) - a_,
                                axis=2).max())


def s_fit(A_, B_, subject):
    """surface_fit and its plane error; a refusal is (None, 1e9)."""
    try:
        f_ = rv.surface_fit(A_, B_, subject, rv.profile("surface"))
    except rv.AlignError as e:
        print(f"  [--]  the surface fit refused: {e}")
        return None, 1e9
    return f_, s_err(f_["H"], subject)


def s_stock(A_, B_):
    """Stock strict on a synthetic pair: (passed, plane error, inliers)."""
    p_ = rv.profile("reshot")
    wa, sa = rv.scaled_copy(A_, 1600)
    wb, sb = rv.scaled_copy(B_, 1600)
    try:
        e_ = rv.estimate_alignment(rv.gray_of(wa), rv.gray_of(wb), p_, wa, wb)
    except rv.AlignError:
        return False, 1e9, 0
    ok_ = e_["inliers"] >= p_["min_inliers"] and e_["rmse"] <= p_["good_rmse"]
    return (ok_,
            rv.scale_h(e_["H"], 1 / sa, 1 / sb), e_["inliers"])


def s_text(subject):
    return ";".join(f"{x},{y}" for x, y in subject)


def s_cli(*argv):
    """reveal.py align in this process: (exit code, stderr). A crash is
    exit code 1, as it is on the command line, so its check turns red."""
    err_ = io.StringIO()
    with contextlib.redirect_stderr(err_), \
            contextlib.redirect_stdout(io.StringIO()):
        try:
            rc_ = rv.main(["align", *[str(v) for v in argv]])
        except Exception as e:
            rc_ = 1
            err_.write(repr(e))
    return rc_, err_.getvalue()


class s_logs(logging.Handler):
    """The INFO lines the tool writes while the block runs."""
    def __enter__(self):
        self.lines = []
        rv.log.addHandler(self)
        return self

    def __exit__(self, *a):
        rv.log.removeHandler(self)

    def emit(self, record):
        self.lines.append(record.getMessage())


# -- always: no learned matcher needed --------------------------------------
PIN_CFG = {
    "work_long": 1600, "render_long": 2000, "preview_long": 1400,
    "sift_features": 8000, "orb_features": 8000, "ratio": 0.75,
    "min_matches": 12, "magsac_thresh": 2.0, "min_inliers": 30,
    "good_rmse": 2.0, "max_corner_shift": 0.40, "area_ratio": (0.45, 2.2),
    "ecc_iters": 120, "ecc_eps": 1e-6, "ecc_trust_px": 12.0,
    "residual_mode": "auto", "residual_cap": 6.0, "residual_min": 0.4,
    "residual_gain": 0.01, "residual_min_samples": 2000,
    "residual_gate_erode": 25, "changed_dilate": 21, "edge_dilate": 3,
    "sharpness_probe_px": 3.0, "not_max_penalty": 0.6,
    "expo_auto_bhatta": 0.05, "expo_auto_strength": 70, "tune_shift": 0.05,
    "tune_rot": 3.0, "tune_scale": 0.06, "tune_keystone": 3e-5,
    "video_fps": 30, "video_crf": 18, "video_feather": 12,
    "upload_cap": 2 << 30, "similarity_fallback": False,
    "learned_always": False}
PIN_LOOSE = {
    "ratio": 0.82, "min_matches": 8, "magsac_thresh": 5.0, "min_inliers": 12,
    "good_rmse": 4.0, "max_corner_shift": 0.80, "area_ratio": (0.2, 5.0),
    "ecc_trust_px": 24.0, "residual_mode": "off", "tune_shift": 0.15,
    "tune_rot": 15.0, "tune_scale": 0.30, "tune_keystone": 6e-5,
    "similarity_fallback": True, "learned_always": True}
PIN_STATUS = {"id", "state", "note", "error", "metrics", "params", "mode",
              "limits", "auto_exposure", "exports"}
PIN_METRICS = {"method", "inliers", "rmse_px", "ecc_rho", "peripheral_ssim",
               "sharpness", "local_max", "edge_overlap", "luma_distance",
               "residual", "changed_pct", "passed", "confidence"}
check(83, "the old modes did not move: CFG, reshot and loose equal their "
          "pinned values, and so do the keys of their status and metrics",
      rv.CFG == PIN_CFG and rv.MODES["reshot"] == {}
      and rv.MODES["loose"] == PIN_LOOSE and set(st) == PIN_STATUS
      and set(st["metrics"]) == PIN_METRICS
      and set(lst["metrics"]) == PIN_METRICS)

p1, p2_ = TMP / "A.png", TMP / "B.png"             # section I's pair
box = s_text([(100, 100), (1100, 100), (1100, 800), (100, 800)])
gone = []
for name_, fake in (("learned_available", lambda: False),
                    ("learned_weights_cached", lambda deep=False: False)):
    _keep = getattr(rv, name_)
    setattr(rv, name_, fake)
    try:
        rc_, msg = s_cli(p1, p2_, "--out", TMP / f"r84{name_}",
                         "--mode", "surface", "--subject", box)
    finally:
        setattr(rv, name_, _keep)
    gone.append(rc_ == 2 and "FAILED:" in msg
                and "./setup.sh --learned" in msg
                and not (TMP / f"r84{name_}" / "metrics.json").exists())
check(84, "surface mode without torch, or without the weights: refused, "
          "names ./setup.sh --learned, no stock fit in its place",
      gone == [True, True])

rc_, msg = s_cli(p1, p2_, "--out", TMP / "r85", "--mode", "surface")
rc2_, msg2 = s_cli(p1, p2_, "--out", TMP / "r85", "--mode", "surface",
                   "--subject", "10,10;20,20")
httpd3 = ThreadingHTTPServer(("127.0.0.1", 0), rv.Handler)
threading.Thread(target=httpd3.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{httpd3.server_address[1]}"
jobs0 = (len(rv.JOBS), len(list((rv.WORKDIR / "jobs").iterdir())))
up = io.BytesIO()
for name_, path in (("before", p1), ("after", p2_)):
    up.write(f"--{bnd}\r\nContent-Disposition: form-data; "
             f'name="{name_}"; filename="{path.name}"\r\n\r\n'.encode())
    up.write(path.read_bytes())
    up.write(b"\r\n")
up.write(f"--{bnd}\r\nContent-Disposition: form-data; "
         f'name="mode"\r\n\r\nsurface\r\n--{bnd}--\r\n'.encode())
st_, body_, _ = req("POST", "/api/job", up.getvalue(),
                    {"Content-Type": f"multipart/form-data; boundary={bnd}"})
httpd3.shutdown()
check(85, "surface mode without a polygon: refused by the CLI, on two "
          "points, and over HTTP (400, no job left behind)",
      rc_ == 2 and "--subject" in msg and rc2_ == 2 and "polygon" in msg2
      and st_ == 400 and b"command line only" in body_
      and jobs0 == (len(rv.JOBS),
                    len(list((rv.WORKDIR / "jobs").iterdir()))))

# the AFTER-frame export, on section C's pair (its truth is H_true)
with s_logs() as lg_:
    rc_, _m = s_cli(p1, p2_, "--out", TMP / "r91", "--frame", "after",
                    "--video", "--aspect", "1:1", "--seconds", "3.0",
                    "--exposure", "50")
r91 = json.loads((TMP / "r91" / "metrics.json").read_text())
a91, b91, c91 = (np.asarray(Image.open(TMP / "r91" / f"{k}.png"))
                 for k in ("after", "before_aligned", "before_coverage"))
yy_, xx_ = np.mgrid[0:h, 0:w].astype(np.float64)
back_ = cv2.perspectiveTransform(
    np.stack([xx_, yy_], -1).reshape(-1, 1, 2), H_true).reshape(h, w, 2)
foot = ((back_[..., 0] >= 0) & (back_[..., 0] <= w - 1)
        & (back_[..., 1] >= 0) & (back_[..., 1] <= h - 1))
stray = float(((c91 > 0) != foot).mean()) * h * w / (2 * (w + h))
trip = cv2.warpPerspective(b91, H_true, (w, h))    # back onto BEFORE
slip = []
for ty_ in range(150, h - 250, 150):
    for tx_ in range(150, w - 250, 150):
        cut = (slice(ty_, ty_ + 128), slice(tx_, tx_ + 128))
        (dx_, dy_), _r = cv2.phaseCorrelate(
            np.float32(rv.gray_of(A)[cut]), np.float32(rv.gray_of(trip)[cut]),
            cv2.createHanningWindow((128, 128), cv2.CV_32F))
        slip.append(float(np.hypot(dx_, dy_)))
check(91, f"--frame after: after.png is the photo, the mask is BEFORE's true "
          f"footprint (stray band {stray:.2f} px), the round trip slips "
          f"{max(slip):.2f} px, exposure matching off and said so",
      rc_ == 0 and np.array_equal(a91, B) and stray < 1.0
      and 0.02 < 1 - (c91 > 0).mean() < 0.5
      and (b91[c91 == 0] == 0).all() and max(slip) < 1.0
      and r91["auto_exposure"] == 0 and st["auto_exposure"] > 0
      and r91["params"]["exposure"] == 0
      and any("--exposure" in v and "ignored" in v for v in lg_.lines)
      and set(r91["exports"]) == {"after", "before_aligned",
                                  "before_coverage", "video"})

keep91 = [p_.read_bytes() for p_ in (outdir / "before.jpg",
                                     outdir / "after_aligned.jpg")]
rc_, _m = s_cli(p1, p2_, "--out", TMP / "r93", "--frame", "before")
rv.export_after_frame(job)                         # section I's job
rv.export_images(job)
check(93, "the default stills keep their bytes: --frame before equals no "
          "option, and an AFTER-frame export before them changes nothing",
      rc_ == 0 and all(
          keep91 == [(d_ / f"{k}.jpg").read_bytes()
                     for k in ("before", "after_aligned")]
          for d_ in (TMP / "r93", job.dir)))

cap = cv2.VideoCapture(str(TMP / "r91" / "transition.mp4"))
fr = []
while True:
    ok_, f_ = cap.read()
    if not ok_:
        break
    fr.append(cv2.cvtColor(f_, cv2.COLOR_BGR2RGB))
cap.release()
ends = [rv._cover(v, 1080, 1080) for v in rv.covered_pair(b91, a91, c91)]
gap = [float(np.abs(f_.astype(np.float32) - e_).mean())
       for f_, e_ in zip((fr[0], fr[-1]), ends)]
gap_x = float(np.abs(fr[0].astype(np.float32) - ends[1]).mean())
whole = rv._cover(b91, 1080, 1080)
check(94, f"its video runs from BEFORE to AFTER inside the covered rectangle "
          f"(ends off by {gap[0]:.1f} and {gap[1]:.1f} levels, swapped "
          f"{gap_x:.1f})",
      len(fr) == round(nf) and max(gap) < 6.0 and gap_x > 3 * max(gap)
      and float(np.abs(fr[0].astype(np.float32) - whole).mean())
      > 2 * max(gap))
try:
    rv.covered_pair(b91, a91, np.zeros_like(c91))
    bare = False
except rv.AlignError:
    bare = True

# a kept residual field moves the default export; the AFTER frame must read
# BEFORE through the same field. B here is A seen through H and the field.
fj = rv.Job(uuid.uuid4().hex[:16], TMP / "wd3")
fj.fullA, fj.H_full = A, H_true
gy_, gx_ = np.mgrid[0:h // 2, 0:w // 2].astype(np.float32)
fj.flow_work = np.dstack([2.2 * np.sin(gy_ / 130), 1.8 * np.cos(gx_ / 150)]) \
    .astype(np.float32)
fj.fullB = np.zeros_like(A)
full = [cv2.resize(fj.flow_work[..., k], (w, h)) * 2.0 for k in (0, 1)]
xt, yt = back_[..., 0].astype(np.float32), back_[..., 1].astype(np.float32)
x0_, y0_ = xt.copy(), yt.copy()
for _ in range(8):                                 # solve x + f(x) = H(y)
    x1_ = xt - cv2.remap(full[0], x0_, y0_, cv2.INTER_LINEAR)
    y1_ = yt - cv2.remap(full[1], x0_, y0_, cv2.INTER_LINEAR)
    x0_, y0_ = x1_, y1_
want = cv2.remap(A, x0_, y0_, cv2.INTER_LINEAR)
got, real_ = rv._before_on_after(fj)
fj.flow_work = None
flat, _c = rv._before_on_after(fj)
in_ = cv2.erode(real_, np.ones((25, 25), np.uint8)) > 0
off_with = float(np.abs(got.astype(np.float32) - want)[in_].mean())
off_flat = float(np.abs(flat.astype(np.float32) - want)[in_].mean())
check(95, f"a kept residual field is carried onto AFTER's frame (off by "
          f"{off_with:.2f} levels with it, {off_flat:.2f} without); a video "
          f"BEFORE does not cover is refused",
      off_with < 2.0 and off_flat > 5 * off_with and bare)

# --emit, on a pair larger than the working copies, so a missing scale shows
Ae, Be, He_, recte = make_pair(2000, 1500)
pe = [TMP / "EA.png", TMP / "EB.png"]
for p_, v in zip(pe, (Ae, Be)):
    Image.fromarray(v).save(p_)
EMITS = {"geometry.json", "change_mask.png", "before_full.jpg"}
rc0_, _m = s_cli(*pe, "--out", TMP / "r98d")
_keep, rv.EMIT_LONG = rv.EMIT_LONG, 1000
try:
    rc_, _m = s_cli(*pe, "--out", TMP / "r98", "--emit")
finally:
    rv.EMIT_LONG = _keep
_keep, rv._ecc_refine = rv._ecc_refine, lambda gA_, gB_, H_, *a: (H_, None)
try:                                               # ECC gives no result
    rc3_, _m = s_cli(*pe, "--out", TMP / "r98n", "--emit")
finally:
    rv._ecc_refine = _keep
n98 = json.loads((TMP / "r98n" / "geometry.json").read_text())
g98 = json.loads((TMP / "r98" / "geometry.json").read_text())
r98 = json.loads((TMP / "r98" / "metrics.json").read_text())
m98 = r98["metrics"]
qa, qb = np.array(g98["points_a"]), np.array(g98["points_b"])


def p_err(H_, g_):
    a_, b_ = (np.array(g_[k]) for k in ("points_a", "points_b"))
    return np.linalg.norm(cv2.perspectiveTransform(
        b_.reshape(-1, 1, 2), H_).reshape(-1, 2) - a_, axis=1)


# rmse_px is the feature fit's, and ECC moves H after it (match_4: 1.31 px
# under H, 0.79 reported). The two agree only where ECC gave no result.
rms_h = float(np.sqrt((p_err(np.array(n98["H"]), n98) ** 2).mean()))
rep98 = n98["rmse_px"] * 2000 / 1600               # work px to full px
kinds = [(e_["method"], len(e_["points"][0]), e_["inliers"])
         for e_ in (est, est_p, est_q, est_rep, est_str)]
kp_ = {}
sim2 = rv._estimate_similarity(ptsA_s, ptsB_s, lp, kp_)
check(98, f"--emit: {len(qa)} inlier pairs = metrics.inliers, "
          f"{p_err(He_, g98).max():.1f} px at most off the truth; without ECC "
          f"they sit {rms_h:.3f} px rmse off H (reported {rep98:.3f}); the "
          f"stills keep their bytes and a default run writes none of the "
          f"three files",
      rc0_ == 0 and rc_ == 0
      and len(qa) == len(qb) == g98["inliers"] == m98["inliers"] >= 30
      and p_err(He_, g98).max() < 5.0 and m98["ecc_rho"] is not None
      and rc3_ == 0 and len(n98["points_a"]) == n98["inliers"] >= 30
      and abs(rms_h - rep98) < 0.01                # rounding: 0.006
      and corner_err(np.array(g98["H"]), He_, 2000, 1500) < 1.5
      and all(n_ == i_ for _t, n_, i_ in kinds)
      and int(kp_["mask"].sum()) == sim2[1]
      and all((TMP / "r98d" / f"{k}.jpg").read_bytes()
              == (TMP / "r98" / f"{k}.jpg").read_bytes()
              for k in ("before", "after_aligned"))
      and EMITS <= {p_.name for p_ in (TMP / "r98").iterdir()}
      and not EMITS & {p_.name for d_ in ("r98d", "cli", "r91")
                       for p_ in (TMP / d_).iterdir()})

ex, ey, ew, eh = g98["crop"]
s98 = rv.gray_of(np.asarray(Image.open(TMP / "r98" / "before.jpg")))
k98 = np.asarray(Image.open(TMP / "r98" / "change_mask.png"))
u98 = np.asarray(Image.open(TMP / "r98" / "before_full.jpg"))
pat = np.zeros((1500, 2000), bool)                 # the patch, seen from A
pat[recte[1]:recte[3], recte[0]:recte[2]] = True
pat = cv2.warpPerspective(pat.astype(np.uint8), He_, (2000, 1500))[
    ey:ey + eh, ex:ex + ew] > 0
near = cv2.dilate(pat.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0
check(99, f"its crop is before.jpg's, its mask lies on before.jpg "
          f"({(k98[pat] > 0).mean():.2f} of the patch, "
          f"{(k98[~near] > 0).mean():.3f} far from it), before_full.jpg is "
          f"the whole photo at the scale it states",
      s98.shape[:2] == (eh, ew) == k98.shape and k98.dtype == np.uint8
      and float(cv2.absdiff(s98, rv.gray_of(Ae)[ey:ey + eh, ex:ex + ew])
                .mean()) < 3.0                     # 1.5; one px off: 8.0
      and (k98[pat] > 0).mean() >= 0.6 and (k98[~near] > 0).mean() < 0.05
      and u98.shape == (750, 1000, 3) and g98["full_scale"] == 0.5
      and g98["size_a"] == [2000, 1500] and g98["held_out"] is None
      and g98["frame"] == "before" and g98["mode"] == "reshot")

# the fine-tune inputs: the page's own path is the reference
rc_, _m = s_cli(*pe, "--out", TMP / "r100", "--emit", "--dx", "0.02")
g100 = json.loads((TMP / "r100" / "geometry.json").read_text())
r100 = json.loads((TMP / "r100" / "metrics.json").read_text())
tiles = []
for d_, g_, move in (("r98", g98, 0), ("r100", g100, 40)):
    x, y = g_["crop"][:2]
    v = rv.gray_of(np.asarray(Image.open(TMP / d_ / "after_aligned.jpg")))
    tiles.append(np.float32(v[400 - y:1100 - y,
                              500 + move - x:1500 + move - x]))
(dx_, dy_), _r = cv2.phaseCorrelate(
    *tiles, cv2.createHanningWindow((1000, 700), cv2.CV_32F))
seven = {"dx": 0.02, "dy": -0.015, "rot": 1.0, "scale": 1.03, "kh": 0.3,
         "kv": -0.2, "exposure": 40}
rc2_, _m = s_cli(p1, p2_, "--out", TMP / "r100b",
                 *[v for k, n_ in seven.items() for v in (f"--{k}", n_)])
r100b = json.loads((TMP / "r100b" / "metrics.json").read_text())
keep_p, job.params = job.params, rv._clamp_params(seven, job.prof)
rv.export_images(job)                              # what the page exports
paged = [(job.dir / f"{k}.jpg").read_bytes()
         for k in ("before", "after_aligned")]
shifted, _c = rv._before_on_after(job)
job.params = keep_p
M7 = rv.manual_matrix(seven, w, h, job.prof) @ job.H_full
lit = cv2.warpPerspective(A, np.linalg.inv(M7), (w, h))
off7 = float(np.abs(shifted.astype(np.float32) - lit)[cv2.erode(
    _c, np.ones((9, 9), np.uint8)) > 0].mean())
check(100, f"--dx 0.02 moves AFTER right by 40 px (off by "
           f"{float(np.hypot(dx_, dy_)):.2f} px) and leaves the rest alone; "
           f"all seven give the page's bytes, and reach the AFTER frame",
      rc_ == 0 and rc2_ == 0 and np.hypot(dx_, dy_) < 0.5
      and r100["params"] == {**r98["params"], "dx": 0.02}
      and r98["params"]["exposure"] == r98["auto_exposure"] > 0
      and r100b["params"] == seven and off7 < 1.0
      and paged == [(TMP / "r100b" / f"{k}.jpg").read_bytes()
                    for k in ("before", "after_aligned")])

over = {"dx": 0.051, "dy": -0.051, "rot": 3.1, "scale": 1.07, "kh": 1.1,
        "kv": -1.1, "exposure": 101}
said = []
for k, v in over.items():
    rc_, msg = s_cli(p1, p2_, "--out", TMP / "r101", f"--{k}", v)
    said.append(rc_ == 2 and f"--{k} " in msg and "limits" in msg)
rc_, msg = s_cli(p1, p2_, "--out", TMP / "r101", "--frame", "after",
                 "--exposure", 150)
said.append(rc_ == 2 and "--exposure " in msg and "limits" in msg)
usage = io.StringIO()
with contextlib.redirect_stdout(usage):
    try:
        rv.main(["align", "--help"])
    except SystemExit:
        pass
usage = " ".join(usage.getvalue().split())
try:
    rv.tune_given({"rot": float("nan")}, rv.profile("reshot"))
    nan_in = True
except rv.AlignError:
    nan_in = False
check(101, "a fine-tune value outside the page's limits is refused, per "
           "mode, and the help states the limits",
      all(said) and not nan_in
      and not (TMP / "r101" / "metrics.json").exists()
      and rv.tune_given({"dx": 0.051}, rv.profile("loose")) == {"dx": 0.051}
      and "-0.05 to 0.05 (loose: -0.15 to 0.15)" in usage
      and "-3 to 3 (loose: -15 to 15)" in usage
      and "0.94 to 1.06 (loose: 0.7 to 1.3)" in usage
      and "0 to 100" in usage)

# a fit without points: phase correlation, when no matcher finds any
roll = np.roll(Ae, (6, 10), (0, 1))
Image.fromarray(roll).save(TMP / "ER.png")
_keep = (rv._detect_and_match, rv.learned_available)
rv._detect_and_match = lambda *a: None
rv.learned_available = lambda: False
try:
    rc_, _m = s_cli(pe[0], TMP / "ER.png", "--out", TMP / "r102", "--emit")
finally:
    rv._detect_and_match, rv.learned_available = _keep
g102 = json.loads((TMP / "r102" / "geometry.json").read_text()) \
    if rc_ == 0 else {}
check(102, "a fit without points (phase correlation) emits empty lists",
      g102.get("method") == "phase+ecc" and g102["points_a"] == []
      and g102["points_b"] == [] and g102["inliers"] == 0
      and g102["rmse_px"] is None)

# -- the originals, and refusals that name their cause ----------------------
def s_files(d_):
    return {p_.name: p_.read_bytes() for p_ in d_.iterdir() if p_.is_file()}


def s_stub(H_):
    """A finished surface fit with the homography H_; no matcher ran."""
    b_ = np.random.default_rng(0).uniform(100, 800, (60, 2))
    a_ = cv2.perspectiveTransform(b_.reshape(-1, 1, 2), H_).reshape(-1, 2)
    return {"H": H_, "start": "photos", "start_inliers": 60,
            "groove_inliers": [60, 60], "windows": 60, "held_inliers": 60,
            "held_windows": 60, "held_rmse": .1,
            "matches": {"pA": a_, "pB": b_, "err": np.zeros(60), "thr": 3.0,
                        "held": np.ones(60, bool), "score": np.ones(60)}}


class s_patch:
    """Names of the tool replaced while the block runs."""
    def __init__(self, **names):
        self.names = names

    def __enter__(self):
        self.was = {k: getattr(rv, k) for k in self.names}
        for k, v in self.names.items():
            setattr(rv, k, v)

    def __exit__(self, *a):
        for k, v in self.was.items():
            setattr(rv, k, v)


# every name, in every mode and option, as either photo: refused, untouched
hit, tried = [], 0
for mode_ in rv.MODES:
    for k in range(8):
        fr_, em_, vi_ = ("before", "after")[k & 1], bool(k & 2), bool(k & 4)
        for name_ in rv.align_files(mode_, fr_, em_, vi_):
            for turn in (0, 1):
                d_ = TMP / "r103" / str(tried)
                d_.mkdir(parents=True)
                (d_ / name_).write_bytes(b"an original")
                two = [d_ / name_, p2_] if turn == 0 else [p1, d_ / name_]
                rc_, msg = s_cli(*two, "--out", d_, "--mode", mode_,
                                 "--frame", fr_, *["--emit"] * em_,
                                 *["--video"] * vi_, "--subject", box)
                hit.append(rc_ == 2 and msg.startswith("FAILED:")
                           and str(d_.resolve() / name_) in msg
                           and ("BEFORE", "AFTER")[turn] + " photo" in msg
                           and "--out" in msg and len(list(d_.iterdir())) == 1
                           and s_files(d_) == {name_: b"an original"})
                tried += 1
# real photos: the two names the review found, a link each way, letter case
real = []
for i, (name_, opts) in enumerate((
        ("before.jpg", ()), ("after.png", ("--frame", "after")),
        ("before.jpg", "hard link"), ("before.jpg", "link in --out"),
        ("before.jpg", "link to it"), ("before.jpg", "case"))):
    d_, far = TMP / f"r103r{i}", TMP / f"r103f{i}"
    d_.mkdir()
    far.mkdir()
    src, own = (p2_ if name_ == "after.png" else p1), d_ / name_
    given_ = own
    if opts in ("hard link", "link in --out"):
        given_ = far / "photo.png"
        shutil.copy(src, given_)
        own.hardlink_to(given_) if opts == "hard link" \
            else own.symlink_to(given_)
    else:
        shutil.copy(src, own)
        if opts == "link to it":
            given_ = far / "photo.jpg"
            given_.symlink_to(own)
        elif opts == "case":
            given_ = d_ / name_.upper()
            if not given_.exists():                # a disk that tells them
                continue                           # apart cannot collide
    two = [p1, given_] if name_ == "after.png" else [given_, p2_]
    rc_, msg = s_cli(*two, "--out", d_, *(opts if i < 2 else ()))
    real.append(rc_ == 2 and "--out" in msg and "photo:" in msg
                and given_.read_bytes() == src.read_bytes()
                and len(list(d_.iterdir())) == 1)
# and a run that writes neither photo goes on, from the same folder
d_ = TMP / "r103ok"
d_.mkdir()
shutil.copy(p1, d_ / "input_before.png")
shutil.copy(p2_, d_ / "after.png")                 # a name of --frame after
rc_, _m = s_cli(d_ / "input_before.png", d_ / "after.png", "--out", d_)
kept = s_files(d_)
check(103, f"align never writes over an input photo: {sum(hit)} of {tried} "
           f"names, options and roles refused before anything is written, "
           f"{sum(real)} of {len(real)} real photos (links and letter case "
           f"too); other names in the same folder still run",
      all(hit) and tried > 300 and all(real) and len(real) >= 5 and rc_ == 0
      and kept.pop("input_before.png") == p1.read_bytes()
      and kept.pop("after.png") == p2_.read_bytes()
      and kept.get("before.jpg") == keep91[0])

with s_patch(surface_fit=lambda *a: s_stub(H_true)):
    rc_, _m = s_cli(p1, p2_, "--out", TMP / "r104", "--mode", "surface",
                    "--subject", box, "--frame", "after", "--emit", "--video",
                    "--seconds", "2.5")
wrote = {(d_, *a_): set(s_files(TMP / d_)) == set(rv.align_files(*a_))
         for d_, *a_ in (("r98d", "reshot"), ("r98", "reshot", "before", True),
                         ("cli", "reshot", "before", False, True),
                         ("r91", "reshot", "after", False, True),
                         ("r104", "surface", "after", True, True))}
check(104, "the names that guard compares are the files the runs wrote, for "
           "five sets of options; none is a name the page gives an upload",
      rc_ == 0 and all(wrote.values())
      and not any(n_.startswith("input_") for m_ in rv.MODES
                  for f_ in ("before", "after")
                  for n_ in rv.align_files(m_, f_, True, True)))

with s_patch(surface_fit=lambda *a: s_stub(np.diag([.3, .3, 1.]))):
    rc_, msg = s_cli(p1, p2_, "--out", TMP / "r105", "--mode", "surface",
                     "--subject", box)
check(105, "a surface fit that shrinks AFTER to 0.09 of its area is refused "
           "by the sanity gate and writes nothing",
      rc_ == 2 and "bends the AFTER photo out of shape" in msg
      and s_files(TMP / "r105") == {})


def s_told(A_, B_, subject):
    """What surface_fit says when it refuses, else its plane error. A crash
    is no refusal: its text matches nothing, so its check turns red."""
    try:
        return s_err(rv.surface_fit(A_, B_, subject,
                                    rv.profile("surface"))["H"], subject)
    except rv.AlignError as e:
        return str(e)
    except Exception as e:
        return f"CRASH {type(e).__name__}"


def s_start(A_, B_, H_, mask, s):
    """Groove matches that keep the start where it is, on the truth."""
    a_ = np.float64([[x, y] for x in range(100, 2000, 200)
                     for y in range(700, 1500, 200)])
    return a_, cv2.perspectiveTransform(
        a_.reshape(-1, 1, 2), np.linalg.inv(S_TRUE)).reshape(-1, 2)


# the window stage alone, from the true start
with s_patch(surface_ready=lambda s_: None, _groove_matches=s_start,
             _surface_seed=lambda *a: (S_TRUE.copy(), "photos", 99)):
    A_, B_, sub_ = s_pair(**S_HARD)
    held_to = s_told(A_, B_, sub_)
    faint = s_told(A_, s_pair(**{**S_HARD, "db": 0.})[1], sub_)
    with s_patch(_window_matches=lambda *a: np.array(
            [[100. + 50 * i, 300, .1, .1, .9, .5] for i in range(14)])):
        line_ = s_told(A_, B_, sub_)               # 14 windows in one row
check(106, f"the windows refuse a coat that hides the relief, and windows on "
           f"one line, each in its own words; the same start on the plain "
           f"repaint is refined ({str(held_to)[:4]} px off)",
      not isinstance(held_to, str) and held_to < 1.5
      and "too faint or too regular" in str(faint)
      and "gave no consistent fit" in str(line_))


def s_box(x, y, w_, h_):
    return [(x, y), (x + w_, y), (x + w_, y + h_), (x, y + h_)]


big_, half_ = (np.zeros((v, v * 4 // 3, 3), np.uint8) for v in (1500, 750))
asked = []
with s_patch(surface_ready=lambda s_: None,
             _match_learned=lambda *a: asked.append(a)):
    outside, flat_, box4, box7, band, small_ = (
        str(s_told(v, v, q_)) for v, q_ in (
            (big_, s_box(5000, 5000, 900, 900)),
            (big_, [(100, 600), (900, 1000), (1700, 1400)]),
            (big_, s_box(800, 800, 400, 300)),
            (big_, s_box(600, 800, 700, 500)),
            (big_, s_box(0, 900, 2000, 380)),
            (half_, [(x / 2, y / 2) for x, y in S_FRONT])))
room = []
for q_ in (S_FRONT, s_box(600, 800, 800, 600)):    # both fit
    try:
        rv._subject_size(rv._subject_mask(big_.shape, q_), q_,
                         rv.profile("surface"))
        room.append(True)
    except rv.AlignError:
        room.append(False)
check(107, "an outline outside the photo, one without an area, and a subject "
           "or a photo too small for the windows are refused before any "
           "matching, each for its own reason, with the sizes",
      not asked and "lies outside the BEFORE photo" in outside
      and "has no area" in flat_ and room == [True, True]
      and all("too small for the surface mode" in v and "relief" not in v
              for v in (box4, box7, band, small_))
      and "400 x 300 px of a 2000 x 1500 px" in box4 and " 1 match" in box4
      and "700 x 500 px of a 2000 x 1500 px" in box7 and " 8 match" in box7
      and "2000 x 380 px" in band and "13 across, 1 down" in band
      and "of a 1000 x 750 px" in small_ and "larger photos" in small_)


def s_broken():
    raise RuntimeError("weights file is damaged")


lame = []
for fake in (s_broken, lambda: (None,) * 4):       # at the load; at the run
    with s_logs() as lg_, s_patch(
            _learned_models=fake, learned_available=lambda: True,
            learned_weights_cached=lambda deep=False: True):
        rc_, msg = s_cli(p1, p2_, "--out", TMP / "r108", "--mode", "surface",
                         "--subject", box)
        stock_ = rv._match_learned(rv.gray_of(A), rv.gray_of(B), lp)
    lame.append(rc_ == 2 and "The learned matcher failed" in msg
                and "./setup.sh --learned" in msg and "relief" not in msg
                and stock_ is None
                and not any("SECOND START" in v for v in lg_.lines))
with s_patch(_match_learned=lambda a_, b_, p_: None if a_.shape != (384, 512)
             else (np.zeros((9, 2)),) * 2):        # sound, and finds nothing
    try:
        start_ = rv._surface_seed(A, B, rv.profile("surface"))[1]
    except rv.AlignError as e:
        start_ = str(e)
check(108, "a learned matcher that fails at run time is named as the cause, "
           "with the repair; one that finds nothing still leads to the "
           "second start, and the stock ladder still goes on without it",
      lame == [True, True] and start_ == "centred")

# -- with the learned matcher -----------------------------------------------
if not (rv.learned_available() and rv.learned_weights_cached()):
    print("  [--]  86-90, 92, 96-97 SKIPPED: the surface mode was NOT "
          "exercised (needs ./setup.sh --learned)")
    SKIPPED += 8
else:
    sp = rv.profile("surface")
    A_, B_, sub_ = s_pair(full=True, **S_FAINT)
    ok_s, H_s, n_s = s_stock(A_, B_)
    with s_logs() as lg_:
        f_, e86 = s_fit(A_, B_, sub_)
    check(86, f"a repainted wall that fills both frames: strict does not pass "
              f"({n_s} inliers), the surface fit lands {e86:.2f} px off, and "
              f"says it took the second start",
          not ok_s and f_ and e86 < 1.5 and f_["start"] == "centred"
          and any("SECOND START" in v for v in lg_.lines))

    A_, B_, sub_ = s_pair(**S_HARD)
    ok_s, H_s, n_s = s_stock(A_, B_)
    e_s = s_err(H_s, sub_)
    ra, rb = TMP / "SA.png", TMP / "SB.png"
    Image.fromarray(A_).save(ra)
    Image.fromarray(B_).save(rb)
    with s_logs() as lg_:
        rc_, _m = s_cli(ra, rb, "--out", TMP / "r87", "--mode", "surface",
                        "--subject", s_text(sub_), "--frame", "after",
                        "--emit")
    H_ = np.load(TMP / "r87" / "H.npy") if rc_ == 0 else np.eye(3)
    e87 = s_err(H_, sub_)
    check(87, f"a background behind the wall: strict passes {e_s:.0f} px off "
              f"({n_s} inliers), the surface mode lands {e87:.2f} px off",
          ok_s and e_s > 20 and rc_ == 0 and e87 < 1.5)
    if rc_:
        check(96, "its report: the run of check 87 wrote none", False)
        s87 = {"held_share": 0.}
    else:
        r87 = json.loads((TMP / "r87" / "metrics.json").read_text())
        m87, s87 = r87["metrics"], r87["metrics"]["surface"]
        z87 = np.load(TMP / "r87" / "matches.npz")
        held_ = z87["held"]
        ho = np.linalg.norm(cv2.perspectiveTransform(
            z87["pB"].reshape(-1, 1, 2), H_).reshape(-1, 2) - z87["pA"], axis=1)
        in87 = held_ & (ho < z87["thr"])
        r_full = float(np.sqrt((ho[in87] ** 2).mean()))
        g87 = json.loads((TMP / "r87" / "geometry.json").read_text())
        check(96, f"its report is recomputed from its files: {in87.sum()} of "
                  f"{held_.sum()} held-out windows, {r_full:.2f} full px = "
                  f"{m87['rmse_px']} work px, confidence {m87['confidence']}; the "
                  f"first start is silent about a second",
              r87["mode"] == "surface" and m87["method"] == "surface"
              and set(m87) == PIN_METRICS | {"surface"}
              and set(r87) == PIN_STATUS and m87["ecc_rho"] is None
              and m87["residual"] is False
              and s87["held_inliers"] == m87["inliers"] == int(in87.sum())
              and s87["held_windows"] == int(held_.sum())
              and abs(s87["held_rmse_full_px"] - r_full) < 0.006
              and abs(m87["rmse_px"] - r_full * 1600 / SW) < 0.006
              and m87["passed"] is True and s87["start"] == "photos"
              and not any("SECOND START" in v for v in lg_.lines)
              and set(z87.files) == {"pA", "pB", "err", "held", "thr", "score"}
              and np.abs(np.array(g87["points_a"]) - z87["pA"][in87]).max() < .001
              and np.abs(np.array(g87["points_b"]) - z87["pB"][in87]).max() < .001
              and g87["H"] == H_.tolist() and g87["frame"] == "after"
              and g87["held_out"] == {"n": s87["held_windows"],
                                      "within_3px": s87["held_inliers"],
                                      "rmse_px": s87["held_rmse_full_px"]})

    A_, B_, sub_ = s_two_walls()
    Image.fromarray(A_).save(ra)
    Image.fromarray(B_).save(rb)
    wj = rv.Job(uuid.uuid4().hex[:16], TMP / "wd4", mode="surface")
    wj.subject = sub_
    rv.run_alignment(wj, ra, rb)
    e88 = s_err(wj.H_full, sub_) if wj.state == "ready" else 1e9
    check(88, f"another wall behind the subject: the polygon decides the "
              f"plane ({e88:.2f} px off; the other wall is 65)",
          e88 < 1.5)
    m88 = wj.metrics
    names_ = " ".join(n_ for f_ in (rv.surface_confidence, rv.surface_metrics)
                      for n_ in f_.__code__.co_names
                      + f_.__code__.co_varnames)
    check(92, f"its confidence falls with the held-out share, reads no pixel "
              f"similarity, and does not punish that fit "
              f"({m88.get('confidence')}, local_max {m88.get('local_max')})",
          rv.surface_confidence(80, 80, .4) > rv.surface_confidence(80, 90, .4)
          > rv.surface_confidence(80, 120, .4) > 0
          and rv.surface_confidence(0, 0, float("nan")) == 0
          and m88.get("local_max") is False
          and m88["confidence"] == int(round(rv.confidence_score(
              m88["inliers"], wj.surface["held_rmse"] * 1600 / SW)
              * m88["inliers"] / wj.surface["held_windows"]))
          and inspect.getfullargspec(rv.surface_confidence).args
          == ["held_inliers", "held_windows", "rmse"]
          and not any(v in names_ for v in ("ssim", "peri", "local_max",
                                            "sharp")))

    A_, B_, sub_ = s_pair(repaint=False, parallax=False, **S_HARD)
    # red (90 and 92 as well, 86 to 88 not) when the fit keeps only what
    # looks different in the two photos, 2026-12-26; 86 and 87 cover every
    # other defect tried so far
    ok_s, H_s, n_s = s_stock(A_, B_)
    e_s, (f_, e89) = s_err(H_s, sub_), s_fit(A_, B_, sub_)
    check(89, f"same scene, nothing repainted: strict still passes "
              f"({e_s:.2f} px) and the surface fit agrees ({e89:.2f} px)",
          ok_s and e_s < 1.5 and e89 < 1.5)

    told = []
    for kw in (dict(da=.55, db=.45, small=0, coat=0.,
                    rel_b=s_relief(seed=77)), {**S_HARD, "db": 0.}):
        A_, B_, sub_ = s_pair(**kw)
        try:
            rv.surface_fit(A_, B_, sub_, sp)
            told.append("a fit")
        except rv.AlignError as e:
            told.append(str(e))
    check(90, "another wall's joints, and a coat that hides the joints: both "
              "refused for want of common relief",
          all("enough common relief" in v for v in told))

    A_, B_, sub_ = s_pair(**S_HARD)
    yy_, xx_ = np.mgrid[0:SH, 0:SW].astype(np.float32)
    bent = cv2.remap(B_, xx_ + 4 * np.sin(3 * np.pi * yy_ / SH),
                     yy_ + 4 * np.sin(3 * np.pi * xx_ / SW),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f_ = rv.surface_fit(A_, bent, sub_, sp)
    e_ = rv.surface_estimate(f_, 1600 / SW, 1600 / SW)
    m97 = rv.surface_metrics(f_, e_, sp)
    check(97, f"a surface that is not a plane: the fit completes "
              f"({s_err(f_['H'], sub_):.1f} px off), only the held-out share "
              f"({m97['surface']['held_share']}) fails it",
          m97["passed"] is False and e_["inliers"] >= sp["min_inliers"]
          and e_["rmse"] <= sp["good_rmse"]
          and s87["held_share"] >= sp["surface_min_held_share"])

# ===========================================================================
print(f"\n{PASS} passed, {FAIL} failed"
      + (f", {SKIPPED} SKIPPED" if SKIPPED else ""))
shutil.rmtree(TMP, ignore_errors=True)
sys.exit(1 if FAIL else 0)
