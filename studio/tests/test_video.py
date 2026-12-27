"""media/video.py over the fake join_clips.py, and the arithmetic of the real script as functions (its module level
needs cv2 and numpy only, which this venv holds). Whole runs of the real script: integration/test_join_clips.py."""

from __future__ import annotations

import importlib.util
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.media.video import probe, still

from .conftest import REPO


@pytest.fixture(scope="module")
def J() -> Any:
    """The real script as a module."""
    spec = importlib.util.spec_from_file_location("join_clips_under_test", REPO / "scripts/research/join_clips.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # its dataclass looks its own module up
    try:
        spec.loader.exec_module(mod)
        yield mod
    finally:
        del sys.modules[spec.name]


def clip(path: Path, n: int = 12, fps: float = 25, size: tuple[int, int] = (64, 48)) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), fps, size)
    for i in range(n):
        vw.write(np.full((size[1], size[0], 3), 10 + 20 * i, np.uint8))
    vw.release()
    return path


# ------------------------------------------------------------------ the package's reader
def test_probe_and_still_ask_the_script(settings: Settings, tmp_path: Path) -> None:
    """Mutation: the canvas left out of still's argv, or `at` sent as "first" always."""
    f = clip(settings.root / "benchmarks/runs/a.mp4")
    doc = probe(settings, f)
    assert (doc["kind"], doc["size"], doc["fps"], doc["frames"]) == ("clip", [64, 48], 25, 12)
    out = tmp_path / "joints/j1/a.png"
    assert still(settings, f, "last", out)["frame"] == 11
    whole = cv2.imread(str(out))
    assert whole is not None and whole.shape == (48, 64, 3) and abs(float(whole.mean()) - 230) < 6
    assert still(settings, f, 3, out, (32, 40))["frame"] == 3
    cut = cv2.imread(str(out))
    assert cut is not None and cut.shape == (40, 32, 3) and abs(float(cut.mean()) - 70) < 6


def test_a_refusal_keeps_the_scripts_sentence(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    """A refusal is a 409 with the FAILED: line's words, any other end a 500 that points at the log. Mutation: the exit
    code ignored (the JSON of an empty stdout), or the prefix kept."""
    f = clip(settings.root / "a.mp4")
    with pytest.raises(StudioError) as e:
        still(settings, f, 12, settings.root / "x.png")
    assert e.value.code == 409 and str(e.value) == "a.mp4 holds 12 frames; frame 12 is not one of them"
    monkeypatch.setenv("FAKE_FAIL", "probe")
    with pytest.raises(StudioError) as e:
        probe(settings, f)
    assert e.value.code == 500 and "log" in str(e.value)


# ------------------------------------------------------------------ the script's arithmetic
@pytest.mark.parametrize(
    ("n", "rate", "fps", "frames"),
    [(50, 25, 30, 60), (90, 30, 30, 90), (60, 60, 30, 30), (1, 30, 25, 1), (1, 60, 24, 1), (25, 30, 25, 21),
     (300, 29.97003, 30, 300), (900, 29.97003, 30, 901), (1.5, 1, 30, 45), (0.35, 1, 30, 11), (0, 1, 30, 1),
     (0.58, 1, 25, 14), (600, 29.97003, 25, 500), (3, 59.94006, 29.97003, 1)],
)  # fmt: skip
def test_how_many_frames_a_part_becomes(J: Any, n: float, rate: float, fps: float, frames: int) -> None:
    """25 at 30 fps are 20.83 at 25, and a hold of 0.35 s is 10.5 frames: a half goes up. Mutation: the half left out,
    round() in its place (10), or the floor of 1. The last three are halves that floats put just below: exact fractions
    turn them red, and the timeline, which computes the same line, would then be one frame off."""
    assert J.count_at(n, rate, fps) == frames


def test_which_source_frame_each_output_frame_shows(J: Any) -> None:
    """Both ends always, equal rates one to one, the nearest in time, the earlier of two as near. Mutation: `<` made
    `<=` in pick, `steps` made `count`, or the walk started half a step late."""
    even = [512 * i for i in range(50)]
    assert J.pick(even, 50) == list(range(50))
    up = J.pick(even, 60)
    assert (up[0], up[-1]) == (0, 49) and up == sorted(up) and set(up) == set(range(50))
    down = J.pick(even, 25)
    assert (down[0], down[-1]) == (0, 49) and len(set(down)) == 25
    assert J.pick([0, 20, 40, 61, 81], 5) == [0, 1, 2, 3, 4]  # 29.97 written in a file of 600 ticks a second
    assert J.pick([0, 10, 90, 100], 5) == [0, 1, 1, 2, 3]  # 0, 25, 50 (as near to 10 as to 90), 75, 100
    assert J.pick([0, 1, 2], 1) == [0] and J.pick([7], 3) == [0, 0, 0]


@pytest.mark.parametrize(
    ("size", "long", "canvas"),
    [((1920, 1440), 480, (480, 360)), ((1588, 1920), 480, (396, 480)), ((641, 479), 0, (640, 478)),
     ((320, 240), 480, (320, 240)), ((1000, 1501), 480, (320, 480)), ((1366, 1770), 480, (370, 480))],
)  # fmt: skip
def test_the_canvas_of_a_draft(J: Any, size: Any, long: int, canvas: Any) -> None:
    """The last is the size of loop_seq.py's drafts on that canvas. Mutation: a small canvas enlarged, or round() left
    out."""
    assert J.canvas_of(size, long) == canvas


HEVC = """Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'hlg90.mov':
  Stream #0:0[0x1]: Video: hevc (Main 10) (hvc1 / 0x31637668), yuv420p10le(tv, bt2020nc/bt2020/arib-std-b67, progressive), 192x108 [SAR 1:1 DAR 16:9], 93 kb/s, 30 fps, 30 tbr, 15360 tbn (default)
        displaymatrix: rotation of -90.00 degrees
  Stream #0:1[0x2]: Audio: aac (LC) (mp4a / 0x6134706D), 44100 Hz, mono, fltp, 70 kb/s (default)
Stream mapping:
  Stream #0:0 -> #0:0 (hevc (native) -> rawvideo (native))"""  # noqa: E501
INTERLACED = "  Stream #0:0[0x1](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(tv, bt470bg, top first), 720x576 [SAR 1:1 DAR 5:4], 1177 kb/s, 25 fps, 25 tbr"  # noqa: E501
COVER = """  Stream #0:1[0x0]: Video: mjpeg (Baseline), yuvj444p(pc, bt470bg/unknown/unknown), 160x120, 90k tbr, 90k tbn (attached pic)
  Stream #0:0[0x2](und): Video: h264 (High) (avc1 / 0x31637661), yuv420p(progressive), 160x120 [SAR 1:1 DAR 4:3], 144 kb/s, 29.97 fps"""  # noqa: E501


def test_what_a_file_says_of_itself(J: Any) -> None:
    """Three headers as ffmpeg 7.1 printed them on 2026-12-27: a phone's HDR portrait with sound, one name that stands
    for all three tags beside a field order, and a cover picture that is not the clip. Mutation: the sign of the turn,
    `unknown` kept as a name, or the attached picture taken for the clip."""
    h = J.header_of(HEVC)
    assert (h["codec"], h["turn"], h["sound"], h["rate"]) == ("hevc", 90, True, 30)
    assert h["colour"] == {"range": "tv", "matrix": "bt2020nc", "primaries": "bt2020", "transfer": "arib-std-b67"}
    h = J.header_of(INTERLACED)
    assert h["colour"] == {"range": "tv", "matrix": "bt470bg", "primaries": "bt470bg", "transfer": "bt470bg"}
    h = J.header_of(COVER)
    assert (h["codec"], h["sound"], h["turn"], h["rate"]) == ("h264", False, 0, Fraction("29.97"))
    assert set(h["colour"].values()) == {None}


def test_the_plan_of_a_join_needs_no_file(J: Any) -> None:
    """The sum is known before anything is opened, from the sequence alone. Mutation: a joint's two ends counted in."""
    items: list[Json] = [
        {"id": "a", "kind": "clip", "path": "/no/a.mp4", "fps": 30, "frames": 90, "in": 10, "out": 80},
        {"id": "b", "kind": "photo", "path": "/no/b.jpg", "hold_s": 2.0},
        {"id": "c", "kind": "clip", "path": "/no/c.mp4", "fps": 25, "frames": 50},
    ]
    joint = {"id": "j", "between": ["b", "c"], "path": "/no/j.mp4", "fps": 30, "frames": 30}
    parts, cuts, fps = J.plan({"canvas": {"size": [640, 480], "fps": 30}, "items": items, "joints": [joint]})
    assert [(p["kind"], p["frames"]) for p in parts] == [("clip", 70), ("photo", 60), ("joint", 28), ("clip", 60)]
    assert cuts == [{"id": None, "between": ["a", "b"], "at": 70}] and fps == 30
