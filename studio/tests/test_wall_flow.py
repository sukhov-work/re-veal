"""The wall stages of the align flow (phase C, decisions 45 to 50, 2026-12-26) on the fake reveal.py and the fake
wall_pairs.py of tests/fakes/: the completed export of a surface alignment, its joint measure, the chip "field
ungraded" and the skeptic's request, the Runner's `keep`, `links` and `scratch`, and the cut pictures over HTTP. The
fake's joints are wall_1's of 2026-11-18. Every assertion names the mutation that turns it red."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, md5_file, read_json, sha256_file, write_json
from reveal_studio.jobs import annotations
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.grades import write_request
from reveal_studio.jobs.records import record_detail, records
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.hints import HINTS
from reveal_studio.runner.argv import argv_for, coerce
from reveal_studio.runner.argv_align import _whole_box
from reveal_studio.runner.process import Runner
from reveal_studio.views import align as av
from reveal_studio.views import finish as fv
from reveal_studio.views.job import job_row, job_view
from reveal_studio.views.render import render_view

from .conftest import FAKES, FLAGS, Client, wait_for, wait_record
from .test_align_flow import LEFT, RIGHT, H, W, align_job, argv_of, draw, go, help_options, outline, tiles

FINISH_FLAGS = {"--out", "--fit", "--before", "--after", "--wall", "--keep", "--progress"}
"""The flags runner/argv_align.py writes for render-after beside the knobs' own."""
MEASURE_FLAGS = {"--out", "--fit", "--before", "--after", "--wall"}
UNUSED = {"--scale", "--no-video"}
"""Options of wall_pairs.py that no stage passes."""
LEFT_ARG = "0,0;32,0;32,48;0,48"


def surface(runner: Runner, d: Path, j: Json, pts: list[list[float]] = LEFT, **knobs: Any) -> Json:
    draw(d, j, pts)
    rec = go(runner, d, j, "align", {"mode": "surface", **knobs})
    assert rec["state"] == "done", rec.get("reason")
    return rec


@pytest.fixture
def wall(settings: Settings, runner: Runner, fixture_pair: str) -> tuple[Path, Json]:
    """An align job with a finished surface alignment."""
    d, j = align_job(settings, fixture_pair)
    surface(runner, d, j)
    return d, j


def completed(settings: Settings, d: Path, j: Json) -> list[Json]:
    rows: list[Json] = av.align_view(settings, d, j)["completed"]
    return rows


def refusal(settings: Settings, d: Path, j: Json, stage: str, knobs: Json) -> tuple[int, str]:
    with pytest.raises(StudioError) as e:
        argv_of(settings, d, j, stage, knobs)
    return e.value.code, str(e.value)


def answer(d: Path, name: str, verdicts: Json) -> None:
    write_json(d / "answers" / name, {"at": "2026-12-26T15:00:00", "candidates": verdicts})


# ---------------------------------------------------------------- the registry


def test_the_wall_stages_say_what_the_runner_and_the_strip_need() -> None:
    """Mutation: `keep` off the completed export (a second run then replaces the first), the measure no branch (it then
    marks later stages stale), or a still among the identity files (its colour profile holds a time) turns this red."""
    f, m, s = (stage_def("align", n) for n in ("finish", "measure", "skeptic"))
    assert (f["title"], f["keep"], f["optional"], f["stale_after"]) == ("completed export", True, True, [])
    assert [k["key"] for k in f["knobs"]] == ["name", "field", "win45"]
    assert {k["key"]: k["default"] for k in f["knobs"]} == {"name": "", "field": 0.0, "win45": ""}
    assert all(k["range"] is None for k in f["knobs"])  # the script's help states none
    assert not [n for n in f["identity"] if n.startswith(("after", "before_aligned"))]
    assert (m["parent"], m["branch"], m["optional"], m["stale_after"]) == ("finish", True, True, [])
    assert "keep" not in m and [k["key"] for k in m["knobs"]] == ["name", "strip"]
    assert (s["kind"], s["terminal"], s["optional"]) == ("request", None, True)


def test_every_chip_and_control_of_the_wall_stages_has_a_hint_row() -> None:
    """Mutation: a chip key renamed in views/finish.py alone turns this red."""
    import re

    named = set(re.findall(r'"(align\.[a-z_]+)"', Path(fv.__file__).read_text()))
    assert named == {"align.field_ungraded", "align.filled_in", "align.cuts_keep_box"}
    keys = {f"control.align_{k}" for k in ("finish_run", "measure_run", "skeptic", "filled")}
    keys |= {f"control.align_view_{k}" for k, *_ in fv.VIEWS}
    assert named | keys <= set(HINTS)


def test_the_fake_scripts_flags_are_the_argvs() -> None:
    """tests/integration/test_wall_pairs_help.py checks the real one. Mutation: a flag the argv writes that the script
    lacks turns this red."""
    p = subprocess.run([sys.executable, str(FAKES / "wall_pairs.py"), "--help"], capture_output=True, text=True)
    knobs = {k["flag"] for n in ("finish", "measure") for k in stage_def("align", n)["knobs"] if k["flag"]}
    assert knobs == {"--field", "--win45", "--strip"}
    assert knobs | FINISH_FLAGS | MEASURE_FLAGS | UNUSED == set(help_options(p.stdout)) - {"--help"}


# ---------------------------------------------------------------- the completed export: before it starts


def test_a_completed_export_needs_a_surface_alignment(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Mutation: the check dropped (the script starts and dies with a traceback), or a strict alignment taken for one,
    turns this red."""
    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    n = len(records(d))
    with pytest.raises(StudioError, match="run the stage `align` in the mode surface first") as e:
        runner.start_stage(d, j, stage_def("align", "finish"), {})
    assert e.value.code == 409 and len(records(d)) == n
    t = tiles(runner, d, j)
    assert (t["finish"]["state"], t["finish"]["detail"]) == ("none", "waits for a surface alignment")
    assert (t["measure"]["detail"], t["skeptic"]["detail"]) == ("waits for a completed export",) * 2
    assert av.align_view(settings, d, j)["judge"] is False
    surface(runner, d, j)
    assert tiles(runner, d, j)["finish"]["detail"] == "optional, not run"


def test_a_completed_export_waits_for_a_running_surface_alignment(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The rerun replaces align/surface/ when it ends, under the script's feet. Mutation: the running record not looked
    at, or a strict run held against it, turns this red."""
    d, j = wall
    monkeypatch.setenv("FAKE_SLOW", "align=1.5")
    rec = runner.start_stage(d, j, stage_def("align", "align"), {"mode": "surface"})
    assert refusal(settings, d, j, "finish", {}) == (
        409,
        "the surface alignment is running, and this step reads its fit: wait until it is done",
    )
    assert wait_record(d, rec["id"])["state"] == "done"
    rec = runner.start_stage(d, j, stage_def("align", "align"), {"mode": "loose"})
    assert argv_of(settings, d, j, "finish")[2] == "render-after"
    wait_record(d, rec["id"])


def test_the_completed_exports_argv(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """The outline is the one the fit ran with; the keep boxes are the job's, in whole px and rounded outward.
    Mutation: the outline read from annotations.json (redrawn since), a box cut to its floor on both sides, or a stale
    box passed on, turns this red."""
    d, j = wall
    root = j["root"]
    b_sha = j["inputs"][1]["sha256"]
    boxes = [
        {"still": "B", "kind": "box", "role": "keep", "pts": p, "image": {"w": W, "h": H, "sha256": sha}}
        for p, sha in (([[20.5, 9.2], [10.4, 30]], b_sha), ([[1, 1], [9, 9]], "0" * 64), ([[0, 0], [5, 6]], b_sha))
    ]
    annotations.save(d, j, {"annotations": [outline(RIGHT), *boxes]})
    argv = argv_of(settings, d, j, "finish", {"name": "a", "field": 200, "win45": " 4, 0,38,48"})
    assert argv == [
        *[str(settings.python), "scripts/research/wall_pairs.py", "render-after"],
        *["--out", f"{root}/tiny_1/finish_a.part", "--fit", f"{root}/align/surface"],
        *["--before", f"{root}/raw/tiny_1/A.jpg", "--after", f"{root}/raw/tiny_1/B.jpg", "--wall", LEFT_ARG],
        *["--keep", "10,9,11,21", "--keep", "0,0,5,6", "--win45", "4,0,38,48", "--field", "200.0", "--progress"],
    ]
    bare = argv_of(settings, d, j, "finish")
    assert "--win45" not in bare and bare[4] == f"{root}/tiny_1/finish_field0.part"
    assert argv_of(settings, d, j, "finish", {"field": 0.5})[4].endswith("/finish_field0p5.part")
    assert _whole_box([[3, 4], [5, 6]]) == "3,4,2,2"


@pytest.mark.parametrize(
    ("knobs", "text"),
    [
        ({"field": -1}, "field is a width in px"),
        ({"field": "nan"}, "field is a width in px"),
        ({"name": "a b"}, "letters, digits, dash and underscore"),
        ({"name": "x" * 54}, "53 at most"),
        ({"win45": "1,2,3"}, "X,Y,W,H in whole px"),
        ({"win45": "0,0,0,48"}, "X,Y,W,H in whole px"),
        ({"win45": "-1,0,38,48"}, "X,Y,W,H in whole px"),
        ({"win45": "30,0,38,48"}, "leaves the AFTER photo, which is 64×48 px"),
        ({"win45": "0,0,48,48"}, "not 4:5: at that height it is 38 px wide"),
    ],
)
def test_a_bad_value_is_refused_before_the_script_starts(
    settings: Settings, wall: tuple[Path, Json], knobs: Json, text: str
) -> None:
    """argparse answers a bad window without a FAILED: line, and the script cuts or stretches a wrong one in silence.
    Mutation: a check dropped turns its row red."""
    code, said = refusal(settings, *wall, "finish", knobs)
    assert code == 400 and text in said


def test_a_surface_fit_tuned_by_hand_is_refused(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """wall_pairs.py reads the automatic fit, so the export would drop what he set. Mutation: the values dropped in
    silence, or a value that changes nothing (the exposure, a scale of 1) held against it, turns this red."""
    d, j = wall
    surface(runner, d, j, dx=0.02, rot=0, scale=1, exposure=40)
    code, said = refusal(settings, d, j, "finish", {})
    assert code == 409 and "carries dx 0.02 set by hand" in said and "without them" in said
    surface(runner, d, j, dx=0, scale=1, exposure=40)
    assert argv_of(settings, d, j, "finish")[2] == "render-after"


# ---------------------------------------------------------------- the completed export: what it leaves


def test_a_completed_export_is_never_overwritten(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """Decision 46. Mutation: the Runner's rule reading the name `render` alone, so that `keep` is ignored, turns this
    red: the second run starts and replaces the first."""
    d, j = wall
    first = go(runner, d, j, "finish", {"name": "a", "field": 200})
    assert first["state"] == "done", first.get("reason")
    before = {p.name: (md5_file(p), p.stat().st_mtime_ns) for p in (d / "tiny_1/finish_a").iterdir()}
    n = len(records(d))
    with pytest.raises(StudioError, match=r"/tiny_1/finish_a exists: choose another name") as e:
        runner.start_stage(d, j, stage_def("align", "finish"), {"name": "a"})
    assert e.value.code == 409 and len(records(d)) == n
    assert {p.name: (md5_file(p), p.stat().st_mtime_ns) for p in (d / "tiny_1/finish_a").iterdir()} == before
    # a plain export may not take that folder either, and an alignment still replaces its own mode's
    with pytest.raises(StudioError, match="never overwritten"):
        runner.start_stage(d, j, stage_def("align", "render"), {"name": "finish_a"})
    assert go(runner, d, j, "align", {"mode": "surface"})["state"] == "done"


def test_the_row_of_a_completed_export(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """Mutation: the largest move of the field left out, a view's rectangle taken from another block, After and Before
    swapped, or the clip's md5 of another clip, turns this red."""
    d, j = wall
    annotations.save(
        d,
        j,
        {
            "annotations": [
                outline(LEFT),
                *(
                    {"still": "B", "kind": "box", "role": "keep", "pts": p, "image": {"w": W, "h": H}}
                    for p in ([[6, 6], [20, 20]], [[0, 0], [9, 9]])
                ),
            ]
        },
    )
    rec = go(runner, d, j, "finish", {"name": "a", "field": 200, "win45": "4,0,38,48"})
    assert rec["state"] == "done", rec.get("reason")
    assert [Path(i["path"]).name for i in rec["inputs"]] == ["tiny_1_S.jpg", "tiny_1_F.jpg", "H.npy", "matches.npz"]
    assert rec["inputs"][2]["sha256"] == sha256_file(d / "align/surface/H.npy")
    (e,) = completed(settings, d, j)
    assert (e["name"], e["record"], e["field"], e["field_max_px"]) == ("finish_a", rec["id"], 200.0, 2.04)
    assert (e["real_share"], e["size"], e["mp4"], e["fit_changed"]) == (0.7759, [W, H], "reveal_4x5.mp4", False)
    full, real, w45 = e["views"]
    assert [(v["key"], v["label"], v["rect"], v["real_share"]) for v in e["views"]] == [
        ("full", "Full frame", [0, 0, W, H], 0.7759),
        ("real", "Real pixels only", [2, 2, 60, 44], 1.0),
        ("4x5", "4:5", [4, 0, 38, 48], 0.8276),
    ]
    # the full frame holds both boxes; the second one starts at the photo's corner, which the other two cut
    assert [[c["text"] for c in v["chips"]] for v in e["views"]] == [
        ["filled in"],
        ["cuts a kept box"],
        ["filled in", "cuts a kept box"],
    ]
    md5 = {Path(o["path"]).name: o["md5"] for o in rec["outputs"]}
    names = ["reveal_native.mp4", "reveal_real_pixels.mp4", "reveal_4x5.mp4"]
    assert [(v["clip"]["name"], v["clip"]["md5"], v["clip"]["frames"]) for v in e["views"]] == [
        (n, md5[n], 150) for n in names
    ]
    assert len({md5[n] for n in names}) == 3 and e["md5_mp4"] == md5["reveal_4x5.mp4"]
    assert [(s["key"], s["label"], s["w"], s["h"]) for s in w45["sources"]] == [
        ("4x5.after", "After", 38, 48),
        ("4x5.before", "Before", 38, 48),
        ("4x5.filled", "Filled in", 38, 48),
    ]
    assert [f["name"] for f in e["files"]][:5] == [*names, "after.png", "before_aligned.png"]
    assert full["sources"][0]["path"].startswith(f"/api/jobs/{j['id']}/align/cut/finish_a/full/fit/after.jpg?m=")
    assert real["sources"][1]["full"]["path"].split("?")[0].endswith("/finish_a/real/large/before.jpg")


def test_the_two_kinds_of_export_stay_apart(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """They share <pair>/ and are told apart by their terminal file, since a plain export may be named finish_b.
    Mutation: the folder's prefix read as the kind, or every candidate counted as a plain export, turns this red."""
    d, j = wall
    assert go(runner, d, j, "render", {"name": "finish_b", "mode": "surface"})["state"] == "done"
    assert go(runner, d, j, "finish", {"name": "a"})["state"] == "done"
    v = av.align_view(settings, d, j)
    assert [e["name"] for e in v["exports"]] == ["finish_b"] and [e["name"] for e in v["completed"]] == ["finish_a"]
    assert v["judge"] is True
    t = tiles(runner, d, j)
    assert (t["render"]["detail"], t["finish"]["detail"]) == ("1 export", "1 completed export")
    rows = job_view(runner, d, j)["candidates"]
    assert [(c["name"], c["stage"], c["unjudged"]) for c in rows] == [
        ("finish_b", "render", False),
        ("finish_a", "finish", False),
    ]
    c = rows[1]
    assert (c["frames"], c["canvas"], c["frame"], c["mp4"]) == (150, [108, 134], "after", "reveal_4x5.mp4")
    row = job_row(settings, d, runner)
    assert row is not None and (row["candidates"], row["unjudged"]) == (2, 0)
    assert refusal(settings, d, j, "measure", {"name": "finish_b"})[0] == 400


def test_a_failed_export_reads_failed_and_leaves_no_row(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The script's own stops exit 1 with a FAILED: line, unlike the tool's 2. Mutation: the terminal file set to a
    still (the half export then lists) turns this red."""
    d, j = wall
    monkeypatch.setenv("FAKE_FAIL", "finish")
    rec = go(runner, d, j, "finish", {"name": "a"})
    t = tiles(runner, d, j)["finish"]
    assert (rec["state"], rec["exit_code"], t["state"]) == ("failed", 1, "failed")
    assert t["reason"] == "FAILED: ffmpeg: the fake encoder failed" and completed(settings, d, j) == []
    monkeypatch.delenv("FAKE_FAIL")
    assert go(runner, d, j, "finish", {"name": "a"})["state"] == "done"  # its .part folder is no taken name
    monkeypatch.setenv("FAKE_FAIL", "finish")
    go(runner, d, j, "finish", {"name": "b"})
    t = tiles(runner, d, j)["finish"]
    assert (t["state"], t["last_attempt"]) == ("done", "failed: b")


def test_the_export_shows_its_progress(
    runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: `--progress` dropped from the argv turns this red."""
    d, j = wall
    monkeypatch.setenv("FAKE_SLOW", "finish=1.5")
    rec = runner.start_stage(d, j, stage_def("align", "finish"), {"name": "a"})

    def third() -> bool:  # the fake prints 1, then 3, then waits
        return bool(tiles(runner, d, j)["finish"]["progress"] == {"i": 3, "n": 453, "phase": "stills"})

    assert wait_for(third, 10)
    assert wait_record(d, rec["id"])["state"] == "done"


def test_the_render_view_decodes_all_three_clips(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """Mutation: the frame counts copied from render.json in place of a decode turns this red once a clip is short."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a", "field": 200})
    (d / "tiny_1/finish_a/reveal_native.mp4").write_bytes(b"")  # a clip that does not open
    r = render_view(settings, d, j, "full", "finish_a")
    broken = {"view": "full", "name": "reveal_native.mp4", "frames": 0, "size": None, "fps": None, "darkest_mean": None}
    assert r["clips"][0] == broken
    assert [(c["view"], c["frames"], c["fps"]) for c in r["clips"][1:]] == [("real", 150, 30.0), ("4x5", 150, 30.0)]
    assert (r["frames"], r["canvas"], r["frames_available"]) == (150, [108, 134], 150)
    assert r["completed"]["name"] == "finish_a"
    assert r["files"] == r["completed"]["files"] and r["clips"][1]["darkest_mean"] > 5


# ---------------------------------------------------------------- the joint measure


def test_the_measure_reads_the_export_and_leaves_it_alone(
    settings: Settings, runner: Runner, wall: tuple[Path, Json]
) -> None:
    """The script reads the stills from the folder it writes into, so the Runner links them there and takes the links
    and the script's _verify/ out again. Mutation: the links left in the finished folder (three stills then list as the
    measure's outputs), or `--out` pointed at the export itself, turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a", "field": 200})
    export = d / "tiny_1/finish_a"
    before = {p.name: (md5_file(p), p.stat().st_mtime_ns) for p in export.iterdir()}
    draw(d, j, RIGHT)  # the measure keeps the outline the export was made with
    rec = go(runner, d, j, "measure", {"name": "finish_a", "strip": 32})
    assert rec["state"] == "done", rec.get("reason")
    stamp = rec["id"].replace("_measure", "")
    root = f"{j['root']}/tiny_1/finish_a"
    assert rec["argv"][2:] == [
        *["verify-after", "--out", f"{root}/measures/{stamp}.part", "--fit", f"{j['root']}/align/surface"],
        *["--before", f"{j['root']}/raw/tiny_1/A.jpg", "--after", f"{j['root']}/raw/tiny_1/B.jpg"],
        *["--wall", LEFT_ARG, "--strip", "32"],
    ]
    assert [p.name for p in (export / "measures" / stamp).iterdir()] == ["verify.json"]
    assert [Path(o["path"]).name for o in rec["outputs"]] == ["verify.json"]
    assert [Path(i["path"]).name for i in rec["inputs"]][2:] == [
        "after.png",
        "before_aligned.png",
        "before_coverage.png",
        "H.npy",
    ]
    assert {p.name: (md5_file(p), p.stat().st_mtime_ns) for p in export.iterdir() if p.is_file()} == before


def test_the_reading_and_the_control_beside_it(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """The control moves After on top of the offset the export has, so what it reads is the difference: 1.18 less -0.89
    is 2.07 of the 2.0 px given. Mutation: the control's raw median shown (1.18) turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a", "field": 200})
    go(runner, d, j, "measure", {"name": "finish_a"})
    (m,) = completed(settings, d, j)[0]["measures"]
    assert (m["strip_px"], m["joints"], m["dx"], m["dy"], m["dx_abs"], m["dy_abs"]) == (
        *(96, [25, 111], -0.89, 0.17),
        *(1.18, 0.32),
    )
    assert m["control"] == {"shift": [2.0, -1.5], "dx": 2.07, "dy": -1.54}
    zones = {z["zone"]: z for z in m["zones"]}
    assert len(zones) == 9 and zones["r0c1"] == {
        **{"zone": "r0c1", "n_v": 9, "dx": -0.52, "n_h": 15, "dy": -0.08},
        **{"control_dx": 1.6, "control_dy": -1.51},
    }
    assert (zones["r0c0"]["dx"], zones["r0c0"]["control_dx"], zones["r0c0"]["control_dy"]) == (None, None, -1.52)
    t = tiles(runner, d, j)["measure"]
    assert t["detail"] == "finish_a · off by -0.89 and 0.17 px · the control reads 2.07 and -1.54"
    assert t["state"] == "done" and t["stale"] is False
    go(runner, d, j, "measure", {"name": "finish_a", "strip": 32})
    assert [x["strip_px"] for x in completed(settings, d, j)[0]["measures"]] == [96, 32]  # each keeps its own folder


def test_a_wall_without_joints_reads_none_and_not_zero(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The script writes a median of 0.0 over no joint, which would read as a perfect fit. Mutation: the median copied
    without its count turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a"})
    monkeypatch.setenv("FAKE_JOINTS", "0")
    rec = go(runner, d, j, "measure", {"name": "finish_a"})
    raw = read_json(settings.root / rec["out_final"] / "verify.json")
    assert raw["measure"]["dx_median"] == 0.0
    (m,) = completed(settings, d, j)[0]["measures"]
    assert (m["joints"], m["dx"], m["dy"], m["dx_abs"], m["control"]["dx"]) == ([0, 0], None, None, None, None)
    assert tiles(runner, d, j)["measure"]["detail"].startswith("finish_a · off by none and none px")


def test_a_measure_is_refused_on_another_fit_and_without_an_export(
    settings: Settings, runner: Runner, wall: tuple[Path, Json]
) -> None:
    """verify-after reads align/surface/H.npy as it is now. Mutation: the fit's sha256 not compared (the joints are then
    looked for under another homography) turns this red; so does a refusal after a rerun that gave the same fit."""
    d, j = wall
    assert refusal(settings, d, j, "measure", {})[0] == 400
    assert refusal(settings, d, j, "measure", {"name": "finish_a"}) == (404, "no full render finish_a")
    go(runner, d, j, "finish", {"name": "a"})
    assert refusal(settings, d, j, "measure", {"name": "finish_a", "strip": 0})[0] == 400
    surface(runner, d, j)
    assert argv_of(settings, d, j, "measure", {"name": "finish_a"})[2] == "verify-after"
    surface(runner, d, j, RIGHT)
    code, said = refusal(settings, d, j, "measure", {"name": "finish_a"})
    assert code == 409 and "another fit now than the one finish_a was made with" in said
    assert completed(settings, d, j)[0]["fit_changed"] is True


def test_a_measure_finished_after_a_restart_keeps_its_result_alone(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The server that started it is gone, and the next one finishes the record from its files. Mutation: the links and
    _verify/ named on the stage alone, and not on the record, turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a"})
    monkeypatch.setattr(Runner, "_wait", lambda *_a: None)
    rec = runner.start_stage(d, j, stage_def("align", "measure"), {"name": "finish_a"})
    runner.procs[d.name, rec["id"]].wait()
    out = Runner(settings, FLAGS).reconcile(d, rec)
    assert out["state"] == "done" and "finished after a restart" in out["note"]
    assert [p.name for p in (settings.root / out["out_final"]).iterdir()] == ["verify.json"]
    assert len(completed(settings, d, j)[0]["measures"]) == 1


def test_a_failed_measure_leaves_nothing_in_the_export(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Its folder is named by the second, so no later run would take it away, and _verify/ of a real wall pair holds
    39 MB. Mutation: the clean-up after a finished run alone turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a"})
    export = d / "tiny_1/finish_a"
    before = {p.name: md5_file(p) for p in export.iterdir()}
    monkeypatch.setenv("FAKE_FAIL", "measure")
    rec = go(runner, d, j, "measure", {"name": "finish_a"})
    assert (rec["state"], rec["exit_code"]) == ("failed", 1) and "zero-size array" in rec["reason"]
    assert list((export / "measures").iterdir()) == []
    assert {p.name: md5_file(p) for p in export.iterdir() if p.is_file()} == before
    assert tiles(runner, d, j)["measure"]["state"] == "failed" and completed(settings, d, j)[0]["measures"] == []


def test_a_cancelled_measure_leaves_the_export_whole(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The .part folder holds links to the export's stills. Mutation: a clean-up that follows a link turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a"})
    export = d / "tiny_1/finish_a"
    md5 = md5_file(export / "after.png")
    monkeypatch.setenv("FAKE_SLOW", "measure=30")
    rec = runner.start_stage(d, j, stage_def("align", "measure"), {"name": "finish_a"})
    part = settings.root / rec["out_part"]
    assert (part / "after.png").is_symlink() and md5_file(part / "after.png") == md5
    assert runner.cancel(d, rec["id"])["state"] == "cancelled"
    assert not part.exists() and md5_file(export / "after.png") == md5
    assert completed(settings, d, j)[0]["measures"] == []


# ---------------------------------------------------------------- the chip and the skeptic


def test_a_field_is_ungraded_until_a_skeptics_answer_names_the_export(
    settings: Settings, runner: Runner, wall: tuple[Path, Json]
) -> None:
    """Decision 48. Mutation: the joint measure taken for a grade (it shares the fit's method), the chip on an export
    without a field, an answer about another export or about another md5 taken for this one, turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "f0"})
    go(runner, d, j, "finish", {"name": "f200", "field": 200})
    go(runner, d, j, "measure", {"name": "finish_f200"})

    def state() -> dict[str, tuple[bool, list[str], Any]]:
        return {
            e["name"]: (e["ungraded"], [c["key"] for c in e["chips"]], (e["verdict"] or {}).get("verdict"))
            for e in completed(settings, d, j)
        }

    waiting = {"finish_f0": (False, [], None), "finish_f200": (True, ["align.field_ungraded"], None)}
    assert state() == waiting
    assert tiles(runner, d, j)["finish"]["warnings"] == [{"key": "align.field_ungraded", "text": "field ungraded"}]
    md5 = {c["name"]: c["md5_mp4"] for c in candidates(settings, d, j)}
    good = {"verdict": "READY", "judged_md5": md5["finish_f200"], "note": "the joints run straight"}
    answer(d, "skeptic_1.json", {"finish_f0": dict(good, judged_md5=md5["finish_f0"])})
    assert state()["finish_f200"] == waiting["finish_f200"] and state()["finish_f0"][2] == "READY"
    answer(d, "skeptic_2.json", {"finish_f200": dict(good, judged_md5="0" * 32)})
    assert state()["finish_f200"] == waiting["finish_f200"]
    answer(d, "skeptic_3.json", {"finish_f200": dict(good, verdict="NOT READY")})
    assert state()["finish_f200"] == (False, [], "NOT READY")  # a bad grade is a grade
    assert "warnings" not in tiles(runner, d, j)["finish"]


def test_the_skeptics_request_names_the_completed_exports(
    settings: Settings, runner: Runner, wall: tuple[Path, Json]
) -> None:
    """Decision 50. Mutation: every export of the job asked about when none is named, a plain one taken by its name, or
    a request written for a job without a completed export, turns this red."""
    d, j = wall
    go(runner, d, j, "render", {"name": "plain", "mode": "surface"})
    with pytest.raises(StudioError, match="this job holds none") as e:
        write_request(settings, d, j, "skeptic", {"candidates": ["plain"]})
    assert e.value.code == 409 and not list((d / "requests").glob("*"))
    go(runner, d, j, "finish", {"name": "f0"})
    go(runner, d, j, "finish", {"name": "f200", "field": 200})
    with pytest.raises(StudioError, match="plain is a plain export") as e:
        write_request(settings, d, j, "skeptic", {"candidates": ["finish_f0", "plain"]})
    assert e.value.code == 400 and not list((d / "requests").glob("*"))
    made = write_request(settings, d, j, "skeptic", {"brief": "the left edge"})
    q = read_json(d / "requests" / made["name"])
    assert [(c["name"], c["mp4"], c["field"]) for c in q["candidates"]] == [
        ("finish_f0", "reveal_4x5.mp4", 0.0),
        ("finish_f200", "reveal_4x5.mp4", 200.0),
    ]
    assert (q["kind"], q["brief"], q["candidates"][1]["frames"]) == ("skeptic", "the left edge", 150)
    t = tiles(runner, d, j)["skeptic"]
    assert t["state"] == "waiting" and made["name"] in t["detail"]
    answer(d, made["name"], {"finish_f200": {"verdict": "READY", "judged_md5": q["candidates"][1]["md5_mp4"]}})
    t = tiles(runner, d, j)["skeptic"]
    assert (t["state"], t["verdicts"]["finish_f200"]["verdict"]) == ("answered", "READY")
    # the other flows' request keeps its shape; since 2026-12-27 a row says its kind, its run, its settings and its plan
    made_by = {"kind", "record", "knobs", "plan"}
    row = {"name", "path", "md5_mp4", "frames", "canvas", "plan_sha256", "mp4", "field"} | made_by
    assert set(q["candidates"][0]) == row and q["candidates"][0]["plan"] is None


# ---------------------------------------------------------------- over HTTP


def run_over_http(client: Client, jid: str, stage: str, knobs: Json) -> Json:
    code, body, _ = client.post(f"/api/jobs/{jid}/stages/{stage}/run", {"knobs": knobs})
    assert code == 202, body

    def ended() -> Json | None:
        rec: Json = client.get(f"/api/jobs/{jid}/stages/{body['record']}")[1]
        over = rec["state"] not in ("running", "cancelling") and (rec["state"] != "done" or rec.get("outputs"))
        return rec if over else None

    rec: Json = wait_for(ended)
    return rec


def test_the_wall_stages_over_http(client: Client, settings: Settings, fixture_pair: str) -> None:
    """Every picture a view offers opens at the size it states, and the three views show three different cuts.
    Mutation: the cut route blind to the view, the filled part opaque, or a clip's URL the file route does not serve,
    turns this red."""
    import cv2
    import numpy as np

    jid = client.post("/api/jobs", {"flow": "align", "fixture": fixture_pair})[1]["id"]
    code, body, _ = client.post(f"/api/jobs/{jid}/stages/finish/run", {"knobs": {}})
    assert code == 409 and "run the stage `align` in the mode surface first" in body["error"]
    code, body, _ = client.post(f"/api/jobs/{jid}/requests/skeptic", {})
    assert code == 409 and "this job holds none" in body["error"]
    assert client.post(f"/api/jobs/{jid}/annotations", {"annotations": [outline(LEFT)]})[0] == 200
    run_over_http(client, jid, "align", {"mode": "surface"})
    assert run_over_http(client, jid, "render", {"name": "plain", "mode": "surface"})["state"] == "done"
    assert run_over_http(client, jid, "finish", {"name": "a", "field": 200, "win45": "4,0,38,48"})["state"] == "done"
    assert run_over_http(client, jid, "measure", {"name": "finish_a"})["state"] == "done"
    (e,) = client.get(f"/api/jobs/{jid}/align")[1]["completed"]
    seen = {}
    for v in e["views"]:
        assert client.get(v["clip"]["url"])[0] == 200
        for s in v["sources"]:
            for row in (s, s["full"]):
                code, data, h = client.get(row["path"])
                im = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_UNCHANGED)
                assert code == 200 and im.shape[1::-1] == (row["w"], row["h"]), row["path"]
                assert h["cache-control"] == "private, max-age=3600"
            seen[s["key"]] = im
    # the fake fills in a border of 2 px: none of it in the real view, some in the other two
    assert [seen[f"{k}.filled"].shape[2] for k in ("full", "real", "4x5")] == [4, 4, 4]
    assert [int(seen[f"{k}.filled"][..., 3].max()) for k in ("full", "real", "4x5")] == [255, 0, 255]
    assert seen["full.filled"][0, 0].tolist() == [255, 0, 255, 255]
    assert abs(int(seen["full.after"][20, 20, 0]) - 150) < 4 and abs(int(seen["full.before"][20, 20, 0]) - 90) < 4
    for f in e["files"]:
        code, data, _ = client.get(f["url"])
        assert code == 200 and len(data) == f["bytes"], f["name"]
    base = f"/api/jobs/{jid}/align/cut"
    for path in ("plain/full/fit/after.jpg", "finish_a/half/fit/after.jpg", "finish_a/full/fit/after.png"):
        assert client.get(f"{base}/{path}")[0] == 404, path
    assert client.get(f"{base}/..%2Falign/full/fit/after.jpg")[0] == 400
    code, r, _ = client.get(f"/api/jobs/{jid}/render/full/finish_a")
    assert code == 200 and len(r["clips"]) == 3 and client.get(r["frame_url"] + "149")[0] == 200
    code, body, _ = client.post(f"/api/jobs/{jid}/requests/skeptic", {"brief": "the seam"})
    assert code == 201 and body["name"].startswith("skeptic_")


def test_a_cut_is_smaller_than_the_photo_when_it_is_fitted(tmp_path: Path) -> None:
    """The tmp root's photos are smaller than the limit. Mutation: the fitted cut served at full size turns this
    red."""
    import cv2
    import numpy as np

    from reveal_studio.media.align import cut_picture, cut_size, picture_size

    still = np.zeros((4000, 3000, 3), np.uint8)
    still[1000:, 500:] = 200
    cv2.imwrite(str(tmp_path / "after.png"), still)
    rect = [500, 1000, 2400, 3000]
    assert (cut_size(rect, False), cut_size(rect, True)) == ([1120, 1400], [2400, 3000])
    small = cut_picture(tmp_path, "after.jpg", rect, False, tmp_path / "c" / "small.jpg")
    large = cut_picture(tmp_path, "after.jpg", rect, True, tmp_path / "c" / "large.jpg")
    assert picture_size(small) == [1120, 1400] and picture_size(large) == [2400, 3000]
    assert int(cv2.imread(str(large)).min()) > 190  # the cut starts at its own corner
    assert [p.name for p in sorted((tmp_path / "c").iterdir())] == ["large.jpg", "small.jpg"]
    with pytest.raises(StudioError, match=r"holds no before_aligned\.png"):
        cut_picture(tmp_path, "before.jpg", rect, True, tmp_path / "c" / "none.jpg")


def test_two_measures_in_one_second_get_their_own_folders(settings: Settings, wall: tuple[Path, Json]) -> None:
    """As their records do. Mutation: the folder named by the second alone turns this red."""
    d, j = wall
    s = stage_def("align", "measure")
    folder = d / "tiny_1/finish_x"
    folder.mkdir(parents=True)
    write_json(folder / "render.json", {"size": [W, H], "before_real_share_of_frame": 1.0})
    for n in ("after.png", "before_aligned.png", "before_coverage.png"):
        (folder / n).write_bytes(b"x")
    outs = [
        argv_for(settings, FLAGS, s, d, j, coerce(s, {"name": "finish_x"}), d / "stages" / rid)[1].name
        for rid in ("20261226-150000_measure", "20261226-150000_measure_2")
    ]
    assert outs == ["20261226-150000", "20261226-150000_2"]


# ---------------------------------------------------------------- the fix round of 2026-12-26 (c_review_studio.md)


def test_the_measures_command_runs_from_the_shell(settings: Settings, runner: Runner, wall: tuple[Path, Json]) -> None:
    """Review F4: the script reads the stills from the folder it writes into, where the Runner links them for its own
    run and takes them out after it. The command the inspector shows makes the links first. Mutation: the links left
    out of the command, or the outline's semicolons left bare (the shell cuts the line there), turns this red."""
    d, j = wall
    go(runner, d, j, "finish", {"name": "a"})
    rec = go(runner, d, j, "measure", {"name": "finish_a"})
    assert rec["state"] == "done", rec.get("reason")
    shown = record_detail(d, rec)["command"]
    part = settings.root / rec["out_part"]
    assert not part.exists() and shown.startswith("mkdir -p ") and "after.png" in shown
    p = subprocess.run(["/bin/sh", "-c", shown], cwd=settings.root, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    got, made = (read_json(f / "verify.json") for f in (part, settings.root / rec["out_final"]))
    assert got["measure"] == made["measure"]
    for r in records(d):  # every other command of this flow runs as it is shown, too
        if r["stage"] == "align":
            line = record_detail(d, r)["command"]
            again = subprocess.run(
                ["/bin/sh", "-c", line], cwd=settings.root, capture_output=True, text=True, timeout=60
            )
            assert again.returncode == 0, again.stderr


@pytest.mark.parametrize("stage", ["finish", "measure"])
def test_a_surface_alignment_waits_for_what_reads_its_fit(
    settings: Settings, runner: Runner, wall: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch, stage: str
) -> None:
    """Review N6: its end replaces align/surface/ under the running script. Mutation: the check dropped, or a strict
    alignment held back too, turns this red."""
    d, j = wall
    if stage == "measure":
        go(runner, d, j, "finish", {"name": "a"})
    monkeypatch.setenv("FAKE_SLOW", f"{stage}=30")
    rec = runner.start_stage(d, j, stage_def("align", stage), {"name": "finish_a" if stage == "measure" else "b"})
    try:
        code, said = refusal(settings, d, j, "align", {"mode": "surface"})
        assert code == 409 and "reads the surface fit" in said and rec["id"] in said
        assert argv_of(settings, d, j, "align", {"mode": "reshot"})
    finally:
        runner.cancel(d, rec["id"])
    assert argv_of(settings, d, j, "align", {"mode": "surface"})
