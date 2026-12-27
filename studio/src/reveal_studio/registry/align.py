"""The align flow (phase C, 2026-12-26): a before and an after photo lined up by reveal.py align, compared and exported.

The stages are the design note's decisions 2 to 8, 13a and 14a (.claude/claude-docs/research/2026-12-26/): the import,
its optional branch that copies the pair into fixtures/, the alignment, the review and the export. Decisions 45 to 50
add three for a subject repainted whole, after a surface alignment: the completed export (`finish`), its joint measure
and the skeptic.

Names. BEFORE is the job's photo A and AFTER its photo B. The export is the stage named `render`, titled "export", so
the Runner never overwrites one; `finish` carries `keep`, which asks the same of it. `align` writes one folder per
mode: a rerun replaces its own mode's folder only.

Sentences. The fine-tune, subject and frame knobs copy `reveal.py align --help`; the help gives none for mode, style,
aspect and seconds, whose sentences come from HANDOFF.md sections 2a and 3.7. tests/integration/test_reveal_help.py
holds every flag, choice, default, sentence and range against the real help, and test_wall_pairs_help.py does so for
the knobs of `finish` and `measure`.

A fine-tune knob is unset by default (null) and then passes no flag: `--exposure 0` would switch off the light
matching the tool decides by itself. It carries two keys beside the shared shape: `group`, the fold the page draws it
in, and `range_by_mode`, the wider limits of a mode where the help states them (`range` holds the strict mode's).
"""

from __future__ import annotations

import re
from typing import Any

from reveal_studio.registry.entries import K

MODES = ["reshot", "loose", "surface"]
"""reveal.py's MODES, in its order."""
MATCH_NAMES = {"reshot": "strict", "loose": "loose", "surface": "surface"}
"""The page's one name for each mode: "strict match", "loose match", "surface fit" (2026-12-26). An export's own name
begins with it."""
BARS = {
    "reshot": {"inliers": 30, "rmse_px": 2.0},
    "loose": {"inliers": 12, "rmse_px": 4.0},
    "surface": {"held_share": 0.85},
}
"""What each mode asks of a fit (reveal.py CFG and MODES), printed beside the numbers it is asked of;
tests/integration/test_reveal_help.py holds them against the source."""
STYLES = ["wipe", "fade"]
ASPECTS = ["4:5", "9:16", "16:9", "1:1", "original"]
"""reveal.py's ASPECTS, in its order."""
FRAMES = ["before", "after"]
STUDIO_FRAME = "after"
"""The export's frame in the studio (the owner's answer of 2026-11-18); the tool's own default stays `before`."""
SECONDS_RANGE = [2.5, 12.0]
"""export_video clamps --seconds to it (reveal.py); the help states no range."""
FINE_TUNE = "fine-tune by hand"
"""The group of the seven knobs that are the sliders of Reveal's own page (decision 14a)."""

REFUSALS = (
    "Could not find enough",
    "The subject is too small for the surface mode",
    "The relief on the subject is too faint or too regular",
    "The relief on the subject gave no consistent fit",
    "The fit on the subject bends the AFTER photo out of shape",
)
"""How reveal.py's FAILED: line begins when it cannot fit this pair: the strict and the loose mode, and the groove
rounds of the surface mode, begin with the first. The tool exits 2 for a missing photo, outline, model or value too, and
those are no refusal of the pair. A held-out share under the floor is neither: the run ends well with `passed` false."""
FINISH_PREFIX = "finish_"
"""A completed export's folder is <pair>/finish_<name>/."""
FIT_FILES = ("H.npy", "matches.npz")
"""What the surface mode leaves in align/surface/ and wall_pairs.py reads through --fit."""
MEASURED_FILES = ("after.png", "before_aligned.png", "before_coverage.png")
"""The stills verify-after reads from the folder it writes into."""

FIXTURE_NAME_RE = re.compile(r"^[a-z][a-z0-9]*_[0-9]+\Z")
"""A catalogue name, <group>_<n>: fixture_import.py's own pattern, checked before the script starts."""

RESERVED_NAMES = frozenset(
    {"align", "fixture_import", "drafts", "raw", "stages", "plans", "requests", "answers", "rounds", "picks", "cache"}
    | {"owner_frames"}
)
"""The job folder's own folders: a pair of one of these names would put its exports inside another stage's folder. A
pair named `align` would list the alignments as exports."""


def _tune(
    key: str, typ: str, rng: list[float], what: str, by_mode: dict[str, list[float]] | None = None
) -> dict[str, Any]:
    return K(key, typ, None, what, f"--{key}", rng=rng) | {"group": FINE_TUNE, "range_by_mode": by_mode or {}}


TUNE_KNOBS: list[dict[str, Any]] = [
    _tune(
        "dx",
        "float",
        [-0.05, 0.05],
        "fine-tune: move AFTER right (negative: left), as a share of BEFORE's width; -0.05 to 0.05 (loose: -0.15 to 0.15)",
        {"loose": [-0.15, 0.15]},
    ),
    _tune(
        "dy",
        "float",
        [-0.05, 0.05],
        "fine-tune: move AFTER down (negative: up), as a share of BEFORE's height; -0.05 to 0.05 (loose: -0.15 to 0.15)",
        {"loose": [-0.15, 0.15]},
    ),
    _tune(
        "rot",
        "float",
        [-3.0, 3.0],
        "fine-tune: turn AFTER clockwise (negative: the other way), in degrees; -3 to 3 (loose: -15 to 15)",
        {"loose": [-15.0, 15.0]},
    ),
    _tune(
        "scale",
        "float",
        [0.94, 1.06],
        "fine-tune: resize AFTER about the centre, as a factor (1 leaves it); 0.94 to 1.06 (loose: 0.7 to 1.3)",
        {"loose": [0.7, 1.3]},
    ),
    _tune(
        "kh",
        "float",
        [-1.0, 1.0],
        "fine-tune: lean AFTER sideways, as a share of the slider (positive: the right side gets smaller); -1 to 1",
    ),
    _tune(
        "kv",
        "float",
        [-1.0, 1.0],
        "fine-tune: lean AFTER back or forward, as a share of the slider (positive: the bottom gets smaller); -1 to 1",
    ),
    _tune(
        "exposure",
        "int",
        [0, 100],
        "match AFTER's light to BEFORE's, strength in percent; unset: the alignment decides; 0 to 100",
    ),
]
TUNE_KEYS = [k["key"] for k in TUNE_KNOBS]

ALIGN_STAGES: list[dict[str, Any]] = [
    {
        "name": "import",
        "title": "import",
        "kind": "builtin",
        "optional": False,
        "terminal": None,
        "what": "Two photos read in place: BEFORE, the earlier one, and AFTER, the later one. Each is a symlink under raw/<pair>/ that keeps its extension, with a sha256. Pick a fixture pair by name or choose two photos in the file dialog; the originals are never copied or modified.",
        "knobs": [],
    },
    {
        "name": "import_fixture",
        "title": "add to fixtures",
        "kind": "script",
        "optional": True,
        "parent": "import",
        "branch": True,
        "stale_after": [],
        "backend": "fixture_import.py",
        "script": "fixture_import",
        "terminal": "import.json",
        "identity": ["import.json"],
        "what": "Copies the two photos into fixtures/ under a catalogue name, checks both sha256s and drafts the row for fixtures/MANIFEST.md. A taken name is refused. The row goes into a request file; a session fills it and appends it.",
        "knobs": [
            K(
                "name",
                "str",
                "",
                "the pair's catalogue name <group>_<n>, for example match_6; a taken name is refused",
                "--name",
            ),
        ],
    },
    {
        "name": "align",
        "title": "align",
        "kind": "script",
        "optional": False,
        "backend": "reveal.py align",
        "script": "reveal",
        "terminal": "metrics.json",
        "identity": ["before.jpg", "after_aligned.jpg"],
        "what": "Warps AFTER onto BEFORE and writes the two stills, their previews, the inlier points, the change mask and metrics.json under align/<mode>/. A rerun replaces its own mode's folder and leaves the other modes alone.",
        "knobs": [
            K(
                "mode",
                "str",
                "reshot",
                "how the photos are matched. Strict (reshot in the tool): one scene photographed again. Loose: similar photos, with wider limits. Surface: a repainted subject, fitted on its relief inside the outline you draw on BEFORE",
                "--mode",
                choices=MODES,
            ),
            *TUNE_KNOBS,
        ],
    },
    {
        "name": "review",
        "title": "review",
        "kind": "builtin",
        "optional": False,
        "terminal": None,
        "what": "The two aligned photos under the comparator: After on the left of the wipe, Before on the right. The change mask and the inlier map are two more pictures to lay over them. Nothing runs here.",
        "knobs": [],
    },
    {
        "name": "render",
        "title": "export",
        "kind": "script",
        "optional": False,
        "backend": "reveal.py align --video",
        "script": "reveal",
        "terminal": "metrics.json",
        "identity": ["transition.mp4"],
        "stale_after": [],
        "what": "Aligns again with the values of the alignment you reviewed, then writes the stills and transition.mp4 (H.264, 30 fps): a hold on Before, the change, a hold on After. A finished export is never overwritten.",
        "knobs": [
            K(
                "name",
                "str",
                "",
                "the export's folder name under <pair>/; a name that exists is refused; an empty name is made from the match, the change and the shape, for example strict_wipe_9x16",
            ),
            K(
                "mode",
                "str",
                "reshot",
                "the alignment to export; its fine-tune values and its outline come along from its last finished run",
                "--mode",
                choices=MODES,
            ),
            K(
                "style",
                "str",
                "wipe",
                "wipe = a soft seam moves from left to right with After on its left; fade = a plain crossfade",
                "--style",
                choices=STYLES,
            ),
            K(
                "aspect",
                "str",
                "4:5",
                "the clip's shape: 1080×1350, 1080×1920, 1920×1080 or 1080×1080, cut at the centre to fill it; original keeps the photo's shape, at most 1920 px long",
                "--aspect",
                choices=ASPECTS,
            ),
            K(
                "seconds",
                "float",
                4.6,
                "the clip's length; the tool clamps it to 2.5 to 12 s, with at least 0.8 s of hold at each end",
                "--seconds",
                rng=SECONDS_RANGE,
            ),
            K(
                "frame",
                "str",
                STUDIO_FRAME,
                "the photo that keeps its frame. after: writes after.png (the photo as it is), before_aligned.png and before_coverage.png (white where BEFORE has real pixels), without exposure matching",
                "--frame",
                choices=FRAMES,
            ),
        ],
    },
    {
        "name": "finish",
        "title": "completed export",
        "kind": "script",
        "optional": True,
        "keep": True,
        "backend": "wall_pairs.py render-after",
        "script": "wall_pairs",
        "terminal": "render.json",
        # the stills hold a colour profile with the time it was made; the clips and the mask repeat byte for byte
        "identity": ["reveal_native.mp4", "reveal_real_pixels.mp4", "reveal_4x5.mp4", "before_coverage.png"],
        "stale_after": [],
        "what": "For a surface alignment: warps BEFORE onto AFTER's whole frame and fills in the part BEFORE never showed. Writes the two photos, the mask of the filled part and three wipe clips. A finished one is never overwritten.",
        "knobs": [
            K(
                "name",
                "str",
                "",
                "the export's name; its folder is <pair>/finish_<name>/. A name that exists is refused; an empty name becomes field<width>, for example field200",
            ),
            K(
                "field",
                "float",
                0.0,
                "width in px of the smooth residual field; 0 is the homography alone. The wall pairs of 2026-11-18 used 200. The field stays ungraded until a skeptic's answer names the export",
                "--field",
            ),
            K(
                "win45",
                "str",
                "",
                "the 4:5 window in AFTER px (default: the largest of real pixels), as X,Y,W,H of the full photo, for example 0,0,3024,3780",
                "--win45",
            ),
        ],
    },
    {
        "name": "measure",
        "title": "joint measure",
        "kind": "script",
        "optional": True,
        "parent": "finish",
        "branch": True,
        "stale_after": [],
        "backend": "wall_pairs.py verify-after",
        "script": "wall_pairs",
        "terminal": "verify.json",
        "identity": [],
        "links": list(MEASURED_FILES),
        "scratch": ["_verify"],
        "what": "How far the joints of one completed export sit apart inside the outline, in nine zones, and what the same measure reads when AFTER is moved on purpose by 2 px right and 1.5 px up. It grades no field: it shares the fit's method.",
        "knobs": [
            K("name", "str", "", "the completed export to measure, by its folder name, for example finish_field200"),
            K(
                "strip",
                "int",
                96,
                "strip length in px of the joint measure (default 96). Joints that slope in BEFORE need a shorter one: 32 on wall_2",
                "--strip",
            ),
        ],
    },
    {
        "name": "skeptic",
        "title": "skeptic",
        "kind": "request",
        "optional": True,
        "terminal": None,
        "what": "A request file for the Claude Code session, once the job holds a completed export: most often two exports to compare, one with the field and one without. The answer gives a verdict per export, by a method of its own.",
        "knobs": [],
    },
]

FLOW: dict[str, Any] = {
    "title": "align a pair",
    "what": "A before and an after photo of one scene, lined up by reveal.py, compared under a slider and saved as aligned photos and a wipe or fade clip.",
    "enabled": True,
    "stages": ALIGN_STAGES,
    "candidates": {
        "stage": "render",
        "full": ["{root}/{seq}"],
        "draft": [],
        "terminal": "metrics.json",
        "mp4": "transition.mp4",
        "record_knobs": ["mode", "style", "aspect", "seconds", "frame"],
        "fields": ["metrics", "params", "auto_exposure"],
        "review": False,
        "also": [
            {
                "stage": "finish",
                "full": ["{root}/{seq}"],
                "draft": [],
                "terminal": "render.json",
                # the clip the viewer decodes frame by frame: at 1080×1350 it costs a fifth of the full frame's
                "mp4": "reveal_4x5.mp4",
                "clip": "video_4x5",
                "record_knobs": ["win45"],
                "fields": ["frame", "field_sigma_before_px", "field_max_before_px", "before_real_share_of_frame"],
                "review": False,
            }
        ],
    },
}
"""`candidates` is the spec jobs/candidates.py reads the exports by, and `also` the spec of the completed ones: the two
kinds share <pair>/ and differ by their terminal file, whatever their names say. `review` False: an export carries no
verdict, so none reads `unjudged` (decision 7: this flow has no page and no round). A completed export with a field says
"field ungraded" in the align view instead (decision 48, views/align.py)."""
