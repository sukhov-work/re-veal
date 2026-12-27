"""The fault table, the rules that a number on disk fires, and the knowledge the director's request carries.

Every rule has a case that fires and one that stays silent (CASES), and its changes pass the strict check of
jobs/changes.py on a job whose clip is the one the case describes. The integration test runs every rule on the clips he
accepted and refused.

Mutation applied once on 2026-12-27, to a copy: the inner hold's frames left out of the new chain's sum turned
test_a_chain_keeps_the_clips_length_and_the_steps_round_it and the case l1 red; restored, all pass."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.changes import plan_problems, set_value
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.store import create_job
from reveal_studio.jobs.work import refusals
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.fault_rules import JUMP, STALL, jumps_in, runs_under
from reveal_studio.registry.faults import FAULTS, RULES, rule_proposals
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.knowledge import knowledge_for
from reveal_studio.registry.recipes import BY_ID, RECIPES
from reveal_studio.registry.rulings import NEVER_PROPOSE, RULINGS, SCOPED, flow_of
from reveal_studio.registry.schema import PLAN_SCHEMA
from reveal_studio.registry.signals import clip_signals, loop_signals
from reveal_studio.runner.argv import coerce
from reveal_studio.views import measures
from reveal_studio.views.align import SUBJECT_FLOOR

from .conftest import REPO
from .test_recipes import CHECKER, blocks, mark, report

TWO = {"stills": 2, "pair_class": "B", "relation_long": 1920, "matched_points": 6}
PLANS_KEYS = {e["key"] for e in PLAN_SCHEMA}


def pair_clip(**knobs: Any) -> Json:
    base = {"preset": "morph", "seconds": 1.0, "anchors": "", "anchor_falloff": 0.45, "draft": 0}
    return {"kind": "full", "name": "r1", "knobs": {**base, **knobs}}


def loop_clip(timeline: list[Json], steps: list[float] | None = None, **plan: Any) -> Json:
    """A loop's clip: its plan, the frames each step makes, and a step series (2 grey levels unless the case says)."""
    made: list[str] = []
    step_of: list[int] = []
    for i, st in enumerate(timeline):
        n = st.get("hold", 1) if "key" in st else st.get("n", 0)
        made += ["none (photo)" if "key" in st else "rife"] * n
        step_of += [i] * n
    clip = {"kind": "draft", "name": "d1", "knobs": {"draft": 480}, "plan": {"timeline": timeline, **plan}}
    return {**clip, "frames": len(made), "made": made, "step_of": step_of, "steps": steps or [2.0] * (len(made) - 1)}


CONCEPT: Json = {
    "id": "c1",
    "motion": {"kind": "continuous"},
    "container": {"kind": "quad"},
    "transforms": [
        {"name": "pane", "by": "keyframe_chain", "window": [0.3, 0.92], "params": {"times": [0.4], "keyframes": ["k"]}},
        {"name": "sun", "by": "recede", "window": [0.2, 1.0], "b": {"kind": "point"}, "params": {}},
    ],
}


def directed_clip(table: Json | None = None, concept: Json | None = None, **info: Any) -> Json:
    numbers = {"frames": 90, "seconds": 3.0, "motion": {"kind": "continuous", "beats": []}, "quad": [[0, 0]]}
    knobs = {"concept": "c1", "set": {"front_margin": 0.3, "parallax_push": 1.5, **(table or {})}}
    plan = {"pair": "p", "concepts": [{**CONCEPT, **(concept or {})}]}
    clip = {"kind": "full", "name": "p_c1", "knobs": knobs, "plan": plan}
    return clip | numbers | info


BOX_A, BOX_B = [0.1, 0.1, 0.3, 0.9], [0.6, 0.1, 0.8, 0.9]
SHEET = {"key": 1, "side": "+", "carry": 0.0}


def wipe(**more: Any) -> Json:
    step = {"to": 0, "n": 9, "method": "sheets", "sheets": [SHEET], "motion": "lateral", **more}
    return loop_clip([{"key": 0, "hold": 3}, step])


def legs(*steps: Json) -> Json:
    return loop_clip([{"key": 0, "hold": 3}, *steps])


def dips(at: int, to: int, n: int, low: float = 0.1) -> list[float]:
    """A step series of n values at 2 grey levels that lies under the stall bar from `at` to `to`."""
    return [low if at <= i <= to else 2.0 for i in range(n)]


BREATH = loop_clip([{"key": 0, "hold": 9}], dips(3, 5, 8), effects=[{"kind": "breath", "z": 0.02}])
CHAIN = {"to": 0, "through": [1, 2], "n": 9, "method": "rife", "ease": "accel"}
WATCHED = {"name": "lamp", "box": [10, 20, 60, 80], "px": 7.9}
PASS = [{"to": 1, "n": 4}, {"key": 1, "hold": 8}, {"to": 2, "n": 4}, {"key": 2, "hold": 9}, {"to": 0, "n": 4}]
DECEL = [2.0, 2.0, 2.0, 10.2, 1.0, 9.0, 1.0, 2.0]
STRANGERS: Json = {**TWO, "kind": "pane"}

# The rule, the signals that make it fire, those that keep it silent, and the values its changes set.
CASES: list[tuple[str, str, Json, Json, list[Any]]] = [
    (
        "p2",
        "pair",
        {**TWO, "clip": pair_clip(anchors="1,1,2,2;3,3,4,4;5,5,6,6", anchor_falloff=0)},
        {**TWO, "clip": pair_clip(anchor_falloff=0)},
        [0.45],
    ),
    (
        "p3",
        "pair",
        {**STRANGERS, "clip": pair_clip(anchors="1,1,2,2;3,3,4,4;5,5,6,6")},
        {**STRANGERS, "clip": pair_clip(anchors=";".join(["1,1,2,2"] * 7))},
        [{"flow": "director", "recipe": "through_the_window"}],
    ),
    (
        "p4",
        "pair",
        {"pair_class": "A", "move_px": 63.7, "kind": "moved", "clip": pair_clip(seconds=3.0)},
        {"pair_class": "A", "move_px": 15.1, "clip": pair_clip(seconds=3.0)},  # a repaint nobody named: 3 s was picked
        [2.0],
    ),
    (
        "p12",
        "pair",
        {**TWO, "kind": "one_scene", "clip": pair_clip()},
        {**TWO, "clip": pair_clip()},
        [{"flow": "pair", "recipe": "hand_anchored"}],
    ),
    (
        "p_preset",
        "pair",
        {**STRANGERS, "clip": pair_clip(preset="snap-morph")},
        {**STRANGERS, "relation_long": 480, "clip": pair_clip()},
        [{"flow": "director", "recipe": "through_the_window"}],
    ),
    (
        "p28",
        "director",
        {"clip": directed_clip(concept={"motion": None}, motion={"kind": "legacy"}, motion_pauses=28, motion_jumps=11)},
        {"clip": directed_clip(motion_pauses=17, motion_jumps=0)},
        ["continuous"],
    ),
    (
        "p29",
        "director",
        {"clip": directed_clip({"guard": False}, b_inside_first=9, motion={"beats": [{"window": [0.1, 0.8]}]})},
        {"clip": directed_clip(b_inside_first=9, motion={"beats": [{"window": [0.1, 0.8]}]})},  # accepted: guard on
        [True],
    ),
    (
        "p31",
        "director",
        {"clip": directed_clip({"pane.window": [0.3, 0.85], "pane.times": [0.55]})},
        {"clip": directed_clip()},
        [[0.3, 0.92], [0.4]],
    ),
    (
        "p32",
        "director",
        {"clip": directed_clip({"front_per_element": False, "parallax_push": 2.5})},
        {"clip": directed_clip()},
        [True, 1.5],
    ),
    ("p34", "director", {"clip": directed_clip({"sky.shape": "frame"})}, {"clip": directed_clip()}, ["radial"]),
    (
        "p35",
        "director",
        {"clip": directed_clip(halo_ring_max=10.7)},
        {"clip": directed_clip(halo_ring_max=6.1)},
        ["radial_out", False],
    ),
    (
        "p38",
        "director",
        {"clip": directed_clip(layers=[{"name": "sun", "by": "recede"}])},
        {"clip": directed_clip(layers=[{"name": "sun", "by": "recede", "end_blob": {"axes_B": [34.8, 31.7]}}])},
        ["b_blob"],
    ),
    ("p41", "director", {"clip": directed_clip({"front_margin": 0.05})}, {"clip": directed_clip()}, [0.3]),
    (
        "p52",
        "align",
        {"reveal": {"mode": "reshot", "points": 86, "on_subject": 0.0}},
        {"reveal": {"mode": "reshot", "points": 86, "on_subject": 0.4}},
        ["surface"],
    ),
    (
        "p53",
        "align",
        {"clip": {"kind": "full", "name": "w", "knobs": {"frame": "before"}}},
        {"clip": {"kind": "full", "name": "w", "knobs": {"frame": "after"}}},
        ["after"],
    ),
    (
        "l1",
        "loop",
        {"stills": 3, "clip": legs(*PASS)},
        {"stills": 3, "clip": legs(*[{**x, "hold": 1} if "hold" in x else x for x in PASS])},
        [
            [
                {"key": 0, "hold": 3},
                {"to": 0, "n": 29, "method": "rife", "through": [1, 2], "ease": "linear", "soft": 0.5}
                | {"knot_margin": 0.04},
            ]
        ],
    ),
    (
        "l6",
        "loop",
        {"stills": 3, "clip": legs(CHAIN) | {"steps": dips(4, 6, 11)}},
        {"stills": 3, "clip": legs(CHAIN) | {"steps": dips(4, 4, 11)}},  # one step is no stall
        ["linear", 0.04],
    ),
    (
        "l7",
        "loop",
        {"stills": 2, "clip": legs({"to": 1, "n": 9, "ease": "sine"}) | {"steps": dips(3, 5, 11)}},
        {"stills": 2, "clip": legs({"to": 1, "n": 9, "ease": "sine"}) | {"steps": dips(0, 1, 11)}},  # a hold's
        [0.04],
    ),
    (
        "l8",
        "loop",
        {"stills": 2, "clip": legs({"to": 1, "n": 6, "ease": "decel"}) | {"steps": DECEL}},
        {"stills": 2, "clip": legs({"to": 1, "n": 6, "ease": "decel"}) | {"steps": [2.0] * 8}},
        ["linear"],
    ),
    (
        "l10",
        "loop",
        {"stills": 2, "depth_maps": True, "clip": BREATH},
        {"stills": 2, "clip": BREATH},  # no depth maps: the sway could not be rendered
        [{"kind": "parallax", "amp": 0.014}],
    ),
    (
        "l12",
        "loop",
        {"stills": 2, "kind": "big_move", "clip": legs({"to": 1, "n": 8})},
        {"stills": 2, "clip": legs({"to": 1, "n": 8})},  # nobody called it a big move
        [3],
    ),
    (
        "l17",
        "loop",
        {"stills": 3, "clip": legs({"to": 1, "n": 6, "method": "dissolve"})},
        {"stills": 3, "copies": [1], "clip": legs({"to": 1, "n": 6, "method": "dissolve"})},  # to its own lit copy
        ["rife"],
    ),
    (
        "l22",
        "loop",
        {"stills": 2, "clip": legs({"to": 1, "n": 9, "method": "teleport", "out_box": BOX_A, "in_box": BOX_B})},
        {"stills": 2}
        | {"clip": legs({"to": 1, "n": 9, "method": "teleport", "mode": "fade", "out_box": BOX_A, "in_box": BOX_B})},
        [
            {"to": 1, "n": 9, "method": "slide", "ease": "linear", "mode": "dissolve", "box_a": BOX_A, "box_b": BOX_B}
            | {"window_out": [0.0, 0.55], "window_in": [0.45, 1.0]}
            | {"matte_a": {"kind": "grabcut"}, "matte_b": {"kind": "grabcut"}}
        ],
    ),
    (
        "l23",
        "loop",
        {"stills": 2, "clip": legs({"to": 1, "n": 9, "method": "slide", "box_a": BOX_A, "box_b": BOX_B})},
        {"stills": 2}
        | {"clip": legs({"to": 1, "n": 9, "method": "slide", "mode": "dissolve", "box_a": BOX_A, "box_b": BOX_B})},
        ["dissolve", [0.0, 0.55], [0.45, 1.0]],
    ),
    (
        "l24",
        "loop",
        {"stills": 2, "clip": legs({"to": 1, "n": 9, "method": "rise", "ghoul_box": BOX_A, "man_box": BOX_B})},
        {"stills": 2, "clip": legs({"to": 1, "n": 3, "method": "snap"})},
        [{"to": 1, "n": 3, "method": "snap", "blur_frac": 0.022, "direction": "vertical"}],
    ),
    (
        "l28",
        "loop",
        {"stills": 3, "clip": legs({"to": 1, "n": 9, "method": "slices"})},
        {"stills": 3, "clip": wipe()},
        [{"flow": "loop", "recipe": "other_season"}],
    ),
    (
        "l29",
        "loop",
        {"stills": 2, "clip": wipe(sheets=[{"key": 1}])},  # the key is absent: the code's default is 1.0
        {"stills": 2, "clip": wipe()},
        [0.0],
    ),
    ("l30", "loop", {"stills": 2, "clip": wipe(motion="normal")}, {"stills": 2, "clip": wipe()}, ["lateral"]),
    (
        "l31",
        "loop",
        {"stills": 2, "clip": wipe(shadow=0.35, shadow_from="all")},
        {"stills": 2, "clip": wipe(shadow=0.25)},
        ["front"],
    ),
    (
        "l32",
        "loop",
        {"stills": 2, "clip": wipe(objects=[{"box": [1, 1, 9, 9], "lead": 8}])},
        {"stills": 2, "clip": wipe(objects=[{"box": [1, 1, 9, 9]}])},  # the default of 6 was never named
        [4],
    ),
    ("l34", "loop", {"stills": 2, "clip": wipe(shutter=0.3)}, {"stills": 2, "clip": wipe(shutter=0.1)}, [0.0]),
    (
        "l35",
        "loop",
        {"stills": 2, "watched": WATCHED},
        {"stills": 2, "watched": {**WATCHED, "px": 2.14}},  # the leftover of an accepted clip
        ["10,20,60,80"],
    ),
]


def fired(flow: str, signals: Json) -> dict[str, Json]:
    return {p["fault"]: p for p in rule_proposals(flow, signals)}


@pytest.mark.parametrize(("fault", "flow", "yes", "no", "values"), CASES, ids=[c[0] for c in CASES])
def test_a_rule_fires_on_its_sign_and_stays_silent_without_it(
    fault: str, flow: str, yes: Json, no: Json, values: list[Any]
) -> None:
    """Mutation: any rule's comparison turned round, or a change with another value, turns its case red."""
    p = fired(flow, yes)[fault]
    assert [c["to"] for c in p["changes"]] == values
    assert (
        set(p)
        == {
            *("id", "title", "why", "changes", "frames", "expect", "confidence", "render", "fault", "clip"),
        }
        and p["id"] == f"rule_{fault}"
    )
    assert p["confidence"] in ("high", "medium", "low") and p["render"]["draft"] == 480
    assert all(c["by"] == "recipe" and "from" in c and c["from"] != c["to"] for c in p["changes"])
    assert fault not in fired(flow, no)


def test_every_rule_has_a_case_and_a_row_with_a_sign() -> None:
    """Mutation: a rule added without a case, or a rule on a row that says no file shows the fault, turns this red."""
    rows = {f["id"]: f for f in FAULTS}
    assert set(RULES) == {c[0] for c in CASES}
    assert all(rows[c[0]]["flow"] == c[1] and rows[c[0]]["sign"] for c in CASES)


def test_the_stall_and_jump_rules_are_the_viewers_and_their_advice_is_weak() -> None:
    """The bars and the runs of registry/fault_rules.py against views/measures.py. The rule does not predict his grade,
    so its proposals carry `low`. Mutation: STALL at 0.2, or `runs_under` that takes one step for a stall, turns this
    red."""
    assert (STALL, JUMP) == (measures.STALL_BAR, measures.JUMP_RATIO)
    series = [2.0, 0.1, 0.1, 2.0, 0.2, 2.0, 0.0, 0.1, 0.2, 9.0, 1.0, 0.29, 0.3, 0.1, 0.1]
    seen = measures.stalls_and_jumps(series, ["generated"] * (len(series) + 1))
    everywhere = [True] * (len(series) + 1)
    assert runs_under(series, everywhere) == seen["stalls"] == [[1, 2], [6, 8], [13, 14]]
    assert jumps_in(series, everywhere) == seen["jumps"] and seen["jumps"]
    for fault in ("l6", "l7", "l8", "l10"):
        flow, yes = next((c[1], c[2]) for c in CASES if c[0] == fault)
        assert fired(flow, yes)[fault]["confidence"] == "low"
    p = fired("loop", next(c[2] for c in CASES if c[0] == "l6"))["l6"]
    assert p["frames"] == [4, 7] and "0.10 grey levels" in p["why"] and p["render"]["steps"] == [1]


def test_the_wrong_plane_has_the_align_views_bar_and_is_advice() -> None:
    """The bar fires on one correct fit of the catalogue too: 0 of 481 points on the painted box (STUDIO.md section 14).
    Mutation: the bar at 0.2 turns this red."""
    reveal = {"mode": "loose", "points": 100, "on_subject": SUBJECT_FLOOR}
    assert fired("align", {"reveal": reveal}) == {}
    p = fired("align", {"reveal": {**reveal, "on_subject": SUBJECT_FLOOR - 0.01}})["p52"]
    assert (p["confidence"], p["changes"][0]["from"]) == ("low", "loose")
    assert fired("align", {"reveal": {**reveal, "mode": "surface", "on_subject": 0.0}}) == {}


def test_a_chain_keeps_the_clips_length_and_the_steps_round_it() -> None:
    """A snap, its landing and the last hold stay; the two legs round the inner hold join. Mutation: the hold's frames
    left out of the sum turns this red."""
    steps = [{"to": 1, "n": 3, "method": "snap"}, {"key": 1, "hold": 5}, {"to": 2, "n": 6}, {"key": 2, "hold": 5}]
    steps += [{"to": 3, "n": 4}, {"key": 3, "hold": 9}, {"to": 0, "n": 3, "method": "snap"}]
    (change,) = fired("loop", {"stills": 4, "clip": legs(*steps)})["l1"]["changes"]
    new = change["to"]
    assert [st.get("method") for st in new] == [None, "snap", None, "rife", None, "snap"]
    assert (new[3]["through"], new[3]["to"], new[3]["n"]) == ([2], 3, 15)
    frames = [sum(st.get("hold", st.get("n", 0)) for st in t) for t in (change["from"], new)]
    assert frames[0] == frames[1] and plan_problems({"timeline": new}, 4) == []


# ------------------------------------------------------------------ the strict check


def refused(settings: Settings, d: Path, job: Json, changes: list[Json]) -> list[Json]:
    return refusals(settings, d, job, {"changes": changes}, coerce)


@pytest.mark.parametrize("case", [c for c in CASES if c[1] == "loop"], ids=lambda c: c[0])
def test_a_loop_proposal_is_taken_by_the_strict_check(
    settings: Settings, job: tuple[Path, Json], case: tuple[str, str, Json, Json, list[Any]]
) -> None:
    """On a job whose saved plan is the clip's. Mutation: a path that names no key of its step ("speed") turns this
    red."""
    d, j = job
    fault, _, yes, _, _ = case
    if yes["stills"] > 2:
        j = {**j, "inputs": j["inputs"] * 2}
    if yes.get("clip"):
        save_plan(settings, d, j, "clip", yes["clip"]["plan"], author="session")
    changes = [c for c in fired("loop", yes)[fault]["changes"] if c["target"] != "technique"]
    assert not changes or refused(settings, d, j, changes) == []


@pytest.mark.parametrize("case", [c for c in CASES if c[1] in ("pair", "align")], ids=lambda c: c[0])
def test_a_proposal_for_two_photos_is_taken_by_the_strict_check(
    settings: Settings, root: Path, fixture_pair: str, case: tuple[str, str, Json, Json, list[Any]]
) -> None:
    fault, flow, yes, _, _ = case
    job = create_job(settings, flow, fixture=fixture_pair)
    d = root / job["root"]
    knobs = (yes.get("clip") or {}).get("knobs") or {}
    before = [{"target": "knob", "stage": "render", "key": k, "to": v} for k, v in knobs.items()]
    changes = [c for c in fired(flow, yes)[fault]["changes"] if c["target"] != "technique"]
    stage = {"force": True, "changes": [*before, *changes]}
    assert not changes or refusals(settings, d, job, stage, coerce) == []


def test_every_directors_proposal_sets_a_value_its_row_takes() -> None:
    """Mutation: `sky.shape` to "round" in a rule turns this red."""
    for fault, flow, yes, _, _ in CASES:
        if flow == "director":
            for c in fired(flow, yes)[fault]["changes"]:
                set_value(CONCEPT, c["key"], c["to"])


# ------------------------------------------------------------------ the table


def test_the_table_holds_every_row_of_the_two_reports() -> None:
    """Mutation: a row deleted, or one whose number is typed twice, turns this red."""
    ids = [f["id"] for f in FAULTS]
    assert ids == [*(f"p{i}" for i in range(1, 56)), *(f"l{i}" for i in range(1, 43)), "p_preset"]
    assert all(f["source"].startswith("e_recipes_") and f["did"] and f["status"] and f["who"] for f in FAULTS)
    for name, prefix, count in (("e_recipes_pairs.md", "p", 55), ("e_recipes_loops.md", "l", 42)):
        section = report(name).split("\n## E")[1].split("\n## F")[0]
        rows = dict(re.findall(r"^\| (\d+) \| (.+)$", section, re.M))
        assert len(rows) == count
        for f in FAULTS:
            n = f["id"].removeprefix(prefix)
            if n.isdigit() and f["source"].startswith(name):
                for quote in re.findall(r'"([^"]+)"', f["fault"]):
                    assert quote in rows[n].replace("\\|", "|"), (f["id"], quote)


def test_every_fix_names_a_setting_that_exists() -> None:
    """Mutation: a template on `render.speed`, on `sky.colour` or on a plan key SCHEMA.md lacks turns this red."""
    sets = {r["set_key"] for r in SET_KEYS if not r["readonly"]}
    for f in FAULTS:
        for c in f["fix"]:
            if c["target"] == "knob":
                assert c["key"] in {k["key"] for k in stage_def(f["flow"], c["stage"])["knobs"]}, f["id"]
            elif c["target"] == "set":
                assert re.sub(r"^<\w+>", "<name>", c["key"]) in sets, f["id"]
            elif c["target"] == "technique":
                assert BY_ID[c["to"]["recipe"]]["flow"] == c["to"]["flow"], f["id"]
            elif f["flow"] == "loop":
                last = [k for k in c["path"].split("/")[1:] if not k.startswith(("<", "-"))][-1]
                assert last in PLANS_KEYS | {"timeline", "effects"}, (f["id"], c["path"])


@pytest.mark.skipif(not CHECKER.is_file(), reason=f"the no-slop checker is absent at {CHECKER}")
def test_the_sentences_of_the_proposals_pass_the_prose_checker(tmp_path: Path) -> None:
    """Every title, reason and expectation as its case builds it. Mutation: "he refused it" in a reason turns this
    red: the page says "you"."""
    texts = []
    for fault, flow, yes, _, _ in CASES:
        p = fired(flow, yes)[fault]
        texts += [p["title"] + ".", p["why"], p["expect"]]
    assert not blocks(tmp_path, texts)
    assert not [t for t in texts if re.search(r"\b(he|his|him)\b", t)]
    assert not blocks(tmp_path, [f["did"] for f in FAULTS])


# ------------------------------------------------------------------ the knowledge


@pytest.mark.parametrize("flow", ["pair", "director", "align", "loop"])
def test_the_knowledge_is_plain_json_under_its_bound(flow: str) -> None:
    """As the request's file writes it, one key a line. Mutation: the fixes written as whole changes
    (30,588 bytes for the loop) turn this red."""
    k = knowledge_for(flow)
    assert set(k) == {"recipes", "faults", "never"} and json.loads(json.dumps(k)) == k
    assert len(json.dumps(k, indent=1).encode()) < 30_000
    mine = [r["id"] for r in RECIPES if (r["flow"] == "loop") == (flow == "loop")]
    assert [r["id"] for r in k["recipes"]] == mine and not any("trigger" in r for r in k["recipes"])
    assert [f["id"] for f in k["faults"]] == [f["id"] for f in FAULTS if f["flow"] == flow]
    ruled = [r for r in [*RULINGS, *SCOPED] if flow_of(r["knob"]) == flow]
    assert len(k["never"]) == len(ruled) + sum(flow in n["flows"] for n in NEVER_PROPOSE)
    assert all(n["scope"] and n["what"] and n["source"] for n in k["never"])


def test_the_knowledge_says_a_value_in_words() -> None:
    what = {n["what"]: n for f in ("pair", "director", "loop") for n in knowledge_for(f)["never"]}
    assert "timeline[method=slide].mode = fly" in what and "timeline[method=sheets].sheets[*].carry above 0" in what
    assert "render.anchors 4 points or fewer" in what and "render.camera ramp or model" in what
    assert what["render.preset any"]["scope"] == "as the finished clip of two photos that share no geometry"
    assert "render.set.guard = false" in what
    start = next(r for r in knowledge_for("pair")["recipes"] if r["id"] == "flow_morph")["start"]
    assert start == {
        **{"knob render.preset": "morph", "knob render.seconds": 2.0, "knob render.color": 0.7},
        "knob render.warp": 1.0,
    }


# ------------------------------------------------------------------ the clips he graded

ACCEPTED = {  # e_recipes_loops.md A: the run folder and the clips on the pages he accepted
    "2026-10-30/halloween": [
        *("evgen-npc/c1", "evgen-thug/c2", "group-teleport/c2", "zeke-back/c2", "zeke-bite/c1", "talk/c1", "wand/c1"),
        *("group1/c1", "nose/c1", "nose/c2", "sveta-head/c1", "sveta-head/c2"),
    ],
    "2026-11-01/seasons": ["seasons/s6"],
    "2026-11-04/angel": ["angel/a2", "angel/a3"],
    "2026-12-13/fir": ["fir/c1", "fir/c2", "fir/c3", "fir/c4"],
    "2026-12-24/snowman": ["snowman/c4"],
}
REFUSED = [  # the clip, and the row of the table that he named on it
    ("2026-10-30/halloween", "round2/evgen-npc_c1", "evgen-npc", "l1"),
    ("2026-10-30/halloween", "round2/group-teleport_c2", "group-teleport", "l22"),
    ("2026-10-30/halloween", "round3/group-teleport_c2", "group-teleport", "l23"),
    ("2026-10-30/halloween", "round3/zeke-back_c2", "zeke-back", "l24"),
    ("2026-11-01/seasons", "round1/c1", "seasons", "l28"),
    ("2026-11-01/seasons", "round2a/s1", "seasons", "l29"),
    ("2026-12-24/snowman", "snowman/c1", "snowman", "l17"),
]


def graded(run: str, clip: str, seq: str) -> Json:
    """The signals of a graded clip, from its run folder; the test skips on a machine without the runs."""
    root = REPO / "benchmarks/runs" / run
    if not (root / clip / "measure.json").is_file():
        pytest.skip(f"no {run}/{clip} on this machine")
    prep = root / "in" / seq
    numbers = [
        int(n) for f in ("lit.json", "zoom.json") for n in re.findall(r"\d+", " ".join(read_json(prep / f) or {}))
    ]
    s = loop_signals(read_json(prep / "prep.json"), copies=numbers)
    return {**s, "depth_maps": (prep / "depth_k0.npy").is_file(), "clip": clip_signals("loop", root / clip)}


@pytest.mark.integration
def test_the_rules_leave_the_accepted_clips_alone_and_name_the_faults_he_named() -> None:
    """On 20 accepted clips one proposal fires, a weak one on the slow start he had asked for; on seven refused clips
    the row he named fires. Mutation: the `through` test dropped from the inner hold's rule turns this red."""
    fired_on = {}
    for run_, clips in ACCEPTED.items():
        for clip in clips:
            got = fired("loop", graded(run_, clip, clip.split("/")[0]))
            if got:
                fired_on[clip] = {k: p["confidence"] for k, p in got.items()}
    assert sum(map(len, ACCEPTED.values())) == 20 and fired_on == {"evgen-thug/c2": {"l6": "low"}}
    for run_, clip, seq, fault in REFUSED:
        assert fired("loop", graded(run_, clip, seq))[fault]["confidence"] == "high", clip


def test_a_mark_decides_the_technique_of_a_switch() -> None:
    """Without a named kind the preset on two strangers gets no proposal: nothing says which technique. Mutation:
    `_directed` that reads open_recipes too turns this red."""
    from reveal_studio.registry.signals import mark_signals

    s = {**TWO, "clip": pair_clip(preset="snap-morph")}
    assert rule_proposals("pair", s) == []
    size = [100, 100]
    rows = [mark(0, size, [10, 10, 30, 80], "people"), mark(1, size, [50, 10, 70, 80], "people in the lounge")]
    p = fired("pair", {**s, "marks": mark_signals(copy.deepcopy(rows))})["p_preset"]
    assert p["changes"][0]["to"] == {"flow": "director", "recipe": "subject_becomes_subject"}
    assert "6 matched points" in p["why"]
