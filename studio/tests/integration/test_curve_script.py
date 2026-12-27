"""A leg's `curve` in the real loop_seq.py, run by the main venv: the studio's copies of its rules and of its eases
hold, and a render paces its frames by the points. The stills are two small pictures in a tmp folder; every leg here is
a dissolve, so no model is loaded."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs.changes import curve_fault
from reveal_studio.registry.schema import EASES, METHODS
from reveal_studio.views.timeline import PACES, plan_steps
from reveal_studio.views.timeline import _curve as curve_model

from ..conftest import REPO
from ..test_curve import BROKEN, HOLD, SOUND

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "scripts/research/loop_seq.py"
ASK = """import json, sys
sys.path.insert(0, "scripts/research")
import loop_seq as L
print(json.dumps([L.curve_fault(s) for s in json.load(sys.stdin)]))
"""

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


def python(*args: str, given: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(MAIN_PY), *args], cwd=str(REPO), input=given, capture_output=True, text=True, timeout=120
    )


def test_the_studio_refuses_what_the_script_refuses_in_the_same_words() -> None:
    """Mutation: one rule, one method or one word changed on either side."""
    steps: list[Json] = [{"to": 1, "curve": c} for _, c in SOUND] + [{"to": 1, "curve": c} for _, c, _ in BROKEN]
    steps += [{"to": 1, "method": m, "curve": HOLD} for m in METHODS] + [{"key": 0, "curve": HOLD}]
    p = python("-c", ASK, given=json.dumps(steps))
    assert p.returncode == 0, p.stderr
    script = json.loads(p.stdout)
    assert script == [curve_fault(s) for s in steps]
    assert sum(why is None for why in script) == len(SOUND) + 7  # the seven methods that take one


@pytest.fixture
def prep(tmp_path: Path) -> Path:
    """Two flat stills, 60 and 200 grey, 64x48."""
    d = tmp_path / "in"
    d.mkdir()
    for i, grey in enumerate((60, 200)):
        cv2.imwrite(str(d / f"k{i}.png"), np.full((48, 64, 3), grey, np.uint8))
    write_json(d / "prep.json", {"canvas": [64, 48], "frames": [{}, {}], "reference": 0})
    return d


def render(prep: Path, name: str, steps: list[Json]) -> tuple[subprocess.CompletedProcess[str], Path]:
    out = prep.parent / name
    plan: dict[str, Any] = {"in": str(prep), "crf": 0, "gif_long": 64, "timeline": steps}
    write_json(prep.parent / f"{name}.json", plan)
    return python(SCRIPT, "render", str(prep.parent / f"{name}.json"), "--out", str(out)), out


def legs(**each: Json) -> list[Json]:
    """A hold, then one dissolve of 9 frames per entry, there and back."""
    rows = [{"to": (i + 1) % 2, "n": 9, "method": "dissolve", **keys} for i, keys in enumerate(each.values())]
    return [{"key": 0, "hold": 1}, *rows]


def test_the_drawn_speed_of_each_ease_is_the_one_the_script_renders(prep: Path) -> None:
    """Nine frames of a leg stand at u 0.1 to 0.9, where the timeline's model draws the ease. Mutation: one formula of
    PACES changed, or an ease that only the script has."""
    assert set(PACES) == set(EASES)
    steps = legs(**{e: {"ease": e} for e in EASES})
    p, out = render(prep, "eases", steps)
    assert p.returncode == 0, p.stderr
    rows = read_json(out / "frames.json")
    for row in plan_steps({"timeline": steps})[1:]:
        model = curve_model(row["i"], row["st"])
        assert model is not None
        drawn = [t for _, t in model["ease_points"][1:-1]]
        assert [r["t"] for r in rows if r["step"] == row["i"]] == drawn, row["st"]["ease"]
    assert "curves" not in read_json(out / "measure.json") and " curve [" not in p.stderr


def test_a_curve_paces_the_frames_and_stands_in_the_record(prep: Path) -> None:
    """A curve through an ease's own values gives that ease's clip byte for byte, whatever `ease` says beside it; a rest
    in the curve is a rest in the clip. Mutation: the curve read as an addition to the ease, or a wrong line between two
    points."""
    sine = [[u / 10, PACES["sine"](u / 10)] for u in range(1, 10)]
    _, a = render(prep, "ease", legs(there={"ease": "sine"}, back={"ease": "sine"}))
    p, b = render(prep, "same", legs(there={"ease": "snap", "curve": sine}, back={"curve": sine}))
    assert p.returncode == 0, p.stderr
    assert (a / "loop.mp4").read_bytes() == (b / "loop.mp4").read_bytes()
    p, out = render(prep, "rest", legs(there={"ease": "snap", "curve": HOLD}))
    m, rows = read_json(out / "measure.json"), read_json(out / "frames.json")
    assert [r["t"] for r in rows[1:]] == [0.125, 0.25, 0.375, 0.5, 0.5, 0.5, 0.625, 0.75, 0.875]
    assert m["curves"] == {"1": [[0, 0], *HOLD, [1, 1]]}
    assert "render: step 1 curve [[0.0, 0.0], [0.4, 0.5], [0.6, 0.5], [1.0, 1.0]]" in p.stderr
    assert max(m["steps"][4:6]) < 0.3 < 10 < min(m["steps"][:4] + m["steps"][6:])


def test_the_script_stops_on_a_broken_curve_before_it_renders(prep: Path) -> None:
    """Exit 2 with the step and the point, and no folder. Mutation: check_curves called after the folder is made, or the
    curve read without its check."""
    p, out = render(prep, "bad", legs(there={}, back={"curve": [[0.5, 0.5], [0.4, 0.6]]}))
    assert p.returncode == 2 and not out.exists()
    assert p.stderr.strip().splitlines()[-1].startswith("FAILED: step 2: point 2 of the curve, [0.4, 0.6], does not")
