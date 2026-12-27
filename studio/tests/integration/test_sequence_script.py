"""The sequence flow over the real join_clips.py by the main venv (2026-12-27): the timeline's lengths against the
script's own counts, the stills of a joint, and the command a record keeps. The transitions are the fake's, whose frames
are flat greys; tests/integration/test_join_clips.py tests the script itself."""

from __future__ import annotations

import subprocess
from dataclasses import replace
from pathlib import Path

import cv2
import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_job, find_job
from reveal_studio.registry.sequence import count_at
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner

from ..conftest import FLAGS, REPO
from ..test_first_cut import related
from ..test_sequence_flow import clip, joins, look, make, photo

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "scripts/research/join_clips.py"

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


@pytest.fixture
def real(settings: Settings) -> Runner:
    """The tmp root with the real script in place of its fake, run by the main venv."""
    (settings.root / SCRIPT).write_text((REPO / SCRIPT).read_text())
    related(settings)
    return Runner(replace(settings, python=MAIN_PY), FLAGS)


def test_the_timeline_counts_as_the_script_does(real: Runner, tmp_path: Path) -> None:
    """Four rates in one sequence, a trim at each end and an odd hold. The unit tests hold the same lengths against the
    fake, which copies the line. Mutation: `count_at` rounded to even, or a joint counted with its two end frames."""
    settings = real.settings
    files = [
        clip(tmp_path / "a.mp4", 31, 29.97),
        photo(tmp_path / "b.jpg", 90),
        clip(tmp_path / "c.mp4", 50, 25),
        clip(tmp_path / "d.mp4", 24, 24, (48, 64)),
        photo(tmp_path / "e.png", 30, (60, 80)),
        clip(tmp_path / "f.mp4", 40, 60),
    ]
    j = create_job(settings, "sequence", files=[str(f) for f in files], seq="rates")
    at = find_job(settings, j["id"]), j
    assert make(real, at)["state"] == "done"
    rows = [("/items/0/in", 4, None), ("/items/2/out", 47, None), ("/items/1/hold_s", 0.85, 2.0)]
    changes = [{"target": "plan", "path": p, "from": old, "to": to} for p, to, old in rows]
    wk.add_changes(settings, *at, {"changes": changes}, coerce)
    before = look(settings, at)
    assert make(real, at)["state"] == "done"
    doc = joins(at[0])[-1]
    v = look(settings, at)
    want = {x["id"]: x["n"] for x in [*v["items"], *v["joints"]]}
    assert v["canvas"]["fps"] == 29.97003 and {p["id"]: p["frames"] for p in doc["parts"]} == want
    assert doc["counted"] == doc["frames"] == sum(want.values()) and len(want) == 11
    assert [i["n"] for i in before["items"]] == [i["n"] for i in v["items"]]
    for p in doc["parts"]:
        if p["kind"] != "photo":
            assert p["frames"] == count_at(p["out"] - p["in"], p["fps"], doc["fps"]), p["id"]


def test_the_two_frames_of_a_joint_are_the_ones_beside_it(real: Runner, tmp_path: Path) -> None:
    """Mutation: the frame at `out` in place of the one before it, or a still in its file's own shape."""
    settings = real.settings
    files = [clip(tmp_path / "a.mp4", 30, 30), clip(tmp_path / "b.mp4", 30, 30, (48, 64), base=100)]
    j = create_job(settings, "sequence", files=[str(f) for f in files], seq="two")
    at = find_job(settings, j["id"]), j
    make(real, at)
    changes = [
        {"target": "plan", "path": p, "from": None, "to": to} for p, to in (("/items/0/out", 20), ("/items/1/in", 9))
    ]
    wk.add_changes(settings, *at, {"changes": changes}, coerce)
    make(real, at)
    (joint,) = look(settings, at)["joints"]
    a, b = (cv2.imread(str(at[0] / joint["stills"][x])) for x in "ab")
    assert a is not None and b is not None and a.shape == b.shape == (48, 64, 3)
    assert abs(float(a.mean()) - (20 + 5 * 19)) < 4 and abs(float(b.mean()) - (100 + 5 * 9)) < 4
    said: Json = read_json((at[0] / joint["stills"]["a"]).parent.parent / "stills.json")
    assert [(said["joints"][0][x]["item"], said["joints"][0][x]["frame"]) for x in "ab"] == [("i1", 19), ("i2", 9)]


def test_a_records_command_joins_again_from_a_shell(real: Runner, tmp_path: Path) -> None:
    """Mutation: the resolved copy written after the argv, or a path in it that only the job folder can read."""
    settings = real.settings
    files = [photo(tmp_path / "a.jpg", 60), photo(tmp_path / "b.jpg", 160)]
    j = create_job(settings, "sequence", files=[str(f) for f in files], seq="again")
    at = find_job(settings, j["id"]), j
    make(real, at)
    rec = next(r for r in records(at[0]) if r["stage"] == "render")
    argv = [str(x) for x in rec["argv"]]
    argv[argv.index("--out") + 1] = str(tmp_path / "once_more")
    p = subprocess.run(argv, cwd=settings.root, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr[-800:]
    again = read_json(tmp_path / "once_more/join.json")
    assert again["md5_mp4"] == joins(at[0])[0]["md5_mp4"]
