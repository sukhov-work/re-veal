"""The align flow (phase C, 2026-12-26) on the fake reveal.py of tests/fakes/ and the real fixture_import.py in a tmp
root: the registry entries, the creator, the argv of the three script stages, the runs and what each mode holds, the
chips, the inlier map's share, the annotations, the change mask, the exports and the copy into fixtures/. Every
assertion names the mutation that turns it red."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, md5_file, read_json, sha256_file, write_json
from reveal_studio.jobs import annotations
from reveal_studio.jobs.grades import write_import_request
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_job, create_pair_job
from reveal_studio.media.align import mask_overlay, picture_size
from reveal_studio.registry import align
from reveal_studio.registry.flows import ALL_FLOWS, FLOWS, identity_of, stage_def
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.hints_align import HINTS as ALIGN_HINTS
from reveal_studio.registry.hints_align import KNOB_PREFIX
from reveal_studio.runner import process
from reveal_studio.runner.argv import argv_for, coerce
from reveal_studio.runner.process import Runner
from reveal_studio.views import align as av
from reveal_studio.views.job import job_row, job_view, stage_views
from reveal_studio.views.render import render_view

from .conftest import FAKES, FLAGS, IMPORT_SCRIPT, wait_record

ORDER = ["import", "import_fixture", "align", "review", "render", "finish", "measure", "skeptic"]
ARGV_FLAGS = {"--out", "--video", "--emit", "--subject"}
"""The flags runner/argv_align.py writes beside the knobs' own."""
W, H = 64, 48
"""The tmp root's fixture photos. The fake's inlier points lie over the left half of BEFORE."""
RIGHT = [[40, 4], [60, 4], [60, 40], [40, 40]]
LEFT = [[0, 0], [32, 0], [32, 48], [0, 48]]


def align_job(settings: Settings, fixture: str) -> tuple[Path, Json]:
    j = create_pair_job(settings, fixture=fixture, flow="align")
    return settings.root / j["root"], j


def photos_job(settings: Settings, fixture: str) -> tuple[Path, Json]:
    """An align job from two paths, as his own photos come: the one kind the copy into fixtures/ takes."""
    a, b = (settings.root / f"fixtures/{fixture}_{s}.jpg" for s in "SF")
    outside = settings.root.parent / "his photos"
    outside.mkdir(exist_ok=True)
    for src, name in ((a, "first.jpg"), (b, "second.JPG")):
        (outside / name).write_bytes(src.read_bytes())
    j = create_pair_job(settings, a=str(outside / "first.jpg"), b=str(outside / "second.JPG"), flow="align")
    return settings.root / j["root"], j


def go(runner: Runner, d: Path, j: Json, stage: str = "align", knobs: Json | None = None) -> Json:
    rec = runner.start_stage(d, j, stage_def("align", stage), knobs or {})
    return wait_record(d, rec["id"])


def argv_of(settings: Settings, d: Path, j: Json, stage: str, knobs: Json | None = None) -> list[str]:
    s = stage_def("align", stage)
    return argv_for(settings, FLAGS, s, d, j, coerce(s, knobs), d / "stages/x")[0]


def tiles(runner: Runner, d: Path, j: Json) -> dict[str, Json]:
    return {t["name"]: t for t in stage_views(runner, d, j)}


def outline(pts: list[list[float]], **over: Any) -> Json:
    return {"still": "A", "kind": "polygon", "role": "subject", "pts": pts, "image": {"w": W, "h": H}, **over}


def draw(d: Path, j: Json, pts: list[list[float]]) -> None:
    annotations.save(d, j, {"annotations": [outline(pts)]})


def stills(d: Path, mode: str) -> dict[str, str]:
    return {n: md5_file(d / "align" / mode / n) for n in ("before.jpg", "after_aligned.jpg")}


# ---------------------------------------------------------------- the registry


def test_the_align_flow_is_enabled_with_its_eight_stages_in_order() -> None:
    """Mutation: the export renamed from `render` (the Runner then overwrites one), the copy into fixtures/ no branch
    (it then marks the alignment stale), or the flow disabled turns this red. The last three are the wall pairs'
    (tests/test_wall_flow.py)."""
    assert ALL_FLOWS["align"] is align.FLOW is FLOWS["align"] and align.FLOW["title"] == "align a pair"
    assert [s["name"] for s in align.ALIGN_STAGES] == ORDER
    by = {s["name"]: s for s in align.ALIGN_STAGES}
    assert {n: s["kind"] for n, s in by.items()} == {
        "import": "builtin",
        "import_fixture": "script",
        "align": "script",
        "review": "builtin",
        "render": "script",
        "finish": "script",
        "measure": "script",
        "skeptic": "request",
    }
    assert by["render"]["title"] == "export"
    assert {n: (s["script"], s["terminal"]) for n, s in by.items() if s["kind"] == "script"} == {
        "import_fixture": ("fixture_import", "import.json"),
        "align": ("reveal", "metrics.json"),
        "render": ("reveal", "metrics.json"),
        "finish": ("wall_pairs", "render.json"),
        "measure": ("wall_pairs", "verify.json"),
    }
    copy = by["import_fixture"]
    assert (copy["parent"], copy["branch"], copy["optional"], copy["stale_after"]) == ("import", True, True, [])
    assert by["render"]["stale_after"] == []


def test_the_identity_files_leave_out_metrics_json_and_its_random_id() -> None:
    """Mutation: metrics.json among the alignment's identity files (a rerun then never says unchanged) turns this
    red."""
    assert identity_of("align", "align") == ["before.jpg", "after_aligned.jpg"]
    assert identity_of("align", "render") == ["transition.mp4"]


def test_the_seven_fine_tune_knobs_are_one_group_and_unset_by_default() -> None:
    """Mutation: a knob with a default (`exposure` at 0 switches off the light matching the tool decides itself), one
    outside the group, or the loose limits given for the strict mode turns this red."""
    knobs = {k["key"]: k for k in stage_def("align", "align")["knobs"]}
    assert list(knobs) == ["mode", "dx", "dy", "rot", "scale", "kh", "kv", "exposure"]
    tune = [k for k in knobs.values() if k.get("group") == align.FINE_TUNE]
    assert [k["key"] for k in tune] == align.TUNE_KEYS == list(knobs)[1:]
    assert all(k["default"] is None and k["flag"] == f"--{k['key']}" for k in tune)
    assert (knobs["dx"]["range"], knobs["dx"]["range_by_mode"]) == ([-0.05, 0.05], {"loose": [-0.15, 0.15]})
    assert (knobs["kh"]["range"], knobs["kh"]["range_by_mode"]) == ([-1.0, 1.0], {})
    assert knobs["mode"]["choices"] == ["reshot", "loose", "surface"] and knobs["mode"]["default"] == "reshot"


def test_the_export_keeps_the_after_photos_frame_by_default() -> None:
    """The owner's answer of 2026-11-18. Mutation: the knob's default taken from the tool (`before`) turns this red."""
    knobs = {k["key"]: k for k in stage_def("align", "render")["knobs"]}
    assert list(knobs) == ["name", "mode", "style", "aspect", "seconds", "frame"]
    assert (knobs["frame"]["default"], knobs["frame"]["choices"]) == ("after", ["before", "after"])
    assert (knobs["seconds"]["default"], knobs["seconds"]["range"]) == (4.6, [2.5, 12.0])


def help_options(text: str) -> dict[str, tuple[str, str]]:
    """{flag: (its metavar or {choices}, its sentence)} of an argparse --help, the option groups included: an option's
    block runs to the next option, a blank line or a line at the margin."""
    out: dict[str, tuple[str, str]] = {}
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^  (?:-h, )?(--[a-z][a-z0-9-]*)(?: (\S+))?(?:\s{2,}(.*))?$", line)
        if not m:
            continue
        said = [m.group(3) or ""]
        for more in lines[i + 1 :]:
            if not re.match(r"^\s{10,}\S", more):
                break
            said.append(more.strip())
        out[m.group(1)] = (m.group(2) or "", " ".join(" ".join(said).split()))
    return out


def test_the_fake_clis_flags_are_the_registrys() -> None:
    """tests/integration/test_reveal_help.py checks the real one. Mutation: a knob's flag renamed in the registry, or
    a flag the argv writes that the CLI lacks, turns this red."""
    p = subprocess.run(
        [sys.executable, str(FAKES / "reveal.py"), "align", "--help"], capture_output=True, text=True, timeout=60
    )
    flags = {k["flag"] for s in ("align", "render") for k in stage_def("align", s)["knobs"] if k["flag"]}
    assert flags | ARGV_FLAGS == set(help_options(p.stdout)) - {"--help"}


def test_every_knob_and_every_key_the_views_name_has_a_hint_row() -> None:
    """Mutation: a knob added without a row, or a chip key the table lacks (its chip then shows no hint), turns this
    red."""
    for s in align.ALIGN_STAGES:
        for k in s["knobs"]:
            row = ALIGN_HINTS[KNOB_PREFIX[s["name"]] + k["key"]]
            assert (row["what"], row.get("default"), row.get("range")) == (k["what"], k["default"], k["range"])
    named = set(re.findall(r'"(align\.[a-z_]+)"', Path(av.__file__).read_text()))
    assert {"align.below_the_bar", "align.ready", "align.no_inlier_on_subject"} <= named <= set(HINTS)
    assert all(k.startswith(("control.align_", "align.")) for k in ALIGN_HINTS)


# ---------------------------------------------------------------- the creator


def test_an_align_job_is_made_as_a_pair_job_is(settings: Settings, fixture_pair: str) -> None:
    """Mutation: create_job sending the flow to another creator, or the photos copied instead of linked, turns this
    red."""
    j = create_job(settings, "align", fixture=fixture_pair)
    assert (j["flow"], j["seq"], j["fixture"], j["id"].split("_")[0]) == ("align", "tiny_1", "tiny_1", "align")
    assert [i["role"] for i in j["inputs"]] == ["A", "B"]
    links = [settings.root / i["link"] for i in j["inputs"]]
    assert all(p.is_symlink() for p in links) and [sha256_file(p) for p in links] == [i["sha256"] for i in j["inputs"]]
    with pytest.raises(StudioError, match="an align job needs a fixture pair's name, or two photos a and b"):
        create_job(settings, "align")


@pytest.mark.parametrize("name", ["align", "fixture_import", "raw"])
def test_a_pair_named_like_a_folder_of_the_job_is_refused(settings: Settings, fixture_pair: str, name: str) -> None:
    """A pair named `align` puts its exports beside the modes' folders, and each alignment then lists as an export.
    Mutation: the pair flow's reserved names used for this flow turns the first two red."""
    a, b = (f"fixtures/{fixture_pair}_{s}.jpg" for s in "SF")
    with pytest.raises(StudioError, match="a folder of the job itself") as e:
        create_job(settings, "align", a=a, b=b, seq=name)
    assert e.value.code == 400
    d, j = align_job(settings, fixture_pair)
    with pytest.raises(StudioError, match="a folder of the job itself") as e:  # a job.json written by hand
        argv_of(settings, d, dict(j, seq=name), "render")
    assert e.value.code == 409


# ---------------------------------------------------------------- the argv


def test_the_align_argv_writes_one_folder_per_mode_and_always_emits(settings: Settings, fixture_pair: str) -> None:
    """Mutation: `--emit` dropped (no inlier map, no mask), one folder for every mode, or an unset fine-tune knob that
    reaches the argv turns this red."""
    d, j = align_job(settings, fixture_pair)
    root = j["root"]
    want = [str(settings.python), "reveal.py", "align", f"{root}/raw/tiny_1/A.jpg", f"{root}/raw/tiny_1/B.jpg"]
    want += ["--out", f"{root}/align/reshot.part", "--mode", "reshot", "--emit"]
    assert argv_of(settings, d, j, "align") == want
    # an empty field and a null are both "unset"
    unset = dict(zip(align.TUNE_KEYS, [None, "", None, "", None, "", ""], strict=True))
    assert argv_of(settings, d, j, "align", unset) == want
    assert argv_of(settings, d, j, "align", {"mode": "loose"})[6] == f"{root}/align/loose.part"


def test_the_fine_tune_flags_carry_an_equals_sign_and_the_exposure_is_whole(
    settings: Settings, fixture_pair: str
) -> None:
    """argparse reads `--dx -1e-05` as an option without its value, and the tool's --exposure takes whole numbers.
    Mutation: the value as an argument of its own, or `exposure` typed as a float, turns this red."""
    d, j = align_job(settings, fixture_pair)
    argv = argv_of(settings, d, j, "align", {"dx": "-0.00001", "scale": 1.02, "exposure": 70, "kv": 0})
    assert argv[10:] == ["--dx=-1e-05", "--scale=1.02", "--kv=0.0", "--exposure=70"]
    p = subprocess.run([sys.executable, *argv[1:]], cwd=settings.root, capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr


def test_the_surface_mode_is_refused_until_an_outline_is_drawn(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Mutation: the argv built without the check (the script starts and stops by itself), or a polygon drawn on
    another photo passed on, turns this red."""
    d, j = align_job(settings, fixture_pair)
    with pytest.raises(StudioError, match="draw the subject's outline on the BEFORE photo first") as e:
        runner.start_stage(d, j, stage_def("align", "align"), {"mode": "surface"})
    assert e.value.code == 409 and records(d) == []
    draw(d, j, RIGHT)
    argv = argv_of(settings, d, j, "align", {"mode": "surface"})
    assert argv[argv.index("--subject") + 1] == "40,4;60,4;60,40;40,40"
    assert "--subject" not in argv_of(settings, d, j, "align", {"mode": "loose"})  # the tool ignores it there
    moved = dict(j, inputs=[dict(j["inputs"][0], sha256="0" * 64), j["inputs"][1]])
    with pytest.raises(StudioError, match="drawn on another photo") as e:
        argv_of(settings, d, moved, "align", {"mode": "surface"})
    assert e.value.code == 409


def test_an_export_repeats_the_reviewed_alignment(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """The export aligns again, so it takes the values and the outline of the mode's last finished run. Mutation: the
    outline read from annotations.json (redrawn since), the values of another mode's run, or those of a run that
    failed, turns this red."""
    d, j = align_job(settings, fixture_pair)
    assert not [a for a in argv_of(settings, d, j, "render") if a.startswith("--dx")]
    draw(d, j, LEFT)
    assert go(runner, d, j, "align", {"dx": 0.02, "exposure": 40})["state"] == "done"
    assert go(runner, d, j, "align", {"dx": 0.04, "rot": 9})["state"] == "refused"  # past the strict mode's 3 degrees
    assert go(runner, d, j, "align", {"mode": "surface", "kh": 0.5})["state"] == "done"
    draw(d, j, RIGHT)
    argv = argv_of(settings, d, j, "render", {"aspect": "9:16"})
    root = j["root"]
    assert argv[5:] == [
        *["--out", f"{root}/tiny_1/strict_wipe_9x16.part", "--video", "--mode", "reshot", "--style", "wipe"],
        *["--aspect", "9:16", "--seconds", "4.6", "--frame", "after", "--dx=0.02", "--exposure=40"],
    ]
    argv = argv_of(settings, d, j, "render", {"mode": "surface", "name": "s1"})
    assert argv[-2:] == ["0,0;32,0;32,48;0,48", "--kh=0.5"]


@pytest.mark.parametrize(
    ("stage", "knobs", "text"),
    [
        ("align", {"mode": "../x"}, "the mode is one of"),
        ("render", {"mode": "sky"}, "the mode is one of"),
        ("render", {"name": "a b"}, "letters, digits"),
        ("align", {"dx": "wide"}, "knob dx takes a float"),
    ],
)
def test_a_bad_knob_is_refused_before_a_script_starts(
    settings: Settings, fixture_pair: str, stage: str, knobs: Json, text: str
) -> None:
    """The mode names a folder. Mutation: the mode joined to the path unchecked turns the first row red."""
    d, j = align_job(settings, fixture_pair)
    with pytest.raises(StudioError, match=text) as e:
        argv_of(settings, d, j, stage, knobs)
    assert e.value.code == 400


# ---------------------------------------------------------------- the runs


def test_a_rerun_says_unchanged_and_a_mode_leaves_the_others_alone(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Mutation: one folder for every mode (the loose run then erases the strict result), or the view's `unchanged`
    copied from the record, whose rule compares with the stage's last run in any mode, turns this red."""
    d, j = align_job(settings, fixture_pair)
    r1, r2 = go(runner, d, j), go(runner, d, j)
    assert r1["state"] == r2["state"] == "done" and r2["unchanged_from"] == r1["id"]
    strict = stills(d, "reshot")
    assert av.align_view(settings, d, j)["modes"]["reshot"]["unchanged"] is True
    r3 = go(runner, d, j, "align", {"mode": "loose"})
    assert r3["state"] == "done" and "unchanged_from" not in r3
    assert stills(d, "reshot") == strict != stills(d, "loose")
    r4 = go(runner, d, j)
    v = av.align_view(settings, d, j)["modes"]
    assert "unchanged_from" not in r4 and v["reshot"]["unchanged"] is True and v["loose"]["unchanged"] is False
    assert go(runner, d, j, "align", {"dx": 0.03})["state"] == "done"
    assert av.align_view(settings, d, j)["modes"]["reshot"]["unchanged"] is False
    assert not list((d / "align").glob("*.part"))


def test_the_run_view_carries_reveals_numbers_and_the_urls(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Mutation: the metrics read from the top of metrics.json (Reveal nests them), or a URL without the file's md5 (a
    browser then keeps the picture a rerun replaced), turns this red."""
    d, j = align_job(settings, fixture_pair)
    v = av.align_view(settings, d, j)
    assert v["modes"] == v["inliers"] == {"reshot": None, "loose": None, "surface": None}
    assert (v["annotations"], v["sources"], v["exports"], v["fixture"]) == ([], [], [], None)
    rec = go(runner, d, j, "align", {"dy": 0.01})
    r = av.align_view(settings, d, j)["modes"]["reshot"]
    m = r["metrics"]
    assert (m["inliers"], m["rmse_px"], m["confidence"], m["passed"], len(m)) == (481, 0.79, 94, True, 13)
    assert (r["chip"], r["state"], r["record"], r["done_record"]) == ("done", "done", rec["id"], rec["id"])
    assert (r["auto_exposure"], r["tune"], r["params"]["dy"]) == (70, {"dy": 0.01}, 0.01)
    md5 = {Path(o["path"]).name: o["md5"][:8] for o in rec["outputs"]}
    base = f"/api/jobs/{j['id']}"
    assert r["stills"] == {
        "before": f"{base}/file/align/reshot/before.jpg?m={md5['before.jpg']}",
        "after": f"{base}/file/align/reshot/after_aligned.jpg?m={md5['after_aligned.jpg']}",
        "preview_before": f"{base}/file/align/reshot/preview_before.jpg?m={md5['preview_before.jpg']}",
        "preview_after": f"{base}/file/align/reshot/preview_after.jpg?m={md5['preview_after.jpg']}",
    }
    assert r["mask"] == f"{base}/align/mask/reshot.png?m={md5['change_mask.png']}"
    t = tiles(runner, d, j)
    assert t["align"]["detail"] == "strict · 481 points · drift 0.79 px · 94 of 100"
    assert (t["align"]["state"], t["review"]["state"], t["review"]["chip_key"]) == ("done", "ready", "align.ready")


def test_the_chips_tell_a_refusal_from_a_failure_and_a_fit_below_the_bar(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The tool exits 2 with a FAILED: line for photos that share too little and for a missing photo alike, and exits
    0 for a fit under its bar. Mutation: the record's state shown as it is turns the second and the third red."""
    d, j = align_job(settings, fixture_pair)

    def after(knobs: Json, env: dict[str, str]) -> tuple[Json, Json]:
        for k, x in env.items():
            monkeypatch.setenv(k, x)
        rec = go(runner, d, j, "align", knobs)
        for k in env:
            monkeypatch.delenv(k)
        return rec, tiles(runner, d, j)["align"]

    rec, t = after({}, {"FAKE_FEW": "reshot"})
    assert (rec["state"], t["state"]) == ("refused", "refused") and "Could not find enough" in t["detail"]
    assert not (d / "align" / "reshot.part").exists()
    rec, t = after({"dx": 0.2}, {})
    assert (rec["state"], t["state"]) == ("refused", "failed") and "outside its limits" in t["detail"]
    link = settings.root / j["inputs"][0]["link"]
    link.rename(link.with_suffix(".away"))
    rec, t = after({}, {})
    link.with_suffix(".away").rename(link)
    assert (rec["state"], t["state"]) == ("refused", "failed") and "File not found" in t["detail"]
    rec, t = after({}, {"FAKE_BELOW": "reshot"})
    assert (rec["state"], t["state"], t["chip_key"]) == ("done", "below the bar", "align.below_the_bar")
    assert av.align_view(settings, d, j)["modes"]["reshot"]["chip"] == "below the bar"


@pytest.mark.parametrize("why", ["grooves", "small", "faint", "fit", "bent"])
def test_a_surface_fit_that_declines_the_pair_reads_refused(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch, why: str
) -> None:
    """The rulings of 2026-12-26: the pair is the cause, so the tile says refused ("small" since the tool names that
    cause by itself; the subject read "too faint" before). Mutation: a sentence dropped from
    registry/align.REFUSALS turns its row red."""
    d, j = align_job(settings, fixture_pair)
    draw(d, j, LEFT)
    monkeypatch.setenv("FAKE_SURFACE", why)
    rec = go(runner, d, j, "align", {"mode": "surface"})
    t = tiles(runner, d, j)["align"]
    assert (rec["state"], t["state"]) == ("refused", "refused") and t["detail"] in rec["reason"]
    assert av.align_view(settings, d, j)["modes"]["surface"]["chip"] == "refused"


@pytest.mark.parametrize(
    "text",
    [
        "The surface mode needs the subject's outline on the BEFORE photo: --subject",
        "The surface mode needs the learned matcher and its model files. Run  ./setup.sh --learned  once.",
        "The subject polygon lies outside the BEFORE photo.",
        "The subject polygon has no area: its points lie on one line. Give the corners in order around the subject.",
        "The learned matcher failed its self-test, so the surface mode cannot start: a weight file is damaged.",
        "The subject polygon is not readable: '1,2'. It needs three or more points: x,y;x,y;x,y",
        "File not found: raw/tiny_1/A.jpg",
        "--dx 0.2 is outside its limits in the surface mode: -0.05 to 0.05.",
    ],
)
def test_what_is_not_the_pairs_fault_stays_failed(text: str) -> None:
    """The other side of the ruling: the tool exits 2 for these as well. Mutation: every exit 2 read as a refusal, or
    "The surface mode" or "The subject polygon" among the refusals, turns this red."""
    assert av.chip_of({"state": "refused", "reason": f"FAILED: {text}"}, None) == "failed"


def test_a_failed_attempt_stands_beside_the_result_it_did_not_replace(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the tile reading the last record alone (a refused loose try then hides the strict result) turns this
    red."""
    d, j = align_job(settings, fixture_pair)
    first = go(runner, d, j)
    monkeypatch.setenv("FAKE_FEW", "loose")
    go(runner, d, j, "align", {"mode": "loose"})
    t = tiles(runner, d, j)["align"]
    assert (t["state"], t["last_attempt"], t["wall_s"]) == ("done", "refused: loose", first["wall_s"])
    assert t["detail"].startswith("strict") and t["reason"].startswith("last attempt refused: FAILED: Could not find")
    v = av.align_view(settings, d, j)["modes"]
    assert (v["loose"]["chip"], v["loose"]["metrics"]) == ("refused", None)
    monkeypatch.setenv("FAKE_FAIL", "align")
    go(runner, d, j)
    r = av.align_view(settings, d, j)["modes"]["reshot"]
    assert (r["state"], r["chip"], r["metrics"]["inliers"]) == ("failed", "done", 481)
    assert r["last_attempt"].startswith("last attempt failed")


# ---------------------------------------------------------------- the outline, the map, the pictures


U = [[0, 0], [10, 0], [10, 10], [7, 10], [7, 3], [3, 3], [3, 10], [0, 10]]
SLANTED = [[0, 0], [10, 0], [0, 10]]


@pytest.mark.parametrize(
    ("pts", "x", "y", "hit"),
    [
        (U, 1, 1, True),
        (U, 5, 5, False),
        (U, 9, 1, True),
        (U, 5, 9, False),
        (U, -1, 1, False),
        (SLANTED, 2, 2, True),
        (SLANTED, 9, 3, False),
        (SLANTED, 6.9, 3, True),
    ],
)
def test_a_point_in_an_outline(pts: list[list[float]], x: float, y: float, hit: bool) -> None:
    """A concave "U" on its head and a triangle. Mutation: the convex hull in place of the outline turns (5, 5) in the
    U red; an edge crossed at its right end (the bounding box of a slanted edge) turns (9, 3) in the triangle red."""
    assert annotations.inside(x, y, pts) is hit


def test_the_share_inside_the_outline_needs_no_new_run(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """The fake's 481 points lie over the left half of BEFORE. Mutation: the share stored with the run, the points of
    AFTER counted, or the chip's floor turned round turns this red."""
    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)

    def summary() -> Json:
        return dict(av.align_view(settings, d, j)["inliers"]["reshot"])

    s = summary()
    assert (s["inliers"], s["points"], s["inside"], s["share"], s["chip"]) == (481, 481, None, None, None)
    draw(d, j, RIGHT)
    s = summary()
    assert (s["inside"], s["share"], s["chip"]) == (0, 0.0, "no inlier on the subject")
    t = tiles(runner, d, j)["align"]
    assert t["warnings"] == [{"key": "align.no_inlier_on_subject", "text": "no inlier on the subject"}]
    assert t["state"] == "done"  # the chip never says the fit is wrong
    draw(d, j, LEFT)
    s = summary()
    assert (s["inside"], s["share"], s["chip"]) == (481, 1.0, None)
    assert "warnings" not in tiles(runner, d, j)["align"]
    assert (s["size_a"], s["crop"], s["full_scale"]) == ([W, H], [2, 2, 60, 44], 1.0)
    assert "points_a" not in json.dumps(job_view(runner, d, j))  # the page reads the points from geometry.json


def test_the_surface_run_says_when_the_outline_moved(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Mutation: the key read from the run alone turns this red."""
    d, j = align_job(settings, fixture_pair)
    draw(d, j, LEFT)
    go(runner, d, j, "align", {"mode": "surface"})
    v = av.align_view(settings, d, j)
    assert v["modes"]["surface"]["outline_moved"] is False
    assert v["inliers"]["surface"]["held_out"] == {"n": 174, "within_3px": 173, "rmse_px": 1.18}
    assert v["modes"]["surface"]["metrics"]["surface"]["groove_inliers"][0] == 423  # the mode's own block comes along
    draw(d, j, RIGHT)
    assert av.align_view(settings, d, j)["modes"]["surface"]["outline_moved"] is True


def test_the_sources_put_after_first_with_the_full_still_beside_the_preview(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Reveal's slider shows After on the left. Mutation: the two photos swapped, or the preview's size given for the
    full still, turns this red."""
    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    go(runner, d, j, "align", {"mode": "loose"})
    v = av.align_view(settings, d, j)
    rows = v["sources"]
    assert [(s["key"], s["label"]) for s in rows][:4] == [
        ("reshot.after", "After"),
        ("reshot.before", "Before"),
        ("reshot.mask", "Change mask"),
        ("reshot.inliers", "Inlier map"),
    ]
    assert [s["mode"] for s in rows] == ["reshot"] * 4 + ["loose"] * 4
    assert [(s["w"], s["h"]) for s in rows[:4]] == [(30, 22), (30, 22), (30, 22), (W, H)]
    assert rows[0]["full"] == {"path": v["modes"]["reshot"]["stills"]["after"], "w": 60, "h": 44}


def test_the_picture_size_comes_from_the_header(tmp_path: Path) -> None:
    """Mutation: width and height swapped, or a progressive JPEG's frame header missed, turns this red."""
    import cv2
    import numpy as np

    im = np.zeros((30, 50, 3), np.uint8)
    for name, opt in (("a.jpg", []), ("p.jpg", [cv2.IMWRITE_JPEG_PROGRESSIVE, 1]), ("a.png", [])):
        cv2.imwrite(str(tmp_path / name), im, opt)
        assert picture_size(tmp_path / name) == [50, 30], name
    (tmp_path / "t.txt").write_text("no picture")
    (tmp_path / "cut.jpg").write_bytes(b"\xff\xd8\xff")
    assert [picture_size(tmp_path / n) for n in ("t.txt", "cut.jpg", "absent.jpg")] == [None, None, None]


def test_the_mask_is_transparent_at_the_previews_size(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Mutation: the mask written as it is (one opaque channel at full size) turns this red."""
    import cv2

    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    folder = d / "align" / "reshot"
    p = mask_overlay(folder, "change_mask.png")
    im = cv2.imread(str(p), cv2.IMREAD_UNCHANGED)
    assert p == folder / "overlays" / "change_mask.png" and im.shape == (22, 30, 4)
    assert im[0, 0, 3] == 0 and im[8, 10].tolist() == [255, 0, 255, 255]
    first = p.stat().st_mtime_ns
    assert mask_overlay(folder, "change_mask.png").stat().st_mtime_ns == first  # made once
    go(runner, d, j)
    assert not p.exists()  # the rerun's folder has no overlay of the old mask


# ---------------------------------------------------------------- the annotations


def test_annotations_are_saved_whole_and_come_back(settings: Settings, fixture_pair: str) -> None:
    """Mutation: an id or a time that changes on the second save, or `stale` written into the file, turns this red."""
    d, j = align_job(settings, fixture_pair)
    box = {"still": "B", "kind": "box", "role": "keep", "pts": [[1, 1], [9.5, 8]], "image": {"w": W, "h": H}}
    got = annotations.save(d, j, {"annotations": [outline(RIGHT, label="the wall"), box, dict(box)]})
    assert [a["id"] for a in got] == ["subject_1", "keep_1", "keep_2"] and got[0]["label"] == "the wall"
    assert [a["image"]["sha256"] for a in got[:2]] == [i["sha256"] for i in j["inputs"]]
    assert [a["stale"] for a in got] == [False] * 3
    saved = read_json(d / "annotations.json")
    assert set(saved[0]) == {"id", "still", "kind", "role", "pts", "image", "label", "at"}
    assert annotations.save(d, j, {"annotations": got}) == got == annotations.load(d, j)
    # a new shape in front of a named one takes a free id
    again = annotations.save(d, j, {"annotations": [dict(box), got[1]]})
    assert [a["id"] for a in again] == ["keep_2", "keep_1"]
    assert annotations.save(d, j, {"annotations": []}) == []
    write_json(d / "annotations.json", [dict(saved[0], image={"sha256": "0" * 64, "w": 9, "h": 9})])
    assert annotations.load(d, j)[0]["stale"] is True and annotations.subject(d, j) is None


@pytest.mark.parametrize(
    ("raw", "text"),
    [
        ("none", "the whole list"),
        ([outline(RIGHT), outline(LEFT)], "one subject polygon at most"),
        ([outline(RIGHT[:2])], "three points or more"),
        ([outline([[0, 0], [10, 10], [20, 20]])], "holds no area"),
        ([outline([[0, 0], [70, 0], [70, 40]])], "outside the photo"),
        ([outline([[0, 0], [10, float("nan")], [5, 9]])], "two numbers"),
        ([outline(RIGHT, still="B")], "a subject is a polygon on BEFORE"),
        ([outline(RIGHT, role="sky")], "a role is one of"),
        ([outline(RIGHT, image={"w": W})], "needs w and h"),
        ([outline(RIGHT, colour="red")], "no key colour"),
        ([outline(RIGHT, id="a b")], "an id is letters"),
        ([outline(RIGHT, id="x"), {**outline(RIGHT, id="x"), "role": "keep"}], "a keep is a box on AFTER"),
        ([7], "is an object"),
    ],
)
def test_a_bad_annotation_is_refused_and_the_file_stays(
    settings: Settings, fixture_pair: str, raw: Any, text: str
) -> None:
    """Mutation: the file written before the last check turns this red."""
    d, j = align_job(settings, fixture_pair)
    draw(d, j, LEFT)
    before = (d / "annotations.json").read_bytes()
    with pytest.raises(StudioError, match=text) as e:
        annotations.save(d, j, {"annotations": raw})
    assert e.value.code == 400 and (d / "annotations.json").read_bytes() == before


def test_an_outline_in_the_screens_pixels_is_refused_once_the_size_is_known(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """before_full.jpg is smaller than a large photo, so a page that forgets `full_scale` sends points that all lie
    inside the photo. Mutation: the size check dropped turns this red."""
    d, j = align_job(settings, fixture_pair)
    small = outline([[1, 1], [20, 1], [20, 20]], image={"w": 32, "h": 24})
    annotations.save(d, j, {"annotations": [small]})  # no alignment yet: the size is not known
    go(runner, d, j)
    with pytest.raises(StudioError, match="photo A is 64×48 px"):
        annotations.save(d, j, {"annotations": [small]})


# ---------------------------------------------------------------- the exports


def test_an_export_is_a_candidate_without_a_review_state(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """This flow has no page and no round (decision 7). Mutation: the spec's `review` read as absent (the rail then
    counts every export as unjudged) turns this red."""
    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    rec = go(runner, d, j, "render", {"name": "e1", "aspect": "9:16", "frame": "before"})
    assert rec["state"] == "done", rec.get("reason")
    v = job_view(runner, d, j)
    (c,) = v["candidates"]
    assert (c["name"], c["kind"], c["unjudged"], c["verdict"]) == ("e1", "full", False, None)
    assert "unjudged_reason" not in c and (c["style"], c["aspect"], c["frame"]) == ("wipe", "9:16", "before")
    row = job_row(settings, d, runner)
    assert row is not None and (row["candidates"], row["unjudged"], row["last_render"]) == (1, 0, "done")
    (e,) = v["align"]["exports"]
    assert [(f["name"], f["kind"]) for f in e["files"]] == [
        ("transition.mp4", "clip"),
        ("before.jpg", "photo"),
        ("after_aligned.jpg", "photo"),
    ]
    assert e["md5_mp4"] == next(o["md5"] for o in rec["outputs"] if o["path"].endswith(".mp4"))
    assert e["metrics"]["inliers"] == 481 and e["files"][0]["bytes"] > 0
    with pytest.raises(StudioError, match="never overwritten") as err:
        runner.start_stage(d, j, stage_def("align", "render"), {"name": "e1"})
    assert err.value.code == 409
    assert tiles(runner, d, j)["render"]["detail"] == "1 export"


def test_an_export_on_the_after_frame_lists_its_own_files_and_its_decode(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Under the studio's default frame the tool writes no before.jpg. Mutation: a fixed list of files (three dead
    links), or the frame count taken from the knob in place of the decode, turns this red."""
    d, j = align_job(settings, fixture_pair)
    assert go(runner, d, j, "render", {"aspect": "9:16"})["state"] == "done"
    r = render_view(settings, d, j, "full", "strict_wipe_9x16")
    assert [f["name"] for f in r["files"]] == [
        "transition.mp4",
        "after.png",
        "before_aligned.png",
        "before_coverage.png",
    ]
    assert (r["frames"], r["canvas"], r["fps"], len(r["steps"])) == (137, [108, 192], 30.0, 136)
    assert r["decode"]["frames"] == 137 and r["frames_available"] == 137


def test_an_encoder_crash_leaves_no_export(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The stills are written before the encoder starts and metrics.json after it. Mutation: the stage's terminal file
    set to a still (the half export then lists) turns this red."""
    d, j = align_job(settings, fixture_pair)
    monkeypatch.setenv("FAKE_FAIL", "video")
    rec = go(runner, d, j, "render", {"name": "e1"})
    t = tiles(runner, d, j)["render"]
    assert (rec["state"], rec["exit_code"], t["state"], t["detail"]) == ("failed", 1, "failed", "0 exports")
    assert job_view(runner, d, j)["candidates"] == [] and not (d / "tiny_1" / "e1").exists()


# ---------------------------------------------------------------- the copy into fixtures/


def listing(settings: Settings) -> list[str]:
    return sorted(p.name for p in settings.fixtures.iterdir())


def test_the_copy_into_fixtures_writes_the_photos_and_the_request(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Mutation: the `import_fixture` branch removed from Runner.after_done (no request reaches a session) turns this
    red; so does a copy that renames the original or drops its extension's case."""
    d, j = photos_job(settings, fixture_pair)
    originals = {i["path"]: (i["sha256"], os.stat(i["path"]).st_mtime_ns) for i in j["inputs"]}
    go(runner, d, j)
    rec = go(runner, d, j, "import_fixture", {"name": "tiny_2"})
    assert rec["state"] == "done", rec.get("reason")
    assert listing(settings) == ["tiny_1_F.jpg", "tiny_1_S.jpg", "tiny_2_F.JPG", "tiny_2_S.jpg"]
    assert [sha256_file(settings.fixtures / n) for n in ("tiny_2_S.jpg", "tiny_2_F.JPG")] == [
        i["sha256"] for i in j["inputs"]
    ]
    assert {p: (sha256_file(p), os.stat(p).st_mtime_ns) for p in originals} == originals
    row = "| tiny_2 | tiny_2_S.jpg | tiny_2_F.JPG | to fill | to fill | to fill | to fill |"
    copied = read_json(d / "fixture_import" / "import.json")
    assert copied["row"] == row and row.count("|") == 8  # seven columns
    (f,) = (d / "requests").glob("import_*.json")
    q = read_json(f)
    assert (q["kind"], q["name"], q["row"], q["record"]) == ("import", "tiny_2", row, rec["id"])
    assert q["alignments"]["reshot"]["inliers"] == 481 and list(q["alignments"]) == ["reshot"]
    v = av.fixture_view(d)
    assert v is not None and (v["name"], v["request"], v["answered"]) == ("tiny_2", f.name, False)
    t = tiles(runner, d, j)
    assert t["import_fixture"]["detail"] == "tiny_2 in fixtures/; its row waits for a session"
    assert t["align"]["stale"] is False  # a branch under the import, though it ran after the alignment
    # a taken name is refused, and both the photos and the request stay as they were (from another job of the same two
    # photos since 2026-12-26: this one copies its pair once, review F8)
    d2, j2 = photos_job(settings, fixture_pair)
    again = go(runner, d2, j2, "import_fixture", {"name": "tiny_2"})
    assert again["state"] == "refused" and "the name tiny_2 is taken" in again["reason"]
    assert len(listing(settings)) == 4 and len(list((d / "requests").glob("import_*.json"))) == 1


def test_a_request_that_cannot_be_written_fails_the_record_and_can_be_written_again(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The photos are in fixtures/ by then, so a rerun is refused as a taken name; the request has its own way back.
    Mutation: the record left `done` without its request turns this red."""
    d, j = photos_job(settings, fixture_pair)

    def full_disk(*_a: Any) -> None:
        raise OSError(28, "No space left on device")

    monkeypatch.setattr(process, "write_import_request", full_disk)
    rec = go(runner, d, j, "import_fixture", {"name": "tiny_2"})
    assert rec["state"] == "failed" and rec["reason"].startswith(
        "the photos are in fixtures/ and the request for their row was not written: OSError"
    )
    assert not (d / "stages" / rec["id"] / "done").exists() and not list((d / "requests").glob("*.json"))
    made = write_import_request(settings, d, j)
    assert write_import_request(settings, d, j) == made  # one request per copied pair
    assert len(list((d / "requests").glob("import_*.json"))) == 1


def test_the_copy_is_refused_for_a_fixture_and_without_a_name(settings: Settings, fixture_pair: str) -> None:
    """Mutation: the check dropped (match_4 copied to match_6) turns this red."""
    d, j = align_job(settings, fixture_pair)
    with pytest.raises(StudioError, match="this pair is the fixture tiny_1") as e:
        argv_of(settings, d, j, "import_fixture", {"name": "tiny_2"})
    assert e.value.code == 409
    d, j = photos_job(settings, fixture_pair)
    with pytest.raises(StudioError, match="name the pair as <group>_<n>") as e:
        argv_of(settings, d, j, "import_fixture")
    assert e.value.code == 400
    with pytest.raises(StudioError, match="no pair of this job was copied") as e:
        write_import_request(settings, d, j)
    assert e.value.code == 409


def script(root: Path) -> Any:
    """The import script of the tmp root as a module, so a step of it can be made to fail."""
    spec = importlib.util.spec_from_file_location("fixture_import_tmp", root / IMPORT_SCRIPT)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert root / "fixtures" == mod.FIXTURES
    return mod


def run_script(root: Path, out: Path, name: str, a: str = "tiny_1_S.jpg", b: str = "tiny_1_F.jpg") -> tuple[int, str]:
    args = ["--before", f"fixtures/{a}", "--after", f"fixtures/{b}", "--name", name, "--out", str(out)]
    p = subprocess.run([sys.executable, IMPORT_SCRIPT, *args], cwd=root, capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout + p.stderr


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("tiny_1", "fixtures/ holds tiny_1_F.jpg, tiny_1_S.jpg"),
        ("boxes_2", "MANIFEST.md has a row for it"),  # the second id of a row that lists two
        ("Tiny_2", "is not <group>_<n>"),
        ("tiny", "is not <group>_<n>"),
        ("../tiny_2", "is not <group>_<n>"),
    ],
)
def test_the_script_refuses_a_taken_or_a_bad_name(
    settings: Settings, fixture_pair: str, tmp_path: Path, name: str, text: str
) -> None:
    """A fresh clone holds the catalogue's rows and none of the photos. Mutation: the rows not read turns the second
    red."""
    (settings.fixtures / "MANIFEST.md").write_text("| id | before |\n|---|---|\n| boxes_1, boxes_2 | x.heic |\n")
    before = listing(settings)
    code, out = run_script(settings.root, tmp_path / "out", name)
    assert code == 2 and text in out and [ln for ln in out.splitlines() if ln.startswith("FAILED: ")]
    assert listing(settings) == before and not (tmp_path / "out").exists()


def test_the_script_leaves_both_photos_or_neither(
    settings: Settings, fixture_pair: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A cancel (SIGTERM, which the script turns into SystemExit) between the two copies, and a copy that differs from
    its original. Mutation: the copies written under their own names, or the clean-up only on a refusal, turns this
    red."""
    mod = script(settings.root)
    photos = [settings.fixtures / "tiny_1_S.jpg", settings.fixtures / "tiny_1_F.jpg"]
    before = listing(settings)
    real = mod.shutil.copyfile
    calls: list[Path] = []

    def cut(src: Path, dst: Path) -> None:
        real(src, dst)
        calls.append(dst)
        if len(calls) == 2:
            raise SystemExit(143)

    monkeypatch.setattr(mod.shutil, "copyfile", cut)
    with pytest.raises(SystemExit):
        mod.copy_pair("tiny_2", photos)
    assert len(calls) == 2 and listing(settings) == before
    monkeypatch.setattr(mod.shutil, "copyfile", lambda _src, dst: Path(dst).write_bytes(b"half a photo"))
    with pytest.raises(mod.Refused, match="differs from the original"):
        mod.copy_pair("tiny_2", photos)
    assert listing(settings) == before
    monkeypatch.setattr(mod.shutil, "copyfile", real)
    (settings.fixtures / "tiny_2_F.jpg").write_bytes(b"another run's photo")  # it came after the name was checked
    with pytest.raises(mod.Refused, match="is taken"):
        mod.copy_pair("tiny_2", photos)
    assert (settings.fixtures / "tiny_2_F.jpg").read_bytes() == b"another run's photo"
    assert listing(settings) == sorted([*before, "tiny_2_F.jpg"])


# ---------------------------------------------------------------- the fix round of 2026-12-26 (c_review_studio.md)


def test_two_imports_of_one_name_never_share_a_file(
    settings: Settings, fixture_pair: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review F1: a second run of one new name starts between the first one's copies and its links. The first is refused
    and the folder holds the second run's photos, as its rows say. Mutation: the part named without its run (the first
    run then links the second one's bytes under its own sha256) turns this red; so does a part that keeps mkstemp's
    0600, which the hard link would hand to the fixture."""
    mod = script(settings.root)
    one = [settings.fixtures / "tiny_1_S.jpg", settings.fixtures / "tiny_1_F.jpg"]
    two = [tmp_path / "x.jpg", tmp_path / "y.jpg"]
    for i, f in enumerate(two):
        f.write_bytes(b"another photo %d" % i)
    before = listing(settings)
    real, rows = mod.os.link, []

    def between(src: Path, dst: Path) -> None:
        monkeypatch.setattr(mod.os, "link", real)
        rows.extend(mod.copy_pair("tiny_2", two))
        real(src, dst)

    monkeypatch.setattr(mod.os, "link", between)
    with pytest.raises(mod.Refused, match="the name tiny_2 is taken"):
        mod.copy_pair("tiny_2", one)
    assert [sha256_file(settings.fixtures / str(r["file"])) for r in rows] == [r["sha256"] for r in rows]
    assert [r["sha256"] for r in rows] == [sha256_file(f) for f in two]
    assert listing(settings) == sorted([*before, "tiny_2_F.jpg", "tiny_2_S.jpg"])  # no part of either run is left
    plain = tmp_path / "plain"
    plain.write_text("x")
    assert os.stat(settings.fixtures / "tiny_2_S.jpg").st_mode == os.stat(plain).st_mode


def test_an_import_stopped_before_its_record_takes_the_photos_back(
    settings: Settings, fixture_pair: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review F7: a SIGTERM (SystemExit in the script) after the last link and before import.json. Mutation:
    import.json written after the clean-up's reach turns this red."""
    mod = script(settings.root)
    before = listing(settings)
    monkeypatch.setattr(mod.json, "dumps", lambda *_a, **_k: (_ for _ in ()).throw(SystemExit(143)))
    args = ["--before", "fixtures/tiny_1_S.jpg", "--after", "fixtures/tiny_1_F.jpg", "--name", "tiny_2"]
    monkeypatch.setattr(sys, "argv", ["fixture_import.py", *args, "--out", str(tmp_path / "out")])
    monkeypatch.chdir(settings.root)
    monkeypatch.setattr(mod.signal, "signal", lambda *_a: None)
    with pytest.raises(SystemExit):
        mod.main()
    assert listing(settings) == before and not (tmp_path / "out" / "import.json").exists()


@pytest.mark.parametrize("how", ["cancelled", "lost"])
def test_a_cut_import_whose_photos_are_in_place_says_so(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch, how: str
) -> None:
    """Review F7: the photos were linked, and the record's folder went with the cancel or the stop. Mutation: the
    sentence dropped from either path, or said when fixtures/ holds other photos of that name, turns this red."""
    d, j = photos_job(settings, fixture_pair)
    slow = settings.root / IMPORT_SCRIPT
    slow.write_text(
        slow.read_text().replace("def main() -> int:", "def main() -> int:\n    import time; time.sleep(30)")
    )
    if how == "lost":
        monkeypatch.setattr(Runner, "_wait", lambda *_a: None)  # its server is gone, so nobody waits for it
    rec = runner.start_stage(d, j, stage_def("align", "import_fixture"), {"name": "tiny_2"})
    for i, name in zip(j["inputs"], ("tiny_2_S.jpg", "tiny_2_F.JPG"), strict=True):
        (settings.fixtures / name).write_bytes(Path(i["path"]).read_bytes())
    said = "both photos are in fixtures/ as tiny_2"
    if how == "cancelled":
        assert said in runner.cancel(d, rec["id"])["reason"]
    else:
        os.killpg(rec["pid"], 9)
        runner.procs[d.name, rec["id"]].wait()
        fresh = Runner(settings, FLAGS)
        got = fresh.finalize(d, rec["id"], None)
        assert got is not None and got["state"] == "lost" and said in got["reason"]
    (settings.fixtures / "tiny_2_S.jpg").write_bytes(b"another photo")
    rec = dict(read_json(d / "stages" / rec["id"] / "stage.json"))
    assert process.copied_anyway(settings, rec) == ""


def test_a_job_copies_its_pair_once(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Review F8: a second copy under another name replaced the first one's import.json. Mutation: the check dropped
    turns this red."""
    d, j = photos_job(settings, fixture_pair)
    assert go(runner, d, j, "import_fixture", {"name": "tiny_2"})["state"] == "done"
    kept = (d / "fixture_import" / "import.json").read_bytes()
    n = len(records(d))
    with pytest.raises(StudioError, match="this pair is in fixtures/ already, as tiny_2") as e:
        runner.start_stage(d, j, stage_def("align", "import_fixture"), {"name": "tiny_3"})
    assert e.value.code == 409 and len(records(d)) == n and len(listing(settings)) == 4
    assert (d / "fixture_import" / "import.json").read_bytes() == kept


@pytest.mark.parametrize("name", ["Tiny_2", "tiny", "../tiny_2", "--help", "tiny_2\n"])
def test_a_bad_fixture_name_is_refused_before_the_script_starts(
    settings: Settings, fixture_pair: str, name: str
) -> None:
    """Review N1 and N2. Mutation: the package's pattern another than the script's, or `$` in place of `\\Z`, turns
    this red (the knob is trimmed, so the last name reaches the pattern without its newline and is a good one)."""
    d, j = photos_job(settings, fixture_pair)
    assert align.FIXTURE_NAME_RE.pattern == script(settings.root).NAME_RE.pattern
    assert align.FIXTURE_NAME_RE.match("tiny_2\n") is None
    if name.strip() == "tiny_2":
        assert "tiny_2" in argv_of(settings, d, j, "import_fixture", {"name": name})
        return
    with pytest.raises(StudioError, match="lowercase letters and digits, one underscore, a number") as e:
        argv_of(settings, d, j, "import_fixture", {"name": name})
    assert e.value.code == 400


def test_a_fit_says_how_much_of_the_photo_its_points_span(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """The critique's finding 3: the share of BEFORE inside the convex hull of the points, and `narrow` under the
    floor. The fake's points lie on a grid over the left half, so the hull is under half of the photo. Mutation: the
    points' bounding box taken for the hull, the area divided by the working copy's, or the floor turned round turns
    this red."""
    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    s = av.align_view(settings, d, j)["inliers"]["reshot"]
    xs, ys = 0.95 * W / 2, 24 / 40 * H  # 481 points: 24 full rows of 20 and one point in the next
    assert s["spread"] == pytest.approx(xs * ys / (W * H), abs=0.02) and s["narrow"] is False
    triangle = [[0, 0], [10, 0], [0, 10], [2, 2], [5, 5]]  # one inside, one on an edge
    assert av.spread(triangle, [20, 20]) == pytest.approx(50 / 400)
    assert av.spread([[0, 0], [5, 5], [10, 10]], [20, 20]) == 0.0 and av.spread([], [20, 20]) is None
    g = d / "align" / "reshot" / "geometry.json"
    write_json(g, {**read_json(g), "points_a": [[x / 5, y / 5] for x, y in triangle]})
    s = av.align_view(settings, d, j)["inliers"]["reshot"]
    assert s["spread"] < av.SPREAD_FLOOR and s["narrow"] is True


def test_the_map_chip_reads_the_count_it_has(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """The critique's defect 23: "no inlier on the subject" stood over an outline that held one point. Mutation: the
    chip's text fixed again turns this red."""
    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    draw(d, j, RIGHT)
    assert av.align_view(settings, d, j)["inliers"]["reshot"]["chip"] == "no inlier on the subject"
    draw(d, j, [[0, 0], [1.5, 0], [1.5, 1], [0, 1]])  # the first of the grid's points
    s = av.align_view(settings, d, j)["inliers"]["reshot"]
    assert (s["inside"], s["chip"]) == (1, "1 of 481 points on the subject")


def test_a_photo_can_be_drawn_on_before_the_first_alignment(settings: Settings, fixture_pair: str) -> None:
    """Backlog T147: the view names a reduced picture of each photo and the size of the whole one. Mutation: the size
    read off the reduced picture, or a HEIC promised one, turns this red."""
    import cv2
    import numpy as np

    big = settings.root / "photos"
    big.mkdir()
    cv2.imwrite(str(big / "wide.jpg"), np.full((1500, 3000, 3), 90, np.uint8))
    (big / "phone.HEIC").write_bytes(b"a format cv2 does not read")
    j = create_pair_job(settings, a="photos/wide.jpg", b="photos/phone.HEIC", flow="align")
    d = settings.root / j["root"]
    v = av.align_view(settings, d, j)["photos"]
    assert v["B"] is None
    assert (v["A"]["w"], v["A"]["h"], v["A"]["size"]) == (1400, 700, [3000, 1500])
    assert v["A"]["path"].startswith(f"/api/jobs/{j['id']}/photo/0.jpg?m=")
    pts = [[2000, 100], [2900, 100], [2900, 1400]]
    annotations.save(d, j, {"annotations": [outline(pts, image={"w": 3000, "h": 1500})]})
    assert "2000,100;2900,100;2900,1400" in argv_of(settings, d, j, "align", {"mode": "surface"})


def test_a_drawing_is_refused_in_words_and_its_time_is_a_time(settings: Settings, fixture_pair: str) -> None:
    """The critique's finding 19 ("annotation 0") and review N4. Mutation: the list's index back in the sentence, or
    any text kept as `at`, turns this red."""
    d, j = align_job(settings, fixture_pair)
    with pytest.raises(StudioError, match=r"^the outline: the point \[900, 1\] is outside the photo"):
        draw(d, j, [[900, 1], [2, 2], [3, 9]])
    keep = {"still": "B", "kind": "box", "role": "keep", "image": {"w": W, "h": H}}
    boxes = [{**keep, "pts": [[1, 1], [9, 9]]}, {**keep, "pts": [[1, 1], [99, 9]]}]
    with pytest.raises(StudioError, match=r"^box 2 to keep: the point \[99, 9\] is outside"):
        annotations.save(d, j, {"annotations": [outline(LEFT), *boxes]})
    a, b = annotations.save(
        d, j, {"annotations": [outline(LEFT, at="x" * 5000), {**boxes[0], "at": "2026-12-26T10:00:00"}]}
    )
    assert len(a["at"]) < 40 and b["at"] == "2026-12-26T10:00:00"


def test_the_mask_is_encoded_outside_the_lock(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Review N5: every record write of every job waited for one mask's first request. Mutation: the encode back under
    the lock turns this red; so does a mask of a folder that a rerun replaced meanwhile."""
    import threading

    import cv2

    d, j = align_job(settings, fixture_pair)
    go(runner, d, j)
    folder = d / "align" / "reshot"
    lock = threading.Lock()

    real = cv2.imencode
    seen: list[bool] = []
    try:
        cv2.imencode = lambda *a: (seen.append(lock.locked()), real(*a))[1]
        assert mask_overlay(folder, "change_mask.png", lock).is_file() and seen == [False]
        (folder / "overlays" / "change_mask.png").unlink()

        def rerun(*a: Any) -> Any:
            (folder / "change_mask.png").write_bytes(b"another run's mask")
            return real(*a)

        cv2.imencode = rerun
        with pytest.raises(StudioError, match="ran again") as e:
            mask_overlay(folder, "change_mask.png", lock)
        assert e.value.code == 409 and not (folder / "overlays" / "change_mask.png").exists()
    finally:
        cv2.imencode = real
