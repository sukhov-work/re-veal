"""scripts/research/marks_to_layers.py itself: the fits, the light, the crop and the groups as functions (its import of
transitions.py is played by a stand-in, since this venv holds cv2 and numpy only), then, in the integration layer, whole
runs of the real script by the main venv on photos made here, read back by the real renderer."""

from __future__ import annotations

import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.fs import Json, read_json, sha256_file

from .conftest import REPO

SCRIPT = REPO / "scripts/research/marks_to_layers.py"
MAIN_PY = REPO / ".venv/bin/python"


@pytest.fixture(scope="module")
def M() -> Any:
    """The script as a module."""
    held = sys.modules.get("transitions")
    sys.modules["transitions"] = ModuleType("transitions")
    try:
        spec = importlib.util.spec_from_file_location("marks_to_layers_under_test", SCRIPT)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        if held is None:
            del sys.modules["transitions"]
        else:
            sys.modules["transitions"] = held


def mask(w: int, h: int, points: list[list[float]]) -> Any:
    m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(points)).astype(np.int32)], 1)
    return m


def ragged(w: int, h: int, points: list[list[float]], seed: int = 3) -> Any:
    """A region as a rough brush leaves it: a wobbling edge, a bite, a thin spur and a crumb far off."""
    rng = np.random.default_rng(seed)
    m = mask(w, h, points)
    edge = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0][0].reshape(-1, 2)
    for x, y in edge[:: max(1, len(edge) // 90)]:
        r = int(rng.integers(4, 13))
        cv2.circle(m, (int(x), int(y)), r, int(rng.integers(0, 2)), -1)
    cx = float(np.array(points).mean(0)[0])
    x0, y0 = points[3]
    cv2.circle(m, (int((x0 + cx) / 2), int(y0)), 40, 0, -1)  # a head before the lower edge of the window
    cv2.line(m, (int(points[1][0]), int(points[1][1])), (int(points[1][0]) + 90, int(points[1][1]) - 40), 1, 5)
    cv2.circle(m, (30, h - 30), 6, 1, -1)
    return m


WINDOW = [[739.0, 209.0], [1536.0, 108.0], [1536.0, 713.0], [739.0, 648.0]]
"""The window his probe painted on photo B of mismatch_3 (e_select/make_painted.py), in canvas px."""


def test_four_corners_of_a_clean_and_of_a_ragged_window(M: Any) -> None:
    """Within 5 px on a clean mark and 22 px on a brush blob of an 800 px window. Mutation: the hull taken with the spur
    and the crumb (the corner then runs 90 px off), or the search left out (the turned box is 40 px off)."""
    for m, tol in ((mask(1920, 1440, WINDOW), 5.0), (ragged(1920, 1440, WINDOW), 22.0)):
        f = M.fits_of(m)
        assert f["best"] == "quad"
        off = [math.dist(p, q) for p, q in zip(f["quad"]["points"], WINDOW, strict=True)]
        assert max(off) <= tol, (off, f["quad"])
    assert M.fits_of(mask(1920, 1440, WINDOW))["quad"]["overlap"] > 0.97


def test_the_corners_run_clockwise_from_the_top_left_whatever_the_order_he_drew(M: Any) -> None:
    """director_render.py measures the distance inside each edge for a clockwise order (quad_distance); the other order
    empties the pane. Mutation: `clockwise` returning the corners as they came."""
    for turn in range(4):
        for way in (1, -1):
            pts = [WINDOW[(turn + way * i) % 4] for i in range(4)]
            assert M.clockwise(pts).tolist() == WINDOW
    q = np.array(M.fits_of(mask(1920, 1440, WINDOW))["quad"]["points"])
    e = np.roll(q, -1, axis=0) - q
    inside = np.array([1100.0, 420.0]) - q
    assert ((inside[:, 1] * e[:, 0] - inside[:, 0] * e[:, 1]) > 0).all()  # the renderer's own sign, for a point inside
    assert not M.convex(np.array([[0, 0], [100, 0], [30, 30], [0, 100]], float))


def test_a_round_mark_is_best_a_disc_and_a_deep_bite_does_not_bend_the_pane(M: Any) -> None:
    """Mutation: `best` always the four corners; the corners fitted to the mark and not to its hull."""
    m = np.zeros((1080, 1920), np.uint8)
    cv2.circle(m, (900, 500), 220, 1, -1)
    f = M.fits_of(m)
    assert f["best"] == "disc" and math.dist(f["disc"]["center"], [900, 500]) < 3 and abs(f["disc"]["radius"] - 220) < 4
    bitten = mask(1920, 1080, [[400, 200], [1400, 200], [1400, 900], [1000, 900], [900, 450], [800, 900], [400, 900]])
    q = M.fits_of(bitten)["quad"]
    want = [[400, 200], [1400, 200], [1400, 900], [400, 900]]
    assert max(math.dist(a, b) for a, b in zip(q["points"], want, strict=True)) < 8 and q["overlap"] < 0.95


def test_a_mark_at_the_frames_edge_keeps_its_corner_on_the_edge(M: Any) -> None:
    """Mutation: the search's coordinates scaled by the size, not by the last pixel (a strip of B at frame 1)."""
    q = M.fits_of(np.ones((1440, 1920), np.uint8))["quad"]["points"]
    assert q == [[0.0, 0.0], [1919.0, 0.0], [1919.0, 1439.0], [0.0, 1439.0]]


def sun(r: float, peak: float, glow: float, at: tuple[int, int] = (300, 200)) -> Any:
    yy, xx = np.mgrid[0:400, 0:600].astype(np.float32)
    d = np.hypot(xx - at[0], yy - at[1])
    return np.where(d <= r, peak, glow * np.exp(-(d - r) / 80.0) + 20.0).astype(np.float32)


def test_a_light_is_measured_at_its_own_edge_not_at_its_glow(M: Any) -> None:
    """A disc of 39 px at luma 245 in a glow of 170, inside a loose mark of 70 px. Mutation: the cut at a fixed share of
    the brightest level (0.6 takes the glow in and reads 60 px)."""
    m = np.zeros((400, 600), np.uint8)
    cv2.circle(m, (308, 194), 70, 1, -1)
    li = M.light_of(sun(39, 245, 170), m)
    assert abs(li["radius"] - 39) < 1.5 and math.dist(li["center"], [300, 200]) < 1.5
    assert 190 <= li["cut_L"] <= 245 and li["roundness"] > 0.9
    assert M.light_of(np.full((400, 600), 90.0, np.float32), m) is None  # an even wall holds no light


def test_a_mask_passes_the_crop_of_its_photo(M: Any) -> None:
    """Trap 1: for a canvas 1920 x 1440 and a photo 3893 x 2775 the crop starts at 96.4 px (s = 1440/2775). One marked
    pixel block lands where the photo's own pixels land. Mutation: the crop from the left edge, or linear sampling (a
    value between 0 and 255 then stands at the edge)."""
    assert M.crop_of(3893, 2775, 1920, 1440) == [96.4, 0.0, 3796.4, 2775.0]
    m = np.zeros((2775, 3893), np.uint8)
    m[1000:1200, 2000:2300] = 255
    c = M.cover_nn(m, 1920, 1440)
    s = 1440 / 2775
    ys, xs = np.nonzero(c)
    left = (round(3893 * s) - 1920) // 2
    assert c.shape == (1440, 1920) and set(np.unique(c)) == {0, 255}
    assert abs(xs.min() - (2000 * s - left)) <= 1 and abs(ys.min() - 1000 * s) <= 1


@pytest.mark.parametrize(
    ("label", "surface", "group"),
    [
        ("the man in yellow", False, "person"),
        ("Shop window", False, "opening"),
        ("brick wall", True, "wall"),
        ("", True, "opening"),
        ("", False, "object"),
        ("Tür", False, "object"),
    ],
)
def test_the_group_comes_from_the_label(M: Any, label: str, surface: bool, group: str) -> None:
    """The renderer puts person, furniture, ceiling, wall and object before a container. Mutation: a surface without a
    label called an object (the pane then stands before itself and photo A is never seen)."""
    assert M.group_of(label, surface) == group


# ------------------------------------------------------------------ whole runs, by the main venv


def photo(p: Path, w: int, h: int, seed: int) -> Path:
    rng = np.random.default_rng(seed)
    im = cv2.resize(rng.integers(30, 220, (9, 12, 3), np.uint8), (w, h), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(str(p), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    return p


def write_marks(job: Path, photos: dict[str, Path], rows: list[Json]) -> Path:
    """marks/marks.json as jobs/marks.py writes it: `poly` in shares of the photo becomes the mask."""
    (job / "marks").mkdir(exist_ok=True)
    out = []
    for r in rows:
        h, w = cv2.imread(str(photos[r["side"]])).shape[:2]
        m = np.zeros((h, w), np.uint8)
        cv2.fillPoly(m, [np.round(np.array(r["poly"]) * [w, h]).astype(np.int32)], 255)
        cv2.imwrite(str(job / f"marks/{r['id']}_r1.png"), m)
        on = {"kind": "photo", "index": "AB".index(r["side"]), "role": r["side"], "name": photos[r["side"]].name}
        sha = r.get("sha") or sha256_file(photos[r["side"]])
        out.append({"id": r["id"], "on": r.get("on", on), "colour": r.get("colour", "red"), "label": r.get("label", ""),
                    "meaning": r.get("meaning", "becomes"), "partner": r.get("partner"),
                    "mask": f"marks/{r['id']}_r1.png", "image": {"sha256": sha, "w": w, "h": h}})  # fmt: skip
    f = job / "marks/marks.json"
    f.write_text(json.dumps({"version": 1, "next": 9, "marks": out}))
    return f


BOX = [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]


@pytest.fixture
def pair(tmp_path: Path) -> dict[str, Path]:
    if not MAIN_PY.exists():
        pytest.skip(f"the main venv ({MAIN_PY}) is absent")
    return {"A": photo(tmp_path / "a.jpg", 900, 600, 1), "B": photo(tmp_path / "b.jpg", 640, 480, 2)}


def make(tmp: Path, pair: dict[str, Path], marks: Path | None, *more: str, out: str = "t") -> tuple[int, str, Path]:
    argv = [str(MAIN_PY), str(SCRIPT), "p", str(tmp / out), "--photo-a", str(pair["A"]), "--photo-b", str(pair["B"])]
    argv += (["--marks", str(marks)] if marks else []) + list(more)
    p = subprocess.run(argv, capture_output=True, text=True, timeout=120, cwd=str(REPO))
    return p.returncode, p.stdout + p.stderr, tmp / out


def element(out: Path, photo: str) -> Any:
    with np.load(out / f"layers/{photo}/layers.npz") as z:
        return z["element"]


@pytest.mark.integration
def test_the_tables_hold_one_id_per_pixel_and_a_surface_lies_under(tmp_path: Path, pair: dict[str, Path]) -> None:
    """The man is painted before the wall behind him and keeps his pixels; of two things the later one wins. A frame's
    mark and a meaning without a use are named. Mutation: the marks laid strictly in their order (the whole-photo mark
    then erases the man), or the ids counted by place (m9 is element 4)."""
    marks = write_marks(tmp_path, pair, [
        {"id": "m1", "side": "A", "poly": [[.2, .2], [.5, .2], [.5, .8], [.2, .8]], "label": "a man", "colour": "blue"},
        {"id": "m2", "side": "A", "poly": BOX, "partner": "m3"},
        {"id": "m3", "side": "B", "poly": [[.3, .1], [.9, .1], [.9, .6], [.3, .6]], "partner": "m2", "label": "window"},
        {"id": "m9", "side": "A", "poly": [[.4, .2], [.7, .2], [.7, .8], [.4, .8]], "colour": "green"},
        {"id": "m5", "side": "A", "poly": BOX, "meaning": "must not move"},
        {"id": "m6", "side": "A", "poly": BOX, "on": {"kind": "draft", "name": "x", "frame": 3}},
    ])  # fmt: skip
    code, said, out = make(tmp_path, pair, marks)
    assert code == 0, said
    t = read_json(out / "tables.json")
    el = element(out, "p_S")
    h, w = el.shape
    assert el.dtype == np.uint16 and t["canvas"] == [w, h] == [640, 480]  # B's shape, never larger than either photo
    s = max(640 / 900, 480 / 600)
    x = [round(f * 900 * s - (round(900 * s) - 640) / 2) for f in (0.3, 0.45, 0.6, 0.9)]
    assert [int(el[240, i]) for i in x] == [1, 9, 9, 2]
    assert {r["mark"]: r["element"] for r in t["marks"]} == {"m1": 1, "m2": 2, "m3": 3, "m9": 9}
    assert {r["mark"]: r["surface"] for r in t["marks"]} == {"m1": False, "m2": True, "m3": True, "m9": False}
    assert {r["mark"] for r in t["skipped"]} == {"m5", "m6"}
    groups = {e["id"]: e["group"] for e in read_json(out / "layers/p_S/layers.json")["elements"]}
    assert groups == {1: "person", 2: "opening", 9: "object"}


@pytest.mark.integration
def test_a_catalogued_table_keeps_its_ids_under_the_painted_ones(tmp_path: Path, pair: dict[str, Path]) -> None:
    """Mutation: the painted ids started at 1 (an id then means two things), the table's other arrays dropped, or a base
    of another canvas used."""
    base = tmp_path / "base"
    for photo_, shape in (("p_S", (480, 640)), ("p_F", (100, 100))):
        (base / photo_).mkdir(parents=True)
        el = np.full(shape, 7, np.uint16)
        np.savez(base / photo_ / "layers.npz", element=el, disparity=np.zeros(shape, np.float32))
        doc = {
            "canvas": [shape[1], shape[0]],
            "elements": [{"id": 7, "label": "sky", "group": "sky", "area_share": 1.0}],
        }
        (base / photo_ / "layers.json").write_text(json.dumps(doc))
    (tmp_path / "mattes/p_S").mkdir(parents=True)
    cv2.imwrite(str(tmp_path / "mattes/p_S/el_7.png"), np.full((480, 640), 255, np.uint8))
    marks = write_marks(tmp_path, pair, [{"id": "m1", "side": "A", "poly": [[0.2, 0.2], [0.5, 0.2], [0.5, 0.8]]}])
    code, said, out = make(tmp_path, pair, marks, "--base-layers", str(base), "--base-mattes", str(tmp_path / "mattes"))
    assert code == 0 and "no catalogued table for p_F (its canvas is [100, 100]" in said, said
    t = read_json(out / "tables.json")
    assert (
        t["first_id"] == 8
        and set(np.unique(element(out, "p_S"))) == {7, 8}
        and set(np.unique(element(out, "p_F"))) == {0}
    )
    with np.load(out / "layers/p_S/layers.npz") as z:
        assert sorted(z.files) == ["disparity", "element"]
    assert (out / "mattes/p_S/el_7.png").is_symlink() and not (out / "mattes/p_S/el_8.png").exists()


@pytest.mark.integration
def test_a_mark_on_another_photo_ends_the_run_with_nothing_written(tmp_path: Path, pair: dict[str, Path]) -> None:
    """Mutation: the sha256 not compared (a mark of the old photo then cuts the new one)."""
    marks = write_marks(tmp_path, pair, [{"id": "m1", "side": "A", "poly": BOX, "sha": "0" * 64}])
    code, said, out = make(tmp_path, pair, marks)
    assert code == 2 and "FAILED: the mark m1 was painted on another file" in said and not out.exists()
    assert [p.name for p in tmp_path.iterdir() if p.name.startswith("t")] == []
    assert make(tmp_path, pair, None)[0] == 0  # no marks: two empty tables, for a plan of boxes and points
    code, said, _ = make(tmp_path, pair, None)
    assert code == 2 and "never overwritten" in said


@pytest.mark.integration
def test_the_renderer_takes_the_tables_and_the_rules_plan(tmp_path: Path, pair: dict[str, Path]) -> None:
    """The real director_render.py on a pair no fixture knows: the photos by path, the painted tables, the plan by rule,
    two single frames. Depth is off, so no model is loaded. Mutation: a table without its `group`, corners the other way
    round (photo A is then nowhere in the picture), or `direct` left out of the chain (it is listed as unplaced)."""
    from reveal_studio.jobs.marks_plan import decide

    marks = write_marks(tmp_path, pair, [
        {"id": "m1", "side": "A", "poly": BOX, "partner": "m2"},
        {"id": "m2", "side": "B", "poly": [[.3, .1], [.9, .15], [.9, .6], [.3, .65]], "partner": "m1"},
    ])  # fmt: skip
    code, said, out = make(tmp_path, pair, marks)
    assert code == 0, said
    plan = decide(read_json(out / "tables.json"))["plan"]
    plan["concepts"][0]["pullback"]["parallax"] = {"kind": "off"}
    (tmp_path / "plan.json").write_text(json.dumps(plan))
    argv = [str(MAIN_PY), "scripts/research/director_render.py", str(tmp_path / "plan.json"), str(tmp_path / "r"),
            "--max-long", "320", "--layers-dir", str(out / "layers"), "--mattes-dir", str(out / "mattes"),
            "--photo-a", str(pair["A"]), "--photo-b", str(pair["B"]), "--frames", "0,45,89"]  # fmt: skip
    p = subprocess.run(argv, capture_output=True, text=True, timeout=180, cwd=str(REPO))
    assert p.returncode == 0, p.stderr[-800:]
    info = read_json(tmp_path / "r/info.json")
    assert (
        info["unplaced"] == [] and info["frames_only"] == [0, 45, 89] and info["layers"][0]["chain"]["keyframes"] == []
    )
    assert sorted(x.name for x in (tmp_path / "r").iterdir()) == ["f0000.png", "f0045.png", "f0089.png", "info.json"]
    first, mid, last = (cv2.imread(str(tmp_path / f"r/f{i:04d}.png")).astype(int) for i in (0, 45, 89))
    size = (first.shape[1], first.shape[0])
    a = cv2.resize(cv2.imread(str(pair["A"]))[:, 50:850], size, interpolation=cv2.INTER_AREA)
    b = cv2.resize(cv2.imread(str(pair["B"])), size, interpolation=cv2.INTER_AREA)
    assert np.abs(first - a).mean() < 4 and np.abs(last - b).mean() < 4 and np.abs(mid - b).mean() > 4
