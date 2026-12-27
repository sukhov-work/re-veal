"""The working state of a job (jobs/work.py) and the editor's routes (server/routes_edit.py): what is pending, what it
is applied to, a stale `from`, the base he goes on from, one run of the effective state, a part of a loop, the clip he
keeps and the draft a second look may be asked about.

Mutations applied to a copy on 2026-12-27 are named in the report e_f1_changes_chain.md."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, sha256_file, write_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.grades import keep_clip, save_grade, write_request
from reveal_studio.jobs.plans import plans_of, save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.rounds import open_round
from reveal_studio.jobs.store import create_director_job, create_job, create_pair_job, find_job
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.choosers import prepare, start
from reveal_studio.runner.process import Runner
from reveal_studio.server import routes, routes_edit
from reveal_studio.views.job import job_view

from .conftest import FROZEN_PLAN, PAIR, Client, run, wait_for, wait_record
from .test_director_flow import R12, write_director_pair

Job = tuple[Path, Json]
HITS: set[str] = set()


@pytest.fixture(autouse=True)
def record_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every route the dispatcher matches is recorded, so the walk can assert the editor's list is covered."""
    real = routes.match

    def spy(method: str, path: str) -> tuple[routes.Route, re.Match[str]] | None:
        found = real(method, path)
        if found:
            HITS.add(found[0].name)
        return found

    monkeypatch.setattr(routes, "match", spy)


@pytest.fixture
def loop(settings: Settings, runner: Runner, registered: Job) -> Job:
    """A registered loop job with one full render, c1, of the frozen plan."""
    d, j = registered
    assert run(runner, d, j, "render", {"plan": "frozen:tiny_a1", "name": "c1"})["state"] == "done"
    return d, j


@pytest.fixture
def pair(settings: Settings, fixture_pair: str) -> Job:
    j = create_pair_job(settings, fixture=fixture_pair)
    return settings.root / j["root"], j


@pytest.fixture
def director(settings: Settings, root: Path) -> Job:
    write_director_pair(root)
    j = create_director_job(settings, PAIR)
    return find_job(settings, j["id"]), j


def plan_change(path: str, old: Any, new: Any, **more: Any) -> Json:
    return {"target": "plan", "path": path, "from": old, "to": new, **more}


def knob(key: str, old: Any, new: Any, stage: str = "render") -> Json:
    return {"target": "knob", "stage": stage, "key": key, "from": old, "to": new}


def put(settings: Settings, at: Job, *changes: Json, **body: Any) -> Json:
    return wk.add_changes(settings, *at, {"changes": list(changes), **body}, coerce)


def refused(settings: Settings, at: Job, *changes: Json, **body: Any) -> tuple[int, list[Json]]:
    """The code and the reasons of a body that is refused; nothing of it may be stored."""
    before = wk.read_work(at[0])
    with pytest.raises(StudioError) as e:
        put(settings, at, *changes, **body)
    assert wk.read_work(at[0]) == before
    return e.value.code, e.value.extra["refused"]


def work_run(runner: Runner, at: Job, stage: str = "render", **given: Any) -> Json:
    """What POST work/render does, waited for."""
    d, j = at
    s = stage_def(j["flow"], stage)
    return wait_record(d, start(runner, d, j, s, prepare(runner, d, j, s, given))["id"])


# ---------------------------------------------------------------- the state


def test_a_job_without_the_file_reads_as_it_did(settings: Settings, runner: Runner, loop: Job) -> None:
    """The base is the last render's plan and settings, nothing is pending, no chain, and reading writes no file.
    Mutation: the base left null without work.json (the editor then opens on no plan), or a read that writes."""
    d, j = loop
    (d / wk.FILE).unlink()  # as a job made before 2026-12-27
    names = sorted(p.name for p in d.iterdir())
    v = job_view(runner, d, j)
    base = {"plan": "frozen:tiny_a1", "records": {}}
    assert v["work"] == {"pending": 0, "base": base, "from": "full:c1"} and v["chain"] is None
    w = wk.work_view(settings, d, j)
    assert (w["pending"], w["warnings"], w["base"]) == ([], [], v["work"]["base"])
    assert w["effective"]["plan"] == FROZEN_PLAN and w["effective"]["set"] == {}
    assert w["effective"]["knobs"]["registration"]["depth_maps"] is True  # its last run's
    assert w["effective"]["knobs"]["render"] == {"plan": "frozen:tiny_a1", "name": "", "draft": 0, "fps": 25}
    assert [n for n in sorted(p.name for p in d.iterdir()) if n not in names] in ([], ["cache"])


def test_a_new_job_has_no_plan_and_a_plan_saved_since_the_last_render_is_the_base(
    settings: Settings, runner: Runner, registered: Job
) -> None:
    """The strip's rule for the next render (js/next.js loopPlanRef). Mutation: the last render's plan taken first."""
    d, j = registered
    assert wk.work_view(settings, d, j)["base"]["plan"] is None
    assert wk.effective(settings, d, j)["plan"] is None
    code, why = refused(settings, registered, plan_change("/crf", None, 12))
    assert code == 409 and why[0]["reason"] == "this job has no plan yet: make a first plan, then change it"
    assert run(runner, d, j, "render", {"plan": "frozen:tiny_a1", "name": "c1"})["state"] == "done"
    (d / wk.FILE).unlink()
    save_plan(settings, d, j, "newer", {**FROZEN_PLAN, "crf": 20})
    assert wk.work_view(settings, d, j)["base"]["plan"] == "job:newer"


def test_changes_are_stored_and_survive_a_reload(settings: Settings, loop: Job) -> None:
    """Measured before this day: an unsaved edit was gone after a reload (e_seams.md 3.1). Mutation: the pending list
    kept in memory, `from` stored as the writer sent it, or the effective plan without the change."""
    d, j = loop
    w = put(settings, loop, plan_change("/timeline/1/n", 2, 6, why="slower"), knob("fps", 25, 30), by="director")
    assert [(p["id"], p["from"], p["to"], p["by"]) for p in w["pending"]] == [
        ("plan:/timeline/1/n", 2, 6, "director"),
        ("knob:render.fps", 25, 30, "director"),
    ]
    again = wk.work_view(settings, d, j)
    assert again == w and again["effective"]["plan"]["timeline"][1]["n"] == 6
    assert again["effective"]["knobs"]["render"]["fps"] == 30
    assert read_json(settings.frozen_plans / "tiny_a1.json") == FROZEN_PLAN  # the base itself is never written
    assert not list(d.glob("*.part"))
    assert wk.work_brief(settings, d, j)["pending"] == 2


def test_one_change_per_key_the_newest_last(settings: Settings, loop: Job) -> None:
    """The main thread's ruling 2 of 2026-12-27. Mutation: the replaced change left in its old place (an older list
    change after it then undoes it), its `from` moved to the last pending value, or a change back at the base kept."""
    put(settings, loop, plan_change("/timeline/1/n", 2, 6), plan_change("/crf", 14, 20))
    w = put(settings, loop, plan_change("/timeline/1/n", 6, 9))
    assert [(p["id"], p["from"], p["to"]) for p in w["pending"]] == [
        ("plan:/crf", 14, 20),
        ("plan:/timeline/1/n", 2, 9),
    ]
    w = put(settings, loop, plan_change("/timeline/1/n", 9, 2))
    assert [p["id"] for p in w["pending"]] == ["plan:/crf"]


def test_a_list_change_drops_the_ones_under_it(settings: Settings, loop: Job) -> None:
    """A new /timeline holds the leg's pending length already. Mutation: the older /timeline/1/n kept lands on another
    step, or a step's removal kept under its own number."""
    put(settings, loop, plan_change("/timeline/1/n", 2, 6), plan_change("/crf", 14, 20))
    rows = wk.effective(settings, *loop)["plan"]["timeline"]
    w = put(settings, loop, plan_change("/timeline", rows, [*rows, {"key": 0, "hold": 4}]))
    assert [p["id"] for p in w["pending"]] == ["plan:/crf", "plan:/timeline"]
    assert w["pending"][1]["from"] == FROZEN_PLAN["timeline"]
    w = put(settings, loop, plan_change("/timeline/4/hold", 4, 7))
    assert [p["id"] for p in w["pending"]] == ["plan:/crf", "plan:/timeline", "plan:/timeline/4/hold"]
    w = put(settings, loop, plan_change("/timeline/2", rows[2], None))  # a step goes: one change of the whole list
    assert [p["id"] for p in w["pending"]] == ["plan:/crf", "plan:/timeline"]
    steps = w["effective"]["plan"]["timeline"]
    assert len(steps) == 4 and steps[1]["n"] == 6 and steps[3] == {"key": 0, "hold": 7}
    w = put(settings, loop, plan_change("/effects/-", None, {"kind": "glow", "gain": 0.2}))
    assert w["effective"]["plan"]["effects"] == [{"kind": "glow", "gain": 0.2}]
    w = put(settings, loop, plan_change("/effects", [{"kind": "glow", "gain": 0.2}], None))
    assert "effects" not in w["effective"]["plan"] and "plan:/effects" not in [p["id"] for p in w["pending"]]


def test_a_stale_from_answers_409_and_force_stores_it(settings: Settings, loop: Job) -> None:
    """Acceptance. Mutation: `from` compared with the base in place of the effective value (the second row), an absent
    key's null not checked, or `force` skipping the type check as well."""
    code, why = refused(settings, loop, plan_change("/timeline/1/n", 3, 6))
    assert code == 409 and why == [
        {"index": 0, "key": "plan:/timeline/1/n", "reason": "/timeline/1/n is 2 now, not 3", "code": 409, "present": 2}
    ]
    put(settings, loop, plan_change("/timeline/1/n", 2, 6))
    assert refused(settings, loop, plan_change("/timeline/1/n", 2, 8))[1][0]["present"] == 6
    assert refused(settings, loop, plan_change("/timeline/1/margin", 0, 0.1))[1][0]["present"] is None
    assert refused(settings, loop, knob("fps", 24, 30))[0] == 409
    w = put(settings, loop, plan_change("/timeline/1/n", 3, 8), force=True)
    assert [(p["from"], p["to"]) for p in w["pending"]] == [(2, 8)]
    assert refused(settings, loop, plan_change("/timeline/1/n", 3, "x"), force=True)[0] == 400


def test_one_bad_change_refuses_the_body_with_a_reason_for_each(settings: Settings, loop: Job) -> None:
    """Acceptance: the five loose cases through the real path, each with a sentence that names its key. Mutation: the
    good change of a refused body stored, or the first reason answered for all."""
    amp: Json = {"kind": "parallax"}
    rows = FROZEN_PLAN["timeline"]
    for change, key in (
        (plan_change("/timeline/1/n", 2, "twelve"), "n takes a whole number"),
        (plan_change("/timeline/1/speed", None, 2), "speed is no key of a rife step"),
        (plan_change("/timeline/1/to", 1, 7), "to names still 7"),
        (plan_change("/timeline", rows, rows[1:]), 'with "to"'),
        (plan_change("/effects", None, [amp]), "has no amp"),
    ):
        code, why = refused(settings, loop, plan_change("/crf", 14, 12), change)
        assert code == 400 and [r["index"] for r in why] == [1] and key in why[0]["reason"], why
    code, why = refused(settings, loop, knob("fps", 25, "x"), plan_change("/crf", 14, 12), knob("speed", None, 2))
    assert code == 400 and [(r["index"], r["key"]) for r in why] == [(0, "knob:render.fps"), (2, "knob:render.speed")]
    technique = {"target": "technique", "to": {"flow": "director", "recipe": "flow_morph"}}  # built since 2026-12-27
    code, why = refused(settings, loop, technique)
    assert (code, why[0]["reason"]) == (400, "flow_morph is a recipe of the pair flow, not of director")
    for body in ({}, {"changes": []}, {"changes": "x"}):
        with pytest.raises(StudioError, match="one change or more under `changes`"):
            wk.add_changes(settings, *loop, body, coerce)


def test_changes_that_need_each_other_are_taken_together(settings: Settings, loop: Job) -> None:
    """The plan is checked once, after the whole body. Mutation: each change checked alone refuses the switch to a
    method with required keys in any order."""
    boxes = [plan_change(f"/timeline/1/box_{x}", None, [0.1, 0.1, 0.4, 0.6]) for x in "ab"]
    code, why = refused(settings, loop, plan_change("/timeline/1/method", "rife", "slide"))
    assert code == 400 and [r["reason"].split(",")[0] for r in why] == [f"a slide step has no box_{x}" for x in "ab"]
    w = put(settings, loop, plan_change("/timeline/1/method", "rife", "slide"), *boxes)
    assert len(w["pending"]) == 3
    with pytest.raises(StudioError, match="another pending change needs this one: a slide step has no box_a") as e:
        wk.discard(settings, *loop, {"keys": ["plan:/timeline/1/box_a"]})
    assert e.value.code == 409


def test_a_ruled_out_value_warns_and_is_stored(settings: Settings, loop: Job) -> None:
    """Acceptance. Mutation: the warnings read from the base plan, or a ruling that refuses."""
    w = put(settings, loop, knob("ecc_refine", False, True, "registration"))
    assert [(h["knob"], h["value"]) for h in w["warnings"]] == [("registration.ecc_refine", True)]
    w = put(settings, loop, plan_change("/timeline/1/method", "rife", "slices"))
    assert [h["path"] for h in w["warnings"]] == ["registration.ecc_refine", "/timeline/1/method"]
    assert len(w["pending"]) == 2


def test_the_refusals_can_be_asked_for_without_storing(settings: Settings, loop: Job) -> None:
    """For the director's proposals (builder B1): the server marks each one before he sees it. Mutation: a store."""
    body = {"changes": [plan_change("/crf", 14, 12), knob("fps", 25, "x")], "by": "director"}
    assert [(r["index"], r["code"]) for r in wk.refusals(settings, *loop, body, coerce)] == [(1, 400)]
    assert wk.refusals(settings, *loop, {"changes": [plan_change("/crf", 14, 12)]}, coerce) == []
    assert wk.read_work(loop[0])["pending"] == []


def test_discard_takes_the_named_ones_or_all(settings: Settings, loop: Job) -> None:
    put(settings, loop, plan_change("/crf", 14, 12), knob("fps", 25, 30))
    w = wk.discard(settings, *loop, {"keys": ["plan:/crf"]})
    assert [p["id"] for p in w["pending"]] == ["knob:render.fps"] and w["effective"]["plan"] == FROZEN_PLAN
    for body, code, says in (
        ({"keys": ["plan:/crf"]}, 404, "no pending change plan:/crf"),
        ({}, 400, "say which pending changes to discard"),
        ({"all": False}, 400, "say which pending changes to discard"),
    ):
        with pytest.raises(StudioError, match=says) as e:
            wk.discard(settings, *loop, body)
        assert e.value.code == code
    assert wk.discard(settings, *loop, {"all": True})["pending"] == []


def test_another_plan_as_the_base_asks_before_it_drops_the_edits(settings: Settings, loop: Job) -> None:
    """The render's knob `plan` chooses the base. Mutation: the old plan's pending edits applied to the new plan."""
    d, j = loop
    save_plan(settings, d, j, "other", {**FROZEN_PLAN, "crf": 30})
    put(settings, loop, plan_change("/crf", 14, 12), knob("fps", 25, 30))
    choose = knob("plan", "frozen:tiny_a1", "job:other")
    code, why = refused(settings, loop, choose)
    assert code == 409 and "1 pending changes belong to the plan of now" in why[0]["reason"]
    w = put(settings, loop, choose, force=True)
    assert [p["id"] for p in w["pending"]] == ["knob:render.fps", "knob:render.plan"]
    assert (w["base"]["plan"], w["effective"]["plan"]["crf"]) == ("job:other", 30)
    assert refused(settings, loop, knob("plan", "job:other", "job:none"))[0] == 404


# ---------------------------------------------------------------- the director's --set table


def test_an_index_of_a_set_key_lands_in_its_whole_list(settings: Settings, runner: Runner, director: Job) -> None:
    """The main thread's ruling 3. The renderer takes the whole list, so the plan's own other end comes along. Mutation:
    the key kept with its index in the effective table (the runner's check_set refuses it), or the other end lost."""
    end = {"target": "set", "stage": "render", "key": "pane.window[1]", "from": 0.92, "to": 0.8}
    w = put(settings, director, end)
    assert w["effective"]["set"] == {"pane.window": [0.3, 0.8]} == w["effective"]["knobs"]["resolve"]["set"]
    w = put(settings, director, {**end, "key": "pane.window[0]", "from": 0.3, "to": 0.2})
    assert w["effective"]["set"] == {"pane.window": [0.2, 0.8]}
    assert [p["id"] for p in w["pending"]] == ["set:render.pane.window[1]", "set:render.pane.window[0]"]
    code, why = refused(settings, director, {**end, "from": 0.92, "to": 0.7})
    assert code == 409 and why[0]["present"] == 0.8  # the effective value, not the plan's own
    assert refused(settings, director, {**end, "from": None, "key": "pane.window[2]"})[0] == 400
    assert refused(settings, director, {**end, "from": 0.8, "to": None})[0] == 400
    whole = {**end, "key": "pane.window", "from": [0.2, 0.8], "to": [0.1, 0.5]}
    w = put(settings, director, whole)
    assert [p["id"] for p in w["pending"]] == ["set:render.pane.window"] and w["pending"][0]["from"] == [0.3, 0.92]
    rec = work_run(runner, director, draft=480)
    assert rec["state"] == "done" and rec["knobs"]["set"] == {"pane.window": [0.1, 0.5]}
    after = wk.work_view(settings, *director)
    assert after["pending"] == [] and after["effective"]["set"] == {"pane.window": [0.1, 0.5]}  # the record's now
    w = put(settings, director, {**end, "key": "pane.window", "from": [0.1, 0.5], "to": None})
    assert w["effective"]["set"] == {}


def test_a_set_change_is_the_directors_and_its_rows_own(settings: Settings, director: Job) -> None:
    """Mutation: the target taken by any flow, a whole table taken as a knob, or a value outside its row stored."""
    change = {"target": "set", "stage": "render", "key": "parallax_gain", "from": 0.4, "to": 0.5}
    j = create_pair_job(settings, fixture=PAIR)
    pair = (find_job(settings, j["id"]), j)
    assert refused(settings, pair, change)[1][0]["reason"] == "the target `set` is a key of the director's render"
    for key, old, new, says in (
        ("parallax_gain", 0.4, 1.5, "parallax_gain is 0 to 1"),
        ("ghost.window", None, [0, 1], "names no transform"),
        ("end_kind", "b_luma_reveal", "spin", "end_kind is one of"),
    ):
        code, why = refused(settings, director, {**change, "key": key, "from": old, "to": new})
        assert code == 400 and says in why[0]["reason"], why
    assert "with the target `set`" in refused(settings, director, knob("set", {}, {"x": 1}))[1][0]["reason"]
    # a plan change that takes away the transform a pending key names is refused with the reason
    put(settings, director, {**change, "key": "pane.window[1]", "from": 0.92, "to": 0.8})
    name = "/concepts/0/transforms/0/name"
    code, why = refused(settings, director, plan_change(name, "pane", "glass"))
    assert code == 400 and "pane.window names no transform" in why[0]["reason"]


def test_a_director_render_with_a_changed_plan_keeps_its_frozen_name(
    settings: Settings, runner: Runner, director: Job
) -> None:
    """A copy of a copy still renders, under the frozen plan's name (runner/argv_director.py frozen_stem follows the
    copies). Mutation: a copy that names no source, or the tag taken from the first render (a 409)."""
    d, j = director
    assert wk.work_view(settings, d, j)["base"]["plan"] == f"frozen:{R12}"  # the newest round of the pair
    idea = "/concepts/0/idea"
    put(settings, director, plan_change(idea, wk.effective(settings, d, j)["plan"]["concepts"][0]["idea"], "one"))
    first = work_run(runner, director, draft=480)
    assert (first["state"], first["knobs"]["plan"], first["knobs"]["name"]) == ("done", f"job:{R12}_v2", "")
    put(settings, director, plan_change(idea, "one", "two"))
    second = work_run(runner, director, draft=480)
    assert (second["state"], second["knobs"]["plan"], second["knobs"]["name"]) == ("done", f"job:{R12}_v3", "v2")
    prov = read_json(d / "plans" / f"{R12}_v3.json")["provenance"]
    assert prov["from"].endswith(f"/plans/{R12}_v2.json") and [c["new"] for c in prov["changes"]] == ["two"]
    code, why = refused(settings, director, plan_change("/pair", PAIR, "mismatch_1"))
    assert code == 400 and "the plan's pair is mismatch_1" in why[0]["reason"]


# ---------------------------------------------------------------- a run of the effective state


def test_a_draft_holds_both_plan_changes_and_the_state_is_empty_after_the_start(
    settings: Settings, runner: Runner, loop: Job
) -> None:
    """Acceptance: work/render on a loop job with two pending plan changes. Mutation: run_started not called, the base
    left on the old plan, or the plan saved without one of the two."""
    d, j = loop
    put(settings, loop, plan_change("/timeline/1/n", 2, 6, why="slower"), plan_change("/crf", 14, 20, why="lighter"))
    s = stage_def("loop", "render")
    rec = start(runner, d, j, s, prepare(runner, d, j, s, {"draft": 480}))
    assert wk.read_work(d) == {"base": {"plan": "job:tiny_a1_v2", "records": {}}, "pending": []}
    done = wait_record(d, rec["id"])
    assert (done["state"], done["knobs"]["plan"], done["knobs"]["draft"]) == ("done", "job:tiny_a1_v2", 480)
    assert [c["path"] for c in done["changes"]] == ["/timeline/1/n", "/crf"]
    saved = read_json(d / "plans" / "tiny_a1_v2.json")
    assert (saved["timeline"][1]["n"], saved["crf"]) == (6, 20)
    prov = saved["provenance"]
    assert (prov["author"], prov["words"], len(prov["changes"])) == ("owner", "slower; lighter", 2)
    # nothing pending: the next run reads the same plan and takes a free name
    again = work_run(runner, loop, draft=480)
    assert (again["knobs"]["plan"], again["knobs"]["name"]) == ("job:tiny_a1_v2", "tiny_a1_v2_2")
    assert [p["name"] for p in plans_of(settings, d)] == ["tiny_a1_v2"]


@pytest.mark.parametrize(
    ("writers", "author"),
    [(["director"], "director"), (["recipe"], "generator"), (["marks"], "owner"), (["director", "owner"], "owner")],
)
def test_a_saved_plans_author_follows_who_wrote_the_changes(
    settings: Settings, loop: Job, writers: list[str], author: str
) -> None:
    """Mutation: AUTHORS without `director` (the save is a 400), or every plan the owner's."""
    paths = [("/crf", 14, 12), ("/gif_long", 540, 480)]
    put(settings, loop, *(plan_change(*p, by=w) for p, w in zip(paths, writers, strict=False)))
    _, file = wk.save_effective(settings, *loop)
    assert file is not None and read_json(file)["provenance"]["author"] == author


def test_a_refused_start_takes_its_plan_back(settings: Settings, runner: Runner, loop: Job) -> None:
    """Mutation: the plan of a run nobody could start left in the job (each press would add a copy)."""
    d, _ = loop
    put(settings, loop, plan_change("/crf", 14, 12))
    for given, code in (({"name": "c1"}, 409), ({"name": "a b"}, 400)):
        with pytest.raises(StudioError) as e:
            work_run(runner, loop, **given)
        assert e.value.code == code
    assert plans_of(settings, d) == [] and len(wk.read_work(d)["pending"]) == 1
    assert work_run(runner, loop, name="c2", draft=0)["knobs"]["name"] == "c2"


def test_any_run_of_a_stage_takes_its_pending_changes(settings: Settings, runner: Runner, loop: Job) -> None:
    """The strip's run route too: its record holds the settings now. Mutation: only work/render clearing them, or a
    run of one stage clearing another's."""
    d, j = loop
    put(settings, loop, knob("fps", 25, 30), knob("min_inliers", 40, 30, "registration"), plan_change("/crf", 14, 12))
    assert run(runner, d, j, "probe", {})["state"] == "done"
    assert len(wk.read_work(d)["pending"]) == 3
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    assert run(runner, d, j, "render", {"plan": "job:mine", "draft": 480})["state"] == "done"
    work = wk.read_work(d)
    assert work["base"]["plan"] == "job:mine" and [wk.id_of(p) for p in work["pending"]] == [
        "knob:registration.min_inliers"
    ]
    assert run(runner, d, j, "registration", {})["state"] == "done"
    assert wk.read_work(d)["pending"] == []


def test_a_change_stored_while_a_run_starts_stays(settings: Settings, loop: Job) -> None:
    """The run took the list it read. Mutation: every pending change of the stage cleared, the late one lost."""
    d, j = loop
    put(settings, loop, knob("fps", 25, 30))
    taken = wk.read_work(d)["pending"]
    put(settings, loop, plan_change("/crf", 14, 12))
    wk.run_started(d, j, {"stage": "render", "knobs": {"plan": "frozen:tiny_a1"}, "changes": taken})
    assert [wk.id_of(p) for p in wk.read_work(d)["pending"]] == ["plan:/crf"]


def test_work_render_in_the_other_flows(settings: Settings, runner: Runner, pair: Job) -> None:
    """A pair has no plan: its settings alone. Mutation: a draft size handed to a stage without one is dropped without
    a word, or the page stage started past its gate."""
    put(settings, pair, knob("seconds", 1.0, 0.4), knob("preset", "morph", "wipe"))
    rec = work_run(runner, pair, draft=480)
    assert rec["state"] == "done" and (rec["knobs"]["seconds"], rec["knobs"]["preset"]) == (0.4, "wipe")
    assert work_run(runner, pair, draft=480)["knobs"]["name"] == "wipe_0p4s_2"
    assert not (pair[0] / "plans").exists()
    for stage, given, says in (
        ("relation", {"draft": 480}, "the relation has no draft size"),
        ("page", {}, "the page stage is not started here"),
        ("import", {}, "the import stage is not started here"),
        ("render", {"steps": [1]}, "for a loop with a plan only"),
        ("relation", {"steps": [1]}, "steps are rendered by the stage render"),
    ):
        with pytest.raises(StudioError, match=says):
            work_run(runner, pair, stage, **given)


def test_a_whole_plan_is_one_change(settings: Settings, runner: Runner, registered: Job) -> None:
    """The main thread's ruling 1: the director's `plan` run writes the first plan of a job that has none. Mutation: the
    empty pointer refused, or the first plan named as a copy (tiny_v2)."""
    new = {"timeline": [{"key": 0, "hold": 2}, {"to": 1, "n": 3}]}
    code, why = refused(settings, registered, plan_change("", None, {"timeline": [{"to": 1}]}, by="director"))
    assert code == 400 and len(why) == 1 and why[0]["reason"].startswith("the first step is a hold")
    w = put(settings, registered, plan_change("", None, new, by="director", proposal="p1"))
    assert (w["effective"]["plan"], w["base"]["plan"], w["pending"][0]["id"]) == (new, None, "plan:")
    put(settings, registered, plan_change("/timeline/1/n", 3, 5))
    rec = work_run(runner, registered, draft=480)
    saved = read_json(registered[0] / "plans" / "tiny.json")
    assert rec["knobs"]["plan"] == "job:tiny" and saved["timeline"][1]["n"] == 5
    assert (saved["provenance"]["from"], saved["provenance"]["author"]) == (None, "owner")
    assert refused(settings, registered, plan_change("", w["effective"]["plan"], None))[0] == 400


# ---------------------------------------------------------------- some steps alone


def test_one_leg_alone_is_a_part_and_leaves_the_state_as_it_is(settings: Settings, runner: Runner, loop: Job) -> None:
    """A hold of one frame, then the leg (e_seams.md 1.5). The whole clip does not hold the pending change yet, so it
    stays, and neither the base nor the strip's next plan becomes the cut plan. Mutation: the part made the base (the
    timeline shrinks to two steps), listed among the plans, or its record without `part`."""
    d, j = loop
    glow = {"kind": "glow", "gain": 0.2}
    put(settings, loop, plan_change("/timeline/1/n", 2, 6), plan_change("/effects", None, [glow]))
    before = wk.read_work(d)
    rec = work_run(runner, loop, steps=[1], draft=480)
    assert rec["state"] == "done" and rec["part"] == {
        "steps": [1],
        "of": "frozen:tiny_a1",
        "plan": "job:tiny_a1_s1",
        "changes": 2,
        "left_out": ["glow"],
    }
    cut = read_json(d / "drafts" / "tiny" / "tiny_a1_s1" / "plan.json")
    leg = {"to": 1, "n": 6, "method": "rife", "ease": "smooth"}
    assert cut["timeline"] == [{"key": 0, "hold": 1}, leg] and "effects" not in cut
    assert cut["title"] == "a part: step 1 of tiny_a1"
    assert wk.read_work(d) == before
    assert rec["knobs"]["plan"] == "frozen:tiny_a1" and rec["argv"][3].endswith("/plans/tiny_a1_s1.json")
    assert plans_of(settings, d) == []
    v = job_view(runner, d, j)
    assert v["work"]["base"]["plan"] == "frozen:tiny_a1" and v["work"]["pending"] == 2
    assert next(s for s in v["stages"] if s["name"] == "render")["latest_knobs"]["plan"] == "frozen:tiny_a1"


def test_the_steps_that_can_be_cut_out() -> None:
    """Mutation: a lead-in hold in front of every leg (two legs in a row would stutter), or none where the still
    changes; a rewind cut out plays nothing."""
    plan = copy.deepcopy(FROZEN_PLAN)
    leg1, hold1, leg3 = plan["timeline"][1:4]
    assert wk.cut_plan(plan, [3, 1])["timeline"] == [{"key": 0, "hold": 1}, leg1, leg3]
    assert wk.cut_plan(plan, [2, 3])["timeline"] == [hold1, leg3]
    assert wk.cut_plan(plan, [3])["timeline"] == [{"key": 1, "hold": 1}, leg3]
    assert plan == FROZEN_PLAN
    odd = [{"to": 1, "method": "rewind"}, {"to": 0, "method": "cut"}, {"to": 1}, {"to": 0, "method": "slices"}]
    plan["timeline"] += odd
    assert wk.cut_plan(plan, [7])["timeline"][1]["method"] == "slices"  # its frame count is its own schedule's
    for steps, says in (
        ([4], "step 4 is a rewind"),
        ([5], "step 5 has no frame of its own"),
        ([6], "step 6 has no frame of its own"),
        ([9], "steps lists steps of the plan by number, 0 to 7"),
        ([], "steps lists steps"),
        ([True], "steps lists steps"),
        ("1", "steps lists steps"),
    ):
        with pytest.raises(StudioError, match=says):
            wk.cut_plan(plan, steps)


# ---------------------------------------------------------------- go on from a clip


def test_going_on_from_an_older_clip_takes_its_plan_and_settings(settings: Settings, runner: Runner, loop: Job) -> None:
    """The main thread's ruling 4. Mutation: the base's record not read (the last run's settings then come back), kept
    after the next run, or pending changes dropped without the word."""
    d, j = loop
    save_plan(settings, d, j, "slow", {**FROZEN_PLAN, "crf": 30})
    assert run(runner, d, j, "render", {"plan": "job:slow", "fps": 30, "draft": 480})["state"] == "done"
    now = wk.effective(settings, d, j)
    assert (now["base"]["plan"], now["knobs"]["render"]["fps"]) == ("job:slow", 30)
    put(settings, loop, knob("fps", 30, 12))
    with pytest.raises(StudioError, match="1 pending changes: render or discard them first") as e:
        wk.base_on(settings, d, j, {"kind": "full", "name": "c1"})
    assert e.value.code == 409
    w = wk.base_on(settings, d, j, {"kind": "full", "name": "c1", "discard": True})
    first = next(r["id"] for r in records(d) if r["knobs"].get("name") == "c1")
    assert (w["base"], w["pending"]) == ({"plan": "frozen:tiny_a1", "records": {"render": first}}, [])
    assert (w["effective"]["knobs"]["render"]["fps"], w["effective"]["plan"]["crf"]) == (25, 14)
    assert work_run(runner, loop, draft=480)["knobs"]["fps"] == 25
    assert wk.read_work(d)["base"] == {"plan": "frozen:tiny_a1", "records": {}}
    with pytest.raises(StudioError, match="no full render zz"):
        wk.base_on(settings, d, j, {"kind": "full", "name": "zz"})
    made_by_hand = d / "tiny" / "byhand"
    write_json(made_by_hand / "measure.json", {"frames": 3, "md5_mp4": "x"})
    with pytest.raises(StudioError, match="byhand was not made by a run of this job"):
        wk.base_on(settings, d, j, {"kind": "full", "name": "byhand"})


# ---------------------------------------------------------------- the clip he keeps


def test_keep_grades_the_round_that_shows_the_clip_and_keeps_his_words(
    settings: Settings, runner: Runner, loop: Job
) -> None:
    """Decision 6. Mutation: his earlier words replaced by an empty text, the boxes read as "no", or the picks written
    past check_picks."""
    d, j = loop
    page = d / "index.html"
    page.write_text("<html>p</html>")
    open_round(d, page, ["c1"])
    save_grade(d, {"round": 1, "text": "c1 is close"})
    out = keep_clip(settings, d, j, {"kind": "full", "name": "c1"})
    grade = read_json(d / "rounds" / "1" / "round.json")["grade"]
    assert (out["round"], out["picks"], grade["text"]) == (1, grade["picks"], "c1 is close")
    picks = read_json(d / grade["picks"])
    assert picks["best"] == {"tiny": "c1"} and picks["page"] == f"{j['id']} round 1"
    rec = next(r["id"] for r in records(d) if r["stage"] == "render")
    props = {"not_invented": None, "one_picture": None, "transforms": None}
    assert picks["clips"] == {"c1": {"note": "", "props": props, "acceptable": True, "draft": False, "render": rec}}


def test_keep_works_without_a_page_and_leaves_an_older_round_alone(
    settings: Settings, runner: Runner, pair: Job
) -> None:
    """Every first cut is a draft without a round. Mutation: the 409 "no round yet: build the page first" back, or the
    draft written into the grade of a round that never showed it."""
    d, j = pair
    draft = work_run(runner, pair, draft=480)
    out = keep_clip(settings, d, j, {"kind": "draft", "name": "morph_1s"})
    assert out["round"] is None and out["picks"].startswith("picks/pair_picks_")
    picks = read_json(d / out["picks"])
    assert picks["best"] == {PAIR: "morph_1s"} and picks["clips"]["morph_1s"]["draft"] is True
    assert picks["clips"]["morph_1s"]["render"] == draft["id"]
    (d / "index.html").write_text("<html>p</html>")
    open_round(d, d / "index.html", ["other"])
    assert keep_clip(settings, d, j, {"kind": "draft", "name": "morph_1s"})["round"] is None
    assert read_json(d / "rounds" / "1" / "round.json")["grade"] is None
    with pytest.raises(StudioError, match="no full render morph_1s"):
        keep_clip(settings, d, j, {"kind": "full", "name": "morph_1s"})


def test_keep_names_a_director_clip_as_the_rounds_did(settings: Settings, runner: Runner, director: Job) -> None:
    """director_picks_11.json: {"mismatch_3_r11": "c1"}. Mutation: the whole folder name under the pair's."""
    work_run(runner, director, draft=480, name="slow")
    out = keep_clip(settings, *director, {"kind": "draft", "name": f"{R12}_c1-slow"})
    assert read_json(director[0] / out["picks"])["best"] == {R12: "c1-slow"}


# ---------------------------------------------------------------- the request of a second look


def test_a_request_names_a_draft_and_says_what_made_it(settings: Settings, runner: Runner, loop: Job) -> None:
    """A round of proposals then costs a draft (e_seams.md S1 and S7). Mutation: the draft a 404 again, the default
    pool with the drafts in it, or the plan's sha read from the file as it is now."""
    d, j = loop
    put(settings, loop, plan_change("/crf", 14, 12))
    rec = work_run(runner, loop, draft=480)
    q = read_json(d / "requests" / write_request(settings, d, j, "skeptic", {"candidates": ["tiny_a1_v2"]})["name"])
    (row,) = q["candidates"]
    assert (row["kind"], row["record"], row["knobs"]) == ("draft", rec["id"], rec["knobs"])
    assert row["plan"] == {"ref": "job:tiny_a1_v2", "sha256": sha256_file(d / "plans" / "tiny_a1_v2.json")}
    q = read_json(d / "requests" / write_request(settings, d, j, "skeptic", {})["name"])
    assert [(c["name"], c["kind"]) for c in q["candidates"]] == [("c1", "full")]
    # one name for two clips: the full render is meant, and `draft:` names the other one
    assert run(runner, d, j, "render", {"plan": "frozen:tiny_a1", "name": "c1", "draft": 480})["state"] == "done"
    q = read_json(d / "requests" / write_request(settings, d, j, "skeptic", {"candidates": ["c1"]})["name"])
    assert q["candidates"][0]["kind"] == "full"
    q = read_json(d / "requests" / write_request(settings, d, j, "skeptic", {"candidates": ["draft:c1"]})["name"])
    assert q["candidates"][0]["kind"] == "draft"  # refused until the verdicts told the two apart (2026-12-27)
    with pytest.raises(StudioError, match="c1 names a draft and a full render") as e:
        write_request(settings, d, j, "skeptic", {"candidates": ["draft:c1", "full:c1"]})
    assert e.value.code == 409
    by_name = write_request(settings, d, j, "skeptic", {"candidates": ["draft:tiny_a1_v2", "full:c1"]})
    q = read_json(d / "requests" / by_name["name"])
    assert [c["kind"] for c in q["candidates"]] == ["draft", "full"]


def test_a_request_about_a_part_names_the_cut_plan(settings: Settings, runner: Runner, loop: Job) -> None:
    """Mutation: the whole plan's reference beside a clip of one leg."""
    d, j = loop
    work_run(runner, loop, steps=[1], draft=480)
    q = read_json(d / "requests" / write_request(settings, d, j, "skeptic", {"candidates": ["tiny_a1_s1"]})["name"])
    assert q["candidates"][0]["plan"] == {
        "ref": "job:tiny_a1_s1",
        "sha256": sha256_file(d / "plans" / "tiny_a1_s1.json"),
    }


# ---------------------------------------------------------------- the routes


def test_every_editor_route_is_hit(client: Client, settings: Settings, fixture_pair: str) -> None:
    """One walk over the list, with each route's code and shape. Mutation: a row added to routes_edit.ROUTES without a
    line here, a refusal's reasons left out of the error's body, or the run's answer without its knobs."""
    code, made, _ = client.post("/api/jobs", {"flow": "pair", "fixture": fixture_pair})
    assert code == 201
    base = f"/api/jobs/{made['id']}"
    code, w, _ = client.get(f"{base}/work")
    assert code == 200 and set(w) == {"base", "pending", "effective", "warnings"}
    assert set(w["effective"]) == {"plan", "knobs", "set"} and w["effective"]["plan"] is None
    code, w, _ = client.post(f"{base}/work/changes", {"changes": [knob("seconds", 1.0, 0.4)], "by": "owner"})
    assert code == 200 and [p["id"] for p in w["pending"]] == ["knob:render.seconds"]
    code, no, _ = client.post(f"{base}/work/changes", {"changes": [knob("seconds", 1.0, 0.5)]})
    assert code == 409 and no["refused"][0]["present"] == 0.4 and no["error"] == "render.seconds is 0.4 now, not 1.0"
    code, go, _ = client.post(f"{base}/work/render", {"stage": "render", "draft": 480})
    assert code == 202 and set(go) == {"record", "state", "argv", "warnings", "knobs", "part"}
    assert (go["knobs"]["seconds"], go["part"]) == (0.4, None)
    wait_for(lambda: client.get(f"{base}/stages/{go['record']}")[1]["state"] == "done")
    assert client.post(f"{base}/work/render", {"draft": "big"})[0] == 400
    assert client.post(f"{base}/work/render", {"stage": "nope"})[0] == 404
    code, w, _ = client.post(f"{base}/work/base", {"kind": "draft", "name": "morph_0p4s"})
    assert code == 200 and w["base"] == {"plan": None, "records": {"render": go["record"]}}
    assert client.post(f"{base}/work/discard", {"all": True})[0] == 200
    code, kept, _ = client.post(f"{base}/keep", {"kind": "draft", "name": "morph_0p4s"})
    assert code == 200 and set(kept) == {"kind", "name", "picks", "round"}
    code, c, _ = client.post(f"{base}/chain", {"kind": "first_cut"})
    assert code == 202 and c["kind"] == "first_cut"
    view = wait_for(lambda: (v := client.get(base)[1])["chain"]["state"] != "running" and v)
    assert view["chain"]["state"] == "failed"  # the fake pair shares no geometry: no preset is made of it
    assert view["work"]["pending"] == 0
    assert client.post(f"{base}/chain/cancel")[0] == 409
    assert client.post(f"{base}/chain/resume")[0] == 409  # tests/test_paid_steps.py
    missing = sorted(r.name for r in routes_edit.ROUTES if r.name not in HITS)
    assert not missing, f"editor routes no test reaches: {missing}"
    assert len(routes_edit.ROUTES) == 9 and routes.ROUTES[-2:] == routes.FALLBACKS


def test_two_writers_never_lose_a_change(settings: Settings, loop: Job) -> None:
    """Two requests at once. Mutation: the lock around the read and the write removed loses some of the twenty."""
    import threading

    d, j = loop
    keys = [f"/timeline/{i}/{k}" for i in (0, 2) for k in ("hold",)] + [f"/{k}" for k in ("crf", "gif_long", "title")]
    now = wk.effective(settings, d, j)["plan"]
    to = {"hold": 9, "crf": 9, "gif_long": 900, "title": "t"}
    from reveal_studio.jobs.changes import tokens, value_at

    jobs = [
        threading.Thread(
            target=put, args=(settings, loop, plan_change(p, value_at(now, tokens(p))[1], to[p.rpartition("/")[2]]))
        )
        for p in keys
    ]
    for t in jobs:
        t.start()
    for t in jobs:
        t.join()
    assert sorted(p["path"] for p in wk.read_work(d)["pending"]) == sorted(keys)
    assert json.loads((d / wk.FILE).read_text())["base"]["plan"] == "frozen:tiny_a1"


def test_a_job_of_every_flow_shows_its_state(
    settings: Settings, runner: Runner, fixture_pair: str, stills: Path
) -> None:
    """Mutation: a stage without knobs, or a flow without a render of its own shape, breaking the view."""
    for flow, kwargs in (
        ("loop", {"folder": str(stills)}),
        ("pair", {"fixture": fixture_pair}),
        ("align", {"fixture": fixture_pair}),
        ("director", {"pair": fixture_pair}),
    ):
        j = create_job(settings, flow, **kwargs)  # type: ignore[arg-type]  # 2026-12-27: each flow's own fields
        d = find_job(settings, j["id"])
        v = job_view(runner, d, j)
        assert v["work"]["pending"] == 0 and v["chain"] is None, flow
        assert set(wk.work_view(settings, d, j)["effective"]["knobs"]) >= {"render"}, flow
        assert candidates(settings, d, j) == []
