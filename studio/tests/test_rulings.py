"""The rulings table: a ruled value warns, an unruled one does not, an absent key at a ruled default warns, the ranges,
a stage knob, the 202 body and the record carry the warnings, the plan rows carry theirs, and the why sentences pass
the no-slop checker. Since 2026-12-27 also the director's `--set` table and plan, and the rulings under a condition.

Mutation applied once on 2026-11-05: deleting the `slices` row from RULINGS turned four tests red (4 failed, 211
passed): test_a_ruled_method_warns_with_its_date_and_source, test_a_stage_knob_warns (the render's plan hit is gone),
test_the_record_stores_the_warnings_and_a_run_is_never_refused, and test_registry.py's row count. Restored, 18 pass.
Mutation of 2026-12-27, to a copy: a test on an absent signal that holds turned ten cases of seven tests red;
restored, all pass."""

from __future__ import annotations

import copy
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json
from reveal_studio.jobs.plans import frozen_plans, plans_of, save_plan
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.recipes import signals_for
from reveal_studio.registry.rulings import (
    NEVER_PROPOSE,
    OPS,
    RULINGS,
    SCOPED,
    holds,
    knob_hits,
    plan_hits,
    ruled,
    scoped_hits,
    stage_warnings,
)
from reveal_studio.runner.process import Runner

from .conftest import FROZEN_PLAN, REPO, Client, wait_record

CHECKER = REPO / ".claude/skills/no-slop/scripts/slop-check.py"


def plan_with(step: Json) -> Json:
    """The test plan with its rife leg replaced by `step`."""
    p = copy.deepcopy(FROZEN_PLAN)
    p["timeline"][1] = step
    return p


def test_a_ruled_method_warns_with_its_date_and_source() -> None:
    hits = plan_hits(plan_with({"to": 1, "n": 6, "method": "slices"}))
    assert [(h["knob"], h["path"], h["value"], h["since"], h["absent"]) for h in hits] == [
        ("timeline[*].method", "/timeline/1/method", "slices", "2026-11-01", False)
    ]
    assert hits[0]["source"] == "DECISIONS 2026-11-01; loops.md §3" and "junky" in hits[0]["why"]
    assert plan_hits(plan_with({"to": 1, "n": 6, "method": "rise", "ghoul_box": [0, 0, 1, 1]}))[0]["since"] == (
        "2026-10-30"
    )


def test_an_unruled_plan_does_not_warn() -> None:
    assert plan_hits(FROZEN_PLAN) == []
    a2_shape = plan_with(
        {"to": 1, "n": 12, "method": "rife", "ease": "sine", "margin": 0.04, "local": [{"box": [0.2, 0.5, 0.4, 0.6]}]}
    )
    a2_shape["matte"] = {"all": True}
    a2_shape["effects"] = [{"kind": "breath", "z": 0.018}, {"kind": "parallax", "amp": 0.014, "ref": 0.15}]
    assert plan_hits(a2_shape) == []


@pytest.mark.parametrize(
    ("step", "path", "value"),
    [
        ({"to": 1, "n": 9, "method": "slide", "box_a": [0, 0, 1, 1], "box_b": [0, 0, 1, 1]}, "/timeline/1/mode", "fly"),
        ({"to": 1, "n": 9, "method": "teleport", "out_box": [0.7, 0.1, 0.9, 0.9]}, "/timeline/1/mode", "squeeze"),
        ({"to": 0, "n": 90, "method": "sheets", "sheets": [{"key": 1}]}, "/timeline/1/sheets/0/carry", 1.0),
    ],
    ids=["slide-flies-by-default", "teleport-squeezes-by-default", "a-sheet-carries-by-default"],
)
def test_an_absent_key_whose_code_default_is_ruled_warns(step: Json, path: str, value: Any) -> None:
    (hit,) = plan_hits(plan_with(step))
    assert (hit["path"], hit["value"], hit["absent"]) == (path, value, True)


@pytest.mark.parametrize(
    ("step", "n_hits"),
    [
        ({"to": 1, "n": 9, "method": "slide", "box_a": [0, 0, 1, 1], "box_b": [0, 0, 1, 1], "mode": "dissolve"}, 0),
        ({"to": 1, "n": 9, "method": "teleport", "mode": "fade"}, 0),
        ({"to": 1, "n": 9, "method": "teleport", "mode": "fade", "flash": 2}, 1),
        ({"to": 1, "n": 9, "method": "teleport", "mode": "fade", "flash": 0}, 0),
        ({"to": 0, "n": 90, "method": "sheets", "sheets": [{"key": 1, "carry": 0}, {"key": 2, "carry": 0.0}]}, 0),
        ({"to": 0, "n": 90, "method": "sheets", "sheets": [{"key": 1, "carry": 0}, {"key": 2, "carry": 0.12}]}, 1),
        ({"to": 1, "n": 9, "method": "dissolve", "mode": "fly"}, 0),  # mode means nothing on a dissolve
    ],
    ids=["slide-dissolve", "teleport-fade", "flash-2", "flash-0", "carry-0", "carry-0.12", "fly-off-a-slide"],
)
def test_the_ranges_and_the_method_condition(step: Json, n_hits: int) -> None:
    assert len(plan_hits(plan_with(step))) == n_hits


def test_ruled_compares_types_and_ranges() -> None:
    assert ruled(True, True) and not ruled(True, 1) and not ruled(True, False)
    assert ruled({"min": 1}, 1) and ruled({"min": 1}, 3.5) and not ruled({"min": 1}, 0.99)
    assert ruled({"above": 0}, 0.001) and not ruled({"above": 0}, 0) and not ruled({"above": 0}, True)
    assert not ruled({"min": 1}, "2") and ruled("slices", "slices") and not ruled("slices", "sheets")


def test_a_stage_knob_warns() -> None:
    (hit,) = knob_hits("registration", {"ecc_refine": True, "bg_depth": 0.15})
    assert (hit["knob"], hit["path"], hit["value"], hit["since"]) == (
        "registration.ecc_refine",
        "registration.ecc_refine",
        True,
        "2026-11-04",
    )
    assert knob_hits("registration", {"ecc_refine": False}) == []
    assert stage_warnings("render", {"plan": "frozen:x"}, plan_with({"to": 1, "n": 6, "method": "slices"}))[0][
        "path"
    ] == ("/timeline/1/method")


def test_the_record_stores_the_warnings_and_a_run_is_never_refused(
    runner: Runner, registered: tuple[Path, Json], settings: Settings
) -> None:
    d, j = registered
    rec = runner.start_stage(d, j, stage_def("loop", "registration"), {"ecc_refine": True, "bg_depth": 0.15})
    assert [w["knob"] for w in rec["warnings"]] == ["registration.ecc_refine"]
    done = wait_record(d, rec["id"])
    assert done["state"] == "done" and done["warnings"] == rec["warnings"]
    save_plan(settings, d, j, "ruled", plan_with({"to": 1, "n": 2, "method": "slices"}), "frozen:tiny_a1", "x")
    r2 = runner.start_stage(d, j, stage_def("loop", "render"), {"plan": "job:ruled", "name": "r1", "draft": 480})
    assert [(w["path"], w["value"]) for w in r2["warnings"]] == [("/timeline/1/method", "slices")]
    clean = runner.start_stage(d, j, stage_def("loop", "render"), {"plan": "frozen:tiny_a1", "name": "c", "draft": 480})
    assert clean["warnings"] == []
    for r in (r2, clean):
        wait_record(d, r["id"])


def test_the_plan_rows_carry_their_warnings(settings: Settings, job: tuple[Path, Json]) -> None:
    d, j = job
    save_plan(settings, d, j, "squeeze", plan_with({"to": 1, "n": 4, "method": "teleport"}), "frozen:tiny_a1", "x")
    (row,) = plans_of(settings, d)
    assert [(w["path"], w["value"], w["absent"]) for w in row["warnings"]] == [("/timeline/1/mode", "squeeze", True)]
    assert frozen_plans(settings)[0]["warnings"] == []


def _poll(client: Client, jid: str, rid: str) -> Json:
    deadline = time.time() + 30
    while time.time() < deadline:
        rec: Json = client.get(f"/api/jobs/{jid}/stages/{rid}")[1]
        if rec["state"] in ("done", "failed", "refused", "lost", "cancelled") and (
            rec["state"] != "done" or rec["outputs"]
        ):
            return rec
        time.sleep(0.1)
    raise AssertionError(f"{rid} did not finish")


def test_the_202_body_carries_the_warnings(client: Client, stills: Path) -> None:
    code, body, _ = client.post("/api/jobs", {"flow": "loop", "folder": str(stills), "seq": "tiny"})
    jid = body["id"]
    code, run, _ = client.post(
        f"/api/jobs/{jid}/stages/registration/run", {"knobs": {"ecc_refine": True, "bg_depth": 0.15}}
    )
    assert code == 202 and run["state"] == "running"
    assert [(w["knob"], w["value"], w["since"]) for w in run["warnings"]] == [
        ("registration.ecc_refine", True, "2026-11-04")
    ]
    assert set(run["warnings"][0]) == {"knob", "value", "since", "why", "source", "path", "absent"}
    done = _poll(client, jid, run["record"])
    assert done["state"] == "done" and done["warnings"] == run["warnings"]  # the record keeps them
    code, run2, _ = client.post(f"/api/jobs/{jid}/stages/registration/run", {"knobs": {}})
    assert code == 202 and run2["warnings"] == []
    _poll(client, jid, run2["record"])


@pytest.mark.skipif(not CHECKER.is_file(), reason=f"the no-slop checker is absent at {CHECKER}")
def test_the_why_sentences_pass_the_prose_checker(tmp_path: Path) -> None:
    text = tmp_path / "rulings_why.md"
    whys = [r["why"] for r in RULINGS] + [f"{r['why']} It holds {r['when']['says']}." for r in SCOPED]
    text.write_text("\n\n".join(whys) + "\n")
    p = subprocess.run(
        [sys.executable, "-I", str(CHECKER), "--json", "--profile", "file", str(text)],
        capture_output=True,
        text=True,
        timeout=60,
    )
    blocks = [f for f in json.loads(p.stdout or "[]") if f["severity"] == "BLOCK"]
    assert not blocks, blocks


# ------------------------------------------------------------------ the director's settings (2026-12-27)


def test_the_loops_rows_keep_every_character() -> None:
    """The digest that tests/test_registry.py pinned from 2026-11-05 to 2026-12-27. Mutation: one letter of a loop row's
    sentence turns this red."""
    assert hashlib.sha256(json.dumps(RULINGS[:7], sort_keys=True).encode()).hexdigest()[:16] == "b533b58ecedcb25e"


def concept(**more: Any) -> Json:
    return {"id": "c1", "motion": {"kind": "continuous"}, "container": {"kind": "disc"}, "transforms": [], **more}


def test_a_ruled_key_of_the_set_table_warns() -> None:
    """Mutation: `_knob_places` that looks a `--set` key up among the stage's knobs turns this red."""
    table = {"guard": False, "motion": "legacy", "sky.shape": "frame", "sky.ring": "b", "front_per_element": True}
    hits = knob_hits("render", {"concept": "c1", "set": table})
    assert [(h["path"], h["value"], h["since"]) for h in hits] == [
        ("render.set.motion", "legacy", "2026-10-20"),
        ("render.set.guard", False, "2026-10-20"),
        ("render.set.sky.shape", "frame", "2026-10-18"),
    ]
    assert knob_hits("resolve", {"set": table}) == [] and knob_hits("render", {"set": {}}) == []


def test_a_director_plan_warns_on_its_own_values() -> None:
    """A plan without a motion model is the ruled "legacy", and that names its missing guard too, so the guard warns
    only where the plan writes it. Mutation: the guard's exception in `_concept_places` dropped turns this red."""
    slide = {"name": "x", "by": "move_to", "window": [0, 1]}
    old = {"pair": "p", "concepts": [concept(motion=None, transforms=[slide])]}
    assert [(h["path"], h["value"], h["absent"]) for h in plan_hits(old)] == [
        ("/concepts/0/transforms/0/by", "move_to", False),
        ("/concepts/0#motion", "legacy", True),
    ]
    off = {"pair": "p", "concepts": [concept(reveal={"guard": False})]}
    assert [(h["knob"], h["absent"]) for h in plan_hits(off)] == [("render.set.guard", False)]
    assert plan_hits({"pair": "p", "concepts": [concept()]}) == []


def test_a_pairs_ruled_settings_warn_and_its_defaults_do_not() -> None:
    knobs = {k["key"]: k["default"] for k in stage_def("pair", "render")["knobs"]}
    assert knob_hits("render", knobs) == []
    hits = knob_hits("render", {**knobs, "preset": "dissolve", "anchor_falloff": 0.0})
    assert [h["path"] for h in hits] == ["render.preset", "render.anchor_falloff"]


# ------------------------------------------------------------------ the rulings under a condition (2026-12-27)

STRANGERS = {"stills": 2, "pair_class": "B", "relation_long": 1920}
THREE = [
    {"key": 0, "hold": 3},
    {"to": 1, "n": 4, "method": "rife"},
    {"key": 1, "hold": 8},
    {"to": 2, "n": 4, "method": "rife"},
]


def scoped(knobs: Json, plan: Any, signals: Json) -> list[tuple[str, Any]]:
    return [(h["path"], h["value"]) for h in scoped_hits("render", knobs, plan, signals)]


def test_the_scoped_rows_have_their_shape_and_the_page_never_gets_one() -> None:
    """Nine rows of e_recipes_pairs.md section B and six of e_recipes_loops.md section F. Mutation: a test with an
    unknown word ("over"), or a row without a source, turns this red."""
    assert len(SCOPED) == 15 and len(NEVER_PROPOSE) == 7
    for r in SCOPED:
        assert set(r) == {"knob", "value", "since", "why", "source", "when"} and set(r["when"]) == {"says", "tests"}
        assert re.search(r"e_recipes_(pairs|loops)\.md [BF]", r["source"]) and r["since"].startswith("2026-"), r
        for name, op, _ in r["when"]["tests"] or []:
            assert op in {*OPS, "not"} and isinstance(name, str), r
        assert r["why"].endswith(".") and r["when"]["says"][0].islower(), r
    assert all("when" not in r for r in RULINGS)


def test_a_condition_on_something_nobody_measured_never_holds() -> None:
    """Mutation: `holds` that skips an absent signal turns this red."""
    assert not holds([["move_px", "at_most", 64]], {}) and holds([["move_px", "at_most", 64]], {"move_px": 64})
    assert not holds(None, {}) and holds([], {})
    assert holds([["kind", "not", "one_scene"]], {}) and not holds([["kind", "not", "pane"]], {"kind": "pane"})
    assert not holds([["run.draft", "is", 0]], {"run.draft": False})  # a bool is no number


@pytest.mark.parametrize(
    ("knobs", "signals", "path"),
    [
        ({"preset": "morph", "draft": 0, "anchors": ""}, STRANGERS, "render.preset"),
        ({"camera": "model"}, {"pair_class": "A"}, "render.camera"),
        ({"seconds": 3.0}, {"kind": "moved", "move_px": 63.7}, "render.seconds"),
        ({"anchors": "1,1,2,2;3,3,4,4;5,5,6,6"}, STRANGERS, "render.anchors"),
    ],
    ids=["a-preset-on-strangers", "a-camera-on-one-scene", "3-s-on-a-small-move", "three-points-on-strangers"],
)
def test_a_pairs_setting_warns_only_under_its_condition(knobs: Json, signals: Json, path: str) -> None:
    """Mutation: a condition's class turned round, or `max_points` that counts the commas, turns its case red."""
    assert scoped(knobs, None, signals) == [(path, knobs[path.split(".")[1]])]
    assert scoped(knobs, None, {"stills": 2}) == [] and stage_warnings("render", knobs) == []
    assert "It holds " in scoped_hits("render", knobs, None, signals)[0]["why"]


def test_what_was_picked_or_accepted_does_not_warn() -> None:
    """A 480 px draft of a preset, a morph led by points, a repaint over 3 seconds, a small read of the relation."""
    morph = {"preset": "morph", "draft": 0, "anchors": ""}
    assert scoped({**morph, "draft": 480}, None, STRANGERS) == []
    seven = ";".join(["1,1,2,2"] * 7)
    assert scoped({**morph, "anchors": seven}, None, {**STRANGERS, "kind": "one_scene"}) == []
    assert scoped(morph, None, {**STRANGERS, "relation_long": 480}) == []
    assert scoped({"seconds": 3.0}, None, {"pair_class": "A", "move_px": 15.1}) == []


def test_the_conditions_on_a_step_of_a_loop() -> None:
    """Mutation: `step.inner` true where the motion turns back, or a fade to a lit copy taken for one between two
    photos, turns this red."""
    s = {"stills": 3}
    assert scoped({}, {"timeline": THREE}, s) == [("/timeline/2/hold", 8)]
    turn = [*THREE[:3], {**THREE[3], "to": 0}]
    assert scoped({}, {"timeline": turn}, s) == []  # it goes back to where it came from
    fade = [THREE[0], {"to": 1, "n": 6, "method": "dissolve"}]
    assert scoped({}, {"timeline": fade}, s) == [("/timeline/1/method", "dissolve")]
    assert scoped({}, {"timeline": fade}, {**s, "copies": [1]}) == [] == scoped({}, {"timeline": fade}, {"stills": 2})
    morph = [THREE[0], {"to": 1, "n": 6, "method": "morph"}]
    assert scoped({}, {"timeline": morph}, {**s, "fades": [[0, 1]]}) == [("/timeline/1/method", "morph")]
    assert scoped({}, {"timeline": morph}, {**s, "fades": [[1, 2]]}) == []
    big = {"timeline": THREE[:2]}
    assert scoped({}, big, {"stills": 2, "kind": "big_move"}) == [("/timeline/1/n", 4)]
    assert scoped({}, big, {"stills": 2}) == []


def test_a_crop_through_a_marked_subject_warns() -> None:
    plan = {"timeline": THREE[:2], "crop": 0.75}
    subject = {"meaning": "the subject", "box": [0.05, 0.2, 0.4, 0.8]}
    assert scoped({}, plan, {"stills": 2, "marks": [subject]}) == [("/crop", 0.75)]
    assert scoped({}, plan, {"stills": 2, "marks": [{**subject, "box": [0.2, 0.2, 0.4, 0.8]}]}) == []


def test_the_conditions_on_a_directors_concept() -> None:
    """Mutation: the colour lead counted as a beat turns this red."""
    beats = [{"name": f"t{i}", "by": "recede"} for i in range(4)]
    lead = {"name": "tint", "by": "colour"}
    many = {"pair": "p", "concepts": [concept(transforms=[lead, *beats])]}
    assert scoped({}, many, {}) == [("/concepts/0/transforms", 4)]
    assert scoped({}, {"pair": "p", "concepts": [concept(transforms=[lead, *beats[:3]])]}, {}) == []
    bare = {"pair": "p", "concepts": [concept(transforms=[lead], end_effect={"kind": "luma_reveal"})]}
    assert [p for p, _ in scoped({}, bare, {})] == ["/concepts/0/end_effect"]
    onto = {"pair": "p", "concepts": [concept(transforms=[{"name": "m", "by": "morph_to"}])]}
    assert [p for p, _ in scoped({}, onto, {"kind": "subject"})] == ["/concepts/0/transforms/0/by"]


def test_a_run_reads_the_conditions_when_its_caller_hands_the_signals_in(settings: Settings, job: Any) -> None:
    d, j = job
    without = stage_warnings("render", {}, {"timeline": THREE})
    signals = {**signals_for(d, j), "stills": 3}
    assert without == [] and [h["path"] for h in stage_warnings("render", {}, {"timeline": THREE}, signals)] == [
        "/timeline/2/hold"
    ]


ACCEPTED_PLANS = (
    *("evgen-npc", "evgen-thug_c2", "group-teleport_c2", "zeke-back_c2", "zeke-bite", "talk", "wand", "group1"),
    *("nose", "nose_c2", "sveta-head", "sveta-head_c2", "seasons_s6", "angel_a2", "angel_a3", "fir", "fir_c2"),
    *("fir_c3", "fir_c4", "snowman_c4"),
)
"""e_recipes_loops.md A: the final plans on the pages he accepted."""


@pytest.mark.integration
def test_no_accepted_plan_warns_and_the_refused_ones_do() -> None:
    """The real tree's plans, with the lit and the enlarged copies their folders name. Mutation: `copies` ignored in
    step_facts turns this red (two accepted plans fade to a lit copy)."""
    folder = REPO / "scripts/research/plans/loops"

    def warned(name: str) -> list[str]:
        plan = json.loads((folder / f"{name}.json").read_text())
        stills = [st.get("to", st.get("key")) for st in plan["timeline"]]
        stills += [k for st in plan["timeline"] for k in st.get("through") or []]
        copies = {"fir": [3, 4], "snowman": [18]}.get(plan["seq"], [])
        s = {"stills": len({k for k in stills if k not in copies}), "copies": copies}
        return [h["path"] for h in plan_hits(plan) + scoped_hits("render", {"draft": 0}, plan, s)]

    assert {n: warned(n) for n in ACCEPTED_PLANS if warned(n)} == {}
    for refused in ("evgen-npc_c2", "group-teleport", "seasons_c1", "seasons_s1", "snowman", "snowman_c2", "zeke-back"):
        assert warned(refused), refused
