"""A change: one edit of one value of a job, whoever writes it (his hand, the director, a recipe), and its strict check.

  {"target": "plan", "path": "/timeline/1/n", "from": 12, "to": 18}
  {"target": "knob", "stage": "render", "key": "seconds", "from": 1.5, "to": 2.0}
  {"target": "set", "stage": "render", "key": "pane_becomes_view.window[1]", "from": 0.92, "to": 0.9}
  {"target": "technique", "to": {"flow": "director", "recipe": "through_the_window"}}

- `plan`: a JSON pointer into the job's base plan. A pointer may name a whole list (`/timeline`, `/effects`) or, empty,
  the whole plan. `to: null` removes the key or the list's element; `/effects/-` adds at the end.
- `knob`: a declared knob of a stage; `to: null` puts it back to its default.
- `set`: a key of the director's `--set` table, or one index of its list; `to: null` takes the key out of the table.
- `technique`: another way to make the clip. Its shape is checked here; jobs/siblings.py applies it, and it is never a
  pending change. `recipe` may be left out for another flow: the new job's first cut then chooses.

Optional: `why`, `frames` ([first, last]), `mark`, `by` (WRITERS), `proposal`. `from` is the value its writer saw
(jobs/work.py compares it).

The check is stricter than registry/schema.py's `validate_plan`, which every saved plan still passes: that one takes a
text for `n`, an unknown step key, a still the job does not have, a first step that is a transition and an effect
without its required keys. `plan_problems` finds all five. It reads the whole plan; jobs/work.py refuses what a change
adds to the list, so an older plan with a key that SCHEMA.md does not name stays open to other edits.

This module reads no file. The runner's `coerce` is handed in, because jobs may not import the runner.
"""

from __future__ import annotations

import copy
import json
import math
import re
from collections import Counter
from collections.abc import Callable
from typing import Any

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.registry.director import GLOBAL_KEYS, SKY_KEYS, TRANSFORM_KEYS, set_key_problem
from reveal_studio.registry.ranges import PLAN_BOUNDS, out_of_bounds
from reveal_studio.registry.schema import GROUPS, METHODS, NAME_RE, PLAN_SCHEMA, Entry, element_groups, entry_for

Coerce = Callable[[Json, Json | None], Json]
"""runner/argv.py `coerce`: a stage and its knobs, typed by the registry."""
Problem = tuple[str, str]
"""A place in a plan (a JSON pointer) and the sentence that says what is wrong there."""

TARGETS = ("plan", "knob", "set", "technique")
WRITERS = ("owner", "director", "recipe", "marks", "rule")
"""Who writes a change: his hand, the director's proposal, a recipe, the marks he painted and pressed "use them" for, a
rule that measured the clip."""
FIELDS = frozenset({"id", "target", "path", "stage", "key", "from", "to", "why", "frames", "mark", "by", "proposal"})
LISTS = ("timeline", "effects")
"""The two lists of a loop plan. They have no entry of their own in PLAN_SCHEMA."""
COUNTS = ("n", "hold")
COMES_BACK = ("sheets", "cut", "rewind")
"""The methods that may lead back to the still they start from."""
OUT = "take it out, or lead it to another still"
SET_RE = re.compile(r"([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)?)(?:\[(\d+)\])?")
"""A `--set` key as the renderer takes it, and one index of its list."""


INDEX_RE = re.compile(r"0|[1-9][0-9]*")


def bad(text: str) -> StudioError:
    return StudioError(text, 400)


def shown(v: Any) -> str:
    """A value in a sentence: its JSON, cut at 60 characters."""
    text = json.dumps(v, ensure_ascii=False)
    return text if len(text) <= 60 else text[:59] + "…"


def number(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def whole(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def same(a: Any, b: Any) -> bool:
    """Equal as JSON values: 12 equals 12.0, and true never equals 1."""
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    return bool(a == b)


# ------------------------------------------------------------------ the shape of a change


def read_change(raw: Any, by: str = "owner", proposal: str | None = None) -> Json:
    """The change with its fields in one order, `by` and `proposal` filled in; 400 for another shape."""
    if not isinstance(raw, dict):
        raise bad("a change is a JSON object")
    odd = sorted(set(raw) - FIELDS)
    if odd:
        raise bad(f"a change has no field {odd[0]!r}")
    target = raw.get("target")
    if target not in TARGETS:
        raise bad(f"a change's target is one of {list(TARGETS)}, not {shown(target)}")
    if "to" not in raw:
        raise bad("a change says its new value under `to`; null removes a key or puts a setting back to its default")
    out: Json = {"target": target}
    if target == "plan":
        tokens(raw.get("path"))
        out["path"] = raw["path"]
    elif target == "technique":
        _technique(raw["to"])
    else:
        out["stage"] = _text(raw.get("stage", "render" if target == "set" else None), "a change names its stage")
        out["key"] = _text(raw.get("key"), f"a change of a {target} names its key")
    out |= {"from": raw.get("from"), "to": raw["to"]}
    return out | _optional(raw, by, proposal)


def _text(v: Any, why: str) -> str:
    if not isinstance(v, str) or not v:
        raise bad(why)
    return v


def _technique(to: Any) -> None:
    if not isinstance(to, dict) or not isinstance(to.get("flow"), str) or not isinstance(to.get("recipe") or "", str):
        raise bad('a change of technique says {"flow": ..., "recipe": ...} under `to`')


def _optional(raw: Json, by: str, proposal: str | None) -> Json:
    out: Json = {"by": raw.get("by") or by}
    if out["by"] not in WRITERS:
        raise bad(f"a change is written by one of {list(WRITERS)}, not {shown(out['by'])}")
    for key in ("why", "mark", "proposal"):
        v = raw.get(key) or (proposal if key == "proposal" else None)
        if v is not None:
            out[key] = _text(v, f"a change's {key} is a text")
    frames = raw.get("frames")
    if frames is not None:
        if not isinstance(frames, list) or len(frames) != 2 or not all(whole(f) and f >= 0 for f in frames):
            raise bad(f"a change's frames are [first, last], not {shown(frames)}")
        out["frames"] = frames
    return out


def set_parts(key: str) -> tuple[str, int | None]:
    """`pane_becomes_view.window[1]` as the renderer's key and the index in its list."""
    m = SET_RE.fullmatch(key)
    if m is None:
        raise bad(f"{key!r} is no --set key: a name, or a name and a key with one dot, and one index at most")
    return m.group(1), int(m.group(2)) if m.group(2) else None


def address(change: Json) -> tuple[str, ...]:
    """Where a change lands. A change at an address holds every address that begins with it."""
    if change["target"] == "plan":
        return ("plan", *tokens(change["path"]))
    if change["target"] == "knob":
        return ("knob", change["stage"], change["key"])
    key, i = set_parts(change["key"])
    return ("set", change["stage"], key, *([] if i is None else [str(i)]))


def id_of(change: Json) -> str:
    """The name of a pending change: one per target and key."""
    if change["target"] == "plan":
        return f"plan:{change['path']}"
    return f"{change['target']}:{change['stage']}.{change['key']}"


# ------------------------------------------------------------------ a JSON pointer on a plan


def tokens(path: Any) -> list[str]:
    if not isinstance(path, str) or (path and not path.startswith("/")):
        raise bad(f"a plan change names its key by a path such as /timeline/1/n, not {shown(path)}")
    return [t.replace("~1", "/").replace("~0", "~") for t in path.split("/")[1:]]


def pointer(toks: list[str]) -> str:
    return "".join("/" + t.replace("~", "~0").replace("/", "~1") for t in toks)


def index_of(token: str) -> int | None:
    """A list's index as RFC 6901 writes one: ASCII digits, no zero in front. `01` names nothing, so one place has one
    name."""
    return int(token) if INDEX_RE.fullmatch(token) else None


def value_at(doc: Any, toks: list[str]) -> tuple[bool, Any]:
    """Whether the plan holds something there, and what."""
    for t in toks:
        if isinstance(doc, dict) and t in doc:
            doc = doc[t]
        elif isinstance(doc, list) and (i := index_of(t)) is not None and i < len(doc):
            doc = doc[i]
        else:
            return False, None
    return True, doc


def applied(doc: Any, toks: list[str], to: Any) -> Any:
    """A copy of the plan with `to` at the pointer; null removes a key or a list's element, and `-` (or the list's own
    length) adds one at the end."""
    if not toks:
        return copy.deepcopy(to)
    out = copy.deepcopy(doc)
    found, parent = value_at(out, toks[:-1])
    last = toks[-1]
    if not found or not isinstance(parent, dict | list):
        raise bad(f"the plan holds nothing at {pointer(toks[:-1]) or '/'}, so {last} has no place there")
    if isinstance(parent, dict):
        if to is None:
            parent.pop(last, None)
        else:
            parent[last] = copy.deepcopy(to)
        return out
    at = len(parent) if last == "-" else index_of(last)
    i = -1 if at is None else at
    if not 0 <= i <= len(parent) or (to is None and i == len(parent)):
        raise bad(f"{pointer(toks)} names no element: the list holds {len(parent)}")
    parent[i : i + 1] = [] if to is None else [copy.deepcopy(to)]
    return out


def as_list_change(doc: Any, toks: list[str], to: Any) -> tuple[list[str], Any]:
    """A change that adds an element to a list or removes one, as the change of the whole list: it moves the numbers of
    the elements after it, which other pending changes name. Every other change comes back as it is. A plan without
    effects has no list yet, and one whose last effect goes has none any more."""
    if not toks or toks[-1] == "":
        return toks, to
    found, parent = value_at(doc, toks[:-1])
    if not found and toks[:-1] == ["effects"]:
        found, parent = True, []
    if not found or not isinstance(parent, list) or not (to is None or toks[-1] in ("-", str(len(parent)))):
        return toks, to
    rows = applied(parent, toks[-1:], to)
    return toks[:-1], None if not rows and toks[:-1] == ["effects"] else rows


# ------------------------------------------------------------------ the strict check of a loop plan

STEP_GROUPS = [g for g, (path, _, _) in GROUPS.items() if re.fullmatch(r"timeline\[[^\]]*\]\.", path)]
EFFECT_GROUPS = [g for g in GROUPS if g.split(".")[0] == "effect"]
KNOWN = {
    "step": {e["key"] for e in PLAN_SCHEMA if e["group"] in STEP_GROUPS},
    "effect": {e["key"] for e in PLAN_SCHEMA if e["group"] in EFFECT_GROUPS},
}
"""Every key of a step and of an effect. One that belongs to another method is left over from a switch: the renderer
does not read it, so the whole-plan check lets it stand, while a change that names it is refused."""
WORDS = {
    "int": "a whole number",
    "float": "a number",
    "str": "a text",
    "bool": "true or false",
    "list": "a list",
    "box": "four numbers, x0, y0, x1, y1, with x1 above x0 and y1 above y0",
    "point": "two numbers",
    "object": "a JSON object",
}


ALSO: dict[str, tuple[str, ...]] = {
    "timeline[method=sheets].sheets[*].width": ("photo",),  # loop_seq.py:1566, the plan seasons_s1
    "times": ("arc",),  # director_render.py:1278, the plans mismatch_1_r13 and mismatch_2_r12
}
"""The word a script takes in place of a key's own type: a plan's key by its schema path, a `--set` row by its key."""


def fits(typ: str, v: Any) -> bool:
    if typ == "int":
        return whole(v)
    if typ == "float":
        return number(v)
    if typ in ("str", "bool", "list", "object"):
        return isinstance(v, {"str": str, "bool": bool, "list": list, "object": dict}[typ])
    if typ == "box":
        return isinstance(v, list) and len(v) == 4 and all(map(number, v)) and v[2] > v[0] and v[3] > v[1]
    if typ == "point":
        return isinstance(v, list) and len(v) == 2 and all(map(number, v))
    return True  # json: any value


def noun(groups: list[str]) -> str:
    """What a group's object is called in a sentence."""
    g = groups[0]
    if g.startswith("effect."):
        return f"the effect {g[7:]}"
    return f"a {g} step" if g in METHODS or g not in GROUPS else GROUPS[g][2]


NO_CURVE = {
    "snap": "it reads no ease",
    "cut": "it has no frames",
    "rewind": "it replays earlier frames at their own pace",
    "morph": "transitions.py paces it with its own ease",
    "slices": "its ease shapes each card's slide, not the leg",
}
"""The methods that take no `curve`, and why."""


def curve_fault(step: Json) -> str | None:
    """Why a step cannot take its `curve`, as a sentence that names the point; None when it can. The rules and the words
    are loop_seq.py's `curve_fault`, copied because the studio imports no research script;
    tests/integration/test_curve_script.py compares the two."""
    curve, method = step["curve"], step.get("method", "rife")
    if "key" in step:
        return "a hold takes no curve: nothing changes in it"
    if method in NO_CURVE:
        return f"a {method} leg takes no curve: {NO_CURVE[method]}"
    if not isinstance(curve, list):
        return f"a curve is a list of points [u, t], not {json.dumps(curve)}"
    if any(isinstance(p, list) and p and isinstance(p[0], list) for p in curve):
        return "a chain takes one curve over all of its legs, not a list of curves, one per leg"
    before: list[Any] | None = None
    for k, p in enumerate(curve):
        name = f"point {k + 1} of the curve, {json.dumps(p)},"
        if (
            not isinstance(p, list)
            or len(p) != 2
            or any(isinstance(v, bool) or not isinstance(v, int | float) for v in p)
        ):
            return f"{name} is not two numbers [u, t]"
        u, t = p
        if not (0 <= u <= 1 and 0 <= t <= 1):
            return f"{name} leaves the range: u and t run from 0 to 1"
        if before is not None and not u > before[0]:
            return f"{name} does not come after the point before it: u has to rise above {json.dumps(before[0])}"
        if before is not None and t < before[1]:
            return f"{name} goes back: t may not fall below {json.dumps(before[1])}, the t of the point before it"
        if (u == 0 and t != 0) or (u == 1 and t != 1):
            return f"{name} moves an end of the leg: a curve starts at [0, 0] and ends at [1, 1]"
        before = p
    return None


def curve_points(curve: list[Any]) -> list[list[float]]:
    """A sound curve with the two ends it implies."""
    first = [] if curve and curve[0][0] == 0 else [[0, 0]]
    return [*first, *curve, *([] if curve and curve[-1][0] == 1 else [[1, 1]])]


class _Check:
    """One walk over a loop plan of a job with `stills` stills; `found` holds what is wrong."""

    def __init__(self, stills: int) -> None:
        self.stills = stills
        self.found: list[Problem] = []

    def say(self, ptr: str, text: str) -> None:
        self.found.append((ptr, text))

    def plan(self, plan: Any) -> list[Problem]:
        if not isinstance(plan, dict):
            self.say("", "a plan is a JSON object")
            return self.found
        self.keys({k: v for k, v in plan.items() if k not in (*LISTS, "provenance")}, "", ["plan"], set())
        steps = plan.get("timeline")
        if not isinstance(steps, list) or not steps:
            self.say("/timeline", "the timeline is a list of one step or more")
            steps = []
        elif isinstance(steps[0], dict) and "to" in steps[0]:
            self.say("/timeline/0", 'the first step is a hold, with "key", and this one is a transition, with "to"')
        for i, st in enumerate(steps):
            self.element("timeline", st, f"/timeline/{i}", KNOWN["step"])
        self.legs(steps)
        effects = plan.get("effects", [])
        if not isinstance(effects, list):
            self.say("/effects", f"effects is a list, not {shown(effects)}")
            effects = []
        for i, e in enumerate(effects):
            self.element("effects", e, f"/effects/{i}", KNOWN["effect"])
        return self.found

    def legs(self, steps: list[Any]) -> None:
        """A leg that starts and ends on one still: its two ends are one picture, so no frame of it can be measured
        (loop_seq.py then writes NaN). A chain that passes other stills, and a wipe over its own still, come back."""
        cur: Any = None
        for i, st in enumerate(steps):
            if not isinstance(st, dict):
                continue
            if "to" in st and st["to"] == cur and not st.get("through") and st.get("method", "rife") not in COMES_BACK:
                self.say(f"/timeline/{i}", f"this leg would go from still {cur} to still {cur} and show nothing: {OUT}")
            cur = st.get("key", st.get("to"))

    def element(self, name: str, el: Any, ptr: str, known: set[str]) -> None:
        if not isinstance(el, dict):
            self.say(ptr, f"a row of {name} is a JSON object, not {shown(el)}")
            return
        self.keys(el, ptr, element_groups(name, el, ["plan"]), known)
        why = curve_fault(el) if name == "timeline" and el.get("curve") is not None else None
        if why is not None:
            self.say(f"{ptr}/curve", why)

    def keys(self, obj: Json, ptr: str, groups: list[str], known: set[str]) -> None:
        """Every key of one object against its groups' entries, then the keys those entries require."""
        for key, v in obj.items():
            e = entry_for(groups, key)
            if e is not None:
                self.value(e, v, f"{ptr}{pointer([key])}")
            elif key not in known:
                self.say(f"{ptr}{pointer([key])}", f"{key} is no key of {noun(groups)}")
        for e in PLAN_SCHEMA:
            asked = e["required"] and e["group"] in groups and entry_for(groups, e["key"]) is e
            if asked and obj.get(e["key"]) is None:
                self.say(ptr, f"{noun(groups)} has no {e['key']}, and it needs one")

    def value(self, e: Entry, v: Any, ptr: str) -> None:
        key = e["key"]
        if v in ALSO.get(e["path"], ()):
            return
        if not fits(e["type"], v):
            self.say(ptr, f"{key} takes {WORDS[e['type']]}, not {shown(v)}")
            return
        if e["choices"] is not None and v not in e["choices"]:
            self.say(ptr, f"{key} is one of {e['choices']}, not {shown(v)}")
        if e["range"] is not None and not e["range"][0] <= v <= e["range"][1]:
            self.say(ptr, f"{key} is {e['range'][0]:g} to {e['range'][1]:g}, not {shown(v)}")
        bound = out_of_bounds(key, v, PLAN_BOUNDS.get(e["path"])) if e["type"] in ("int", "float") else None
        if key in COUNTS and v < 0:
            self.say(ptr, f"{key} counts frames, so it is 0 or more, not {v}")
        elif bound is not None:
            self.say(ptr, bound)
        for k in v if e["units"] == "stills" else [v] if e["units"] == "still" else []:
            if whole(k) and not 0 <= k < self.stills:
                self.say(ptr, f"{key} names still {k}, and this job has {self.stills}: 0 to {self.stills - 1}")
        if e["type"] == "list":
            self.items(e, v, ptr)
        elif e["type"] == "object" and e["item"] in GROUPS:
            self.keys(v, ptr, [str(e["item"])], set())

    def items(self, e: Entry, v: list[Any], ptr: str) -> None:
        item = str(e["item"])
        typ = "object" if item in GROUPS else item
        for i, x in enumerate(v):
            if not fits(typ, x):
                self.say(f"{ptr}/{i}", f"{e['key']} is a list and holds {WORDS[typ]} in each place, not {shown(x)}")
            elif item in GROUPS:
                self.keys(x, f"{ptr}/{i}", [item], set())


def plan_problems(plan: Any, stills: int) -> list[Problem]:
    """Everything wrong with a loop plan for a job of `stills` stills, in the plan's order; empty when it is sound."""
    return _Check(stills).plan(plan)


def added(before: list[Problem], after: list[Problem]) -> list[Problem]:
    """What a change adds to a plan's problems. The numbers in a pointer are left out of the comparison, since a step
    added or removed moves those of the steps after it."""

    def plain(p: Problem) -> Problem:
        return re.sub(r"/\d+", "/*", p[0]), p[1]

    had = Counter(map(plain, before))
    out = []
    for p in after:
        if had[plain(p)] > 0:
            had[plain(p)] -= 1
        else:
            out.append(p)
    return out


def key_problem(plan: Any, toks: list[str]) -> str | None:
    """Why the key a change names has no place in this loop plan, or None: it is no key of its group. A whole list, a
    whole plan, a list's element and a key inside a free JSON value have no entry to be held against."""
    obj, groups, i = plan, ["plan"], 0
    while i < len(toks) - 1:
        key = toks[i]
        child = obj.get(key) if isinstance(obj, dict) else None
        if isinstance(child, list) and i + 1 < len(toks) - 1:
            found, obj = value_at(child, [toks[i + 1]])
            groups = element_groups(key, obj, groups) if found else []
            i += 2
        elif isinstance(child, dict):
            e = entry_for(groups, key)
            obj, groups = child, [str(e["item"])] if e and e["item"] in GROUPS else []
            i += 1
        else:
            return None
        if not groups:
            return None
    key = toks[-1] if toks else ""
    if not key or (groups == ["plan"] and key in LISTS) or entry_for(groups, key) is not None:
        return None
    if groups == ["plan"] and key == "provenance":
        return "provenance is written by the studio when a plan is saved"
    return f"{key} is no key of {noun(groups)}"


# ------------------------------------------------------------------ a stage's knob


def knob_of(stage: Json, key: str) -> Json:
    for k in stage["knobs"]:
        if k["key"] == key:
            return dict(k)
    names = sorted(k["key"] for k in stage["knobs"])
    raise bad(f"the {stage['name']} stage has no knob {key!r}; its knobs are {names}")


KNOB_WORDS = {**WORDS, "plan": "a plan, job:<name> or frozen:<name>"}


def knob_value(stage: Json, key: str, to: Any, knobs: Json, coerce: Coerce) -> Any:
    """The knob's new value as the runner takes it: declared, typed, among its choices and inside its range (an align
    fine-tune knob's range follows the mode in `knobs`). Null is the default."""
    k = knob_of(stage, key)
    if to is None:
        return copy.deepcopy(k["default"])
    typ = k["type"]
    if typ == "object":
        raise bad(f"{key} is changed key by key, with the target `set`")
    # what `coerce` takes for a value and is none: true for 1, 480.7 for 480, any word for true, a list for a text
    loose = {
        "int": isinstance(to, bool) or (isinstance(to, float) and not to.is_integer()),
        "float": isinstance(to, bool),
        "bool": not isinstance(to, bool),
        "str": not isinstance(to, str),
        "plan": not isinstance(to, str),
    }
    if loose.get(typ):
        raise bad(f"{key} takes {KNOB_WORDS[typ]}, not {shown(to)}")
    if key == "name" and to and not NAME_RE.match(to):
        raise bad(f"a clip's name is letters, digits, dash and underscore, 60 at most, not {shown(to)}")
    v = coerce(stage, {key: to})[key]
    if typ == "float" and v is not None and not math.isfinite(v):
        raise bad(f"{key} takes a number, not {to}")
    rng = (k.get("range_by_mode") or {}).get(str(knobs.get("mode"))) or k["range"]
    if rng and v is not None and not rng[0] <= v <= rng[1]:
        raise bad(f"{key} is {rng[0]:g} to {rng[1]:g}, not {v:g}")
    return v


# ------------------------------------------------------------------ the director's --set table


def concept_of(plan: Any, cid: Any) -> Json:
    """The named concept of a director plan, or its first for an empty name."""
    concepts = [c for c in (plan or {}).get("concepts") or [] if isinstance(c, dict)]
    found = next((c for c in concepts if c.get("id") == cid), None) if cid else next(iter(concepts), None)
    if found is None:
        raise bad(f"the plan has no concept {cid!r}; its concepts are {[c.get('id') for c in concepts]}")
    return found


def _transforms(concept: Json) -> dict[str, Json]:
    return {str(t.get("name")): t for t in concept.get("transforms") or [] if isinstance(t, dict)}


def _path(concept: Json, *paths: str, default: Any = None) -> Any:
    """The value at the first of the dotted paths that the concept holds."""
    for p in paths:
        found, v = value_at(concept, p.split("."))
        if found:
            return v
    return default


def _quad(c: Json) -> bool:
    return _path(c, "container.kind") in ("quad", "rect")


OWN: dict[str, Callable[[Json], Any]] = {
    "motion": lambda c: _path(c, "motion.kind") or "legacy",
    "guard": lambda c: bool(_path(c, "reveal.guard", default=_path(c, "motion.kind") == "continuous")),
    "end_scale": lambda c: _path(c, "pullback.params.end_scale", "params.end_scale"),
    "parallax_gain_A": lambda c: _path(c, "pullback.parallax.gain_A", "pullback.parallax.gain", default=0.3),
    "parallax_push": lambda c: _path(c, "pullback.parallax.push", default=2.5 if _quad(c) else 0.0),
    "reflect": lambda c: _path(c, "container.params.reflect", "container.spec.reflect", default=0.18),
    "sky.key_window": lambda c: _path(
        c,
        "container.params.sky.key_window",
        default=[_path(c, "params.key_start", default=0.0), _path(c, "params.key_end", default=0.45)],
    ),
    "sky.key_band": lambda c: _path(c, "container.params.sky.key_band", "params.key_band", default=0.10),
}
"""The keys whose value for a plan is more than the plan's own or the code's one default (director_render.py's rules, as
views/director.py shows them in the plan panel; tests/test_changes.py compares the two)."""


def set_row(concept: Json, key: str) -> Json:
    """The table's row of a `--set` key that this concept's render reads; 400 with the reason otherwise."""
    trs = _transforms(concept)
    why = set_key_problem(key, list(trs))
    if why is not None:
        raise bad(why)
    head, dot, rest = key.partition(".")
    if not dot:
        return GLOBAL_KEYS[key]
    if head == "sky":
        return SKY_KEYS[rest]
    row, by = TRANSFORM_KEYS.get(rest), str(trs[head].get("by"))
    if row is None:
        raise bad(f"{key} is no key of the director's table, which holds {len(TRANSFORM_KEYS)} keys of a transform")
    if by not in (row["kinds"] or {}):
        raise bad(f"{key} reaches no frame: {head} is a {by}, which does not read {rest}")
    return row


def set_default(concept: Json, key: str) -> Any:
    """A key's value while the `--set` table leaves it alone: the plan's own, else the code's default."""
    row = set_row(concept, key)
    if key in OWN:
        return copy.deepcopy(OWN[key](concept))
    if row["scope"] == "transform":
        t = _transforms(concept)[key.split(".")[0]]
        held = t if row["key"] in ("window", "mix") else t.get("params") or {}
        return copy.deepcopy(held.get(row["key"], row["kinds"][str(t.get("by"))]))
    return copy.deepcopy(_path(concept, *filter(None, [row["plan_path"]]), default=row["default"]))


def set_value(concept: Json, key: str, v: Any) -> None:
    """Refuses a value that is not of its row's type, its choices or its range. A list keeps the kind of its values, and
    a pair of numbers (a window) stays a pair."""
    row = set_row(concept, key)
    typ, choices, rng = row["type"], row["choices"], row["range"]
    if v in ALSO.get(row["key"], ()):
        return
    if not fits(typ, v):
        raise bad(f"{key} takes {WORDS[typ]}, not {shown(v)}")
    if typ == "list":
        own = set_default(concept, key) or []
        numeric = bool(own) and all(map(number, own))
        if choices and not all(x in choices for x in v):
            raise bad(f"{key} holds {choices}, not {shown(v)}")
        if not all(number(x) for x in v) and (numeric or not all(isinstance(x, str) for x in v)):
            raise bad(f"{key} holds {'numbers' if numeric else 'numbers or names'}, not {shown(v)}")
        if numeric and len(own) == 2 and len(v) != 2:
            raise bad(f"{key} is a pair of numbers, not {shown(v)}")
    elif choices and v not in choices:
        raise bad(f"{key} is one of {choices}, not {shown(v)}")
    elif rng and not rng[0] <= v <= rng[1]:
        raise bad(f"{key} is {rng[0]:g} to {rng[1]:g}, not {shown(v)}")
