"""The editor's timeline as data, for every flow (the design note of 2026-12-27, section 7), and the structure edits
of a loop plan. The page draws the model and posts what a handle or an op gives it; every rule stands here, since no
test runs the page's JavaScript.

`timeline_view` answers {flow, fps, frames, seconds, estimated, source, length, ops, tracks, tables}. The tracks are
the clips, the effects, the marks and the measure:
- An item is a bar: `a` is its first frame, `b` the frame after its last one, `select` says which settings the
  properties tab shows, `edit` holds what a hand can do with it. A mark has `a` == `b`.
- A handle (`edit.length`, `edit.start`, `edit.end`, the model's `length`) carries the change of section 2 with `from`
  filled in; the page adds `to` and posts it to work/changes.

Two states meet here. The effective state is the job's base with the pending changes applied (`_effective`). The held
state is what the shown render was made from. When they agree, or no change is pending, the items are the render's own
and their lengths are counted in its frames. With a change pending that the render does not hold, `stale` is true and
the items come from the effective state. With none pending and the two apart, the render is an older one:
`base_differs` is true, its handles are off, and `go_on` names the route that makes this render the base. A render of
some steps alone (`source.part`) is a look at a place of the whole plan: the timeline stays whole, and `offset` says
where the look's first frame stands on it.

`apply_op` is a pure function from a plan to a plan. The rules it carries over from the plan panel's buttons
(web/js/plan.js) are named at each op.
"""

from __future__ import annotations

import copy
import math
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.changes import NO_CURVE, added, curve_fault, curve_points, plan_problems
from reveal_studio.jobs.grades import owner_frames
from reveal_studio.jobs.marks import load as load_marks
from reveal_studio.jobs.marks import on_photo
from reveal_studio.jobs.plans import resolve_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.sequence import GUESS_S
from reveal_studio.jobs.sequence import view as sequence_view
from reveal_studio.jobs.store import prep_dir
from reveal_studio.jobs.work import Working, add_changes, cut_plan, effective, of_stage, read_work, record_of_clip
from reveal_studio.media import overlays
from reveal_studio.media.pair import step_series
from reveal_studio.registry.affects import affects_now
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.ranges import Range, ranges_view
from reveal_studio.registry.schema import GROUPS, METHODS, PLAN_SCHEMA, element_groups
from reveal_studio.registry.sequence import PHOTO_FPS
from reveal_studio.registry.signals import signals_for
from reveal_studio.runner.argv import coerce
from reveal_studio.views.base import render_fps
from reveal_studio.views.director import DEFAULT_END, motion_marks
from reveal_studio.views.measures import STALL_BAR, frame_kinds, stalls_and_jumps
from reveal_studio.views.pair import BASKET, THUMB_SUFFIXES, relation_view
from reveal_studio.views.render import LOOP_FPS
from reveal_studio.views.sequence import OPS as SEQUENCE_OPS
from reveal_studio.views.sequence import behind, joined, sequence_op

EXPORT_FPS = 30
"""reveal.py's CFG video_fps: every clip of the align flow runs at it."""
DIRECTOR_MIN_FRAMES = 3
"""runner/argv_director.py refuses a clip under this many frames."""
DIRECTOR_MAX_S = 10.0
"""Where a drag of a director clip's length ends: the longest clip transitions.py renders. director_render.py states no
limit, and the number field takes a longer one."""
THUMBS = 8
"""The most pictures a chain's bar shows (web/js/plan.js, barStills)."""
GENERATING = ("rife", "teleport", "slide", "rise")
"""The methods whose frames count as in-betweens in a bar's words (web/js/plan.js, GEN_METHODS)."""
PACES: dict[str, Callable[[float], float]] = {
    "linear": lambda t: t,
    "smooth": lambda t: t * t * (3 - 2 * t),
    "snap": lambda t: PACES["smooth"](PACES["smooth"](t)),
    "accel": lambda t: t * t,
    "accel3": lambda t: t * t * t,
    "decel": lambda t: 1 - (1 - t) ** 2,
    "sine": lambda t: 0.5 - 0.5 * math.cos(math.pi * t),
}
"""loop_seq.py's EASES, so the page can draw a leg's present speed; tests/integration/test_curve_script.py compares each
with the script's own."""
EASE_PLACES = 10
"""An ease is drawn as this many straight lines. They stay within 0.01 of it (0.0094 on `snap`, the farthest)."""
NAMING = frozenset({"name", "draft", "plan"})
"""The render knobs that say where a render goes, at what size, and which plan it reads. A draft of the same settings is
no other clip, and the plan is compared by its content."""


# ------------------------------------------------------------------ the two states


@dataclass(frozen=True)
class State:
    """What a clip is made from: the plan (None for a pair and an align job) with its ref, the render knobs, the
    director's `set`."""

    ref: str | None
    plan: Json | None
    knobs: Json
    sets: Json


def _effective(settings: Settings, d: Path, job: Json) -> tuple[State, list[Json]]:
    """The job's effective state and its pending changes (jobs/work.py): the only place this module reads the base
    from."""
    now = effective(settings, d, job)
    return State(now["base"]["plan"], now["plan"], now["knobs"].get("render") or {}, now["set"]), read_work(d)[
        "pending"
    ]


def _held(settings: Settings, d: Path, job: Json, c: Json, rec: Json | None) -> State:
    """What the shown render was made from: its record's knobs, and the plan it read (a loop's folder keeps a copy). A
    render without a record (adopted, or made from the shell) gives the numbers of its own terminal file."""
    flow = str(job.get("flow") or "loop")
    knobs: Json = dict((rec or {}).get("knobs") or {k: c[k] for k in ("seconds", "fps") if c.get(k) is not None})
    ref = knobs.get("plan") or None
    plan = None
    if flow == "loop":
        plan = _authored(read_json(c["dir"] / "plan.json"))
    elif flow in ("director", "sequence") and ref:
        plan = read_json(resolve_plan(settings, d, ref, flow))
    return State(ref, plan, knobs, dict(knobs.get("set") or {}))


READS = {"loop": "registration", "align": "align"}
"""The stage a flow's render takes its input from: a pending change of its settings is in no render yet."""


def _authored(x: Any) -> Any:
    """A copy without the keys that loop_seq.py writes into its own copy of the plan while it renders. They start with
    an underscore: a sheets leg's `_crop`, a parallax's `_ref_depth`."""
    if isinstance(x, dict):
        return {k: _authored(v) for k, v in x.items() if not str(k).startswith("_")}
    return [_authored(v) for v in x] if isinstance(x, list) else x


def _bare(plan: Json | None) -> Json:
    """A plan without what no edit makes: who saved it, the prep folder the runner names, and a slices leg's `n`, which
    the renderer replaces by the count of its schedule."""
    out: Json = {k: v for k, v in _authored(plan or {}).items() if k not in ("provenance", "in")}
    for st in out.get("timeline") or []:
        if isinstance(st, dict) and st.get("method") == "slices":
            st.pop("n", None)
    return out


def _differs(flow: str, now: State, held: State) -> bool:
    """Whether the effective state would make another clip than the render's, its name and its size aside. A knob that
    the record does not hold (an older record, a render made from the shell) counts as equal."""
    if _bare(now.plan) != _bare(held.plan) or now.sets != held.sets:
        return True
    keys = [k["key"] for k in stage_def(flow, "render")["knobs"] if k["key"] not in NAMING | {"set", "max_long"}]
    if flow == "director":  # an empty concept is the plan's first
        keys.remove("concept")
        if _concept(now)[1].get("id") != _concept(held)[1].get("id"):
            return True
    return any(k in held.knobs and held.knobs[k] != now.knobs.get(k) for k in keys)


# ------------------------------------------------------------------ handles


def _handle(change: Json, value: Any, unit: str, row: Range, per: float, low: float, high: float) -> Json:
    """An end that a hand can drag: the change to post, the present value and the drag's limits. `per` is how many
    frames one unit is."""
    return {
        "change": change,
        "value": value,
        "unit": unit,
        "min": low,
        "max": high,
        "step": row["step"],
        "frames_per_unit": per,
    }


def _frames_handle(i: int, key: str, st: Json, value: int, row: Range) -> Json:
    """A hold's or a leg's length. A drag ends at one frame, since a bar of none could not be taken again."""
    change = {"target": "plan", "path": f"/timeline/{i}/{key}", "from": st.get(key)}
    return _handle(change, value, "frames", row, 1, max(1, row["min"]), max(row["max"], value))


def _seconds_handle(value: float, fps: float, row: Range) -> Json:
    change = {"target": "knob", "stage": "render", "key": "seconds", "from": value}
    return _handle(change, value, "seconds", row, fps, row["min"], max(row["max"], value))


def _no_edit() -> Json:
    """The `edit` of an item that a hand cannot change; the flows fill in what theirs can do."""
    off = dict.fromkeys(("remove", "move", "split", "duplicate", "set_method"), False)
    return {"length": None, "start": None, "end": None, **off, "moves": [], "go_on": None}


def _item(iid: str, kind: str, a: int, b: int, label: str, sub: str, select: Json, **more: Any) -> Json:
    base: Json = {"id": iid, "kind": kind, "a": a, "b": b, "lane": 0, "est": False, "label": label, "sub": sub}
    return base | {"thumb": None, "thumbs": [], "select": select, "edit": _no_edit()} | more


def _select(stage: str, pointer: str | None, groups: list[str], keys: list[str]) -> Json:
    """What the properties tab shows for the item: a place in the plan with its schema groups, or the keys of knobs or
    of `--set` rows."""
    return {"stage": stage, "pointer": pointer, "group": groups[0] if groups else None, "groups": groups, "keys": keys}


def _count(n: int, word: str) -> str:
    return f"{n} {word}" + ("" if n == 1 else "s")


# ------------------------------------------------------------------ the loop plan's steps


def plan_steps(plan: Json | None, counts: dict[int, int] | None = None) -> list[Json]:
    """The timeline's steps as {i, st, from, to, a, n, est}: the still before and after the step, its first frame and
    its length. `counts` holds the frames per step of a render; without them the lengths are loop_seq.py's arithmetic as
    the plan panel has it (web/js/plan.js, stepFrames): a cut has none, a rewind and a slices leg only an estimate."""
    out: list[Json] = []
    cur: Any = None
    at = 0
    for i, st in enumerate((plan or {}).get("timeline") or []):
        n, est = _step_frames(st, at) if counts is None else (counts.get(i, 0), False)
        before, cur = cur, st["to"] if "to" in st else st.get("key")
        out.append({"i": i, "st": st, "from": before, "to": cur, "a": at, "n": n, "est": est})
        at += n
    return out


def _method(st: Json) -> str | None:
    """A leg's method (rife when it names none), None for a hold."""
    return str(st.get("method", "rife")) if "to" in st else None


def _whole(st: Json, key: str, default: int) -> int:
    """A frame count as the plan holds it; a value that is no number counts as the default, so a plan saved with one
    still draws (validate_plan accepts it)."""
    v = st.get(key, default)
    return int(v) if isinstance(v, int | float) else default


def _step_frames(st: Json, before: int) -> tuple[int, bool]:
    m = _method(st)
    if m is None:
        return _whole(st, "hold", 1), False
    if m == "cut":
        return 0, False
    if m == "rewind":
        stride, start = max(1, _whole(st, "stride", 3)), _whole(st, "from", 0)
        return max(0, math.ceil((before - start - stride) / stride)), True
    return _whole(st, "n", 0), m == "slices"


def _ease(st: Json) -> str:
    return str(st.get("ease", "linear" if _method(st) == "sheets" else "smooth"))


def _curve(i: int, st: Json) -> Json | None:
    """A leg's speed inside its bar: the plan's `curve` with its two ends (null while the leg runs on its ease), the
    change that replaces or removes it, and the ease as points. None for a step that takes no curve."""
    if _method(st) in (None, *NO_CURVE) or _ease(st) not in PACES:
        return None
    own, pace = st.get("curve"), PACES[_ease(st)]
    places = [k / EASE_PLACES for k in range(EASE_PLACES + 1)]
    return {
        "points": curve_points(own) if own is not None and curve_fault(st) is None else None,
        "change": {"target": "plan", "path": f"/timeline/{i}/curve", "from": own},
        "ease_points": [[u, round(pace(u), 4)] for u in places],
    }


def _step_words(row: Json) -> str:
    """What a bar does: "hold, 12 frames", "8 in-betweens (rife, sine), through 1, 2" (web/js/plan.js, barLabel)."""
    st, m = row["st"], _method(row["st"])
    if m is None:
        return "hold, " + _count(row["n"], "frame")
    if m == "cut":
        return "cut"
    how = [m]
    if m not in ("snap", "rewind"):
        how.append("curve" if st.get("curve") is not None else _ease(st))
    if m == "sheets" and st.get("sheets"):
        how.append(f"{len(st['sheets'])} sheets")
    n = ("≈" if row["est"] else "") + _count(row["n"], "in-between" if m in GENERATING else "frame")
    through = ", through " + ", ".join(str(x) for x in st["through"]) if st.get("through") else ""
    return f"{n} ({', '.join(how)}){through}"


def _step_edit(plan: Json, stills: int, row: Json) -> Json:
    """What a hand can do with a step: the handle of its length, and each op that gives a plan the check takes."""
    st, i, m = row["st"], row["i"], _method(row["st"])
    ranges = ranges_view("loop")
    edit = _no_edit()
    if m is None:
        edit["length"] = _frames_handle(i, "hold", st, row["n"], ranges["timeline[*].hold"])
    elif m not in ("cut", "rewind", "slices"):
        edit["length"] = _frames_handle(i, "n", st, row["n"], ranges["timeline[*].n"])

    def can(op: str, args: Json | None = None) -> bool:
        try:
            apply_op(plan, stills, op, f"t{i}", args or {})
        except StudioError:
            return False
        return True

    moves = [w for w in ("left", "right") if can("move", {"dir": w})]
    return edit | {
        "remove": can("remove"),
        "move": bool(moves),
        "moves": moves,
        "split": can("split"),
        "duplicate": can("duplicate"),
        "set_method": m is not None,
    }


def _lined_up(settings: Settings, job: Json) -> int:
    return sum(1 for p in prep_dir(settings, job).glob("k*.png") if p.stem[1:].isdigit())


# ------------------------------------------------------------------ the clips and the effects, per flow


@dataclass(frozen=True)
class Scene:
    """What a flow's clips are drawn from: the state, and the shown render when the frames are counted in it."""

    settings: Settings
    d: Path
    job: Json
    state: State
    c: Json | None

    @property
    def url(self) -> str:
        return f"/api/jobs/{self.job['id']}"


def _made(fps: float, frames: int, items: list[Json], **more: Any) -> Json:
    base: Json = {"fps": fps, "frames": frames, "items": items, "effects": [], "marks": [], "length": None}
    return base | more


def _frames_per_step(c: Json) -> dict[int, int] | None:
    """The frames each step of a finished render has, from its frames.json; None for one that names no steps."""
    rows = read_json(c["dir"] / "frames.json") or []
    if not rows or not all(isinstance(r, dict) and "step" in r for r in rows):
        return None
    return dict(Counter(int(r["step"]) for r in rows))


def _step_item(s: Scene, plan: Json, row: Json, lined: int, stills: int) -> Json:
    st = row["st"]
    leg = "to" in st
    seen = [row["from"], *(st.get("through") or []), row["to"]] if leg else [row["to"]]
    thumbs = [f"{s.url}/thumb/still/{k}" for k in seen if isinstance(k, int) and 0 <= k < lined][:THUMBS]
    groups = [g for g in element_groups("timeline", st, ["plan"]) if g in GROUPS]
    return _item(
        f"t{row['i']}",
        ("chain" if st.get("through") else "leg") if leg else "hold",
        row["a"],
        row["a"] + row["n"],
        f"still {row['from']} → {row['to']}" if leg else f"still {row['to']}",
        _step_words(row),
        _select("plan", f"/timeline/{row['i']}", groups, []),
        est=row["est"],
        thumb=thumbs[0] if thumbs else None,
        thumbs=thumbs,
        edit=_step_edit(plan, stills, row),
        curve=_curve(row["i"], st),
    )


def loop_clips(s: Scene) -> Json:
    """Holds, legs and chains, each with the pictures of its stills, once they are lined up (barStills' rule)."""
    plan = s.state.plan or {}
    steps = plan_steps(plan, None if s.c is None else _frames_per_step(s.c))
    lined, stills = _lined_up(s.settings, s.job), Working(s.settings, s.d, s.job).stills()
    total = steps[-1]["a"] + steps[-1]["n"] if steps else 0
    asked = s.state.knobs.get("fps") or LOOP_FPS
    fps = asked if s.c is None else render_fps(s.d, s.c, records(s.d), LOOP_FPS)
    items = [_step_item(s, plan, row, lined, stills) for row in steps]
    return _made(fps, total, items, effects=_loop_effects(plan, total))


def _loop_effects(plan: Json, frames: int) -> list[Json]:
    """The plan's effects, each over the whole clip, with its first three numbers (web/js/plan.js, fxLabel)."""
    out = []
    for i, e in enumerate(plan.get("effects") or []):
        kind = str(e.get("kind"))
        numbers = [f"{k} {v}" for k, v in e.items() if isinstance(v, int | float) and not isinstance(v, bool)][:3]
        groups = [g for g in (f"effect.{kind}", "effect") if g in GROUPS]
        select = _select("plan", f"/effects/{i}", groups, [])
        edit = _no_edit() | {"remove": True}
        out.append(_item(f"e{i}", "effect", 0, frames, kind, " · ".join(numbers), select, edit=edit))
    return out


def _knob_keys(flow: str, stage: str) -> list[str]:
    return [k["key"] for k in stage_def(flow, stage)["knobs"]]


def _photo_thumbs(s: Scene) -> list[str | None]:
    """The two photos of a pair as the page can show them: the original's thumbnail, else the relation's own frame of it
    (cv2 reads no HEIC), else none."""
    inputs = s.job.get("inputs") or []
    out: list[str | None] = [
        f"{s.url}/thumb/raw/{i}" if Path(str(p.get("name", ""))).suffix.lower() in THUMB_SUFFIXES else None
        for i, p in enumerate(inputs[:2])
    ]
    if None in out and s.job.get("flow") == "pair":
        rel = relation_view(s.settings, s.d, s.job)
        out = [t or rel.get(k) for t, k in zip(out, ("a_url", "b_url"), strict=False)]
    return out + [None] * (2 - len(out))


def pair_clips(s: Scene) -> Json:
    """Photo A, the transition and photo B. The photos are the clip's first and last frame, so they add none."""
    k = s.state.knobs
    seconds, fps = float(k.get("seconds") or 1.0), float(k.get("fps") or 30.0)
    row = ranges_view("pair")["render.seconds"]
    frames = max(2, round(min(max(seconds, row["min"]), row["max"]) * fps))  # transitions.py, TransitionSpec.n_frames
    if s.c is not None:
        frames = int(s.c.get("frames") or frames)
    thumbs = _photo_thumbs(s)
    length = _seconds_handle(seconds, fps, row)
    names = [str(p.get("name", "")) for p in s.job.get("inputs") or []] + ["", ""]
    items = [
        _item("A", "photo", 0, 0, "photo A", names[0], _select("render", None, [], []), thumb=thumbs[0]),
        _item(
            "tr",
            "transition",
            0,
            frames,
            str(k.get("preset") or "morph"),
            f"{seconds:g} s, {_count(frames, 'frame')}",
            _select("render", None, [], _knob_keys("pair", "render")),
            thumbs=[t for t in thumbs if t],
            edit=_no_edit() | {"length": length},
        ),
        _item("B", "photo", frames, frames, "photo B", names[1], _select("render", None, [], []), thumb=thumbs[1]),
    ]
    return _made(fps, frames, items, length=length)


def _concept(state: State) -> tuple[int, Json]:
    """The concept the render takes, with its place in the plan: the named one, else the first."""
    rows = [(i, c) for i, c in enumerate((state.plan or {}).get("concepts") or []) if isinstance(c, dict)]
    named = state.knobs.get("concept")
    return next((r for r in rows if r[1].get("id") == named), rows[0] if rows else (0, {}))


def _window(state: State, key: str, own: Any) -> list[float]:
    """A window in clip fractions: the `--set` value, else the plan's own."""
    w = state.sets.get(key)
    w = w if isinstance(w, list) and len(w) == 2 else own
    return [float(w[0]), float(w[1])]


def _span(w: list[float], n: int) -> tuple[int, int]:
    """The frames inside a window: frame i stands at i / (n - 1) of the clip, as views/director.frame_tags counts."""
    last = max(n - 1, 0)
    a = min(max(math.ceil(w[0] * last - 1e-9), 0), n)
    return a, max(a, min(math.floor(w[1] * last + 1e-9) + 1, n))


def _window_edit(key: str, w: list[float], n: int) -> Json:
    """The two ends of a window, each stopped one step before the other. A drag of the body posts both."""
    row = ranges_view("director")["set.tr.window"]
    step, per = row["step"], max(n - 1, 1)

    def end(i: int, low: float, high: float) -> Json:
        change = {"target": "set", "stage": "render", "key": f"{key}[{i}]", "from": w[i]}
        return _handle(change, w[i], "share of the clip", row, per, round(low, 4), round(high, 4))

    start = end(0, row["min"], max(row["min"], w[1] - step))
    return _no_edit() | {"start": start, "end": end(1, min(row["max"], w[0] + step), row["max"]), "move": True}


def _beat_keys(name: str, by: str) -> list[str]:
    """The `--set` keys a beat of this kind reads, in the table's order."""
    rows = [r for r in SET_KEYS if r["scope"] == "transform" and not r["readonly"] and by in (r["kinds"] or {})]
    return [f"{name}.{r['key']}" for r in rows]


END_KEYS = ["end_window", "end_kind", "end_band", "end_radius_px", "vacated_first"]


def director_clips(s: Scene) -> Json:
    """The beats of the concept and its end effect. A bar stands where the renderer put the beat (the motion model moves
    a late one earlier, info.json's layers); its handles hold the values the plan or `--set` asks for."""
    ci, concept = _concept(s.state)
    info: Json = (read_json(s.c["dir"] / "info.json") or {}) if s.c is not None else {}
    k = s.state.knobs
    seconds, fps = float(k.get("seconds") or 3.0), float(k.get("fps") or 30)
    n = int(info.get("frames") or round(seconds * fps))
    drawn = {x.get("name"): x["window"] for x in info.get("layers") or [] if isinstance(x, dict) and x.get("window")}
    items, marks = [], []
    for j, t in enumerate(concept.get("transforms") or []):
        name, by = str(t.get("name")), str(t.get("by"))
        w = _window(s.state, f"{name}.window", t.get("window", [0, 1]))
        at = [float(x) for x in drawn.get(name) or w]
        muted = s.state.sets.get(f"{name}.skip", t.get("skip")) is True
        select = _select("render", f"/concepts/{ci}/transforms/{j}", [], _beat_keys(name, by))
        words = by + (", muted" if muted else "") + (", moved by the motion model" if at != w else "")
        edit = _window_edit(f"{name}.window", w, n)
        items.append(_item(f"b{j}", "beat", *_span(at, n), name, words, select, edit=edit, muted=muted, window=w))
        marks += _generated(s, j, t, at, info, n)
    if concept:
        end = concept.get("end_effect") or DEFAULT_END
        w = _window(s.state, "end_window", end.get("window", DEFAULT_END["window"]))
        kind = str(s.state.sets.get("end_kind") or end.get("kind") or DEFAULT_END["kind"])
        select = _select("render", f"/concepts/{ci}/end_effect", [], list(END_KEYS))
        edit = _window_edit("end_window", w, n)
        items.append(_item("end", "effect", *_span(w, n), "end effect", kind, select, edit=edit, window=w))
        camera = _camera_item(concept, info, n)
        items += [camera] if camera else []
    row: Range = {
        "key": "render.seconds",
        "min": round(DIRECTOR_MIN_FRAMES / fps, 3),
        "max": DIRECTOR_MAX_S,
        "step": ranges_view("pair")["render.seconds"]["step"],
        "source": "",
    }
    return _made(fps, n, _stack(items), marks=marks, length=_seconds_handle(seconds, fps, row))


CAMERAS = {"homog": "draws back out of the frame", "sim": "draws back from the light"}
"""What the camera of a directed clip does, by info.json's `camera`."""
HOLDS = {"quad": "homog", "rect": "homog", "disc": "sim"}
"""The camera a concept's container gives its clip (director_render.py `resolve`)."""


def _camera_item(concept: Json, info: Json, n: int) -> Json | None:
    """The camera's own move as a bar: it eases from the first frame to the last one, whatever the beats do. None for a
    clip whose camera stands still. The plan has no window for it, so the bar has no handle."""
    kind = info.get("camera") or HOLDS.get(str((concept.get("container") or {}).get("kind")))
    if kind not in CAMERAS:
        return None
    keys = ["end_scale", "parallax_gain", "parallax_gain_A", "parallax_push"]
    select = _select("render", None, [], keys if kind == "sim" else keys[1:])
    return _item("camera", "camera", 0, n, "the camera", CAMERAS[kind], select)


def _generated(s: Scene, j: int, t: Json, w: list[float], info: Json, n: int) -> list[Json]:
    """The generated stills of a keyframe chain as marks at the moment the chain reaches each one. `times` are shares of
    the beat's window, evenly spread when the plan gives none. Under the motion model a beat starts and ends slowly, so
    the place is an estimate."""
    p = t.get("params") or {}
    stills = [str(x) for x in p.get("keyframes") or []]
    layer: Json = next((x for x in info.get("layers") or [] if x.get("name") == t.get("name")), {})
    times = (layer.get("chain") or {}).get("times") or p.get("times")
    if not isinstance(times, list) or len(times) != len(stills):
        times = [(i + 1) / (len(stills) + 1) for i in range(len(stills))]
    helpers = {h.get("path") for h in s.job.get("helpers") or [] if isinstance(h, dict)}
    out = []
    for i, (path, share) in enumerate(zip(stills, times, strict=True)):
        f = round((w[0] + float(share) * (w[1] - w[0])) * (n - 1))
        mark: Json = {"id": f"g{j}_{i}", "kind": "generated", "a": f, "b": f, "label": Path(path).name, "by": "plan"}
        mark["frame"] = None  # a place in the plan, not a frame of the clip that he marked
        out.append(mark | {"est": True, "thumb": f"{s.url}/file/{path}" if path in helpers else None})
    return out


def _stack(items: list[Json]) -> list[Json]:
    """The row inside the track for each bar: the first row where it covers no earlier one."""
    rows: list[list[Json]] = []
    for it in items:
        lane = next((i for i, row in enumerate(rows) if all(it["a"] >= x["b"] or it["b"] <= x["a"] for x in row)), None)
        if lane is None:
            lane = len(rows)
            rows.append([])
        rows[lane].append(it)
        it["lane"] = lane
    return items


def export_frames(seconds: float) -> int:
    """The frames of an align export (reveal.py, export_video): two holds of 22 % and the change, each of 0.8 s or more
    and each rounded to frames by itself."""
    s = min(12.0, max(2.5, seconds))
    hold = max(0.8, s * 0.22)
    return 2 * round(hold * EXPORT_FPS) + round(max(0.8, s - 2 * hold) * EXPORT_FPS)


def align_clips(s: Scene) -> Json:
    """One clip. A completed export (the stage `finish`) has three clips of a fixed length, so it has no handle."""
    k = s.state.knobs
    done = s.c is not None and s.c.get("stage") == "finish"
    stage = "finish" if done else "render"
    seconds = float(k.get("seconds") or 4.6)
    frames = export_frames(seconds)
    thumb = _photo_thumbs(s)[0]
    if s.c is not None:
        frames = int(step_series(s.d, s.c).get("frames") or frames)
        thumb = f"{s.url}/thumb/render/{s.c['kind']}/{s.c['name']}"
    length = None if done else _seconds_handle(seconds, EXPORT_FPS, ranges_view("align")["render.seconds"])
    label = "completed export" if done else f"{k.get('style') or 'wipe'}, {k.get('aspect') or '4:5'}"
    sub = _count(frames, "frame") if done else f"{seconds:g} s, {_count(frames, 'frame')}"
    select = _select(stage, None, [], _knob_keys("align", stage))
    edit = _no_edit() | {"length": length}
    return _made(
        EXPORT_FPS,
        frames,
        [_item("clip", "clip", 0, frames, label, sub, select, thumb=thumb, edit=edit)],
        length=length,
    )


def _sequence_item(s: Scene, i: int, it: Json, a: int, n: int, fps: float, many: int) -> Json:
    """A photo with the handle of its hold, or a clip with a handle at each end: `in` and `out` count the clip's own
    frames, so one of them is `frames_per_unit` frames of the joined clip."""
    raw: Json = (s.state.plan or {})["items"][i]
    pic = f"{s.url}/file/{it['picture']}" if it["picture"] else None
    moves = [w for w, ok in (("left", i > 0), ("right", i < many - 1)) if ok]
    edit = _no_edit() | {"remove": many > 1, "moves": moves}
    more: Json = {"thumb": pic, "thumbs": [pic] if pic else [], "est": it["n"] is None, "error": it["error"]}
    select = _select("render", None, [], []) | {"item": it["id"]}
    row = ranges_view("sequence")["items[*].hold_s"]

    def handle(key: str, value: Any, unit: str, per: float, low: float, high: float) -> Json:
        change = {"target": "plan", "path": f"/items/{i}/{key}", "from": raw.get(key)}
        return _handle(change, value, unit, row, per, low, high)

    if it["kind"] == "photo":
        held = float(it["hold_s"])
        edit["length"] = handle("hold_s", it["hold_s"], "seconds", fps, row["min"], max(row["max"], held))
        return _item(it["id"], "hold", a, a + n, it["name"], f"photo, {held:g} s", select, edit=edit, **more)
    sub = "not read yet"
    if it["n"] is not None:
        per, last = fps / it["fps"], it["frames"]
        edit["start"] = handle("in", it["in"], "frames", per, 0, it["out"] - 1) | {"step": 1}
        edit["end"] = handle("out", it["out"], "frames", per, it["in"] + 1, last) | {"step": 1}
        sub = f"{it['out'] - it['in']} of {_count(last, 'frame')}, {it['fps']:g} a second"
    return _item(it["id"], "clip", a, a + n, it["name"], it["error"] or sub, select, edit=edit, **more)


def _sequence_joint(j: Json, a: int, n: int, fps: float) -> Json:
    """A joint as a bar as long as its transition, or as a mark of no length for a plain cut. `select.job` is the job
    that makes the transition; its length is a request to that job, so the bar shows the clip's own until one is
    made."""
    edit, c = _no_edit(), j["clip"] or j.get("was")
    seconds = j["asked"] if j["asked"] and j["state"] in ("new", "moved", "length") else c["seconds"] if c else None
    if j["state"] not in ("cut", "none"):
        row = ranges_view("sequence")["joints.*"]
        change = {"target": "plan", "path": f"/joints/{j['id']}", "from": j["asked"]}
        value = round(float(seconds or j["asked"] or GUESS_S), 3)
        edit["length"] = _handle(change, value, "seconds", row, fps, row["min"], max(row["max"], value))
    cut = n == 0
    label = "plain cut" if cut else "transition"
    sub = "" if cut else f"{edit['length']['value']:g} s" + (", kept" if c and c["kept"] else "")
    select = _select("joints", None, [], []) | {"item": j["id"], "job": j["job"]}
    more = {"est": j["est"], "state": j["state"], "why": j["why"], "asked": j["asked"]}
    return _item(j["id"], "cut" if cut else "transition", a, a + n, label, sub, select, edit=edit, **more)


def sequence_clips(s: Scene) -> Json:
    """The items in their order and each joint between its two. A joined clip on screen is counted in its own frames
    (join.json), and the sequence that waits by the line the script counts with (registry/sequence.py count_at)."""
    v = sequence_view(s.settings, s.d, s.job, s.state.plan) if s.state.plan else None
    if v is None:
        return _made(PHOTO_FPS, 0, [])
    fps = float(v["canvas"]["fps"] or PHOTO_FPS)
    parts = joined(s.c) if s.c is not None else None
    items: list[Json] = []
    at = 0

    def length(row: Json) -> int:
        if parts is not None:
            return int((parts.get(row["id"]) or {"frames": 0})["frames"])
        return int(row["n"] if row["n"] is not None else round(GUESS_S * fps))

    for i, it in enumerate(v["items"]):
        items.append(_sequence_item(s, i, it, at, length(it), fps, len(v["items"])))
        at = items[-1]["b"]
        if i < len(v["joints"]):
            items.append(_sequence_joint(v["joints"][i], at, length(v["joints"][i]), fps))
            at = items[-1]["b"]
    return _made(fps, at, items)


CLIPS: dict[str, Callable[[Scene], Json]] = {
    "loop": loop_clips,
    "pair": pair_clips,
    "director": director_clips,
    "align": align_clips,
    "sequence": sequence_clips,
}


# ------------------------------------------------------------------ the measure of the shown render, per flow

GREY_255, GREY_1 = "grey levels, 0 to 255", "grey, 0 to 1"


def _flags(stalls: list[list[int]], jumps: list[int]) -> list[Json]:
    rows = [{"frame": a, "to": b, "kind": "stall"} for a, b in stalls]
    rows += [{"frame": i, "to": i, "kind": "jump"} for i in jumps]
    return sorted(rows, key=lambda r: (r["frame"], r["kind"]))


def _runs(frames: list[int]) -> list[list[int]]:
    """Neighbouring frame numbers as [first, last] runs."""
    out: list[list[int]] = []
    for f in sorted(frames):
        if out and f == out[-1][1] + 1:
            out[-1][1] = f
        else:
            out.append([f, f])
    return out


def _loop_measure(s: Scene, c: Json) -> Json:
    steps = list((read_json(c["dir"] / "measure.json") or {}).get("steps") or [])
    marks = stalls_and_jumps(steps, frame_kinds(read_json(c["dir"] / "frames.json") or []))
    lines = [{"y": STALL_BAR, "label": "stall bar"}]
    return {"series": steps, "unit": GREY_255, "lines": lines, "flags": _flags(marks["stalls"], marks["jumps"])}


def _pair_measure(s: Scene, c: Json) -> Json:
    """The decoded step series with the bar of the largest step and the report's own two numbers, as js/pair.js draws
    them. The pair flow has no rule for a stall or a jump."""
    bar = next(b["at"] for b in BASKET if b["key"] == "flicker.max")
    flicker = ((read_json(c["dir"] / "report.json") or {}).get("quality") or {}).get("flicker") or {}
    lines = [{"y": bar, "label": "flicker max bar"}]
    lines += [{"y": flicker[k], "label": f"flicker {k}"} for k in ("max", "mean") if flicker.get(k) is not None]
    return {"series": step_series(s.d, c).get("steps") or [], "unit": GREY_1, "lines": lines, "flags": []}


def _director_measure(s: Scene, c: Json) -> Json:
    """The decoded step series. The flags are the renderer's own pauses and jumps, read on the motion in px."""
    motion = [float(x) for x in (read_json(c["dir"] / "info.json") or {}).get("motion_px") or []]
    pauses, jumps = motion_marks(motion)
    series = overlays.step_series(s.d, c)
    return {"series": series, "unit": GREY_255, "lines": [], "flags": _flags(_runs(pauses), jumps)}


def _plain_measure(s: Scene, c: Json) -> Json:
    return {"series": step_series(s.d, c).get("steps") or [], "unit": GREY_1, "lines": [], "flags": []}


MEASURES: dict[str, Callable[[Scene, Json], Json]] = {
    "loop": _loop_measure,
    "pair": _pair_measure,
    "director": _director_measure,
    "align": _plain_measure,
    "sequence": _plain_measure,
}


def _measure_track(s: Scene, flow: str, c: Json | None, stale: bool) -> Json:
    """The step track: value i is the change from frame i to frame i + 1 of the shown render, whose own frame count
    stands beside it, since a stale timeline has another one."""
    got: Json = {"series": [], "unit": GREY_255 if flow in ("loop", "director") else GREY_1, "lines": [], "flags": []}
    if c is not None:
        got = MEASURES[flow](s, c)
    frames = len(got["series"]) + 1 if got["series"] else 0
    return {"id": "measure", "title": "step", "pairwise": True, "dim": stale, "frames": frames, **got}


# ------------------------------------------------------------------ the model


def _same_step(a: Json, b: Json) -> bool:
    return (a.get("key"), a.get("to"), "to" in a) == (b.get("key"), b.get("to"), "to" in b)


def _step_of(i: int, held: list[Json], now: list[Json]) -> int | None:
    """Where the held plan's step i stands in the plan of now: counted from the front while the steps before it are the
    same, else from the back; None for a step inside the part that changed."""
    front = next((k for k, (a, b) in enumerate(zip(held, now, strict=False)) if not _same_step(a, b)), None)
    front = min(len(held), len(now)) if front is None else front
    if i < front:
        return i
    back = len(now) - (len(held) - i)
    same = all(_same_step(a, b) for a, b in zip(held[i:], now[max(back, 0) :], strict=False))
    return back if back >= front and same else None


def _stands(f: int, shown: Shown, now: State, frames: int) -> int:
    """Where frame `f` of the shown clip stands on the timeline that is drawn. The two are one while the timeline is the
    clip's own. With a change waiting, a loop's frame keeps its place inside its step, and any other clip's its share
    of the length."""
    if shown.part is not None:
        return f + int(shown.part["offset"] or 0)
    if shown.draws or shown.c is None:
        return f
    long = max(int(shown.c.get("frames") or 0), 1)
    held = plan_steps(shown.held.plan) if shown.held and shown.held.plan and "timeline" in shown.held.plan else []
    rows = plan_steps(now.plan) if held else []
    i = next((k for k, r in enumerate(held) if r["a"] <= f < r["a"] + r["n"]), None)
    j = _step_of(i, [r["st"] for r in held], [r["st"] for r in rows]) if i is not None else None
    if i is not None and j is not None and rows[j]["n"]:
        share = (f - held[i]["a"]) / held[i]["n"]
        return int(rows[j]["a"] + min(int(share * rows[j]["n"] + 1e-9), rows[j]["n"] - 1))
    return min(round(f * max(frames - 1, 0) / max(long - 1, 1)), max(frames - 1, 0))


def _owner_marks(
    settings: Settings, d: Path, job: Json, kind: str, name: str, stands: Callable[[int], int]
) -> list[Json]:
    """His marked frames of the shown render, with his note as the label, and the regions he painted on its frames
    (jobs/marks.py; `kind` `painted`, with the mark's id and colour). `frame` is the clip's own frame, which a press on
    the mark names; `a` and `b` are where it `stands` on the timeline as drawn. A region painted on an earlier clip of
    the same name is left out."""

    def at(f: int) -> Json:
        return {"frame": f, "a": stands(f), "b": stands(f)}

    mine = [o for o in owner_frames(d) if o and o.get("name") == name and o.get("kind") == kind]
    noted = [
        {"id": f"m{o['frame']}", "kind": "mark", **at(int(o["frame"]))}
        | {"label": o.get("note", ""), "by": o.get("by", "owner"), "est": False, "thumb": None}
        for o in sorted(mine, key=lambda o: int(o["frame"]))
    ]
    painted = [m for m in load_marks(settings, d, job) if not on_photo(m) and not m["stale"]]
    return noted + [
        {"id": f"p_{m['id']}", "kind": "painted", **at(int(m["on"]["frame"]))}
        | {"label": m["label"], "by": "owner", "est": False, "thumb": None, "mark": m["id"], "colour": m["colour"]}
        for m in painted
        if (m["on"]["kind"], m["on"]["name"]) == (kind, name)
    ]


def _part(now: State, held: State | None, rec: Json | None) -> Json | None:
    """For a render of some steps alone ("render this part", jobs/work.save_part): the steps, where its first frame
    stands on the timeline of the whole plan, and whether the plan has moved on since. The timeline keeps drawing the
    whole plan. `offset` is None when the steps do not follow one another; a leg's part starts one frame early, on the
    still it leaves."""
    cut = (rec or {}).get("part")
    if not cut or held is None:
        return None
    ids = [int(i) for i in cut["steps"]]
    rows = plan_steps(now.plan)
    try:
        stale = _look(cut_plan(now.plan or {"timeline": []}, ids)) != _look(held.plan)
    except StudioError:  # a step that is gone, or one that cannot stand alone any more
        return {"steps": ids, "offset": None, "stale": True}
    in_a_row = ids == list(range(ids[0], ids[-1] + 1))
    lead = 1 if "to" in rows[ids[0]]["st"] else 0
    return {"steps": ids, "offset": rows[ids[0]]["a"] - lead if in_a_row else None, "stale": stale}


def _look(plan: Json | None) -> Json:
    """What a part's plan draws: a part has a title of its own and leaves the effects out."""
    return {k: v for k, v in _bare(plan).items() if k not in ("title", "effects")}


@dataclass(frozen=True)
class Shown:
    """The render on screen against the effective state: its candidate (None without one), what it was made from, and
    how the two differ. `stale`: a change is pending that the render does not hold. `other`: none is, and the render
    came from another base. `part`: the render holds some steps of the plan."""

    c: Json | None = None
    held: State | None = None
    stale: bool = False
    other: bool = False
    part: Json | None = None
    go_on: Json | None = None

    @property
    def draws(self) -> bool:
        """Whether the timeline is this render's own, counted in its frames."""
        return self.held is not None and not self.stale and self.part is None

    @property
    def shift(self) -> int | None:
        """Where the render's first frame stands on the timeline; None when it has no one place."""
        return 0 if self.part is None else self.part["offset"]


def _shown(settings: Settings, d: Path, job: Json, kind: str, name: str, now: State, pending: list[Json]) -> Shown:
    flow = str(job.get("flow") or "loop")
    c = candidate(settings, d, job, kind, name)
    rec = record_of_clip(d, c)
    held = _held(settings, d, job, c, rec)
    part = _part(now, held, rec)
    if part is not None:
        return Shown(c, held, stale=part.pop("stale"), part=part)
    if c.get("stage") == "finish":  # a completed export reads no setting of the export, so there is nothing to compare
        return Shown(c, held)
    apart = _differs(flow, now, held)
    if flow == "sequence" and not apart and now.plan and behind(sequence_view(settings, d, job, now.plan), c):
        return Shown(c, held, stale=True)  # a transition was changed in its own job
    ahead = any(p.get("stage") == READS.get(flow, "") for p in pending)
    waits = bool(of_stage(pending, "render"))  # a change of the probe or of the page waits for no clip
    if ahead or waits or not apart:
        return Shown(c, held, stale=ahead or (apart and waits))
    go_on = {"post": f"/api/jobs/{job['id']}/work/base", "body": {"kind": kind, "name": name}}
    return Shown(c, held, other=True, go_on=go_on if rec else None)


def _class_of(d: Path, job: Json) -> str | None:
    """The relation's class of a pair's two photos; None while no run read it."""
    return signals_for(d, job).get("pair_class") if job.get("flow") == "pair" else None


def _tracks(s: Scene, flow: str, made: Json, shown: Shown, marks: list[Json]) -> list[Json]:
    lanes = 1 + max((it["lane"] for it in made["items"]), default=0)
    marks = sorted(made["marks"] + marks, key=lambda m: (m["a"], m["id"]))
    return [
        {"id": "clips", "title": "clips", "lanes": lanes, "items": made["items"]},
        {"id": "effects", "title": "effects", "items": made["effects"]},
        {"id": "marks", "title": "faults", "items": marks},
        _measure_track(s, flow, shown.c, shown.stale) | {"offset": shown.shift},
    ]


def timeline_view(settings: Settings, d: Path, job: Json, kind: str | None = None, name: str | None = None) -> Json:
    """GET /api/jobs/<id>/timeline: the model for the shown render (`kind` and `name`), else for the effective state."""
    if bool(kind) != bool(name):
        raise StudioError("a render needs both its kind (full or draft) and its name", 400)
    flow = str(job.get("flow") or "loop")
    now, pending = _effective(settings, d, job)
    shown = _shown(settings, d, job, kind, name, now, pending) if kind and name else Shown()
    drawn = shown.held if shown.held is not None and shown.draws else now
    scene = Scene(settings, d, job, drawn, shown.c if shown.draws else None)
    made = CLIPS[flow](scene)
    if shown.other:
        for it in made["items"] + made["effects"]:
            it["edit"] = _no_edit() | {"go_on": shown.go_on}
            if it.get("curve"):
                it["curve"]["change"] = None
    marks: list[Json] = []
    if kind and name and shown.shift is not None:
        marks = _owner_marks(settings, d, job, kind, name, lambda f: _stands(f, shown, now, made["frames"]))
    return {
        "flow": flow,
        "fps": made["fps"],
        "frames": made["frames"],
        "seconds": round(made["frames"] / made["fps"], 3),
        "estimated": any(it["est"] for it in made["items"]),
        "source": {
            "render": {"kind": kind, "name": name} if name else None,
            "plan": drawn.ref,
            "stale": shown.stale,
            "base_differs": shown.other,
            "pending": len(pending),
            "part": shown.part,
            "go_on": shown.go_on,
        },
        "length": None if shown.other else made["length"],
        "ops": list(OPS_OF.get(flow, ())) if now.plan and not shown.other else [],
        "tracks": _tracks(scene, flow, made, shown, marks),
        "tables": {"ranges": ranges_view(flow), "affects": affects_now(flow, now.knobs, _class_of(d, job))},
    }


# ------------------------------------------------------------------ the structure edits of a loop plan

Steps = list[Json]
Edited = tuple[Steps, int | None, str | None]
"""An op's result: the new steps, the step to select next, and a note when the result needs one."""
NOTES = {
    "jump": "The clip now jumps from still {a} to still {b} at step {i}. A leg between them would draw the change.",
    "dropped": "Left out, since only the old method reads them: {keys}.",
}
"""What an op says beside its changes; tests/test_timeline.py runs the prose checker over these."""
NO_CHANGE = "That would leave a leg from a still to the same still, and it would show nothing. Remove that leg first."
"""An edit that takes away what stood between two legs, or puts a leg where the next one leads already."""
REPEATABLE = ("rife", "dissolve", "morph", "repaint", "snap")
"""The methods whose settings name no place in one of the two stills, so a copy may lead to another still."""


def _own(st: Json) -> set[str]:
    """The keys the schema has for this step: its method's, every transition's, a chain's. A `curve` is every
    transition's but for the methods that refuse it."""
    groups = element_groups("timeline", st, ["plan"])
    return {e["key"] for e in PLAN_SCHEMA if e["group"] in groups} - ({"curve"} if _method(st) in NO_CURVE else set())


def refuse_faults(before: Json, after: Json, stills: int) -> None:
    """Refuses an edit that adds a fault to the plan, by the strict check every change passes (jobs/changes.py): a first
    step that is no hold, a still the job does not have, a required key without a value. A fault that the plan had
    before stands, so an older plan stays open to edits."""
    first, now_first = ((p.get("timeline") or [{}])[0] for p in (before, after))
    if "to" not in first and "to" in now_first:  # in the words of who pressed remove
        raise StudioError("the first step has to be a hold: a leg starts from the still that stands before it", 400)
    new = added(plan_problems(before, stills), plan_problems(after, stills))
    if any("show nothing" in text for _, text in new):
        raise StudioError(NO_CHANGE, 400, {"problems": new})
    if new:
        raise StudioError("; ".join(f"{text} ({ptr or '/'})" for ptr, text in new), 400, {"problems": new})


def _number(args: Json, key: str, default: int) -> int:
    v = args.get(key, default)
    if isinstance(v, bool) or not isinstance(v, int):
        raise StudioError(f"{key} is a whole number", 400)
    return v


def _still_after(steps: Steps, i: int) -> int:
    """The still the clip stands on after step i; for a place before the first step, the first step's own
    (web/js/plan.js, peStillAfter)."""
    if not steps:
        return 0
    st = steps[i] if 0 <= i < len(steps) else steps[0]
    return int(st["to"] if "to" in st else st["key"])


def _next_still(steps: Steps, i: int, stills: int) -> int:
    """Where a new leg after step i leads (web/js/plan.js, peAddTr): to the next step's still, and after the last step
    to the first step's, which closes the loop. A leg from a still to itself draws nothing, so it goes one still on."""
    cur, to = _still_after(steps, i), _still_after(steps, i + 1 if i + 1 < len(steps) else 0)
    if steps and to == cur:
        return (to + 1) % max(1, stills)
    if i + 1 < len(steps) and "to" in steps[i + 1] and not steps[i + 1].get("through"):
        # the next step is a leg to that still already: a third still goes between the two, when there is one
        between = [k % stills for k in range(to + 1, to + stills) if k % stills not in (cur, to)]
        return between[0] if between else to
    return to


def _add_hold(steps: Steps, i: int | None, args: Json, stills: int) -> Edited:
    """After the selected step, else at the end, on the still that step ends on (peAddHold, peInsert). The new hold
    names no length, which is one frame, unless `frames` gives one."""
    at = len(steps) - 1 if i is None else i
    st: Json = {"key": _number(args, "still", _still_after(steps, at))}
    if "frames" in args:
        st["hold"] = _number(args, "frames", 1)
    return [*steps[: at + 1], st, *steps[at + 1 :]], at + 1, None


def _add_leg(steps: Steps, i: int | None, args: Json, stills: int) -> Edited:
    """After the selected step, else at the end, to the still of _next_still, with the starter plan's 8 in-betweens and
    the script's own method and ease (peAddTr)."""
    at = len(steps) - 1 if i is None else i
    st = {"to": _number(args, "to", _next_still(steps, at, stills)), "n": _number(args, "n", 8)}
    return [*steps[: at + 1], st, *steps[at + 1 :]], at + 1, None


def _remove(steps: Steps, i: int, args: Json, stills: int) -> Edited:
    """Takes the step out and changes no other (peRemove)."""
    return [*steps[:i], *steps[i + 1 :]], None, None


def _move(steps: Steps, i: int, args: Json, stills: int) -> Edited:
    """Changes places with the neighbour and stays selected (peMove)."""
    if args.get("dir") not in ("left", "right"):
        raise StudioError("dir is left or right", 400)
    j = i + (1 if args["dir"] == "right" else -1)
    if not 0 <= j < len(steps):
        raise StudioError(f"step {i} is the {'last' if j > i else 'first'} one", 400)
    out = list(steps)
    out[i], out[j] = out[j], out[i]
    return out, j, None


def _split(steps: Steps, i: int, args: Json, stills: int) -> Edited:
    """A hold into two holds, a chain into two at one of the stills it passes. Both sum to the length before."""
    st = steps[i]
    if "to" in st:
        parts = _split_chain(steps, i, args)
    else:
        n = _whole(st, "hold", 1)
        at = _cut_at(args, n, n // 2)
        parts = [st | {"hold": at}, st | {"hold": n - at}]
    return [*steps[:i], *parts, *steps[i + 1 :]], i, None


def _cut_at(args: Json, n: int, half: int) -> int:
    """The frames of the first part, at least one in each."""
    if n < 2:
        raise StudioError("a step of one frame has no middle to split at", 400)
    at = _number(args, "at", min(max(half, 1), n - 1))
    if not 1 <= at < n:
        raise StudioError(f"at is 1 to {n - 1}: each part keeps a frame or more", 400)
    return at


PER_LEG = ("weights", "rife_scales", "leg_anchors")
"""A chain's lists with one entry per leg, which a split shares out."""


def _cut_curve(curve: list[Any], t: float) -> tuple[float, list[Any], list[Any]]:
    """A chain's curve cut where the change reaches `t`, the place of the still the chain is split at: the share of the
    frames before it, and the curve of each part, stretched to run from [0, 0] to [1, 1] again."""
    pts = curve_points(curve)
    k = next(j for j, p in enumerate(pts) if p[1] >= t)
    (u0, t0), (u1, t1) = pts[k - 1], pts[k]
    u = u0 + (u1 - u0) * (t - t0) / (t1 - t0)
    first = [[round(a / u, 6), round(b / t, 6)] for a, b in pts if 0 < a < u]
    return u, first, [[round((a - u) / (1 - u), 6), round((b - t) / (1 - t), 6)] for a, b in pts if u < a < 1]


def _split_chain(steps: Steps, i: int, args: Json) -> Steps:
    """The chain ends at one inner still and a second one goes on from it. `still` names it, else `at` picks the nearest
    in time, else the middle one. A half that passes no still keeps an empty `through`, which loop_seq.py reads as a
    chain of one leg, so `soft`, `knot_margin` and the matched points stay in force."""
    st = steps[i]
    inner = list(st.get("through") or [])
    m = _method(st)
    if not inner:
        knobs = "Its length" if m in NO_CURVE else "Its curve moves the change inside the leg, and its length"
        raise StudioError(
            f"a leg between two stills cannot be split: {m} would draw the whole change in the first part and rest in "
            f"the second. {knobs} makes it slower or faster.",
            400,
        )
    if m not in ("rife", "dissolve", "repaint"):
        raise StudioError(f"a {m} leg follows its own schedule and cannot be split; its keys set the pace", 400)
    n, legs = _whole(st, "n", 0), len(inner) + 1
    weights = st.get("weights") or [1.0] * legs
    ends = [sum(weights[:k]) / sum(weights) for k in range(1, legs)]
    halves = []
    if st.get("curve") is not None and curve_fault(st) is None and all(0 < t < 1 for t in ends):
        halves = [_cut_curve(st["curve"], t) for t in ends]
        ends = [u for u, _, _ in halves]  # a still is passed when the curve reaches it
    if "still" in args:
        if args["still"] not in inner:
            raise StudioError(f"the chain passes stills {', '.join(map(str, inner))}; split it at one of them", 400)
        k = inner.index(args["still"])
    elif "at" in args:
        k = min(range(len(ends)), key=lambda j: abs(ends[j] * n - _number(args, "at", 0)))
    else:
        k = len(inner) // 2
    at = _cut_at(args, n, round(ends[k] * n))
    first = st | {"to": inner[k], "through": inner[:k], "n": at}
    second = st | {"through": inner[k + 1 :], "n": n - at}
    if halves:
        first["curve"], second["curve"] = halves[k][1:]
    for key in PER_LEG:
        if isinstance(st.get(key), list) and len(st[key]) == legs:
            first[key], second[key] = st[key][: k + 1], st[key][k + 1 :]
    return [first, second]


def _duplicate(steps: Steps, i: int, args: Json, stills: int) -> Edited:
    """A copy right after the step. A hold, and a leg that comes back to its own still, are copied as they are. Any
    other leg would start on the still it leads to, so its copy goes where a new leg would (_next_still)."""
    st = copy.deepcopy(steps[i])
    if "to" in st:
        m = _method(st)
        start = _still_after(steps, i - 1) if i else None
        if m in ("cut", "rewind"):
            raise StudioError(f"a second {m} here would change nothing you can see", 400)
        if st["to"] != start:
            if m not in REPEATABLE or st.get("anchors") or st.get("leg_anchors"):
                raise StudioError(
                    f"this {m} leg names places in its own two stills, so a copy cannot lead to another still. "
                    "Add a leg and set its own places.",
                    400,
                )
            st["to"] = _next_still(steps, i, stills)
    return [*steps[: i + 1], st, *steps[i + 1 :]], i + 1, None


def _set_method(steps: Steps, i: int, args: Json, stills: int) -> Edited:
    """Another method on a leg. The plan panel writes `method` alone and leaves the old method's keys behind, unread.
    Here they leave with it, a key outside the schema too, since those belong to a method as well (the teleport's
    `flash`)."""
    st, m = steps[i], args.get("method")
    if "to" not in st:
        raise StudioError("a hold has no method; a leg has one", 400)
    if m not in METHODS:
        raise StudioError(f"the method is one of {', '.join(METHODS)}", 400)
    if m == _method(st):
        raise StudioError(f"this leg is a {m} leg already", 400)
    new = st | {"method": m}
    if st.get("through") and "through" not in _own(new):
        raise StudioError(
            f"this chain passes stills {', '.join(map(str, st['through']))}, and {m} leads from one still to the next "
            "only. Split the chain first.",
            400,
        )
    if m == "sheets" and st["to"] != _still_after(steps, i - 1):
        raise StudioError("a sheets leg comes back to the still it starts from", 400)
    gone = sorted(k for k in st if k not in _own(new))
    note = NOTES["dropped"].format(keys=", ".join(gone)) if gone else None
    return [*steps[:i], {k: v for k, v in new.items() if k not in gone}, *steps[i + 1 :]], i, note


OPS: dict[str, Callable[[Steps, Any, Json, int], Edited]] = {
    "add_hold": _add_hold,
    "add_leg": _add_leg,
    "remove": _remove,
    "move": _move,
    "split": _split,
    "duplicate": _duplicate,
    "set_method": _set_method,
}


OPS_OF: dict[str, Iterable[str]] = {"loop": OPS, "sequence": SEQUENCE_OPS}
"""The flows whose timeline has parts to add, move or take away."""


def _place(plan: Json, item: Any, op: str) -> tuple[str, int | None]:
    """The list and the index an item id names (`t2`, `e0`); no item means the end, for the two ops that add."""
    if item is None and op in ("add_hold", "add_leg"):
        return "timeline", None
    key = {"t": "timeline", "e": "effects"}.get(str(item)[:1])
    digits = str(item)[1:]
    if key is None or not digits.isdecimal() or int(digits) >= len(plan.get(key) or []):
        raise StudioError(f"no item {item!r} on the timeline", 404)
    if key == "effects" and op != "remove":
        raise StudioError("an effect runs over the whole clip: it can be removed, and its settings changed", 400)
    return key, int(digits)


def _new_jump(before: Steps, after: Steps) -> str | None:
    """A note when the op left a hold on another still than the one the clip stands on: the renderer cuts there."""

    def jumps(steps: Steps) -> list[tuple[int, Any, Any]]:
        rows = plan_steps({"timeline": steps})
        return [(r["i"], r["from"], r["to"]) for r in rows[1:] if "to" not in r["st"] and r["from"] != r["to"]]

    known = Counter((a, b) for _, a, b in jumps(before))
    for i, a, b in jumps(after):
        if not known[(a, b)]:
            return NOTES["jump"].format(a=a, b=b, i=i)
        known[(a, b)] -= 1
    return None


def apply_op(plan: Json, stills: int, op: str, item: Any, args: Json) -> tuple[Json, str | None, str | None]:
    """The plan after one structure edit, the id of the item to select next, and a note or None. The plan given stays as
    it is; a result the renderer would stop on is refused (refuse_faults)."""
    fn = OPS.get(op)
    if fn is None:
        raise StudioError(f"the op is one of {', '.join(OPS)}", 400)
    key, i = _place(plan, item, op)
    out = {k: v for k, v in plan.items() if k != "effects"} if key == "effects" else dict(plan)
    if key == "effects":  # the last effect takes the key with it (peRemove)
        left = [e for j, e in enumerate(plan["effects"]) if j != i]
        if left:
            out["effects"] = left
        refuse_faults(plan, out, stills)
        return out, None, None
    steps = list(plan.get("timeline") or [])
    new, at, note = fn(steps, i, args, stills)
    out["timeline"] = new
    refuse_faults(plan, out, stills)
    said = " ".join(x for x in (note, _new_jump(steps, new)) if x)
    return out, None if at is None else f"t{at}", said or None


def op_changes(plan: Json, new: Json) -> list[Json]:
    """The edit as one change that replaces the whole list, since an op moves the indexes behind it. One op is one
    change, so one undo takes it back."""
    return [
        {"target": "plan", "path": f"/{key}", "from": plan.get(key), "to": new.get(key)}
        for key in ("timeline", "effects")
        if plan.get(key) != new.get(key)
    ]


def timeline_op(settings: Settings, d: Path, job: Json, body: Json) -> Json:
    """POST /api/jobs/<id>/timeline/op: one structure edit on the effective plan, stored as a pending change
    (jobs/work.py checks it again and refuses a plan that moved meanwhile). Answers the change, the item to select, the
    note and the new work view."""
    if job.get("flow") == "sequence":
        args = body.get("args") or {}
        if not isinstance(args, dict):
            raise StudioError("args is an object", 400)
        return sequence_op(settings, d, job, str(body.get("op")), body.get("item"), args)
    if job.get("flow") != "loop":
        raise StudioError("this job has no steps to add or move; its lengths are settings", 400)
    now, _pending = _effective(settings, d, job)
    if now.plan is None:
        raise StudioError("the job has no plan yet: make the first plan, then edit its steps", 409)
    args = body.get("args") or {}
    if not isinstance(args, dict):
        raise StudioError("args is an object", 400)
    stills = Working(settings, d, job).stills()
    new, item, note = apply_op(now.plan, stills, str(body.get("op")), body.get("item"), args)
    changes = op_changes(now.plan, new)
    work = add_changes(settings, d, job, {"changes": changes, "by": "owner"}, coerce) if changes else None
    return {"changes": changes, "item": item, "note": note, "stored": work is not None, "work": work}
