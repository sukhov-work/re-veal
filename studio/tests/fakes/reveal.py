#!/usr/bin/env python3
"""A stand-in for reveal.py in the unit tests: `align BEFORE AFTER --out DIR` with the real CLI's options, help
sentences, choices and defaults (reveal.py main(), 2026-12-26; tests/test_align_flow.py compares the flags with the
registry, tests/integration/test_reveal_help.py compares the real help). Reveal's verdict, the branch the pair and
director flows share, runs it with no option but --out.

It writes the files of a real run in its order: an empty DIR/jobs/<random id>/, preview_before.jpg and
preview_after.jpg, before.jpg and after_aligned.jpg (the inputs less a border, as the crop leaves them), with --emit
geometry.json, change_mask.png and before_full.jpg, with --video transition.mp4 (cv2's mp4v at a tenth of the real
size, the real frame count at 30 fps), and metrics.json last. Under --frame after the stills are after.png,
before_aligned.png and before_coverage.png. The surface mode adds H.npy and matches.npz, the fit wall_pairs.py reads;
H differs by the outline and by nothing else, as the real fit does. metrics.json holds the keys of the real
Job.status(), a random `id` among them, with numbers that differ by mode: reshot and loose are match_4's of 2026-12-26
(481 inliers, 0.79 px, 94; 580, 1.4 px, 82), surface is wall_1's (173 of 174 held-out windows, 0.47 px, 99, and the
block `surface`). after_aligned.jpg differs by mode and by fine-tune value, and repeats byte for byte for the same
ones. The inlier points lie on a grid over the left half of BEFORE, so a polygon on either half has a known count.

The refusals of the real tool are kept: a missing photo, a fine-tune value outside its mode's limits, the surface mode
without --subject. The environment steers the rest:
- FAKE_SLOW="align=2" spends that many seconds before writing;
- FAKE_REFUSE="align" prints a FAILED: line and exits 2 with nothing written but the work folder;
- FAKE_FEW="reshot,loose" refuses those modes with the real text for photos that share too little;
- FAKE_SURFACE="grooves", "small", "faint", "fit" or "bent" refuses the surface mode with one of the real fit's five
  sentences;
- FAKE_BELOW="reshot" writes those modes with `passed` false (wall_1's numbers: 26 inliers, 1.18 px, 40);
- FAKE_FAIL="align" exits 1 after a traceback line; FAKE_FAIL="video" does so after the stills are written, as the
  encoder's failure does.
In a tmp root this file also stands for the root's marker file reveal.py.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any

FEW = (
    "Could not find enough common detail between the two photos. They need to show the same scene from roughly the"
    " same spot."
)
NO_FIT = {
    "grooves": "Could not find enough common relief (joints, cracks, seams) on the subject in the two photos. Check"
    " that the outline holds the same surface in both.",
    "small": "The subject is too small for the surface mode: its outline spans 700 x 500 px of a 4032 x 3024 px BEFORE"
    " photo. It holds 6 match windows of 320 px (3 across, 2 down); the fit needs 12, at least 2 across and 2 down."
    " Outline more of the surface, or use larger photos.",
    "faint": "The relief on the subject is too faint or too regular to place the photo exactly (7 usable windows).",
    "fit": "The relief on the subject gave no consistent fit.",
    "bent": "The fit on the subject bends the AFTER photo out of shape. Check that the outline holds one flat surface.",
}
"""How the real surface mode declines a pair (tests/integration/test_reveal_help.py reads them in its source)."""
NUMBERS: dict[str, dict[str, Any]] = {
    "reshot": {"method": "sift", "inliers": 481, "rmse_px": 0.79, "confidence": 94, "changed_pct": 28.3},
    "loose": {"method": "sift", "inliers": 580, "rmse_px": 1.4, "confidence": 82, "changed_pct": 28.0},
    "surface": {"method": "surface", "inliers": 173, "rmse_px": 0.47, "confidence": 99, "changed_pct": 65.5},
}
SURFACE = {
    "start": "photos",
    "start_inliers": 44,
    "groove_inliers": [423, 371],
    "windows": 681,
    "held_windows": 174,
    "held_inliers": 173,
    "held_share": 0.994,
    "held_rmse_full_px": 1.18,
}
"""The block the surface mode adds to its metrics."""
BELOW = {"inliers": 26, "rmse_px": 1.18, "confidence": 40, "passed": False}
LIMITS = {
    "reshot": {"shift": 0.05, "rot": 3.0, "scale": 0.06},
    "loose": {"shift": 0.15, "rot": 15.0, "scale": 0.3},
    "surface": {"shift": 0.05, "rot": 3.0, "scale": 0.06},
}
NEUTRAL: dict[str, float] = {"dx": 0.0, "dy": 0.0, "rot": 0.0, "scale": 1.0, "kh": 0.0, "kv": 0.0, "exposure": 0}
SIZES = {"4:5": (108, 134), "9:16": (108, 192), "16:9": (192, 108), "1:1": (108, 108)}
"""A tenth of the real sizes, the sides even."""
BORDER = 2


def fail(text: str) -> int:
    print(f"FAILED: {text}", file=sys.stderr, flush=True)
    return 2


def crash(name: str) -> None:
    if name in os.environ.get("FAKE_FAIL", "").split(","):
        print("Traceback (most recent call last):", file=sys.stderr)
        print(f"RuntimeError: the fake {name} failed", file=sys.stderr, flush=True)
        sys.exit(1)


def limits_of(key: str, mode: str) -> tuple[float, float]:
    lim = LIMITS[mode]
    if key in ("dx", "dy"):
        return -lim["shift"], lim["shift"]
    if key == "scale":
        return 1 - lim["scale"], 1 + lim["scale"]
    return {"rot": (-lim["rot"], lim["rot"]), "exposure": (0, 100)}.get(key, (-1.0, 1.0))


def frame_count(seconds: float) -> int:
    """export_video's own count: 137 frames for 4.6 s."""
    seconds = min(12.0, max(2.5, seconds))
    hold = max(0.8, seconds * 0.22)
    return 2 * round(hold * 30) + round(max(0.8, seconds - 2 * hold) * 30)


def write_video(out: Path, left: Any, right: Any, aspect: str, style: str, seconds: float) -> None:
    """BEFORE, then AFTER from the left (wipe) or over it (fade)."""
    import cv2

    h, w = left.shape[:2]
    size = SIZES.get(aspect, (max(2, w - w % 2), max(2, h - h % 2)))
    a, b = cv2.resize(left, size), cv2.resize(right, size)
    n = frame_count(seconds)
    vw = cv2.VideoWriter(str(out / "transition.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), 30, size)
    for i in range(n):
        t = i / (n - 1)
        f = a.copy()
        if style == "fade":
            f = cv2.addWeighted(a, 1 - t, b, t, 0)
        else:
            f[:, : round(t * size[0])] = b[:, : round(t * size[0])]
        vw.write(f)
    vw.release()


def cmd_align(a: argparse.Namespace) -> int:
    out = Path(a.out)
    jid = uuid.uuid4().hex[:16]
    (out / "jobs" / jid).mkdir(parents=True, exist_ok=True)
    slow = dict(kv.split("=") for kv in os.environ.get("FAKE_SLOW", "").split(",") if "=" in kv)
    time.sleep(float(slow.get("align", 0)))
    if "align" in os.environ.get("FAKE_REFUSE", "").split(","):
        return fail("the photos share too little detail")
    crash("align")
    tune = {k: getattr(a, k) for k in NEUTRAL if getattr(a, k) is not None}
    for k, v in tune.items():
        lo, hi = limits_of(k, a.mode)
        if not lo <= v <= hi:
            return fail(f"--{k} {v:g} is outside its limits in the {a.mode} mode: {lo:g} to {hi:g}.")
    for p in (a.before, a.after):
        if not Path(p).is_file():
            return fail(f"File not found: {p}")
    if a.mode == "surface" and not a.subject:
        return fail("The surface mode needs the subject's outline on the BEFORE photo.")
    if a.mode in os.environ.get("FAKE_FEW", "").split(","):
        return fail(FEW)
    if a.mode == "surface" and os.environ.get("FAKE_SURFACE"):
        return fail(NO_FIT[os.environ["FAKE_SURFACE"]])
    write_run(a, out, jid, tune)
    return 0


def write_run(a: argparse.Namespace, out: Path, jid: str, tune: dict[str, float]) -> None:
    import cv2
    import numpy as np

    A, B = cv2.imread(a.before), cv2.imread(a.after)
    h, w = A.shape[:2]
    crop = [BORDER, BORDER, w - 2 * BORDER, h - 2 * BORDER]
    # the mode and the fine-tune values change the picture, as another fit would
    shift = 8 * list(NUMBERS).index(a.mode) + 5 * sum(1 for k, v in tune.items() if v != NEUTRAL[k])
    aligned = cv2.resize(cv2.add(B, np.full_like(B, shift)), (w, h))
    cut = (slice(BORDER, h - BORDER), slice(BORDER, w - BORDER))
    exports: dict[str, str] = {}

    def write(name: str, img: Any) -> None:
        cv2.imwrite(str(out / name), img)
        exports[name.rsplit(".", 1)[0]] = name

    for name, img in (("preview_before.jpg", A), ("preview_after.jpg", aligned)):
        small = img[cut]
        cv2.imwrite(str(out / name), cv2.resize(small, (small.shape[1] // 2, small.shape[0] // 2)))
    if a.frame == "after":
        write("after.png", B)
        write("before_aligned.png", cv2.resize(A, (B.shape[1], B.shape[0])))
        cover = np.zeros(B.shape[:2], np.uint8)
        cover[BORDER:-BORDER, BORDER:-BORDER] = 255
        write("before_coverage.png", cover)
    else:
        write("before.jpg", A[cut])
        write("after_aligned.jpg", aligned[cut])
    if a.mode == "surface":
        corners = [float(v) for q in a.subject.split(";") for v in q.split(",")]
        fit = np.array([[1.0, 0.0, sum(corners) / 1000], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
        np.save(out / "H.npy", fit)
        np.savez(out / "matches.npz", err=np.zeros(4), pA=np.zeros((4, 2)), pB=np.zeros((4, 2)))
        exports.update(fit="H.npy", matches="matches.npz")
    numbers = {**NUMBERS[a.mode], "passed": True}
    if a.mode in os.environ.get("FAKE_BELOW", "").split(","):
        numbers.update(BELOW)
    if a.emit:
        mask = np.zeros((h, w), np.uint8)
        mask[h // 4 : h // 2, w // 4 : w // 2] = 255
        write("change_mask.png", mask[cut])
        write("before_full.jpg", A)
        n = int(numbers["inliers"])
        pts = [[round((i % 20 + 0.5) / 20 * w / 2, 3), round((i // 20 + 0.5) / 40 * h, 3)] for i in range(n)]
        geometry = {
            **{k: numbers[k] for k in ("method", "inliers", "rmse_px", "passed")},
            "mode": a.mode,
            "frame": a.frame,
            "size_a": [w, h],
            "size_b": [B.shape[1], B.shape[0]],
            "crop": crop,
            "H": [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
            "points_a": pts,
            "points_b": pts,
            "full_scale": 1.0,
            "held_out": {"n": 174, "within_3px": n, "rmse_px": 1.18} if a.mode == "surface" else None,
        }
        (out / "geometry.json").write_text(json.dumps(geometry))
        exports["geometry"] = "geometry.json"
    crash("video")
    if a.video:
        write_video(out, A[cut], aligned[cut], a.aspect, a.style, a.seconds)
        exports["video"] = "transition.mp4"
    auto = 0 if a.frame == "after" else 70
    status = {
        "id": jid,
        "state": "ready",
        "note": "",
        "error": None,
        "metrics": {
            "method": numbers["method"],
            "inliers": numbers["inliers"],
            "rmse_px": numbers["rmse_px"],
            "ecc_rho": 0.9461,
            "peripheral_ssim": 0.539,
            "sharpness": 0.254,
            "local_max": True,
            "edge_overlap": 0.919,
            "luma_distance": 0.1154,
            "residual": False,
            "changed_pct": numbers["changed_pct"],
            "passed": numbers["passed"],
            "confidence": numbers["confidence"],
            **({"surface": SURFACE} if a.mode == "surface" else {}),
        },
        "params": {**NEUTRAL, "exposure": auto, **tune},
        "mode": a.mode,
        "limits": LIMITS[a.mode],
        "auto_exposure": auto,
        "exports": exports,
    }
    (out / "metrics.json").write_text(json.dumps(status, indent=2))
    print(json.dumps(status["metrics"], indent=2))
    print(f"Wrote: {', '.join(exports.values())} + metrics.json in {out}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="reveal.py", description="A fake reveal.py for the studio's tests: align only.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pa = sub.add_parser("align")
    pa.add_argument("before")
    pa.add_argument("after")
    pa.add_argument("--out", required=True)
    pa.add_argument("--mode", default="reshot", choices=list(NUMBERS))
    pa.add_argument("--video", action="store_true")
    pa.add_argument("--aspect", default="4:5", choices=[*SIZES, "original"])
    pa.add_argument("--style", default="wipe", choices=["wipe", "fade"])
    pa.add_argument("--seconds", type=float, default=4.6)
    pg = pa.add_argument_group("surface fit, frame, outputs and fine-tune", "All off or unset by default.")
    pg.add_argument(
        "--subject",
        metavar="X,Y;X,Y;...",
        help="the subject's outline on the BEFORE photo, in its full-resolution pixels; --mode surface needs it",
    )
    pg.add_argument(
        "--frame",
        default="before",
        choices=["before", "after"],
        help="the photo that keeps its frame. after: writes after.png (the photo as it is), before_aligned.png and "
        "before_coverage.png (white where BEFORE has real pixels), without exposure matching",
    )
    pg.add_argument(
        "--emit",
        action="store_true",
        help="also write geometry.json (the inlier points, the homography, the crop), change_mask.png and "
        "before_full.jpg",
    )
    for name, text in {
        "dx": "fine-tune: move AFTER right (negative: left), as a share of BEFORE's width; -0.05 to 0.05 (loose: "
        "-0.15 to 0.15)",
        "dy": "fine-tune: move AFTER down (negative: up), as a share of BEFORE's height; -0.05 to 0.05 (loose: -0.15 "
        "to 0.15)",
        "rot": "fine-tune: turn AFTER clockwise (negative: the other way), in degrees; -3 to 3 (loose: -15 to 15)",
        "scale": "fine-tune: resize AFTER about the centre, as a factor (1 leaves it); 0.94 to 1.06 (loose: 0.7 to "
        "1.3)",
        "kh": "fine-tune: lean AFTER sideways, as a share of the slider (positive: the right side gets smaller); -1 "
        "to 1",
        "kv": "fine-tune: lean AFTER back or forward, as a share of the slider (positive: the bottom gets smaller); "
        "-1 to 1",
        "exposure": "match AFTER's light to BEFORE's, strength in percent; unset: the alignment decides; 0 to 100",
    }.items():
        pg.add_argument(f"--{name}", metavar="N", type=int if name == "exposure" else float, help=text)
    return cmd_align(ap.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
