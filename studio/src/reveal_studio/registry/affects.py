"""What a setting acts on, per flow (the editor's design note of 2026-12-27, section 7).

The page reads a row when a setting has the focus: it marks the items on the timeline and the place on the picture, and
it knows where the change will show. A row holds three fields and no sentence:
- `items`: the kinds of timeline item the setting acts on (ITEM_KINDS). Empty for a setting of the whole clip, and for
  one that no item stands for (the sky of a director plan).
- `region`: `frame` for the whole picture; a list of keys beside the setting that the page can draw: one box or point
  key, or two number keys that are a point's x and y; None when the setting has no place on the picture.
- `shows`: where the change shows. `picture`: in the frames. `timeline`: in a length or a place in time. `measure`: in
  the step series, which draws the pace inside an item. None when nothing shows (a name, a title).

The rows follow the "what it changes on screen" columns of the knob catalogues of 2026-12-27 (e_recipes_loops.md D,
e_recipes_pairs.md D) and, for a key the catalogues leave out, its own hint. A row stands here once per group or per
key prefix with the exceptions under it; `affects_view` spreads them over the settings, in the keys of
registry/ranges.py.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Literal, TypedDict

from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.schema import PLAN_SCHEMA

ITEM_KINDS = ("hold", "leg", "chain", "transition", "beat", "clip", "effect", "camera")
"""The kinds of item views/timeline.py puts on the clips and the effects tracks (a pair's photos, a sequence's plain
cuts and the marks have no setting of their own)."""
Region = Literal["frame"] | list[str] | None
Shows = Literal["picture", "timeline", "measure"] | None


class Affect(TypedDict):
    items: list[str]
    region: Region
    shows: Shows


def _a(items: str, region: str, shows: Shows) -> Affect:
    """A row from its short form: the kinds and the keys as words; an empty word list is none."""
    keys = region.split()
    return {"items": items.split(), "region": "frame" if keys == ["frame"] else keys or None, "shows": shows}


NOTHING = _a("", "", None)
LEGS = "leg chain"

LOOP_GROUPS: dict[str, Affect] = {
    "plan": NOTHING,
    "matte": _a(LEGS, "frame", "picture"),
    "hold": _a("hold", "frame", "picture"),
    "transition": _a(LEGS, "frame", "picture"),
    "chain": _a("chain", "", "measure"),
    "rife": _a("leg", "frame", "picture"),
    "rife.local": _a("leg", "box", "picture"),
    "morph": _a("leg", "frame", "picture"),
    "teleport": _a("leg", "out_box", "picture"),
    "rewind": _a("leg", "", "timeline"),
    "snap": _a("leg", "frame", "picture"),
    "slide": _a("leg", "box_a", "picture"),
    "rise": _a("leg", "ghoul_box", "picture"),
    "slices": _a(LEGS, "frame", "picture"),
    "sheets": _a("leg", "frame", "picture"),
    "sheets.sheet": _a("leg", "frame", "picture"),
    "sheets.object": _a("leg", "box", "picture"),
    "repaint": _a(LEGS, "frame", "picture"),
    "effect": _a("effect", "frame", "picture"),
    "effect.breath": _a("effect", "frame", "picture"),
    "effect.parallax": _a("effect", "frame", "picture"),
    "effect.glow": _a("effect", "box", "picture"),
}
"""The row of a schema group's settings, but for the ones LOOP_KEYS names."""
LOOP_KEYS: dict[tuple[str, str], Affect] = {
    ("plan", "crf"): _a("", "frame", "picture"),
    ("plan", "crop"): _a("", "frame", "picture"),
    ("plan", "matte"): _a(LEGS, "frame", "picture"),
    ("hold", "hold"): _a("hold", "", "timeline"),
    ("transition", "n"): _a(LEGS, "", "timeline"),
    ("transition", "ease"): _a(LEGS, "", "measure"),
    ("transition", "curve"): _a(LEGS, "", "measure"),
    ("chain", "through"): _a("chain", "frame", "picture"),
    ("rife", "margin"): _a("leg", "", "measure"),
    ("rife", "rife_scales"): _a("chain", "frame", "picture"),
    ("rife", "leg_anchors"): _a("chain", "frame", "picture"),
    ("rife.local", "ease"): _a("leg", "box", "measure"),
    ("teleport", "in_box"): _a("leg", "in_box", "picture"),
    ("teleport", "span"): _a("leg", "out_box", "measure"),
    ("slide", "box_b"): _a("leg", "box_b", "picture"),
    ("slide", "matte_b"): _a("leg", "box_b", "picture"),
    ("slide", "window"): _a("leg", "box_a", "measure"),
    ("slide", "window_out"): _a("leg", "box_a", "measure"),
    ("slide", "window_in"): _a("leg", "box_b", "measure"),
    ("slide", "slide_ease"): _a("leg", "box_a", "measure"),
    ("slide", "donor_box_b"): _a("leg", "donor_box_b", "picture"),
    ("rise", "man_box"): _a("leg", "man_box", "picture"),
    ("rise", "matte_man"): _a("leg", "man_box", "picture"),
    ("rise", "man_box_other"): _a("leg", "man_box_other", "picture"),
    ("rise", "window"): _a("leg", "ghoul_box", "measure"),
    ("rise", "rise_ease"): _a("leg", "ghoul_box", "measure"),
    # a slices leg takes its length from its schedule, and its `n` is ignored
    ("slices", "ramp"): _a(LEGS, "", "measure"),
    ("slices", "stagger"): _a(LEGS, "", "timeline"),
    ("slices", "dur"): _a(LEGS, "", "timeline"),
    ("slices", "period"): _a(LEGS, "", "timeline"),
    ("sheets", "ease"): _a("leg", "", "measure"),
    ("sheets.sheet", "name"): NOTHING,
    ("sheets.sheet", "lag"): _a("leg", "", "measure"),
    ("sheets.sheet", "dur"): _a("leg", "", "measure"),
    ("sheets.object", "name"): NOTHING,
    ("sheets.object", "lead"): _a("leg", "box", "measure"),
    ("sheets.object", "linger"): _a("leg", "box", "measure"),
    ("repaint", "overlap"): _a(LEGS, "", "measure"),
    ("effect.breath", "cx"): _a("effect", "cx cy", "picture"),
    ("effect.breath", "cy"): _a("effect", "cx cy", "picture"),
    ("effect.breath", "ref_at"): _a("effect", "ref_at", "picture"),
    ("effect.parallax", "ref_at"): _a("effect", "ref_at", "picture"),
}
"""The settings whose row differs from their group's."""
LOOP_KNOBS: dict[str, Affect] = {
    "render.plan": _a("hold leg chain effect", "frame", "picture"),
    "render.name": NOTHING,
    "render.draft": _a("", "frame", "picture"),
    "render.fps": _a("hold leg chain", "", "timeline"),
}

PAIR_KNOBS: dict[str, Affect] = {
    "render.name": NOTHING,
    "render.draft": _a("", "frame", "picture"),
    "render.max_long": _a("", "frame", "picture"),
    "render.seconds": _a("transition", "", "timeline"),
    "render.fps": _a("transition", "", "timeline"),
    **{
        f"render.{k}": _a("transition", "frame", "picture")
        for k in ("preset", "color", "warp", "canvas", "anchors", "anchor_falloff", "force_class", "camera", "zoom")
    },
}

DIRECTOR_KNOBS: dict[str, Affect] = {
    "render.plan": _a("beat effect", "frame", "picture"),
    "render.concept": _a("beat effect", "frame", "picture"),
    "render.name": NOTHING,
    "render.draft": _a("", "frame", "picture"),
    "render.max_long": _a("", "frame", "picture"),
    "render.seconds": _a("beat effect", "", "timeline"),
    "render.fps": _a("beat effect", "", "timeline"),
}
SET_PREFIXES: tuple[tuple[str, Affect], ...] = (
    ("<name>.window", _a("beat", "", "timeline")),
    ("<name>.mix_window", _a("beat", "", "measure")),
    ("<name>.times", _a("beat", "", "measure")),
    ("<name>.arc_floor", _a("beat", "", "measure")),
    ("<name>.arrive", _a("beat", "", "measure")),
    ("<name>.", _a("beat", "frame", "picture")),
    ("motion", _a("beat", "", "measure")),
    ("guard", _a("beat", "frame", "picture")),
    ("plate", _a("beat", "frame", "picture")),
    ("end_window", _a("effect", "", "timeline")),
    ("end_scale", _a("camera", "frame", "picture")),
    ("parallax", _a("camera", "frame", "picture")),
    ("end_", _a("effect", "frame", "picture")),
    ("vacated_first", _a("effect", "frame", "picture")),
    ("", _a("", "frame", "picture")),
)
"""The first prefix of a `--set` key that fits gives its row; the empty one takes the rest: the container, the depth
move, B's front and the sky, which stand for no bar on the timeline."""

ALIGN_KNOBS: dict[str, Affect] = {
    **{
        f"align.{k}": _a("clip", "frame", "picture")
        for k in ("mode", "dx", "dy", "rot", "scale", "kh", "kv", "exposure")
    },
    "render.name": NOTHING,
    "render.seconds": _a("clip", "", "timeline"),
    **{f"render.{k}": _a("clip", "frame", "picture") for k in ("mode", "style", "aspect", "frame")},
    "finish.name": NOTHING,
    "finish.field": _a("clip", "frame", "picture"),
    "finish.win45": _a("clip", "win45", "picture"),
}


SEQUENCE_KEYS: dict[str, Affect] = {
    "items[*].hold_s": _a("hold", "", "timeline"),
    "items[*].in": _a("clip", "", "timeline"),
    "items[*].out": _a("clip", "", "timeline"),
    "joints.*": _a("transition", "", "timeline"),
    "render.name": NOTHING,
    "render.draft": _a("", "frame", "picture"),
    "render.plan": _a("hold clip transition", "frame", "picture"),
    "render.crf": _a("", "frame", "picture"),
}


def set_affect(set_key: str) -> Affect:
    """The row of a `--set` key in the table's own spelling (`<name>.fade`, `sky.key_band`, `end_band`)."""
    return next(row for prefix, row in SET_PREFIXES if set_key.startswith(prefix))


def _loop() -> dict[str, Affect]:
    plan = {e["path"]: LOOP_KEYS.get((e["group"], e["key"]), LOOP_GROUPS[e["group"]]) for e in PLAN_SCHEMA}
    return plan | LOOP_KNOBS


def _director() -> dict[str, Affect]:
    return DIRECTOR_KNOBS | {r["hint"]: set_affect(r["set_key"]) for r in SET_KEYS if not r["readonly"]}


AFFECTS: dict[str, dict[str, Affect]] = {
    "loop": _loop(),
    "pair": PAIR_KNOBS,
    "director": _director(),
    "align": ALIGN_KNOBS,
    "sequence": SEQUENCE_KEYS,
}


def affects_view(flow: str) -> dict[str, Affect]:
    """The flow's rows by key."""
    return AFFECTS.get(flow, {})


# ------------------------------------------------------------------ when a setting cannot act

STILL_PRESETS = ("dissolve", "iris", "wipe", "luma")
"""The presets of transitions.py that move no pixel: its `iter_frames` reads no flow for them."""
IDLE = {
    "still": "The preset {preset} moves nothing in the picture, so this setting does not show in it.",
    "one_scene": "The two photos show one scene. This setting moves the camera between two different scenes only.",
    "no_points": "No matched points are set, so this setting has nothing to work on.",
}
"""Why a setting shows nothing in the present clip (tests/test_prose.py reads the sentences). Each condition was seen in
transitions.py and measured on a real pair: the clips came out byte for byte the same."""
MOVES = ("warp", "anchors", "anchor_falloff", "force_class", "camera", "zoom")


def idle(flow: str, knobs: Mapping[str, Any], pair_class: str | None) -> dict[str, str]:
    """The settings that change nothing in the clip that these render settings make, each with the reason. `pair_class`
    is the relation's class, "A" for one scene; None while it is not read. A setting no condition names may act."""
    if flow != "pair":
        return {}
    preset = str(knobs.get("preset"))
    if preset in STILL_PRESETS:
        return {f"render.{k}": IDLE["still"].format(preset=preset) for k in MOVES}
    out: dict[str, str] = {}
    if (knobs.get("force_class") or pair_class) == "A":
        out |= {f"render.{k}": IDLE["one_scene"] for k in ("camera", "zoom")}
    if not knobs.get("anchors"):
        out["render.anchor_falloff"] = IDLE["no_points"]
    return out


def affects_now(flow: str, knobs: Mapping[str, Any], pair_class: str | None = None) -> dict[str, dict[str, Any]]:
    """The rows as the timeline route serves them: each with `acts`, {ok, why}, for the job's effective state."""
    off = idle(flow, knobs, pair_class)
    return {k: {**row, "acts": {"ok": k not in off, "why": off.get(k)}} for k, row in affects_view(flow).items()}
