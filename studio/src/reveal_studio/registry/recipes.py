"""The recipes: the 16 techniques that worked, each with the signals that call for it, its start values and his words
(design note of 2026-12-27, section 6).

The rows are section F of `e_recipes_pairs.md` (eight for two photos) and of `e_recipes_loops.md` (eight for several
stills), reports of 2026-12-27; a `source` names the report, its section and the row. The reports lie in
`.claude/claude-docs/research/2026-12-27/agents/`.

A recipe answers one kind of change (`kind`), and no number on disk names the kind for most of them. So a trigger says
how it knows, in four levels, the surest first:
  named      his mark, his press or the director's answer names the kind of change
  measured   the numbers decide it alone
  default    the numbers allow it, and it is the first cut of its flow while nobody has named the kind
  open       the numbers allow it, and its question (`asks`) has no answer yet

Call, in this order:
  choose(flow, signals)          the recipes that fit (named, measured, default), the best first; [] when none does
  open_recipes(flow, signals)    the recipes that a yes to their question would make fit
  no_fit(flow, signals)          the sentence for an empty `choose`
  start_of(recipe, signals, state)   its changes with the present value under `from`, its plan, and what is missing

A yes to a question is `signals | {"kind": <the recipe's kind>}`.
"""

from __future__ import annotations

import copy
import math
import re
from collections.abc import Callable
from typing import Any, Literal, TypedDict

from reveal_studio.fs import Json
from reveal_studio.registry.concepts import concept_in, own_value
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.marks import BECOMES, ONLY_THIS, STILL, SUBJECT
from reveal_studio.registry.signals import FULL_READ, Signals, full_read, number, signals_for

__all__ = [
    "BY_ID",
    "RECIPES",
    "Choice",
    "Recipe",
    "Signals",
    "choose",
    "no_fit",
    "open_recipes",
    "signals_for",
    "start_of",
]

Level = Literal["named", "measured", "default", "open"]
LEVELS: tuple[Level, ...] = ("named", "measured", "default", "open")
STATUSES = ("ACCEPTED", "PICK", "LIKED", "UNGRADED")
"""ACCEPTED: he ticked it acceptable or said so. PICK: his closest clip, not acceptable. LIKED: a praised effect, no
accepted clip. UNGRADED: measured, or read by a skeptic only (the reports' words)."""
NEEDS = ("marks", "a generated still", "an outline")


class Fit(TypedDict):
    level: Level
    clauses: list[str]
    caution: str | None


Trigger = Callable[[Signals], Fit | None]
Skeleton = Callable[[int, Signals], Json]


class Recipe(TypedDict):
    """One technique. `start` is a list of changes, or for a loop a function of the count of stills (and of the signals
    that hold his marks) that writes the plan. `prepare` holds the changes of an earlier stage the start relies on."""

    id: str
    title: str
    flow: str
    kind: str
    when: str
    trigger: Trigger
    start: list[Json] | Skeleton
    prepare: list[Json]
    show_first: list[str]
    evidence: str
    status: str
    provisional: list[str]
    needs: list[str]
    asks: str | None
    gap: str | None
    source: str


class Choice(TypedDict):
    """A recipe that fits, as JSON. `why` holds what is known: the numbers, and what he marked or drew. `measured` holds
    the clauses with a number alone. What nobody measured stands in no clause: it is the recipe's question, `asks`
    (the main thread's ruling 7 of 2026-12-27)."""

    recipe: str
    title: str
    flow: str
    status: str
    level: Level
    why: str
    measured: list[str]
    caution: str | None
    asks: str | None
    missing: list[str]


# ------------------------------------------------------------------ the kinds of change

PAIR_KINDS = ("repainted_whole", "moved", "repainted", "one_scene", "pane", "light", "far_light", "subject")
LOOP_KINDS = (
    *("small_move", "big_move", "one_motion", "appears", "changes_place", "holds_still", "other_season"),
    "one_subject",
)

CERTAIN = 0.3
"""Below this certainty two photos of class A are partly the same scene (e_recipes_pairs.md C step 4)."""
LIKE_SIZE = 0.6
"""Two lights whose radii differ by less than this ratio are of like size (e_recipes_pairs.md F rows 6 and 7)."""
OTHER_LIGHT = 0.8
"""Above this share of changed picture a lined-up view shows another season or light (e_recipes_loops.md F row 7)."""
PLANE_POINTS = 30
"""transitions.py's bar for class A: matched points over one sane homography (transitions.py:834, TCFG min_inliers)."""
MIN_POINTS = 40
ECC_FLOOR = 0.45
"""loop_seq.py's two bars for a still that lines up: matched points, and the correlation of the fallback."""

THINGS = {
    "pane": "window windows pane glass screen mirror door doorway opening frame picture painting poster monitor tv",
    "light": "sun moon light lamp lantern bulb star galaxy core glow fire",
    "subject": "person people man men woman women boy girl kid kids child children guy guys crowd group face friend friends",
}
"""The words of a mark's label that name what the marked thing is. A label with none of them names nothing."""


def thing_of(mark: Json) -> str | None:
    words = set(re.findall(r"[a-z]+", str(mark.get("label") or "").lower()))
    return next((kind for kind, names in THINGS.items() if words & set(names.split())), None)


def partners(s: Signals, a: int = 0, b: int = 1) -> list[tuple[Json, Json]]:
    """The marks on photo `a` that become a mark on photo `b`, each with its partner: the mark of the same colour. The
    marks builder links the two for two photos and leaves a loop's to be matched leg by leg."""
    rows = [m for m in s.get("marks") or [] if m.get("meaning") == BECOMES]
    there = [m for m in rows if m.get("on") == b]
    out = []
    for m in rows:
        if m.get("on") != a:
            continue
        linked = [x for x in there if x.get("id") == m.get("partner")] if m.get("partner") else []
        same = [x for x in there if m.get("colour") and x.get("colour") == m["colour"]]
        out += [(m, x) for x in (linked or same)[:1]]
    return out


def light_ratio(a: Json, b: Json) -> float | None:
    """The radius of the light on B over the one on A, both at the size the clip shows them: A is scaled to cover B's
    frame (e_recipes_pairs.md G.1)."""
    if not all(m.get("share") and m.get("size") for m in (a, b)):
        return None
    (wa, ha), (wb, hb) = a["size"], b["size"]
    scale = max(wb / wa, hb / ha)
    return round(float(math.sqrt(b["share"] * wb * hb) / (scale * math.sqrt(a["share"] * wa * ha))), 3)


def _pair_kind(a: Json, b: Json) -> str | None:
    """What the two marks of one pair name. A mark on most of photo A that becomes a smaller region of photo B is a
    picture that ends inside a frame, with or without a label."""
    things = (thing_of(a), thing_of(b))
    if things == ("light", "light"):
        ratio = light_ratio(a, b)
        return "far_light" if ratio is not None and ratio < LIKE_SIZE else "light"
    if things[1] == "pane" or ((a.get("share") or 0) > 0.5 and (b.get("share") or 1) < a["share"]):
        return "pane"
    return "subject" if things == ("subject", "subject") else None


def _apart(a: Json, b: Json) -> bool:
    """Whether two boxes, as fractions of their photos, share no part: the thing stands somewhere else."""
    p, q = a.get("box"), b.get("box")
    if not p or not q:
        return False
    return bool(p[2] <= q[0] or q[2] <= p[0] or p[3] <= q[1] or q[3] <= p[1])


def named(s: Signals, flow: str) -> list[str]:
    """The kinds of change that somebody named: the caller's `kind`, then the marks."""
    out = [str(s["kind"])] if s.get("kind") else []
    meanings = {m.get("meaning") for m in s.get("marks") or []}
    pairs = partners(s)
    if flow == "loop":
        out += ["changes_place"] if any(thing_of(a) == "subject" and _apart(a, b) for a, b in pairs) else []
        out += ["holds_still"] if STILL in meanings else []
        return out
    out += ["repainted_whole"] if s.get("outline") or SUBJECT in meanings else []
    out += ["repainted"] if ONLY_THIS in meanings else []
    return out + [k for k in (_pair_kind(a, b) for a, b in pairs) if k]


# ------------------------------------------------------------------ the triggers: two photos


def _fit(level: Level, clauses: list[str], caution: str | None = None) -> Fit:
    return {"level": level, "clauses": [c for c in clauses if c], "caution": caution}


def _count(n: Any, one: str) -> str:
    return f"{n} {one}" if n == 1 else f"{n} {one}s"


def _related(s: Signals) -> bool:
    return s.get("pair_class") == "A"


def _unrelated(s: Signals) -> bool:
    """Class B, read at a size where class B can be trusted."""
    return s.get("pair_class") == "B" and full_read(s)


def _geometry(s: Signals) -> str:
    """The numbers of the relation as one clause."""
    points = _count(s.get("matched_points", 0), "matched point")
    if _related(s):
        return f"{points} over one plane, certainty {s.get('certainty', 0):.2f}"
    if s.get("pair_class") != "B":
        return ""  # the relation is not read yet, so there is no number to give
    if s.get("matched_points", 0) >= PLANE_POINTS:  # a homography that fails transitions.py's sanity test
        return f"{points}, on a plane that would bend the photo out of shape"
    return f"{points}, and {PLANE_POINTS} over one plane are needed"


def _asked(s: Signals, kind: str, allowed: bool, clauses: list[str]) -> Fit | None:
    """The fit of a recipe that only its kind of change can call for."""
    if kind in named(s, "pair"):
        return _fit("named", clauses)
    return _fit("open", clauses) if allowed else None


def t_aligned_wipe(s: Signals) -> Fit | None:
    """An outline, or his word. Open where the flow finds no geometry and Reveal did not refuse: a painted subject
    leaves few points, or points on whatever stands round it."""
    reveal = s.get("reveal") or {}
    why = ["you drew the subject's outline" if s.get("outline") else "", _geometry(s)]
    if reveal.get("on_subject") is not None:
        why.append(f"{round(100 * reveal['on_subject'])} % of Reveal's points lie on the subject")
    elif reveal.get("points"):
        why.append(f"Reveal found {_count(reveal['points'], 'point')} ({reveal.get('method')})")
    return _asked(s, "repainted_whole", _unrelated(s) and reveal.get("state") != "refused", why)


def t_flow_morph(s: Signals) -> Fit | None:
    if not _related(s):
        return None
    if s.get("certainty", 1) < CERTAIN:
        dirty = "The photos agree in part only, so a sky or another part that differs can look dirty in the clip."
        return _fit("measured", [f"{_geometry(s)}: partly the same scene"], dirty)
    return _fit("measured", [f"{_geometry(s)}: the same spot"])


def t_repaint_in_place(s: Signals) -> Fit | None:
    changed = (s.get("reveal") or {}).get("changed_pct")
    part = f"{changed:.0f} % of the picture changed" if number(changed) else ""
    return _asked(s, "repainted", _related(s), [_geometry(s), part])


def t_hand_anchored(s: Signals) -> Fit | None:
    refused = (s.get("reveal") or {}).get("state") == "refused"
    return _asked(s, "one_scene", _unrelated(s) and not refused, [_geometry(s)])


def _marked(s: Signals, kind: str) -> list[str]:
    """The clauses of a recipe that two marks call for: what he marked, then the relation's numbers. Without the marks
    nothing says that the photos hold such a pair."""
    pair = next((p for p in partners(s) if _pair_kind(*p) == kind), None)
    if pair is None:
        return [_geometry(s)]
    a, b = pair
    names = f"your marks: {a.get('label') or 'most of photo A'} becomes {b.get('label') or 'a region of photo B'}"
    ratio = light_ratio(a, b) if kind in ("light", "far_light") else None
    size = f", at {ratio:.2f} of its size" if ratio is not None else ""
    if kind == "pane" and b.get("share"):
        size = f", {round(100 * b['share'])} % of photo B"
    return [f"{names}{size}", _geometry(s)]


def t_through_the_window(s: Signals) -> Fit | None:
    return _asked(s, "pane", _unrelated(s), _marked(s, "pane"))


def t_light_onto_light(s: Signals) -> Fit | None:
    return _asked(s, "light", _unrelated(s), _marked(s, "light"))


def t_light_into_far_light(s: Signals) -> Fit | None:
    return _asked(s, "far_light", _unrelated(s), _marked(s, "far_light"))


def t_subject_becomes_subject(s: Signals) -> Fit | None:
    return _asked(s, "subject", _unrelated(s), _marked(s, "subject"))


# ------------------------------------------------------------------ the triggers: several stills


def _lined(s: Signals) -> str:
    """How the stills lined up, with the weakest one's number."""
    lines = s.get("lines") or []
    points = [r["points"] for r in lines if r["how"] == "points" and number(r.get("points"))]
    pattern = [r["cc"] for r in lines if r["how"] == "pattern" and number(r.get("cc"))]
    said = [f"lined up on {min(points)} matched points or more"] if points else []
    said += [f"{'one ' if points else ''}lined up by brightness, correlation {min(pattern):.2f}"] if pattern else []
    said += [f"{len(s['cut'])} declared a cut"] if s.get("cut") else []
    lab = s.get("lab")
    said += [f"{round(100 * min(lab))} % of the picture or more differs"] if lab else []
    return ", ".join([_count(s.get("stills", 0), "still"), *said])


def _ready(s: Signals) -> bool:
    """The registration ran, and it lost no still."""
    return "lines" in s and not s.get("lost")


def _change(s: Signals, kind: str, allowed: bool, low: Level = "open") -> Fit | None:
    """The fit of a loop recipe: named, or at its own level when the stills allow it."""
    if not allowed or not _ready(s):
        return None
    if kind in named(s, "loop"):
        return _fit("named", [_lined(s)])
    return _fit(low, [_lined(s)])


def t_two_poses(s: Signals) -> Fit | None:
    return _change(s, "small_move", s.get("stills") == 2, "default")


def t_quick_gesture(s: Signals) -> Fit | None:
    return _change(s, "big_move", s.get("stills") in (2, 3))


def t_one_motion(s: Signals) -> Fit | None:
    fit = _change(s, "one_motion", s.get("stills", 0) >= 3, "default")
    if fit and s["stills"] > 6:
        fit["caution"] = "The accepted clips of this kind held 3 to 6 stills."
    return fit


def t_appears(s: Signals) -> Fit | None:
    return _change(s, "appears", s.get("stills", 0) >= 2)


def t_changes_place(s: Signals) -> Fit | None:
    return _change(s, "changes_place", s.get("stills") == 2)


def t_holds_still(s: Signals) -> Fit | None:
    return _change(s, "holds_still", s.get("stills") == 2)


def t_other_season(s: Signals) -> Fit | None:
    """The numbers call for it when every still lined up on matched points and most of the picture differs on every
    pair: the view is one, and its light or its season is not."""
    points = all(r["how"] == "points" and r.get("points", 0) >= MIN_POINTS for r in s.get("lines") or [])
    differs = bool(s.get("lab")) and min(s["lab"]) > OTHER_LIGHT
    fit = _change(s, "other_season", s.get("stills") in (2, 3), "measured" if points and differs else "open")
    if fit and fit["level"] == "measured":
        fit["caution"] = "The wipe suits a view in which nothing changes its place; the numbers do not say that."
    return fit


def t_one_subject(s: Signals) -> Fit | None:
    """Stills that no fit holds, or that lock on the skyline: the numbers show the first only."""
    if s.get("stills", 0) < 3 or "lines" not in s:
        return None
    lost = _count(len(s.get("lost") or []), "still")
    why = f"{_count(s['stills'], 'still')}, {lost} without a fit"
    if "one_subject" in named(s, "loop"):
        return _fit("named", [why])
    return _fit("open", [why]) if s.get("lost") else None


# ------------------------------------------------------------------ the starts: changes


def _knob(flow: str, stage: str, key: str, to: Any) -> Json:
    """A knob change from the registry's default, so a default that moves cannot leave a stale `from` here."""
    default = next(k["default"] for k in stage_def(flow, stage)["knobs"] if k["key"] == key)
    return {"target": "knob", "stage": stage, "key": key, "from": copy.deepcopy(default), "to": to}


def _set(key: str, to: Any) -> Json:
    """A `--set` change. `<morph_to>.window` stands for the beat of that kind, whose name start_of reads in the plan."""
    return {"target": "set", "stage": "render", "key": key, "from": None, "to": to}


def _pair(**knobs: Any) -> list[Json]:
    return [_knob("pair", "render", k, v) for k, v in knobs.items()]


MOTION = [_set("motion", "continuous"), _set("guard", True)]
LIGHTS = [
    *MOTION,
    _set("parallax_gain", 0.3),
    _set("parallax_gain_A", 0.3),
    _set("sky.key_window", [0.2, 0.9]),
    _set("sky.key_band", 0.35),
    _set("<colour>.window", [0.0, 0.6]),
    _set("<morph_to>.window", [0.1, 0.8]),
    _set("<recede>.end_shape", "b_blob"),
    _set("<recede>.blob_frac", 0.9),
    _set("<recede>.blob_L", 220),
    _set("<recede>.min_L", 220),
    _set("end_kind", "b_luma_reveal"),
    _set("end_window", [0.86, 1.0]),
    _set("end_band", 0.4),
]


# ------------------------------------------------------------------ the starts: loop plans


def _hold(key: int, n: int) -> Json:
    return {"key": key, "hold": n}


def _leg(to: int, n: int, ease: str = "sine", **more: Any) -> Json:
    return {"to": to, "n": n, "method": "rife", "ease": ease, **more}


def p_two_poses(_n: int, _s: Signals) -> Json:
    return {"timeline": [_hold(0, 9), _leg(1, 8), _hold(1, 9), _leg(0, 8)]}


def p_quick_gesture(n: int, _s: Signals) -> Json:
    if n < 3:
        return {"timeline": [_hold(0, 14), _leg(1, 3), _hold(1, 14), _leg(0, 3)]}
    there = [_leg(1, 3, "linear"), _hold(1, 1), _leg(2, 1, "linear")]
    back = [_leg(1, 1, "linear"), _hold(1, 1), _leg(0, 3, "linear")]
    return {"timeline": [_hold(0, 16), *there, _hold(2, 16), *back]}


def _chain(to: int, through: list[int], n: int, soft: float, **more: Any) -> Json:
    return _leg(to, n, "linear", through=through, soft=soft, knot_margin=0.04, **more)


def p_one_motion(n: int, _s: Signals) -> Json:
    return {"timeline": [_hold(0, 1), _chain(0, list(range(1, n)), 14 * n, 0.5)]}


def _snap(to: int) -> Json:
    return {"to": to, "n": 3, "method": "snap", "blur_frac": 0.022, "direction": "vertical"}


def p_appears(n: int, _s: Signals) -> Json:
    """Still 0 is the empty scene. With more than two stills the ones after the first are one motion, whose first leg
    takes a double share of the time."""
    if n < 3:
        return {"timeline": [_hold(0, 12), _snap(1), _hold(1, 12), _snap(0)]}
    legs = n - 2
    chain = _chain(n - 1, list(range(2, n - 1)), 12 * legs, 0.0, weights=[2.0] + [1.0] * (legs - 1))
    return {"timeline": [_hold(0, 12), _snap(1), _hold(1, 1), chain, _hold(n - 1, 12), _snap(0)]}


def canvas_box(s: Signals, mark: Json, still: int) -> list[float] | None:
    """A mark's box as fractions of the loop's canvas: the photo at the prep's size, through the still's own fit, then
    the crop. None without a registration."""
    maps, scaled, canvas, crop = s.get("maps") or [], s.get("scaled") or [], s.get("canvas"), s.get("crop")
    box = mark.get("box")
    if not box or not canvas or not crop or still >= min(len(maps), len(scaled)) or not scaled[still]:
        return None
    w, h = scaled[still]
    m = maps[still] or [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    out = []
    for x, y in (
        (box[0] * w, box[1] * h),
        (box[2] * w, box[1] * h),
        (box[0] * w, box[3] * h),
        (box[2] * w, box[3] * h),
    ):
        k = m[2][0] * x + m[2][1] * y + m[2][2]
        out.append(
            (
                ((m[0][0] * x + m[0][1] * y + m[0][2]) / k - crop[0]) / canvas[0],
                ((m[1][0] * x + m[1][1] * y + m[1][2]) / k - crop[1]) / canvas[1],
            )
        )
    xs, ys = [p[0] for p in out], [p[1] for p in out]
    return [round(min(1.0, max(0.0, v)), 4) for v in (min(xs), min(ys), max(xs), max(ys))]


def p_changes_place(_n: int, s: Signals) -> Json:
    """The two boxes come from his marks. Without them the plan lacks a required key, so it cannot be rendered."""
    pair = next((p for p in partners(s) if _apart(*p)), None)
    a, b = (canvas_box(s, m, i) or m["box"] for i, m in enumerate(pair)) if pair else (None, None)

    def slide(to: int, leaves: Any, lands: Any) -> Json:
        cut = {"kind": "grabcut", "erode": 0.0}
        step = {
            **{"to": to, "n": 13, "method": "slide", "ease": "linear", "mode": "dissolve"},
            **{"box_a": leaves, "box_b": lands, "donor_box_b": lands, "matte_a": cut, "matte_b": dict(cut)},
            **{"window_out": [0.0, 0.55], "window_in": [0.45, 1.0], "fill": "donor+vertical"},
        }
        return {k: v for k, v in step.items() if v is not None}

    return {"timeline": [_hold(0, 10), slide(1, a, b), _hold(1, 10), slide(0, b, a)]}


def p_holds_still(_n: int, s: Signals) -> Json:
    """The camera breathes about the thing that stays, and its plane is the one that does not sway."""
    mark = next((m for m in s.get("marks") or [] if m.get("meaning") == STILL and m.get("box")), None)
    box = mark and (canvas_box(s, mark, mark["on"]) or mark["box"])
    cx, cy = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2) if box else (0.5, 0.5)
    at = [round(cx, 3), round(cy, 3)]
    sway = {"kind": "parallax", "amp": 0.014, "ref_at": at, "dir": [1, 0], "dir2": [0, -1], "amp2": 0.5}
    return {
        "timeline": [_hold(0, 14), _leg(1, 12, margin=0.04), _hold(1, 12), _leg(0, 12, margin=0.04)],
        "matte": {"all": True},
        "effects": [{"kind": "breath", "z": 0.018, "cx": at[0], "cy": at[1]}, sway],
    }


SHEET_CANVAS = 3522
"""The width in px of the canvas the accepted wipe's px values were set on (e_recipes_loops.md D)."""


def p_other_season(n: int, s: Signals) -> Json:
    """The other stills slide over still 0 from opposite sides and leave again. The px values follow the canvas."""
    k = ((s.get("canvas") or [1920])[0]) / SHEET_CANVAS
    others = [{"key": i, "side": "+-"[j % 2], "carry": 0.0, "width": 0.8} for j, i in enumerate(range(n - 1, 0, -1))]
    wipe = {
        **{"to": 0, "n": 135, "method": "sheets", "ease": "sine", "angle": 62, "motion": "lateral", "sheets": others},
        **{"overlap_alpha": 0.5, "shadow": 0.25, "shadow_px": round(40 * k, 1), "edge_depth": round(120 * k)},
    }
    return {"timeline": [_hold(0, 30), wipe], "crop": 0.75}


def p_one_subject(n: int, _s: Signals) -> Json:
    return {
        "timeline": [_hold(0, 1), _chain(0, list(range(1, n)), 11 * n, 0.45)],
        "matte": {"all": True, "thr": 6, "grow": 0.03, "feather": 0.02},
    }


DEPTH = [_knob("loop", "registration", "depth_maps", True)]

# ------------------------------------------------------------------ the table

PAIRS, LOOPS = "e_recipes_pairs.md F row {}", "e_recipes_loops.md F row {}"
NO_STILL = "The studio makes no generated still. The accepted clips used one from the second machine."

RECIPES: list[Recipe] = [
    {
        "id": "aligned_wipe",
        "title": "Before and after of a repainted subject",
        "flow": "align",
        "kind": "repainted_whole",
        "when": "One thing is repainted all over, and you want its before and after lined up under a wipe.",
        "trigger": t_aligned_wipe,
        "start": [_knob("align", "align", "mode", "surface"), _knob("align", "finish", "field", 200.0)],
        "prepare": [],
        "show_first": ["win45", "field", "aspect", "style"],
        "evidence": '"all 3 variants look amazing , exactly what was needed" (2026-11-18)',
        "status": "ACCEPTED",
        "provisional": [
            "that Reveal finds points while the morph finds no geometry: two pairs of one wall",
            "the field of 200 px: two pairs of one wall",
        ],
        "needs": ["an outline"],
        "asks": "Is one thing in the photos repainted all over, for example a wall?",
        "gap": None,
        "source": PAIRS.format(1),
    },
    {
        "id": "flow_morph",
        "title": "Flow morph",
        "flow": "pair",
        "kind": "moved",
        "when": "Both photos show one scene from one spot, and something in it moved or changed.",
        "trigger": t_flow_morph,
        "start": _pair(preset="morph", seconds=2.0, color=0.7, warp=1.0),
        "prepare": [],
        "show_first": ["seconds", "warp", "color", "preset"],
        "evidence": '"only morph_2s makes sense" (2026-09-23); "probably the best morph across this run" (2026-09-13)',
        "status": "PICK",
        "provisional": [
            "certainty 0.3: one pair lies under it at 0.05, twelve lie above it from 0.32 up",
            "2 seconds: three pairs with a moved subject or view; a repaint took 3 seconds on two pairs",
        ],
        "needs": [],
        "asks": None,
        "gap": None,
        "source": PAIRS.format(2),
    },
    {
        "id": "repaint_in_place",
        "title": "New paint fills in where it stands",
        "flow": "pair",
        "kind": "repainted",
        "when": "One region is repainted, and it keeps its place and its size.",
        "trigger": t_repaint_in_place,
        "start": _pair(preset="luma", seconds=3.0),
        "prepare": [],
        "show_first": ["seconds", "preset", "color", "warp"],
        "evidence": '"can you do same but with `luma_3s` effect" (2026-10-09); "none of those was fully ideal" (2026-10-17)',
        "status": "LIKED",
        "provisional": ["3 seconds and the order of brightness: one pair of photos and its six steps"],
        "needs": [],
        "asks": "Is one region repainted while it keeps its place and its size?",
        "gap": "The liked clips also swirled the paint, pinned the object and held the last photo for 3 seconds. No stage of the studio does that yet.",
        "source": PAIRS.format(3),
    },
    {
        "id": "hand_anchored",
        "title": "A morph led by your marks",
        "flow": "pair",
        "kind": "one_scene",
        "when": "Both photos show one scene, but too few points match for the flow to follow it alone.",
        "trigger": t_hand_anchored,
        "start": _pair(preset="morph", seconds=1.0, anchor_falloff=0.25),
        "prepare": [],
        "show_first": ["anchors", "anchor_falloff", "warp", "seconds"],
        "evidence": '"i really like glide 2 version" (2026-10-21)',
        "status": "LIKED",
        "provisional": ["7 points or more, a falloff of 0.25 and at most 1 second: one pair of photos"],
        "needs": ["marks"],
        "asks": "Do both photos show the same scene from nearly the same spot?",
        "gap": None,
        "source": PAIRS.format(4),
    },
    {
        "id": "through_the_window",
        "title": "Through a window into the second photo",
        "flow": "director",
        "kind": "pane",
        "when": "The second photo holds a window, a screen or another frame big enough to hold the first photo.",
        "trigger": t_through_the_window,
        "start": [
            *MOTION,
            _set("cont_feather", 14.0),
            _set("reflect", 0.18),
            _set("front_margin", 0.3),
            _set("parallax_push", 1.5),
            _set("parallax_gain", 0.4),
            _set("parallax_gain_A", 0.8),
            _set("<keyframe_chain>.window", [0.3, 0.92]),
            _set("<keyframe_chain>.times", [0.4]),
            _set("end_kind", "b_luma_reveal"),
            _set("end_window", [0.92, 1.0]),
            _set("end_band", 0.4),
        ],
        "prepare": [],
        "show_first": ["<keyframe_chain>.window", "front_ids", "parallax_push", "reflect"],
        "evidence": '"looks cool, i would tentatively accept this result" (2026-10-20)',
        "status": "ACCEPTED",
        "provisional": ["every start value: one pair of photos, two accepted rounds"],
        "needs": ["marks", "a generated still"],
        "asks": "Does the second photo hold a window, a screen or another frame that can hold the first photo?",
        "gap": NO_STILL,
        "source": PAIRS.format(5),
    },
    {
        "id": "light_onto_light",
        "title": "One light becomes the other",
        "flow": "director",
        "kind": "light",
        "when": "Both photos show a bright round light, such as a sun, at about the same size.",
        "trigger": t_light_onto_light,
        "start": [*LIGHTS, _set("<recede>.window", [0.25, 1.0])],
        "prepare": [],
        "show_first": ["end_scale", "<recede>.window", "sky.key_window", "sky.shape"],
        "evidence": '"overall pretty precise transition" (2026-10-20)',
        "status": "ACCEPTED",
        "provisional": [
            "the size ratio of 0.6: one accepted pair at 0.85, one pair of a big and a small light at 0.4",
            "the brightness cuts of 220: measured on one pair, to be measured again on yours",
        ],
        "needs": ["marks"],
        "asks": "Do both photos show a bright round light, such as a sun, at about the same size?",
        "gap": None,
        "source": PAIRS.format(6),
    },
    {
        "id": "light_into_far_light",
        "title": "A big light falls away into a small one",
        "flow": "director",
        "kind": "far_light",
        "when": "The first photo shows a big light, and the second one a small bright core.",
        "trigger": t_light_into_far_light,
        "start": [
            *LIGHTS,
            _set("sky.stars", True),
            _set("sky.star_window", [0.08, 0.7]),
            _set("<recede>.profile", "geometric"),
            _set("<recede>.limb_flatten", 0.4),
            _set("<recede>.mix_window", [0.65, 0.98]),
            _set("<recede>.window", [0.15, 0.6]),
        ],
        "prepare": [],
        "show_first": ["<recede>.window", "sky.star_window", "sky.shape", "end_scale"],
        "evidence": '"overall this is best result so far" (2026-10-20)',
        "status": "PICK",
        "provisional": [
            "the light's window ends at 0.6 of the clip: no grade yet; the picked clip ended it near 1",
            "every other start value: one pair of photos",
        ],
        "needs": ["marks"],
        "asks": "Does a big light in the first photo become a small bright core in the second?",
        "gap": "The fast start of the shrink is a key of the plan (`rate`), which the settings table cannot set.",
        "source": PAIRS.format(7),
    },
    {
        "id": "subject_becomes_subject",
        "title": "One person becomes another",
        "flow": "director",
        "kind": "subject",
        "when": "A person or a thing stands in both photos, and nothing else is shared.",
        "trigger": t_subject_becomes_subject,
        "start": [*MOTION, _set("<keyframe_chain>.arc_floor", 0.5)],
        "prepare": [],
        "show_first": ["<keyframe_chain>.window", "<keyframe_chain>.arc_floor", "end_window", "guard"],
        "evidence": '"still a bit stepped animation , but overall improvement from r11" (2026-10-20)',
        "status": "LIKED",
        "provisional": ["the whole recipe: one pair of photos over five rounds, none accepted"],
        "needs": ["marks", "a generated still"],
        "asks": "Does a person or a thing in the first photo become one in the second?",
        "gap": "The studio makes no generated still, and two faces show at once without them.",
        "source": PAIRS.format(8),
    },
    {
        "id": "two_poses",
        "title": "Two poses, gentle",
        "flow": "loop",
        "kind": "small_move",
        "when": "Two photos of one moment, and a small move between them.",
        "trigger": t_two_poses,
        "start": p_two_poses,
        "prepare": [],
        "show_first": ["n", "hold", "ease", "z"],
        "evidence": '"c1 almost there, a 30% faster, no breathing" (2026-10-30); "all looks good" (2026-10-30)',
        "status": "ACCEPTED",
        "provisional": [],
        "needs": [],
        "asks": "Is it one small move, such as a turn of the head?",
        "gap": None,
        "source": LOOPS.format(1),
    },
    {
        "id": "quick_gesture",
        "title": "A quick gesture",
        "flow": "loop",
        "kind": "big_move",
        "when": "Two or three photos of a lunge, a turn or a step aside.",
        "trigger": t_quick_gesture,
        "start": p_quick_gesture,
        "prepare": [],
        "show_first": ["n", "hold", "method", "ease"],
        "evidence": '"c1 almost good, a bit more fluide ( with same speed )" (2026-10-30); "previus session with 3 frames pose request was success, i like result" (2026-12-24)',
        "status": "ACCEPTED",
        "provisional": ["3 frames for the move: two sets of stills"],
        "needs": [],
        "asks": "Is it a big quick move, such as a lunge, a turn or a step aside?",
        "gap": None,
        "source": LOOPS.format(2),
    },
    {
        "id": "one_motion",
        "title": "One motion through several poses",
        "flow": "loop",
        "kind": "one_motion",
        "when": "Three to six photos show one move, one after another.",
        "trigger": t_one_motion,
        "start": p_one_motion,
        "prepare": [],
        "show_first": ["n", "weights", "ease", "soft"],
        "evidence": '"c2 but  more fluid , slower in the begiining with big speed ramp up for last 3 frames" (2026-10-30); "all looks good" (2026-10-30)',
        "status": "ACCEPTED",
        "provisional": ["14 frames a step: three sets of stills, with 7 to 15 frames a step"],
        "needs": [],
        "asks": "Do the photos show one move, one after another?",
        "gap": None,
        "source": LOOPS.format(3),
    },
    {
        "id": "appears",
        "title": "Someone appears",
        "flow": "loop",
        "kind": "appears",
        "when": "A person or a thing stands in every photo but the first, at one place.",
        "trigger": t_appears,
        "start": p_appears,
        "prepare": [],
        "show_first": ["n", "blur_frac", "direction", "hold"],
        "evidence": '"do a more immediat snap from 1 to 2 frame like in c3 but more fluid and with slight motion blur  and then nice gradual single clean  motion animation" (2026-10-30)',
        "status": "ACCEPTED",
        "provisional": ["3 frames and a blur of 0.022: one set of stills"],
        "needs": [],
        "asks": "Does a person or a thing appear that the first photo does not show?",
        "gap": None,
        "source": LOOPS.format(4),
    },
    {
        "id": "changes_place",
        "title": "One person changes places",
        "flow": "loop",
        "kind": "changes_place",
        "when": "One person stands somewhere else in the second photo, and everybody else stays nearly still.",
        "trigger": t_changes_place,
        "start": p_changes_place,
        "prepare": [],
        "show_first": ["n", "window_out", "window_in", "matte_a"],
        "evidence": '"just dissolbe morph person into background and do inverse in destination" (2026-10-30)',
        "status": "ACCEPTED",
        "provisional": ["the two windows and 13 frames: one pair of photos"],
        "needs": ["marks"],
        "asks": "Does one person stand somewhere else in the second photo?",
        "gap": None,
        "source": LOOPS.format(5),
    },
    {
        "id": "holds_still",
        "title": "A portrait with one thing that stays put",
        "flow": "loop",
        "kind": "holds_still",
        "when": "Two portraits taken close by, with one thing that must not move, for example a lamp behind the head.",
        "trigger": t_holds_still,
        "start": p_holds_still,
        "prepare": DEPTH,
        "show_first": ["z", "amp", "gain", "local"],
        "evidence": '"options 2 and 3 are fine , close this effort" (2026-11-04)',
        "status": "ACCEPTED",
        "provisional": ["every start value: one pair of photos"],
        "needs": ["marks"],
        "asks": "Must one thing in the picture stay exactly where it is?",
        "gap": None,
        "source": LOOPS.format(6),
    },
    {
        "id": "other_season",
        "title": "One view in another season or light",
        "flow": "loop",
        "kind": "other_season",
        "when": "The photos show one view in another season or light, and nothing in it changes its place.",
        "trigger": t_other_season,
        "start": p_other_season,
        "prepare": DEPTH,
        "show_first": ["n", "edge_depth", "side", "objects"],
        "evidence": '"good keep s6 it is perfect" (2026-11-01)',
        "status": "ACCEPTED",
        "provisional": [
            "0.8 of the picture changed: one set of three daylight photos",
            "every start value: the same set, on a canvas 3,522 px wide",
        ],
        "needs": [],
        "asks": "Is it one view in another season or light, with nothing in it changing its place?",
        "gap": None,
        "source": LOOPS.format(7),
    },
    {
        "id": "one_subject",
        "title": "One subject over many photos",
        "flow": "loop",
        "kind": "one_subject",
        "when": "One subject stands in most of the photos, and their backgrounds do not line up.",
        "trigger": t_one_subject,
        "start": p_one_subject,
        "prepare": [],
        "show_first": ["n", "soft", "leg_anchors", "z"],
        "evidence": '"almost perfect" (2026-12-24); "snowman was ok" (2026-12-26)',
        "status": "ACCEPTED",
        "provisional": ["every start value: one set of 18 photos"],
        "needs": ["marks"],
        "asks": "Does one subject stand in most of the photos while the background does not line up?",
        "gap": "The photos must first be placed on the subject's foot, one by one. No stage of the studio does that yet.",
        "source": LOOPS.format(8),
    },
]
BY_ID: dict[str, Recipe] = {r["id"]: r for r in RECIPES}


# ------------------------------------------------------------------ the choice


def family(flow: str) -> list[Recipe]:
    """The recipes a job of this flow can take: the loop's, or the eight for two photos, which cross three flows."""
    return [r for r in RECIPES if (r["flow"] == "loop") == (flow == "loop")]


def missing_of(r: Recipe, s: Signals, concept: Json | None = None) -> list[str]:
    """What the recipe needs and the job does not hold yet."""
    chains = [t.get("params") or {} for t in (concept or {}).get("transforms") or [] if t.get("by") == "keyframe_chain"]
    if r["kind"] == "changes_place":  # two places that lie apart, or the slide has no box to leave from and to land in
        marked = any(_apart(a, b) for a, b in partners(s))
    else:
        marked = bool(partners(s)) or any(m.get("meaning") == STILL for m in s.get("marks") or [])
    has = {
        "marks": marked,
        "an outline": "repainted_whole" in named(s, "pair") and bool(s.get("outline") or s.get("marks")),
        "a generated still": any(c.get("keyframes") for c in chains),
    }
    return [n for n in r["needs"] if not has[n]]


def _choices(flow: str, s: Signals, levels: tuple[Level, ...]) -> list[Choice]:
    """The recipes at these levels, the best first: the surest level, then the job's own flow (not among open ones), then
    the better graded, then the table's order."""
    rows: list[tuple[tuple[int, bool, int, int], Choice]] = []
    for i, r in enumerate(family(flow)):
        fit = r["trigger"](s)
        if fit is None or fit["level"] not in levels:
            continue
        elsewhere, missing = r["flow"] != flow and fit["level"] != "open", missing_of(r, s)
        order = (LEVELS.index(fit["level"]), elsewhere, STATUSES.index(r["status"]), i)
        choice: Choice = {
            "recipe": r["id"],
            "title": r["title"],
            "flow": r["flow"],
            "status": r["status"],
            "level": fit["level"],
            "why": "; ".join(fit["clauses"]),
            "measured": [c for c in fit["clauses"] if re.search(r"\d", c)],
            "caution": fit["caution"],
            # a press names the recipe, and his marks alone answer whether the photos hold what it needs
            "asks": r["asks"] if fit["level"] in ("default", "open") or "marks" in missing else None,
            "missing": missing,
        }
        rows.append((order, choice))
    return [c for _, c in sorted(rows, key=lambda x: x[0])]


def choose(flow: str, signals: Signals) -> list[Choice]:
    """The recipes that fit this job, the best first, each with the numbers that made it fit; [] when none does."""
    return _choices(flow, signals, ("named", "measured", "default"))


def open_recipes(flow: str, signals: Signals) -> list[Choice]:
    """The recipes the numbers allow and nobody has called for: each carries its question under `asks`."""
    return _choices(flow, signals, ("open",))


def _by_reveal(reveal: Json) -> str:
    """What Reveal said of two photos that no recipe fits, as a sentence with its numbers; empty before it ran."""
    if reveal.get("state") == "refused":
        return " Reveal refused to line them up."
    if not number(reveal.get("points")):
        return ""
    return f" Reveal lined them up on {_count(reveal['points'], 'point')} only, below its bar."


def no_fit(flow: str, signals: Signals) -> str:
    """Why `choose` returned nothing, and what to do next."""
    s = signals
    if flow != "loop":
        if "pair_class" not in s:
            return "The relation of the two photos is not read yet."
        if not full_read(s):
            return (
                f"The relation was read at {s.get('relation_long')} px, a size at which related photos can read as "
                f"unrelated. Read it at {FULL_READ} px."
            )
        reveal = s.get("reveal") or {}
        if reveal.get("state") == "passed":
            return (
                f"The flow finds no shared geometry: {_geometry(s)}. Reveal lined the photos up on "
                f"{_count(reveal.get('points', 0), 'point')}, so say whether both show one scene."
            )
        return (
            f"The two photos share no geometry: {_geometry(s)}.{_by_reveal(reveal)} "
            "Mark what becomes what, or let the director plan the clip."
        )
    if "lines" not in s:
        return "The stills are not lined up yet."
    lost = next((r for r in s["lines"] if r["how"] == "lost"), None)
    if lost is None:
        return f"No recipe is written for this count of stills. Measured: {_lined(s)}."
    said = [f"{lost['points']} matched points of the {MIN_POINTS} needed"] if "points" in lost else []
    said += [f"correlation {lost['cc']:.2f} of the {ECC_FLOOR} needed"] if "cc" in lost else []
    found = ": " + ", ".join(said) if said else ""
    return f"Still {lost['i']} was not lined up{found}. Line it up with Reveal, or make a transition from the photos."


# ------------------------------------------------------------------ the start of a recipe


def now_of(change: Json, state: Json) -> Any:
    """The value a change replaces in a job's effective state ({plan, knobs, set}, jobs/work.py)."""
    if change["target"] == "knob":
        stage = (state.get("knobs") or {}).get(change["stage"]) or {}
        return copy.deepcopy(stage.get(change["key"], change.get("from")))
    if change["target"] == "set":
        table, concept = state.get("set") or {}, concept_in(state)
        key = change["key"]
        return copy.deepcopy(table[key] if key in table else own_value(concept, key) if concept else None)
    return change.get("from")


def _beat_key(key: str, concept: Json | None) -> str | None:
    """`<recede>.window` with the name of the concept's first beat of that kind; None when it has no such beat."""
    m = re.fullmatch(r"<(\w+)>\.(\w+)", key)
    if m is None:
        return key
    beats = [t for t in (concept or {}).get("transforms") or [] if t.get("by") == m.group(1) and t.get("name")]
    return f"{beats[0]['name']}.{m.group(2)}" if beats else None


def start_of(recipe: str, signals: Signals, state: Json | None = None) -> Json:
    """How the recipe starts on this job: {recipe, changes, plan, missing, left_out}.

    `changes` are ready for `POST work/changes`: `from` is the present value of `state` (jobs/work.py `effective`; without
    it the registry's default), and a change to the value that is already there is left out. `plan` is a loop recipe's
    plan without `seq` and `in`, else null. `missing` lists what the recipe needs and the job lacks. `left_out` names the
    `--set` keys whose beat the plan does not have."""
    r = BY_ID[recipe]
    state = state or {}
    concept = concept_in(state)
    rows = copy.deepcopy(r["prepare"])
    plan = None
    if callable(r["start"]):
        plan = {"title": r["title"], **r["start"](int(signals.get("stills") or 2), signals)}
    else:
        rows += copy.deepcopy(r["start"])
    if recipe == "flow_morph" and "repainted" in named(signals, "pair"):
        next(c for c in rows if c["key"] == "seconds")["to"] = 3.0  # both picked morphs of a repaint ran 3 s
    if signals.get("depth_maps"):
        rows = [c for c in rows if c["key"] != "depth_maps"]
    changes, left_out = [], []
    for c in rows:
        key = _beat_key(c["key"], concept)
        if key is None:
            left_out.append(c["key"])
            continue
        c = {**c, "key": key}
        c["from"] = now_of(c, state)
        if c["from"] != c["to"]:
            changes.append(c | {"by": "recipe"})
    missing = missing_of(r, signals, concept)
    return {"recipe": recipe, "changes": changes, "plan": plan, "missing": missing, "left_out": left_out}
