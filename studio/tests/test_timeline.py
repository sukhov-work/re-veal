"""The editor's timeline (views/timeline.py, server/routes_timeline.py; the design note of 2026-12-27, section 7): the
model for each flow, the two states it reads, the structure edits of a loop plan, and the two routes. Two frozen plans
of the repo are read as they are tracked: the angel loop's a2 and the pane's mismatch_3_r12. Every test names the
mutation that turns it red."""

from __future__ import annotations

import copy
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.changes import plan_problems
from reveal_studio.jobs.grades import mark_frame
from reveal_studio.jobs.store import create_director_job, create_job, create_pair_job
from reveal_studio.jobs.work import add_changes, base_on, read_work, save_part
from reveal_studio.registry.affects import affects_now
from reveal_studio.registry.director import GLOBAL_KEYS, SET_KEYS, TRANSFORM_KEYS, set_key_problem
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner
from reveal_studio.server import routes, routes_timeline
from reveal_studio.views import timeline as tl
from reveal_studio.views.timeline import NO_CHANGE, NOTES, State, apply_op, op_changes, timeline_op, timeline_view

from .conftest import FROZEN_PLAN, REPO, Client, run, wait_record
from .test_director_flow import PLAN_R12
from .test_prose import CHECKER, blocks

ANGEL: Json = read_json(REPO / "scripts/research/plans/loops/angel_a2.json")
PANE: Json = read_json(REPO / "scripts/research/plans/mismatch_3_r12.json")
CHAIN: Json = {
    "timeline": [
        {"key": 0, "hold": 12},
        {"to": 0, "through": [1, 2, 3], "n": 40, "method": "rife", "ease": "linear", "weights": [1, 1, 2, 1]}
        | {"soft": 0.5, "rife_scales": [1, 0.5, 1, 1], "leg_anchors": [None, [[1, 2, 3, 4]], None, None]},
    ]
}
"""Four stills in one move: the starter's shape for more than two stills, with the three lists that hold a leg each."""


def defaults(flow: str) -> Json:
    return {k["key"]: k["default"] for k in stage_def(flow, "render")["knobs"]}


Force = Callable[..., None]


@pytest.fixture
def effective(monkeypatch: pytest.MonkeyPatch) -> Force:
    """Sets the effective state that the module reads: what jobs/work.py answers for a job."""

    def force(plan: Json | None = None, flow: str = "loop", pending: int = 0, **knobs: Any) -> None:
        sets = knobs.pop("sets", {})
        ref = "job:p" if plan else None
        state = State(ref, copy.deepcopy(plan), defaults(flow) | knobs, sets)
        monkeypatch.setattr(tl, "_effective", lambda *_: (state, [{"target": "plan"}] * pending))

    return force


def clips(v: Json) -> list[Json]:
    return list(v["tracks"][0]["items"])


def lengths(v: Json) -> list[int]:
    return [i["b"] - i["a"] for i in clips(v)]


def set_at(plan: Json, path: str, value: Any) -> Json:
    """The plan with a change's `to` at its JSON pointer."""
    out = copy.deepcopy(plan)
    *way, last = [int(p) if p.isdigit() else p for p in path.split("/")[1:]]
    at: Any = out
    for p in way:
        at = at[p]
    at[last] = value
    return out


# ------------------------------------------------------------------ the loop's model


def test_the_angel_loop_holds_four_items_that_sum_to_its_length(
    settings: Settings, job: tuple[Path, Json], effective: Force
) -> None:
    """Mutation: `at += n` dropped from plan_steps leaves every item at frame 0 and turns this red."""
    d, j = job
    effective(ANGEL)
    v = timeline_view(settings, d, j)
    assert [(i["id"], i["kind"], i["a"], i["b"]) for i in clips(v)] == [
        ("t0", "hold", 0, 14),
        ("t1", "leg", 14, 26),
        ("t2", "hold", 26, 38),
        ("t3", "leg", 38, 50),
    ]
    assert (v["fps"], v["frames"], v["seconds"], sum(lengths(v))) == (25, 50, 2.0, 50)
    assert [i["label"] for i in clips(v)] == ["still 0", "still 0 → 1", "still 1", "still 1 → 0"]
    assert clips(v)[1]["sub"] == "12 in-betweens (rife, sine)"
    assert clips(v)[1]["select"] == {
        "stage": "plan",
        "pointer": "/timeline/1",
        "group": "rife",
        "groups": ["rife", "transition", "chain"],
        "keys": [],
    }
    effects = v["tracks"][1]["items"]
    assert [(e["id"], e["label"], e["a"], e["b"], e["select"]["group"]) for e in effects] == [
        ("e0", "breath", 0, 50, "effect.breath"),
        ("e1", "parallax", 0, 50, "effect.parallax"),
    ]


@pytest.mark.parametrize("i", range(4))
def test_a_length_change_moves_that_items_frames_only(
    settings: Settings, job: tuple[Path, Json], effective: Force, i: int
) -> None:
    """The acceptance of the brief: the template, filled with a new number and applied to the plan by its pointer,
    changes exactly that item's frames. Mutation: the handle's path naming step i + 1, or `n` for a hold, turns this
    red."""
    d, j = job
    effective(ANGEL)
    before = timeline_view(settings, d, j)
    h = clips(before)[i]["edit"]["length"]
    assert h["change"]["from"] == h["value"] == lengths(before)[i]
    assert (h["unit"], h["frames_per_unit"], h["min"]) == ("frames", 1, 1) and h["max"] >= h["value"]
    effective(set_at(ANGEL, h["change"]["path"], 21))
    after = timeline_view(settings, d, j)
    want = lengths(before)
    want[i] = 21
    assert lengths(after) == want and after["frames"] == sum(want)


def test_a_key_that_is_absent_gives_from_null_and_the_scripts_default(
    settings: Settings, job: tuple[Path, Json], effective: Force
) -> None:
    """The writer saw nothing at the pointer, so `from` is null. Mutation: `from` filled with the default turns this
    red. A drag past the row's end is possible for a longer step: `max` is the present value there."""
    d, j = job
    effective({"timeline": [{"key": 0}, {"to": 1, "n": 200}]})
    hold, leg = clips(timeline_view(settings, d, j))
    assert (hold["edit"]["length"]["change"]["from"], hold["edit"]["length"]["value"]) == (None, 1)
    assert (leg["edit"]["length"]["max"], leg["edit"]["length"]["value"]) == (200, 200)


def test_a_step_whose_length_the_renderer_decides_has_no_handle(
    settings: Settings, job: tuple[Path, Json], effective: Force
) -> None:
    """plan.js's stepFrames: a cut has no frame, a rewind replays the frames before it by its stride, a slices leg
    follows its schedule. Mutation: the rewind counted by its `n`, or the handle offered on every leg, turns this
    red."""
    d, j = job
    steps = [{"key": 0, "hold": 10}, {"to": 1, "method": "cut"}, {"to": 0, "method": "rewind", "stride": 3, "n": 99}]
    effective({"timeline": [*steps, {"to": 1, "method": "slices", "n": 5}]})
    v = timeline_view(settings, d, j)
    assert lengths(v) == [10, 0, 3, 5] and v["estimated"] is True
    assert [i["est"] for i in clips(v)] == [False, False, True, True]
    assert [i["edit"]["length"] is None for i in clips(v)] == [False, True, True, True]
    assert clips(v)[1]["sub"] == "cut" and clips(v)[2]["sub"] == "≈3 frames (rewind)"


def test_a_chain_shows_the_pictures_of_its_stills_once_they_are_lined_up(
    settings: Settings, runner: Runner, job: tuple[Path, Json], effective: Force
) -> None:
    """barStills' rule. Mutation: the prep's count left out offers a URL that answers 404, and turns this red."""
    d, j = job
    effective({"timeline": [{"key": 0, "hold": 3}, {"to": 0, "through": [1], "n": 8}]})
    assert [i["thumbs"] for i in clips(timeline_view(settings, d, j))] == [[], []]
    assert run(runner, d, j, "registration")["state"] == "done"
    hold, chain = clips(timeline_view(settings, d, j))
    base = f"/api/jobs/{j['id']}/thumb/still/"
    assert hold["thumb"] == base + "0" and chain["kind"] == "chain"
    assert chain["thumbs"] == [base + "0", base + "1", base + "0"]


def test_a_plan_with_a_length_that_is_no_number_still_draws(
    settings: Settings, job: tuple[Path, Json], effective: Force
) -> None:
    """validate_plan accepts `n: "twelve"` (e_seams.md 1.3). Mutation: int() on the raw value answers a 500."""
    d, j = job
    effective({"timeline": [{"key": 0}, {"to": 1, "n": "twelve"}]})
    assert lengths(timeline_view(settings, d, j)) == [1, 0]


# ------------------------------------------------------------------ the shown render against the effective state


@pytest.fixture
def rendered(runner: Runner, registered: tuple[Path, Json]) -> tuple[Path, Json]:
    d, j = registered
    assert run(runner, d, j, "render", {"plan": "frozen:tiny_a1", "name": "c1", "draft": 480})["state"] == "done"
    return d, j


def test_a_render_gives_its_own_frames_measure_and_marks(
    settings: Settings, rendered: tuple[Path, Json], effective: Force
) -> None:
    """The lengths come from frames.json's `step`, not from the plan. Mutation: `counts` left out of loop_clips keeps
    the first length at the plan's 3 and turns this red; so does the measure read without the render's kinds."""
    d, j = rendered
    c = candidate(settings, d, j, "draft", "c1")
    rows = read_json(c["dir"] / "frames.json")
    write_json(c["dir"] / "frames.json", [dict(r, step=min(r["step"], 2)) for r in rows])
    m = read_json(c["dir"] / "measure.json")
    write_json(c["dir"] / "measure.json", m | {"steps": [0.1, 0.1, 5.0, 0.1, 0.1, 0.1, 0.1, 0.1]})
    mark_frame(settings, d, j, {"kind": "draft", "name": "c1", "frame": 4, "note": "double hand"})
    mark_frame(settings, d, j, {"kind": "draft", "name": "c1", "frame": 1})
    effective(FROZEN_PLAN)
    v = timeline_view(settings, d, j, "draft", "c1")
    assert lengths(v) == [3, 2, 4, 0]
    assert v["source"] == {
        "render": {"kind": "draft", "name": "c1"},
        "plan": "frozen:tiny_a1",
        "stale": False,
        "base_differs": False,
        "pending": 0,
        "part": None,
        "go_on": None,
    }
    marks, measure = v["tracks"][2]["items"], v["tracks"][3]
    assert [(k["a"], k["b"], k["label"], k["by"]) for k in marks] == [
        (1, 1, "", "owner"),
        (4, 4, "double hand", "owner"),
    ]
    assert measure["series"] == [0.1, 0.1, 5.0, 0.1, 0.1, 0.1, 0.1, 0.1] and measure["frames"] == 9
    assert (measure["unit"], measure["dim"]) == ("grey levels, 0 to 255", False)
    assert measure["lines"] == [{"y": 0.3, "label": "stall bar"}]
    assert {"frame": 2, "to": 2, "kind": "jump"} in measure["flags"]


def test_a_region_painted_on_a_frame_stands_on_the_marks_track(
    settings: Settings, rendered: tuple[Path, Json], effective: Force, runner: Runner
) -> None:
    """A painted frame is stored once, in marks.json, and the track reads it there. Mutation: the painted marks left
    out of _owner_marks, those of another clip or a photo let in, or the stale ones."""
    d, j = rendered
    mark_frame(settings, d, j, {"kind": "draft", "name": "c1", "frame": 4, "note": "double hand"})
    assert run(runner, d, j, "render", {"plan": "frozen:tiny_a1", "name": "c2", "draft": 480})["state"] == "done"
    md5, other = (candidate(settings, d, j, "draft", n)["md5_mp4"] for n in ("c1", "c2"))
    image = {"sha256": "x", "w": 480, "h": 360, "md5_mp4": md5}
    frame = {"kind": "draft", "name": "c1", "frame": 2}
    held = [
        {"id": "m1", "on": {"kind": "photo", "index": 0}, "image": {"sha256": j["inputs"][0]["sha256"]}},
        {"id": "m2", "on": frame, "image": image},
        {"id": "m3", "on": frame | {"name": "c2"}, "image": image | {"md5_mp4": other}},
        {"id": "m4", "on": frame | {"frame": 4}, "image": image},
        {"id": "m5", "on": frame, "image": image | {"md5_mp4": "0" * 32}},
    ]
    rows = [m | {"colour": "pink", "label": f"word {m['id']}", "meaning": "look here"} for m in held]
    write_json(d / "marks" / "marks.json", {"version": 1, "next": 6, "marks": rows})
    effective(FROZEN_PLAN)
    items = timeline_view(settings, d, j, "draft", "c1")["tracks"][2]["items"]
    assert [(k["id"], k["kind"], k["a"], k["b"], k["label"]) for k in items] == [
        ("p_m2", "painted", 2, 2, "word m2"),
        ("m4", "mark", 4, 4, "double hand"),
        ("p_m4", "painted", 4, 4, "word m4"),
    ]
    assert (items[0]["mark"], items[0]["colour"], items[0]["by"]) == ("m2", "pink", "owner")


def test_a_pending_change_draws_the_effective_plan_and_dims_the_measure(
    settings: Settings, rendered: tuple[Path, Json], effective: Force
) -> None:
    """Mutation: the items drawn from the render while a change is pending keeps 3 frames and turns this red; `stale`
    without its `pending` half turns the next test red."""
    d, j = rendered
    effective(set_at(FROZEN_PLAN, "/timeline/0/hold", 8), pending=1)
    v = timeline_view(settings, d, j, "draft", "c1")
    assert (v["source"]["stale"], v["source"]["base_differs"], v["source"]["plan"]) == (True, False, "job:p")
    assert lengths(v)[0] == 8 and v["frames"] == 14
    assert v["tracks"][3]["dim"] is True and v["tracks"][3]["frames"] == 9
    assert clips(v)[0]["edit"]["length"]["change"]["from"] == 8 and v["ops"]


def test_an_older_render_keeps_its_own_items_with_the_hands_off(
    settings: Settings, rendered: tuple[Path, Json], effective: Force
) -> None:
    """Nothing is pending, and the render came from another plan than the base: a change would land on the other plan.
    Mutation: `other` left out of the view offers the handles, and turns this red."""
    d, j = rendered
    effective(set_at(FROZEN_PLAN, "/timeline/0/hold", 8))
    v = timeline_view(settings, d, j, "draft", "c1")
    assert (v["source"]["stale"], v["source"]["base_differs"]) == (False, True)
    assert lengths(v) == [3, 2, 2, 2] and v["ops"] == [] and v["tracks"][3]["dim"] is False
    go_on = {"post": f"/api/jobs/{j['id']}/work/base", "body": {"kind": "draft", "name": "c1"}}
    assert v["source"]["go_on"] == go_on
    for i in clips(v):
        assert i["edit"]["go_on"] == go_on
        assert not any(i["edit"][k] for k in ("length", "remove", "move", "split", "duplicate", "set_method"))


def test_what_the_renderer_writes_into_its_plan_is_no_difference(
    settings: Settings, rendered: tuple[Path, Json], effective: Force
) -> None:
    """loop_seq.py adds `_ref_depth` and `_crop` to its copy, counts a slices leg's `n` itself and gets the prep
    folder by --set; the angel's a2 read as an older render until 2026-12-27 for the first of them. A draft is no
    other clip than the full render. Mutation: _authored returning the plan as it is turns this red."""
    d, j = rendered
    c = candidate(settings, d, j, "draft", "c1")
    own = read_json(c["dir"] / "plan.json")
    own["effects"] = [{"kind": "parallax", "amp": 0.01, "_ref_depth": 0.4}]
    own["timeline"][1]["_crop"] = 1.0
    write_json(c["dir"] / "plan.json", own)
    effective(FROZEN_PLAN | {"effects": [{"kind": "parallax", "amp": 0.01}], "in": "elsewhere"}, name="other", draft=0)
    v = timeline_view(settings, d, j, "draft", "c1")
    assert v["source"]["base_differs"] is False
    assert v["tracks"][1]["items"][0]["sub"] == "amp 0.01"


def test_a_stored_change_shows_on_the_timeline_and_in_the_handle(
    settings: Settings, rendered: tuple[Path, Json]
) -> None:
    """The whole way through jobs/work.py: the handle's own template is taken by its check, the timeline draws the new
    length, and two edits in a row keep each other. Mutation: _effective reading the last record in place of the working
    state keeps 3 frames and turns this red."""
    d, j = rendered
    v = timeline_view(settings, d, j, "draft", "c1")
    assert (v["source"]["stale"], v["source"]["base_differs"], v["source"]["pending"]) == (False, False, 0)
    change = clips(v)[0]["edit"]["length"]["change"] | {"to": 9}
    add_changes(settings, d, j, {"changes": [change], "by": "owner"}, coerce)
    v = timeline_view(settings, d, j, "draft", "c1")
    assert lengths(v) == [9, 2, 2, 2] and v["source"]["stale"] is True and v["source"]["pending"] == 1
    tl.timeline_op(settings, d, j, {"op": "split", "item": "t0", "args": {"at": 4}})
    v = timeline_view(settings, d, j, "draft", "c1")
    assert lengths(v) == [4, 5, 2, 2, 2]
    change = clips(v)[1]["edit"]["length"]["change"] | {"to": 1}
    add_changes(settings, d, j, {"changes": [change], "by": "owner"}, coerce)
    assert lengths(timeline_view(settings, d, j)) == [4, 1, 2, 2, 2]


def test_going_on_from_an_older_clip_gives_its_handles_back(
    settings: Settings, runner: Runner, rendered: tuple[Path, Json]
) -> None:
    """`go_on` holds the body that jobs/work.base_on takes. Mutation: `go_on` with the render's folder in place of its
    kind and name turns this red. A render that no run of the job made offers no way on."""
    d, j = rendered
    write_json(d / "plans" / "other.json", set_at(FROZEN_PLAN, "/timeline/0/hold", 8))
    assert run(runner, d, j, "render", {"plan": "job:other", "name": "c2", "draft": 480})["state"] == "done"
    v = timeline_view(settings, d, j, "draft", "c1")
    assert v["source"]["base_differs"] is True and lengths(v)[0] == 3
    base_on(settings, d, j, v["source"]["go_on"]["body"])
    v = timeline_view(settings, d, j, "draft", "c1")
    assert v["source"]["base_differs"] is False and clips(v)[0]["edit"]["length"]["change"]["from"] == 3
    for f in (d / "stages").glob("*_render*/stage.json"):
        write_json(f, read_json(f) | {"out_final": None})
    v = timeline_view(settings, d, j, "draft", "c2")
    assert v["source"]["base_differs"] is True and v["source"]["go_on"] is None


def test_a_render_of_one_leg_stands_at_its_place_on_the_whole_timeline(
    settings: Settings, runner: Runner, rendered: tuple[Path, Json]
) -> None:
    """A part of step 1 is a hold of one frame and the leg, so its frame 0 is the whole clip's frame 2. The items stay
    the whole plan's. Mutation: the lead frame left out of the offset puts it one frame late; the part's own plan drawn
    shows two items."""
    d, j = rendered
    ref, _, part = save_part(settings, d, j, [1])
    rec = run(runner, d, j, "render", {"plan": ref, "name": "leg", "draft": 480})
    f = d / "stages" / rec["id"] / "stage.json"
    write_json(f, read_json(f) | {"part": part})
    write_json(d / "work.json", {"base": {"plan": "frozen:tiny_a1", "records": {}}, "pending": []})
    mark_frame(settings, d, j, {"kind": "draft", "name": "leg", "frame": 1})
    v = timeline_view(settings, d, j, "draft", "leg")
    assert v["source"]["part"] == {"steps": [1], "offset": 2}
    assert lengths(v) == [3, 2, 2, 2] and v["source"]["stale"] is False and v["ops"]
    assert (v["tracks"][3]["frames"], v["tracks"][3]["offset"]) == (3, 2) and v["tracks"][2]["items"][0]["a"] == 3
    change = clips(v)[1]["edit"]["length"]["change"] | {"to": 6}
    add_changes(settings, d, j, {"changes": [change], "by": "owner"}, coerce)
    assert timeline_view(settings, d, j, "draft", "leg")["source"]["stale"] is True


def test_a_pending_change_of_the_line_up_is_in_no_render_yet(
    settings: Settings, rendered: tuple[Path, Json], effective: Force
) -> None:
    """The render reads the registration's stills. Mutation: `ahead` left out calls the render up to date. A pending
    change of the probe, which no render reads, must leave it so, and an older render stays an older one beside it:
    any pending change counted for the clip drops its way on."""
    d, j = rendered
    knob = {"target": "knob", "stage": "registration", "key": "min_inliers", "from": 40, "to": 30}
    for stage, stale in (("registration", True), ("probe", False)):
        write_json(d / "work.json", {"base": {}, "pending": [knob | {"stage": stage, "key": "long", "to": 640}]})
        assert timeline_view(settings, d, j, "draft", "c1")["source"]["stale"] is stale, stage
    assert len(read_work(d)["pending"]) == 1
    write_json(d / "plans" / "other.json", set_at(FROZEN_PLAN, "/timeline/0/hold", 8))
    work = read_work(d)
    write_json(d / "work.json", {"base": {"plan": "job:other", "records": {}}, "pending": work["pending"]})
    source = timeline_view(settings, d, j, "draft", "c1")["source"]
    assert (source["stale"], source["base_differs"], source["pending"]) == (False, True, 1) and source["go_on"]


def test_removing_an_effect_is_taken_by_the_strict_check_too(settings: Settings, job: tuple[Path, Json]) -> None:
    """Both forms of the change, the shorter list and the null that takes the key away, stored one after the other, and
    the way back: the op's change with `from` and `to` exchanged. Mutation: an empty list in place of the null leaves
    `effects: []` behind and turns the middle assertion red."""
    d, j = job
    write_json(d / "plans" / "two.json", ANGEL)
    write_json(d / "work.json", {"base": {"plan": "job:two", "records": {}}, "pending": []})
    first = tl.timeline_op(settings, d, j, {"op": "remove", "item": "e0"})
    assert first["stored"] and [e["kind"] for e in first["work"]["effective"]["plan"]["effects"]] == ["parallax"]
    last = tl.timeline_op(settings, d, j, {"op": "remove", "item": "e0"})
    assert last["changes"][0]["to"] is None and "effects" not in last["work"]["effective"]["plan"]
    back = {**last["changes"][0], "from": None, "to": last["changes"][0]["from"]}
    view = add_changes(settings, d, j, {"changes": [back], "by": "owner"}, coerce)
    assert view["effective"]["plan"]["effects"] == first["changes"][0]["to"]


# ------------------------------------------------------------------ the pair


def test_a_pairs_transition_is_as_long_as_seconds_times_fps(
    settings: Settings, fixture_pair: str, effective: Force
) -> None:
    """The photos are the first and the last frame and add none. Mutation: a photo given one frame, or the frames taken
    from the default second, turns this red."""
    j = create_pair_job(settings, fixture=fixture_pair)
    d = settings.root / j["root"]
    effective(flow="pair", seconds=2.0, fps=25.0, preset="luma")
    v = timeline_view(settings, d, j)
    a, tr, b = clips(v)
    assert (tr["b"] - tr["a"], v["frames"], v["seconds"], sum(lengths(v))) == (50, 50, 2.0, 50)
    assert (a["a"], a["b"], b["a"], b["b"]) == (0, 0, 50, 50) and tr["label"] == "luma"
    assert a["thumb"].endswith("/thumb/raw/0") and b["thumb"].endswith("/thumb/raw/1")
    h = tr["edit"]["length"]
    assert h == v["length"]
    assert h["change"] == {"target": "knob", "stage": "render", "key": "seconds", "from": 2.0}
    assert (h["unit"], h["min"], h["max"], h["frames_per_unit"]) == ("seconds", 0.1, 10, 25.0)
    assert tr["select"]["keys"] == [k["key"] for k in stage_def("pair", "render")["knobs"]]
    assert v["ops"] == [] and a["select"]["keys"] == []


def test_a_pair_render_brings_its_steps_and_the_bar(
    settings: Settings, runner: Runner, fixture_pair: str, effective: Force
) -> None:
    """Mutation: the bar typed anew in place of BASKET's own number, or a stall flagged on a flow without that rule."""
    j = create_pair_job(settings, fixture=fixture_pair)
    d = settings.root / j["root"]
    rec = runner.start_stage(d, j, stage_def("pair", "render"), {"name": "m", "seconds": 0.5, "draft": 480})
    assert wait_record(d, rec["id"])["state"] == "done"
    effective(flow="pair", seconds=0.5)
    v = timeline_view(settings, d, j, "draft", "m")
    assert v["frames"] == 15 and v["source"]["base_differs"] is False
    m = v["tracks"][3]
    assert len(m["series"]) == 14 and m["frames"] == 15 and m["unit"] == "grey, 0 to 1" and m["flags"] == []
    assert m["lines"][0] == {"y": 0.12, "label": "flicker max bar"}
    effective(flow="pair", seconds=3.0, pending=1)
    v = timeline_view(settings, d, j, "draft", "m")
    assert v["source"]["stale"] is True and v["frames"] == 90 and v["tracks"][3]["frames"] == 15


# ------------------------------------------------------------------ the director


@pytest.fixture
def pane(settings: Settings, fixture_pair: str) -> tuple[Path, Json]:
    j = create_director_job(settings, fixture_pair)
    return settings.root / "benchmarks/runs/2026-11-05/studio" / j["id"], j


def test_every_beat_points_at_keys_that_the_set_table_accepts(
    settings: Settings, pane: tuple[Path, Json], effective: Force
) -> None:
    """The acceptance of the brief, on the pane's plan r12: each end's key without its index is a row of the `--set`
    table that the renderer reads for this kind of beat. Mutation: the key written `<name>.win`, or the beat's kind
    left out of _beat_keys, turns this red."""
    d, j = pane
    effective(PANE, flow="director")
    v = timeline_view(settings, d, j)
    concept = PANE["concepts"][0]
    names = [t["name"] for t in concept["transforms"]]
    beats = [i for i in clips(v) if i["kind"] == "beat"]
    assert [b["label"] for b in beats] == names and len(beats) == len(names) >= 1
    for item in [it for it in clips(v) if it["kind"] != "camera"]:  # its move has no window
        for i, end in enumerate(("start", "end")):
            h = item["edit"][end]
            key, index = re.fullmatch(r"(.+)\[(\d)\]", h["change"]["key"]).groups()  # type: ignore[union-attr]
            assert (h["change"]["target"], h["change"]["stage"], int(index)) == ("set", "render", i)
            assert set_key_problem(key, names) is None
            row = TRANSFORM_KEYS[key.split(".")[1]] if "." in key else GLOBAL_KEYS[key]
            assert row["type"] == "list" and not row["readonly"]
            assert h["value"] == h["change"]["from"] == item["window"][i]
            assert h["min"] <= h["value"] <= h["max"]
    for b, t in zip(beats, concept["transforms"], strict=True):
        assert b["select"]["keys"] and all(set_key_problem(k, names) is None for k in b["select"]["keys"])
        kinds = [TRANSFORM_KEYS[k.split(".", 1)[1]]["kinds"] for k in b["select"]["keys"]]
        assert all(t["by"] in k for k in kinds)


def test_a_beat_stands_where_its_window_says_and_overlapping_bars_take_two_rows(
    settings: Settings, pane: tuple[Path, Json], effective: Force
) -> None:
    """Frame i is i / (n - 1) of the clip, as the render view's tags count. The `set` value wins over the plan's, and
    the end effect shares frames with the beat, so it takes a second row. Mutation: `n` in place of n - 1 in _span, or
    the plan's window read first, turns this red."""
    d, j = pane
    effective(PANE, flow="director", sets={"pane_becomes_view.window": [0.35, 0.97]})
    v = timeline_view(settings, d, j)
    beat, end, camera = clips(v)
    assert v["frames"] == 90 and (beat["a"], beat["b"], beat["lane"]) == (32, 87, 0)
    assert beat["window"] == [0.35, 0.97] and beat["edit"]["start"]["change"]["from"] == 0.35
    assert (beat["edit"]["start"]["max"], beat["edit"]["end"]["min"]) == (0.96, 0.36)
    assert (end["kind"], end["a"], end["b"], end["lane"], v["tracks"][0]["lanes"]) == ("effect", 82, 90, 1, 3)
    assert (camera["kind"], camera["lane"]) == ("camera", 2)
    assert v["length"]["change"]["key"] == "seconds" and v["length"]["min"] == 0.1
    still = v["tracks"][2]["items"][0]
    assert (still["kind"], still["by"], still["label"]) == ("generated", "plan", "r10_m3_pane.png")
    assert still["a"] == round((0.35 + 0.4 * 0.62) * 89)
    effective(PANE, flow="director", sets={"pane_becomes_view.skip": True})
    assert clips(timeline_view(settings, d, j))[0]["muted"] is True


def test_a_director_render_brings_the_renderers_own_pauses_and_windows(
    settings: Settings, runner: Runner, pane: tuple[Path, Json], effective: Force, fixture_pair: str
) -> None:
    """The bar stands where info.json's layer says, since the motion model moves a late beat; the handle keeps the asked
    value. Mutation: the drawn window left out keeps the bar at the plan's place; the pauses listed frame by frame in
    place of one run turn this red too."""
    d, j = pane
    ref = f"frozen:{fixture_pair}_r1"
    rec = runner.start_stage(d, j, stage_def("director", "render"), {"plan": ref, "name": "x", "draft": 480})
    assert wait_record(d, rec["id"])["state"] == "done"
    name = f"{fixture_pair}_r1_c1-x"
    folder = candidate(settings, d, j, "draft", name)["dir"]
    info = read_json(folder / "info.json")
    info["layers"] = [{"name": "lift", "by": "keyframe_chain", "window": [0.2, 0.9]}]
    info["motion_px"] = [4.0] * 40 + [0.1] * 3 + [4.0] * 46
    write_json(folder / "info.json", info)
    effective(read_json(settings.director_plans / f"{fixture_pair}_r1.json"), flow="director", draft=480)
    v = timeline_view(settings, d, j, "draft", name)
    assert v["source"]["base_differs"] is False
    beat, n = clips(v)[0], v["frames"]
    assert beat["window"] == [0.3, 0.9] and beat["a"] == -(-0.2 * (n - 1) // 1)
    assert beat["sub"] == "keyframe_chain, moved by the motion model"
    assert {"frame": 40, "to": 42, "kind": "stall"} in v["tracks"][3]["flags"]
    assert len(v["tracks"][3]["series"]) == n - 1


# ------------------------------------------------------------------ align


@pytest.mark.parametrize(("seconds", "frames"), [(2.5, 75), (4.6, 137), (12.0, 360), (99.0, 360)])
def test_an_export_counts_its_holds_and_its_change_one_by_one(seconds: float, frames: int) -> None:
    """reveal.py's export_video rounds each part to frames, so 4.6 s is 137 frames and not 138. Mutation:
    round(seconds * 30) turns the second row red; the clamp left out, the last."""
    assert tl.export_frames(seconds) == frames


def test_an_export_is_one_clip_with_the_length_in_seconds(
    settings: Settings, fixture_pair: str, effective: Force
) -> None:
    """Mutation: the pair's 0.1 to 10 s taken for the export's range turns this red."""
    j = create_job(settings, "align", fixture=fixture_pair)
    d = settings.root / j["root"]
    effective(flow="align", seconds=5.0, style="fade", aspect="1:1")
    v = timeline_view(settings, d, j)
    (clip,) = clips(v)
    assert (clip["kind"], clip["a"], clip["b"], clip["label"]) == ("clip", 0, v["frames"], "fade, 1:1")
    h = clip["edit"]["length"]
    assert (h["change"]["key"], h["change"]["from"], h["min"], h["max"]) == ("seconds", 5.0, 2.5, 12)


# ------------------------------------------------------------------ the ops


def steps(*rows: Json) -> Json:
    return {"timeline": list(rows)}


H0, H1 = {"key": 0, "hold": 14}, {"key": 1, "hold": 12}
OUT, BACK = {"to": 1, "n": 12, "method": "rife"}, {"to": 0, "n": 12, "method": "rife"}
LOOP = steps(H0, OUT, H1, BACK)
CASES: list[tuple[str, Json, int, Any, Json, list[Json], str | None]] = [
    # op, plan, stills, item, args, the steps after, the item to select
    ("add_hold", LOOP, 2, "t1", {}, [H0, OUT, {"key": 1}, H1, BACK], "t2"),
    ("add_hold", LOOP, 2, None, {}, [H0, OUT, H1, BACK, {"key": 0}], "t4"),
    ("add_hold", LOOP, 2, "t3", {"frames": 5}, [H0, OUT, H1, BACK, {"key": 0, "hold": 5}], "t4"),
    ("add_leg", LOOP, 3, "t0", {}, [H0, {"to": 2, "n": 8}, OUT, H1, BACK], "t1"),
    ("add_leg", LOOP, 3, "t2", {}, [H0, OUT, H1, {"to": 2, "n": 8}, BACK], "t3"),
    ("add_leg", steps(H0, OUT, H1), 2, None, {}, [H0, OUT, H1, {"to": 0, "n": 8}], "t3"),
    ("add_leg", LOOP, 3, "t1", {}, [H0, OUT, {"to": 2, "n": 8}, H1, BACK], "t2"),
    ("add_leg", LOOP, 3, "t3", {"to": 2, "n": 4}, [H0, OUT, H1, BACK, {"to": 2, "n": 4}], "t4"),
    ("add_hold", steps(), 2, None, {}, [{"key": 0}], "t0"),
    ("remove", LOOP, 2, "t2", {}, [H0, OUT, BACK], None),
    ("move", LOOP, 2, "t2", {"dir": "right"}, [H0, OUT, BACK, H1], "t3"),
    ("split", LOOP, 2, "t0", {}, [{"key": 0, "hold": 7}, {"key": 0, "hold": 7}, OUT, H1, BACK], "t0"),
    ("split", LOOP, 2, "t2", {"at": 5}, [H0, OUT, {"key": 1, "hold": 5}, {"key": 1, "hold": 7}, BACK], "t2"),
    ("duplicate", LOOP, 2, "t0", {}, [H0, H0, OUT, H1, BACK], "t1"),
    ("duplicate", LOOP, 2, "t3", {}, [H0, OUT, H1, BACK, OUT], "t4"),
    (
        "duplicate",
        steps(H0, {"to": 0, "through": [1], "n": 9}),
        2,
        "t1",
        {},
        [H0, *[{"to": 0, "through": [1], "n": 9}] * 2],
        "t2",
    ),
    ("set_method", LOOP, 2, "t1", {"method": "snap"}, [H0, OUT | {"method": "snap"}, H1, BACK], "t1"),
]


@pytest.mark.parametrize(("op", "plan", "stills", "item", "args", "after", "select"), CASES)
def test_each_op_from_a_plan_to_a_plan(
    op: str, plan: Json, stills: int, item: Any, args: Json, after: list[Json], select: str | None
) -> None:
    """The rules of plan.js's buttons: a new step lands after the selected one, else at the end; a new hold stands on
    the still before it (peStillAfter); a new leg leads to the next step's still, at the end to the first step's, and
    one still on when it would lead to itself (peAddTr). The plan given is not touched, and one op is one change.
    Mutation: a new step put before the selected one, or the one-still-on rule left out, turns rows red."""
    kept = copy.deepcopy(plan)
    new, chosen, _note = apply_op(plan, stills, op, item, args)
    assert new["timeline"] == after and chosen == select
    assert plan == kept
    assert op_changes(plan, new) == [
        {"target": "plan", "path": "/timeline", "from": plan["timeline"], "to": after},
    ]


def test_a_chain_is_split_at_one_of_its_stills_with_its_lists_shared_out() -> None:
    """Every list with an entry per leg goes with its legs, and the two lengths sum to n. Mutation: `weights` left whole
    makes loop_seq.py share the time by the first ones only; `through` cut at k in both parts passes still 2 twice."""
    new, _, _ = apply_op(CHAIN, 4, "split", "t1", {"still": 2})
    _, a, b = new["timeline"]
    assert (a["to"], a["through"], a["weights"], a["rife_scales"]) == (2, [1], [1, 1], [1, 0.5])
    assert (b["to"], b["through"], b["weights"], b["rife_scales"]) == (0, [3], [2, 1], [1, 1])
    assert (a["leg_anchors"], b["leg_anchors"]) == ([None, [[1, 2, 3, 4]]], [None, None])
    assert (a["n"], b["n"]) == (16, 24) and a["soft"] == b["soft"] == 0.5
    first, _, _ = apply_op(CHAIN, 4, "split", "t1", {"at": 9})
    assert (first["timeline"][1]["to"], first["timeline"][1]["through"], first["timeline"][1]["n"]) == (1, [], 9)
    middle, _, _ = apply_op(CHAIN, 4, "split", "t1", {})
    assert middle == new


@pytest.mark.parametrize(
    ("plan", "stills", "item", "halves"), [(ANGEL, 2, "t2", ("t2", "t3")), (CHAIN, 4, "t1", ("t1", "t2"))]
)
def test_a_split_and_the_removal_of_one_half_leave_a_plan_the_check_takes(
    plan: Json, stills: int, item: str, halves: tuple[str, str]
) -> None:
    """The acceptance of the brief, for a hold and for a chain. Mutation: a half of no frame, or a half that leads
    from a still to itself, turns this red."""
    two, _, _ = apply_op(plan, stills, "split", item, {})
    i = int(item[1:])
    key = "hold" if "key" in plan["timeline"][i] else "n"
    assert two["timeline"][i][key] + two["timeline"][i + 1][key] == plan["timeline"][i][key]
    for half in halves:
        one, _, _ = apply_op(two, stills, "remove", half, {})
        assert plan_problems(one, stills) == []
        assert len(one["timeline"]) == len(plan["timeline"])


def test_another_method_takes_the_old_ones_keys_with_it() -> None:
    """What the new method does not read leaves with the old one, a key outside the schema too (loop_seq.py reads the
    teleport's `flash`, which SCHEMA.md does not list), and the op says so. Mutation: the keys kept turns this red."""
    leg = OUT | {"margin": 0.04, "local": [{"box": [0, 0, 1, 1]}], "ease": "sine", "flash": 1}
    new, _, note = apply_op(steps(H0, leg), 2, "set_method", "t1", {"method": "dissolve"})
    assert new["timeline"][1] == {"to": 1, "n": 12, "method": "dissolve", "ease": "sine"}
    assert note == "Left out, since only the old method reads them: flash, local, margin."


def test_an_op_that_leaves_a_jump_says_where() -> None:
    """A hold on another still than the one before it is a cut in the clip. Mutation: a jump that was there before the
    op reported again turns the last line red."""
    cut, _, note = apply_op(LOOP, 2, "remove", "t1", {})
    assert note == "The clip now jumps from still 0 to still 1 at step 1. A leg between them would draw the change."
    assert apply_op(LOOP, 2, "split", "t0", {})[2] is None
    assert apply_op(cut, 2, "split", "t0", {})[2] is None


def test_the_last_effect_takes_the_key_with_it() -> None:
    """peRemove's rule. Mutation: an empty list left behind turns this red."""
    one, item, _ = apply_op(ANGEL, 2, "remove", "e0", {})
    assert [e["kind"] for e in one["effects"]] == ["parallax"] and item is None
    none, _, _ = apply_op(one, 2, "remove", "e0", {})
    assert "effects" not in none
    assert op_changes(one, none) == [{"target": "plan", "path": "/effects", "from": one["effects"], "to": None}]


REFUSED: list[tuple[str, Json, Any, Json, str]] = [
    ("twist", LOOP, "t0", {}, "the op is one of"),
    ("add_leg", steps(), None, {}, "the first step has to be a hold"),
    ("remove", LOOP, "t9", {}, "no item 't9'"),
    ("remove", LOOP, None, {}, "no item None"),
    ("remove", LOOP, "t0", {}, "the first step has to be a hold"),
    ("move", LOOP, "t0", {"dir": "right"}, "the first step has to be a hold"),
    ("move", LOOP, "t3", {"dir": "right"}, "step 3 is the last one"),
    ("move", LOOP, "t0", {"dir": "left"}, "step 0 is the first one"),
    ("move", LOOP, "t1", {}, "dir is left or right"),
    ("move", LOOP, "t2", {"dir": "left"}, "a leg from a still to the same still"),
    ("add_leg", LOOP, "t0", {}, "a leg from a still to the same still"),
    ("add_leg", LOOP, "t2", {}, "Remove that leg first."),
    ("add_leg", LOOP, "t0", {"to": 5}, "to names still 5, and this job has 2: 0 to 1 (/timeline/1/to)"),
    ("add_hold", LOOP, "t0", {"still": "one"}, "still is a whole number"),
    ("split", LOOP, "t1", {}, "Its curve moves the change inside the leg, and its length makes it slower or faster."),
    ("split", steps({"key": 0}), "t0", {}, "a step of one frame has no middle"),
    ("split", LOOP, "t0", {"at": 14}, "at is 1 to 13"),
    ("split", CHAIN, "t1", {"still": 0}, "the chain passes stills 1, 2, 3; split it at one of them"),
    ("split", steps(H0, {"to": 0, "through": [1], "n": 9, "method": "slices"}), "t1", {}, "follows its own schedule"),
    ("duplicate", steps(H0, {"to": 1, "method": "cut"}), "t1", {}, "a second cut here would change nothing"),
    ("duplicate", steps(H0, OUT | {"method": "morph", "anchors": "1,1,2,2"}), "t1", {}, "names places in its own two"),
    ("set_method", LOOP, "t0", {"method": "snap"}, "a hold has no method"),
    ("set_method", LOOP, "t1", {"method": "melt"}, "the method is one of"),
    ("set_method", LOOP, "t1", {"method": "rife"}, "this leg is a rife leg already"),
    ("set_method", CHAIN, "t1", {"method": "morph"}, "Split the chain first."),
    ("set_method", LOOP, "t1", {"method": "sheets"}, "comes back to the still it starts from"),
    (
        "set_method",
        LOOP,
        "t1",
        {"method": "slide"},
        "box_b",
    ),
    ("split", ANGEL, "e0", {}, "an effect runs over the whole clip"),
]


@pytest.mark.parametrize(("op", "plan", "item", "args", "says"), REFUSED)
def test_an_op_that_the_renderer_would_stop_on_is_refused(
    op: str, plan: Json, item: Any, args: Json, says: str
) -> None:
    """Mutation: refuse_faults left out of apply_op lets a leg stand first, a still that is missing and a slide without
    its boxes through, and turns four rows red; a plain leg split into two (the second would rest) turns another."""
    with pytest.raises(StudioError) as e:
        apply_op(plan, 4 if plan is CHAIN else 2, op, item, args)
    assert says in str(e.value) and e.value.code in (400, 404)


def test_the_buttons_offered_are_the_ops_that_work(
    settings: Settings, job: tuple[Path, Json], effective: Force
) -> None:
    """`edit` is read off the ops themselves. Mutation: `split` offered on every leg turns this red."""
    d, j = job
    effective(LOOP)
    v = timeline_view(settings, d, j)
    assert v["ops"] == ["add_hold", "add_leg", "remove", "move", "split", "duplicate", "set_method"]
    offered = [[k for k in ("remove", "move", "split", "duplicate", "set_method") if i["edit"][k]] for i in clips(v)]
    assert offered == [
        ["split", "duplicate"],
        ["remove", "duplicate", "set_method"],  # past the hold it would meet a leg to its own still
        ["remove", "move", "split", "duplicate"],
        ["remove", "move", "duplicate", "set_method"],
    ]
    assert [i["edit"]["moves"] for i in clips(v)] == [[], [], ["right"], ["left"]]


@pytest.mark.skipif(not CHECKER.is_file(), reason=f"the no-slop checker is absent at {CHECKER}")
def test_what_an_op_says_passes_the_prose_checker(tmp_path: Path) -> None:
    """The page prints the notes and the refusals. Mutation: a refusal of over 40 words turns this red."""
    said = [NOTES["jump"].format(a=0, b=1, i=2), NOTES["dropped"].format(keys="local, margin"), NO_CHANGE]
    for op, plan, item, args, _ in REFUSED:
        with pytest.raises(StudioError) as e:
            apply_op(plan, 4 if plan is CHAIN else 2, op, item, args)
        said.append(str(e.value))
    found = blocks(tmp_path, said, 40)
    assert not found, found


# ------------------------------------------------------------------ over HTTP


def test_the_two_routes_answer_for_a_job(client: Client, stills: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """One walk over the list with this file's own spy: the model without and with a render, the op, and the refusals.
    Mutation: a row put behind the fallbacks answers 404; the query left out of get_timeline gives the state in place of
    a 404 for a render that is not there."""
    hits: set[str] = set()
    real = routes.match

    def spy(method: str, path: str) -> Any:
        found = real(method, path)
        if found:
            hits.add(found[0].name)
        return found

    monkeypatch.setattr(routes, "match", spy)
    code, made, _ = client.post("/api/jobs", {"flow": "loop", "folder": str(stills), "seq": "tiny"})
    assert code == 201
    base = f"/api/jobs/{made['id']}"
    code, v, _ = client.get(f"{base}/timeline")
    assert code == 200 and set(v) == {
        "flow",
        "fps",
        "frames",
        "seconds",
        "estimated",
        "source",
        "length",
        "ops",
        "tracks",
        "tables",
    }
    assert (
        clips(v) == [] and v["ops"] == [] and [t["id"] for t in v["tracks"]] == ["clips", "effects", "marks", "measure"]
    )
    code, body, _ = client.post(f"{base}/timeline/op", {"op": "add_hold"})
    assert code == 409 and "make the first plan" in body["error"]
    assert client.post(f"{base}/plans", {"name": "p", "plan": FROZEN_PLAN})[0] == 201
    code, v, _ = client.get(f"{base}/timeline")
    assert code == 200 and lengths(v) == [3, 2, 2, 2] and v["source"]["plan"] == "job:p"
    code, body, _ = client.post(f"{base}/timeline/op", {"op": "split", "item": "t0", "args": {"at": 1}})
    assert code == 200 and body["item"] == "t0" and body["changes"][0]["to"][0] == {"key": 0, "hold": 1}
    assert body["stored"] is True and [p["path"] for p in body["work"]["pending"]] == ["/timeline"]
    code, v, _ = client.get(f"{base}/timeline")
    assert code == 200 and lengths(v) == [1, 2, 2, 2, 2] and v["source"]["pending"] == 1
    code, body, _ = client.post(f"{base}/timeline/op", {"op": "split", "item": "t0", "args": 3})
    assert code == 400 and body["error"] == "args is an object"
    assert client.get(f"{base}/timeline?kind=draft&name=none")[0] == 404
    code, body, _ = client.get(f"{base}/timeline?kind=draft")
    assert code == 400 and "both its kind" in body["error"]
    assert {r.name for r in routes_timeline.ROUTES} <= hits and len(routes_timeline.ROUTES) == 2


def test_an_op_on_a_job_without_steps_is_refused(client: Client, fixture_pair: str) -> None:
    """Mutation: the flow check left out answers the 409 of a loop without a plan."""
    code, made, _ = client.post("/api/jobs", {"flow": "pair", "fixture": fixture_pair})
    assert code == 201
    code, body, _ = client.post(f"/api/jobs/{made['id']}/timeline/op", {"op": "add_hold"})
    assert code == 400 and "this job has no steps" in body["error"]


# ------------------------------------------------------------------ the fix round of 2026-12-27


def marks_on(v: Json) -> list[tuple[int | None, int]]:
    return [(m["frame"], m["a"]) for m in v["tracks"][2]["items"]]


def test_a_mark_stands_where_its_frame_is_drawn(settings: Settings, rendered: tuple[Path, Json]) -> None:
    """The drive's F1: with a length change waiting, the marks stood at the clip's numbers on a timeline of the plan's,
    and a press on one changed another. The clip holds 3 + 2 + 2 + 2 frames; the leg waits at 6. Mutation: `a` left at
    the clip's own number, or `frame` moved with it."""
    d, j = rendered
    for f in (1, 4, 8):
        mark_frame(settings, d, j, {"kind": "draft", "name": "c1", "frame": f})
    assert marks_on(timeline_view(settings, d, j, "draft", "c1")) == [(1, 1), (4, 4), (8, 8)]
    change = {"target": "plan", "path": "/timeline/1/n", "from": 2, "to": 6}
    add_changes(settings, d, j, {"changes": [change]}, coerce)
    v = timeline_view(settings, d, j, "draft", "c1")
    assert v["source"]["stale"] and v["frames"] == 13
    assert marks_on(v) == [(1, 1), (4, 6), (8, 12)]
    add_changes(
        settings, d, j, {"changes": [{**change, "path": "/timeline/-", "from": None, "to": {"key": 0}}]}, coerce
    )
    assert marks_on(timeline_view(settings, d, j, "draft", "c1")) == [(1, 1), (4, 6), (8, 12)]


def test_a_mark_after_a_new_hold_moves_with_its_step(settings: Settings, rendered: tuple[Path, Json]) -> None:
    """Mutation: a step looked up by its number alone."""
    d, j = rendered
    for f in (1, 5):
        mark_frame(settings, d, j, {"kind": "draft", "name": "c1", "frame": f})
    timeline_op(settings, d, j, {"op": "add_hold", "item": "t0", "args": {"frames": 4}})
    assert marks_on(timeline_view(settings, d, j, "draft", "c1")) == [(1, 1), (5, 9)]


@pytest.mark.parametrize("item", ["t1", "t2"])
def test_removing_a_leg_never_leaves_one_that_shows_nothing(item: str) -> None:
    """The drive's F9 by its two presses: the leg goes, then the hold after it. The second press is refused in words.
    Mutation: the walk over the legs left out of the strict check."""
    after = apply_op(LOOP, 2, "remove", item, {})[0]
    with pytest.raises(StudioError, match="That would leave a leg from a still to the same still"):
        apply_op(after, 2, "remove", "t1", {})


def test_the_camera_of_a_directed_clip_has_a_bar(settings: Settings, pane: tuple[Path, Json], effective: Force) -> None:
    """The critique's finding 12: 27 frames without a bar, where the camera moves. Mutation: the bar left out, given a
    handle, or drawn for a clip whose camera stands still."""
    d, j = pane
    effective(PLAN_R12)
    v = timeline_view(settings, d, j)
    bar = next(it for it in clips(v) if it["kind"] == "camera")
    assert (bar["id"], bar["a"], bar["b"], bar["label"]) == ("camera", 0, v["frames"], "the camera")
    assert not any(bar["edit"][k] for k in ("length", "start", "end", "move"))
    assert set(bar["select"]["keys"]) <= {r["set_key"] for r in SET_KEYS}
    assert all(it["lane"] != bar["lane"] for it in clips(v) if it["kind"] == "beat")
    still = copy.deepcopy(PLAN_R12)
    for c in still["concepts"]:
        c["container"] = {"in": "B", "kind": "none"}
    effective(still)
    assert "camera" not in {it["kind"] for it in clips(timeline_view(settings, d, j))}


@pytest.mark.parametrize(
    ("knobs", "pair_class", "off"),
    [
        ({"preset": "luma", "anchors": "1,1,2,2"}, "A", {"warp", "anchors", "anchor_falloff", "camera", "zoom"}),
        ({"preset": "morph"}, "A", {"camera", "zoom", "anchor_falloff"}),
        ({"preset": "morph", "force_class": "B", "anchors": "1,1,2,2"}, "A", set()),
        ({"preset": "morph", "anchors": "1,1,2,2"}, None, set()),
    ],
)
def test_a_setting_that_cannot_act_says_why(knobs: Json, pair_class: str | None, off: set[str]) -> None:
    """The critique's finding 6, by the three conditions it measured. Mutation: a condition dropped or turned round."""
    rows = affects_now("pair", knobs, pair_class)
    idle = {k.removeprefix("render.") for k, r in rows.items() if not r["acts"]["ok"]} - {"force_class"}
    assert idle == off and all(bool(r["acts"]["why"]) != r["acts"]["ok"] for r in rows.values())
    assert all(r["acts"] == {"ok": True, "why": None} for r in affects_now("loop", {}).values())
