"""A fake scripts/research/join_clips.py for the studio's unit tests: the real flags, the real JSON keys, the real files
in their order and the real frame arithmetic, with cv2 for ffmpeg (this venv holds no ffmpeg) and mp4v for H.264. The
integration test holds its keys, its counts and its exit codes against the real script's.

A clip is upright, untagged, even and silent, unless a file beside it named <clip>.fake.json says otherwise: its keys
replace the probe's ({"even_times": false}). FAKE_SLOW="join=3" sleeps that many seconds, FAKE_REFUSE="probe,join"
prints a FAILED: line and exits 2, and FAKE_FAIL="join" ends as a count that differs does: both numbers, exit code 1.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

import cv2

PHOTOS = {".dng", ".arw", ".heic", ".heif", ".hif", ".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}


def say(line: str) -> None:
    print(line, file=sys.stderr, flush=True)


class Refused(Exception):
    """The FAILED: line; `probe --out` keeps it as a file's own reason and goes on."""


def refuse(why: str) -> None:
    raise Refused(why)


def steer(name: str) -> None:
    slow = dict(kv.split("=") for kv in os.environ.get("FAKE_SLOW", "").split(",") if "=" in kv)
    time.sleep(float(slow.get(name, 0)))
    if name in os.environ.get("FAKE_REFUSE", "").split(","):
        refuse(f"the fake {name} refuses")
    if name in os.environ.get("FAKE_FAIL", "").split(","):
        say("the joined clip holds 7 frames and its parts add up to 9")
        sys.exit(1)


def decode(path: str) -> tuple[list[Any], float]:
    if not Path(path).is_file():
        refuse(f"there is no file {path}")
    cap, out = cv2.VideoCapture(path), []
    while True:
        ok, im = cap.read()
        if not ok:
            break
        out.append(im)
    if not out:
        refuse(f"{Path(path).name} is not a clip that ffmpeg can read: it holds no picture")
    return out, float(cap.get(cv2.CAP_PROP_FPS))


def photo(path: str) -> Any:
    im = cv2.imread(path)
    if im is None:
        refuse(f"{Path(path).name} is not a photo that can be read: the fake reads what cv2 reads")
    return im


def canvas_of(w: float, h: float, long: int) -> tuple[int, int]:
    s = long / max(w, h) if long and max(w, h) > long else 1.0
    return max(2, round(w * s) & ~1), max(2, round(h * s) & ~1)


def cover(im: Any, w: int, h: int) -> Any:
    (H, W), s = im.shape[:2], max(w / im.shape[1], h / im.shape[0])
    r = cv2.resize(im, (max(w, round(W * s)), max(h, round(H * s))), interpolation=cv2.INTER_AREA)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y : y + h, x : x + w].copy()


def facts(file: str) -> tuple[dict[str, Any], Any]:
    if Path(file).suffix.lower() in PHOTOS:
        im = photo(file)
        return {"file": file, "kind": "photo", "size": [im.shape[1], im.shape[0]]}, im
    frames, fps = decode(file)
    h, w = frames[0].shape[:2]
    doc = {"file": file, "kind": "clip", "size": [w, h], "fps": round(fps, 5), "frames": len(frames),
           "seconds": round(len(frames) / fps, 3), "even_times": True, "turn": 0,
           "colour": {"range": None, "matrix": None, "primaries": None, "transfer": None}, "sound": False,
           "codec": "mpeg4", "errors": []}  # fmt: skip
    more = Path(file + ".fake.json")
    return {**doc, **(json.loads(more.read_text()) if more.is_file() else {})}, frames[0]


def cmd_probe(a: argparse.Namespace) -> None:
    if not a.out:
        for f in a.files:
            print(json.dumps(facts(f)[0]))
        return
    out, rows = Path(a.out), []
    out.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(a.files):
        try:
            row, im = facts(f)
            cv2.imwrite(str(out / f"{i}.jpg"), im)
            rows.append({**row, "picture": f"{i}.jpg"})
        except Refused as e:
            kind = "photo" if Path(f).suffix.lower() in PHOTOS else "clip"
            rows.append({"file": f, "kind": kind, "error": str(e)})
    (out / "probe.json").write_text(json.dumps({"files": rows, "script_md5": "fake"}, indent=1))


def cmd_stills(a: argparse.Namespace) -> None:
    doc, out = json.loads(Path(a.sequence).read_bytes()), Path(a.out)
    w, h = canvas_of(*doc["canvas"]["size"], 0)
    items, rows = {i["id"]: i for i in doc["items"]}, []
    for j in doc["joints"]:
        row: dict[str, Any] = {"id": j["id"]}
        (out / j["id"]).mkdir(parents=True)
        for side, item in zip("ab", (items[x] for x in j["between"]), strict=True):
            at = None
            if item["kind"] == "photo":
                im = photo(item["path"])
            else:
                frames, _ = decode(item["path"])
                if len(frames) != item["frames"]:
                    name = Path(item["path"]).name
                    say(f"{name} holds {len(frames)} frames and the sequence says {item['frames']}")
                    sys.exit(1)
                at = item["out"] - 1 if side == "a" else item["in"]
                im = frames[at]
            cv2.imwrite(str(out / j["id"] / f"{side}.png"), cover(im, w, h))
            row[side] = {"item": item["id"], "file": item["path"], "frame": at}
        rows.append(row)
    out.mkdir(parents=True, exist_ok=True)
    (out / "stills.json").write_text(json.dumps({"canvas": [w, h], "joints": rows, "wall_s": 0.0}, indent=1))


def cmd_frame(a: argparse.Namespace) -> None:
    at = None
    if Path(a.file).suffix.lower() in PHOTOS:
        im = photo(a.file)
    else:
        frames, _ = decode(a.file)
        at = {"first": 0, "last": len(frames) - 1}.get(a.at)
        at = int(a.at) if at is None else at
        if at >= len(frames):
            refuse(f"{Path(a.file).name} holds {len(frames)} frames; frame {at} is not one of them")
        im = frames[at]
    if a.canvas:
        w, h = (int(v) for v in a.canvas.split(","))
        im = cover(im, *canvas_of(w, h, 0))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(a.out, im)
    kind, size = "photo" if at is None else "clip", [im.shape[1], im.shape[0]]
    print(json.dumps({"file": a.file, "kind": kind, "frame": at, "size": size, "out": a.out}))


def part_of(row: dict[str, Any], kind: str, fps: float) -> dict[str, Any]:
    if kind == "photo":
        n = max(1, math.floor(row["hold_s"] * fps + 0.5))
        return {"kind": kind, "id": row["id"], "file": row["path"], "frames": n, "dropped": []}
    of = row["frames"]
    lo, hi = (1, of - 1) if kind == "joint" else (row.get("in", 0), row.get("out", of))
    if not 0 <= lo < hi <= of:
        refuse(f"{row['id']}: frames {lo} to {hi} are outside a clip of {of}")
    n = max(1, math.floor((hi - lo) * fps / row["fps"] + 0.5))
    return {"kind": kind, "id": row["id"], "file": row["path"], "frames": n, "of": of, "fps": row["fps"], "in": lo,
            "out": hi, "even_times": True, "repeated": max(0, n - (hi - lo)), "skipped": max(0, hi - lo - n),
            "dropped": [0, of - 1] if kind == "joint" else []}  # fmt: skip


def cmd_join(a: argparse.Namespace) -> None:
    t0, text = time.time(), Path(a.sequence).read_bytes()
    doc, out = json.loads(text), Path(a.out)
    fps, items = doc["canvas"]["fps"], doc["items"]
    joints = {tuple(j["between"]): j for j in doc.get("joints") or []}
    parts: list[dict[str, Any]] = []
    cuts = []
    for k, it in enumerate(items):
        parts.append(part_of(it, it["kind"], fps))
        if k + 1 < len(items):
            pair = (it["id"], items[k + 1]["id"])
            j = joints.get(pair) or {}
            if j.get("clip") and not j.get("path"):
                refuse(f"{j['id']}: it names a clip of its job and no `path`: this script reads files only")
            if j.get("path"):
                parts.append(part_of(j, "joint", fps))
            else:
                cuts.append({"id": j.get("id"), "between": list(pair), "at": sum(p["frames"] for p in parts)})
    if (out / "sequence.mp4").exists():
        refuse(f"{out / 'sequence.mp4'} exists: a finished clip is never overwritten")
    total, done = sum(p["frames"] for p in parts), 0
    if a.progress:
        say(f"PROGRESS 0 {total} read")
    w, h = canvas_of(*doc["canvas"]["size"], a.long)
    out.mkdir(parents=True, exist_ok=True)
    vw = cv2.VideoWriter(str(out / "sequence.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    for p in parts:
        shown = [photo(p["file"])] if p["kind"] == "photo" else decode(p["file"])[0]
        if p["kind"] != "photo" and len(shown) != p["of"]:
            say(f"{Path(p['file']).name} holds {len(shown)} frames and the sequence says {p['of']}, "
                f"so its parts cannot add up to {total}")  # fmt: skip
            sys.exit(1)
        shown, p["first"] = shown[p.get("in", 0) : p.get("out", 1)], done
        for i in range(p["frames"]):
            vw.write(cover(shown[round(i * (len(shown) - 1) / max(1, p["frames"] - 1))], w, h))
        done += p["frames"]
        p["last"] = done - 1
        if a.progress:
            say(f"PROGRESS {done} {total} frames")
    vw.release()
    steer("join")
    if a.progress:
        say(f"PROGRESS {done} {total} count")
    doc = {"mp4": "sequence.mp4", "canvas": [w, h], "fps": fps, "frames": total, "counted": total,
           "seconds": round(total / fps, 3), "sound": "dropped", "parts": parts, "cuts": cuts,
           "encoder": {"codec": "mp4v", "preset": "", "crf": a.crf, "pix_fmt": "yuv420p", "matrix": "", "argv": []},
           "md5_mp4": hashlib.md5((out / "sequence.mp4").read_bytes()).hexdigest(),  # noqa: S324
           "sequence_sha256": hashlib.sha256(text).hexdigest(), "script_md5": "fake",
           "wall_s": round(time.time() - t0, 2)}  # fmt: skip
    (out / "join.json").write_text(json.dumps(doc, indent=1))
    print(json.dumps({k: doc[k] for k in ("frames", "seconds", "canvas", "fps", "md5_mp4", "wall_s")}))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe")
    p.add_argument("files", nargs="+")
    p.add_argument("--out", default="")
    p.set_defaults(run=cmd_probe)
    p = sub.add_parser("stills")
    p.add_argument("sequence")
    p.add_argument("--out", required=True)
    p.set_defaults(run=cmd_stills)
    p = sub.add_parser("frame")
    p.add_argument("file")
    p.add_argument("--at", default="first")
    p.add_argument("--out", required=True)
    p.add_argument("--canvas", default="")
    p.set_defaults(run=cmd_frame)
    p = sub.add_parser("join")
    p.add_argument("sequence")
    p.add_argument("--out", required=True)
    p.add_argument("--long", type=int, default=0)
    p.add_argument("--crf", type=int, default=16)
    p.add_argument("--progress", action="store_true")
    p.set_defaults(run=cmd_join)
    a = ap.parse_args()
    try:
        if a.cmd != "join":
            steer(a.cmd)
        a.run(a)
    except Refused as e:
        say(f"FAILED: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
