"""The marks he paints on photos (2026-12-27): the strokes and the regions they give, the file marks.json, what the
marks set in a pair, a loop and an align job, the director's overlay, and the six routes. The real select_region.py runs
here under this venv's python. Every test names the mutation that turns it red."""

from __future__ import annotations

import json
import math
import re
import struct
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, sha256_file, write_json
from reveal_studio.jobs import marks as marks_module
from reveal_studio.jobs import marks_space as sp
from reveal_studio.jobs.marks import load, marks_for_request, save_mark
from reveal_studio.jobs.marks_changes import changes_from_marks, fewer_corners
from reveal_studio.jobs.store import create_job, create_pair_job, prep_dir
from reveal_studio.jobs.work import add_changes
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.hints_marks import HINTS as MARK_HINTS
from reveal_studio.registry.marks import COLOURS, MEANINGS
from reveal_studio.runner.argv import argv_for, coerce
from reveal_studio.server import routes, routes_marks
from reveal_studio.views.marks import marks_changes_view

from .conftest import FLAGS, FROZEN_PLAN, Client
from .test_prose import CHECKER, blocks

HITS: set[str] = set()
NOTES: list[str] = []
"""Every note and every `why` the tests of this file produced; the last test reads them against the prose rules."""
BLOB = (40, 60, 210)
Paint = Callable[..., Json]


@pytest.fixture(autouse=True)
def record_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every route the dispatcher matches is recorded, so the walk can assert that this list is covered."""
    real = routes.match

    def spy(method: str, path: str) -> tuple[routes.Route, re.Match[str]] | None:
        found = real(method, path)
        if found:
            HITS.add(found[0].name)
        return found

    monkeypatch.setattr(routes, "match", spy)


def photo(path: Path, size: Sequence[int], blobs: Sequence[tuple[int, int, int, int]], seed: int = 1) -> Path:
    """A grey, grainy photo of `size` [w, h] with red ellipses (cx, cy, rx, ry)."""
    w, h = size
    rng = np.random.default_rng(seed)
    im = np.clip(np.full((h, w, 3), 128) + rng.normal(0, 4, (h, w, 3)), 0, 255).astype(np.uint8)
    for cx, cy, rx, ry in blobs:
        cv2.ellipse(im, (cx, cy), (rx, ry), 0, 0, 360, BLOB, -1)
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    return path


A_BLOB, B_BLOB = (300, 200, 40, 70), (200, 330, 50, 80)
A_SIZE, B_SIZE = (600, 400), (450, 600)


@pytest.fixture
def pair(settings: Settings, tmp_path: Path) -> tuple[Path, Json]:
    """A pair job of two photos of different shapes: a red ellipse in the middle of A, a larger one low on B."""
    a = photo(tmp_path / "in" / "a.jpg", A_SIZE, [A_BLOB])
    b = photo(tmp_path / "in" / "b.jpg", B_SIZE, [B_BLOB], seed=2)
    job = create_pair_job(settings, a=str(a), b=str(b), seq="two")
    return settings.root / job["root"], job


def no_frames(_c: Json) -> Path:
    raise AssertionError("this mark is on a photo")


def stroke(x0: float, y0: float, x1: float, y1: float, r: float = 8, no: bool = False) -> Json:
    return {"pts": [[x0, y0], [x1, y1]], "r": r, "not": no}


def down(blob: Sequence[int], r: float = 8) -> Json:
    """A stroke along the long side of an ellipse."""
    cx, cy, _rx, ry = blob
    return stroke(cx, cy - ry / 2, cx, cy + ry / 2, r)


def paint(settings: Settings, d: Path, job: Json, i: int, st: Any, colour: str = "red", **more: Any) -> Json:
    body = {"on": {"kind": "photo", "index": i}, "colour": colour, "strokes": st if isinstance(st, list) else [st]}
    return save_mark(settings, d, job, body | more, no_frames)


def mask_of(d: Path, row: Json) -> np.ndarray[Any, Any]:
    m = cv2.imread(str(d / row["mask"]), cv2.IMREAD_UNCHANGED)
    assert m is not None and m.ndim == 2 and set(np.unique(m)) <= {0, 255}
    return m > 127


def ellipse(size: Sequence[int], blob: Sequence[int]) -> np.ndarray[Any, Any]:
    m = np.zeros((size[1], size[0]), np.uint8)
    cv2.ellipse(m, tuple(blob[:2]), tuple(blob[2:]), 0, 0, 360, 1, -1)
    return m > 0


def iou(a: np.ndarray[Any, Any], b: np.ndarray[Any, Any]) -> float:
    return float((a & b).sum() / (a | b).sum())


def tree(folder: Path) -> list[str]:
    return sorted(str(p.relative_to(folder)) for p in folder.rglob("*"))


def set_by(settings: Settings, d: Path, job: Json) -> Json:
    out = marks_changes_view(settings, d, job)
    NOTES.extend(n["text"] for n in out["notes"])
    NOTES.extend(c["why"] for c in out["changes"])
    return out


# ------------------------------------------------------------------ a job without marks


def test_a_job_without_marks_answers_an_empty_list_and_writes_nothing(
    client: Client, settings: Settings, pair: tuple[Path, Json], job: tuple[Path, Json]
) -> None:
    """Mutation: the view taking the photos' sizes from media/pictures.photo_picture, which writes its picture under
    cache/photos/, or marks_for_request making the folder first."""
    for d, j in (pair, job):
        before = tree(d)
        code, v, _ = client.get(f"/api/jobs/{j['id']}/marks")
        assert (code, v["marks"]) == (200, [])
        assert client.get(f"/api/jobs/{j['id']}/marks/changes")[1]["changes"] == []
        assert marks_for_request(settings, d, j) == {"marks": [], "overlays": []}
        assert tree(d) == before
    sizes = [p["size"] for p in client.get(f"/api/jobs/{pair[1]['id']}/marks")[1]["photos"]]
    assert sizes == [[*A_SIZE], [*B_SIZE]]


def test_the_view_carries_the_words_and_the_part_a_render_shows(client: Client, pair: tuple[Path, Json]) -> None:
    """The finish photo's shape is 3:4, so A (600×400) keeps its middle 300×400 and B is shown whole. Mutation: the
    crop taken with the canvas of the two photos swapped."""
    _, v, _ = client.get(f"/api/jobs/{pair[1]['id']}/marks")
    assert len(v["palette"]) == 8 and [c["id"] for c in v["palette"]] == [c["id"] for c in COLOURS]
    assert v["meanings"][0]["id"] == "becomes" and all(m["what"] for m in v["meanings"])
    assert [p["on"]["role"] for p in v["photos"]] == ["A", "B"]
    assert v["photos"][0]["crop"] == [[150.0, 0.0], [450.0, 0.0], [450.0, 400.0], [150.0, 400.0]]
    assert v["photos"][1]["crop"] is None


# ------------------------------------------------------------------ strokes and regions


def test_a_stroke_gives_the_thing_under_it_at_the_photos_full_size(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: the script scaling the stroke's points twice, or the mask left at the working size."""
    d, job = pair
    row = paint(settings, d, job, 0, down(A_BLOB), label="the red thing")
    m = mask_of(d, row)
    assert m.shape == (400, 600) and iou(m, ellipse(A_SIZE, A_BLOB)) > 0.9
    x0, y0, x1, y1 = row["bbox"]
    assert max(abs(x0 - 260), abs(y0 - 130), abs(x1 - 341), abs(y1 - 271)) <= 4
    assert row["area_share"] == pytest.approx(m.mean(), abs=1e-6)
    cx, cy = row["points"]["centroid"]
    assert math.dist((cx, cy), A_BLOB[:2]) < 3
    assert len(row["outline"]) >= 8 and row["parts"] == []
    assert (row["id"], row["colour"], row["label"], row["meaning"]) == ("m1", "red", "the red thing", "becomes")
    assert row["on"] == {"kind": "photo", "index": 0, "role": "A", "name": "a.jpg"}
    assert row["image"] == {"sha256": job["inputs"][0]["sha256"], "w": 600, "h": 400}
    assert row["made_by"]["engine"] == "grabcut" and row["made_by"]["asked"] == "auto"
    held = read_json(d / "marks" / "marks.json")
    assert held["marks"] == [row] and held["next"] == 2


def test_the_recorded_argv_makes_the_same_mask_again(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: the request file removed after the run, or a random start left to grabCut."""
    d, job = pair
    row = paint(settings, d, job, 0, down(A_BLOB))
    was = (d / row["mask"]).read_bytes()
    (d / row["mask"]).unlink()
    p = subprocess.run(row["made_by"]["argv"], cwd=settings.root, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    assert (d / row["mask"]).read_bytes() == was


def test_a_second_stroke_adds_and_a_not_this_stroke_cuts(settings: Settings, tmp_path: Path) -> None:
    """Mutation: save_mark dropping the mark's earlier strokes; or `not` strokes left out of the sure background."""
    blobs = [(150, 200, 40, 70), (450, 200, 40, 70)]
    a = photo(tmp_path / "in" / "a.jpg", A_SIZE, blobs)
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    d = settings.root / job["root"]
    one = paint(settings, d, job, 0, down(blobs[0]))
    assert one["area_share"] == pytest.approx(ellipse(A_SIZE, blobs[0]).mean(), rel=0.1)
    more = {"mark": "m1", "strokes": [down(blobs[1])]}
    two = save_mark(settings, d, job, more, no_frames)
    both = ellipse(A_SIZE, blobs[0]) | ellipse(A_SIZE, blobs[1])
    assert (two["id"], two["rev"], len(two["strokes"])) == ("m1", 2, 2) and iou(mask_of(d, two), both) > 0.85
    assert len(two["parts"]) == 1  # the second ellipse is a part of its own
    cut = save_mark(settings, d, job, {"mark": "m1", "strokes": [stroke(410, 200, 490, 200, 60, no=True)]}, no_frames)
    m = mask_of(d, cut)
    assert not m[150:250, 415:485].any() and iou(m & ~both | m[:, :300].any() & m, ellipse(A_SIZE, blobs[0])) > 0.7
    kept = {p.name for p in (d / "marks").iterdir()}
    assert kept == {"marks.json", "m1_r3.png", "m1_r3.json"}  # an older revision's files are gone


def test_the_last_stroke_is_taken_back_and_the_mark_keeps_its_id(settings: Settings, pair: tuple[Path, Json]) -> None:
    """The id is the thing's number in a director's layer table, and a later row wins over an earlier one, so an undo
    may move neither. Mutation: `before[:-1]` returned as `before` in _strokes (the cut then stays), or the undo written
    as a new mark."""
    d, job = pair
    one = paint(settings, d, job, 0, down(A_BLOB), label="the thing")
    region = mask_of(d, one)
    paint(settings, d, job, 1, down(B_BLOB))
    cut = {"mark": "m1", "strokes": [stroke(300, 130, 300, 190, 50, no=True)]}
    less = save_mark(settings, d, job, cut, no_frames)
    assert less["area_share"] < 0.8 * one["area_share"]
    with pytest.raises(StudioError) as e:  # a stroke that comes with the undo
        save_mark(settings, d, job, {"mark": "m1", "drop_last": True, "strokes": [down(A_BLOB)]}, no_frames)
    assert (e.value.code, e.value.extra) == (400, {"field": "drop_last"})
    back = save_mark(settings, d, job, {"mark": "m1", "drop_last": True}, no_frames)
    assert (back["id"], back["rev"], back["label"], back["partner"]) == ("m1", 3, "the thing", "m2")
    assert back["strokes"] == one["strokes"] and np.array_equal(mask_of(d, back), region)
    assert [m["id"] for m in load(settings, d, job)] == ["m1", "m2"]
    with pytest.raises(StudioError) as e:  # its only stroke
        save_mark(settings, d, job, {"mark": "m1", "drop_last": True}, no_frames)
    assert (e.value.code, e.value.extra) == (400, {"field": "drop_last"})
    assert [m["rev"] for m in load(settings, d, job)] == [3, 1]


def test_the_other_colours_strokes_are_not_this_ones(settings: Settings, tmp_path: Path) -> None:
    """Two halves of one plain red band: with a blue stroke on the right half, the red region stops short of it.
    Mutation: `others` left out of the request."""
    a = tmp_path / "in" / "a.jpg"
    photo(a, A_SIZE, [])
    im = cv2.imread(str(a))
    assert im is not None
    im[150:250, 100:500] = BLOB
    cv2.imwrite(str(a), im)
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    d = settings.root / job["root"]
    paint(settings, d, job, 0, stroke(330, 200, 480, 200, 45), "blue")
    row = paint(settings, d, job, 0, stroke(120, 200, 270, 200, 20))
    asked = read_json((d / row["mask"]).with_suffix(".json"))
    assert len(asked["others"]) == 1 and not mask_of(d, row)[160:240, 330:480].any()


@pytest.mark.parametrize(
    ("tool", "pts", "area"),
    [("polygon", [[100, 100], [200, 100], [200, 200], [100, 200]], 10201), ("box", [[200, 220], [100, 100]], 12221)],
)
def test_a_drawn_shape_is_taken_as_drawn(
    settings: Settings, pair: tuple[Path, Json], tool: str, pts: list[list[int]], area: int
) -> None:
    """Mutation: `auto` sending a polygon to grabcut."""
    d, job = pair
    row = paint(settings, d, job, 0, {"pts": pts}, tool=tool)
    assert row["made_by"]["engine"] == "exact" and mask_of(d, row).sum() == area


def test_the_whole_photo_is_one_press_and_no_rival(client: Client, settings: Settings, pair: tuple[Path, Json]) -> None:
    """Asked by builder B4: "the whole of photo A goes into this window". A box over the whole photo is taken too, and a
    thing painted inside either still grows from its stroke. Mutation: the refusal of a whole region left in for a drawn
    one; the whole photo's stroke, or the box, handed to the next colour as "not this" (its region is then the bare
    stroke)."""
    d, job = pair
    base = f"/api/jobs/{job['id']}/marks"
    on = {"kind": "photo", "index": 0}
    code, a, _ = client.post(base, {"on": on, "colour": "red", "tool": "whole"})
    assert code == 201 and mask_of(d, a["mark"]).all() and a["mark"]["area_share"] == 1
    assert a["mark"]["made_by"]["engine"] == "exact" and a["mark"]["strokes"][0]["tool"] == "whole"
    code, a, _ = client.post(
        base, {"on": on, "colour": "blue", "tool": "box", "strokes": [{"pts": [[0, 0], [600, 400]]}]}
    )
    assert code == 201 and mask_of(d, a["mark"]).all()
    row = paint(settings, d, job, 0, down(A_BLOB), "green")
    assert iou(mask_of(d, row), ellipse(A_SIZE, A_BLOB)) > 0.9


def test_a_click_floods_and_the_tolerance_bounds_it(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: the tolerance not handed on (100 then gives the same region as 12)."""
    d, job = pair
    click = {"pts": [[300, 200]], "r": 4}
    row = paint(settings, d, job, 0, click, tool="click")
    assert row["made_by"]["engine"] == "flood" and iou(mask_of(d, row), ellipse(A_SIZE, A_BLOB)) > 0.9
    with pytest.raises(StudioError, match="whole photo"):
        paint(settings, d, job, 0, click, "blue", tool="click", tolerance=100)


def test_a_catalogued_photo_snaps_to_its_elements(settings: Settings, tmp_path: Path) -> None:
    """The table is on the pair's canvas, a centred cover crop: element 7 is the ellipse there. A "not this" stroke on
    the same element cuts what it painted and leaves the rest of the thing (the drive's F5: a whole person went from
    2.6 % to 0.5 % of the photo), and another photo under a fixture's name reads no table. Mutation: the crop's offset
    left out (the stroke then hits element 9), the photo's sha256 not compared with the fixture's, or the region grown
    anew from the thin stroke after a cut."""
    blob = (300, 200, 40, 70)
    fx = settings.fixtures
    for side in ("S", "F"):
        photo(fx / f"tab_1_{side}.jpg", A_SIZE, [blob])
    folder = settings.layers_dir / "tab_1_S"
    folder.mkdir(parents=True)
    el = np.full((400, 300), 9, np.uint16)  # the canvas keeps x 150 to 450 of the photo
    el[ellipse((300, 400), (150, 200, 40, 70))] = 7
    np.savez_compressed(folder / "layers.npz", element=el)
    rows = [{"id": 7, "label": "red thing", "group": "object"}, {"id": 9, "label": "wall", "group": "wall"}]
    write_json(folder / "layers.json", {"canvas": [300, 400], "elements": rows})
    job = create_pair_job(settings, fixture="tab_1")
    d = settings.root / job["root"]
    row = paint(settings, d, job, 0, down(blob))
    assert row["made_by"]["elements"] == [{"id": 7, "label": "red thing"}] and row["made_by"]["engine"] == "elements"
    assert iou(mask_of(d, row), ellipse(A_SIZE, blob)) > 0.98
    whole = mask_of(d, row)
    cut = save_mark(settings, d, job, {"mark": "m1", "strokes": [stroke(270, 250, 330, 250, 12, no=True)]}, no_frames)
    assert cut["made_by"]["engine"] == "elements" and not mask_of(d, cut)[240:260, 270:330].any()
    away = np.zeros_like(whole)
    away[236:265, 256:345] = True  # the stroke with its round ends
    assert (mask_of(d, cut) | away == whole | away).all()  # nothing else of the thing went
    other = photo(tmp_path / "in" / "tab_1_S.jpg", A_SIZE, [blob], seed=5)
    job2 = create_pair_job(settings, a=str(other), b=str(other), seq="two")
    row2 = paint(settings, settings.root / job2["root"], job2, 0, down(blob))
    assert row2["made_by"]["engine"] == "grabcut"
    with pytest.raises(StudioError, match="no table"):
        paint(settings, settings.root / job2["root"], job2, 0, down(blob), "blue", engine="elements")


def turned_jpeg(path: Path, upright: np.ndarray[Any, Any]) -> None:
    """A JPEG that holds the picture lying on its side with an EXIF orientation of 6, as a phone writes one."""
    ok, buf = cv2.imencode(".jpg", np.rot90(upright, 1), [cv2.IMWRITE_JPEG_QUALITY, 95])
    assert ok
    tiff = b"II*\x00\x08\x00\x00\x00" + struct.pack("<HHHIHHI", 1, 0x0112, 3, 1, 6, 0, 0)
    app1 = b"Exif\x00\x00" + tiff
    data = buf.tobytes()
    path.write_bytes(data[:2] + b"\xff\xe1" + struct.pack(">H", len(app1) + 2) + app1 + data[2:])


def test_a_turned_photo_is_marked_in_its_upright_pixels(client: Client, settings: Settings, tmp_path: Path) -> None:
    """Mutation: the script reading with IMREAD_IGNORE_ORIENTATION (the mask is then 400×600 and beside the thing)."""
    a = photo(tmp_path / "in" / "up.jpg", B_SIZE, [B_BLOB])
    im = cv2.imread(str(a))
    assert im is not None
    turned_jpeg(tmp_path / "in" / "turned.jpg", im)
    job = create_pair_job(settings, a=str(tmp_path / "in" / "turned.jpg"), b=str(a), seq="two")
    assert client.get(f"/api/jobs/{job['id']}/marks")[1]["photos"][0]["size"] == [*B_SIZE]
    d = settings.root / job["root"]
    row = paint(settings, d, job, 0, down(B_BLOB), size=[*B_SIZE])
    assert [row["image"]["w"], row["image"]["h"]] == [*B_SIZE]
    assert iou(mask_of(d, row), ellipse(B_SIZE, B_BLOB)) > 0.9


# ------------------------------------------------------------------ the rows: colours, partners, refusals


def test_the_same_colour_on_the_other_photo_is_the_partner(
    client: Client, settings: Settings, pair: tuple[Path, Json]
) -> None:
    """Mutation: _link comparing the label in place of the colour; an edit that links nothing anew; an id used twice."""
    d, job = pair
    base = f"/api/jobs/{job['id']}/marks"
    a = paint(settings, d, job, 0, down(A_BLOB), label="a coat", meaning="must not move")
    assert a["partner"] is None
    b = paint(settings, d, job, 1, down(B_BLOB))
    assert (b["partner"], b["label"], b["meaning"]) == ("m1", "a coat", "must not move")  # the colour's own words
    assert [m["partner"] for m in load(settings, d, job)] == ["m2", "m1"]
    code, body, _ = client.post(f"{base}/m2", {"colour": "blue", "label": "a sofa", "meaning": "becomes"})
    assert code == 200 and (body["mark"]["colour"], body["mark"]["label"]) == ("blue", "a sofa")
    assert [m["partner"] for m in body["marks"]] == [None, None] and body["mark"]["rev"] == 1
    code, body, _ = client.post(f"{base}/m2/remove")
    assert code == 200 and [m["id"] for m in body["marks"]] == ["m1"] and not (d / b["mask"]).exists()
    assert paint(settings, d, job, 1, down(B_BLOB))["id"] == "m3"


def test_a_colour_is_one_mark_on_a_picture(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: the check left out of save_mark, or of edit_mark (blue then moves onto red's photo as red)."""
    d, job = pair
    paint(settings, d, job, 0, down(A_BLOB))
    with pytest.raises(StudioError) as e:
        paint(settings, d, job, 0, down(A_BLOB))
    assert e.value.code == 409 and e.value.extra == {"field": "colour", "mark": "m1"}


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"on": {"kind": "photo", "index": 2}}, "on"),
        ({"on": {"kind": "photo", "role": "C"}}, "on"),
        ({"on": {"kind": "draft", "name": "x"}}, "on"),
        ({"on": None}, "on"),
        ({"colour": "amber"}, "colour"),
        ({"meaning": "moves"}, "meaning"),
        ({"label": "x" * 201}, "label"),
        ({"tool": "lasso"}, "tool"),
        ({"engine": "sam"}, "engine"),
        ({"tolerance": 0}, "tolerance"),
        ({"strokes": []}, "strokes"),
        ({"strokes": [{"pts": [[1, 2]]}]}, "strokes"),
        ({"strokes": [{"pts": [[1]], "r": 3}]}, "strokes"),
        ({"strokes": [{"pts": [[float("nan"), 1]], "r": 3}]}, "strokes"),
        ({"strokes": [{"pts": [[1, 1], [2, 2]], "tool": "polygon"}]}, "strokes"),
        ({"strokes": [{"pts": [[5000, 5000]], "r": 3}]}, "strokes"),
        ({"size": [300, 200]}, "size"),
        ({"frames": 3}, "frames"),
    ],
)
def test_a_bad_stroke_is_refused_by_its_field_and_stores_nothing(
    client: Client, pair: tuple[Path, Json], body: Json, field: str
) -> None:
    """Mutation: any one of the checks left out; `size` compared with nothing (points of the reduced picture on the
    screen would then land in the photo's corner)."""
    d, job = pair
    client.get(f"/api/jobs/{job['id']}/photo/0.jpg")  # the page has opened the photo, so its size is on disk
    good = {"on": {"kind": "photo", "index": 0}, "colour": "red", "strokes": [down(A_BLOB)]}
    code, answer, _ = client.post(f"/api/jobs/{job['id']}/marks", good | body)
    assert (code, answer.get("field")) == (400, field), answer
    assert not (d / "marks" / "marks.json").exists() and not list((d / "marks").glob("m1*"))


def test_a_selection_that_finds_nothing_leaves_the_mark_as_it_was(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: the row written before the child has answered."""
    d, job = pair
    row = paint(settings, d, job, 0, down(A_BLOB))
    everything = stroke(0, 200, 600, 200, 400, no=True)
    with pytest.raises(StudioError, match="nothing is left") as e:
        save_mark(settings, d, job, {"mark": "m1", "strokes": [everything]}, no_frames)
    assert e.value.code == 409
    assert read_json(d / "marks" / "marks.json")["marks"] == [row] and (d / row["mask"]).is_file()
    assert {p.name for p in (d / "marks").iterdir()} == {"marks.json", "m1_r1.png", "m1_r1.json"}


def test_a_photo_that_changed_takes_no_mark_and_an_old_mark_is_stale(
    settings: Settings, pair: tuple[Path, Json]
) -> None:
    """Mutation: the sha256 of the file not compared with the job's; load() without `stale`; stale marks still read."""
    d, job = pair
    paint(settings, d, job, 0, down(A_BLOB))
    a = Path(job["inputs"][0]["path"])
    photo(a, A_SIZE, [A_BLOB], seed=9)
    with pytest.raises(StudioError, match="changed since this job") as e:
        paint(settings, d, job, 0, down(A_BLOB), "blue")
    assert e.value.code == 409
    now = {**job, "inputs": [{**job["inputs"][0], "sha256": sha256_file(a)}, job["inputs"][1]]}
    assert [m["stale"] for m in load(settings, d, now)] == [True]
    out = set_by(settings, d, now)
    assert out["changes"] == [] and out["notes"][0]["text"] == MARK_HINTS["marks.stale"]["what"]
    assert marks_for_request(settings, d, now) == {"marks": [], "overlays": []}


def test_a_not_this_stroke_cuts_near_itself_in_a_grown_region(settings: Settings, tmp_path: Path) -> None:
    """The same without a table, on a thing of two colours, a blue half over a red one: grabcut learns the red of the
    small cut as background and gives the whole red half up (22,761 px to 11,793). Mutation: the region of all strokes
    taken as it comes."""
    a = photo(tmp_path / "in" / "a.jpg", A_SIZE, [])
    im = cv2.imread(str(a))
    assert im is not None
    cv2.rectangle(im, (260, 60), (340, 200), (150, 60, 30), -1)
    cv2.rectangle(im, (260, 200), (340, 340), BLOB, -1)
    cv2.imwrite(str(a), im, [cv2.IMWRITE_JPEG_QUALITY, 95])
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    d = settings.root / job["root"]
    before = mask_of(d, paint(settings, d, job, 0, stroke(300, 80, 300, 230, 6)))
    row = save_mark(settings, d, job, {"mark": "m1", "strokes": [stroke(280, 250, 320, 250, 8, no=True)]}, no_frames)
    after = mask_of(d, row)
    far = np.ones_like(before)
    far[250 - 26 : 250 + 26, 280 - 26 : 320 + 26] = False  # the stroke, and twice its radius beside it
    assert row["made_by"]["engine"] == "grabcut" and not after[244:256, 280:320].any()
    assert (after[far] == before[far]).all() and after.sum() > 0.8 * before.sum()


def test_a_region_far_larger_than_its_stroke_is_named(settings: Settings, pair: tuple[Path, Json]) -> None:
    """The critique's finding 15. Mutation: the bar left out, a click measured by its dot, or a drawn shape."""
    d, job = pair
    small = paint(settings, d, job, 0, stroke(300, 165, 300, 235, 3))  # 0.2 % of the photo, for a thing of 3.7 %
    assert small["too_much"] is True and small["area_share"] > 0.03
    assert paint(settings, d, job, 0, down(A_BLOB), "blue")["too_much"] is False
    assert paint(settings, d, job, 1, {"pts": [[200, 330]], "r": 2, "tool": "click"})["too_much"] is False
    box = {"pts": [[10, 10], [400, 300]], "tool": "box", "r": 0}
    assert paint(settings, d, job, 1, box, "blue")["too_much"] is False


def developer(size: Sequence[int], calls: list[Json]) -> Any:
    """`run_child` with a stand-in for `develop`: this venv holds no reader of HEIC files. The other commands run."""
    real = marks_module.run_child

    def run(settings: Settings, command: str, request: Json, file: Path | None = None) -> tuple[Json, list[str]]:
        if command != "develop":
            return real(settings, command, request, file)
        calls.append(request)
        photo(settings.root / request["out"], size, [A_BLOB])
        return {"size": list(size)}, ["python", "select_region.py", "develop", "-"]

    return run


def test_a_heic_photo_takes_marks_on_a_jpeg_of_all_its_pixels(
    client: Client, settings: Settings, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The critique's finding 16. The points are the photo's own pixels, the row names the photo's own bytes, and the
    page gets its picture. Mutation: a JPEG made anew per stroke, the row's sha256 of the JPEG, or the size left
    null."""
    a = tmp_path / "in" / "a.heic"
    a.parent.mkdir()
    a.write_bytes(b"\x00\x00\x00\x18ftypheic a picture that the main venv reads")
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    d, url = settings.root / job["root"], f"/api/jobs/{job['id']}"
    calls: list[Json] = []
    assert client.get(f"{url}/photo/0.jpg")[0] == 404
    monkeypatch.setattr(marks_module, "run_child", developer(A_SIZE, calls))
    v = client.get(f"{url}/marks")[1]
    assert [p["size"] for p in v["photos"]] == [list(A_SIZE), list(A_SIZE)]
    assert client.get(f"{url}/photo/0.jpg")[0] == 200
    row = paint(settings, d, job, 0, down(A_BLOB), size=list(A_SIZE))
    assert iou(mask_of(d, row), ellipse(A_SIZE, A_BLOB)) > 0.9 and mask_of(d, row).shape[::-1] == A_SIZE
    assert row["image"]["sha256"] == job["inputs"][0]["sha256"] and not load(settings, d, job)[0]["stale"]
    assert len(calls) == 2 and calls[0]["photo"] == job["inputs"][0]["link"]


def test_a_developed_size_that_the_job_does_not_know_is_refused(
    settings: Settings, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The size the tools measured stands in the job for some flows (`native`). Mutation: the comparison left out: a
    photo developed lying on its side would take every mark beside its thing."""
    a = tmp_path / "in" / "a.dng"
    a.parent.mkdir()
    a.write_bytes(b"raw")
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    job["inputs"][0]["native"] = [A_SIZE[1], A_SIZE[0]]
    monkeypatch.setattr(marks_module, "run_child", developer(A_SIZE, []))
    with pytest.raises(StudioError, match="develops to 600×400 px here, and the job holds it as 400×600 px") as e:
        paint(settings, settings.root / job["root"], job, 0, down(A_BLOB))
    assert e.value.code == 409


def test_a_heic_photo_that_cannot_be_developed_is_refused_with_the_reason(settings: Settings, tmp_path: Path) -> None:
    """Mutation: an error of the reader let out (the child then ends with a traceback and a 500)."""
    a = tmp_path / "in" / "a.heic"
    a.parent.mkdir()
    a.write_bytes(b"\x00\x00\x00\x18ftypheic not a picture")
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    with pytest.raises(StudioError, match=r"A\.heic could not be developed") as e:
        paint(settings, settings.root / job["root"], job, 0, down(A_BLOB))
    assert e.value.code == 409


# ------------------------------------------------------------------ where a pixel lies


def test_a_known_point_lands_on_the_pairs_canvas() -> None:
    """By hand: A is 4000×3000 and B 2000×3000, so the canvas has B's shape, 1280×1920 at 1920 px. A is scaled by
    1920/3000 = 0.64 to 2560×1920 and cut by (2560 - 1280) / 2 = 640 on the left; B by 0.64 to the whole canvas. The
    centre of A's pixel (2000, 1500) is 2000.5 × 0.64 - 0.5 - 640 = 639.82. Mutation: the offset not halved, the ratio
    of A, or no half pixel."""
    a, b = sp.covers((4000, 3000), (2000, 3000), 1920, "finish")
    assert a.size == b.size == (1280, 1920) and (a.ox, a.oy, b.ox, b.oy) == (640, 0, 0, 0)
    assert a.to_canvas((2000, 1500)) == pytest.approx((639.82, 959.82)) and a.to_photo(a.to_canvas((7, 9))) == (
        pytest.approx((7, 9))
    )
    assert a.corners() == [[1000.0, 0.0], [3000.0, 0.0], [3000.0, 3000.0], [1000.0, 3000.0]]
    assert sp.common_canvas((4000, 3000), (2000, 3000), 480, "finish") == (320, 480)
    assert sp.common_canvas((4000, 3000), (2001, 3001), 0, "common") == (2000, 3000)  # even, never enlarged
    assert sp.cover((640, 480), (640, 480)) == sp.Cover(1.0, 1.0, 0, 0, (640, 480))


IMAGES = [{"w": 4000, "h": 3000, "sha256": "a" * 64}, {"w": 2000, "h": 3000, "sha256": "b" * 64}]
TWO = {"inputs": [{"role": "A", "sha256": "a" * 64}, {"role": "B", "sha256": "b" * 64}]}


def test_one_string_of_points_serves_every_size_and_canvas() -> None:
    """Mutation: anchors_for_run scaling the 1920 px string to 480 with one factor (the `common` canvas cuts another
    part), or taking a string of another job's photos."""
    text = sp.anchors_text(IMAGES, [((2000, 1500), (1000, 1500)), ((2000, 0), None), (None, (0, 2999))])
    assert text == "A=4000x3000@aaaaaaaa B=2000x3000@bbbbbbbb: 2000,1500,1000,1500; 2000,0,=; =,0,2999"
    full = sp.anchors_for_run(text, TWO, 1920, "finish").split(";")
    assert full[0] == "639.8,959.8,639.8,959.8" and full[1] == "639.8,-0.2,639.8,-0.2"
    assert full[2] == "-0.2,1919.2,-0.2,1919.2"
    assert sp.anchors_for_run(text, TWO, 480, "finish").split(";")[0] == "159.6,239.6,159.6,239.6"
    assert sp.anchors_for_run("1,2,3,4;5,6,7,8;9,10,11,12", TWO, 480, "finish") == "1,2,3,4;5,6,7,8;9,10,11,12"
    assert sp.anchors_for_run("", TWO, 480, "finish") == ""
    with pytest.raises(StudioError, match="other photos") as e:
        other = [{"role": "A", "sha256": "b" * 64}, {"role": "B", "sha256": "a" * 64}]
        sp.anchors_for_run(text, {"inputs": other}, 480, "finish")
    assert e.value.code == 409
    with pytest.raises(StudioError, match="is not ax,ay,bx,by"):
        sp.anchors_for_run(text + "; 1,2", TWO, 480, "finish")


SHRINK = 0.9
PREP: Json = {
    "sources": [
        {"native": [1200, 1600], "scaled": [600, 800]},
        {"native": [1200, 1600], "scaled": [600, 800]},
        {"native": [1200, 1600], "scaled": [600, 800]},
    ],
    "reference": 0,
    "reference_size": [600, 800],
    "crop": [20, 10, 580, 770],
    "canvas": [560, 760],
    "frames": [
        {"method": "reference", "trusted": True, "scale_to_canvas": 1.0},
        # prep shrinks a still by 0.9 first and stores the map of the shrunk one: a shift by (30, 40)
        {"scale_to_canvas": SHRINK, "H_to_canvas": [[1, 0, 30], [0, 1, 40], [0, 0, 1]], "trusted": True},
        # a still enlarged by 1.05 is not shrunk first: the map holds the scale itself
        {"scale_to_canvas": 1.05, "H_to_canvas": [[1.05, 0, -5], [0, 1.05, 3], [0, 0, 1]], "trusted": True},
    ],
}
"""A registration by hand: the photos are 1200×1600, scaled to 600×800, then mapped and cut by (20, 10)."""


def test_a_known_point_lands_on_the_loops_canvas() -> None:
    """The centre of the pixel (599.5, 799.5) of a photo is (300, 400) in edge pixels of the scaled still. Still 0 loses
    the crop's corner, still 1 is shrunk by 0.9 and moved first, still 2 is scaled by its map. Mutation: the 0.9 left
    out for still 1, or applied to still 2 again."""
    at = [sp.still_on(PREP, i) for i in range(3)]
    p = (599.5, 799.5)
    got = [s.to_canvas(p) for s in at if s]
    assert got[0] == pytest.approx((299.5 - 20, 399.5 - 10))
    assert got[1] == pytest.approx((269.5 + 30 - 20, 359.5 + 40 - 10))
    assert got[2] == pytest.approx((299.5 * 1.05 - 5 - 20, 399.5 * 1.05 + 3 - 10))
    for s in at:
        assert s is not None and s.to_photo(s.to_canvas((123.0, 456.0))) == pytest.approx((123.0, 456.0))
    first = at[0]
    assert first is not None and first.corners() == [[40.0, 20.0], [1160.0, 20.0], [1160.0, 1540.0], [40.0, 1540.0]]
    assert sp.still_on({"frames": [{}], "canvas": [1, 1]}, 0) is None and sp.still_on(PREP, 3) is None


# ------------------------------------------------------------------ a pair


def rows_of(text: str) -> list[list[float]]:
    return [[float(v) for v in r.split(",")] for r in text.split(";")]


def test_two_marks_of_one_colour_give_matched_points_that_a_run_reads(
    settings: Settings, pair: tuple[Path, Json]
) -> None:
    """The run's own argv holds the points on its own canvas, at 480 and at 1920 px, on the two ellipses' centres and
    sides; they do not lie on one line. Mutation: the row of B's point taken from A; the short axis left out (the rows
    then lie on one line and the picture is crushed onto it); argv_render passing the knob as it is."""
    d, job = pair
    paint(settings, d, job, 0, down(A_BLOB), size=[*A_SIZE])
    alone = set_by(settings, d, job)
    assert alone["changes"] == [] and alone["notes"][0]["marks"] == ["m1"]
    paint(settings, d, job, 1, down(B_BLOB), size=[*B_SIZE])
    out = set_by(settings, d, job)
    (c,) = out["changes"]
    assert {k: c[k] for k in ("target", "stage", "key", "from", "by", "mark")} == {
        "target": "knob", "stage": "render", "key": "anchors", "from": "", "by": "marks", "mark": "m1",
    }  # fmt: skip
    assert "5 matched points" in c["why"] and out["notes"][0] == {"text": c["why"], "marks": ["m1", "m2"], "used": True}
    add_changes(settings, d, job, {"changes": out["changes"], "by": "marks"}, coerce)  # the shape section 2 takes
    stage = stage_def("pair", "render")
    # the canvas keeps x 150 to 450 of A: its ellipse stands at (150, 200) of 300×400, B's at (200, 330) of 450×600
    for long, k in ((200, 0.5), (400, 1.0)):
        knobs = coerce(stage, {"anchors": c["to"], "draft": long})
        argv = argv_for(settings, FLAGS, stage, d, job, knobs, d / "stages" / "x")[0]
        rows = rows_of(argv[argv.index("--anchors") + 1])
        assert len(rows) == 5
        assert rows[0][:2] == pytest.approx((150 * k, 200 * k), abs=3)
        assert rows[0][2:] == pytest.approx((200 / 1.5 * k, 330 / 1.5 * k), abs=3)
        assert np.linalg.matrix_rank(np.array(rows)[:, :2] - rows[0][:2], tol=5) == 2
        lo, hi = min(r[3] for r in rows), max(r[3] for r in rows)
        assert hi - lo == pytest.approx(160 / 1.5 * k, rel=0.12)  # B's own height, so the size travels too
    assert set_by(settings, d, job)["changes"] == []  # it is set, so nothing is asked twice


def test_must_not_move_gives_points_that_keep_their_place(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: the ring's points written as A's pixels on both sides (the two photos' pixels are not one place)."""
    d, job = pair
    paint(settings, d, job, 1, down(B_BLOB), meaning="must not move")
    # no file states photo A's size yet, and a caller that measures nothing gets the reason
    assert [n["text"] for n in changes_from_marks(settings, d, job)["notes"]] == [
        MARK_HINTS["marks.unread_photo"]["what"]
    ]
    out = set_by(settings, d, job)
    (c,) = out["changes"]
    assert c["to"].count("=,") == 9
    rows = rows_of(sp.anchors_for_run(c["to"], job, 400, "finish"))
    assert all(r[:2] == r[2:] for r in rows) and rows[0][:2] == pytest.approx((200 / 1.5, 330 / 1.5), abs=3)
    assert "keep their place" in c["why"]


def test_points_that_turn_the_picture_over_are_not_offered(settings: Settings, tmp_path: Path) -> None:
    """Two things that trade places. Mutation: the limit left out: the pair flow would get points that fold it."""
    left, right = (90, 200, 40, 60), (510, 200, 40, 60)
    a = photo(tmp_path / "in" / "a.jpg", A_SIZE, [left, right])
    job = create_pair_job(settings, a=str(a), b=str(a), seq="two")
    d = settings.root / job["root"]
    for colour, (p, q) in {"red": (left, right), "blue": (right, left)}.items():
        paint(settings, d, job, 0, down(p), colour)
        paint(settings, d, job, 1, down(q), colour)
    out = set_by(settings, d, job)
    assert out["changes"] == [] and "fold the picture" in out["notes"][0]["text"] and not out["notes"][0]["used"]


def test_a_whole_photo_that_goes_into_a_window_is_no_morph(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: WHOLE at 1 with a strict comparison left out of _matched: the pair would get points that shrink the
    whole picture into the window."""
    d, job = pair
    paint(settings, d, job, 0, [], tool="whole")
    paint(settings, d, job, 1, down(B_BLOB))
    out = set_by(settings, d, job)
    assert out["changes"] == [] and MARK_HINTS["marks.whole_pair"]["what"] in [n["text"] for n in out["notes"]]


def test_a_preset_that_moves_nothing_is_said(settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: STILL_PRESETS empty."""
    d, job = pair
    for i, b in enumerate((A_BLOB, B_BLOB)):
        paint(settings, d, job, i, down(b))
    knob = {"target": "knob", "stage": "render", "key": "preset", "from": "morph", "to": "iris"}
    add_changes(settings, d, job, {"changes": [knob]}, coerce)
    assert any("iris moves nothing" in n["text"] for n in set_by(settings, d, job)["notes"])


# ------------------------------------------------------------------ a loop

STILLS = [(500, 700, 90, 140), (560, 760, 90, 140)]


@pytest.fixture
def loop(settings: Settings, tmp_path: Path) -> tuple[Path, Json]:
    """A loop job of two 1200×1600 stills with a red ellipse that moves, its registration written by hand (PREP: still 0
    is the canvas, still 1 is shrunk by 0.9 and moved), and the plan tiny_a1 as its base."""
    folder = tmp_path / "Two Stills"
    for i, b in enumerate(STILLS):
        photo(folder / f"IMG_{i}.jpg", (1200, 1600), [b], seed=i)
    job = create_job(settings, "loop", folder=str(folder), seq="tiny")
    d = settings.root / job["root"]
    write_json(
        prep_dir(settings, job) / "prep.json", {**PREP, "frames": PREP["frames"][:2], "sources": PREP["sources"][:2]}
    )
    write_json(d / "work.json", {"base": {"plan": "frozen:tiny_a1"}, "pending": []})
    return d, job


def by_path(out: Json) -> dict[str, Any]:
    return {c.get("path") or c["key"]: c["to"] for c in out["changes"]}


def test_a_loops_marks_become_matched_points_of_the_leg(settings: Settings, loop: tuple[Path, Json]) -> None:
    """The plan goes 0, rife to 1, hold, dissolve to 0. The rife leg gets a `through` and one entry whose first rows are
    the ellipse on the canvas of the registration, and the border held; the dissolve reads no marks and says so. The
    changes pass the strict check of jobs/changes.py. Mutation: still 1's 0.9 left out; the border rows left out; the
    step's own index used in place of the timeline's."""
    d, job = loop
    for i, b in enumerate(STILLS):
        paint(settings, d, job, i, down(b, 20))
    out = set_by(settings, d, job)
    got = by_path(out)
    assert list(got) == ["/timeline/1/through", "/timeline/1/leg_anchors"] and got["/timeline/1/through"] == []
    (entry,) = got["/timeline/1/leg_anchors"]
    left, right, top = entry["pairs"][:3]
    # still 0: (500, 700) → 250, 350 scaled → less the crop (20, 10)
    # still 1: (560, 760) → 280, 380 scaled → 252, 342 shrunk → + (30, 40), less the crop
    assert ((left[0] + right[0]) / 2, left[1]) == pytest.approx((230, 340), abs=2)
    assert ((left[2] + right[2]) / 2, left[3]) == pytest.approx((262, 372), abs=2)
    assert right[0] - left[0] == pytest.approx(90, rel=0.08) and right[2] - left[2] == pytest.approx(81, rel=0.08)
    assert top[1] == pytest.approx(340 - 70, abs=5)  # a hundredth of the region in
    held = [r for r in entry["pairs"] if r[:2] == r[2:]]
    assert len(held) == 8 and [0.0, 0.0, 0.0, 0.0] in held and [559.0, 759.0, 559.0, 759.0] in held
    assert any("Step 3 is a dissolve" in n["text"] for n in out["notes"])
    view = add_changes(settings, d, job, {"changes": out["changes"], "by": "marks"}, coerce)
    assert view["effective"]["plan"]["timeline"][1]["leg_anchors"] == [entry]
    assert set_by(settings, d, job)["changes"] == []


def plan_with(settings: Settings, d: Path, steps: list[Json]) -> None:
    write_json(d / "plans" / "p.json", {**FROZEN_PLAN, "timeline": [{"key": 0, "hold": 3}, *steps]})
    write_json(d / "work.json", {"base": {"plan": "job:p"}, "pending": []})


def test_the_leg_back_reads_the_points_the_other_way_round(settings: Settings, loop: tuple[Path, Json]) -> None:
    """Mutation: the leg back given the leg out's rows."""
    d, job = loop
    plan_with(settings, d, [{"to": 1, "n": 4, "method": "rife"}, {"to": 0, "n": 4, "method": "rife"}])
    for i, b in enumerate(STILLS):
        paint(settings, d, job, i, down(b, 20))
    got = by_path(set_by(settings, d, job))
    (out,), (back,) = got["/timeline/1/leg_anchors"], got["/timeline/2/leg_anchors"]
    assert out["pairs"][0][:2] == back["pairs"][0][2:] and out["pairs"][0][2:] == back["pairs"][0][:2]


def test_a_chain_keeps_its_other_legs(settings: Settings, loop: tuple[Path, Json]) -> None:
    """A chain 0, 1, 0: both legs hold the pair; the entry of a leg between other stills stays as it is. Mutation: the
    list built afresh, with one entry for a chain of two legs (loop_seq.py refuses the count)."""
    d, job = loop
    prep = {**PREP}
    write_json(prep_dir(settings, job) / "prep.json", prep)
    third = photo(d.parent / "third.jpg", (1200, 1600), [(300, 300, 60, 60)])
    job["inputs"].append({"name": "third.jpg", "path": str(third), "sha256": sha256_file(third)})
    step = {"to": 2, "through": [1], "n": 9, "method": "rife", "leg_anchors": [None, [[1, 2, 3, 4]] * 3]}
    plan_with(settings, d, [step])
    for i, b in enumerate(STILLS):
        paint(settings, d, job, i, down(b, 20))
    got = by_path(set_by(settings, d, job))
    entries = got["/timeline/1/leg_anchors"]
    assert list(got) == ["/timeline/1/leg_anchors"] and len(entries) == 2
    assert len(entries[0]["pairs"]) == 13
    # still 1 to still 2: the red thing stands on still 1 only, so it slides out there
    assert set(entries[1]) == {"pairs", "sigma", "soft_a", "gain_slide"}


def test_two_unlike_things_are_followed_on_average(settings: Settings, loop: tuple[Path, Json]) -> None:
    """Other labels: no exact points, `soft` rows with a sigma of 110. Mutation: _alike ignoring the labels."""
    d, job = loop
    for i, b in enumerate(STILLS):
        paint(settings, d, job, i, down(b, 20), label=("a hat", "a lamp")[i])
    (entry,) = by_path(set_by(settings, d, job))["/timeline/1/leg_anchors"]
    assert len(entry["soft"]) == 5 and entry["sigma"] == 110 and 0.3 <= entry["gain"] <= 1
    assert all(r[:2] == r[2:] for r in entry["pairs"]) and "soft_a" not in entry


def test_a_colour_on_one_still_slides_out_or_in(settings: Settings, loop: tuple[Path, Json]) -> None:
    """Still 0's red thing leaves by the nearest edge (left), still 1's blue one comes from there. Mutation: soft_a and
    soft_b swapped, or a row that ends inside the frame."""
    d, job = loop
    paint(settings, d, job, 0, down(STILLS[0], 20), "red")
    paint(settings, d, job, 1, down(STILLS[1], 20), "blue")
    out = set_by(settings, d, job)
    (entry,) = by_path(out)["/timeline/1/leg_anchors"]
    assert len(entry["soft_a"]) == len(entry["soft_b"]) == 5
    assert all(r[2] < -40 and r[3] == r[1] for r in entry["soft_a"] + entry["soft_b"])
    assert entry["soft_a"][0][:2] == pytest.approx((230, 340), abs=2)
    assert "slides out of the frame" in out["changes"][-1]["why"] and "slides into it" in out["changes"][-1]["why"]


def test_must_not_move_gives_the_registration_a_box(settings: Settings, loop: tuple[Path, Json]) -> None:
    """The box is in still 0's pixels at the registration's size, before the crop: half of the photo's. From still 1 it
    goes through both maps: ((560 / 2) × 0.9 + 30, (760 / 2) × 0.9 + 40) = (282, 382). Mutation: the photo's full pixels
    written, or the crop's corner taken off."""
    d, job = loop
    paint(settings, d, job, 0, down(STILLS[0], 20), meaning="must not move")
    out = set_by(settings, d, job)
    (c,) = out["changes"]
    assert (c["stage"], c["key"], c["from"]) == ("registration", "lock_window", "")
    box = [int(v) for v in c["to"].split(",")]
    assert box == pytest.approx([(500 - 90) / 2, (700 - 140) / 2, (500 + 90) / 2, (700 + 140) / 2], abs=3)
    add_changes(settings, d, job, {"changes": out["changes"], "by": "marks"}, coerce)
    paint(settings, d, job, 1, down(STILLS[1], 20), "blue", meaning="must not move")
    second = by_path(set_by(settings, d, job))["lock_window"].split(";")[1]
    x0, y0, x1, y1 = (int(v) for v in second.split(","))
    assert ((x0 + x1) / 2, (y0 + y1) / 2) == pytest.approx((282, 382), abs=3)


def test_a_place_that_must_not_move_is_held_in_the_leg_too(settings: Settings, loop: tuple[Path, Json]) -> None:
    """Mutation: the ring left out of the leg's rows; the note that the registration comes first left out."""
    d, job = loop
    for i, b in enumerate(STILLS):
        paint(settings, d, job, i, down(b, 20))
    box = {"pts": [[900, 1200], [1000, 1300]], "tool": "box"}
    paint(settings, d, job, 0, box, "blue", meaning="must not move")
    out = set_by(settings, d, job)
    (entry,) = by_path(out)["/timeline/1/leg_anchors"]
    held = [r for r in entry["pairs"] if r[:2] == r[2:]]
    assert len(held) == 8 + 9 and any(math.dist(r[:2], (950 / 2 - 20, 1250 / 2 - 10)) < 2 for r in held)
    assert out["notes"][-1]["text"] == MARK_HINTS["marks.registration_first"]["what"]


def test_only_this_changes_gives_the_leg_a_box_of_its_own(settings: Settings, loop: tuple[Path, Json]) -> None:
    """In shares of the canvas, a box he set elsewhere kept. On a chain it sets nothing and says so. Mutation: px in
    place of shares, or the old list replaced whole."""
    d, job = loop
    mine = {"box": [0.8, 0.8, 0.9, 0.9], "ease": "snap"}
    plan_with(settings, d, [{"to": 1, "n": 4, "method": "rife", "local": [mine]}])
    paint(settings, d, job, 0, down(STILLS[0], 20), meaning="only this changes")
    out = set_by(settings, d, job)
    local = by_path(out)["/timeline/1/local"]
    assert local[0] == mine and local[1]["ease"] == "snap"
    assert local[1]["box"] == pytest.approx(
        [185 / 560 - 0.01, 270 / 760 - 0.01, 275 / 560 + 0.01, 410 / 760 + 0.01], abs=0.01
    )
    add_changes(settings, d, job, {"changes": out["changes"], "by": "marks"}, coerce)
    assert set_by(settings, d, job)["changes"] == []
    plan_with(settings, d, [{"to": 1, "n": 4, "method": "rife", "through": []}])
    out = set_by(settings, d, job)
    assert out["changes"] == [] and "is a chain" in out["notes"][0]["text"]


def test_a_loop_says_what_it_still_needs(settings: Settings, loop: tuple[Path, Json]) -> None:
    """Mutation: a missing registration or plan answered with an error or with an empty list of notes."""
    d, job = loop
    paint(settings, d, job, 0, down(STILLS[0], 20))
    write_json(d / "work.json", {"base": {"plan": None}, "pending": []})
    assert [n["text"] for n in set_by(settings, d, job)["notes"]] == [MARK_HINTS["marks.no_plan"]["what"]]
    write_json(prep_dir(settings, job) / "prep.json", {"canvas": [10, 10], "frames": [{}, {}]})
    assert [n["text"] for n in set_by(settings, d, job)["notes"]] == [MARK_HINTS["marks.no_map"]["what"]]
    (prep_dir(settings, job) / "prep.json").unlink()
    assert [n["text"] for n in set_by(settings, d, job)["notes"]] == [MARK_HINTS["marks.no_prep"]["what"]]


# ------------------------------------------------------------------ a before and an after, a frame, the director


def test_an_align_jobs_marks_become_its_annotations(client: Client, settings: Settings, tmp_path: Path) -> None:
    """The outline (24 corners at most) and the box go through the flow's own route and its check; a box he drew by hand
    stays, his older outline goes, and the match is set to surface. Mutation: the whole list built from the marks only;
    the outline handed on with all its corners; keep read on photo A."""
    a = photo(tmp_path / "in" / "a.jpg", A_SIZE, [A_BLOB])
    b = photo(tmp_path / "in" / "b.jpg", B_SIZE, [B_BLOB])
    job = create_pair_job(settings, a=str(a), b=str(b), seq="two", flow="align")
    d = settings.root / job["root"]
    hand = [
        {
            "still": "A",
            "kind": "polygon",
            "role": "subject",
            "pts": [[1, 1], [9, 1], [9, 9]],
            "image": {"w": 600, "h": 400},
        },
        {"still": "B", "kind": "box", "role": "keep", "pts": [[5, 5], [50, 50]], "image": {"w": 450, "h": 600}},
    ]
    assert client.post(f"/api/jobs/{job['id']}/annotations", {"annotations": hand})[0] == 200
    subject = paint(settings, d, job, 0, down(A_BLOB), meaning="the subject", label="the wall")
    paint(settings, d, job, 1, down(B_BLOB), "blue", meaning="do not cut")
    paint(settings, d, job, 0, stroke(60, 60, 90, 60), "green", meaning="do not cut", engine="exact")
    out = set_by(settings, d, job)
    code, saved, _ = client.post(f"/api/jobs/{job['id']}/annotations", {"annotations": out["annotations"]})
    assert code == 200, saved
    rows = {r["id"]: r for r in saved["annotations"]}
    assert set(rows) == {"keep_1", "mark_m1", "mark_m2"} and not any(r["stale"] for r in rows.values())
    pts = rows["mark_m1"]["pts"]
    assert 8 <= len(pts) <= 24 and rows["mark_m1"]["label"] == "the wall"
    drawn = np.zeros((400, 600), np.uint8)
    cv2.fillPoly(drawn, [np.int32(pts)], 1)
    assert iou(drawn > 0, mask_of(d, subject)) > 0.95
    x0, y0, x1, y1 = (v for p in rows["mark_m2"]["pts"] for v in p)
    assert (x0, y0, x1, y1) == pytest.approx((150, 250, 251, 411), abs=4)
    assert [(c["stage"], c["key"], c["from"], c["to"]) for c in out["changes"]] == [
        ("align", "mode", "reshot", "surface")
    ]
    assert any(n["text"] == MARK_HINTS["marks.keep_on_after"]["what"] and n["marks"] == ["m3"] for n in out["notes"])
    again = set_by(settings, d, job)["annotations"]
    assert [r["id"] for r in again] == ["keep_1", "mark_m1", "mark_m2"]  # pressed twice, it is there once


def test_fewer_corners_keeps_the_corners_that_carry_the_shape() -> None:
    """Mutation: every k-th point kept instead (a corner of the square is then lost)."""
    square = [[x, 0] for x in range(0, 100)] + [[100, y] for y in range(0, 100)]
    square += [[x, 100] for x in range(100, 0, -1)] + [[0, y] for y in range(100, 0, -1)]
    assert sorted(fewer_corners(square, 4)) == [[0, 0], [0, 100], [100, 0], [100, 100]]
    assert fewer_corners(square[:5]) == square[:5]


def test_a_mark_on_a_frame_of_a_clip_is_a_note_for_the_director(
    client: Client, settings: Settings, registered: tuple[Path, Json]
) -> None:
    """The frame is copied beside the mark, since the decoded frames are a cache; it sets nothing; it goes stale with
    its clip. Mutation: the mark kept on the cache's path; `look here` offered as a change."""
    d, job = registered
    url = f"/api/jobs/{job['id']}"
    code, r, _ = client.post(
        f"{url}/stages/render/run", {"knobs": {"plan": "frozen:tiny_a1", "name": "c1", "draft": 480}}
    )
    assert code == 202
    for _ in range(200):
        if client.get(f"{url}/stages/{r['record']}")[1]["state"] == "done":
            break
        __import__("time").sleep(0.05)
    on = {"kind": "draft", "name": "c1", "frame": 2}
    body = {"on": on, "colour": "pink", "meaning": "look here", "label": "a double hand", "tool": "box"}
    code, a, _ = client.post(f"{url}/marks", body | {"strokes": [{"pts": [[4, 4], [20, 20]]}]})
    assert code == 201, a
    m = a["mark"]
    assert m["on"] == on and m["image"]["md5_mp4"] and m["partner"] is None
    assert (d / "marks" / "frame_draft_c1_f0002.jpg").is_file()
    out = set_by(settings, d, job)
    assert out["changes"] == [] and out["notes"][0]["text"] == MARK_HINTS["marks.look"]["what"]
    (o,) = marks_for_request(settings, d, job)["overlays"]
    assert o["on"] == on and (d / o["file"]).is_file()
    code, a, _ = client.post(
        f"{url}/marks", body | {"on": {**on, "frame": 999}, "strokes": [{"pts": [[4, 4], [20, 20]]}]}
    )
    assert code == 404 and "has no frame 999" in a["error"]
    mj = d / "drafts" / "tiny" / "c1" / "measure.json"
    write_json(mj, {**read_json(mj), "md5_mp4": "0" * 32})
    assert [x["stale"] for x in load(settings, d, job)] == [True]


def test_the_directors_request_gets_the_rows_and_one_picture_per_photo(
    settings: Settings, pair: tuple[Path, Json]
) -> None:
    """Numbers run over the job; the strokes stay out; the picture carries each outline in its colour and a legend, in
    Cyrillic too. Mutation: the numbers restarted per photo, the strokes left in, the colour's channels swapped."""
    d, job = pair
    paint(settings, d, job, 0, down(A_BLOB), label="червоне пальто")
    paint(settings, d, job, 1, down(B_BLOB), label="a sofa")
    paint(settings, d, job, 1, stroke(60, 60, 120, 60, 20), "green", engine="exact")
    got = marks_for_request(settings, d, job)
    assert [(m["n"], m["id"], m["partner"], m["engine"]) for m in got["marks"]] == [
        (1, "m1", "m2", "grabcut"), (2, "m2", "m1", "grabcut"), (3, "m3", None, "exact"),
    ]  # fmt: skip
    assert not any({"strokes", "outline", "stale"} & set(m) for m in got["marks"])
    first, second = got["overlays"]
    assert [x["n"] for x in second["legend"]] == [2, 3] and first["legend"][0]["label"] == "червоне пальто"
    im = cv2.imread(str(settings.root / second["path"]))
    assert im is not None and [im.shape[1], im.shape[0]] == second["size"] and im.shape[0] > 600
    b, g, r = (int(v) for v in im[81, 90])  # the lower edge of the green stroke
    assert g > 120 and g > r + 50 and g > b + 30
    again = marks_for_request(settings, d, job)
    assert again == got and len(list((d / "marks").glob("overlay_*.jpg"))) == 2
    json.dumps(got)


# ------------------------------------------------------------------ the routes and the words


def test_every_marks_route_answers(client: Client, settings: Settings, pair: tuple[Path, Json]) -> None:
    """Mutation: a row dropped from ROUTES, the list spliced after the fallbacks, or `changes` taken for a mark's id."""
    d, job = pair
    base = f"/api/jobs/{job['id']}/marks"
    body = {"on": {"kind": "photo", "role": "B"}, "size": [*B_SIZE], "colour": "red", "strokes": [down(B_BLOB)]}
    code, a, _ = client.post(base, body)
    assert code == 201 and a["mark"]["on"]["index"] == 1 and a["marks"][0]["stale"] is False
    code, a, _ = client.post(base, {"mark": "m1", "strokes": [], "engine": "exact"})  # "not this object"
    assert code == 200 and a["mark"]["made_by"]["engine"] == "exact" and a["mark"]["rev"] == 2
    code, png, h = client.get(f"{base}/m1/mask.png")
    assert code == 200 and h["content-type"] == "image/png" and png == (d / a["mark"]["mask"]).read_bytes()
    code, c, _ = client.get(f"{base}/changes")
    assert code == 200 and set(c) == {"changes", "notes", "annotations"}
    assert client.post(f"{base}/m1", {"label": "x", "rev": 4})[0] == 400
    assert client.post(f"{base}/m1", {"label": "x"})[1]["mark"]["label"] == "x"
    assert client.post(f"{base}/m1/remove")[1] == {"marks": []}
    for path in ("/m1", "/m1/remove"):
        assert client.post(base + path, {})[0] == 404
    assert client.get(f"{base}/m1/mask.png")[0] == 404 and client.post(f"{base}/changes", {})[0] == 404
    assert client.get("/api/jobs/nope/marks")[0] == 404
    assert len(routes_marks.ROUTES) == 6
    assert not [r.name for r in routes_marks.ROUTES if r.name not in HITS]


def test_every_flow_named_by_a_meaning_exists_and_every_sentence_has_a_reader() -> None:
    """Mutation: a meaning whose hint is not in the table, or a sentence no meaning and no code names."""
    src = Path(__file__).resolve().parents[1] / "src" / "reveal_studio"
    code = "".join((src / p).read_text() for p in ("registry/marks.py", "jobs/marks_changes.py", "jobs/marks.py"))
    page = (src / "web/js/marks.js").read_text()
    assert all(m["hint"] in MARK_HINTS for m in MEANINGS)
    mine = [k for k in MARK_HINTS if k.startswith(("mark.", "marks."))]
    assert not [k for k in mine if f'"{k}"' not in code and f"'{k.removeprefix('marks.page_')}'" not in page]


@pytest.mark.skipif(not CHECKER.is_file(), reason=f"the no-slop checker is absent at {CHECKER}")
def test_the_notes_built_with_numbers_pass_the_prose_rules(tmp_path: Path) -> None:
    """Every note the tests above produced: no BLOCK finding at 40 words a sentence. Mutation: a note with a hedge or a
    sentence of 41 words. Run alone, this test has nothing to read and is skipped."""
    texts = sorted(set(NOTES))
    if not texts:
        pytest.skip("run with the whole file: the notes are gathered by the other tests")
    assert len(texts) > 20 and not blocks(tmp_path, texts, 40)
    assert all(t[0].isupper() and t[-1] == "." and ".." not in t for t in texts), texts
