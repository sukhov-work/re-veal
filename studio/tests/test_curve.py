"""A leg's `curve` (the speed inside one loop leg, 2026-12-27) in the studio: the schema's row, the strict check, the
timeline's model, the structure edits and a render through the routes. tests/integration/test_curve_script.py holds the
same rules against the real loop_seq.py. Every test names the mutation that turns it red."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs.changes import NO_CURVE, curve_fault, curve_points, plan_problems
from reveal_studio.jobs.work import add_changes, effective
from reveal_studio.registry.affects import affects_view
from reveal_studio.registry.schema import BY_PATH, METHODS, validate_plan
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner
from reveal_studio.views.timeline import EASE_PLACES, PACES, apply_op, timeline_view
from reveal_studio.views.timeline import _curve as curve_model

from .conftest import FROZEN_PLAN, Client, run, wait_record

HOLD = [[0.4, 0.5], [0.6, 0.5]]
"""Half of the change, a rest of a fifth of the leg, then the other half."""
SOUND: list[tuple[str, Any]] = [
    ("no point: a straight line", []),
    ("a hold", HOLD),
    ("with its two ends", [[0, 0], *HOLD, [1, 1]]),
    ("one end", [[0.3, 0.9], [1.0, 1.0]]),
    ("a rest on the first still, then on the last", [[0.2, 0], [0.8, 1]]),
]
BROKEN: list[tuple[str, Any, str]] = [
    ("no list", "sine", 'a curve is a list of points [u, t], not "sine"'),
    ("one per leg", [[[0.5, 0.2]], None], "a chain takes one curve over all of its legs, not a list of curves"),
    ("three numbers", [[0.2, 0.1], [0.5, 0.5, 1]], "point 2 of the curve, [0.5, 0.5, 1], is not two numbers"),
    ("a word", [[0.5, "half"]], 'point 1 of the curve, [0.5, "half"], is not two numbers'),
    ("true", [[0.5, True]], "point 1 of the curve, [0.5, true], is not two numbers"),
    ("t above 1", [[0.5, 1.2]], "point 1 of the curve, [0.5, 1.2], leaves the range: u and t run from 0 to 1"),
    ("u below 0", [[-0.1, 0]], "point 1 of the curve, [-0.1, 0], leaves the range"),
    ("no number at all", [[float("nan"), 0.5]], "point 1 of the curve, [NaN, 0.5], leaves the range"),
    ("u twice", [[0.4, 0.2], [0.4, 0.6]], "point 2 of the curve, [0.4, 0.6], does not come after the point before it"),
    ("u back", [[0.4, 0.2], [0.3, 0.6]], "u has to rise above 0.4"),
    ("t back", [[0.4, 0.5], [0.6, 0.3]], "point 2 of the curve, [0.6, 0.3], goes back: t may not fall below 0.5"),
    ("a start that is no start", [[0, 0.3]], "point 1 of the curve, [0, 0.3], moves an end of the leg"),
    ("an end that is no end", [[0.5, 0.5], [1, 0.9]], "point 2 of the curve, [1, 0.9], moves an end of the leg"),
]
"""What a curve may not be, with the words that name the point. The integration test runs the same table."""


def with_curve(curve: Any, **keys: Any) -> Json:
    """The test plan with a curve on its rife leg (timeline[1])."""
    p = copy.deepcopy(FROZEN_PLAN)
    p["timeline"][1] |= {"curve": curve, **keys}
    return p


def items(v: Json) -> list[Json]:
    return list(v["tracks"][0]["items"])


# ------------------------------------------------------------------ the rules


@pytest.mark.parametrize("curve", [c for _, c in SOUND], ids=[n for n, _ in SOUND])
def test_a_sound_curve_has_no_fault_and_two_ends(curve: list[Any]) -> None:
    """Mutation: `t < before[1]` turned into `<=` refuses the hold; the ends added twice turn the third row red."""
    assert plan_problems(with_curve(curve), 2) == []
    pts = curve_points(curve)
    assert pts[0] == [0, 0] and pts[-1] == [1, 1]
    assert [p[0] for p in pts] == sorted({p[0] for p in pts})


@pytest.mark.parametrize(("curve", "says"), [r[1:] for r in BROKEN], ids=[r[0] for r in BROKEN])
def test_a_broken_curve_is_refused_with_its_point(curve: Any, says: str) -> None:
    """Mutation: any one rule taken out of curve_fault turns its row red."""
    faults = plan_problems(with_curve(curve), 2)
    assert [ptr for ptr, _ in faults] == ["/timeline/1/curve"] and says in faults[0][1]


def test_the_steps_without_a_pace_of_their_own_take_no_curve() -> None:
    """A null curve is an absent one. Mutation: a method left out of NO_CURVE, or the check asked of legs only, so that
    a hold keeps a curve that the script stops on."""
    assert set(NO_CURVE) == {"snap", "cut", "rewind", "morph", "slices"} < set(METHODS)
    for m in METHODS:
        why = curve_fault({"to": 1, "method": m, "curve": HOLD})
        assert (why is not None) == (m in NO_CURVE), m
        assert why is None or why == f"a {m} leg takes no curve: {NO_CURVE[m]}"
    p = with_curve(None)
    p["timeline"][0]["curve"] = HOLD
    assert plan_problems(p, 2) == [("/timeline/0/curve", "a hold takes no curve: nothing changes in it")]


def test_the_schema_has_the_key_and_every_saved_plan_may_hold_it() -> None:
    """Mutation: the entry put into another group, or typed as a list, which would need an item."""
    e = BY_PATH["timeline[*].curve"]
    assert (e["group"], e["type"], e["default"], e["required"]) == ("transition", "json", None, False)
    validate_plan(with_curve(HOLD))
    ease = affects_view("loop")["timeline[*].ease"]
    assert affects_view("loop")["timeline[*].curve"] == ease and ease["shows"] == "measure"


# ------------------------------------------------------------------ the timeline's model


@pytest.fixture
def rendered(settings: Settings, runner: Runner, registered: tuple[Path, Json]) -> tuple[Path, Json]:
    d, j = registered
    assert run(runner, d, j, "render", {"plan": "frozen:tiny_a1", "name": "c1", "draft": 480})["state"] == "done"
    return d, j


def edit(settings: Settings, d: Path, j: Json, change: Json, to: Any) -> None:
    add_changes(settings, d, j, {"changes": [change | {"to": to}], "by": "owner"}, coerce)


def test_a_leg_shows_its_ease_until_a_curve_replaces_it(settings: Settings, rendered: tuple[Path, Json]) -> None:
    """The change template is taken by the strict check as it is, a second edit starts from the first, and null goes
    back to the ease. Mutation: the path of step i + 1; `from` filled with the drawn points (409 on the second edit);
    the ends left out of `points`."""
    d, j = rendered
    hold, leg = items(timeline_view(settings, d, j))[:2]
    assert hold["curve"] is None and set(leg["curve"]) == {"points", "change", "ease_points"}
    assert leg["curve"]["points"] is None
    assert leg["curve"]["change"] == {"target": "plan", "path": "/timeline/1/curve", "from": None}
    edit(settings, d, j, leg["curve"]["change"], HOLD)
    leg = items(timeline_view(settings, d, j, "draft", "c1"))[1]
    assert leg["curve"]["points"] == [[0, 0], *HOLD, [1, 1]] and leg["curve"]["change"]["from"] == HOLD
    assert "curve" in leg["sub"] and FROZEN_PLAN["timeline"][1]["ease"] not in leg["sub"]
    edit(settings, d, j, leg["curve"]["change"], [[0, 0], [0.5, 0.1], [1, 1]])
    leg = items(timeline_view(settings, d, j))[1]
    assert leg["curve"]["points"] == [[0, 0], [0.5, 0.1], [1, 1]]
    edit(settings, d, j, leg["curve"]["change"], None)
    leg = items(timeline_view(settings, d, j))[1]
    assert leg["curve"]["points"] is None and "curve" not in effective(settings, d, j)["plan"]["timeline"][1]


def test_an_older_render_shows_its_curve_and_offers_no_change(settings: Settings, rendered: tuple[Path, Json]) -> None:
    """Mutation: the change left on an item of a render whose plan is not the base's."""
    d, j = rendered
    write_json(d / "plans" / "other.json", with_curve(HOLD))
    write_json(d / "work.json", {"base": {"plan": "job:other", "records": {}}, "pending": []})
    v = timeline_view(settings, d, j, "draft", "c1")
    assert v["source"]["base_differs"] is True
    curve = items(v)[1]["curve"]
    assert curve["change"] is None and curve["points"] is None and curve["ease_points"][0] == [0, 0]
    assert items(timeline_view(settings, d, j))[1]["curve"]["change"]["from"] == HOLD


@pytest.mark.parametrize("name", PACES)
def test_an_eases_points_are_a_sound_curve_close_to_it(name: str) -> None:
    """The page may post them as they are. Mutation: fewer places (5 stand 0.0375 off on snap), or t without its
    rounding's order."""
    step = {"to": 1, "ease": name}
    model = curve_model(1, step)
    assert model is not None
    pts = model["ease_points"]
    assert len(pts) == EASE_PLACES + 1 and pts[0] == [0, 0] and pts[-1] == [1, 1]
    assert curve_fault(step | {"curve": pts}) is None
    for k in range(1001):
        u = k / 1000
        i = min(int(u * EASE_PLACES), EASE_PLACES - 1)
        (u0, t0), (u1, t1) = pts[i], pts[i + 1]
        assert abs(t0 + (t1 - t0) * (u - u0) / (u1 - u0) - PACES[name](u)) < 0.01


def test_the_default_ease_is_the_scripts_and_a_refused_method_shows_nothing(
    settings: Settings, rendered: tuple[Path, Json]
) -> None:
    """A sheets leg runs linear when its plan names no ease, every other leg smooth; an unsound curve of an older plan
    is not drawn. Mutation: one default for all; the curve drawn without its check."""
    d, j = rendered
    steps = [
        {"key": 0, "hold": 2},
        {"to": 0, "n": 9, "method": "sheets", "sheets": [{"key": 1}]},
        {"to": 1, "n": 4},
        {"to": 0, "n": 3, "method": "snap"},
        {"to": 1, "n": 4, "curve": [[0.5, 2]]},
        {"to": 0, "n": 8, "through": [1], "curve": HOLD},
    ]
    write_json(d / "plans" / "many.json", FROZEN_PLAN | {"timeline": steps})
    write_json(d / "work.json", {"base": {"plan": "job:many", "records": {}}, "pending": []})
    _, sheets, plain, snap, unsound, chain = (i["curve"] for i in items(timeline_view(settings, d, j)))
    assert sheets["ease_points"][1] == [0.1, 0.1] and plain["ease_points"][1] == [0.1, 0.028]
    assert snap is None and unsound["points"] is None and unsound["change"]["from"] == [[0.5, 2]]
    assert chain["points"] == [[0, 0], *HOLD, [1, 1]]


# ------------------------------------------------------------------ the structure edits


def test_another_method_that_takes_no_curve_leaves_it_out_and_says_so() -> None:
    """Mutation: _own without NO_CURVE keeps the key, and the check refuses the press in place of a note."""
    new, _, note = apply_op(with_curve(HOLD), 2, "set_method", "t1", {"method": "morph"})
    assert "curve" not in new["timeline"][1] and note is not None and "curve" in note
    kept, _, _ = apply_op(with_curve(HOLD), 2, "set_method", "t1", {"method": "dissolve"})
    assert kept["timeline"][1]["curve"] == HOLD


def test_a_split_chain_shares_its_curve_out_at_the_still() -> None:
    """The chain reaches still 1 at t 0.5, which this curve does at u 0.4: 8 of the 20 frames, and the rest on the still
    opens the second part. Put together again the two parts are the curve before. Mutation: the frames cut at t in place
    of u (10 and 10), or the whole curve copied into both parts."""
    chain: Json = {"to": 0, "through": [1], "n": 20, "method": "rife", "curve": [[0.2, 0.1], *HOLD, [0.8, 0.9]]}
    plan = {"timeline": [{"key": 0, "hold": 2}, chain]}
    new, _, _ = apply_op(plan, 2, "split", "t1", {})
    a, b = new["timeline"][1:]
    assert (a["to"], a["n"], b["to"], b["n"]) == (1, 8, 0, 12)
    assert a["curve"] == [[0.5, 0.2]] and b["curve"] == [[pytest.approx(1 / 3), 0], [pytest.approx(2 / 3), 0.8]]
    whole = [[0.4 * u, 0.5 * t] for u, t in a["curve"]] + [[0.4 + 0.6 * u, 0.5 + 0.5 * t] for u, t in b["curve"]]
    want = [p for p in chain["curve"] if p != [0.4, 0.5]]
    assert [x for p in whole for x in p] == pytest.approx([x for p in want for x in p], abs=1e-5)
    straight, _, _ = apply_op({"timeline": [{"key": 0}, chain | {"curve": []}]}, 2, "split", "t1", {})
    assert [s["curve"] for s in straight["timeline"][1:]] == [[], []] and straight["timeline"][1]["n"] == 10


def test_a_leg_between_two_stills_is_told_of_its_curve() -> None:
    """Mutation: the sentence naming the curve for a method that takes none."""
    with pytest.raises(StudioError, match="Its curve moves the change inside the leg, and its length makes"):
        apply_op(FROZEN_PLAN, 2, "split", "t1", {})
    morph = {"timeline": [{"key": 0}, {"to": 1, "n": 4, "method": "morph"}]}
    with pytest.raises(StudioError, match=r"in the second\. Its length makes it slower or faster"):
        apply_op(morph, 2, "split", "t1", {})


# ------------------------------------------------------------------ over HTTP


def test_a_curve_goes_from_the_timeline_into_a_draft_and_back(
    client: Client, settings: Settings, rendered: tuple[Path, Json]
) -> None:
    """The page's own way: the template posted with `to`, a refusal that names the point and stores nothing, a draft of
    the effective plan, and the model of that draft. Mutation: the check left out of the plan walk stores the bad curve
    (200); the key missing from the schema refuses the good one."""
    d, j = rendered
    base = f"/api/jobs/{j['id']}"
    change = items(client.get(f"{base}/timeline")[1])[1]["curve"]["change"]
    code, body, _ = client.post(f"{base}/work/changes", {"changes": [change | {"to": [[0.4, 0.5], [0.6, 0.3]]}]})
    assert code == 400 and "point 2 of the curve, [0.6, 0.3], goes back" in body["refused"][0]["reason"]
    assert client.get(f"{base}/work")[1]["pending"] == []
    code, body, _ = client.post(f"{base}/work/changes", {"changes": [change | {"to": HOLD}]})
    assert code == 200 and body["pending"][0]["to"] == HOLD
    code, body, _ = client.post(f"{base}/work/render", {"stage": "render", "draft": 480, "name": "c2"})
    assert code == 202, body
    rec = wait_record(d, body["record"])
    assert rec["state"] == "done" and rec["changes"][0]["path"] == "/timeline/1/curve"
    plan = read_json(next((d / "drafts").rglob("c2/plan.json")))
    assert plan["timeline"][1]["curve"] == HOLD
    v = client.get(f"{base}/timeline?kind=draft&name=c2")[1]
    assert (v["source"]["stale"], v["source"]["base_differs"]) == (False, False)
    assert items(v)[1]["curve"]["points"] == [[0, 0], *HOLD, [1, 1]]
