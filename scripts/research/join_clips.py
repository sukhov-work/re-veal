#!/usr/bin/env python3
"""Reads clips and joins photos, clips and transitions into one clip (2026-12-27, for the studio's sequence flow).

  probe FILE                                       what the file is, as JSON; a clip is decoded to its end
        [FILE ...] --out DIR                       the same for several files, in DIR/probe.json, with a small picture each
  frame FILE --at first|last|N --out X.png         one frame as an upright PNG [--canvas W,H: cropped as `join` crops]
  stills SEQUENCE.json --out DIR                   the two frames a joint stands between, for every joint of the file:
                                                   DIR/<joint>/a.png and b.png, on the canvas, and DIR/stills.json
  join SEQUENCE.json --out DIR [--long 480] [--crf 16] [--progress]     DIR/sequence.mp4 and DIR/join.json

SEQUENCE.json, every joint resolved to the file of its clip (this script knows nothing of jobs):
  {"canvas": {"size": [W, H], "fps": 30},
   "items": [{"id", "kind": "photo", "path", "hold_s"}, {"id", "kind": "clip", "path", "fps", "frames", "in", "out"}],
   "joints": [{"id", "between": [item, item], "path": FILE or null, "fps", "frames"}]}
Frame numbers start at 0. `out` is the first frame that is not shown. A relative path is read against the working folder.

The rules, each measured in .claude/claude-docs/research/2026-12-27/agents/ (e_select_video.md 3.1, e_b5a_join_script.md):
- Every clip is decoded by the ffmpeg that imageio_ffmpeg bundles, which turns it upright and honours its colour matrix;
  cv2 ignores that tag and reads a BT.709 clip up to 20 levels off. `-fps_mode passthrough` hands over the frames as they
  are: without it ffmpeg adds and drops frames to fit a steady rate. The conversions from and to BGR run exact
  (`accurate_rnd`): with the fast defaults one read and one write darken red and blue by 3 levels.
- No count in a file's header is trusted. A frame number counts decoded frames, and "last" is the last one decoded.
- cover, as transitions.py crops: s = max(W / w, H / h); resize to (max(W, round(w s)), max(H, round(h s))), area sampling
  when s < 1, else cubic; keep the W x H in the middle, its corner at half the excess, rounded down.
- A part of n source frames at f per second becomes N = max(1, floor(n * F / f + 0.5)) frames at the canvas's rate F:
  50 frames at 25 fps are 60 at 30 fps. Output frame k shows the source frame nearest to the time
  t_first + k (t_last - t_first) / (N - 1), the earlier of two as near. From N = 2 the first and the last source frame
  are always shown, since a transition starts and ends on them. Equal rates give every frame once.
- A joint's clip loses its own first and last frames before that rule: they repeat its neighbours'.
- The sum is worked out from SEQUENCE.json before anything is decoded. A source that holds another number of frames than
  the sequence says, or a result whose decoded frames differ from the sum, ends the run with exit code 1 and both numbers.
- One encoder writes all frames once: libx264, preset medium, yuv420p, +faststart, the tools' own settings, with the
  matrix it used in the file's tag. Sound is dropped.

Exit codes: 0 done, 1 a count differs, 2 refused with a FAILED: line. Sources are only read, and nothing is downloaded.
"""
import argparse
import collections
import contextlib
import hashlib
import io
import json
import math
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import cv2
import numpy as np

RAW_EXTS = {".dng", ".arw"}
HEIF_EXTS = {".heic", ".heif", ".hif"}
PHOTO_EXTS = RAW_EXTS | HEIF_EXTS | {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
"""transitions.py's own list. Any other file is read as a clip."""
RATES = sorted([Fraction(n) for n in (10, 12, 15, 20, 24, 25, 30, 48, 50, 60, 100, 120, 240)]
               + [Fraction(n * 1000, 1001) for n in (24, 30, 48, 60, 120, 240)])
EXACT = ["-sws_flags", "bicubic+accurate_rnd+full_chroma_int"]
MP4 = "sequence.mp4"
EVERY = 5
"""A PROGRESS line every so many frames."""
PICTURE_LONG = 480
"""The long side in px of the picture that `probe --out` makes of a file."""
_PROG = {"on": False}


class Failed(Exception):
    """The input is refused; the message is the FAILED: line. Exit code 2."""


class Differs(Exception):
    """A frame count is not what the sequence says; the message holds both numbers. Exit code 1."""


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def progress(i, n, phase):
    """`PROGRESS i n phase` on stderr, the line the studio reads (loop_seq.py prints the same)."""
    if _PROG["on"]:
        log(f"PROGRESS {int(i)} {int(n)} {phase}")


# ------------------------------------------------------------------ reading a clip
def ffmpeg():
    import imageio_ffmpeg      # here, so that the arithmetic below can be tested without it
    return imageio_ffmpeg.get_ffmpeg_exe()


def source(path):
    """A file as ffmpeg's input. `file:` keeps a colon in a name from reading as a protocol, and the whitelist keeps a
    playlist from opening an address."""
    return ["-protocol_whitelist", "file", "-i", f"file:{path}", "-map", "0:V:0", "-fps_mode", "passthrough"]


@dataclass(frozen=True)
class Clip:
    path: str
    size: tuple                # upright (width, height), of the decoded frames
    times: tuple               # every decoded frame's time, in ticks
    tick: Fraction             # one tick in seconds
    header: dict               # codec, colour, turn, sound, rate: what the file says of itself
    errors: tuple              # what the decoder complained of

    @property
    def even(self):
        """Whether every gap between two frames is the middle gap, to a tick or a tenth of it."""
        gaps = np.diff(self.times)
        if not len(gaps):
            return True
        mid = float(np.median(gaps))
        return bool((np.abs(gaps - mid) <= min(max(1.0, mid / 10), mid / 2)).all())

    @property
    def rate(self):
        """Frames per second by the frames' own times. An even clip's is the usual rate that explains the last time to a
        tick (a file with 600 ticks a second cannot write 29.97 exactly), else the mean."""
        n = len(self.times)
        if n < 2:
            return self.header["rate"] or Fraction(30)
        span = self.times[-1] - self.times[0]
        if self.even:
            best = min(RATES, key=lambda r: abs((n - 1) / r / self.tick - span))
            if abs((n - 1) / best / self.tick - span) <= 1:
                return best
        return (n - 1) / (span * self.tick)


def header_of(said):
    """What ffmpeg prints about the first picture stream: codec, range, matrix/primaries/transfer, turn, sound, rate."""
    head = said.split("Stream mapping:")[0]
    line = next((x for x in head.splitlines() if " Video: " in x and "(attached pic)" not in x), "")
    m = re.search(r" Video: (\w+).*?, (\w+)(?:\((.*?)\))?, \d+x\d+", line)
    notes = [x.strip() for x in (m[3] or "").split(",")] if m else []
    ranges = [x for x in notes if x in ("tv", "pc")]
    names = [x for x in notes if x and x not in ("tv", "pc", "progressive") and not re.search(r"\b(first|swapped)\b", x)]
    three = (names[0].split("/") * 3)[:3] if names else ["unknown"] * 3      # one name stands for all three
    colour = {k: None if v == "unknown" else v for k, v in zip(("matrix", "primaries", "transfer"), three)}
    turned = re.search(r"displaymatrix: rotation of (-?[\d.]+) degrees", head)
    rate = re.search(r", ([\d.]+) fps", line) or re.search(r", ([\d.]+) tbr", line)
    return {"codec": m[1] if m else None, "colour": {"range": ranges[0] if ranges else None, **colour},
            "turn": round(-float(turned[1])) % 360 if turned else 0, "sound": " Audio: " in head,
            "rate": Fraction(rate[1]) if rate and float(rate[1]) else None}


def read_clip(path):
    """Decodes a clip to its end and keeps the times, not the pictures."""
    if not Path(path).is_file():
        raise Failed(f"there is no file {path}")
    # -enc_time_base demux: the file's own ticks; the default rounds every time to a steady rate and hides uneven ones
    p = subprocess.run([ffmpeg(), "-nostdin", "-hide_banner", "-loglevel", "level+info", *source(path),
                        "-enc_time_base", "demux", "-f", "framecrc", "-"],
                       capture_output=True, text=True, errors="replace")
    bad = tuple(m[1] for m in re.finditer(r"^.*?\[(?:error|fatal)\] (.*)$", p.stderr, re.M))
    notes = dict(x[1:].split(" 0: ", 1) for x in p.stdout.splitlines() if x.startswith("#") and " 0: " in x)
    times = tuple(int(x.split(",")[2]) for x in p.stdout.splitlines() if x and not x.startswith("#"))
    if p.returncode or not times:
        why = bad[0] if bad else "it holds no picture"
        raise Failed(f"{Path(path).name} is not a clip that ffmpeg can read: {why}")
    if notes.get("sar") not in (None, "0/1", "1/1"):
        raise Failed(f"{Path(path).name} has pixels that are not square ({notes['sar']}): it would come out squeezed")
    w, h = notes["dimensions"].split("x")
    return Clip(str(path), (int(w), int(h)), times, Fraction(notes["tb"]), header_of(p.stderr), bad)


def frames_of(clip, first, end):
    """Frames first to end - 1 as upright BGR pictures, one at a time. ffmpeg counts them from the start of the clip."""
    w, h = clip.size
    with tempfile.TemporaryFile() as said:            # a file: a damaged clip's complaints would fill a pipe and stop both
        p = subprocess.Popen([ffmpeg(), "-nostdin", "-loglevel", "error", *source(clip.path),
                              "-vf", f"trim=start_frame={first}:end_frame={end}", *EXACT,
                              "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=said)
        try:
            while True:
                buf = p.stdout.read(w * h * 3)
                if not buf:
                    break
                if len(buf) < w * h * 3:
                    raise Failed(f"{Path(clip.path).name}: ffmpeg stopped inside a frame")
                yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            if p.wait():
                said.seek(0)
                raise Failed(f"{Path(clip.path).name}: ffmpeg failed: {said.read(400).decode('utf8', 'replace').strip()}")
        finally:
            p.stdout.close()
            if p.poll() is None:
                p.kill()
            p.wait()


# ------------------------------------------------------------------ reading a photo
def read_photo(path):
    """A photo as transitions.load_image_rgb reads it, in BGR: the EXIF turn applied, its colour profile taken to sRGB,
    a RAW file developed with the camera's white balance. A photo's hold and the transition out of it must match."""
    p = Path(path)
    if not p.is_file():
        raise Failed(f"there is no file {path}")
    try:
        if p.suffix.lower() in RAW_EXTS:
            import rawpy
            with rawpy.imread(str(p)) as raw:
                return raw.postprocess(use_camera_wb=True, output_bps=8, no_auto_bright=False)[..., ::-1].copy()
        from PIL import Image, ImageCms, ImageOps
        if p.suffix.lower() in HEIF_EXTS:
            import pillow_heif
            pillow_heif.register_heif_opener()
        with Image.open(p) as im:
            im = ImageOps.exif_transpose(im)
            profile = im.info.get("icc_profile")
            if profile:
                with contextlib.suppress(Exception):      # a broken profile: the plain conversion below, as the tool does
                    im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(profile)),
                                                   ImageCms.createProfile("sRGB"), outputMode="RGB",
                                                   renderingIntent=ImageCms.Intent.PERCEPTUAL)
            return np.asarray(im.convert("RGB"), np.uint8)[..., ::-1].copy()
    except Exception as e:
        raise Failed(f"{p.name} is not a photo that can be read: {e}") from e


def is_photo(path):
    return Path(path).suffix.lower() in PHOTO_EXTS


# ------------------------------------------------------------------ the arithmetic
def even(n):
    return max(2, int(n) & ~1)


def canvas_of(size, long=0):
    """The canvas with even sides, its long side at most `long` (0: as it is); transitions.common_canvas's rounding, so a
    transition rendered at the same length needs no resize."""
    w, h = size
    if long and max(w, h) > long:
        w, h = w * (long / max(w, h)), h * (long / max(w, h))
    return even(round(w)), even(round(h))


def cover(img, w, h):
    """transitions.cover: scaled to fill, then the w x h in the middle."""
    H, W = img.shape[:2]
    if (W, H) == (w, h):
        return img
    s = max(w / W, h / H)
    r = cv2.resize(img, (max(w, round(W * s)), max(h, round(H * s))),
                   interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y:y + h, x:x + w]


def as_rate(v):
    """29.97003 as 30000/1001."""
    return Fraction(v).limit_denominator(1001)


def count_at(n, rate, fps):
    """How many frames n frames at `rate` become at `fps`: a half goes up, and a part is never empty. A photo's hold is
    n seconds at the rate 1. Plain floats in this order, on the numbers of SEQUENCE.json: the studio's timeline writes
    the same line, and exact fractions would give another count in 111 of 27,009 holds."""
    return max(1, math.floor(n * fps / rate + 0.5))


def pick(times, count):
    """The source frame that each of `count` output frames shows: the nearest in time on an even walk from the first
    frame to the last, the earlier of two as near. Whole numbers throughout, so equal rates give 0, 1, 2 ..."""
    t0, span = times[0], times[-1] - times[0]
    if count < 2 or span <= 0:
        return [0] * count
    steps, out, j = count - 1, [], 0
    for k in range(count):
        at = k * span                                  # in ticks / steps
        while j + 1 < len(times) and abs((times[j + 1] - t0) * steps - at) < abs((times[j] - t0) * steps - at):
            j += 1
        out.append(j)
    return out


# ------------------------------------------------------------------ the plan of a join
def number(row, key, low, whole=True):
    v = row.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v < low or (whole and v != int(v)):
        raise Failed(f"{row.get('id')}: `{key}` is {v!r}; a {'whole ' if whole else ''}number from {low} up is needed")
    return int(v) if whole else v


def clip_part(row, kind, fps):
    """The part a clip adds: an item from `in` to `out`, a joint's clip without its two ends."""
    n = number(row, "frames", 1)
    first, end = (1, n - 1) if kind == "joint" else (number({"in": 0, **row}, "in", 0), number({"out": n, **row}, "out", 1))
    if not 0 <= first < end <= n:
        raise Failed(f"{row.get('id')}: frames {first} to {end} are outside a clip of {n}")
    rate = number(row, "fps", 0.01, whole=False)
    return {"kind": kind, "id": row.get("id"), "file": str(row["path"]), "of": n, "fps": rate, "in": first, "out": end,
            "frames": count_at(end - first, rate, fps)}


def plan(doc):
    """The parts in order, each with the frames it adds, and the plain cuts. Nothing is opened: the sum comes from the
    sequence alone, so a source that lost frames cannot lower it."""
    canvas, items = doc.get("canvas") or {}, doc.get("items") or []
    size = canvas.get("size")
    if not (isinstance(size, list) and len(size) == 2 and all(isinstance(v, (int, float)) and v >= 2 for v in size)):
        raise Failed(f"the canvas's size is {size!r}; [width, height] is needed")
    fps = number({"id": "the canvas", **canvas}, "fps", 1, whole=False)
    ids = [i.get("id") for i in items]
    if not items or len(set(ids)) < len(ids):
        raise Failed("a sequence needs one item or more, each with its own id")
    pairs = list(zip(ids, ids[1:]))
    joints = {}
    for j in doc.get("joints") or []:
        pair = tuple(j.get("between") or ())
        if pair not in pairs or pair in joints:
            raise Failed(f"{j.get('id')}: {list(pair)} are not two neighbours without another joint")
        if j.get("clip") and not j.get("path"):
            raise Failed(f"{j.get('id')}: it names a clip of its job and no `path`: this script reads files only")
        joints[pair] = j
    parts, cuts = [], []
    for k, it in enumerate(items):
        if not it.get("path"):
            raise Failed(f"{it.get('id')}: it has no `path`")
        if it.get("kind") == "photo":
            n = count_at(number(it, "hold_s", 0, whole=False), 1, fps)
            parts.append({"kind": "photo", "id": it["id"], "file": str(it["path"]), "frames": n})
        elif it.get("kind") == "clip":
            parts.append(clip_part(it, "clip", fps))
        else:
            raise Failed(f"{it.get('id')}: its kind is {it.get('kind')!r}, not photo or clip")
        if k < len(pairs):
            j = joints.get(pairs[k]) or {}
            if j.get("path"):
                parts.append(clip_part(j, "joint", fps))
            else:
                cuts.append({"id": j.get("id"), "between": list(pairs[k]), "at": sum(p["frames"] for p in parts)})
    return parts, cuts, fps


# ------------------------------------------------------------------ the three commands
def facts(path):
    """What `probe` prints."""
    if is_photo(path):
        h, w = read_photo(path).shape[:2]
        return {"file": str(path), "kind": "photo", "size": [w, h]}
    c = read_clip(path)
    return {"file": str(path), "kind": "clip", "size": list(c.size), "fps": round(float(c.rate), 5), "frames": len(c.times),
            "seconds": round(float(len(c.times) / c.rate), 3), "even_times": c.even, "turn": c.header["turn"],
            "colour": c.header["colour"], "sound": c.header["sound"], "codec": c.header["codec"],
            "errors": list(c.errors[:3])}


def shrunk(im, long):
    s = long / max(im.shape[:2])
    size = (max(1, round(im.shape[1] * s)), max(1, round(im.shape[0] * s)))
    return im if s >= 1 else cv2.resize(im, size, interpolation=cv2.INTER_AREA)


def cmd_probe(a):
    if not a.out:
        for f in a.files:
            print(json.dumps(facts(f)))
        return
    out, rows = Path(a.out), []
    out.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(a.files):
        # one file that cannot be read keeps its place and its reason: the others are still worth reading
        try:
            row = facts(f)
            im = read_photo(f) if row["kind"] == "photo" else next(frames_of(read_clip(f), 0, 1), None)
            if im is None:
                raise Failed(f"{Path(f).name}: its first frame did not decode a second time")
            row["picture"] = f"{i}.jpg"
            cv2.imwrite(str(out / row["picture"]), shrunk(im, PICTURE_LONG), [cv2.IMWRITE_JPEG_QUALITY, 85])
        except Failed as e:
            row = {"file": str(f), "kind": "photo" if is_photo(f) else "clip", "error": str(e)}
        rows.append(row)
        log(f"probe: {json.dumps(row)}")
    (out / "probe.json").write_text(json.dumps({"files": rows, "script_md5": md5(__file__)}, indent=1))


def write_png(im, out):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.name + ".part")
    part.write_bytes(cv2.imencode(".png", im)[1].tobytes())
    part.replace(out)


def cmd_frame(a):
    if Path(a.out).exists() and Path(a.file).exists() and Path(a.out).samefile(a.file):
        raise Failed("--out names the source: a source is only read")
    if is_photo(a.file):
        im, at = read_photo(a.file), None
    else:
        c = read_clip(a.file)
        at = {"first": 0, "last": len(c.times) - 1}.get(a.at)
        if at is None:
            if not re.fullmatch(r"\d+", a.at):
                raise Failed(f"--at is first, last or a frame number from 0, not {a.at!r}")
            at = int(a.at)
        if at >= len(c.times):
            raise Failed(f"{Path(a.file).name} holds {len(c.times)} frames; frame {at} is not one of them")
        im = next(frames_of(c, at, at + 1), None)
        if im is None:
            raise Failed(f"{Path(a.file).name}: frame {at} did not decode a second time")
    if a.canvas:
        m = re.fullmatch(r"(\d+)[,x](\d+)", a.canvas)
        if not m:
            raise Failed(f"--canvas is W,H, not {a.canvas!r}")
        im = cover(im, *canvas_of((int(m[1]), int(m[2]))))
    write_png(im, a.out)
    print(json.dumps({"file": str(a.file), "kind": "photo" if at is None else "clip", "frame": at,
                      "size": [im.shape[1], im.shape[0]], "out": str(a.out)}))


def read_sequence(path):
    try:
        text = Path(path).read_bytes()
        doc = json.loads(text)
    except (OSError, ValueError) as e:
        raise Failed(f"{path} cannot be read: {e}") from e
    if not isinstance(doc, dict):
        raise Failed(f"{path} holds no object")
    return doc, text


def cmd_stills(a):
    """Both frames are cropped as the join crops, or a transition between them would jump in scale at the joint."""
    t0, (doc, _) = time.time(), read_sequence(a.sequence)
    _, _, _ = plan({**doc, "joints": []})                           # the canvas and every item, checked before a file opens
    w, h = canvas_of(doc["canvas"]["size"])
    items, clips, rows = {i["id"]: i for i in doc["items"]}, {}, []

    def still(item, last):
        if item["kind"] == "photo":
            return cover(read_photo(item["path"]), w, h), None
        c = clips[item["path"]] = clips.get(item["path"]) or read_clip(item["path"])
        if len(c.times) != item["frames"]:
            raise Differs(f"{Path(item['path']).name} holds {len(c.times)} frames and the sequence says {item['frames']}")
        at = item.get("out", item["frames"]) - 1 if last else item.get("in", 0)
        im = next(frames_of(c, at, at + 1), None)
        if im is None:
            raise Failed(f"{Path(item['path']).name}: frame {at} did not decode a second time")
        return cover(im, w, h), at

    for j in doc.get("joints") or []:
        ends = [items.get(x) for x in j.get("between") or ()]
        if len(ends) != 2 or None in ends or not re.fullmatch(r"[\w.-]+", str(j.get("id"))):
            raise Failed(f"{j.get('id')}: a joint names itself and two items of the sequence")
        row = {"id": j["id"]}
        for side, item in zip("ab", ends):
            im, at = still(item, side == "a")
            write_png(im, Path(a.out) / j["id"] / f"{side}.png")
            row[side] = {"item": item["id"], "file": str(item["path"]), "frame": at}
        rows.append(row)
        log(f"stills: {json.dumps(row)}")
    Path(a.out).mkdir(parents=True, exist_ok=True)
    record = {"canvas": [w, h], "joints": rows, "script_md5": md5(__file__), "wall_s": round(time.time() - t0, 2)}
    (Path(a.out) / "stills.json").write_text(json.dumps(record, indent=1))


def shown(part, clip, w, h):
    """The part's frames on the canvas, one at a time."""
    if part["kind"] == "photo":
        im = cover(read_photo(part["file"]), w, h)
        for _ in range(part["frames"]):
            yield im
        return
    want = collections.Counter(pick(clip.times[part["in"]:part["out"]], part["frames"]))
    part["repeated"] = sum(n - 1 for n in want.values())
    part["skipped"] = part["out"] - part["in"] - len(want)
    for i, im in enumerate(frames_of(clip, part["in"], part["out"])):
        if want[i]:
            im = cover(im, w, h)
            for _ in range(want[i]):
                yield im


class Encoder:
    """The tools' encoder (transitions.FrameEncoder, loop_seq.py's render), with the exact conversion and its matrix
    named in the file."""

    def __init__(self, path, w, h, fps, crf):
        self.said = tempfile.TemporaryFile()
        self.argv = ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(as_rate(fps)), "-i", "-", "-an",
                     *EXACT, "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
                     "-colorspace", "smpte170m", "-movflags", "+faststart", "-f", "mp4"]
        self.p = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", *self.argv, str(path)],
                                  stdin=subprocess.PIPE, stderr=self.said)

    def write(self, im):
        try:
            self.p.stdin.write(np.ascontiguousarray(im).tobytes())
        except BrokenPipeError:
            self.close()
            raise Failed("the encoder stopped before the last frame") from None

    def close(self):
        with contextlib.suppress(BrokenPipeError):
            self.p.stdin.close()
        if self.p.wait():
            self.said.seek(0)
            raise Failed(f"the encoder failed: {self.said.read(400).decode('utf8', 'replace').strip()}")

    def stop(self):
        if self.p.poll() is None:
            self.p.kill()
            self.p.wait()
        self.said.close()


def md5(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "md5").hexdigest()


def cmd_join(a):
    _PROG["on"], t0 = a.progress, time.time()
    doc, text = read_sequence(a.sequence)
    parts, cuts, fps = plan(doc)
    total = sum(p["frames"] for p in parts)
    w, h = canvas_of(doc["canvas"]["size"], a.long)
    out = Path(a.out)
    if (out / MP4).exists():
        raise Failed(f"{out / MP4} exists: a finished clip is never overwritten")
    progress(0, total, "read")
    clips = {}
    for p in parts:
        if p["kind"] == "photo":
            continue
        c = clips[p["file"]] = clips.get(p["file"]) or read_clip(p["file"])
        if len(c.times) != p["of"]:
            raise Differs(f"{Path(p['file']).name} holds {len(c.times)} frames and the sequence says {p['of']}, "
                          f"so its parts cannot add up to {total}")
        p["even_times"] = c.even
    out.mkdir(parents=True, exist_ok=True)
    part_file, i = out / (MP4 + ".part"), 0
    enc = Encoder(part_file, w, h, fps, a.crf)
    try:
        for p in parts:
            p["first"] = i
            for im in shown(p, clips.get(p["file"]), w, h):
                enc.write(im)
                i += 1
                if i % EVERY == 0:
                    progress(i, total, "frames")
            p["last"] = i - 1
            log(f"join: {p['kind']} {p['id']}: frames {p['first']} to {p['last']}, {Path(p['file']).name}")
        enc.close()
    finally:
        enc.stop()
    progress(i, total, "count")
    counted = len(read_clip(part_file).times)
    if counted != total:
        raise Differs(f"the joined clip holds {counted} frames and its parts add up to {total}")
    part_file.replace(out / MP4)
    rows = []
    for p in parts:
        keys = ("kind", "id", "file", "frames", "first", "last")
        row = {k: p[k] for k in keys}
        if p["kind"] != "photo":
            row |= {k: p[k] for k in ("of", "fps", "in", "out", "even_times", "repeated", "skipped")}
        rows.append({**row, "dropped": [0, p["of"] - 1] if p["kind"] == "joint" else []})
    record = {"mp4": MP4, "canvas": [w, h], "fps": fps, "frames": total, "counted": counted,
              "seconds": round(total / float(as_rate(fps)), 3), "sound": "dropped", "parts": rows, "cuts": cuts,
              "encoder": {"codec": "libx264", "preset": "medium", "crf": a.crf, "pix_fmt": "yuv420p",
                          "matrix": "smpte170m", "argv": enc.argv},
              "md5_mp4": md5(out / MP4), "sequence_sha256": hashlib.sha256(text).hexdigest(),
              "script_md5": md5(__file__), "wall_s": round(time.time() - t0, 2)}
    (out / "join.json").write_text(json.dumps(record, indent=1))
    print(json.dumps({k: record[k] for k in ("frames", "seconds", "canvas", "fps", "md5_mp4", "wall_s")}))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe", help="what a photo or a clip is, as JSON")
    p.add_argument("files", nargs="+", metavar="FILE")
    p.add_argument("--out", default="", help="the folder that gets probe.json and a picture of each file (print only)")
    p.set_defaults(run=cmd_probe)
    p = sub.add_parser("frame", help="one frame as an upright PNG")
    p.add_argument("file")
    p.add_argument("--at", default="first", help="first, last or a frame number from 0 (a photo is its own frame)")
    p.add_argument("--out", required=True)
    p.add_argument("--canvas", default="", help="W,H: crop the frame to this canvas as `join` does")
    p.set_defaults(run=cmd_frame)
    p = sub.add_parser("stills", help="the two frames each joint stands between, as PNG files")
    p.add_argument("sequence")
    p.add_argument("--out", required=True, help="the folder that gets <joint>/a.png, <joint>/b.png and stills.json")
    p.set_defaults(run=cmd_stills)
    p = sub.add_parser("join", help="photos, clips and transitions to one clip")
    p.add_argument("sequence")
    p.add_argument("--out", required=True, help=f"the folder that gets {MP4} and join.json")
    p.add_argument("--long", type=int, default=0, help="the long side in px of a draft (0: the canvas as it is)")
    p.add_argument("--crf", type=int, default=16, help="libx264's quality, lower is better (16)")
    p.add_argument("--progress", action="store_true", help="print `PROGRESS i n phase` lines on stderr")
    p.set_defaults(run=cmd_join)
    a = ap.parse_args()
    try:
        a.run(a)
    except Failed as e:
        log(f"FAILED: {e}")
        sys.exit(2)
    except Differs as e:
        log(str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
