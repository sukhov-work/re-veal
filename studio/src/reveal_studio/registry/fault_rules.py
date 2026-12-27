"""The rules of the fault table: per fault whose sign is a number on disk, a function from the signals to a finding.

Each takes registry/signals.py's signals, reads the job's newest clip under `clip`, and returns the title, the reason
with its number, the changes with the present value under `from`, the frames and the steps, or None when its sign does
not fire. The numbers it needs and does not find make it silent. registry/faults.py runs them (`rule_proposals`) and
holds the row each one belongs to."""

from __future__ import annotations

import copy
from collections.abc import Callable
from typing import Any, TypedDict

from reveal_studio.fs import Json
from reveal_studio.registry.concepts import concept_in, own_value
from reveal_studio.registry.recipes import choose, named, now_of
from reveal_studio.registry.rulings import FEW_POINTS, MOVED_PX, drawn, points_in, step_facts
from reveal_studio.registry.signals import Signals, full_read, number


def to_plan(path: str, to: Any) -> Json:
    return {"target": "plan", "path": path, "to": to}


def to_knob(stage: str, key: str, to: Any) -> Json:
    return {"target": "knob", "stage": stage, "key": key, "to": to}


def to_set(key: str, to: Any) -> Json:
    return {"target": "set", "stage": "render", "key": key, "to": to}


def to_technique(flow: str, recipe: str) -> Json:
    return {"target": "technique", "to": {"flow": flow, "recipe": recipe}}


# ------------------------------------------------------------------ what a rule reads

STALL, JUMP = 0.3, 3.0
"""loops.md §6's bars, as views/measures.py has them (tests/test_faults.py compares the two)."""
REFUSED_DISSOLVE_S = 0.75
"""The last stretch of the chain he called a dissolve "during single frame", by its own plan (E row 31)."""
REFUSED_RING = 10.7
ACCEPTED_SHIFT_PX = 2.14
"""The largest leftover of a watched box in an accepted clip (e_recipes_loops.md C step 7)."""


def _state(s: Signals) -> Json:
    """The clip as jobs/work.py's effective state, for the present value of a change."""
    clip = s.get("clip") or {}
    knobs = clip.get("knobs") or {}
    return {"knobs": {"render": knobs}, "set": knobs.get("set") or {}, "plan": clip.get("plan")}


def _change(template: Json, s: Signals) -> Json:
    """A template with the value it replaces. A step's index in a path is the rule's to fill in before."""
    c = copy.deepcopy(template)
    if c["target"] == "plan":
        node: Any = (s.get("clip") or {}).get("plan")
        for k in c["path"].split("/")[1:]:
            node = (
                node[int(k)]
                if isinstance(node, list) and k.isdecimal() and int(k) < len(node)
                else (node.get(k) if isinstance(node, dict) else None)
            )
        c["from"] = copy.deepcopy(node)
    elif c["target"] == "technique":
        c["from"] = None
    else:
        c["from"] = now_of(c, _state(s))
    return c


class Finding(TypedDict, total=False):
    """What a rule returns when its sign fires."""

    title: str
    why: str
    changes: list[Json]
    expect: str
    confidence: str
    frames: list[int]
    steps: list[int]


Rule = Callable[[Signals], Finding | None]


def _steps(s: Signals) -> list[tuple[int, Json]]:
    plan = (s.get("clip") or {}).get("plan") or {}
    return [(i, st) for i, st in enumerate(plan.get("timeline") or []) if isinstance(st, dict)]


def _frames_of(s: Signals, i: int) -> list[int] | None:
    """The first and the last frame of a step of the plan."""
    mine = [f for f, k in enumerate((s.get("clip") or {}).get("step_of") or []) if k == i]
    return [mine[0], mine[-1]] if mine else None


def _still_photo(made: Any) -> bool:
    return str(made or "") == "none (photo)"


def runs_under(steps: list[float], inside: list[bool], bar: float = STALL) -> list[list[int]]:
    """The runs of two steps or more under the bar between frames that both stand `inside`, as [first, last] steps."""
    runs: list[list[int]] = []
    now: list[int] | None = None
    for i, v in enumerate([*steps, bar]):
        if i < len(steps) and v < bar and i + 1 < len(inside) and inside[i] and inside[i + 1]:
            now = [now[0], i] if now else [i, i]
            continue
        if now and now[1] > now[0]:
            runs.append(now)
        now = None
    return runs


def jumps_in(steps: list[float], inside: list[bool]) -> list[int]:
    """The steps above three times the mean of their neighbours between two frames that stand `inside`."""
    out = []
    for i, v in enumerate(steps):
        near = [steps[j] for j in (i - 1, i + 1) if 0 <= j < len(steps)]
        both = i + 1 < len(inside) and inside[i] and inside[i + 1]
        if both and near and v >= STALL and v > JUMP * sum(near) / len(near):
            out.append(i)
    return out


def _series(s: Signals) -> tuple[list[float], list[Any], list[Any]]:
    clip = s.get("clip") or {}
    return clip.get("steps") or [], clip.get("made") or [], clip.get("step_of") or []


# ------------------------------------------------------------------ the rules: several stills


def _chained(steps: list[tuple[int, Json]], inner: list[int]) -> tuple[list[Json], list[int]]:
    """The timeline with every run of drawn legs round the inner holds as one chain of the same length, and the new
    legs' numbers."""
    out: list[Json] = []
    legs: list[int] = []
    i, rows = 0, [st for _, st in steps]
    while i < len(rows):
        st = rows[i]
        if not (drawn(st) and i + 1 in inner):
            out.append(copy.deepcopy(st))
            i += 1
            continue
        through, total, last = [], 0, st
        while True:
            total += last.get("n", 0)
            if i + 1 not in inner:
                break
            through += [*(last.get("through") or []), rows[i + 1]["key"]]
            total += rows[i + 1].get("hold", 1)
            i, last = i + 2, rows[i + 2]
        through += last.get("through") or []
        chain = {"through": through, "ease": "linear", "soft": 0.5, "knot_margin": 0.04}
        out.append({"to": last["to"], "n": total, "method": "rife", **chain})
        legs.append(len(out) - 1)
        i += 1
    return out, legs


def r_inner_holds(s: Signals) -> Finding | None:
    steps, plan = _steps(s), (s.get("clip") or {}).get("plan") or {}
    inner = [i for i, st in steps if st.get("hold", 1) >= 2 and "key" in st and step_facts(plan, i, s)["step.inner"]]
    if not inner:
        return None
    first = steps[inner[0]][1]
    timeline, legs = _chained(steps, inner)
    many = f" and on {len(inner) - 1} more" if len(inner) > 1 else ""
    return {
        "title": "Pass the photos without a stop",
        "why": f"The clip stands still for {first['hold']} frames on still {first['key']}{many}, which the motion passes on its way to another photo.",
        "changes": [_change(to_plan("/timeline", timeline), s)],
        "expect": "One motion runs through the photos in the same time.",
        "confidence": "high",
        "frames": _frames_of(s, inner[0]) or [],
        "steps": legs,
    }


def _stalled(s: Signals, chain: bool) -> tuple[int, Json, list[int]] | None:
    """The first stall inside a drawn leg: the step's number, the step, the run."""
    series, made, step_of = _series(s)
    for i, st in _steps(s):
        if not drawn(st) or bool(st.get("through")) != chain or st.get("method", "rife") != "rife":
            continue
        inside = [k == i and not _still_photo(m) for k, m in zip(step_of, made, strict=False)]
        runs = runs_under(series, inside)
        if runs:
            return i, st, runs[0]
    return None


def _stall_words(series: list[float], run: list[int]) -> str:
    low = max(series[run[0] : run[1] + 1])
    return f"Frames {run[0]} to {run[1] + 1}: the picture moves by {low:.2f} grey levels a frame or less, and {STALL} is the bar for a stall."


def r_chain_stalls(s: Signals) -> Finding | None:
    got = _stalled(s, chain=True)
    if got is None:
        return None
    i, st, run = got
    wanted = {"ease": "linear", "knot_margin": 0.04}
    rows = [_change(to_plan(f"/timeline/{i}/{k}", v), s) for k, v in wanted.items() if st.get(k) != v]
    return {
        "title": "Even out the chain",
        "why": _stall_words(_series(s)[0], run),
        "changes": rows,
        "expect": "The motion keeps one speed and never lands on a photo.",
        "confidence": "low",
        "frames": [run[0], run[1] + 1],
        "steps": [i],
    }


def r_leg_starts_late(s: Signals) -> Finding | None:
    got = _stalled(s, chain=False)
    if got is None or (number(got[1].get("margin")) and got[1]["margin"] >= 0.04):
        return None
    i, _, run = got
    return {
        "title": "Start the change at once",
        "why": _stall_words(_series(s)[0], run),
        "changes": [_change(to_plan(f"/timeline/{i}/margin", 0.04), s)],
        "expect": "The first and the last drawn frame stand 4 % away from the photos.",
        "confidence": "low",
        "frames": [run[0], run[1] + 1],
        "steps": [i],
    }


def r_lands_with_a_jump(s: Signals) -> Finding | None:
    series, made, step_of = _series(s)
    for i, st in _steps(s):
        if st.get("ease") != "decel" or not drawn(st):
            continue
        inside = [k == i and not _still_photo(m) for k, m in zip(step_of, made, strict=False)]
        jumps = jumps_in(series, inside)
        if jumps:
            j = jumps[0]
            return {
                "title": "Land at one speed",
                "why": f"Frame {j + 1} moves by {series[j]:.1f} grey levels, more than three times its neighbours, inside a leg that slows down.",
                "changes": [_change(to_plan(f"/timeline/{i}/ease", "linear"), s)],
                "expect": "The leg keeps one speed up to the photo.",
                "confidence": "low",
                "frames": [j, j + 1],
                "steps": [i],
            }
    return None


def r_breath_freezes(s: Signals) -> Finding | None:
    """Needs the depth maps the sway reads."""
    series, made, _ = _series(s)
    kinds = [e.get("kind") for e in ((s.get("clip") or {}).get("plan") or {}).get("effects") or []]
    if "breath" not in kinds or "parallax" in kinds or not s.get("depth_maps"):
        return None
    runs = runs_under(series, [_still_photo(m) for m in made])
    if not runs:
        return None
    return {
        "title": "Add a slow sway beside the breath",
        "why": _stall_words(series, runs[0]) + " The breath turns there.",
        "changes": [_change(to_plan("/effects/-", {"kind": "parallax", "amp": 0.014}), s)],
        "expect": "Near things keep moving against far ones while the breath turns.",
        "confidence": "low",
        "frames": [runs[0][0], runs[0][1] + 1],
    }


def r_big_move_doubles(s: Signals) -> Finding | None:
    plan = (s.get("clip") or {}).get("plan") or {}
    if "big_move" not in named(s, "loop"):
        return None
    legs = [i for i, st in _steps(s) if "to" in st and st.get("n", 0) >= 4 and step_facts(plan, i, s)["step.plain"]]
    if not legs:
        return None
    return {
        "title": "Take fewer frames for the big move",
        "why": f"The move takes {_steps(s)[legs[0]][1]['n']} drawn frames; with four or more a body doubles or turns see-through on a big move.",
        "changes": [_change(to_plan(f"/timeline/{i}/n", 3), s) for i in legs],
        "expect": "The move reads as one quick step.",
        "confidence": "medium",
        "frames": _frames_of(s, legs[0]) or [],
        "steps": legs,
    }


def r_fades_between_photos(s: Signals) -> Finding | None:
    plan = (s.get("clip") or {}).get("plan") or {}
    if s.get("stills", 0) <= 2:
        return None
    fades = [i for i, st in _steps(s) if st.get("method") == "dissolve" and not step_facts(plan, i, s)["step.copy"]]
    if not fades:
        return None
    return {
        "title": "Draw the change instead of fading it",
        "why": f"{len(fades)} of the clip's steps are plain fades between two different photos.",
        "changes": [_change(to_plan(f"/timeline/{i}/method", "rife"), s) for i in fades],
        "expect": "Shapes move from photo to photo. Unlike photos need matched points beside it.",
        "confidence": "high",
        "frames": _frames_of(s, fades[0]) or [],
        "steps": fades,
    }


def _with_method(s: Signals, method: str) -> list[tuple[int, Json]]:
    return [(i, st) for i, st in _steps(s) if st.get("method") == method and "to" in st]


SOFT_SWAP = {"mode": "dissolve", "window_out": [0.0, 0.55], "window_in": [0.45, 1.0]}


def r_squeezed_to_a_beam(s: Signals) -> Finding | None:
    rows = [
        (i, st)
        for i, st in _with_method(s, "teleport")
        if st.get("mode", "squeeze") == "squeeze" and st.get("out_box") and st.get("in_box")
    ]
    if not rows:
        return None
    changes = []
    for i, st in rows:
        step: Json = {k: st[k] for k in ("to", "n") if k in st}
        step |= {"method": "slide", "ease": "linear", **SOFT_SWAP}
        step |= {
            "box_a": st["out_box"],
            "box_b": st["in_box"],
            "matte_a": {"kind": "grabcut"},
            "matte_b": {"kind": "grabcut"},
        }
        changes.append(_change(to_plan(f"/timeline/{i}", step), s))
    return {
        "title": "Fade the person out here and in there",
        "why": "The plan squeezes the person to a bright line, which you refused.",
        "changes": changes,
        "expect": "The person fades out in place and appears at the other place.",
        "confidence": "high",
        "frames": _frames_of(s, rows[0][0]) or [],
        "steps": [i for i, _ in rows],
    }


def r_flies_across(s: Signals) -> Finding | None:
    rows = [i for i, st in _with_method(s, "slide") if st.get("mode", "fly") == "fly"]
    if not rows:
        return None
    return {
        "title": "Fade the person out here and in there",
        "why": "The plan lets a cut-out of the person fly across the picture, which you refused.",
        "changes": [_change(to_plan(f"/timeline/{i}/{k}", v), s) for i in rows for k, v in SOFT_SWAP.items()],
        "expect": "The person fades out in place and appears at the other place.",
        "confidence": "high",
        "frames": _frames_of(s, rows[0]) or [],
        "steps": rows,
    }


def r_rises(s: Signals) -> Finding | None:
    rows = _with_method(s, "rise")
    if not rows:
        return None
    snap = {"n": 3, "method": "snap", "blur_frac": 0.022, "direction": "vertical"}
    return {
        "title": "Let the figure appear in a snap",
        "why": "The plan lets a cut-out rise from behind, which you refused.",
        "changes": [_change(to_plan(f"/timeline/{i}", {"to": st["to"], **snap}), s) for i, st in rows],
        "expect": "The figure stands there within three blurred frames.",
        "confidence": "high",
        "frames": _frames_of(s, rows[0][0]) or [],
        "steps": [i for i, _ in rows],
    }


def r_cells(s: Signals) -> Finding | None:
    rows = _with_method(s, "slices")
    if not rows:
        return None
    return {
        "title": "Replace the cells by a wipe of whole pictures",
        "why": "The plan cuts the picture into a pattern of cells, which you refused.",
        "changes": [_change(to_technique("loop", "other_season"), s)],
        "expect": "Whole pictures slide over one another from two sides.",
        "confidence": "high",
        "frames": _frames_of(s, rows[0][0]) or [],
    }


def r_pictures_drift(s: Signals) -> Finding | None:
    found = [
        (i, j, sh.get("carry", 1.0))
        for i, st in _with_method(s, "sheets")
        for j, sh in enumerate(st.get("sheets") or [])
        if sh.get("carry", 1.0) > 0
    ]
    if not found:
        return None
    return {
        "title": "Keep the pictures in place under the wipe",
        "why": f"A sheet carries its picture along by {found[0][2]:g} of its way, so the photos slide out of register.",
        "changes": [_change(to_plan(f"/timeline/{i}/sheets/{j}/carry", 0.0), s) for i, j, _ in found],
        "expect": "Only the edges move; what the photos show stays where it is.",
        "confidence": "high",
        "steps": sorted({i for i, _, _ in found}),
    }


def _sheet_rule(
    s: Signals, title: str, why: str, expect: str, wanted: Callable[[Json], dict[str, Any]]
) -> Finding | None:
    """A rule on the settings of a wipe: `wanted` names the keys of a step that the accepted clip had otherwise."""
    changes, legs = [], []
    for i, st in _with_method(s, "sheets"):
        rows = wanted(st)
        changes += [_change(to_plan(f"/timeline/{i}/{k}", v), s) for k, v in rows.items()]
        legs += [i] if rows else []
    if not changes:
        return None
    return {"title": title, "why": why, "changes": changes, "expect": expect, "confidence": "medium", "steps": legs}


def r_wipe_direction(s: Signals) -> Finding | None:
    def wanted(st: Json) -> dict[str, Any]:
        return {"motion": "lateral"} if st.get("motion", "normal") == "normal" else {}

    why = "The edge travels along its own slant, which is the setting's default. You asked for a sideways move."
    return _sheet_rule(
        s, "Move the edge sideways", why, "The slanted edge crosses the picture from side to side.", wanted
    )


def r_shiny_tube(s: Signals) -> Finding | None:
    def wanted(st: Json) -> dict[str, Any]:
        return {"shadow_from": "front"} if st.get("shadow_from") == "all" and st.get("shadow", 0) > 0 else {}

    why = "Both edges cast a shadow, and between two sheets that reads as a shiny tube."
    return _sheet_rule(s, "Cast one shadow", why, "Only the front edge casts a shadow.", wanted)


def r_smudge_ahead(s: Signals) -> Finding | None:
    def wanted(st: Json) -> dict[str, Any]:
        objects = [o if isinstance(o, dict) else {} for o in st.get("objects") or []]
        return {f"objects/{j}/lead": 4 for j, o in enumerate(objects) if o.get("lead", 6) >= 8}

    why = "An object takes the next picture 8 frames or more before the edge reaches it."
    return _sheet_rule(s, "Bring the object closer to the edge", why, "No colour runs ahead of the edge.", wanted)


def r_blurred_wipe(s: Signals) -> Finding | None:
    def wanted(st: Json) -> dict[str, Any]:
        return {"shutter": 0.0} if st.get("shutter", 0) > 0.1 else {}

    why = "The shutter is above 0.1; at 0.3 the motion blur wiped out both pictures, and the accepted clip had 0."
    return _sheet_rule(s, "Take the motion blur off the wipe", why, "Both pictures stay sharp beside the edge.", wanted)


def r_object_shifts(s: Signals) -> Finding | None:
    w = s.get("watched") or {}
    if not w.get("box") or w.get("px", 0) <= ACCEPTED_SHIFT_PX or s.get("lock_window"):
        return None
    lock = to_knob("registration", "lock_window", ",".join(f"{v:g}" for v in w["box"]))
    changes = [{**lock, "from": s.get("lock_window") or ""}]
    if s.get("clip"):
        changes.append(_change(to_plan("/matte/all", True), s))
    return {
        "title": "Hold the watched thing still",
        "why": f"The box {w['name']} sits {w['px']:g} px off after the line-up; {ACCEPTED_SHIFT_PX} px was the most in an accepted clip.",
        "changes": changes,
        "expect": "The thing in the box keeps its place, and the rest of the room moves a little.",
        "confidence": "medium",
    }


# ------------------------------------------------------------------ the rules: two photos


def r_frame_edges(s: Signals) -> Finding | None:
    knobs = (s.get("clip") or {}).get("knobs") or {}
    if not knobs.get("anchors") or knobs.get("anchor_falloff", 0.45) != 0:
        return None
    return {
        "title": "Keep the picture's edge on the frame",
        "why": "The pull of the marked points reaches the frame's edge, because the falloff is 0.",
        "changes": [_change(to_knob("render", "anchor_falloff", 0.45), s)],
        "expect": "The border stays still while the marked things move.",
        "confidence": "high",
    }


def _directed(s: Signals) -> Json | None:
    """The directed technique that somebody named for these photos."""
    best = next((c for c in choose("pair", s) if c["flow"] == "director"), None)
    return to_technique("director", best["recipe"]) if best else None


def _strangers(s: Signals) -> bool:
    return s.get("pair_class") == "B" and full_read(s) and "one_scene" not in named(s, "pair")


def r_flat_card(s: Signals) -> Finding | None:
    points = points_in(((s.get("clip") or {}).get("knobs") or {}).get("anchors"))
    to = _directed(s)
    if to is None or not _strangers(s) or not 0 < points <= FEW_POINTS:
        return None
    return {
        "title": "Direct the clip instead",
        "why": f"{points} points pull the whole frame of two photos that share no geometry, so the picture turns like a card.",
        "changes": [_change(to, s)],
        "expect": "A camera and named things carry the change.",
        "confidence": "medium",
    }


def r_preset_on_strangers(s: Signals) -> Finding | None:
    clip = s.get("clip") or {}
    to = _directed(s)
    if to is None or not _strangers(s) or not clip or (clip.get("knobs") or {}).get("anchors"):
        return None
    return {
        "title": "Direct the clip instead",
        "why": f"The photos share no geometry ({s.get('matched_points', 0)} matched points), so every preset only zooms and fades.",
        "changes": [_change(to, s)],
        "expect": "The marked thing of the first photo becomes the one of the second.",
        "confidence": "high",
    }


def r_too_slow(s: Signals) -> Finding | None:
    seconds = ((s.get("clip") or {}).get("knobs") or {}).get("seconds", 0)
    small = number(s.get("move_px")) and s["move_px"] <= MOVED_PX
    if "moved" not in named(s, "pair") or not small or seconds < 3:
        return None
    return {
        "title": "Shorten the clip",
        "why": f"The clip lasts {seconds:g} seconds, and half of the picture moves by {s['move_px']:g} px or less.",
        "changes": [_change(to_knob("render", "seconds", 2.0), s)],
        "expect": "The small move reads as one motion.",
        "confidence": "medium",
    }


def r_seen_twice(s: Signals) -> Finding | None:
    clip = s.get("clip") or {}
    if "one_scene" not in named(s, "pair") or s.get("pair_class") != "B" or not clip or clip["knobs"].get("anchors"):
        return None
    return {
        "title": "Lead the morph with your marks",
        "why": f"Both photos show one scene, but only {s.get('matched_points', 0)} points match, so the clip shows it twice.",
        "changes": [_change(to_technique("pair", "hand_anchored"), s)],
        "expect": "The marked things travel to their places, and nothing doubles.",
        "confidence": "medium",
    }


# ------------------------------------------------------------------ the rules: a directed clip


def _beat(s: Signals, kind: str) -> tuple[Json, Json] | None:
    """The clip's concept and its first beat of a kind."""
    concept = concept_in(_state(s))
    rows = [t for t in (concept or {}).get("transforms") or [] if t.get("by") == kind and t.get("name")]
    return (concept, rows[0]) if concept and rows else None


def _sets(s: Signals, **values: Any) -> list[Json]:
    """The `--set` changes that change something."""
    rows = [_change(to_set(k.replace("__", "."), v), s) for k, v in values.items()]
    return [r for r in rows if r["from"] != r["to"]]


def _now(s: Signals, key: str) -> Any:
    """A `--set` key's value in the clip; None without its plan."""
    concept = concept_in(_state(s))
    table = _state(s)["set"]
    return table.get(key, own_value(concept, key)) if concept else table.get(key)


def r_pauses(s: Signals) -> Finding | None:
    clip = s.get("clip") or {}
    pauses, jumps = clip.get("motion_pauses") or 0, clip.get("motion_jumps") or 0
    if (clip.get("motion") or {}).get("kind") == "continuous" or not pauses + jumps:
        return None
    return {
        "title": "Join the beats into one motion",
        "why": f"The motion holds {pauses} pauses and {jumps} jumps, and every layer has an ease of its own.",
        "changes": _sets(s, motion="continuous"),
        "expect": "The next beat starts before the last one ends, so nothing stops.",
        "confidence": "high",
    }


def r_shows_early(s: Signals) -> Finding | None:
    clip = s.get("clip") or {}
    first, frames = clip.get("b_inside_first"), clip.get("frames") or 0
    ends = [b["window"][1] for b in (clip.get("motion") or {}).get("beats") or [] if b.get("window")]
    if _now(s, "guard") is not False or first is None or not ends or first >= ends[0] * frames:
        return None
    return {
        "title": "Hide the second photo until its beat",
        "why": f"The second photo shows through at frame {first}, and the first beat ends at frame {round(ends[0] * frames)}.",
        "changes": _sets(s, guard=True),
        "expect": "A thing of the second photo appears only when its beat brings it.",
        "confidence": "high",
        "frames": [first, round(ends[0] * frames)],
    }


def r_dissolve_too_fast(s: Signals) -> Finding | None:
    got, seconds = _beat(s, "keyframe_chain"), (s.get("clip") or {}).get("seconds")
    if got is None or not number(seconds):
        return None
    name = got[1]["name"]
    window, times = _now(s, f"{name}.window"), _now(s, f"{name}.times")
    if not isinstance(times, list) or not times or not isinstance(window, list):
        return None
    last = (1 - times[-1]) * (window[1] - window[0]) * seconds
    if last > REFUSED_DISSOLVE_S:
        return None
    rows = {f"{name}.window": [window[0], max(window[1], 0.92)], f"{name}.times": [*times[:-1], min(times[-1], 0.4)]}
    changes = [_change(to_set(k, v), s) for k, v in rows.items()]
    return {
        "title": "Give the last dissolve more time",
        "why": f"The way from the last generated still to the second photo takes {last:.2f} seconds; 0.74 was refused and 1.12 accepted.",
        "changes": [c for c in changes if c["from"] != c["to"]],
        "expect": "The last picture dissolves over a second or so.",
        "confidence": "low",
    }


def r_front_layer(s: Signals) -> Finding | None:
    clip = s.get("clip") or {}
    if not clip.get("quad"):
        return None
    shared, push = _now(s, "front_per_element") is False, _now(s, "parallax_push")
    late = number(push) and push >= 2.5
    if not shared and not late:
        return None
    parts = ["one shared layer holds everything in front"] if shared else []
    parts += [f"the front starts {push:g} times its way outside the frame"] if late else []
    values = ({"front_per_element": True} if shared else {}) | ({"parallax_push": 1.5} if late else {})
    return {
        "title": "Bring the front in thing by thing",
        "why": f"{' and '.join(parts)}, so it slides over the people behind it.".capitalize(),
        "changes": _sets(s, **values),
        "expect": "Each thing in front moves by its own depth and arrives earlier.",
        "confidence": "high" if shared else "medium",
    }


def r_square_sky(s: Signals) -> Finding | None:
    if _now(s, "sky.shape") != "frame":
        return None
    return {
        "title": "Let the sky leave as a ring",
        "why": "The sky gives way in the shape of the frame, which you saw as a blurred square.",
        "changes": _sets(s, sky__shape="radial"),
        "expect": "The sky clears round the light.",
        "confidence": "high",
    }


def r_ring_round_light(s: Signals) -> Finding | None:
    ring = (s.get("clip") or {}).get("halo_ring_max")
    if not number(ring) or ring < REFUSED_RING or _now(s, "sky.shape") == "radial_out":
        return None
    return {
        "title": "Take the ring off the light",
        "why": f"A ring round the light stands out by {ring:g} levels; the clip whose ring you named read {REFUSED_RING}.",
        "changes": _sets(s, sky__shape="radial_out", sky__out_border=False),
        "expect": "The sky leaves outward from the light. No clip with this setting has your grade yet.",
        "confidence": "low",
    }


def r_light_misses(s: Signals) -> Finding | None:
    got = _beat(s, "recede")
    rows = [r for r in (s.get("clip") or {}).get("layers") or [] if r.get("by") == "recede"]
    if got is None or not rows or rows[0].get("end_blob"):
        return None
    return {
        "title": "Land on the shape of the second light",
        "why": "The light shrinks to a fixed circle, and the clip's numbers name no shape of the second light.",
        "changes": [_change(to_set(f"{got[1]['name']}.end_shape", "b_blob"), s)],
        "expect": "The light ends on the second one by its centre and its shape.",
        "confidence": "medium",
    }


def r_smeared_front(s: Signals) -> Finding | None:
    margin = _now(s, "front_margin")
    if not (s.get("clip") or {}).get("quad") or not number(margin) or margin >= 0.3:
        return None
    return {
        "title": "Leave the walls out of the front",
        "why": f"A thing counts as in front from a depth margin of {margin:g}; the accepted clip had 0.3, and at 0.05 a wall left a smear.",
        "changes": _sets(s, front_margin=0.3),
        "expect": "Only what clearly stands nearer covers the first photo.",
        "confidence": "medium",
    }


# ------------------------------------------------------------------ the rules: a before and an after


def r_wrong_plane(s: Signals) -> Finding | None:
    """The bar is views/align.py's SUBJECT_FLOOR. It fires on a correct fit too, where the painted thing lies in the
    plane of what stands round it (STUDIO.md section 14: 0 of 481 points), so it is advice and never calls the fit
    wrong."""
    r = s.get("reveal") or {}
    share = r.get("on_subject")
    if share is None or share >= 0.1 or r.get("mode") == "surface":
        return None
    change = to_knob("align", "mode", "surface") | {"from": r.get("mode")}
    return {
        "title": "Try the fit on the subject's own surface",
        "why": f"{round(100 * share)} % of the {r.get('points')} matched points lie inside your outline, so the fit rests on what stands round the subject.",
        "changes": [change],
        "expect": "A second alignment to compare: check the subject's edges under the slider in both.",
        "confidence": "low",
    }


def r_after_is_cut(s: Signals) -> Finding | None:
    if ((s.get("clip") or {}).get("knobs") or {}).get("frame") != "before":
        return None
    return {
        "title": "Keep the after photo whole",
        "why": "The clip keeps the frame of the before photo, so parts of the after photo are cut.",
        "changes": [_change(to_knob("render", "frame", "after"), s)],
        "expect": "The after photo shows its full frame, text and credit included.",
        "confidence": "medium",
    }


RULES: dict[str, Rule] = {
    "p2": r_frame_edges,
    "p3": r_flat_card,
    "p4": r_too_slow,
    "p12": r_seen_twice,
    "p_preset": r_preset_on_strangers,
    "p28": r_pauses,
    "p29": r_shows_early,
    "p31": r_dissolve_too_fast,
    "p32": r_front_layer,
    "p34": r_square_sky,
    "p35": r_ring_round_light,
    "p38": r_light_misses,
    "p41": r_smeared_front,
    "p52": r_wrong_plane,
    "p53": r_after_is_cut,
    "l1": r_inner_holds,
    "l6": r_chain_stalls,
    "l7": r_leg_starts_late,
    "l8": r_lands_with_a_jump,
    "l10": r_breath_freezes,
    "l12": r_big_move_doubles,
    "l17": r_fades_between_photos,
    "l22": r_squeezed_to_a_beam,
    "l23": r_flies_across,
    "l24": r_rises,
    "l28": r_cells,
    "l29": r_pictures_drift,
    "l30": r_wipe_direction,
    "l31": r_shiny_tube,
    "l32": r_smudge_ahead,
    "l34": r_blurred_wipe,
    "l35": r_object_shifts,
}
"""The rows whose sign the job's files can show, each with the function that reads it."""
