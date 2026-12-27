"""The rulings table: a knob value the owner ruled out, with its date and source, so the page warns before a run.

STUDIO.md §4: "a rulings table in the registry (a knob, the value ruled out, the DECISIONS date) warns before a run that
sets one". A warning, never a refusal: the plan editor shows a chip beside the field, the inspector beside the stage
knob, and the run endpoint's 202 body and the record carry `warnings`.

RULINGS, one row per ruling that holds everywhere: {"knob", "value", "since", "why", "source"}.
- `knob`: a loop plan's path in registry/schema.py's grammar (`timeline[method=slide].mode`, `timeline[*].method`), a
  stage knob (`registration.ecc_refine`, a stage name then the knob's key), a key of the director's `--set` table
  (`render.set.sky.shape`), or a director plan's path (`concepts[*].transforms[*].by`).
- `value`: the ruled-out value, or a range: {"min": v} rules out v and above, {"above": v} everything above v.
- The value is compared with the effective value: an absent key takes its schema default, because three of the ruled
  values are loop_seq.py's own defaults (the slide's fly, the teleport's squeeze, a sheet's carry of 1.0). A director
  plan without a motion model is the ruled "legacy" for the same reason.
- `since`: the date of the ruling; `source`: the DECISIONS line and the playbook section (`loops.md` is
  `.claude/skills/reveal/references/loops.md`), or the sheet or report that holds his words; `why`: one sentence with
  his words or the measure.

SCOPED, the rulings that hold under a condition: the same five fields and `when` {"says", "tests"}.
- `says` completes "ruled out ..." for a reader. `tests` is a list of [signal, op, value] that must all hold, or null
  when no measure says it and an eye must judge.
- A signal is a key of registry/signals.py, or one of the facts `_facts` adds: the stage's own settings (`run.draft`),
  the count of beats of a director's concept, and the facts of one timeline step (`step.inner`).
- A signal nobody measured fails its test, so a scoped ruling is silent until something says that it applies.
- The page never receives this table: web/js/plan.js reads `rulings` without a condition and would warn on every
  value. `stage_warnings` applies it on the server when its caller hands the signals in.

NEVER_PROPOSE holds what neither table can say as a value of a knob; registry/knowledge.py sends all three to the
director.

Filled on 2026-11-05 from loops.md §2, §3 and §5 and the DECISIONS lines of 2026-10-30, 2026-11-01 and 2026-11-04; the
pair, director and scoped rows on 2026-12-27 from the reports e_recipes_pairs.md (section B) and e_recipes_loops.md
(section F, "Never propose"). A row without a cited source is not added.
"""

from __future__ import annotations

import re
from typing import Any, TypedDict

from reveal_studio.fs import Json
from reveal_studio.registry.concepts import beats, given_in, own_value
from reveal_studio.registry.flows import STAGE_NAMES
from reveal_studio.registry.marks import KEEP, STILL, SUBJECT
from reveal_studio.registry.schema import resolve


class Ruling(TypedDict):
    knob: str
    value: Any
    since: str
    why: str
    source: str


class When(TypedDict):
    says: str
    tests: list[list[Any]] | None


class Scoped(Ruling):
    when: When


class Hit(TypedDict):
    """One warning: the ruling's fields, where it was found (a JSON pointer or the stage knob) and the value found;
    `absent` is true when the plan does not set the key and the code's default is the ruled value."""

    knob: str
    value: Any
    since: str
    why: str
    source: str
    path: str
    absent: bool


PAIR_SHEET = "benchmarks/2026-09-13-real-pairs.md"
DIRECTOR_SHEET = "benchmarks/2026-10-17-director.md"
"""The two sheets with his words on two photos, under `.claude/claude-docs/`."""
B, F = "e_recipes_pairs.md B", "e_recipes_loops.md F, never propose"

RULINGS: list[Ruling] = [
    {
        "knob": "timeline[*].method",
        "value": "slices",
        "since": "2026-11-01",
        "why": 'His grade on the first seasons round, eight candidates of diagonal cells: "simple 2d pattern transtions, boring, tasteless and junky".',
        "source": "DECISIONS 2026-11-01; loops.md §3",
    },
    {
        "knob": "timeline[*].method",
        "value": "rise",
        "since": "2026-10-30",
        "why": 'His grade on the rise from behind the man (zeke-back c2, round 3): "ugly and has lots of artifacts"; he asked for "a more immediat snap" instead.',
        "source": "DECISIONS 2026-10-30 (fourth; archived 2026-11-05, the digest in DECISIONS.md); loops.md §5",
    },
    {
        "knob": "timeline[method=slide].mode",
        "value": "fly",
        "since": "2026-10-30",
        "why": 'His grade on the slide\'s flight (group-teleport c2, round 3): "very dirty"; he asked to "just dissolbe morph person into background and do inverse in destination", the mode dissolve.',
        "source": "DECISIONS 2026-10-30 (fourth; archived 2026-11-05, the digest in DECISIONS.md); loops.md §3, §5",
    },
    {
        "knob": "timeline[method=teleport].mode",
        "value": "squeeze",
        "since": "2026-10-30",
        "why": 'His grade on the teleport\'s squeeze to a bright line (group-teleport, round 2): "do not beam, this looks like cardbard cut out very cheap and photoshop-style".',
        "source": "DECISIONS 2026-10-30 (third; archived 2026-11-05, the digest in DECISIONS.md); loops.md §3, §5",
    },
    {
        "knob": "timeline[method=teleport].flash",
        "value": {"min": 1},
        "since": "2026-10-30",
        "why": 'His rule on round 2: "no flashes, no double pokes, nothing jerky"; the playbook lists the teleport\'s flash cut among what failed.',
        "source": "DECISIONS 2026-10-30 (third; archived 2026-11-05, the digest in DECISIONS.md); loops.md §5",
    },
    {
        "knob": "timeline[method=sheets].sheets[*].carry",
        "value": {"above": 0},
        "since": "2026-11-01",
        "why": 'His grade on the seasons round 2, where the carried and drifting pictures were rejected: "all other example are horribly misaligned"; the carry knob stays, never above 0 for him.',
        "source": "DECISIONS 2026-11-01 (third); loops.md §3",
    },
    {
        "knob": "registration.ecc_refine",
        "value": True,
        "since": "2026-11-04",
        "why": "Measured on the angel pair: the masked ECC on the far field left the far field 2–9 px worse.",
        "source": "DECISIONS 2026-11-04; loops.md §2",
    },
    {
        "knob": "render.preset",
        "value": "dissolve",
        "since": "2026-09-14",
        "why": 'His grade on the first pairs: "dissolve_1s is very junky, just cross dissove".',
        "source": f"{PAIR_SHEET}; {B}, fits today, row 1",
    },
    {
        "knob": "render.anchor_falloff",
        "value": 0,
        "since": "2026-09-26",
        "why": 'His grade on the marked points without a falloff: "one picture rotates ( with hard ugly visible frame edges".',
        "source": f"DECISIONS 2026-09-26 (archived); {B}, fits today, row 2",
    },
    {
        "knob": "concepts[*].transforms[*].by",
        "value": "move_to",
        "since": "2026-10-17",
        "why": 'His grade on the director\'s round 8, where cut-outs slid to new places: "aimless layers shuffle".',
        "source": f"{DIRECTOR_SHEET}, round 8; {B}, fits today, row 3",
    },
    {
        "knob": "render.set.motion",
        "value": "legacy",
        "since": "2026-10-20",
        "why": 'His grade on the director\'s round 11, where every layer had its own ease: "weird pauses and in very linear way". The motion model "continuous" answered it.',
        "source": f"DECISIONS 2026-10-20 (archived); {B}, fits today, row 4",
    },
    {
        "knob": "render.set.guard",
        "value": False,
        "since": "2026-10-20",
        "why": 'His grade on the director\'s round 11, where a target showed before its beat: "you reveal man in B".',
        "source": f"{DIRECTOR_SHEET}, round 11; {B}, fits today, row 5",
    },
    {
        "knob": "render.set.front_per_element",
        "value": False,
        "since": "2026-10-18",
        "why": 'His grade on the director\'s round 10, with one shared front layer: "frame B during movement still overlapped several foreground people".',
        "source": f"{DIRECTOR_SHEET}, round 10; {B}, fits today, row 6",
    },
    {
        "knob": "render.set.sky.shape",
        "value": "frame",
        "since": "2026-10-18",
        "why": 'His grade on the director\'s round 10, on how the sky gave way: "preserving blurred square shape".',
        "source": f"DECISIONS 2026-10-18 (archived); {B}, fits today, row 7",
    },
    {
        "knob": "render.set.sky.ring",
        "value": "window",
        "since": "2026-10-21",
        "why": "Measured on the sunset pair: the setting leaves a dark ring 60 levels deep round the sun.",
        "source": f"tracked-backlog.md T59; {B}, fits today, row 8",
    },
]

MOVED_PX = 64
"""The median move of the clip he called too slow at 3 seconds, read at 1920 px (e_recipes_pairs.md E row 4)."""
FEW_POINTS = 4
"""The refused clips of 2026-09-26 held 3 or 4 points each (benchmarks/runs/2026-09-26/anchors/anchors.json)."""
STRANGERS: list[list[Any]] = [
    ["pair_class", "is", "B"],
    ["relation_long", "at_least", 1920],
    ["kind", "not", "one_scene"],
]
"""Two photos that share no geometry, read at a size at which that can be trusted, and that nobody called one scene."""

SCOPED: list[Scoped] = [
    {
        "knob": "render.preset",
        "value": {"any": True},
        "since": "2026-09-14",
        "why": 'His grade on every preset of the unrelated pairs: "just cross-dissolve/ fade with primitive movement animation".',
        "source": f"{PAIR_SHEET}; {B}, needs a condition, row 1",
        "when": {
            "says": "as the finished clip of two photos that share no geometry",
            "tests": [*STRANGERS, ["run.draft", "is", 0], ["run.anchors", "is", ""]],
        },
    },
    {
        "knob": "render.camera",
        "value": {"in": ["ramp", "model"]},
        "since": "2026-09-25",
        "why": 'His grade on the camera moves of the matched pairs: "just creates a harsh cross cut and misalignment".',
        "source": f"benchmarks/2026-09-23-camera.md; {B}, needs a condition, row 2",
        "when": {"says": "on two photos of one scene", "tests": [["pair_class", "is", "A"]]},
    },
    {
        "knob": "render.seconds",
        "value": {"min": 3},
        "since": "2026-09-14",
        "why": 'His grade on a small move over 3 seconds: "morph_3s too slow, in this case as movement is subtle".',
        "source": f"{B}, needs a condition, row 3",
        "when": {
            "says": "while something moves a little and nothing is repainted",
            "tests": [["kind", "is", "moved"], ["move_px", "at_most", MOVED_PX]],
        },
    },
    {
        "knob": "render.anchors",
        "value": {"max_points": FEW_POINTS},
        "since": "2026-09-26",
        "why": 'His grade on three or four points over the whole frame: "ugly image plane 3d flip effect".',
        "source": f"DECISIONS 2026-09-26 (archived); {B}, needs a condition, row 4",
        "when": {"says": "on two photos that share no geometry", "tests": STRANGERS},
    },
    {
        "knob": "beats",
        "value": {"above": 3},
        "since": "2026-10-17",
        "why": 'His grade on the director\'s round 8, a clip of many beats: "transformations for the sake of transformations".',
        "source": f"TRANSITIONS.md §13; {B}, needs a condition, row 5",
        "when": {"says": "with the colour lead and the holds not counted", "tests": []},
    },
    {
        "knob": "concepts[*].transforms[*].by",
        "value": "morph_to",
        "since": "2026-10-17",
        "why": 'His grade on the director\'s round 9, a man morphed onto a man: "hard crossfaded onto man from B".',
        "source": f"{DIRECTOR_SHEET}, round 9; {B}, needs a condition, row 6",
        "when": {
            "says": "when a person becomes another person or a crowd",
            "tests": [["kind", "is", "subject"]],
        },
    },
    {
        "knob": "concepts[*].end_effect",
        "value": {"any": True},
        "since": "2026-10-17",
        "why": 'His grade on the director\'s round 8: "at last moment frame A cheaply dissolves into background of frame B".',
        "source": f"{DIRECTOR_SHEET}, round 8; {B}, needs a condition, row 7",
        "when": {"says": "when it is the only change of what the frame holds", "tests": [["beats", "is", 0]]},
    },
    {
        "knob": "concepts[*].transforms[*].params.hole_reveal",
        "value": True,
        "since": "2026-10-20",
        "why": 'His grade on the director\'s round 11: a man showed early "because of tear in frame A".',
        "source": f"{DIRECTOR_SHEET}, round 11; {B}, needs a condition, row 8",
        "when": {"says": "when a subject moves to that place later in the clip", "tests": None},
    },
    {
        "knob": "concepts[*].container",
        "value": {"any": True},
        "since": "2026-10-17",
        "why": 'His grade on photo A shown on a phone: "the phone is backwards to us so it makes zero sense".',
        "source": f"{DIRECTOR_SHEET}, round 8; {B}, needs a condition, row 9",
        "when": {
            "says": "when the holding object means nothing to photo A, such as a sofa or a phone",
            "tests": None,
        },
    },
    {
        "knob": "timeline[*].method",
        "value": "dissolve",
        "since": "2026-12-24",
        "why": 'His grade on a long transformation with plain fades: "garbage in terms of transitions".',
        "source": f"{F}, row 3; A, the 18 stills",
        "when": {
            "says": "between two different photos in a sequence of more than two; a photo may fade to its own lit copy",
            "tests": [["stills", "above", 2], ["step.copy", "is", False]],
        },
    },
    {
        "knob": "timeline[*].hold",
        "value": {"min": 2},
        "since": "2026-10-30",
        "why": 'His rule for several photos of one move: "not like 1-2 (small pause) 2-3 etc".',
        "source": f"{F}, row 4; B, rule 1",
        "when": {
            "says": "on a photo that the motion passes on its way to another one",
            "tests": [["step.inner", "is", True]],
        },
    },
    {
        "knob": "timeline[*].method",
        "value": "morph",
        "since": "2026-12-24",
        "why": "Measured on 11 of 18 pairs of stills: without a shared geometry the optical-flow morph shows both pictures at once.",
        "source": f"{F}, row 5; C step 10",
        "when": {
            "says": "between two stills on which the probe found no fit",
            "tests": [["step.fades", "is", True]],
        },
    },
    {
        "knob": "timeline[*].n",
        "value": {"min": 4},
        "since": "2026-12-13",
        "why": "Seen by the skeptic on two sets of stills: with four or more drawn frames the body doubles or turns see-through.",
        "source": f"{F}, row 6; E rows 12 and 14",
        "when": {
            "says": "on a big move of one subject without matched points",
            "tests": [["kind", "is", "big_move"], ["step.plain", "is", True]],
        },
    },
    {
        "knob": "effects[kind=breath].z",
        "value": {"above": 0},
        "since": "2026-10-30",
        "why": 'His word on two of ten loops: "no breathing". On the others he kept it.',
        "source": f"{F}, row 7; B, rule 10",
        "when": {"says": "on a clip whose breath you took off", "tests": None},
    },
    {
        "knob": "crop",
        "value": {"below": 1},
        "since": "2026-10-09",
        "why": 'His order on the box clip: "do not crop anythjing".',
        "source": f"{F}, row 8; B, rule 13",
        "when": {"says": "when it cuts through a subject you marked", "tests": [["cuts_mark", "is", True]]},
    },
]


class Never(TypedDict):
    what: str
    scope: str
    flows: list[str]
    source: str


TWO, ALL = ["pair", "director", "align"], ["pair", "director", "align", "loop"]
NEVER_PROPOSE: list[Never] = [
    {
        "what": "a dissolve, or any order of revealing the second photo, as the way one photo becomes the other",
        "scope": "everywhere; a dissolve inside one declared beat takes its whole window",
        "flows": ["pair", "director"],
        "source": "e_recipes_pairs.md F, never propose, item 1; B, rules 2 and 12",
    },
    {
        "what": "a shuffle of cut-out layers, `move_to`, or a thing that slides in or out",
        "scope": "everywhere",
        "flows": ["pair", "director"],
        "source": "e_recipes_pairs.md F, never propose, item 2",
    },
    {
        "what": "patches in a noise order, the swirl `melt` up to an object's edge, frame-by-frame generation, a clip made by a video model",
        "scope": 'everywhere ("never full video generation", 2026-09-26)',
        "flows": ALL,
        "source": "e_recipes_pairs.md F, never propose, item 3",
    },
    {
        "what": "a 4-bit model, or a choice of model by its licence",
        "scope": "everywhere",
        "flows": ALL,
        "source": "e_recipes_pairs.md F, never propose, item 4",
    },
    {
        "what": "LoFTR, GPU inference inside reveal.py, the ffmpeg xfade filter, a pixel-similarity score, a model download during a run",
        "scope": "everywhere; AGENTS.md rules them out for good",
        "flows": TWO,
        "source": "e_recipes_pairs.md F, never propose, item 5",
    },
    {
        "what": "a redraw of the clip of the two painted boxes",
        "scope": 'that clip only ("Do not redraw anything", 2026-10-17)',
        "flows": ["pair"],
        "source": "e_recipes_pairs.md F, never propose, item 6",
    },
    {
        "what": "a new plan in place of an accepted one",
        "scope": 'when he asked for one change ("do not change anything excpet", 2026-12-24)',
        "flows": ALL,
        "source": "e_recipes_loops.md F, never propose, row 9; B, rule 15",
    },
]


# ------------------------------------------------------------------ which knob a row names


def is_stage_knob(knob: str) -> bool:
    """A stage knob names a stage of the registry first (`registration.ecc_refine`): a stage of any flow, as the page's
    isStageKnob reads the registry view's stage_order; anything else is a plan path."""
    return knob.split(".", 1)[0].split("[", 1)[0] in STAGE_NAMES


SET_PREFIX = "render.set."


def flow_of(knob: str) -> str:
    """The flow a ruling is about: the director's `--set` keys and plan, the pair's render, or the loop's plan and stages."""
    if knob.startswith((SET_PREFIX, "concepts[")) or knob == "beats":
        return "director"
    return "pair" if knob.startswith("render.") else "loop"


def _number(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool)


def points_in(anchors: Any) -> int:
    """How many matched points an `anchors` text holds ("ax,ay,bx,by;...")."""
    return len([p for p in str(anchors or "").split(";") if p.strip()])


def ruled(rule: Any, v: Any) -> bool:
    """Whether the value `v` is the ruled-out value or falls in the ruled-out range (a bool never equals a number)."""
    if isinstance(rule, dict):
        return _in_range(rule, v)
    if isinstance(rule, bool) or isinstance(v, bool):
        return rule is v
    return bool(rule == v)


def _in_range(rule: Json, v: Any) -> bool:
    """The ranges: `any` value given, one `in` a list, a text of at most `max_points` points, and the three on numbers."""
    if "any" in rule:
        return v is not None
    if "in" in rule:
        return bool(v in rule["in"])
    if "max_points" in rule:
        return bool(0 < points_in(v) <= rule["max_points"])
    if not _number(v):
        return False
    if "min" in rule:
        return bool(v >= rule["min"])
    return bool(v > rule["above"]) if "above" in rule else bool("below" in rule and v < rule["below"])


def _hit(r: Ruling, path: str, value: Any, absent: bool) -> Hit:
    return {
        "knob": r["knob"],
        "value": value,
        "since": r["since"],
        "why": r["why"],
        "source": r["source"],
        "path": path,
        "absent": absent,
    }


# ------------------------------------------------------------------ where a row's value stands

Place = tuple[str, Any, bool]
"""A JSON pointer or a knob's name, the effective value there, and whether it is given."""


def _walk(node: Any, segments: list[str], ptr: str = "") -> list[Place]:
    """Every place a director plan's path names: `concepts[*].transforms[*].by`. No default stands in for an absent key."""
    if not segments:
        return [(ptr, node, True)]
    name, many = re.subn(r"\[\*\]$", "", segments[0])
    child = node.get(name) if isinstance(node, dict) else None
    if child is None:
        return []
    if not many:
        return _walk(child, segments[1:], f"{ptr}/{name}")
    rows = child if isinstance(child, list) else []
    return [x for i, el in enumerate(rows) for x in _walk(el, segments[1:], f"{ptr}/{name}/{i}")]


def _concept_places(plan: Json, knob: str) -> list[Place]:
    """Where a director plan holds a row's value: a path of the plan, the count of its beats, or a `--set` key as each
    concept answers it. A guard is off without a motion model, so a plan without one is named once, by its motion."""
    if knob.startswith("concepts["):
        return _walk(plan, knob.split("."))
    concepts = [c for c in plan.get("concepts") or [] if isinstance(c, dict)]
    if knob == "beats":
        return [(f"/concepts/{i}/transforms", len(beats(c)), True) for i, c in enumerate(concepts)]
    key = knob.removeprefix(SET_PREFIX)
    out = []
    for i, c in enumerate(concepts):
        if given_in(c, key) or key != "guard":
            out.append((f"/concepts/{i}#{key}", own_value(c, key), given_in(c, key)))
    return out


def _places(plan: Any, knob: str) -> list[Place]:
    director = isinstance(plan, dict) and "concepts" in plan
    if director != (flow_of(knob) == "director"):
        return []
    return _concept_places(plan, knob) if director else resolve(plan, knob)


def plan_hits(plan: Any) -> list[Hit]:
    """The ruled values a plan holds, an absent key at its default included: a loop plan, or a director's."""
    out: list[Hit] = []
    for r in RULINGS:
        if is_stage_knob(r["knob"]) and not r["knob"].startswith(SET_PREFIX):
            continue
        for ptr, v, explicit in _places(plan, r["knob"]):
            if ruled(r["value"], v):
                out.append(_hit(r, ptr, v, not explicit))
    return out


def _knob_places(stage: str, knobs: dict[str, Any], knob: str) -> list[Place]:
    """Where a stage's settings hold a row's value: the knob, or its key in the `--set` table."""
    name, _, key = knob.partition(".")
    if name != stage:
        return []
    table = knobs.get("set")
    if knob.startswith(SET_PREFIX):
        held, key = table if isinstance(table, dict) else {}, knob.removeprefix(SET_PREFIX)
    else:
        held = knobs
    return [(knob, held[key], True)] if key in held else []


def knob_hits(stage: str, knobs: dict[str, Any]) -> list[Hit]:
    """The ruled values among one stage's knobs (the knobs as the runner coerced them), the director's `--set` table
    included."""
    return [
        _hit(r, ptr, v, False)
        for r in RULINGS
        for ptr, v, _ in _knob_places(stage, knobs, r["knob"])
        if ruled(r["value"], v)
    ]


# ------------------------------------------------------------------ the conditions

OPS: dict[str, Any] = {
    "is": lambda a, b: a == b and isinstance(a, bool) == isinstance(b, bool),
    "above": lambda a, b: _number(a) and a > b,
    "at_least": lambda a, b: _number(a) and a >= b,
    "at_most": lambda a, b: _number(a) and a <= b,
}


def holds(tests: list[list[Any]] | None, facts: Json) -> bool:
    """Whether every test holds. A fact nobody measured fails its test, but for `not`, which only denies a value; a row
    without tests is an eye's to judge and never holds here."""
    if tests is None:
        return False
    for name, op, want in tests:
        if op == "not":
            if facts.get(name) == want:
                return False
        elif name not in facts or not OPS[op](facts[name], want):
            return False
    return True


DRAWN = ("rife", "dissolve", "morph")
"""The methods that draw a motion between two stills; a snap, a cut or a rewind ends one."""


def drawn(step: Any) -> bool:
    return isinstance(step, dict) and "to" in step and step.get("method", "rife") in DRAWN


def still_before(steps: list[Any], i: int) -> Any:
    """The still a transition at `i` starts from: the nearest hold or transition before it."""
    for st in reversed(steps[:i]):
        if isinstance(st, dict):
            return st.get("key", st.get("to"))
    return None


def step_facts(plan: Any, i: int, s: Json) -> Json:
    """What a condition may ask of one step of a loop plan."""
    steps = [x if isinstance(x, dict) else {} for x in plan.get("timeline") or []]
    st, copies = steps[i], set(s.get("copies") or [])
    if "to" not in st:
        # a photo the motion passes: one drawn leg arrives and the next goes on to a third photo, not back to where the
        # first one came from, and not to a lit copy of this one
        if not (0 < i < len(steps) - 1 and drawn(steps[i - 1]) and drawn(steps[i + 1])):
            return {"step.inner": False}
        came, goes = still_before(steps, i - 1), steps[i + 1]["to"]
        return {"step.inner": came != goes and not {came, goes} & copies}
    ends, fades = {still_before(steps, i), st["to"]}, [set(p) for p in s.get("fades") or []]
    return {
        "step.copy": bool(ends & copies),
        "step.fades": ends in fades,
        "step.plain": st.get("method", "rife") == "rife" and not st.get("through") and not st.get("leg_anchors"),
    }


WHOLE = (SUBJECT, KEEP, STILL)
"""The meanings of a mark that no crop may cut through."""


def _facts(knobs: Json, plan: Any, s: Json) -> Json:
    """The signals, the stage's own settings, and the facts of the whole plan."""
    out = {**s, **{f"run.{k}": v for k, v in knobs.items()}}
    crop: Any = plan.get("crop") if isinstance(plan, dict) else None
    boxes = [m["box"] for m in s.get("marks") or [] if m.get("box") and m.get("meaning") in WHOLE]
    if _number(crop) and boxes:
        edge = (1 - crop) / 2
        out["cuts_mark"] = any(min(b[:2]) < edge or max(b[2:]) > 1 - edge for b in boxes)
    return out


def scoped_hits(stage: str, knobs: Json, plan: Any, signals: Json) -> list[Hit]:
    """The rulings with a condition that this run meets, given what the job's files and he say (registry/signals.py)."""
    out: list[Hit] = []
    whole = _facts(knobs, plan, signals)
    for r in SCOPED:
        for ptr, v, explicit in _knob_places(stage, knobs, r["knob"]) + (_places(plan, r["knob"]) if plan else []):
            facts = dict(whole)
            at = re.match(r"/timeline/(\d+)/|/concepts/(\d+)", ptr)
            if at and at.group(1):
                facts |= step_facts(plan, int(at.group(1)), signals)
            elif at:
                facts["beats"] = len(beats(plan["concepts"][int(at.group(2))]))
            if ruled(r["value"], v) and holds(r["when"]["tests"], facts):
                out.append(_hit(r, ptr, v, not explicit) | {"why": f"{r['why']} It holds {r['when']['says']}."})
    return out


def stage_warnings(stage: str, knobs: dict[str, Any], plan: Any = None, signals: Json | None = None) -> list[Hit]:
    """What a run of `stage` with `knobs` warns about: its own knobs, and the plan it renders when it renders one. With
    the job's signals the rulings that hold under a condition are read too."""
    found = knob_hits(stage, knobs) + (plan_hits(plan) if plan is not None else [])
    return found + (scoped_hits(stage, knobs, plan, signals) if signals is not None else [])
