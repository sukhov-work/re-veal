"""Where a setting's slider starts and ends, per flow (the editor's design note of 2026-12-27, section 7).

The table stands beside the plan schema and the knob tables, so their pinned digests do not move: 80 of the loop plan's
81 number entries state no range, because neither SCHEMA.md nor a script's --help states one. A row is no rule. The
field beside the slider takes any value, and nothing is refused for standing outside a row.

A row: the setting's key, min, max, step, the source of the two ends, and `by_mode` for the align fine-tune, whose
limits are wider in the loose mode.
- The key is a loop plan's schema path (`timeline[*].n`), a stage's knob (`render.seconds`) or a director `--set` row's
  hint (`set.tr.window`): the page holds all three already.
- The ends come from the knob catalogues of 2026-12-27, their section D unless the source says otherwise: the range a
  script states, or the span of the values in accepted clips, widened to hold the default. A number that no catalogue
  gives has no row, so its field stays a field.
- Where the registry states a range (a knob's `range`, a schema entry's, a `--set` row's) the row repeats it, and
  tests/test_ranges.py compares the two.
- `step` is a choice of this table, fine enough to land on every accepted value.
- A list setting (a window's two ends) takes the row for each of its numbers.
"""

from __future__ import annotations

from typing import NotRequired, TypedDict


class Range(TypedDict):
    key: str
    min: float
    max: float
    step: float
    source: str
    by_mode: NotRequired[dict[str, list[float]]]


LOOPS, PAIRS = "e_recipes_loops.md D", "e_recipes_pairs.md D"
"""The two catalogues (benchmarks/runs/2026-12-27/studio/agents/, copied to the research folder of that date)."""
REVEAL = "reveal.py align --help"


def _r(key: str, low: float, high: float, step: float, source: str, loose: list[float] | None = None) -> Range:
    row: Range = {"key": key, "min": low, "max": high, "step": step, "source": source}
    if loose is not None:
        row["by_mode"] = {"loose": loose}
    return row


LOOP_RANGES: list[Range] = [
    # holds and pace
    _r("timeline[*].hold", 1, 30, 1, f"{LOOPS}: 1 to 18 in accepted plans, 30 on the seasons"),
    _r("timeline[*].n", 0, 135, 1, f"{LOOPS}: default 0; 1 to 15 a leg, 36 to 110 a chain, 135 a wipe"),
    # a chain
    _r("timeline[*].soft", 0, 1, 0.05, f"{LOOPS}: 0 to 1"),
    _r("timeline[*].knot_margin", 0, 0.5, 0.01, f"{LOOPS}: the same as a leg's margin, 0 to 0.5"),
    # rife
    _r("timeline[method=rife].margin", 0, 0.5, 0.01, f"{LOOPS}: 0 to 0.5"),
    # the change matte
    _r("matte.thr", 6, 14, 0.5, f"{LOOPS}: default 14, 6 on the snowman"),
    _r("matte.grow", 0.015, 0.03, 0.001, f"{LOOPS}: default 0.015, 0.03 on the snowman"),
    _r("matte.feather", 0.01, 0.02, 0.001, f"{LOOPS}: default 0.01, 0.02 on the snowman"),
    # the other methods
    _r("timeline[method=snap].blur_frac", 0.015, 0.022, 0.001, f"{LOOPS}: default 0.015, accepted 0.022"),
    _r("timeline[method=repaint].overlap", 0, 0.35, 0.05, f"{LOOPS}: default 0.35; 0 stops at each photo"),
    _r("timeline[method=slices].shadow", 0, 1, 0.05, "SCHEMA.md: 0 to 1"),
    # the wipe
    _r("timeline[method=sheets].sheets[*].carry", 0, 1, 0.05, f"{LOOPS}: default 1.0, accepted 0"),
    _r("timeline[method=sheets].edge_depth", 0, 120, 5, f"{LOOPS}: default 0, accepted 120 on a 3,522 px canvas"),
    _r("timeline[method=sheets].overlap_alpha", 0.5, 1, 0.05, f"{LOOPS}: default 1.0, accepted 0.5"),
    _r("timeline[method=sheets].shadow", 0, 0.25, 0.05, f"{LOOPS}: default 0, accepted 0.25"),
    _r("timeline[method=sheets].objects[*].lead", 4, 8, 1, f"{LOOPS}: default 6, accepted 4; 8 leaves a smudge"),
    _r("timeline[method=sheets].objects[*].linger", 10, 14, 1, f"{LOOPS}: default 10, accepted 14"),
    # the whole clip
    _r("crop", 0.75, 1, 0.01, f"{LOOPS}: default 1.0, accepted 0.75 and 0.99"),
    _r("effects[kind=breath].z", 0.015, 0.08, 0.001, f"{LOOPS}: 0.015 to 0.02, 0.08 on the snowman"),
    _r("effects[kind=breath].cx", 0, 1, 0.005, "e_recipes_loops.md G: canvas fractions"),
    _r("effects[kind=breath].cy", 0, 1, 0.005, "e_recipes_loops.md G: canvas fractions"),
    _r("effects[kind=breath].ref", 0, 1, 0.05, "e_recipes_loops.md G: depth, 0 far to 1 near"),
    _r("effects[kind=parallax].amp", 0.004, 0.014, 0.001, f"{LOOPS}: 0.004 on the fir, 0.014 on the angel"),
    _r("effects[kind=parallax].ref", 0, 1, 0.05, "e_recipes_loops.md G: depth, 0 far to 1 near"),
    # before the plan
    _r("registration.long", 1920, 3600, 40, f"{LOOPS}: 1920; 3600 where a crop follows"),
    _r("registration.min_inliers", 25, 40, 1, f"{LOOPS}: default 40, 25 tried on the angel"),
    _r("registration.bg_depth", 0, 0.15, 0.01, f"{LOOPS}: off by default, 0.15 tried on the angel"),
]

PAIR_RANGES: list[Range] = [
    _r("render.seconds", 0.1, 10, 0.1, f"{PAIRS}.1: 0.1 to 10"),
    _r("render.color", 0, 1, 0.05, f"{PAIRS}.1: 0 to 1"),
    _r("render.warp", 0, 1, 0.05, f"{PAIRS}.1: 0 to 1"),
    _r("render.anchor_falloff", 0, 0.5, 0.05, f"{PAIRS}.1: 0 to 0.5"),
    _r("render.zoom", 0.02, 0.5, 0.01, f"{PAIRS}.1: 0.02 to 0.5"),
]

DIRECTOR_RANGES: list[Range] = [
    # when a beat runs: shares of the clip
    _r("set.tr.window", 0, 1, 0.01, f"{PAIRS}.3: accepted beats run from 0 to 1"),
    _r("set.end_window", 0, 1, 0.01, f"{PAIRS}.3: a share of the clip, accepted 0.86 to 1 and 0.92 to 1"),
    _r("set.sky.key_window", 0, 1, 0.01, f"{PAIRS}.3: a share of the clip, accepted 0.2 to 0.9"),
    _r("set.sky.star_window", 0, 1, 0.01, f"{PAIRS}.3: a share of the clip, picked 0.08 to 0.7"),
    _r("set.tr.mix_window", 0, 1, 0.01, f"{PAIRS}.3: a share of the beat, picked 0.65 to 0.98"),
    # the container and what stands before it
    _r("set.end_scale", 0.4, 0.85, 0.05, f"{PAIRS}.3: accepted 0.85 sun to sun, 0.4 sun to galaxy"),
    _r("set.cont_feather", 1, 40, 1, f"{PAIRS}.3: default 1, accepted 14; 24 and 40 tried"),
    _r("set.reflect", 0.18, 0.35, 0.01, f"{PAIRS}.3: accepted 0.18; 0.35 in a clip he refused"),
    _r("set.front_margin", 0.05, 0.3, 0.01, f"{PAIRS}.3: default 0.05, accepted 0.3"),
    # depth
    _r("set.parallax_gain", 0, 1, 0.05, "the --set table: 0 to 1"),
    _r("set.parallax_gain_A", 0.3, 0.8, 0.05, f"{PAIRS}.3: accepted 0.8 on the pane, 0.3 on the sun"),
    _r("set.parallax_push", 1.5, 2.5, 0.1, f"{PAIRS}.3: default 2.5, accepted 1.5"),
    # the end effect and the sky
    _r("set.end_band", 0.16, 0.4, 0.02, f"{PAIRS}.3: default 0.16, accepted 0.4"),
    _r("set.sky.key_band", 0.1, 0.35, 0.01, f"{PAIRS}.3: default 0.1, accepted 0.35"),
    _r("set.sky.radial_width", 0.35, 0.6, 0.05, f"{PAIRS}.3: accepted 0.35, 0.6 without a grade"),
    # one beat's own
    _r("set.tr.blob_frac", 0.6, 0.9, 0.05, f"{PAIRS}.3: default 0.6, accepted 0.9"),
    _r("set.tr.blob_L", 110, 220, 10, f"{PAIRS}.3: default 110, accepted 220"),
    _r("set.tr.limb_flatten", 0.4, 0.55, 0.05, f"{PAIRS}.3: default 0.55, picked 0.4"),
    _r("set.tr.stretch", 1, 2.6, 0.1, f"{PAIRS}.3: default 1, picked 2.6"),
    _r("set.tr.ot_weight", 0, 1, 0.05, "the --set table: 0 to 1"),
]

ALIGN_RANGES: list[Range] = [
    # the steps are the ones of the fine-tune sliders the page has since 2026-12-26 (web/js/align.js, AL_TUNE)
    _r("align.dx", -0.05, 0.05, 0.001, f"{REVEAL}: -0.05 to 0.05, loose -0.15 to 0.15", [-0.15, 0.15]),
    _r("align.dy", -0.05, 0.05, 0.001, f"{REVEAL}: -0.05 to 0.05, loose -0.15 to 0.15", [-0.15, 0.15]),
    _r("align.rot", -3, 3, 0.05, f"{REVEAL}: -3 to 3, loose -15 to 15", [-15.0, 15.0]),
    _r("align.scale", 0.94, 1.06, 0.001, f"{REVEAL}: 0.94 to 1.06, loose 0.7 to 1.3", [0.7, 1.3]),
    _r("align.kh", -1, 1, 0.01, f"{REVEAL}: -1 to 1"),
    _r("align.kv", -1, 1, 0.01, f"{REVEAL}: -1 to 1"),
    _r("align.exposure", 0, 100, 1, f"{REVEAL}: 0 to 100"),
    _r("render.seconds", 2.5, 12, 0.1, f"{REVEAL}: 2.5 to 12"),
    _r("finish.field", 0, 200, 10, "e_recipes_pairs.md E row 54: 0 is the fit alone, 200 accepted on two walls"),
]

SEQUENCE_RANGES: list[Range] = [
    # keys of the sequence's plan (registry/sequence.py PLAN_KEYS); where a trim ends is the clip's to say
    _r("items[*].hold_s", 0.1, 10, 0.1, "a choice of this table: no hold of a photo in a sequence was graded yet"),
    _r("joints.*", 0.1, 10, 0.1, f"{PAIRS}.1: 0.1 to 10, a transition's seconds"),
    _r("render.crf", 0, 40, 1, "registry/sequence.py: 0 to 40"),
]

KNOB_BOUNDS: dict[str, tuple[float, float]] = {
    "fps": (1, 120),
    "seconds": (0.01, 60),
    "draft": (160, 8000),
    "max_long": (16, 8000),
    "long": (160, 8000),
    "min_inliers": (4, 100000),
    "bg_depth": (0, 1),
    "strip": (8, 5000),
}
"""What a knob has to stay inside for its script to run, by the knob's key, where the registry states no range: ffmpeg
takes no rate of 0, no picture has 0 px, a homography rests on 4 points. A rule that names its own reason stays where
it is (a directed clip's 3 frames, the export's field). A value outside is refused before the run (the
Fable review of 2026-12-27, F4), unlike one outside a slider's row. A stated range is the narrower rule and wins."""
ZERO_IS_FULL = ("draft", "max_long")
"""The sizes for which 0 means "no limit"."""
PLAN_BOUNDS: dict[str, tuple[float, float]] = {
    "crf": (0, 51),
    "gif_long": (160, 4000),
    "crop": (0.1, 1),
    "timeline[*].n": (0, 600),
    "timeline[*].hold": (0, 600),
    "timeline[method=rewind].stride": (1, 600),
    "timeline[method=slices].bands": (1, 1000),
    "timeline[method=slices].families": (1, 16),
    "timeline[method=slices].samples": (1, 256),
    "timeline[method=slices].samples_max": (1, 256),
    "timeline[method=sheets].samples_max": (1, 256),
}
"""The same for the numbers of a loop plan, by their schema path."""


def out_of_bounds(key: str, v: float, bound: tuple[float, float] | None) -> str | None:
    """The sentence for a number its script cannot run with, else None."""
    if bound is None or bound[0] <= v <= bound[1] or (v == 0 and key in ZERO_IS_FULL):
        return None
    zero = "0 or " if key in ZERO_IS_FULL else ""
    return f"{key} is {zero}{bound[0]:g} to {bound[1]:g}, not {v:g}"


RANGES: dict[str, list[Range]] = {
    "loop": LOOP_RANGES,
    "pair": PAIR_RANGES,
    "director": DIRECTOR_RANGES,
    "align": ALIGN_RANGES,
    "sequence": SEQUENCE_RANGES,
}


def ranges_view(flow: str) -> dict[str, Range]:
    """The flow's rows by key, as the timeline route serves them."""
    return {r["key"]: r for r in RANGES.get(flow, [])}
