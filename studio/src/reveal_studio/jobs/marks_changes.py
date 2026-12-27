"""What the marks of a job would set: changes in the shape of jobs/changes.py with `by: "marks"`, and notes in plain
words. Nothing is applied here. The page shows them, and his "use them" posts them to work/changes.

  {"changes": [...], "notes": [{"text", "marks": [ids], "used"}], "annotations": [...] | null}

- A pair: two marks of one colour that say "becomes" give the render's `anchors` five matched points: the centre, and
  the ends of the longer and the shorter axis. Three points on one line would crush the picture onto that line, so the
  second axis is never left out. "must not move" gives points that keep their place.
- A loop: the same two marks on two neighbouring stills give the step between them its `leg_anchors`, with the picture's
  border held; a colour on one of the two stills slides out of the frame or in. "must not move" gives the registration's
  `lock_window` a box, "only this changes" gives a step a `local` box.
- An align job: its outline and its boxes live in annotations.json and in no setting, so `annotations` is the whole new
  list for POST /annotations, and the match goes to `surface` as a change.
- A directed clip reads the marks through its layer table; they set nothing here.

Matched points can fold the picture over itself. Each set is measured by the test loop_pin.py runs (select_region.py
`fold`), from the strictest set to the loosest, and the first that stays under FOLD_CAP is taken; a note says its
share.
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.annotations import load as load_annotations
from reveal_studio.jobs.changes import same
from reveal_studio.jobs.marks import known_sizes, load, on_photo, run_child
from reveal_studio.jobs.marks_space import Still, anchors_text, covers, still_on
from reveal_studio.jobs.store import prep_dir
from reveal_studio.jobs.work import effective
from reveal_studio.registry.affects import STILL_PRESETS
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.marks import BECOMES, KEEP, LOOK, MEANINGS, ONLY_THIS, STILL, SUBJECT

Sizes = list[list[int] | None]
P = tuple[float, float]
Row = tuple[P, P]
"""A matched point, both ends in canvas px."""
Move = Callable[[Sequence[float]], P]

FOLD_CAP = 0.01
SLIDE_CAP = 0.08
"""The share of the picture that may fold, of loop_pin.py's `fold_cap` and `slide_fold_cap`."""
TURN_LIMIT = 0.01
"""No set of points is offered that turns more of the picture over than this. A place that is pressed together without
turning over (a determinant under 0.15) is allowed above FOLD_CAP when no set does better, and the note says how
much."""
SOFT_GAINS = (1.0, 0.8, 0.6, 0.45, 0.3)
SLIDE_GAINS = (1.0, 0.85, 0.7, 0.55, 0.4)
SOFT_SIGMA = 110
"""px of the prep's canvas (e_recipes_loops.md, section G)."""
ALIKE_MOVE = 300 / 1770
"""One thing, seen twice, moves at most this share of the canvas's long side: loop_pin.py's `like_move` of 300 px."""
"""The pair presets that move nothing (transitions.py iter_frames)."""
WHOLE = 0.9
"""A mark over more of the photo than this is the photo itself."""
CORNERS = 24
"""The most corners an outline for the surface match gets."""


class _Out:
    """The answer while it is being built."""

    def __init__(self) -> None:
        self.changes: list[Json] = []
        self.notes: list[Json] = []
        self.annotations: list[Json] | None = None

    def note(self, text: str, marks: Sequence[Json] = (), used: bool = False) -> None:
        self.notes.append({"text": text, "marks": [m["id"] for m in marks], "used": used})

    def say(self, key: str, marks: Sequence[Json] = ()) -> None:
        self.note(str(HINTS[key]["what"]), marks)

    def change(self, where: Json, old: Any, new: Any, why: str, marks: Sequence[Json]) -> None:
        """One change with its note; a value that stands already is a note only."""
        self.note(why if not same(old, new) else f"{why} It is set already.", marks, used=True)
        if not same(old, new):
            self.changes.append({**where, "from": old, "to": new, "why": why, "by": "marks", "mark": marks[0]["id"]})


def changes_from_marks(settings: Settings, d: Path, job: Json, sizes: Sizes | None = None) -> Json:
    """The changes the present marks ask for. `sizes` are the photos' [w, h] when the caller has measured them; without
    it only the sizes some file of the job states are known."""
    out = _Out()
    marks = load(settings, d, job)
    if not marks:
        out.say("marks.none")
    marks = _of_use(out, marks, str(job["flow"]))
    if marks:
        build = {"pair": _pair, "loop": _loop, "align": _align}.get(str(job["flow"]))
        if build is None:
            out.say("marks.director", marks)
        else:
            build(settings, d, job, marks, sizes or known_sizes(settings, d, job), out)
    return {"changes": out.changes, "notes": out.notes, "annotations": out.annotations}


def _of_use(out: _Out, marks: list[Json], flow: str) -> list[Json]:
    """The marks a setting of this flow can come from; each of the others gets its reason."""
    reads = {m["id"] for m in MEANINGS if flow in m["flows"]}
    left = []
    for m in marks:
        if m["stale"]:
            out.say("marks.stale", [m])
        elif m["meaning"] == LOOK:
            out.say("marks.look", [m])
        elif not on_photo(m):
            out.say("marks.on_frame", [m])
        elif m["meaning"] not in reads:
            out.say("marks.no_flow", [m])
        else:
            left.append(m)
    return left


def _names(marks: Sequence[Json]) -> str:
    """How a note calls the marks: "the red mark", "the red and blue marks"."""
    colours = list(dict.fromkeys(m["colour"] for m in marks))
    text = colours[0] if len(colours) == 1 else f"{', '.join(colours[:-1])} and {colours[-1]}"
    return f"the {text} mark{'s' if len(marks) > 1 else ''}"


# ------------------------------------------------------------------ points from two regions, in canvas px


def _box(m: Json, to: Move) -> tuple[float, float, float, float]:
    """The region's bounding box on the canvas, from its robust extremes."""
    p = m["points"]
    return to(p["left"])[0], to(p["top"])[1], to(p["right"])[0], to(p["bottom"])[1]


def _cross(m: Json, to: Move) -> list[P]:
    """The centre and the middle of the box's four sides, seen from the centre."""
    x0, y0, x1, y1 = _box(m, to)
    cx, cy = to(m["points"]["centroid"])
    return [(cx, cy), (x0, cy), (x1, cy), (cx, y0), (cx, y1)]


def _axis(m: Json, to: Move, name: str) -> tuple[tuple[P, P], float, float]:
    """An axis's two ends, its length and its direction in radians."""
    a, b = (to(p) for p in m["points"][name])
    return (a, b), math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0])


def _sized(ma: Json, ta: Move, mb: Json, tb: Move) -> list[Row]:
    """Five matched points that carry the place, the size and the lean of one region onto the other. Two regions
    that are both clearly longer one way, and lean the same way within 30 degrees, are matched along their axes; any
    other two by their boxes, so a round thing never spins."""
    la, lb = _axis(ma, ta, "long"), _axis(mb, tb, "long")
    sa, sb = _axis(ma, ta, "short"), _axis(mb, tb, "short")
    turn = abs((la[2] - lb[2] + math.pi / 2) % math.pi - math.pi / 2)  # between two lines, whichever way they point
    if la[1] < 1.25 * sa[1] or lb[1] < 1.25 * sb[1] or turn > math.radians(30):
        return list(zip(_cross(ma, ta), _cross(mb, tb), strict=True))
    rows = [(ta(ma["points"]["centroid"]), tb(mb["points"]["centroid"]))]
    for (a, _, at), (b, _, bt) in ((la, lb), (sa, sb)):
        rows += zip(a, b if math.cos(at - bt) >= 0 else b[::-1], strict=True)  # the same end of both
    return rows


def _moved(ma: Json, ta: Move, mb: Json, tb: Move) -> list[Row]:
    """The same five places of the first region, moved as the centre moves: the place changes, the size stays."""
    here, there = ta(ma["points"]["centroid"]), tb(mb["points"]["centroid"])
    dx, dy = there[0] - here[0], there[1] - here[1]
    return [(p, (p[0] + dx, p[1] + dy)) for p in _cross(ma, ta)]


def _outline(ma: Json, ta: Move, mb: Json, tb: Move) -> list[Row]:
    """One thing seen twice, by loop_pin.py's five points: the two sides at the height of its centre, the top above the
    middle, and two points on the line it stands on. They come from the box and not from the edge itself, whose
    outermost pixel jumps along it from photo to photo."""

    def five(m: Json, to: Move) -> list[P]:
        x0, y0, x1, y1 = _box(m, to)
        cy, cx, w = to(m["points"]["centroid"])[1], (x0 + x1) / 2, x1 - x0
        return [(x0, cy), (x1, cy), (cx, y0), (cx - 0.3 * w, y1), (cx + 0.3 * w, y1)]

    return list(zip(five(ma, ta), five(mb, tb), strict=True))


def _ring(m: Json, to: Move) -> list[P]:
    """The centre and eight points round the region, a little outside it."""
    x0, y0, x1, y1 = _box(m, to)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) * 0.62 + 2, (y1 - y0) * 0.62 + 2
    turn = [k * math.pi / 4 for k in range(8)]
    return [(cx, cy), *((cx + rx * math.cos(t), cy + ry * math.sin(t)) for t in turn)]


def _four(rows: Sequence[Row]) -> list[list[float]]:
    return [[round(float(v), 1) for v in (*a, *b)] for a, b in rows]


def _share(v: float) -> str:
    return "nowhere" if v < 0.0005 else f"on {v:.1%} of its area"


def _first_flat(
    settings: Settings, canvas: Sequence[int], entries: list[Json], cap: float, falloff: float = 0
) -> tuple[int, float, bool]:
    """Which of the sets of points to take: the first that folds the picture no more than `cap`, else the one that turns
    least of it over and then folds it least; its fold share, and whether it may be offered at all."""
    asked = {"canvas": list(canvas), "entries": entries, "falloff": falloff}
    got = run_child(settings, "fold", asked)[0]["entries"]
    ok = [i for i, g in enumerate(got) if g["fold_share"] <= cap]
    i = ok[0] if ok else min(range(len(got)), key=lambda k: (got[k]["turned_share"], got[k]["fold_share"]))
    return i, float(got[i]["fold_share"]), got[i]["turned_share"] <= TURN_LIMIT


# ------------------------------------------------------------------ a pair


Placed = tuple[Row, int | None]
"""A matched point of a pair, and the photo it was read on when it only keeps its place (0 for A, 1 for B)."""


def _pair(settings: Settings, d: Path, job: Json, marks: list[Json], sizes: Sizes, out: _Out) -> None:
    if len(sizes) != 2 or sizes[0] is None or sizes[1] is None:
        out.say("marks.unread_photo", marks)
        return
    knobs = effective(settings, d, job)["knobs"]["render"]
    on = covers(sizes[0], sizes[1], int(knobs["draft"] or knobs["max_long"]), str(knobs["canvas"]))
    pairs, stay, held = _matched(marks, out)
    used = [m for p in pairs + stay for m in p] + held
    if not used:
        return
    ways = _pair_ways(pairs, stay, held, [c.to_canvas for c in on])
    asked: list[Json] = [{"pairs": _four([r for r, _ in w])} for w in ways]
    i, folds, fits = _first_flat(settings, on[0].size, asked, FOLD_CAP, float(knobs["anchor_falloff"]))
    if not fits:
        out.note(
            f"The points of {_names(used)} would fold the picture {_share(folds)}, so they set nothing. The regions "
            "cross or lie too far apart: mark fewer of them.",
            used,
        )
        return
    # back into the photos' own pixels: the run lays them on its own canvas (marks_space.anchors_for_run)
    images = [
        {"w": s[0], "h": s[1], "sha256": str(r.get("sha256"))}
        for s, r in zip((sizes[0], sizes[1]), job["inputs"], strict=True)
    ]
    rows = [
        (None if side == 1 else on[0].to_photo(a), None if side == 0 else on[1].to_photo(b)) for (a, b), side in ways[i]
    ]
    said, moving = [], 5 * len(pairs)
    if pairs:
        what = "place and size" if i % 2 == 0 else "place alone, since the sizes would fold the picture"
        said.append(f"{_names([m for p in pairs for m in p])} on both photos give {moving} matched points ({what})")
    if len(rows) > moving:
        still = _names([m for p in stay for m in p] + held)
        said.append(f"{still} give {len(rows) - moving} points that keep their place")
    why = _cap(f"{'; '.join(said)}. They fold the picture {_share(folds)}.")
    where = {"target": "knob", "stage": "render", "key": "anchors"}
    out.change(where, knobs["anchors"], anchors_text(images, rows), why, used)
    if knobs["preset"] in STILL_PRESETS:
        out.note(
            f"The preset {knobs['preset']} moves nothing, so matched points do not show in it. "
            "Choose morph, flow-dissolve or snap-morph.",
            used,
        )


def _matched(marks: list[Json], out: _Out) -> tuple[list[tuple[Json, Json]], list[tuple[Json, Json]], list[Json]]:
    """The colours that stand on both photos and become one another, those on both that must not move, and the marks on
    one photo that must not move; the reason for each of the others. A photo marked whole has no place that a
    morph could move."""
    whole = [m for m in marks if m["area_share"] > WHOLE]
    if whole:
        out.say("marks.whole_pair", whole)
    side = [{m["colour"]: m for m in marks if m["on"]["index"] == i} for i in (0, 1)]
    both = [(a, side[1][c]) for c, a in side[0].items() if c in side[1]]
    alone = [m for i in (0, 1) for c, m in side[i].items() if c not in side[1 - i]]
    lost = [m for m in alone if m["meaning"] == BECOMES and m not in whole]
    if lost:
        out.say("marks.pair_alone", lost)
    both = [p for p in both if p[0] not in whole and p[1] not in whole]
    stay = [p for p in both if p[0]["meaning"] == p[1]["meaning"] == STILL]
    return [p for p in both if p not in stay], stay, [m for m in alone if m["meaning"] == STILL and m not in whole]


def _pair_ways(
    pairs: list[tuple[Json, Json]], stay: list[tuple[Json, Json]], held: list[Json], to: list[Move]
) -> list[list[Placed]]:
    """The ways to take the marks, the strictest first: the matched regions by place and size, then by place alone; the
    regions that keep their place by a ring of points, then by their centre. An even one carries the sizes. A region
    marked still on both photos goes from where it stands in A to where it stands in B: its own place in each."""
    out: list[list[Placed]] = []
    for n in (9, 1):
        ring: list[Placed] = [((p, p), i) for m in held for i in [m["on"]["index"]] for p in _ring(m, to[i])[:n]]
        for how in (_sized, _moved):
            rows: list[Placed] = [(r, None) for a, b in pairs for r in how(a, to[0], b, to[1])]
            rows += [(r, None) for a, b in stay for r in _sized(a, to[0], b, to[1])]
            out.append(rows + ring)
    return [w for w in out if len(w) >= 3]


# ------------------------------------------------------------------ a loop


def _loop(settings: Settings, d: Path, job: Json, marks: list[Json], sizes: Sizes, out: _Out) -> None:
    prep = read_json(prep_dir(settings, job) / "prep.json")
    if not isinstance(prep, dict):
        out.say("marks.no_prep", marks)
        return
    stills = {i: s for i in range(len(sizes)) if (s := still_on(prep, i)) is not None}
    lost = [m for m in marks if m["on"]["index"] not in stills]
    if lost:
        out.say("marks.no_map", lost)
    marks = [m for m in marks if m not in lost]
    if not marks:
        return
    state = effective(settings, d, job)
    boxes_moved = _lock(marks, stills, prep, state["knobs"]["registration"], out)
    plan = state["plan"]
    rest = [m for m in marks if m["meaning"] != STILL]
    if not rest:
        return
    if plan is None:
        out.say("marks.no_plan", rest)
        return
    used: set[str] = set()
    at: Any = None
    for k, step in enumerate(plan["timeline"]):
        if "key" in step:
            at = step["key"]
            continue
        knots = [at, *(step.get("through") or []), step["to"]]
        used |= _step(settings, k, step, knots, marks, stills, out)
        at = step["to"]
    idle = [m for m in rest if m["id"] not in used]
    if idle:
        out.say("marks.no_leg", idle)
    if boxes_moved and any(c.get("path", "").endswith("/leg_anchors") for c in out.changes):
        out.say("marks.registration_first", marks)


def _lock(marks: list[Json], stills: dict[int, Still], prep: Json, knobs: Json, out: _Out) -> bool:
    """`--lock-window`: boxes of still 0 at the registration's size, before the crop. A mark on another still is carried
    onto still 0 by the registration of now, which is right to its own error: the box is searched 30 px around."""
    mine = [m for m in marks if m["meaning"] == STILL]
    first = stills.get(0)
    if not mine or first is None:
        return False
    (nw, nh), (w, h) = prep["sources"][0]["native"], prep["sources"][0]["scaled"]
    boxes: list[str] = []
    seen: list[Json] = []
    for m in mine:
        i = m["on"]["index"]
        if any(x["colour"] == m["colour"] for x in seen):  # the same thing on two stills is one box
            continue
        x0, y0, x1, y1 = m["bbox"]
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if i:
            pts = [first.to_photo(stills[i].to_canvas(p)) for p in pts]
        xs, ys = [p[0] * w / nw for p in pts], [p[1] * h / nh for p in pts]
        box = [max(0, round(min(xs))), max(0, round(min(ys))), min(w, round(max(xs))), min(h, round(max(ys)))]
        if box[2] - box[0] < 8 or box[3] - box[1] < 8:
            out.note(f"{_cap(_names([m]))} is too small to hold a place by: a box of 8 px or more is needed.", [m])
            continue
        seen.append(m)
        boxes.append(",".join(map(str, box)))
    if not boxes:
        return False
    n, old = len(boxes), str(knobs["lock_window"])
    held = f"{n} places" if n > 1 else "its place"
    why = f"{_cap(_names(seen))} keep{'s' if len(seen) == 1 else ''} {held} still while the photos are lined up"
    why += "; the boxes set before are replaced." if old and old != ";".join(boxes) else "."
    out.change({"target": "knob", "stage": "registration", "key": "lock_window"}, old, ";".join(boxes), why, seen)
    return old != ";".join(boxes)


def _cap(text: str) -> str:
    return text[0].upper() + text[1:]


def _step(
    settings: Settings, k: int, step: Json, knots: list[Any], marks: list[Json], stills: dict[int, Still], out: _Out
) -> set[str]:
    """The changes of one step of the plan; the ids of the marks it took."""
    legs = list(itertools.pairwise(knots))
    on = [[m for m in marks if m["on"]["index"] in leg and m["meaning"] == BECOMES] for leg in legs]
    only = [m for m in marks if m["meaning"] == ONLY_THIS and m["on"]["index"] in (knots[0], knots[-1])]
    rife = step.get("method", "rife") == "rife"
    if not any(on) and not only:
        return set()
    if not rife:
        touched = list({m["id"]: m for ms in [*on, only] for m in ms}.values())
        out.note(
            f"Step {k} is a {step['method']}, which reads no marks. Set its method to rife to use them there.", touched
        )
        return {m["id"] for m in touched}
    took: set[str] = set()
    if any(on):
        took |= _legs(settings, k, step, legs, on, marks, stills, out)
    if only:
        took |= _local(k, step, only, stills, out, chained=bool(took) or "through" in step)
    return took


def _legs(
    settings: Settings,
    k: int,
    step: Json,
    legs: list[tuple[Any, Any]],
    on: list[list[Json]],
    marks: list[Json],
    stills: dict[int, Still],
    out: _Out,
) -> set[str]:
    held = step.get("leg_anchors")
    entries: list[Any] = list(held) if isinstance(held, list) and len(held) == len(legs) else [None] * len(legs)
    took: list[Json] = []
    said: list[str] = []
    for n, ((i, j), mine) in enumerate(zip(legs, on, strict=True)):
        if i == j or i not in stills or j not in stills or not mine:
            continue
        stay = [m for m in marks if m["meaning"] == STILL]
        got = _leg(settings, mine, stay, (i, j), stills, out)
        if got is not None:
            entries[n], text = got
            said.append(f"from still {i} to still {j}, {text}")
            took += mine
    if not said:
        return {m["id"] for m in marks if any(m in ms for ms in on)}  # each leg has said why
    where = f"/timeline/{k}"
    if "through" not in step:
        why = f"Step {k} reads matched points only when it is a chain; the empty list makes it one and adds no still."
        out.change({"target": "plan", "path": f"{where}/through"}, None, [], why, took)
    lost = [name for name in ("margin", "local") if step.get(name) and "through" not in step]
    why = f"Step {k}: {'; '.join(said)}."
    out.change({"target": "plan", "path": f"{where}/leg_anchors"}, held, entries, why, took)
    if lost:
        out.note(
            f"Step {k} has {' and '.join(lost)}, and a chain does not read {'them' if len(lost) > 1 else 'it'}.", took
        )
    return {m["id"] for m in took}


def _alike(a: Json, ta: Still, b: Json, tb: Still) -> bool:
    """Whether two marks show one thing seen twice, by rule (provisional): the same label, or none on one side; sides
    within a factor of two; a move under ALIKE_MOVE of the canvas's long side."""
    if a["label"] and b["label"] and a["label"].lower() != b["label"].lower():
        return False
    (ax0, ay0, ax1, ay1), (bx0, by0, bx1, by1) = _box(a, ta.to_canvas), _box(b, tb.to_canvas)
    sides = ((ax1 - ax0, bx1 - bx0), (ay1 - ay0, by1 - by0))
    near = math.dist(ta.to_canvas(a["points"]["centroid"]), tb.to_canvas(b["points"]["centroid"]))
    return near <= ALIKE_MOVE * max(ta.size) and all(0.5 <= x / max(y, 1e-6) <= 2 for x, y in sides)


def _leg(
    settings: Settings, mine: list[Json], stay: list[Json], leg: tuple[int, int], stills: dict[int, Still], out: _Out
) -> tuple[Json, str] | None:
    """One leg's `leg_anchors` entry and what to say of it: the matched regions exact while they do not fold, else
    followed on average; the border and the regions that must not move held in place; a colour on one still only slides
    out of the frame, or in."""
    i, j = leg
    at = {k: {m["colour"]: m for m in mine if m["on"]["index"] == k} for k in leg}
    match = [(m, at[j][c]) for c, m in at[i].items() if c in at[j]]
    ways = _leg_ways(match, _held(stay, stills, stills[i].size), stills[i], stills[j])
    pick, folds, fits = _first_flat(settings, stills[i].size, [e for _, e in ways], FOLD_CAP)
    exact, entry = ways[pick]
    if not fits:
        out.note(
            f"From still {i} to still {j} the points of {_names(mine)} would fold the picture {_share(folds)}, so they "
            "set nothing there. The regions cross or lie too far apart.",
            mine,
        )
        return None
    said = []
    if match:
        how = "matched points" if exact else "points followed on average"
        said.append(f"{_names([m for p in match for m in p])} give {5 * len(match)} {how}")
    alone = [m for m in mine if m["colour"] not in at[i].keys() & at[j].keys()]
    entry, slid = _slides(settings, entry, alone, match, leg, stills, out)
    for k, way in ((i, "out of the frame"), (j, "into it")):
        go = [m for m in slid if m["on"]["index"] == k]
        said += [f"{_names(go)} slide{'' if len(go) > 1 else 's'} {way}"] if go else []
    return (entry, f"{', '.join(said)}; the picture folds {_share(folds)}") if said else None


def _held(stay: list[Json], stills: dict[int, Still], size: tuple[int, int]) -> list[Row]:
    """The rows that keep their place in a leg: the canvas's border, and a ring round each thing that must not move, by
    the still it was painted on."""
    W, H = size
    border = [(x, y) for x in (0.0, W / 2, W - 1.0) for y in (0.0, H / 2, H - 1.0) if (x, y) != (W / 2, H / 2)]
    things = {m["colour"]: m for m in stay if m["on"]["index"] in stills}.values()
    rings = [p for m in things for p in _ring(m, stills[m["on"]["index"]].to_canvas)]
    return [(p, p) for p in border + [p for p in rings if 0 <= p[0] < W and 0 <= p[1] < H]]


def _leg_ways(match: list[tuple[Json, Json]], hold: list[Row], a: Still, b: Still) -> list[tuple[bool, Json]]:
    """The ways to take a leg's matched regions, the strictest first, each with whether it holds exact points: one thing
    seen twice exactly, by its outline, then by its place and size, and two unlike things on average; last, all of them
    on average. What is followed on average is tried at a falling gain."""
    alike = [p for p in match if _alike(p[0], a, p[1], b)]
    unlike = [p for p in match if p not in alike]

    def rows(how: Callable[[Json, Move, Json, Move], list[Row]], pairs: list[tuple[Json, Json]]) -> list[Row]:
        return [r for m, x in pairs for r in how(m, a.to_canvas, x, b.to_canvas)]

    out: list[tuple[bool, Json]] = []
    for exact, soft in (
        (rows(_outline, alike), rows(_sized, unlike)),
        (rows(_sized, alike), rows(_sized, unlike)),
        ([], rows(_sized, match)),
    ):
        for gain in SOFT_GAINS if soft else (1.0,):
            e: Json = {"pairs": _four(exact + hold)}
            out.append((bool(exact), e | ({"soft": _four(soft), "sigma": SOFT_SIGMA, "gain": gain} if soft else {})))
    return out


def _beside(p: P, box: Sequence[float]) -> bool:
    """Whether a point lies on a region or a little beside it: inside the ellipse of its box, a quarter larger."""
    x0, y0, x1, y1 = box
    rx, ry = max(1.0, (x1 - x0) * 0.62), max(1.0, (y1 - y0) * 0.62)
    return ((p[0] - (x0 + x1) / 2) / rx) ** 2 + ((p[1] - (y0 + y1) / 2) / ry) ** 2 < 1


def _slides(
    settings: Settings,
    best: Json,
    alone: list[Json],
    match: list[tuple[Json, Json]],
    leg: tuple[int, int],
    stills: dict[int, Still],
    out: _Out,
) -> tuple[Json, list[Json]]:
    """The entry with `soft_a` and `soft_b` rows for the colours that stand on one of the two stills only: each goes
    through the nearest of the left, the right and the top edge, and is past it before the leg ends (loop_pin.py's
    `out_of_frame`). A region on or beside a matched one stays where it is: it would drag that one's edge along."""
    i, j = leg
    W, H = stills[i].size
    rows: dict[str, list[list[float]]] = {"soft_a": [], "soft_b": []}
    slid = []
    for m in alone:
        s = stills[m["on"]["index"]]
        x0, y0, x1, y1 = _box(m, s.to_canvas)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(_beside((cx, cy), _box(x, stills[x["on"]["index"]].to_canvas)) for p in match for x in p):
            out.note(f"{_cap(_names([m]))} lies on a matched region, so it stays there and fades.", [m])
            continue
        ways = {(-1, 0): cx + (x1 - x0) / 2, (1, 0): W - 1 - cx + (x1 - x0) / 2, (0, -1): cy + (y1 - y0) / 2}
        (dx, dy), far = min(ways.items(), key=lambda w: w[1])
        key = "soft_a" if m["on"]["index"] == i else "soft_b"
        rows[key] += [
            [round(v, 1) for v in (x, y, x + dx * far / 0.7, y + dy * far / 0.7)]
            for x, y in _cross(m, s.to_canvas)
            if 0 <= x < W and 0 <= y < H
        ]
        slid.append(m)
    if not slid:
        return best, []
    tried = [
        {**best, "sigma": SOFT_SIGMA, **{k: v for k, v in rows.items() if v}, "gain_slide": g} for g in SLIDE_GAINS
    ]
    pick, folds, _fits = _first_flat(settings, (W, H), tried, SLIDE_CAP)
    best = tried[pick]
    if folds > SLIDE_CAP:
        out.note(
            f"What slides from still {i} to still {j} folds the picture {_share(folds)}: look at those frames.", slid
        )
    return best, slid


def _local(k: int, step: Json, only: list[Json], stills: dict[int, Still], out: _Out, chained: bool) -> set[str]:
    """`local` boxes, in shares of the canvas, for the regions that change inside a leg. A box he set elsewhere stays;
    one that lies on the same place is replaced."""
    if chained:
        out.note(f"Step {k} is a chain, which reads no box of its own: {_names(only)} set nothing there.", only)
        return {m["id"] for m in only}
    old = step.get("local") or []
    boxes = []
    for m in only:
        s = stills[m["on"]["index"]]
        x0, y0, x1, y1 = _box(m, s.to_canvas)
        w, h = s.size
        pad = 0.01
        box = [x0 / w - pad, y0 / h - pad, x1 / w + pad, y1 / h + pad]
        boxes.append([round(min(1.0, max(0.0, v)), 3) for v in box])
    kept = [r for r in old if not any(_overlap(r["box"], b) > 0.3 for b in boxes)]
    new = [*kept, *({"box": b, "ease": "snap", "feather": 0.01} for b in boxes)]
    verb = "changes" if len(only) == 1 else "change"
    why = f"Step {k}: {_names(only)} {verb} on a faster curve than the rest of the picture."
    out.change({"target": "plan", "path": f"/timeline/{k}/local"}, step.get("local"), new, why, only)
    return {m["id"] for m in only}


def _overlap(a: Sequence[float], b: Sequence[float]) -> float:
    """The overlap of two boxes, over their union."""
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    both = max(0.0, w) * max(0.0, h)
    return both / max(1e-9, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - both)


# ------------------------------------------------------------------ a before and an after


def fewer_corners(pts: Sequence[Sequence[float]], most: int = CORNERS) -> list[list[float]]:
    """The polygon with at most `most` corners: the corner whose triangle with its neighbours is smallest goes first."""
    out = [[float(x), float(y)] for x, y in pts]

    def area(i: int) -> float:
        (ax, ay), (bx, by), (cx, cy) = out[i - 1], out[i], out[(i + 1) % len(out)]
        return abs((bx - ax) * (cy - ay) - (cx - ax) * (by - ay))

    while len(out) > most:
        out.pop(min(range(len(out)), key=area))
    return out


def _align(settings: Settings, d: Path, job: Json, marks: list[Json], sizes: Sizes, out: _Out) -> None:
    good: dict[str, list[Json]] = {}
    for meaning, role, why in ((SUBJECT, "A", "marks.subject_on_before"), (KEEP, "B", "marks.keep_on_after")):
        mine = [m for m in marks if m["meaning"] == meaning]
        good[meaning] = [m for m in mine if m["on"]["role"] == role]
        lost = [m for m in mine if m["on"]["role"] != role]
        if lost:
            out.say(why, lost)
    subjects, keeps = good[SUBJECT], good[KEEP]
    if not subjects and not keeps:
        return
    # his own shapes stay, but for an older outline, since one is read; the ones the marks gave before are made again
    held = [{k: v for k, v in a.items() if k != "stale"} for a in load_annotations(d, job)]
    held = [a for a in held if not str(a["id"]).startswith("mark_")]
    drawn = bool(subjects) and any(a["role"] == "subject" for a in held)
    held = [a for a in held if not (drawn and a["role"] == "subject")]
    if subjects:
        held.append(_subject(settings, d, job, subjects, drawn, out))
    for m in keeps:
        x0, y0, x1, y1 = m["bbox"]
        held.append(_shape(m, "B", "box", "keep", [[x0, y0], [x1, y1]]))
    if keeps:
        text = "gives 1 box" if len(keeps) == 1 else f"give {len(keeps)} boxes"
        out.note(f"{_cap(_names(keeps))} {text} no crop may cut.", keeps, used=True)
    out.annotations = held


def _subject(settings: Settings, d: Path, job: Json, subjects: list[Json], drawn: bool, out: _Out) -> Json:
    """The outline for `--subject` from the newest subject mark, and the change to the match that reads it."""
    m = subjects[-1]
    pts = fewer_corners(m["outline"])
    text = f"{_cap(_names([m]))} gives the subject's outline, {len(pts)} corners"
    out.note(f"{text}{'; it replaces the one drawn before' if drawn else ''}.", [m], used=True)
    if len(subjects) > 1:
        out.note("One outline is read, so the newest mark is taken.", subjects[:-1])
    mode = effective(settings, d, job)["knobs"]["align"]["mode"]
    where = {"target": "knob", "stage": "align", "key": "mode"}
    out.change(where, mode, "surface", str(HINTS["marks.surface"]["what"]), [m])
    return _shape(m, "A", "polygon", "subject", pts)


def _shape(m: Json, still: str, kind: str, role: str, pts: list[Any]) -> Json:
    image = {k: m["image"][k] for k in ("sha256", "w", "h")}
    return {"id": f"mark_{m['id']}", "still": still, "kind": kind, "role": role, "pts": pts, "image": image,
            "label": m["label"], "at": m["at"]}  # fmt: skip
