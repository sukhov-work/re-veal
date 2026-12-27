"""The real join_clips.py by the main venv (2026-12-27): clips made here carry their frame's number in the picture,
so every claim about a frame ("the last one", a trim, a joint without its ends) is read back from pixels. They are made
by the ffmpeg the script itself uses. Two clips the tools rendered are read too, whichever this laptop still has."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.fs import Json, read_json

from ..conftest import FAKES, REPO

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = REPO / "scripts/research/join_clips.py"
RUNS = REPO / "benchmarks" / "runs"
Frames = list[np.ndarray[Any, Any]]

if not MAIN_PY.exists() or not SCRIPT.is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


def main_py(code: str, *args: str) -> str:
    p = subprocess.run([str(MAIN_PY), "-c", code, *args], cwd=REPO, capture_output=True, text=True, timeout=180)
    assert p.returncode == 0, p.stderr[-2000:]
    return p.stdout.strip()


FF = main_py("import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")


def ffmpeg(*args: str, stdin: bytes = b"") -> bytes:
    p = subprocess.run([FF, "-y", "-loglevel", "error", *args], input=stdin, capture_output=True, timeout=120)
    assert p.returncode == 0, p.stderr.decode()[-2000:]
    return p.stdout


def script(*args: str | Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    argv, env = [str(MAIN_PY), str(SCRIPT), *map(str, args)], {**os.environ, **(env or {})}
    return subprocess.run(argv, cwd=REPO, capture_output=True, text=True, timeout=180, env=env)


def answer(*args: str | Path) -> Json:
    p = script(*args)
    assert p.returncode == 0, p.stderr[-2000:]
    doc: Json = json.loads(p.stdout)
    return doc


# ------------------------------------------------------------------ clips whose frames say their number
CELL = 20


def picture(clip: int, n: int, w: int, h: int) -> np.ndarray[Any, Any]:
    """Two rows of five squares round the centre, one bit each: 3 for the clip, 7 for the frame, on a ramp."""
    im = np.zeros((h, w, 3), np.uint8)
    im[..., 0] = np.linspace(60, 160, w, dtype=np.uint8)[None]
    im[..., 1] = np.linspace(60, 160, h, dtype=np.uint8)[:, None]
    im[..., 2] = 110
    for b in range(10):
        x, y = w // 2 + (b % 5) * CELL - 5 * CELL // 2, h // 2 + (b // 5 - 1) * CELL
        im[y : y + CELL, x : x + CELL] = 235 if (clip * 128 + n) >> b & 1 else 20
    return im


def number_in(im: np.ndarray[Any, Any], scale: float = 1.0) -> tuple[int, int]:
    """(clip, frame) of a picture that was scaled about its centre."""
    h, w = im.shape[:2]
    bits = 0
    for b in range(10):
        x, y = w / 2 + ((b % 5) - 2) * CELL * scale, h / 2 + (b // 5 - 0.5) * CELL * scale
        bits |= int(im[round(y) - 2 : round(y) + 3, round(x) - 2 : round(x) + 3].mean() > 128) << b
    return bits >> 7, bits & 127


def clip_file(path: Path, frames: Frames, fps: str = "30", *extra: str) -> Path:
    h, w = frames[0].shape[:2]
    out = ["-an", "-pix_fmt", "yuv420p", *extra, "-c:v", "libx264", "-crf", "14", "-movflags", "+faststart", str(path)]
    head = ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", fps, "-i", "-"]
    ffmpeg(*head, *out, stdin=b"".join(np.ascontiguousarray(f).tobytes() for f in frames))
    return path


def numbered(path: Path, clip: int, n: int, size: tuple[int, int] = (320, 240), fps: str = "30", *extra: str) -> Path:
    return clip_file(path, [picture(clip, i, *size) for i in range(n)], fps, *extra)


def decoded(path: Path, *extra: str) -> Frames:
    """The test's own decode, apart from the script's: every frame as it is, with the exact conversion."""
    cap = cv2.VideoCapture(str(path))
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    flags = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = ffmpeg("-i", str(path), *(extra or ("-fps_mode", "passthrough")), *flags)
    return list(np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3))


def psnr(a: np.ndarray[Any, Any], b: np.ndarray[Any, Any]) -> float:
    return float(10 * np.log10(255**2 / max(1e-9, np.mean((a.astype(np.float32) - b.astype(np.float32)) ** 2))))


# ------------------------------------------------------------------ probe and frame
def tool_clip(name: str, fps: float) -> Path:
    """The oldest render of that name and rate, over 1000 px wide, that does not end on a still: with two equal frames
    at its end "the last one" would prove nothing. The oldest, because other sessions write new ones meanwhile."""
    for p in sorted(RUNS.glob(f"2026-*/**/{name}"))[:200]:
        cap = cv2.VideoCapture(str(p))
        if round(cap.get(cv2.CAP_PROP_FPS), 2) == fps and cap.get(cv2.CAP_PROP_FRAME_WIDTH) > 1000:
            own = decoded(p)
            if len(own) > 30 and not np.array_equal(own[-1], own[-2]):
                return p
    pytest.skip(f"no {name} at {fps:g} fps under {RUNS}")


def test_two_clips_of_the_tools_read_as_they_decode(tmp_path: Path) -> None:
    """A pair's clip at 30 fps and a loop's at 25: the count and the size of the test's own decode, no colour tag, and
    the last frame byte for byte. Mutation: `len(c.times) - 1` in cmd_frame made `- 2`, or `- 1` taken off `frames`."""
    clips = [tool_clip("transition.mp4", 30), tool_clip("loop.mp4", 25)]
    seen = []
    for i, (p, fps) in enumerate(zip(clips, (30, 25), strict=True)):
        own, doc, out = decoded(p), answer("probe", p), tmp_path / f"{i}.png"
        assert (doc["kind"], doc["fps"], doc["frames"]) == ("clip", fps, len(own))
        assert doc["size"] == [own[0].shape[1], own[0].shape[0]]
        assert doc["even_times"] is True and doc["turn"] == 0 and set(doc["colour"].values()) == {None}
        said = answer("frame", p, "--at", "last", "--out", out)
        last = cv2.imread(str(out))
        assert said["frame"] == len(own) - 1 and last is not None
        assert np.array_equal(last, own[-1]) and not np.array_equal(last, own[-2])
        seen.append((doc["size"], doc["fps"]))
    assert seen[0][0] != seen[1][0]


def test_a_frame_is_the_one_its_number_says(tmp_path: Path) -> None:
    """Mutation: `at + 1` as the first frame to decode, or `at >= len` made `at > len`."""
    p = numbered(tmp_path / "a.mp4", 1, 40)
    for at, n in (("first", 0), ("last", 39), ("0", 0), ("17", 17), ("39", 39)):
        assert answer("frame", p, "--at", at, "--out", tmp_path / "x.png")["frame"] == n
        im = cv2.imread(str(tmp_path / "x.png"))
        assert im is not None and number_in(im) == (1, n)
    for bad, why in (("40", "holds 40 frames"), ("-1", "--at is"), ("end", "--at is")):
        q = script("frame", p, f"--at={bad}", "--out", tmp_path / "y.png")
        assert q.returncode == 2 and q.stderr.startswith("FAILED: ") and why in q.stderr, q.stderr
        assert not (tmp_path / "y.png").exists()
    before = p.read_bytes()
    q = script("frame", p, "--out", p)
    assert q.returncode == 2 and "only read" in q.stderr and p.read_bytes() == before


def test_a_turned_clip_comes_out_upright(tmp_path: Path) -> None:
    """Stored lying, as a phone stores a portrait: the tag says 90 degrees clockwise. Mutation: `-noautorotate` before
    the input, the size taken from the header's line, or the sign of the turn."""
    lying = [np.rot90(picture(5, i, 240, 320), 1) for i in range(12)]
    flat = clip_file(tmp_path / "flat.mp4", lying)
    turned = tmp_path / "turned.mp4"
    ffmpeg("-display_rotation", "-90", "-i", str(flat), "-c", "copy", str(turned))
    doc = answer("probe", turned)
    assert (doc["size"], doc["turn"], doc["frames"]) == ([240, 320], 90, 12)
    assert (answer("probe", flat)["size"], answer("probe", flat)["turn"]) == ([320, 240], 0)
    answer("frame", turned, "--at", "last", "--out", tmp_path / "x.png")
    im = cv2.imread(str(tmp_path / "x.png"))
    assert im is not None and im.shape == (320, 240, 3) and number_in(im) == (5, 11)


PATCHES = {"red": (200, 30, 40), "green": (40, 170, 60), "skin": (205, 155, 125), "blue": (20, 40, 200)}


def test_a_colour_tag_is_honoured(tmp_path: Path) -> None:
    """Four known colours in a clip tagged BT.709, as a phone writes it, and in a full-range one: 1 level off here, and
    10 or more for red and green in cv2's own read, the control. Mutation: `setparams=colorspace=smpte170m` put into the
    filter of frames_of, or EXACT left out of it (3 levels off)."""
    im = np.zeros((64, 256, 3), np.uint8)
    for i, rgb in enumerate(PATCHES.values()):
        im[:, i * 64 : i * 64 + 64] = rgb[::-1]
    to709 = "scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv420p"
    tags = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
    tagged = clip_file(tmp_path / "t.mp4", [im] * 6, "30", "-vf", to709, *tags)
    full = clip_file(tmp_path / "f.mp4", [im] * 6, "30", "-pix_fmt", "yuvj420p", "-sws_flags", "accurate_rnd")

    def off(got: Any) -> dict[str, int]:
        spots = {k: got[32, i * 64 + 32][::-1].astype(int) for i, k in enumerate(PATCHES)}
        return {k: int(np.abs(v - np.array(PATCHES[k])).max()) for k, v in spots.items()}

    colour = answer("probe", tagged)["colour"]
    assert colour["matrix"] == "bt709" and colour["range"] == "tv"
    assert answer("probe", full)["colour"]["range"] == "pc"
    for clip in (tagged, full):
        answer("frame", clip, "--at", "3", "--out", tmp_path / "x.png")
        here = off(cv2.imread(str(tmp_path / "x.png")))
        assert max(here.values()) <= 2, (clip.name, here)
    control = off(cv2.VideoCapture(str(tagged)).read()[1])
    assert control["red"] >= 10 and control["green"] >= 10, control


HOLE = "settb=1/15360,select='not(between(n,10,14))*not(eq(mod(n,7),3))',setpts='PTS+140*mod(N,2)'"
JITTER = "settb=1/15360,setpts='PTS+200*mod(N,2)'"
KEEP = ("-fps_mode", "passthrough", "-enc_time_base", "1/15360")


def test_uneven_frame_times_are_seen(tmp_path: Path) -> None:
    """60 numbered frames of which 13 are gone: 47 are counted, and ffmpeg's default decode, the control, makes up more
    to fit a steady rate. A clip that only trembles by 0.4 of a frame is uneven too; one whose file cannot write 29.97
    exactly is even. Mutation: `-enc_time_base demux` left out, or the tick's tolerance."""
    holes = numbered(tmp_path / "h.mp4", 2, 60, (320, 240), "30", "-vf", HOLE, *KEEP)
    doc = answer("probe", holes)
    left = [n for n in range(60) if not 10 <= n <= 14 and n % 7 != 3]
    assert doc["frames"] == len(left) == 47 and doc["even_times"] is False
    assert [number_in(f)[1] for f in decoded(holes)] == left
    assert len(decoded(holes, "-fps_mode", "cfr")) != 47
    assert answer("frame", holes, "--at", "last", "--out", tmp_path / "x.png")["frame"] == 46
    assert number_in(cv2.imread(str(tmp_path / "x.png"))) == (2, left[-1])  # type: ignore[arg-type]
    trembling = numbered(tmp_path / "j.mp4", 2, 30, (320, 240), "30", "-vf", JITTER, *KEEP)
    assert answer("probe", trembling)["even_times"] is False
    ntsc = numbered(tmp_path / "n.mov", 2, 60, (320, 240), "30000/1001", "-video_track_timescale", "600")
    doc = answer("probe", ntsc)
    assert doc["even_times"] is True and doc["fps"] == 29.97003 and doc["frames"] == 60


# ------------------------------------------------------------------ join
def item(i: str, path: Path, **more: Any) -> Json:
    doc = answer("probe", path)
    return {"id": i, "kind": "clip", "path": str(path), "fps": doc["fps"], "frames": doc["frames"], "in": 0,
            "out": doc["frames"], **more}  # fmt: skip


def made(tmp_path: Path) -> tuple[Path, Json]:
    """Clip 1 (frames 3 to 34 of 40), a joint of 12 frames, a photo for half a second, a plain cut, clip 3 at 25 fps
    in another shape: 32 + 10 + 15 + 60 frames."""
    a = numbered(tmp_path / "a.mp4", 1, 40)
    j = numbered(tmp_path / "j.mp4", 2, 12)
    b = numbered(tmp_path / "b.mp4", 3, 50, (240, 320), "25")
    cv2.imwrite(str(tmp_path / "p.png"), picture(4, 99, 320, 240))
    joint = item("j1", j, between=["i1", "i2"])
    items = [item("i1", a, **{"in": 3, "out": 35}), {"id": "i2", "kind": "photo", "path": str(tmp_path / "p.png")}]
    items[1]["hold_s"] = 0.5
    items.append(item("i3", b))
    doc: Json = {"canvas": {"size": [320, 240], "fps": 30}, "items": items, "joints": [joint]}
    doc["joints"].append({"id": "j2", "between": ["i2", "i3"], "clip": None, "path": None})
    f = tmp_path / "sequence.json"
    f.write_text(json.dumps(doc))
    return f, doc


def test_a_join_holds_every_part_where_it_says(tmp_path: Path) -> None:
    """Every frame of the result names its source: the trim, the joint without its two ends, the hold, 50 frames at
    25 fps as 60 with none lost. Mutations: `(1, n - 1)` of clip_part made `(0, n)`, `out` read as the last frame shown,
    or the photo's hold one frame short."""
    f, _ = made(tmp_path)
    p = script("join", f, "--out", tmp_path / "out", "--progress")
    assert p.returncode == 0, p.stderr[-2000:]
    rec = read_json(tmp_path / "out/join.json")
    got = decoded(tmp_path / "out/sequence.mp4")
    assert len(got) == rec["frames"] == rec["counted"] == 32 + 10 + 15 + 60
    seen = [number_in(im, 320 / 240 if i >= 57 else 1.0) for i, im in enumerate(got)]
    assert seen[:32] == [(1, n) for n in range(3, 35)]
    assert seen[32:42] == [(2, n) for n in range(1, 11)]
    assert seen[42:57] == [(4, 99)] * 15
    tail = [n for c, n in seen[57:] if c == 3]
    assert len(tail) == 60 and tail == sorted(tail) and set(tail) == set(range(50)) and (tail[0], tail[-1]) == (0, 49)
    rows = [(r["kind"], r["id"], r["first"], r["last"], r["dropped"]) for r in rec["parts"]]
    assert rows == [
        ("clip", "i1", 0, 31, []),
        ("joint", "j1", 32, 41, [0, 11]),
        ("photo", "i2", 42, 56, []),
        ("clip", "i3", 57, 116, []),
    ]
    assert rec["cuts"] == [{"id": "j2", "between": ["i2", "i3"], "at": 57}] and rec["sound"] == "dropped"
    assert (rec["parts"][3]["repeated"], rec["parts"][3]["skipped"]) == (10, 0)
    lines = [ln.split() for ln in p.stderr.splitlines() if ln.startswith("PROGRESS ")]
    assert lines[0] == ["PROGRESS", "0", "117", "read"] and lines[-1] == ["PROGRESS", "117", "117", "count"]
    assert not list((tmp_path / "out").glob("*.part"))
    own = decoded(tmp_path / "a.mp4")[3:35]
    assert min(psnr(a, b) for a, b in zip(got[:32], own, strict=True)) > 40
    again = script("join", f, "--out", tmp_path / "out")
    assert again.returncode == 2 and "never overwritten" in again.stderr


def test_the_tools_own_clips_survive_the_join(tmp_path: Path) -> None:
    """A pair's clip and a loop's, at the first one's size: the first one's frames come back within the codec's loss,
    and no darker. Mutation: EXACT left out of the encoder (1.4 levels darker in red and blue, 2 dB worse)."""
    a, b = item("a", tool_clip("transition.mp4", 30)), item("b", tool_clip("loop.mp4", 25))
    a["out"], b["out"] = min(30, a["frames"]), min(25, b["frames"])
    size = answer("probe", a["path"])["size"]
    f = tmp_path / "s.json"
    f.write_text(json.dumps({"canvas": {"size": size, "fps": 30}, "items": [a, b], "joints": []}))
    done = answer("join", f, "--out", tmp_path / "out")
    assert done["frames"] == a["out"] + round(b["out"] * 1.2) and done["canvas"] == size
    got, own = decoded(tmp_path / "out/sequence.mp4")[: a["out"]], decoded(Path(a["path"]))[: a["out"]]
    worst = min(psnr(x, y) for x, y in zip(got, own, strict=True))
    drift = np.mean([(x.astype(np.int16) - y).reshape(-1, 3).mean(0) for x, y in zip(got, own, strict=True)], axis=0)
    print(f"lowest PSNR {worst:.2f} dB, drift BGR {np.round(drift, 2)}")
    assert worst > 38 and np.abs(drift).max() < 0.6
    assert answer("probe", tmp_path / "out/sequence.mp4")["colour"]["matrix"] == "smpte170m"


def test_an_uneven_part_is_shown_by_its_times(tmp_path: Path) -> None:
    """The number in a frame of the clip with holes is its time in 1/30 s, so every frame shown is the nearest one left
    to an even walk from the first to the last. Mutation: pick over the frames' numbers in place of their times, or
    `-fps_mode passthrough` left out."""
    holes = numbered(tmp_path / "h.mp4", 2, 60, (320, 240), "30", "-vf", HOLE, *KEEP)
    f = tmp_path / "s.json"
    f.write_text(json.dumps({"canvas": {"size": [320, 240], "fps": 30}, "items": [item("h", holes)]}))
    n = answer("join", f, "--out", tmp_path / "out")["frames"]
    shown = [number_in(im)[1] for im in decoded(tmp_path / "out/sequence.mp4")]
    left = [m for m in range(60) if not 10 <= m <= 14 and m % 7 != 3]
    assert len(shown) == n and (shown[0], shown[-1]) == (0, 58) == (left[0], left[-1])
    for k, m in enumerate(shown):
        t = k * 58 / (n - 1)
        assert abs(m - t) <= min(abs(x - t) for x in left) + 0.6, (k, m, t)  # the times tremble by 0.27 of a frame
    assert read_json(tmp_path / "out/join.json")["parts"][0]["even_times"] is False


def test_a_source_that_lost_frames_fails_with_both_numbers(tmp_path: Path) -> None:
    """The file is cut off after it was probed. It still opens and ffmpeg still exits 0, so only the count tells; a file
    cut before its pictures does not open at all. Mutation: `of` taken from the decode in place of the sequence."""
    f, _ = made(tmp_path)
    b = tmp_path / "b.mp4"
    whole = b.read_bytes()
    b.write_bytes(whole[:-600])  # the pictures stand at the end, about 100 bytes each after the first
    left = answer("probe", b)["frames"]
    assert 0 < left < 50
    p = script("join", f, "--out", tmp_path / "out")
    assert p.returncode == 1 and not (tmp_path / "out/sequence.mp4").exists()
    said = p.stderr.splitlines()[-1]
    assert f"holds {left} frames" in said and "says 50" in said and "117" in said
    b.write_bytes(whole[:300])
    for q in (script("join", f, "--out", tmp_path / "out"), script("probe", b)):
        assert q.returncode == 2 and q.stderr.splitlines()[-1].startswith("FAILED: b.mp4 is not a clip")


def test_a_result_that_lost_a_frame_fails_with_both_numbers(tmp_path: Path) -> None:
    """An ffmpeg that drops the sixth frame while it encodes and exits 0. Mutation: `counted` taken from the frames
    written, or the rename put before the count."""
    f, _ = made(tmp_path)
    bad = tmp_path / "ffmpeg"
    drop = "-vf \"select='not(eq(n,5))'\" -fps_mode passthrough"
    bad.write_text(
        f'#!/bin/bash\nlast="${{@: -1}}"\ncase " $* " in *libx264*) exec "{FF}" "${{@:1:$#-1}}" {drop} "$last";; esac\n'
        f'exec "{FF}" "$@"\n'
    )
    bad.chmod(0o755)
    p = script("join", f, "--out", tmp_path / "out", env={"IMAGEIO_FFMPEG_EXE": str(bad)})
    assert p.returncode == 1, p.stderr
    assert p.stderr.splitlines()[-1] == "the joined clip holds 116 frames and its parts add up to 117"
    assert not (tmp_path / "out/sequence.mp4").exists() and not (tmp_path / "out/join.json").exists()


def test_a_sequence_that_makes_no_sense_is_refused(tmp_path: Path) -> None:
    """Mutation: any of plan's checks left out; a joint nobody resolved would turn into a plain cut."""
    f, doc = made(tmp_path)

    def broken(change: Any) -> str:
        d = json.loads(json.dumps(doc))
        change(d)
        f.write_text(json.dumps(d))
        p = script("join", f, "--out", tmp_path / "no")
        assert p.returncode == 2 and not (tmp_path / "no/sequence.mp4").exists(), p.stderr
        return p.stderr.splitlines()[-1]

    assert "no `path`" in broken(lambda d: d["joints"][1].update(clip={"kind": "draft", "name": "x"}))
    assert "outside a clip of 40" in broken(lambda d: d["items"][0].update(out=41))
    assert "outside a clip of 2" in broken(lambda d: d["joints"][0].update(frames=2))
    assert "not two neighbours" in broken(lambda d: d["joints"][0].update(between=["i1", "i3"]))
    assert "own id" in broken(lambda d: d["items"][1].update(id="i1"))
    assert "hold_s" in broken(lambda d: d["items"][1].update(hold_s=None))


# ------------------------------------------------------------------ the arithmetic of the tools, and the fake
AGREE = """import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path[:0] = ["scripts/research"]
import join_clips as J
import transitions as T
tmp, *photos = sys.argv[1:]
rng = np.random.default_rng(1)
im = Image.fromarray(rng.integers(0, 255, (90, 160, 3), np.uint8))
exif = Image.Exif(); exif[0x0112] = 6
im.save(tmp + "/turned.jpg", exif=exif, quality=95)
out = {"sizes": [], "photos": [], "canvas": []}
for p in [tmp + "/turned.jpg", *photos]:
    a, b = T.load_image_rgb(p)[..., ::-1], J.read_photo(p)
    out["photos"].append(bool(np.array_equal(a, b)))
    out["sizes"].append([b.shape[1], b.shape[0]])
    for w, h in ((320, 240), (241, 603), (64, 36)):
        out["photos"].append(bool(np.array_equal(T.cover(a, w, h), J.cover(b, w, h))))
for w, h in ((1920, 1440), (1588, 1920), (1366, 1770), (641, 479), (1000, 1501), (4032, 3024)):
    z = np.zeros((h, w, 3), np.uint8)
    for long in (0, 480, 1080):
        out["canvas"].append(list(T.common_canvas(z, z, long)) == list(J.canvas_of((w, h), long)))
print(json.dumps(out))"""


def test_photos_the_crop_and_the_canvas_are_transitions_own(tmp_path: Path) -> None:
    """A photo with a turn tag and, where the fixtures are, a phone's HEIC with its wide colour profile: the pixels, the
    crop and the draft canvas are the pair tool's, so a hold and the transition out of it are one picture. Mutation:
    exif_transpose or the profile left out of read_photo, `//` made a rounded half in cover, or round() in canvas_of."""
    photos = [str(p) for p in sorted((REPO / "fixtures").glob("*_S.heic"))[:1]]
    got = json.loads(main_py(AGREE, str(tmp_path), *photos))
    assert got["sizes"][0] == [90, 160] and all(got["photos"]) and all(got["canvas"]), got
    assert answer("probe", tmp_path / "turned.jpg") == {
        "file": str(tmp_path / "turned.jpg"),
        "kind": "photo",
        "size": [90, 160],
    }


def shape(v: Any) -> Any:
    return {k: shape(x) for k, x in v.items()} if isinstance(v, dict) else type(v).__name__


def test_the_fake_speaks_as_the_script_does(tmp_path: Path) -> None:
    """The same calls to both: the same keys of the same types, counts, places and exit codes. Mutation: a key renamed
    or a frame rule changed in either."""
    f, doc = made(tmp_path)
    fake = FAKES / "join_clips.py"

    def both(*args: str | Path) -> list[subprocess.CompletedProcess[str]]:
        out = []
        for name in (SCRIPT, fake):
            argv = [str(MAIN_PY), str(name), *(str(a).replace("WHO", name.parent.name) for a in args)]
            out.append(subprocess.run(argv, cwd=REPO, capture_output=True, text=True, timeout=120))
        return out

    for args in (
        ["probe", tmp_path / "a.mp4"],
        ["probe", tmp_path / "p.png"],
        ["frame", tmp_path / "b.mp4", "--at", "last", "--out", tmp_path / "WHO.png", "--canvas", "320,240"],
        ["frame", tmp_path / "p.png", "--out", tmp_path / "WHO.png"],
        ["join", f, "--out", tmp_path / "WHO", "--long", "160"],
    ):
        real, played = both(*args)
        assert real.returncode == played.returncode == 0, (args, real.stderr, played.stderr)
        assert shape(json.loads(real.stdout)) == shape(json.loads(played.stdout)), args
    a, b = (read_json(tmp_path / n / "join.json") for n in ("research", "fakes"))
    assert shape(a) == shape(b) and [shape(p) for p in a["parts"]] == [shape(p) for p in b["parts"]]
    same = ("kind", "id", "frames", "first", "last", "dropped", "of", "in", "out", "repeated", "skipped")
    assert [{k: p.get(k) for k in same} for p in a["parts"]] == [{k: p.get(k) for k in same} for p in b["parts"]]
    assert a["cuts"] == b["cuts"] and a["canvas"] == b["canvas"] == [160, 120]
    doc["items"][0]["frames"] = 41
    f.write_text(json.dumps(doc))
    ends = [(p.returncode, p.stderr.splitlines()[-1]) for p in both("join", f, "--out", tmp_path / "WHO2")]
    assert ends[0] == ends[1] and ends[0][0] == 1
    assert [p.returncode for p in both("probe", tmp_path / "gone.mp4")] == [2, 2]
