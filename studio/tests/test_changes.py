"""The strict check of a change (jobs/changes.py): its shape, the five loose cases that `validate_plan` takes, the
whole-plan walk, a knob's type, range and choices, and the director's `--set` rows with their values for a plan. No test
here reads a job: tests/test_work.py holds what is stored and applied.

Mutations applied to a copy on 2026-12-27 are named in the report e_f1_changes_chain.md."""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json
from reveal_studio.jobs import changes as ch
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.ranges import PLAN_BOUNDS
from reveal_studio.registry.recipes import RECIPES
from reveal_studio.registry.schema import validate_plan
from reveal_studio.runner.argv import coerce
from reveal_studio.views.director import concept_view

from .conftest import FROZEN_PLAN, REPO
from .test_director_flow import PLAN_R12


def plan(**top: Any) -> Json:
    return {**copy.deepcopy(FROZEN_PLAN), **top}


def step(**keys: Any) -> Json:
    """The test plan with more keys on its rife leg (timeline[1])."""
    p = plan()
    p["timeline"][1].update(keys)
    return p


def faults(p: Any, stills: int = 2) -> list[str]:
    return [f"{ptr}: {text}" for ptr, text in ch.plan_problems(p, stills)]


# ---------------------------------------------------------------- the five loose cases of 2026-12-27


@pytest.mark.parametrize(
    ("loose", "says"),
    [
        (step(n="twelve"), '/timeline/1/n: n takes a whole number, not "twelve"'),
        (step(speed=2), "/timeline/1/speed: speed is no key of a rife step"),
        (step(to=7), "/timeline/1/to: to names still 7, and this job has 2: 0 to 1"),
        (
            plan(timeline=[{"to": 1, "n": 4}, {"key": 1, "hold": 2}]),
            '/timeline/0: the first step is a hold, with "key", and this one is a transition, with "to"',
        ),
        (plan(effects=[{"kind": "parallax"}]), "/effects/0: the effect parallax has no amp, and it needs one"),
    ],
    ids=["a text for n", "an unknown step key", "a still that is not there", "a first step that moves", "no amp"],
)
def test_the_five_plans_that_validate_plan_takes_are_refused(loose: Json, says: str) -> None:
    """e_seams.md 1.3 and the crash of his job of 2026-11-08 (`KeyError: 'amp'` after 19 s). The old check still takes
    all five, so a plan saved before this day still opens. Mutation: any one of the five rules dropped from _Check."""
    validate_plan(loose)
    assert faults(loose) == [says]


def test_a_sound_plan_has_no_fault() -> None:
    """The control of the test above. Mutation: a rule that is too wide (every key of a step against its method's group
    alone, or a still counted from 1) finds something here."""
    assert faults(plan()) == []
    rich = plan(
        effects=[{"kind": "breath", "z": 0.02}, {"kind": "glow", "gain": 0.2, "box": [0, 0, 1, 0.5]}],
        matte={"thr": 6.5, "all": True},
        crop=0.75,
        provenance={"author": "owner"},
    )
    rich["timeline"][1] = {
        "to": 0, "through": [1, 0], "n": 24, "method": "rife", "ease": "linear", "soft": 0.5, "knot_margin": 0.04,
        "rife_scale": 0.5, "leg_anchors": [None, [[1, 2, 3, 4]]], "local": [{"box": [0.1, 0.1, 0.5, 0.5]}],
    }  # fmt: skip
    assert faults(rich) == []
    sheets = {"to": 0, "n": 9, "method": "sheets", "sheets": [{"key": 1, "width": "photo"}, {"key": 0, "width": 0.8}]}
    assert faults(plan(timeline=[{"key": 0, "hold": 1}, sheets])) == []


@pytest.mark.parametrize(
    ("bad", "says"),
    [
        (step(n=True), "/timeline/1/n: n takes a whole number, not true"),
        (step(n=-3), "/timeline/1/n: n counts frames, so it is 0 or more, not -3"),
        (step(ease="bounce"), "/timeline/1/ease: ease is one of"),
        (step(margin="wide"), '/timeline/1/margin: margin takes a number, not "wide"'),
        (step(margin=float("nan")), "/timeline/1/margin: margin takes a number, not NaN"),
        (step(through=[1, 5]), "/timeline/1/through: through names still 5"),
        (step(local=[{"box": [0.5, 0.1, 0.2, 0.3]}]), "/timeline/1/local/0/box: box takes four numbers"),
        (step(local=[{"ease": "snap"}]), "/timeline/1/local/0: a local box has no box, and it needs one"),
        (step(local=[7]), "/timeline/1/local/0: local is a list and holds a JSON object in each place, not 7"),
        (step(method="slide"), "/timeline/1: a slide step has no box_a, and it needs one"),
        (plan(matte={"thr": 14, "edge": 2}), "/matte/edge: edge is no key of the change matte"),
        (plan(zoom=2), "/zoom: zoom is no key of the plan"),
        (plan(timeline=[]), "/timeline: the timeline is a list of one step or more"),
        (plan(timeline=[{"key": 0}, 5]), "/timeline/1: a row of timeline is a JSON object, not 5"),
        (plan(timeline=[{"hold": 5}]), "/timeline/0: a hold has no key, and it needs one"),
        (plan(effects={"kind": "glow"}), "/effects: effects is a list"),
        (plan(effects=[{"kind": "zoom"}]), "/effects/0/kind: kind is one of"),
        ([1], ": a plan is a JSON object"),
    ],
)
def test_the_whole_plan_walk_names_the_place_and_the_key(bad: Any, says: str) -> None:
    """Mutation: the walk stopping at the step (a local box or a list's element unread), a bool taken for a number, or
    the count's floor dropped turns its row red."""
    assert faults(bad)[0].startswith(says), faults(bad)


def test_a_key_left_over_from_another_method_stands_but_is_not_written() -> None:
    """A leg switched from rife to dissolve keeps its `margin`, which the renderer does not read. Mutation: the
    leftover refused (a switch of method then needs a change per old key), or key_problem reading the whole family
    (a change could then write a key nothing reads)."""
    left = step(method="dissolve", margin=0.1)
    assert faults(left) == []
    assert ch.key_problem(left, ch.tokens("/timeline/1/margin")) == "margin is no key of a dissolve step"
    assert ch.key_problem(step(), ch.tokens("/timeline/1/margin")) is None


def test_only_a_leaf_key_is_held_against_the_schema() -> None:
    """The main thread's ruling of 2026-12-27: `/timeline`, `/effects` and the whole plan have no entry. Mutation: the
    lists read as keys of the plan refuses every structure edit."""
    p = plan(effects=[{"kind": "breath", "z": 0.02}])
    for path in ("", "/timeline", "/effects", "/timeline/1", "/matte", "/matte/thr", "/effects/0/z", "/crop"):
        assert ch.key_problem(p, ch.tokens(path)) is None, path
    for path, says in (
        ("/timeline/0/n", "n is no key of a hold"),
        ("/effects/0/amp", "amp is no key of the effect breath"),
        ("/matte/x", "x is no key of the change matte"),
        ("/speed", "speed is no key of the plan"),
        ("/provenance", "provenance is written by the studio"),
    ):
        assert (ch.key_problem(p, ch.tokens(path)) or "").startswith(says), path


def test_a_change_answers_for_what_it_adds_and_for_nothing_older() -> None:
    """An older plan with keys SCHEMA.md does not name (the teleport's `flash`, in the frozen plan group-teleport) can
    still be edited, and a removed step does not make the later steps' old faults new. Mutation: the whole list
    compared with its numbers, or `after` returned as it is, turns this red."""
    old = plan(timeline=[{"key": 0}, {"to": 1, "n": 2}, {"to": 2, "n": 2, "method": "teleport", "flash": 1}])
    before = ch.plan_problems(old, 3)
    assert [t for _, t in before] == ["flash is no key of a teleport step"]
    shorter = ch.applied(old, ["timeline", "1"], None)
    assert ch.added(before, ch.plan_problems(shorter, 3)) == []
    worse = ch.applied(old, ["timeline", "2", "n"], "x")
    assert ch.added(before, ch.plan_problems(worse, 3)) == [("/timeline/2/n", 'n takes a whole number, not "x"')]


# ---------------------------------------------------------------- the pointer


def test_a_pointer_reads_writes_and_removes_without_touching_its_plan() -> None:
    """Mutation: `applied` working in place changes the base plan every later read starts from."""
    p = plan()
    was = copy.deepcopy(p)
    assert ch.value_at(p, ch.tokens("/timeline/1/n")) == (True, 2)
    for absent in ("/timeline/1/margin", "/timeline/9/n", "/timeline/x"):
        assert ch.value_at(p, ch.tokens(absent)) == (False, None), absent
    assert ch.applied(p, ch.tokens("/timeline/1/n"), 7)["timeline"][1]["n"] == 7
    assert "ease" not in ch.applied(p, ch.tokens("/timeline/1/ease"), None)["timeline"][1]
    assert ch.applied(p, [], {"timeline": []}) == {"timeline": []}
    assert p == was
    assert ch.tokens("/a~1b/c~0d") == ["a/b", "c~d"] and ch.pointer(["a/b", "c~d"]) == "/a~1b/c~0d"
    for path, says in (
        ("/timeline/9/n", "the plan holds nothing at /timeline/9"),
        ("/timeline/9", "/timeline/9 names no element: the list holds 4"),
        ("/timeline/x", "names no element"),
        ("/title/x", "the plan holds nothing at /title"),
    ):
        with pytest.raises(StudioError, match=says):
            ch.applied(p, ch.tokens(path), 3)
    for odd in ("timeline/1", None, 4):
        with pytest.raises(StudioError, match="by a path such as /timeline/1/n"):
            ch.tokens(odd)


def test_adding_or_removing_an_element_is_a_change_of_the_whole_list() -> None:
    """The numbers of the later elements move, and other pending changes name them. Mutation: the element's own path
    kept (a pending /timeline/2/n would then land on another step)."""
    p = plan()
    toks, rows = ch.as_list_change(p, ch.tokens("/timeline/1"), None)
    assert toks == ["timeline"] and [("key" in s) for s in rows] == [True, True, False]
    toks, rows = ch.as_list_change(p, ch.tokens("/timeline/-"), {"key": 0})
    assert toks == ["timeline"] and rows[-1] == {"key": 0} and len(rows) == 5
    glow = {"kind": "glow"}
    assert ch.as_list_change(p, ch.tokens("/effects/-"), glow) == (["effects"], [glow])  # the first effect
    assert ch.as_list_change(plan(effects=[glow]), ch.tokens("/effects/0"), None) == (["effects"], None)  # the last one
    assert ch.as_list_change(p, ch.tokens("/timeline/1"), {"to": 1}) == (["timeline", "1"], {"to": 1})


# ---------------------------------------------------------------- the shape of a change


def test_a_change_is_read_into_one_shape() -> None:
    """Mutation: `by` or `proposal` of the body not filled in, or the optional fields dropped."""
    raw: Json = {"target": "plan", "path": "/crf", "to": 12, "why": "sharper", "frames": [3, 9]}
    assert ch.read_change(raw, "director", "p1") == {
        "target": "plan", "path": "/crf", "from": None, "to": 12,
        "by": "director", "why": "sharper", "proposal": "p1", "frames": [3, 9],
    }  # fmt: skip
    raw = {"target": "set", "key": "pane.window[1]", "from": 0.9, "to": 0.8, "mark": "m1", "by": "marks"}
    marked = ch.read_change(raw)
    assert (marked["stage"], marked["by"], marked["mark"]) == ("render", "marks", "m1")
    assert ch.id_of(marked) == "set:render.pane.window[1]"
    assert ch.address(marked) == ("set", "render", "pane.window", "1")


@pytest.mark.parametrize(
    ("raw", "says"),
    [
        ("x", "a change is a JSON object"),
        ({"target": "pixel", "to": 1}, "a change's target is one of"),
        ({"target": "plan", "path": "/crf"}, "says its new value under `to`"),
        ({"target": "plan", "to": 1}, "by a path such as"),
        ({"target": "knob", "key": "seconds", "to": 1}, "a change names its stage"),
        ({"target": "knob", "stage": "render", "to": 1}, "a change of a knob names its key"),
        ({"target": "technique", "to": "director"}, 'says {"flow": ..., "recipe": ...} under `to`'),
        ({"target": "plan", "path": "/crf", "to": 1, "colour": 1}, "a change has no field 'colour'"),
        ({"target": "plan", "path": "/crf", "to": 1, "by": "nobody"}, "a change is written by one of"),
        ({"target": "plan", "path": "/crf", "to": 1, "frames": [1]}, "a change's frames are [first, last]"),
        ({"target": "plan", "path": "/crf", "to": 1, "why": 3}, "a change's why is a text"),
    ],
)
def test_another_shape_is_refused(raw: Any, says: str) -> None:
    """Mutation: a row's own check dropped from read_change turns that row red."""
    with pytest.raises(StudioError) as e:
        ch.read_change(raw)
    assert e.value.code == 400 and says in str(e.value), str(e.value)


def test_equal_means_equal_as_json() -> None:
    """Mutation: a plain == lets true pass for 1, so a stale `from` of true would match a hold of 1."""
    assert ch.same(12, 12.0) and ch.same([1, {"a": 2.0}], [1.0, {"a": 2}]) and ch.same(None, None)
    assert not ch.same(1, True) and not ch.same([1], [True]) and not ch.same({"a": 0}, {"a": False})
    assert not ch.same([1, 2], [1]) and not ch.same({"a": 1}, {"b": 1})


# ---------------------------------------------------------------- a knob


def test_a_knob_is_typed_in_range_and_among_its_choices() -> None:
    """Mutation: the range read from nowhere (coerce checks the choices only), or the loose table dropped: coerce takes
    true for 1, 480.7 for 480, "no" for true and a list for a text."""
    render = stage_def("pair", "render")

    def put(key: str, to: Any, stage: Json = render, **knobs: Any) -> Any:
        return ch.knob_value(stage, key, to, knobs, coerce)

    assert put("seconds", 2) == 2.0 and put("seconds", "2.5") == 2.5 and put("seconds", None) == 1.0
    assert put("preset", "iris") == "iris"
    for key, to, says in (
        ("seconds", 11, "seconds is 0.1 to 10, not 11"),
        ("seconds", True, "seconds takes a number, not true"),
        ("seconds", float("nan"), "seconds takes a number, not nan"),
        ("seconds", "soon", "knob seconds takes a float, not 'soon'"),
        ("draft", 480.7, "draft takes a whole number, not 480.7"),
        ("preset", "spin", "the preset is one of"),
        ("anchors", [1, 2], "anchors takes a text"),
        ("zoomy", 1, "the render stage has no knob 'zoomy'"),
    ):
        with pytest.raises(StudioError) as e:
            put(key, to)
        assert e.value.code == 400 and says in str(e.value), str(e.value)
    with pytest.raises(StudioError, match="depth_maps takes true or false"):
        put("depth_maps", "no", stage_def("loop", "registration"))
    # an align fine-tune value may go further in the loose mode, and unset is its default
    align = stage_def("align", "align")
    assert put("dx", 0.1, align, mode="loose") == 0.1 and put("dx", None, align) is None
    with pytest.raises(StudioError, match=r"dx is -0\.05 to 0\.05, not 0\.1"):
        put("dx", 0.1, align, mode="reshot")


# ---------------------------------------------------------------- the director's --set table

DISC: Json = {
    "id": "d",
    "container": {"kind": "disc", "params": {"sky": {"shape": "radial"}}},
    "pullback": {"parallax": {"kind": "depth", "gain": 0.4}, "params": {}},
    "params": {"end_scale": 0.2, "key_start": 0.1, "key_end": 0.5, "key_band": 0.2},
    "motion": {"kind": "continuous"},
    "transforms": [{"name": "sun", "by": "recede", "params": {"soften": 0.3}}],
}
RECT: Json = {"id": "r", "container": {"kind": "rect", "spec": {"reflect": 0.3}}, "transforms": []}


@pytest.mark.parametrize("concept", [*PLAN_R12["concepts"], DISC, RECT, {"id": "bare"}], ids=lambda c: str(c["id"]))
def test_a_set_keys_value_is_the_one_the_plan_panel_shows(settings: Any, concept: Json) -> None:
    """`from` is compared with it, and an index lands in it: another value than the page's would answer 409 to a change
    nobody made stale. On 2026-12-27 the two agreed on all 2,306 rows of the frozen plans' concepts. Mutation: a row
    dropped from OWN, or a kind's own default not read."""
    v = concept_view(settings, "x", copy.deepcopy(concept))
    rows = [r for r in v["globals"] + v["sky"] + [r for t in v["transforms"] for r in t["rows"]] if not r["readonly"]]
    assert len(rows) >= 44
    for r in rows:
        assert ch.set_default(concept, r["set_key"]) == r["default"], r["set_key"]


def test_a_set_key_is_one_that_reaches_a_frame() -> None:
    """Mutation: set_key_problem alone (it lets every key of a named transform through) takes the last two rows."""
    c1 = PLAN_R12["concepts"][0]
    assert ch.set_row(c1, "pane.window")["type"] == "list" and ch.set_row(c1, "sky.shape")["type"] == "str"
    for key, says in (
        ("speed", "speed is a key director_render.py never reads"),
        ("ghost.window", "ghost.window names no transform of the concept"),
        ("pane.ease", "pane.ease reaches no frame"),
        ("pane.glitter", "pane.glitter is no key of the director's table"),
        ("pane.soften", "pane.soften reaches no frame: pane is a keyframe_chain, which does not read soften"),
    ):
        with pytest.raises(StudioError) as e:
            ch.set_row(c1, key)
        assert says in str(e.value), str(e.value)
    assert {r["type"] for r in SET_KEYS} <= set(ch.WORDS)


def test_a_set_value_has_its_rows_type_choices_and_range() -> None:
    """Mutation: the pair rule dropped (a window of three numbers reaches the renderer), or a list's kind not kept."""
    c1 = PLAN_R12["concepts"][0]
    for key, ok in (
        ("pane.window", [0.3, 0.9]), ("pane.times", "arc"), ("pane.times", [0.2, 0.6]), ("parallax_gain", 0.5),
        ("parallax_sources", ["A"]), ("front_ids", [2, 3]), ("end_kind", "edge_reveal"), ("pane.skip", True),
    ):  # fmt: skip
        ch.set_value(c1, key, ok)
    for key, bad, says in (
        ("pane.window", [0.3, 0.6, 0.9], "pane.window is a pair of numbers"),
        ("pane.window", [0.3, "x"], "pane.window holds numbers"),
        ("pane.window", 0.4, "pane.window takes a list, not 0.4"),
        ("pane.times", [None], "pane.times holds numbers"),
        ("parallax_gain", 1.5, "parallax_gain is 0 to 1, not 1.5"),
        ("parallax_sources", ["C"], "parallax_sources holds ['A', 'B']"),
        ("end_kind", "spin", "end_kind is one of"),
        ("pane.skip", 1, "pane.skip takes true or false"),
    ):
        with pytest.raises(StudioError) as e:
            ch.set_value(c1, key, bad)
        assert says in str(e.value), str(e.value)
    for odd in ("a.b.c", "pane.window[x]", "pane.window[1][2]", ""):
        with pytest.raises(StudioError, match="is no --set key"):
            ch.set_parts(odd)


FIRST = {"key": 0, "hold": 3}


@pytest.mark.parametrize(
    ("steps", "says"),
    [
        ([FIRST, {"to": 0, "n": 8}], "this leg would go from still 0 to still 0 and show nothing"),
        ([FIRST, {"to": 1, "n": 8}, {"to": 1, "n": 4, "method": "morph"}], "from still 1 to still 1"),
        ([FIRST, {"to": 0, "n": 8, "through": []}], "from still 0 to still 0"),
    ],
)
def test_a_leg_from_a_still_to_itself_is_refused(steps: list[Json], says: str) -> None:
    """The drive's F9: its two ends are one picture, `loop_seq.py` wrote NaN for it, and the job never opened again.
    Mutation: the walk left out of the strict check."""
    assert any(says in f for f in faults({**plan(), "timeline": steps}))


def test_what_comes_back_to_its_own_still_is_sound() -> None:
    """Every frozen loop plan and every recipe's start: a wipe over its own still, a chain through others. Mutation: the
    rule without its exceptions refuses 14 frozen plans."""
    frozen = sorted((REPO / "scripts/research/plans/loops").glob("*.json"))
    assert len(frozen) > 50
    plans = [(p.stem, json.loads(p.read_text())) for p in frozen]
    plans += [(r["id"], r["start"](n, {})) for r in RECIPES if callable(r["start"]) for n in (2, 3, 5)]
    bounded = {p.split(".")[-1] for p in PLAN_BOUNDS}
    for name, p in plans:
        said = [text for _, text in ch.plan_problems(p, 99)]
        assert not [t for t in said if "show nothing" in t or (t.split()[0] in bounded and " is " in t)], (name, said)


@pytest.mark.parametrize(
    ("key", "value", "says"),
    [
        ("gif_long", 0, "gif_long is 160 to 4000, not 0"),
        ("crop", 0, "crop is 0.1 to 1, not 0"),
        ("crf", 90, "crf is 0 to 51, not 90"),
    ],
)
def test_a_number_the_renderer_cannot_take_is_refused(key: str, value: float, says: str) -> None:
    """The review's F4: a zero was stored, and the draft failed. Mutation: the row left out of PLAN_BOUNDS."""
    assert faults(plan(**{key: value})) == [f"/{key}: {says}"]


def test_a_length_has_an_end() -> None:
    p = {**plan(), "timeline": [FIRST, {"to": 1, "n": 1_000_000}]}
    assert "/timeline/1/n: n is 0 to 600, not 1e+06" in faults(p)


@pytest.mark.parametrize(
    ("flow", "stage", "key", "value", "says"),
    [
        ("loop", "render", "fps", 0, "fps is 1 to 120, not 0"),
        ("loop", "render", "draft", 1, "draft is 0 or 160 to 8000, not 1"),
        ("loop", "registration", "long", 1_000_000, "long is 160 to 8000, not 1e+06"),
        ("loop", "registration", "min_inliers", 0, "min_inliers is 4 to 100000, not 0"),
        ("pair", "render", "fps", -3, "fps is 1 to 120, not -3"),
        ("pair", "render", "max_long", 12, "max_long is 0 or 16 to 8000, not 12"),
        ("director", "render", "seconds", 0, "seconds is 0.01 to 60, not 0"),
        ("director", "render", "fps", float("inf"), "knob fps takes a int, not inf"),
        ("align", "measure", "strip", 0, "strip is 8 to 5000, not 0"),
    ],
)
def test_a_setting_its_script_cannot_take_is_refused_before_the_run(
    flow: str, stage: str, key: str, value: float, says: str
) -> None:
    """The same for a stage's settings, on both ways in: a stored change, and a run that names its settings. Mutation:
    the bound left out of `coerce`."""
    s = stage_def(flow, stage)
    with pytest.raises(StudioError) as e:
        coerce(s, {key: value})
    assert (e.value.code, str(e.value)) == (400, says)
    with pytest.raises(StudioError):
        ch.knob_value(s, key, value, {}, coerce)


def test_a_name_that_no_folder_can_have_is_refused_at_the_change() -> None:
    """The review's N5. Mutation: the name's own rule asked at the run only."""
    s = stage_def("loop", "render")
    assert ch.knob_value(s, "name", "slow_one", {}, coerce) == "slow_one"
    with pytest.raises(StudioError, match="a clip's name is letters"):
        ch.knob_value(s, "name", "a/b", {}, coerce)


@pytest.mark.parametrize("token", ["01", "00", "\u0661", "1 ", "+1", "-1"])
def test_one_place_has_one_name(token: str) -> None:
    """The review's N1: `/timeline/01/n` and `/timeline/1/n` were two rows on one key. Mutation: `isdecimal`."""
    p = plan()
    assert ch.value_at(p, ["timeline", token]) == (False, None)
    with pytest.raises(StudioError):
        ch.applied(p, ["timeline", token], {"key": 0})
