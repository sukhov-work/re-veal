"""The pair transition flow (phase B): two photos animated from one into the other by transitions.py.

The stages and their sentences are the entries of .claude/claude-docs/research/2026-11-05/b_pair_research.md, Part 1:
the import, Reveal's verdict (the branch shared with the director flow, registry/common.py), the relation (a 1920 px
read of the pair's class, three frames long), the render, the skeptic, the page the studio writes and the grades. A knob's
sentence is `transitions.py pair --help`'s where the help has one; its range is TransitionSpec.clamp's where clamp
states one (transitions.py:205-216), else null.

`identity`: the relation's result is its mp4 and its strip, since report.json holds three clock keys
(correspondence_s, render_s, total_s) and changes on every run; a render's is its mp4.
`stale_after`: a render reads A and B only, so a relation rerun leaves the renders as they are; the page goes stale
after a later full render.

`candidates` is the spec jobs/candidates.py reads a pair job's renders by: the folders of the full renders and the
drafts ({root} the job's run folder, {job} the job folder, {seq} the pair's name), the file that marks a finished
render, its mp4, the knobs copied from the record that wrote it, and the terminal file's fields copied onto the
candidate.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.common import VERDICT_STAGE
from reveal_studio.registry.entries import K

RELATION_LONG = 1920
"""The relation's long edge since 2026-12-27 (decision 11 of the day's design note): at 480 px, the workbench's, three
of 21 pairs read as unrelated that hold 70 to 1,186 matched points at 1920."""
RELATION_SECONDS = 0.1
"""The relation's length in seconds: the shortest the tool takes, three frames. The read is what the run is for, and at
this length it costs what the one-second read at 480 px did (1.8 s against 1.7 to 2.2 s on three pairs, 2026-12-27)."""
RELATION_FRAMES = 3
"""A clip of so few frames has no quality to judge: each of its steps is half of the whole change."""
PRESETS = ["morph", "dissolve", "flow-dissolve", "snap-morph", "iris", "wipe", "luma"]
"""transitions.py's PRESETS, in its order (transitions.py:245-254; `pair --help` lists the same seven)."""

PAIR_STAGES: list[dict[str, Any]] = [
    {
        "name": "import",
        "title": "import",
        "kind": "builtin",
        "optional": False,
        "terminal": None,
        "what": "Two photos read in place: A, the start (BEFORE), and B, the finish (AFTER). Each is a symlink under raw/<pair>/ that keeps its extension, with a sha256. Pick a fixture pair by name or choose two photos in the file dialog; the originals are never copied or modified.",
        "knobs": [],
    },
    VERDICT_STAGE,
    {
        "name": "relation",
        "title": "relation",
        "kind": "script",
        "optional": False,
        "backend": "transitions.py pair",
        "script": "transitions",
        "terminal": "report.json",
        "identity": ["transition.mp4", "strip.jpg"],
        "what": "Three frames of a transition at 1920 px, read for the relation it reports. Class A: a sane homography with 30 or more SIFT inliers, so the photos morph along a dense flow. Class B: each photo zooms and pans about its salient blob. Writes transition.mp4, strip.jpg and report.json; a rerun replaces the folder.",
        "knobs": [],
    },
    {
        "name": "render",
        "title": "render",
        "kind": "script",
        "optional": False,
        "backend": "transitions.py pair",
        "script": "transitions",
        "terminal": "report.json",
        "identity": ["transition.mp4"],
        "stale_after": [],
        "what": "The transition from A to B with the settings. Writes transition.mp4 (libx264, crf 18, yuv420p), strip.jpg (up to 8 tiles 160 px tall, the first and last frames included) and report.json (the class, the method, the correspondence and the quality basket). A finished render is never overwritten.",
        "knobs": [
            K(
                "name",
                "str",
                "",
                "The clip's name. An empty one takes the kind and the length, for example morph_1s. A name that a clip has already is refused.",
            ),
            K(
                "draft",
                "int",
                0,
                "The draft's long side in pixels, 480 as a rule. 0 renders the full size.",
            ),
            K(
                "max_long",
                "int",
                1920,
                "The full render's long side in pixels, 1920 at first. 0 takes the photos' own size, which is slower and larger.",
            ),
            # The sentences are plain ones since 2026-12-27 (the critique's finding 7): each says what the setting does to the
            # clip. tests/integration/test_transitions_help.py holds the tool's own words, so a change there is seen here.
            K(
                "seconds",
                "float",
                1.0,
                "The clip's length, from 0.1 to 10 seconds.",
                "--seconds",
                rng=[0.1, 10.0],
            ),
            K(
                "fps",
                "float",
                30.0,
                "Frames per second, 1 or more. The clip holds this many frames for each second, and 2 at least.",
                "--fps",
            ),
            K(
                "preset",
                "str",
                "morph",
                "The kind of transition. A morph moves each thing to its place on the other photo, and a snap-morph waits, then goes. A dissolve fades, and a flow-dissolve moves while it fades. An iris opens a circle, a wipe moves an edge, and luma starts with the bright parts.",
                "--preset",
                choices=PRESETS,
            ),
            K(
                "color",
                "float",
                0.7,
                "How far the colours of both photos are drawn together on the way, from 0 to 1. At 0 each photo keeps its own colours until the other one has taken over.",
                "--color",
                rng=[0.0, 1.0],
            ),
            # backlog T108: the CLI's --warp overrides every preset's own value. transitions.py:236 blends the preset's pace with
            # an even one by this number, and the shift itself is always whole: it sets a pace, not how far things bend
            K(
                "warp",
                "float",
                1.0,
                "How gently the movement starts and stops, from 0 to 1. At 0 things move at an even speed. It counts for morph, snap-morph and flow-dissolve, the kinds that move the picture. A flow-dissolve was made for 0.6.",
                "--warp",
                rng=[0.0, 1.0],
            ),
            K(
                "canvas",
                "str",
                "finish",
                "The clip's shape: finish takes photo B's, and common takes the smaller width and the smaller height of the two.",
                "--canvas",
                choices=["finish", "common"],
            ),
            K(
                "anchors",
                "str",
                "",
                "Matched points: a place on photo A and the place on photo B it goes to. Your marks write them. By hand, type three or more as ax,ay,bx,by with a semicolon between them, in pixels of the clip.",
                "--anchors",
            ),
            K(
                "anchor_falloff",
                "float",
                0.45,
                "How far from the frame's edge a point's pull fades, as a share of the shorter side. At 0 it does not fade, and the edge of a photo can show in the clip. It counts only when points are set.",
                "--anchor-falloff",
                rng=[0.0, 0.5],
            ),
            K(
                "force_class",
                "str",
                "",
                "Whether the photos count as one scene, A, or as two, B. Empty takes what was measured. In one scene things move to their places; with two, each photo moves and zooms as a whole.",
                "--class",
                choices=["", "A", "B"],
            ),
            K(
                "camera",
                "str",
                "flat",
                "The camera's move on two different scenes. Flat moves the whole picture alike. Ramp moves the lower part more, as if it were nearer. Model reads what is near from the depth model on this laptop.",
                "--camera",
                choices=["flat", "ramp", "model"],
            ),
            K(
                "zoom",
                "float",
                0.1,
                "How far the camera zooms on two different scenes, from 0.02 to 0.5 of the picture.",
                "--zoom",
                rng=[0.02, 0.5],
            ),
        ],
    },
    {
        "name": "skeptic",
        "title": "skeptic",
        "kind": "request",
        "optional": False,
        "terminal": None,
        "what": "A request for a second look at the full renders. Claude cuts crops at full size and answers with a verdict per candidate on the transition.mp4 md5 it judged. The page refuses an unjudged candidate unless you override.",
        "knobs": [],
    },
    {
        "name": "page",
        "title": "page",
        "kind": "builtin",
        "optional": False,
        "terminal": "index.html",
        "stale_after": ["render"],
        "what": "The review page the studio writes over the listed full renders, in their order: A and B, then per candidate the player, the labelled strip, the class, the method and the quality basket with its bars. Built behind the review gate; its md5 opens a round.",
        "knobs": [
            K("title", "str", "", "the page's title"),
            K("intro", "str", "", "one paragraph under the title: what the round is"),
            K("footer", "str", "", "one line at the end; an override is printed here"),
            K(
                "variants",
                "list",
                [],
                "the full renders the page lists, in this order; empty lists every full render in name order",
            ),
        ],
    },
    {
        "name": "grades",
        "title": "grades",
        "kind": "builtin",
        "optional": False,
        "terminal": None,
        "what": "Your grade for a round, saved with the page md5 it was given on: your words as you typed them, the best render or none, and per render acceptable, a note and three boxes (one picture, content transforms, nothing invented).",
        "knobs": [],
    },
]

FLOW: dict[str, Any] = {
    "title": "pair transition",
    "what": "Two photos, related or not, animated from one into the other by transitions.py: the relation first, then the renders, then the review.",
    "enabled": True,
    "stages": PAIR_STAGES,
    "candidates": {
        "full": ["{root}/{seq}"],
        "draft": ["{root}/drafts/{seq}"],
        "terminal": "report.json",
        "mp4": "transition.mp4",
        "record_knobs": ["preset"],
        "fields": ["class", "method", "sparse_inliers", "median_disp_px", "mean_certainty", "n_frames", "quality"],
    },
}

RESERVED_NAMES = frozenset(
    {"relation", "verdict", "drafts", "raw", "stages", "plans", "requests", "answers", "rounds", "picks", "cache"}
    | {"owner_frames"}
)
"""The job folder's own folders: a pair of one of these names would put its full renders inside a folder another
stage deletes or reads (a relation rerun replaces relation/); the creator refuses it, and so does the render."""
