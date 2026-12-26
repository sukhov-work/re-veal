#!/usr/bin/env python3
"""A stand-in for scripts/research/wall_pairs.py in the unit tests: the two commands the align flow runs,
`render-after` and `verify-after`, with the real script's options, help sentences and file names (2026-12-26;
tests/integration/test_wall_pairs_help.py compares the real help and the real source).

render-after reads --fit's H.npy (and matches.npz with a field) as the real one does, and dies with a traceback when
one is missing. It writes after.png and after.jpg (the after photo), before_aligned.png and .jpg, before_coverage.png,
H_before_to_after.npy, the three clips and render.json last, whose numbers are wall_1's of 2026-11-18. The before still
and the clips differ by the field's width. verify-after reads the three stills in its own --out folder, as the real one
does, and writes _verify/ and verify.json with wall_1's joints there.

The environment steers the rest:
- FAKE_SLOW="finish=2" spends that many seconds before the clips; "measure=2" before the measure;
- FAKE_FAIL="finish" dies after the stills as the real encoder's failure does: a FAILED: line and exit 1, not 2;
  FAKE_FAIL="measure" dies after _verify/ is written, with numpy's error for an outline that covers nothing real;
- FAKE_JOINTS="0" measures a wall without one joint: the real script then writes medians of 0.0.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np

FRAMES = 150
"""The real clip's: 5 s at 30 frames a second."""
ZONES: list[list[Any]] = [
    # zone, vertical joints, dx, level joints, dy; then the same with the control shift: wall_1's verify.json
    ["r0c0", 0, None, 11, -0.21, 0, None, 11, -1.73],
    ["r0c1", 9, -0.52, 15, -0.08, 10, 1.08, 15, -1.59],
    ["r0c2", 3, -0.75, 15, 0.23, 3, 1.32, 15, -1.29],
    ["r1c0", 1, 0.06, 21, 0.08, 1, 2.04, 21, -1.46],
    ["r1c1", 6, -1.61, 15, 0.29, 5, 0.78, 15, -1.31],
    ["r1c2", 2, -0.73, 9, 0.14, 2, 1.32, 9, -1.36],
    ["r2c0", 0, None, 7, 0.04, 0, None, 6, -1.51],
    ["r2c1", 1, 0.41, 14, 0.17, 1, 2.57, 14, -1.37],
    ["r2c2", 3, -1.21, 4, 2.47, 3, 0.78, 4, 0.91],
]
BASE = {"joints_v": 25, "joints_h": 111, "dx_median": -0.89, "dx_abs_median": 1.18, "dx_abs_p90": 2.44}
BASE |= {"dy_median": 0.17, "dy_abs_median": 0.32, "dy_abs_p90": 1.27}
CONTROL = {"joints_v": 25, "joints_h": 110, "dx_median": 1.18, "dx_abs_median": 1.32, "dx_abs_p90": 2.89}
CONTROL |= {"dy_median": -1.37, "dy_abs_median": 1.39, "dy_abs_p90": 2.12}


def slow(name: str) -> None:
    table = dict(kv.split("=") for kv in os.environ.get("FAKE_SLOW", "").split(",") if "=" in kv)
    time.sleep(float(table.get(name, 0)))


def box(text: str) -> tuple[int, ...]:
    v = tuple(int(q) for q in text.split(","))
    if len(v) != 4 or v[2] < 1 or v[3] < 1:
        raise ValueError(text)
    return v


def photo(path: str) -> Any:
    im = cv2.imread(str(Path(path).resolve()))
    if im is None:
        raise FileNotFoundError(f"File not found: {path}")
    return im


def clip(path: Path, a: Any, b: Any, size: tuple[int, int]) -> int:
    """BEFORE, then AFTER from the left."""
    a, b = cv2.resize(a, size), cv2.resize(b, size)
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, size)
    for i in range(FRAMES):
        f = a.copy()
        seam = round(i / (FRAMES - 1) * size[0])
        f[:, :seam] = b[:, :seam]
        vw.write(f)
    vw.release()
    return FRAMES


def render_after(a: argparse.Namespace, out: Path) -> None:
    A, B = photo(a.before), photo(a.after)
    H = np.load(Path(a.fit) / "H.npy")
    if a.field > 0:
        np.load(Path(a.fit) / "matches.npz")["err"]
    total = 3 + 3 * FRAMES

    def tick(i: int, phase: str) -> None:
        if a.progress:
            print(f"PROGRESS {i} {total} {phase}", file=sys.stderr, flush=True)

    h, w = B.shape[:2]
    before = cv2.resize(cv2.add(A, np.full_like(A, 20 if a.field > 0 else 0)), (w, h))
    tick(1, "warp")
    out.mkdir(parents=True, exist_ok=True)
    for name, im in (("after", B), ("before_aligned", before)):
        cv2.imwrite(str(out / f"{name}.png"), im)
        cv2.imwrite(str(out / f"{name}.jpg"), im)
    real = np.zeros((h, w), np.uint8)
    real[2 : h - 2, 2 : w - 2] = 255
    cv2.imwrite(str(out / "before_coverage.png"), real)
    np.save(out / "H_before_to_after.npy", np.linalg.inv(H))
    tick(3, "stills")
    slow("finish")
    if "finish" in os.environ.get("FAKE_FAIL", "").split(","):
        raise SystemExit("FAILED: ffmpeg: the fake encoder failed")
    rect = (2, 2, w - 4, h - 4)
    wh = (h - 4) & ~1
    win = a.win45 or (2, 2, int(wh * 4 / 5) & ~1, wh)

    def named(v: tuple[int, ...], share: float) -> dict[str, Any]:
        return {**dict(zip("xywh", v, strict=True)), "before_real_share": share}

    def holds(k: tuple[int, ...], c: tuple[int, ...]) -> bool:
        return k[0] >= c[0] and k[1] >= c[1] and k[0] + k[2] <= c[0] + c[2] and k[1] + k[3] <= c[1] + c[3]

    share45 = 0.8276 if a.win45 else 1.0  # wall_1's hand-set window, wall_2's largest one of real pixels
    info: dict[str, Any] = {
        "pair": a.pair,
        "frame": "after",
        "before": Path(a.before).resolve().name,
        "after": Path(a.after).resolve().name,
        "size": [w, h],
        "field_sigma_before_px": a.field,
        "field_max_before_px": 2.04 if a.field > 0 else None,
        "before_real_share_of_frame": 0.7759,
        "real_rectangle": named(rect, 1.0),
        "window_4x5": named(win, share45),
    }
    if a.keep:
        info["keep"] = [
            {"box": list(k), "inside_real_rectangle": holds(k, rect), "inside_window_4x5": holds(k, win)}
            for k in a.keep
        ]

    def cut(im: Any, v: tuple[int, ...]) -> Any:
        return im[v[1] : v[1] + v[3], v[0] : v[0] + v[2]]

    for key, name, v, size, more in (
        ("video_native", "reveal_native.mp4", (0, 0, w, h), (w, h), {"shows": "the full frame"}),
        ("video_real_pixels", "reveal_real_pixels.mp4", rect, (rect[2], rect[3]), {"shows": "real_rectangle"}),
        ("video_4x5", "reveal_4x5.mp4", win, (108, 134), {}),
    ):
        n = clip(out / name, cut(before, v), cut(B, v), size)
        info[key] = {"file": name, **more, "size": list(size), "frames": n}
        tick(3 + FRAMES, "frames")
    if not a.no_video:
        tick(total, "frames")
    (out / "render.json").write_text(json.dumps(info, indent=1))
    print(json.dumps(info), flush=True)


def reading(row: dict[str, Any], shift: list[float], at: int) -> dict[str, Any]:
    zones = [{"zone": z[0], "n_v": z[at], "dx_med": z[at + 1], "n_h": z[at + 2], "dy_med": z[at + 3]} for z in ZONES]
    if os.environ.get("FAKE_JOINTS") == "0":  # as the real script: no joint at all reads as a median of 0.0
        row = {k: 0 if k.startswith("joints") else 0.0 for k in row}
        zones = [{"zone": z[0], "n_v": 0, "dx_med": None, "n_h": 0, "dy_med": None} for z in ZONES]
    return {"shift_control": shift, **row, "zones": zones}


def verify_after(a: argparse.Namespace, out: Path) -> None:
    photo(a.before), photo(a.after)
    np.load(Path(a.fit) / "H.npy")
    before, after = photo(str(out / "before_aligned.png")), photo(str(out / "after.png"))
    cover = photo(str(out / "before_coverage.png"))
    slow("measure")
    tmp = out / "_verify"
    tmp.mkdir(exist_ok=True)
    cv2.imwrite(str(tmp / "before.png"), before)
    cv2.imwrite(str(tmp / "after_aligned.png"), after)
    np.save(tmp / "wall_mask_crop.npy", cover[..., 0])
    if "measure" in os.environ.get("FAKE_FAIL", "").split(","):
        raise ValueError("zero-size array to reduction operation minimum which has no identity")
    res = {
        "strip_px": a.strip or 96,
        "measured_in": "BEFORE-frame px after one common resampling of both stills",
        "delivered_px_per_measured_px_at_wall_centre": [1.028, 1.01],
        "measure": reading(BASE, [0.0, 0.0], 1),
        "control_shift_2_-1.5": reading(CONTROL, [2.0, -1.5], 5),
    }
    (out / "verify.json").write_text(json.dumps(res, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description="A fake wall_pairs.py for the studio's tests.")
    ap.add_argument("cmd", choices=["fit", "render", "verify", "render-after", "verify-after"])
    ap.add_argument(
        "pair",
        nargs="?",
        choices=["a", "b"],
        help="a pair of the script's constants; without it --before, --after and --wall are needed",
    )
    ap.add_argument("--out", required=True)
    ap.add_argument("--fit", help="render: the fit folder (H.npy, matches.npz)")
    ap.add_argument("--scale", type=float, default=1.0, help="render: uniform canvas scale over BEFORE's frame")
    ap.add_argument(
        "--field",
        type=float,
        default=0.0,
        help="render: width in px of the smooth residual field; 0 is the homography alone",
    )
    ap.add_argument("--no-video", action="store_true")
    ap.add_argument("--before", help="the BEFORE photo")
    ap.add_argument("--after", help="the AFTER photo")
    ap.add_argument(
        "--wall", metavar="X,Y;X,Y;...", help="the painted face as a polygon in BEFORE's full-resolution px"
    )
    ap.add_argument(
        "--win45",
        type=box,
        metavar="X,Y,W,H",
        help="render-after: the 4:5 window in AFTER px (default: the largest of real pixels)",
    )
    ap.add_argument(
        "--keep",
        type=box,
        action="append",
        metavar="X,Y,W,H",
        help="a box in AFTER px no crop should cut; render.json says which crops hold it (repeatable)",
    )
    ap.add_argument(
        "--strip", type=int, help="verify, verify-after: strip length in px of the joint measure (default 96)"
    )
    ap.add_argument(
        "--progress",
        action="store_true",
        help="fit, render, render-after: print `PROGRESS i n phase` lines on stderr",
    )
    a = ap.parse_args()
    need = {"render-after": ("before", "after")}.get(a.cmd, ("before", "after", "wall"))
    missing = [f"--{k}" for k in need if not getattr(a, k)]
    if missing:
        ap.error(f"{a.cmd} without a pair tag needs {' '.join(missing)}")
    if a.cmd == "render-after":
        render_after(a, Path(a.out))
    elif a.cmd == "verify-after":
        verify_after(a, Path(a.out))
    else:
        ap.error(f"the fake has no {a.cmd}")


if __name__ == "__main__":
    main()
