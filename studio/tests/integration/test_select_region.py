"""select_region.py and jobs/marks_space.py against the tools they copy arithmetic from, in the main venv (2026-12-27):
the canvas and the cover of transitions.py, the fold test of loop_pin.py on the fields of loop_seq.py, and a real
registration by loop_seq.py prep. The marks are only as right as these four agree."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.marks_space import common_canvas, cover, still_on

from ..conftest import REPO

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "scripts/research/select_region.py"
RUNS = REPO / "benchmarks" / "runs"

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


def main_py(code: str, *args: str, stdin: str = "") -> Any:
    p = subprocess.run(
        [str(MAIN_PY), "-c", code, *args], cwd=REPO, input=stdin, capture_output=True, text=True, timeout=180
    )
    assert p.returncode == 0, p.stderr[-2000:]
    return json.loads(p.stdout)


SIZES = [
    ((3893, 2775), (2560, 1920)),
    ((730, 800), (964, 1280)),
    ((4032, 3024), (3024, 4032)),
    ((1960, 2450), (1961, 2447)),
    ((641, 479), (333, 1001)),
]
COVERS = """import json, sys
import numpy as np
import transitions as T
out = []
for a, b in json.load(sys.stdin):
    for long in (0, 480, 1920):
        for policy in ("finish", "common"):
            A, B = (np.zeros((h, w, 3), np.uint8) for w, h in (a, b))
            W, H = T.common_canvas(A, B, long, policy)
            row = {"canvas": [W, H], "at": []}
            for im in (A, B):
                h, w = im.shape[:2]
                y, x = int(h * .52), int(w * .47)
                r = max(3, round(8 * max(h, w) / max(H, W)))
                im[y - r:y + r + 1, x - r:x + r + 1] = 255
                ys, xs = np.nonzero(T.cover(im, W, H)[..., 0] > 127)
                size = [int(v) for v in T.cover(im, W, H).shape[1::-1]]
                row["at"].append([[x, y], [float(xs.mean()), float(ys.mean())], size])
            out.append(row)
print(json.dumps(out))"""


def test_the_canvas_and_the_cover_are_transitions_own() -> None:
    """A square drawn on a photo lands where Cover says, for five pairs of sizes, three lengths and both canvas modes.
    Mutation: `//` for the offset replaced by a true half, round() by int(), or max_long applied before the ratio."""
    got = main_py(COVERS, stdin=json.dumps(SIZES))
    i = 0
    for a, b in SIZES:
        for long in (0, 480, 1920):
            for policy in ("finish", "common"):
                row = got[i]
                i += 1
                canvas = common_canvas(a, b, long, policy)
                assert [*canvas] == row["canvas"], (a, b, long, policy)
                for photo, (p, at, size) in zip((a, b), row["at"], strict=True):
                    assert [*canvas] == size
                    assert cover(photo, canvas).to_canvas(p) == pytest.approx(at, abs=0.6), (a, b, long, policy)


def recorded(pair: str, photos: list[Path], tmp_path: Path) -> list[tuple[list[int], int, str]]:
    """(canvas, max_long, policy) of the renders on disk of a fixture pair's jobs, each kind once. A machine without a
    render at 480 or at 1920 px makes one of three frames here, so the test never rests on what a drive left behind."""
    files = list(RUNS.glob(f"*/studio/pair_{pair}_*/**/report.json"))
    held = {(read_json(f) or {}).get("spec", {}).get("max_long_edge") for f in files}
    for long in {480, 1920} - held:
        out = tmp_path / str(long)
        argv = [str(MAIN_PY), "transitions.py", "pair", *map(str, photos), "--out", str(out), "--max-long", str(long)]
        subprocess.run([*argv, "--seconds", "0.1"], cwd=REPO, capture_output=True, timeout=180, check=True)
        files.append(out / "report.json")
    seen = set()
    for f in files:
        r = read_json(f) or {}
        if r.get("canvas"):
            seen.add((tuple(r["canvas"]), r["spec"]["max_long_edge"], r["canvas_policy"]))
    return [([*c], n, p) for c, n, p in sorted(seen)]


@pytest.mark.parametrize("pair", ["mismatch_3", "match_4"])
def test_the_canvas_is_the_one_real_renders_recorded(pair: str, tmp_path: Path) -> None:
    """The main thread's condition of 2026-12-27: at 480 and at 1920 px, against the reports of real runs. Mutation:
    the ratio of photo A in common_canvas."""
    photos = [p for s in "SF" for p in sorted((REPO / "fixtures").glob(f"{pair}_{s}.*"))[:1]]
    if len(photos) != 2:
        pytest.skip(f"the fixture pair {pair} is absent")
    rows = recorded(pair, photos, tmp_path)
    assert {480, 1920} <= {n for _, n, _ in rows}
    sizes = []
    for p in photos:
        im = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
        assert im is not None
        sizes.append((im.shape[1], im.shape[0]))
    for canvas, long, policy in rows:
        assert [*common_canvas(sizes[0], sizes[1], long, policy)] == canvas, (long, policy)


FOLDS = """import json, sys
import numpy as np
sys.path.insert(0, "scripts/research")
import loop_seq as LS
import transitions as T
q = json.load(sys.stdin)
W, H = q["canvas"]
def share(d):
    jx, jy = np.gradient(d[..., 0], axis=1), np.gradient(d[..., 0], axis=0)
    kx, ky = np.gradient(d[..., 1], axis=1), np.gradient(d[..., 1], axis=0)
    det = (1 + jx) * (1 + ky) - jy * kx
    return [float((det < 0.15).mean()), float(det.min())]
out = []
for e in q["entries"]:
    ds = LS.anchor_fields(e, (H, W), 1.0)
    each = [share(d[::4, ::4] / 4.0) for d in ds]
    out.append({"fold_share": max(s for s, _ in each), "det_min": min(m for _, m in each),
                "max_move_px": max(float(np.hypot(d[..., 0], d[..., 1]).max()) for d in ds)})
print(json.dumps(out))"""
"""loop_pin.py's own `share_of`: loop_seq.py's fields at full size, sampled at every fourth pixel."""


def border(w: int, h: int) -> list[list[float]]:
    pts = [(x, y) for x in (0, w / 2, w - 1) for y in (0, h / 2, h - 1) if (x, y) != (w / 2, h / 2)]
    return [[x, y, x, y] for x, y in pts]


def test_the_fold_test_measures_what_loop_pin_measures() -> None:
    """Five sets on the talk loop's canvas (1140×1910): a mild one, one that folds, one that turns over, one followed on
    average, and one that slides out. Mutation: the soft rows' residual left out, sigma not scaled to the grid, or the
    determinant's cross term dropped."""
    w, h = 1140, 1910
    face = [
        [423, 777, 455, 730],
        [652, 687, 552, 505],
        [655, 272, 678, 290],
        [465, 410, 410, 399],
        [863, 1056, 861, 1054],
    ]
    far = [[300, 900, 700, 900], [360, 900, 760, 900], [330, 860, 730, 860], [330, 940, 730, 940]]
    swap = [[300, 900, 800, 900], [800, 900, 300, 900], [300, 1000, 800, 1000]]
    b = border(w, h)
    entries: list[Json] = [
        {"pairs": face + b},
        {"pairs": far + b},
        {"pairs": swap + b},
        {"pairs": b, "soft": far, "sigma": 110, "gain": 0.6},
        {
            "pairs": face + b,
            "sigma": 110,
            "soft_a": [[300, 1400, -200, 1400], [340, 1400, -160, 1400]],
            "gain_slide": 0.7,
        },
    ]
    asked = json.dumps({"canvas": [w, h], "entries": entries})
    theirs = main_py(FOLDS, stdin=asked)
    p = subprocess.run(
        [str(MAIN_PY), SCRIPT, "fold", "-"], cwd=REPO, input=asked, capture_output=True, text=True, timeout=60
    )
    mine = json.loads(p.stdout)["entries"]
    for i, (m, t) in enumerate(zip(mine, theirs, strict=True)):
        assert m["fold_share"] == pytest.approx(t["fold_share"], abs=0.006), (i, m, t)
        assert m["max_move_px"] == pytest.approx(t["max_move_px"], rel=0.04), (i, m, t)
    assert (
        mine[0]["fold_share"] < 0.01 < mine[2]["fold_share"]
        and mine[2]["turned_share"] > 0.01 > mine[0]["turned_share"]
    )


def textured(w: int, h: int) -> np.ndarray[Any, Any]:
    """A picture SIFT finds a few thousand points on: blurred noise at two scales with discs."""
    rng = np.random.default_rng(3)
    im = np.zeros((h, w, 3), np.float32)
    for sigma, gain in ((2.5, 260.0), (12.0, 900.0)):
        im += cv2.GaussianBlur(rng.normal(0, 1, (h, w, 3)).astype(np.float32), (0, 0), sigma) * gain
    out = np.clip(im + 128, 0, 255).astype(np.uint8)
    for _ in range(120):
        c = (int(rng.integers(w)), int(rng.integers(h)))
        cv2.circle(out, c, int(rng.integers(6, 30)), tuple(int(v) for v in rng.integers(0, 255, 3)), -1)
    return out


def test_a_mark_lands_on_the_registered_still(tmp_path: Path) -> None:
    """loop_seq.py prep on two photos whose relation is known: B is A seen 1.25 times closer and turned by 2 degrees;
    prep runs once with each of them as its canvas. A point of A and the same thing's point in B land on one place of
    the canvas, and the canvas picture there is the photo's own. Mutation: `scale_to_canvas` applied to every still or
    to none, or the crop's corner left out."""
    raw = tmp_path / "raw"
    raw.mkdir()
    a = textured(1500, 2000)
    m = cv2.getRotationMatrix2D((750.0, 1000.0), 2.0, 1.25)
    b = cv2.warpAffine(a, m, (1500, 2000), flags=cv2.INTER_CUBIC)
    for ref in (0, 1):  # with B as the canvas A is enlarged; with A as the canvas B is shrunk first
        for i, im in enumerate((a, b)):
            cv2.imwrite(str(raw / f"{i:02d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 97])
        out = tmp_path / f"prep{ref}"
        argv = [str(MAIN_PY), "scripts/research/loop_seq.py", "prep", str(raw), "--out", str(out), "--long", "1000"]
        p = subprocess.run([*argv, "--ref", str(ref)], cwd=REPO, capture_output=True, text=True, timeout=180)
        assert p.returncode == 0, p.stderr[-2000:]
        prep = read_json(out / "prep.json")
        assert all(f["trusted"] for f in prep["frames"]), prep["frames"]
        stills = [still_on(prep, i) for i in (0, 1)]
        ks = [cv2.imread(str(out / f"k{i}.png")) for i in (0, 1)]
        for q in ((620.0, 800.0), (900.0, 900.0), (700.0, 1250.0)):
            in_b = m @ np.array([*q, 1.0])
            at = [s.to_canvas(x) for s, x in zip(stills, (q, tuple(in_b)), strict=True) if s]
            assert np.hypot(at[0][0] - at[1][0], at[0][1] - at[1][1]) < 1.5, (ref, q, at)
            for s, k, photo, x in zip(stills, ks, (a, b), (q, tuple(in_b)), strict=True):
                assert s is not None and k is not None
                patch = drawn_from(photo, s, s.to_canvas(x))
                cx, cy = (round(v) for v in s.to_canvas(x))
                got = cv2.matchTemplate(k[cy - 30 : cy + 31, cx - 30 : cx + 31], patch, cv2.TM_CCOEFF_NORMED)
                _, best, _, (dx, dy) = cv2.minMaxLoc(got)
                assert best > 0.9 and abs(dx - 10) <= 1 and abs(dy - 10) <= 1, (ref, q, best, dx, dy)


def drawn_from(photo: Any, still: Any, at: tuple[float, float]) -> np.ndarray[Any, Any]:
    """The 41×41 px of the canvas round `at`, taken from the photo through `to_photo`."""
    cx, cy = round(at[0]), round(at[1])
    xy = [[still.to_photo((x, y)) for x in range(cx - 20, cx + 21)] for y in range(cy - 20, cy + 21)]
    g = np.float32(xy)
    small = cv2.GaussianBlur(photo, (0, 0), 0.8)
    return cv2.remap(small, g[..., 0], g[..., 1], cv2.INTER_LINEAR)


@pytest.mark.parametrize("photo", ["mismatch_2_S.jpg"])
def test_the_research_strokes_give_the_research_region(photo: str, tmp_path: Path) -> None:
    """The man at the tree, by the strokes of the probe of 2026-12-27 on the catalogued photo: his layer element is the
    reference, as in that report (0.97 there on an enlarged photo, 0.95 at its own size). A "not this" stroke cuts.
    Mutation: the reach fixed at 5 px, or the "not this" stroke dropped."""
    src = REPO / "fixtures" / photo
    table = RUNS / "2026-09-28/layers_v3" / src.stem
    if not src.is_file() or not (table / "layers.npz").is_file():
        pytest.skip(f"fixtures/{photo} or its layer table is absent")
    w, h = 730, 800
    lines = [[(0.46, 0.05), (0.47, 0.25), (0.42, 0.40), (0.65, 0.48), (0.75, 0.70), (0.55, 0.90)]]
    lines += [[(0.28, 0.30), (0.32, 0.55)], [(0.42, 0.57), (0.50, 0.66)]]
    strokes: list[Json] = [
        {"tool": "brush", "pts": [[x * w, y * h] for x, y in ln], "r": 5, "not": False} for ln in lines
    ]

    def region(name: str, engine: str, st: list[Json]) -> np.ndarray[Any, Any]:
        out = tmp_path / f"{name}.png"
        req = {"photo": str(src), "out": str(out), "engine": engine, "strokes": st, "others": [], "table": str(table)}
        argv = [str(MAIN_PY), SCRIPT, "select", "-"]
        p = subprocess.run(argv, cwd=REPO, input=json.dumps(req), capture_output=True, text=True, timeout=60)
        assert p.returncode == 0, p.stdout + p.stderr
        m = cv2.imread(str(out), cv2.IMREAD_GRAYSCALE)
        assert m is not None and m.shape == (h, w)
        return np.asarray(m > 127)

    grown, element = region("grown", "grabcut", strokes), region("element", "auto", strokes)
    x = slice(64, 666)  # the pair's canvas keeps this part, and the element ends there
    both, either = (grown & element)[:, x].sum(), (grown | element)[:, x].sum()
    assert both / either > 0.9
    no = {"tool": "brush", "pts": [[219, 640], [547, 640]], "r": 25, "not": True}
    cut = region("cut", "grabcut", [*strokes, no])
    assert not cut[620:660, 230:540].any() and grown[620:660, 230:540].mean() > 0.8


@pytest.mark.parametrize("name", ["match_1_S.HEIC", "fabra_12_F.heic"])
def test_a_heic_photo_develops_to_the_pixels_the_tools_work_on(name: str, tmp_path: Path) -> None:
    """Same size, same way up, nearly the same colours (a JPEG of quality 95, without the photo's colour profile) as
    transitions.py's own reader. Mutation: the EXIF turn left out, or applied twice. No RAW photo is in fixtures/, so
    that branch is UNVERIFIED."""
    src = REPO / "fixtures" / name
    if not src.is_file():
        pytest.skip(f"fixtures/{name} is absent")
    out = tmp_path / "full.jpg"
    argv = [str(MAIN_PY), SCRIPT, "develop", "-"]
    req = json.dumps({"photo": str(src), "out": str(out)})
    p = subprocess.run(argv, cwd=REPO, input=req, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stdout + p.stderr
    there = str(tmp_path / "t.png")
    code = f"import cv2, transitions as T; cv2.imwrite({there!r}, T.load_image_rgb({str(src)!r})[..., ::-1])"
    subprocess.run([str(MAIN_PY), "-c", code], cwd=REPO, check=True, timeout=120)
    ours, theirs = cv2.imread(str(out)), cv2.imread(there)
    assert ours is not None and theirs is not None and ours.shape == theirs.shape
    assert json.loads(p.stdout)["size"] == [ours.shape[1], ours.shape[0]]
    assert float(np.abs(ours.astype(np.float32) - theirs).mean()) < 12
