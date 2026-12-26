"""Two inputs that stopped the real loop_seq.py, run by the main venv on a tmp folder: `measure` without the YuNet model
(backlog T78) and `page` without --order on a root that also holds drafts/ (T79)."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pytest

from reveal_studio.fs import Json, read_json, write_json

from ..conftest import REPO

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "scripts/research/loop_seq.py"
NO_MODEL = """import sys
from pathlib import Path
sys.path.insert(0, "scripts/research")
import rife_probe
rife_probe.FACE_MODEL = Path("/no/such/model.onnx")
import loop_seq
sys.argv = ["loop_seq.py", *sys.argv[1:]]
loop_seq.main()
"""
"""loop_seq.py as it runs on a machine without the face model; models and scripts stay as they are."""
MEASURE: Json = {
    "frames": 9,
    "seconds": 0.36,
    "canvas": [64, 48],
    "generated_frames": 2,
    "generated_share": 0.222,
    "dexp_max": 0.01,
    "step_mean": 1.0,
    "step_max": 2.0,
    "step_max_at": 3,
    "seam_step": 1.0,
    "faces_keyframes": [1],
    "faces_per_frame": [1] * 9,
    "render_s": 1.0,
    "gif_bytes": 1000,
    "md5_mp4": "0" * 32,
}

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


def script(*args: str, wrapper: str | None = None) -> subprocess.CompletedProcess[str]:
    head = [str(MAIN_PY), "-c", wrapper] if wrapper else [str(MAIN_PY), SCRIPT]
    return subprocess.run([*head, *args], cwd=str(REPO), capture_output=True, text=True, timeout=120)


def test_measure_without_the_face_model_writes_its_measures(tmp_path: Path) -> None:
    """Mutation: `measures_of` catching SystemExit only, as before (OpenCV raises cv2.error: exit 1, no measures)."""
    mp4 = tmp_path / "clip.mp4"
    w = cv2.VideoWriter(str(mp4), cv2.VideoWriter.fourcc(*"mp4v"), 25, (64, 48))
    for i in range(4):
        w.write(np.full((48, 64, 3), 60 + 20 * i, np.uint8))
    w.release()
    p = script("measure", str(mp4), "--out", str(tmp_path / "out"), wrapper=NO_MODEL)
    assert p.returncode == 0, p.stderr
    m = read_json(tmp_path / "out" / "measure.json")
    assert (m["frames"], len(m["steps"]), m["faces_per_frame"]) == (4, 3, [])
    assert "INFO measures: no face counts: " in p.stderr and "/no/such/model.onnx" in p.stderr


def page_root(root: Path, *, prep: bool = True) -> Path:
    """A run folder with one sequence (its prep and one render) and a draft straight under drafts/, as the angel run
    of 2026-11-04 holds one."""
    if prep:
        for i in range(2):
            (root / "in" / "tiny").mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(root / "in" / "tiny" / f"k{i}.png"), np.full((48, 64, 3), 60 + 40 * i, np.uint8))
        frames = [{"method": "reference"}, {"method": "sift+magsac", "inliers": 99}]
        write_json(root / "in/tiny/prep.json", {"frames": frames, "reference": 0, "canvas": [64, 48], "cuts": []})
    plan = {"title": "a clip", "gag": "a test", "timeline": [{"key": 0, "hold": 3}, {"to": 0, "n": 2}]}
    for v in ("tiny/c1", "drafts/d1") if prep else ("drafts/d1",):
        write_json(root / v / "measure.json", MEASURE)
        write_json(root / v / "plan.json", plan)
    return root


def test_a_page_without_order_leaves_a_folder_without_a_prep_off(tmp_path: Path) -> None:
    """The page lists the sequences and says which folder it left off; its bytes are the page's of `--order tiny`, and
    a folder named by --order is never left off in silence. Mutation: the skip removed (exit 1 on
    in/drafts/prep.json, no page), or the skip applied to an explicit order."""
    root = page_root(tmp_path / "run")
    named = script("page", "--root", str(root), "--out", str(root / "named.html"), "--order", "tiny")
    assert named.returncode == 0, named.stderr
    p = script("page", "--root", str(root), "--out", str(root / "index.html"))
    assert p.returncode == 0, p.stderr
    assert (root / "index.html").read_bytes() == (root / "named.html").read_bytes()
    assert "INFO page: drafts/ holds 1 renders and no " in p.stderr and "page: " not in named.stderr
    assert json.loads(p.stdout)["sequences"] == ["drafts", "tiny"]  # the listing keeps what it printed before
    asked = script("page", "--root", str(root), "--out", str(root / "asked.html"), "--order", "tiny,drafts")
    assert asked.returncode != 0 and not (root / "asked.html").exists()


def test_a_page_of_a_root_without_a_sequence_is_refused(tmp_path: Path) -> None:
    """Mutation: the refusal removed (the root's only folder is left off and an empty page reads as success)."""
    root = page_root(tmp_path / "run", prep=False)
    p = script("page", "--root", str(root), "--out", str(root / "index.html"))
    assert p.returncode == 2 and p.stderr.splitlines()[-1].startswith("FAILED: page: no sequence under")
    assert not (root / "index.html").exists()
