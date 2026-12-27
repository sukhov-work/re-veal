"""The first director plan by rule (jobs/marks_plan.py): what the marks decide, the plan's values against the recipe's
own, and every refusal's reason. The rows are the ones marks_to_layers.py wrote on 2026-12-27 for the photos of
`mismatch_3` and `mismatch_4` (window, whole photo, two people, two suns), cut to the keys the rule reads."""

from __future__ import annotations

import copy
from typing import Any

import pytest

from reveal_studio.fs import Json
from reveal_studio.jobs.marks_plan import LIGHT, NO_STILL, WINDOW, decide
from reveal_studio.jobs.plans import validate_director_plan
from reveal_studio.registry.recipes import BY_ID
from reveal_studio.views.director import SET_KEYS, _effective, _sky_default

QUAD = [[741.9, 208.8], [1540.0, 108.0], [1540.0, 715.9], [741.9, 651.1]]


def fit(quad: float, disc: float, points: Any = None, box: Any = None) -> Json:
    return {
        "quad": {"points": points or QUAD, "overlap": quad},
        "disc": {"center": [1159.0, 411.0], "radius": 478.5, "overlap": disc},
        "rect": {"box": box or [740, 110, 1537, 713], "overlap": 0.8},
        "best": "quad" if quad >= disc else "disc",
    }


def row(mid: str, side: str, partner: str | None, **more: Any) -> Json:
    base: Json = {
        "mark": mid,
        "side": side,
        "element": int(mid[1:]),
        "group": "object",
        "label": "",
        "colour": "red",
        "meaning": "becomes",
        "partner": partner,
        "surface": False,
        "share": 0.1,
        "box": [100, 100, 400, 400],
        "mean_L": 120.0,
        "fit": fit(0.6, 0.4),
        "light": None,
        "inside": {},
    }
    return {**base, **more}


WHOLE = row("m1", "A", "m2", share=1.0, surface=True, fit=fit(1.0, 1.0), light={"center": [1728.7, 164.2],
            "radius": 8.9, "cut_L": 241, "peak_L": 255.0, "steady_levels": 24, "roundness": 0.942})  # fmt: skip
"""The whole of photo A: a lamp on its wall reads as a round light of 9 px, which is no subject."""
PANE = row("m2", "B", "m1", label="window", share=0.1507, surface=True, fit=fit(0.986, 0.596), light={"center": [1428.6,
           268.7], "radius": 56.3, "cut_L": 229, "peak_L": 255.0, "steady_levels": 44, "roundness": 0.422})  # fmt: skip
MAN_A = row("m3", "A", "m4", label="man in yellow", group="person", colour="blue", fit=fit(0.635, 0.241))
MAN_B = row("m4", "B", "m3", label="front man", group="person", colour="blue", fit=fit(0.69, 0.419))
SUN_A = row("m1", "A", "m2", label="sun", share=0.0045, light={"center": [940.8, 224.5], "radius": 39.5, "cut_L": 217,
            "peak_L": 255.0, "steady_levels": 72, "roundness": 0.937})  # fmt: skip
SUN_B = row("m2", "B", "m1", label="sun", share=0.0045, light={"center": [962.4, 459.6], "radius": 32.6, "cut_L": 237,
            "peak_L": 255.0, "steady_levels": 24, "roundness": 0.915})  # fmt: skip
CITY_A = row("m3", "A", "m4", label="the city", box=[0, 300, 1700, 640], mean_L=20.0)
CITY_B = row("m4", "B", "m3", label="the port", box=[100, 560, 1900, 760], mean_L=25.0)


def doc(*marks: Json, canvas: tuple[int, int] = (1920, 1440), base: bool = False) -> Json:
    return {
        "pair": "bar_lounge",
        "canvas": list(canvas),
        "tables": {"A": {"base": base}, "B": {"base": base}},
        "marks": copy.deepcopy(list(marks)),
        "marks_sha256": "f" * 64,
    }


def test_a_mark_over_photo_a_and_a_window_on_b_make_the_pane_plan() -> None:
    """Mutation: the four corners not taken from the fit, or the plan claiming a still it does not have."""
    got = decide(doc(WHOLE, PANE))
    assert (got["recipe"], got["used"], got["left"]) == (WINDOW, ["m1", "m2"], [])
    plan = got["plan"]
    validate_director_plan(plan)
    assert plan["pair"] == "bar_lounge" and plan["rule"]["marks_sha256"] == "f" * 64
    c = plan["concepts"][0]
    assert c["container"]["kind"] == "quad" and c["container"]["spec"]["points"] == QUAD
    (chain,) = c["transforms"]
    assert chain["by"] == "keyframe_chain" and chain["params"] == {"keyframes": [], "frame": "A", "direct": True}
    assert c["helper"] is None and got["words"] == NO_STILL and "No generated still" in chain["note"]
    # director_page.py prints these keys of every plan and raises without one
    assert set(plan["reading"]) == {"a", "b"} and {"model", "brief", "prompt_sha256"} <= set(plan["planner"])


@pytest.mark.parametrize(
    ("marks", "recipe", "differs"),
    [
        # a table of painted things alone: nothing is pushed out of the frame; a direct chain has no still to time
        ((WHOLE, PANE), WINDOW, {"parallax_push", "<keyframe_chain>.times"}),
        # the lights are measured inside the marks; without a marked band there is no morph
        ((SUN_A, SUN_B), LIGHT, {"<recede>.blob_frac", "<recede>.blob_L", "<recede>.min_L", "<morph_to>.window"}),
    ],
)
def test_the_plans_values_are_the_recipes_own(marks: tuple[Json, ...], recipe: str, differs: set[str]) -> None:
    """Every start value of registry/recipes.py is what the plan holds, read as the plan panel reads it, but the named
    ones. Mutation: a value typed into the rule that later drifts from the recipe (a feather of 24) turns this red."""
    c = decide(doc(*marks))["plan"]["concepts"][0]
    beats = {t["by"]: t for t in c["transforms"]}
    sky = {r["set_key"]: r for r in SET_KEYS if r["scope"] == "sky"}
    held: Json = {}
    start = BY_ID[recipe]["start"]
    assert not callable(start)
    for change in start:
        key = change["key"]
        if key.startswith("<"):
            by, param = key[1:].split(">.")
            t = beats.get(by, {})
            held[key] = t.get(param) if param == "window" else (t.get("params") or {}).get(param)
        elif key in sky:
            held[key] = _sky_default(sky[key], c)
        else:
            held[key] = _effective(key, c)[0]
    assert {ch["key"] for ch in start if held[ch["key"]] != ch["to"]} == differs


def test_a_full_table_keeps_the_accepted_front() -> None:
    """With a catalogued table under the marks the accepted values stand: the groups decide what is in front, pushed out
    of the frame. Mutation: `front_groups` emptied there too (no ceiling and no man in front of the pane)."""
    spec = decide(doc(WHOLE, PANE, base=True))["plan"]["concepts"][0]
    assert "front_groups" not in spec["container"]["spec"] and spec["pullback"]["parallax"]["push"] == 1.5
    own = decide(doc(WHOLE, PANE))["plan"]["concepts"][0]
    assert own["container"]["spec"]["front_groups"] == [] and own["pullback"]["parallax"]["push"] == 0.0


def test_what_stands_before_the_pane_is_forced_in_front() -> None:
    """A mark that says so, and a thing that covers a part of the pane whatever it says. Mutation: the share inside the
    pane ignored (photo A then covers the man), or a thing of photo A taken for one of B."""
    sofa = row("m5", "B", None, label="sofa", meaning="stays in front", colour="green")
    near = {**MAN_B, "inside": {"m2": 0.31}}
    far_a = row("m6", "A", None, label="fence", meaning="stays in front", colour="white")
    got = decide(doc(WHOLE, PANE, MAN_A, near, sofa, far_a))
    assert got["plan"]["concepts"][0]["container"]["spec"]["front_ids"] == [4, 5]
    assert got["used"] == ["m1", "m2", "m4", "m5"]
    left = {x["mark"]: x["why"] for x in got["left"]}
    assert set(left) == {"m3", "m6"} and "only a thing of photo B" in left["m6"] and "director" in left["m3"]


def test_two_suns_make_the_light_plan_from_their_own_measures() -> None:
    """Mutation: the accepted clip's radius or cut (33 px, 220) in place of this pair's."""
    got = decide(doc(SUN_A, SUN_B, canvas=(1920, 1092)))
    assert got["recipe"] == LIGHT
    c = got["plan"]["concepts"][0]
    a, b = c["anchors"][0]["a"], c["anchors"][0]["b"]
    assert (a["kind"], a["min_L"], b["kind"], b["frac"]) == ("circle_fit", 217, "bright_disc", 0.929)
    assert a["box"] == [862, 146, 1020, 304]  # the sun's centre and twice its radius
    assert c["pullback"]["params"]["end_scale"] == round(32.6 / 39.5, 3)
    assert c["container"]["spec"] == {"center": [962.4, 459.6], "radius": 32.6}
    assert c["container"]["params"]["sky"]["shape"] == "radial_out" and "outward" in got["notes"][0]
    assert c["pullback"]["parallax"]["sources"] == ["B"]  # no depth over a whole sky of photo A


def test_a_marked_skyline_moves_with_the_light_as_in_the_accepted_clip() -> None:
    """Mutation: the band's two elements swapped, or the outward sky kept beside the band."""
    got = decide(doc(SUN_A, SUN_B, CITY_A, CITY_B, canvas=(1920, 1092)))
    c = got["plan"]["concepts"][0]
    assert [t["by"] for t in c["transforms"]] == ["colour", "morph_to", "recede"]
    assert (c["transforms"][1]["a"]["ids"], c["transforms"][1]["b"]["ids"]) == ([3], [4])
    assert c["container"]["params"]["sky"]["shape"] == "radial" and got["notes"] == [] and got["left"] == []
    assert c["pullback"]["parallax"]["a_elements"] == [3]


@pytest.mark.parametrize(
    ("marks", "why"),
    [
        ((), "no mark on photo A has a partner"),
        ((row("m1", "A", None), row("m2", "B", None, colour="blue")), "no mark on photo A has a partner"),
        (({**WHOLE, "share": 0.3}, PANE), "covers 30 % of photo A"),
        ((WHOLE, {**PANE, "fit": fit(0.69, 0.42)}), "no four sides"),  # the outline of a man
        ((WHOLE, {**PANE, "fit": fit(0.8, 0.97)}), "is round"),
        ((WHOLE, {**PANE, "fit": fit(0.98, 0.6, [[10, 10], [200, 10], [200, 200], [10, 200]])}), "too small"),
        # a far light in a small mark is another technique; one lost in a mark ten times its size is no light
        ((SUN_A, {**SUN_B, "share": 0.0004, "light": {**SUN_B["light"], "radius": 9.0}}), "0.23 times"),
        ((SUN_A, {**SUN_B, "light": {**SUN_B["light"], "radius": 5.0}}), "sun on photo B is none: paint close"),
        ((MAN_A, MAN_B), "covers 10 % of photo A"),
        ((WHOLE, PANE, {**WHOLE, "mark": "m5", "partner": "m6"}, {**PANE, "mark": "m6", "partner": "m5"}), "more than"),
    ],
)  # fmt: skip
def test_marks_that_decide_nothing_say_why(marks: tuple[Json, ...], why: str) -> None:
    """Mutation: a rule that guesses (a plan from two people, whom every morph failed) turns this red."""
    got = decide(doc(*marks))
    assert got["plan"] is None and got["recipe"] is None and why in got["why"], got["why"]


def test_a_lamp_somewhere_in_a_mark_over_the_whole_photo_is_no_light() -> None:
    """The lamp on the bar's wall is round and bright and fills 0.01 % of the mark. Mutation: the share of the mark
    dropped (the lamp then lands on the window's bright sky)."""
    glow = {**PANE, "light": {**PANE["light"], "roundness": 0.9, "radius": 200.0}}
    assert decide(doc(WHOLE, glow))["recipe"] == WINDOW


def test_the_squeeze_is_said() -> None:
    """Mutation: a tall narrow window taken without a word."""
    tall = {**PANE, "fit": fit(0.98, 0.5, [[700, 100], [1000, 100], [1000, 1300], [700, 1300]])}
    notes = decide(doc(WHOLE, tall))["notes"]
    assert any("narrower in the pane" in n and "0.19 times" in n for n in notes)


def test_the_recipes_row_is_not_changed_by_a_plan() -> None:
    """Mutation: the plan holding the recipe's own list (an edit of the plan then moves the registry)."""
    plan = decide(doc(WHOLE, PANE))["plan"]
    plan["concepts"][0]["transforms"][0]["window"][0] = 0.9
    assert decide(doc(WHOLE, PANE))["plan"]["concepts"][0]["transforms"][0]["window"] == [0.3, 0.92]


def test_the_reason_speaks_of_the_recipe_he_pressed() -> None:
    """He pressed "One light becomes the other" and painted two dark things. The page then said "Mark photo A whole",
    the advice for the window (the critique's finding 4). A label is never asked for: two bright discs without one
    decide the plan by themselves. Mutation: the reason of the pane given whatever he pressed."""
    dark = (row("m1", "A", "m2"), row("m2", "B", "m1"))
    pane, light = decide(doc(*dark))["why"], decide(doc(*dark), LIGHT)["why"]
    assert "a window needs a mark over half of it" in pane
    want = (
        "neither the red mark on photo A nor the red mark on photo B holds a bright round light: paint close round it"
    )
    assert light == want
    suns = doc({**SUN_A, "label": ""}, {**SUN_B, "label": ""}, canvas=(1920, 1092))
    assert decide(suns)["recipe"] == LIGHT == decide(suns, LIGHT)["recipe"]
