"""What a clip is, and one of its frames as a picture (2026-12-27): two short runs of scripts/research/join_clips.py.

cv2 reads neither of them here. It ignores a clip's colour tag, so a phone clip's thumbnail would show other colours
than the joined clip does, and it reports the frame count of a file's header. The script decodes through ffmpeg.

`probe` gives the keys a sequence's item is made from: `kind`, `size`, and for a clip `fps`, `frames`, `even_times`,
`turn`, `colour`, `sound`. `still` writes a PNG; both stills of a joint pass the sequence's canvas, or the transition
between them is cropped to another shape than its neighbours. The join itself is a stage of the Runner.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, rel

LIMIT_S = 300.0
"""A clip is decoded to its end: under 1 s for 90 frames at 1920×1440 on this laptop."""


def _ask(settings: Settings, *args: str) -> Json:
    """One run of the script: the JSON on its stdout. Its FAILED: line is the refusal's sentence, a 409."""
    argv = [str(settings.python), rel(settings.join_clips, settings.root), *args]
    try:
        # 2026-12-27: S603: the argv is a list of the studio's own words and paths of the job
        p = subprocess.run(  # noqa: S603
            argv, capture_output=True, text=True, timeout=LIMIT_S, cwd=str(settings.root)
        )
    except subprocess.TimeoutExpired:
        raise StudioError(f"reading the file took longer than {LIMIT_S:g} s and was stopped", 504) from None
    if p.returncode == 0:
        answer: Json = json.loads(p.stdout)
        return answer
    lines = [x for x in p.stderr.splitlines() if x.strip()] or ["it said nothing"]
    log(f"join_clips {args[0]}: exit {p.returncode}: {lines[-1]}")
    if lines[-1].startswith("FAILED: "):
        raise StudioError(lines[-1].removeprefix("FAILED: "), 409)
    raise StudioError("the file could not be read; the studio's log holds the reason", 500)


def probe(settings: Settings, file: Path) -> Json:
    """A photo's or a clip's facts, as the script's docstring and the report e_b5a_join_script.md list them."""
    return _ask(settings, "probe", rel(file, settings.root))


def still(settings: Settings, file: Path, at: int | str, out: Path, canvas: tuple[int, int] | None = None) -> Json:
    """Frame `at` (a number from 0, "first" or "last") as an upright PNG at `out`: {frame, size, ...}."""
    crop = ["--canvas", f"{canvas[0]},{canvas[1]}"] if canvas else []
    return _ask(settings, "frame", rel(file, settings.root), "--at", str(at), "--out", rel(out, settings.root), *crop)
