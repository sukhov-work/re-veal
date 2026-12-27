"""The first cut by recipe (runner/first_cut.py), the switch of technique (jobs/siblings.py, jobs/work.py `switch`) and
the start screen's route (server/routes_start.py).

The mutations applied to a copy on 2026-12-27 are named in the report e_b2b_first_cut.md."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import siblings
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_director_job, create_job, create_pair_job, find_job, job_dirs
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.hints_start import say
from reveal_studio.registry.recipes import RECIPES
from reveal_studio.runner import first_cut, tables
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner
from reveal_studio.views.align import SUBJECT_FLOOR

from .conftest import PAIR, Client, wait_for
from .test_chain import UNFIT, cut, ended, walk
from .test_director_flow import R12, WINDOW_MARKS, paint, write_director_pair

Job = tuple[Path, Json]


@pytest.fixture
def pair(settings: Settings, fixture_pair: str) -> Job:
    """A pair job of the two photos by path: no fixture, so no catalogued plan answers for it."""
    a, b = (str(settings.fixtures / f"{fixture_pair}_{s}.jpg") for s in "SF")
    j = create_pair_job(settings, a=a, b=b, seq="two")
    return find_job(settings, j["id"]), j


def turn(settings: Settings, at: Job, flow: str, recipe: str | None = None, **body: Any) -> Json:
    change = {"target": "technique", "to": {"flow": flow, "recipe": recipe}}
    got: Json = wk.add_changes(settings, *at, {"changes": [change], **body}, coerce)["technique"]
    return got


def mark(d: Path, job: Json, mid: str, i: int, colour: str, **more: Any) -> Json:
    """A row of marks.json as jobs/marks.py writes it, with a mask file of its own."""
    (d / "marks").mkdir(exist_ok=True)
    mask = f"marks/{mid}_r1.png"
    (d / mask).write_bytes(f"mask {mid}".encode())
    (d / mask).with_suffix(".json").write_text("{}")
    image = {"sha256": job["inputs"][i]["sha256"], "w": 64, "h": 48}
    row: Json = {"id": mid, "on": {"kind": "photo", "index": i}, "colour": colour, "label": mid, "mask": mask}
    return {**row, "meaning": "becomes", "partner": None, "bbox": [1, 1, 9, 9], "image": image, "rev": 1, **more}


def write_marks(d: Path, *rows: Json) -> None:
    write_json(d / "marks/marks.json", {"version": 1, "next": 9, "marks": list(rows)})


# ---------------------------------------------------------------- the switch of technique


def test_a_switch_opens_a_sibling_of_the_same_photos(settings: Settings, pair: Job) -> None:
    """Acceptance. Mutations: the sibling made from other photos or under another name (the rail then draws two
    scenes), the switch kept as a pending change, or a second press making a second job."""
    d, j = pair
    for flow in ("director", "align"):
        got = turn(settings, pair, flow)
        assert (got["flow"], got["opened"], got["stored"]) == (flow, True, 0)
        sd = find_job(settings, got["job"])
        made = read_json(sd / "job.json")
        assert (made["flow"], made["seq"], made["sibling_of"]) == (flow, j["seq"], j["id"])
        assert [i["sha256"] for i in made["inputs"]] == [i["sha256"] for i in j["inputs"]]
        n = len(job_dirs(settings))
        again = turn(settings, pair, flow)
        assert (again["job"], again["opened"], len(job_dirs(settings))) == (got["job"], False, n)
    assert wk.read_work(d)["pending"] == [] and not (d / "choice.json").exists()


def test_a_recipe_stands_only_over_a_clip_made_by_it(settings: Settings, runner: Runner, root: Path) -> None:
    """The advisor's find of 2026-12-27: the catalogued plan rendered without the recipe's values under "You accepted
    this twice", and it would have stood under a light's name too. Mutations: the start values left out for a director
    job, the name kept over a plan of another kind, or a plan of another kind changed by them."""
    write_director_pair(root)
    j = create_pair_job(settings, fixture=PAIR)
    at = find_job(settings, j["id"]), j
    got = turn(settings, at, "director", "light_onto_light")
    sd = find_job(settings, got["job"])
    sibling = read_json(sd / "job.json")
    assert (got["stored"], got["missing"], got["note"]) == (0, ["marks"], say("cut.other_plan"))
    assert wk.read_work(sd)["pending"] == [] and siblings.answer_of(sd) is None
    cut(runner, (sd, sibling))
    c = ended(sd)
    view = first_cut.choice_view(sd, sibling)
    assert c["state"] == "done" and view["now"] is None and R12 in view["note"]
    got = turn(settings, at, "director", "through_the_window")
    assert (got["job"], got["opened"], got["note"]) == (sibling["id"], False, None) and got["stored"] > 0
    cut(runner, (sd, sibling))
    assert ended(sd)["state"] == "done"
    table = drafts(sd)[-1]["knobs"]["set"]
    assert table["front_margin"] == 0.3 and wk.read_work(sd)["pending"] == []
    assert first_cut.choice_view(sd, sibling)["now"]["recipe"] == "through_the_window"
    with pytest.raises(StudioError, match="makes another kind of clip") as e:
        turn(settings, (sd, sibling), "director", "light_onto_light")
    assert e.value.code == 409


def beats(container: Json | None, *kinds: str) -> Json:
    """The effective state of a director job whose plan has these beats in this container."""
    rows = [{"name": f"b{i}", "by": k, "window": [0.1, 0.9], "params": {}} for i, k in enumerate(kinds)]
    return {"plan": {"concepts": [{"id": "c1", "container": container, "transforms": rows}]}, "knobs": {}, "set": {}}


@pytest.mark.parametrize(
    ("recipe", "state", "says"),
    [
        ("through_the_window", beats({"kind": "quad"}, "keyframe_chain"), "takes"),
        ("through_the_window", beats({"kind": "rect"}, "colour", "morph_to"), "other"),  # as mismatch_6: no chain
        ("subject_becomes_subject", beats({"kind": "quad"}, "keyframe_chain"), "other"),  # a chain, but a pane's
        ("subject_becomes_subject", beats(None, "colour", "keyframe_chain"), "takes"),  # as mismatch_2
        ("light_onto_light", beats({"kind": "disc"}, "colour", "morph_to", "recede"), "takes"),  # as mismatch_4
        ("light_onto_light", {"plan": None}, "none"),
        ("light_onto_light", {"plan": {"rule": {"recipe": "light_onto_light"}}}, "held"),
        ("light_onto_light", {"plan": {"rule": {"recipe": "through_the_window"}}}, "other"),
    ],
)
def test_what_a_plan_is_to_a_recipe(recipe: str, state: Json, says: str) -> None:
    """The shapes of the newest catalogued plans. Mutations: the container alone asked, or the beats alone."""
    assert siblings.plan_for(recipe, state) == says


def test_the_marks_name_the_recipe_of_the_plan_they_make(
    settings: Settings, runner: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """He pressed one light onto another and painted a window: the plan is a window's. Mutation: the press named over
    the recipe his marks decided."""
    monkeypatch.setenv("FAKE_REFUSE", "align")
    sha = [i["sha256"] for i in pair[1]["inputs"]]
    rows = [{**m, "image": {"sha256": sha["AB".index(m["side"])], "w": 64, "h": 48}} for m in WINDOW_MARKS]
    paint(pair[0], *({**m, "mask": f"marks/{m['id']}_r1.png"} for m in rows))
    for m in rows:
        (pair[0] / f"marks/{m['id']}_r1.png").write_bytes(b"a mask")
    got = turn(settings, pair, "director", "light_onto_light")
    sd = find_job(settings, got["job"])
    at = sd, read_json(sd / "job.json")
    cut(runner, at)
    assert ended(sd)["state"] == "done"
    assert first_cut.choice_view(*at)["now"]["recipe"] == "through_the_window"
    with pytest.raises(StudioError, match="holds the values of this recipe already"):
        turn(settings, at, "director", "through_the_window")


def test_a_run_that_fails_is_no_question(
    settings: Settings, runner: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The bar asks for a word where `ways` names one. Mutation: ways on a chain whose render crashed."""
    related(settings)
    text = settings.transitions.read_text()
    settings.transitions.write_text(
        text.replace("    t0 = time.time()\n", "    t0 = time.time()\n    1 / (a.max_long != 480)\n", 1)
    )
    cut(runner, pair)
    c = ended(pair[0])
    assert (c["state"], c["ways"]) == ("failed", []) and c["stopped"].startswith("the step render failed")


def test_the_reason_goes_with_the_press(settings: Settings, runner: Runner, pair: Job, monkeypatch: Any) -> None:
    """The drive of 2026-12-27: the directed clip's bar said that nobody had read the relation, which the job of the
    press had. Mutation: the reason computed in the new job."""
    monkeypatch.setenv("FAKE_REFUSE", "align")
    cut(runner, pair)
    ended(pair[0])
    write_marks(pair[0], *(mark(*pair, f"m{i + 1}", i, "red") for i in (0, 1)))
    got = turn(settings, pair, "director", "through_the_window")
    sd = find_job(settings, got["job"])
    now = first_cut.choice_view(sd, read_json(sd / "job.json"))["now"]
    assert (now["recipe"], now["here"]) == ("through_the_window", True)
    assert now["why"].startswith("0 matched points, and 30 over one plane are needed")


def test_a_catalogued_pair_keeps_its_plans_in_the_sibling(settings: Settings, root: Path) -> None:
    """Mutations: every director sibling made by path, which loses the pair's frozen plans and its layer tables, or a
    name of his dropped for the fixture's (the rail then draws two scenes)."""
    write_director_pair(root)
    j = create_pair_job(settings, fixture=PAIR)
    got = turn(settings, (find_job(settings, j["id"]), j), "director")
    made = read_json(find_job(settings, got["job"]) / "job.json")
    assert (made["fixture"], made["pair"]) == (PAIR, PAIR) and made["tables"]["A"]
    named = create_pair_job(settings, fixture=PAIR, seq="mine")
    got = turn(settings, (find_job(settings, named["id"]), named), "align")
    made = read_json(find_job(settings, got["job"]) / "job.json")
    assert (made["fixture"], made["seq"]) == (PAIR, "mine")


def test_a_named_recipe_of_this_flow_is_a_new_start_here(settings: Settings, pair: Job) -> None:
    """The start values wait as changes of the recipe's. Mutations: a sibling opened for the job's own flow, the
    values applied without waiting, or his press not kept for the next first cut."""
    d, _ = pair
    got = turn(settings, pair, "pair", "repaint_in_place")
    assert (got["job"], got["opened"], got["stored"]) == (pair[1]["id"], False, 2)
    rows = {(p["key"], p["to"], p["by"]) for p in wk.read_work(d)["pending"]}
    assert rows == {("preset", "luma", "recipe"), ("seconds", 3.0, "recipe")}
    assert siblings.answer_of(d) == "repaint_in_place"


def test_a_loop_started_again_by_recipe_names_its_plan_after_it(settings: Settings, runner: Runner, job: Job) -> None:
    """The drive of 2026-12-27 kept a quick gesture under the name two_poses_v2. Mutation: the next copy of the old
    plan's name taken for another recipe's plan."""
    cut(runner, job)
    ended(job[0])
    assert turn(settings, job, "loop", "quick_gesture")["stored"] == 1
    cut(runner, job)
    c = ended(job[0])
    assert c["state"] == "done" and drafts(job[0])[-1]["knobs"]["plan"] == "job:quick_gesture"
    assert [s.get("hold") or s["n"] for s in read_json(job[0] / "plans/quick_gesture.json")["timeline"]] == [
        14,
        3,
        14,
        3,
    ]


def test_a_switch_that_cannot_be_made_is_refused_and_stores_nothing(
    settings: Settings, pair: Job, stills: Path
) -> None:
    """Mutations: a recipe of another flow taken, a switch taken together with other changes, or the check left out of
    `refusals`, which the director's proposals ask."""
    for to, says in (
        ({"flow": "film"}, "a technique's flow is one of"),
        ({"flow": "pair", "recipe": "polish"}, "no recipe is named 'polish'"),
        ({"flow": "pair", "recipe": "two_poses"}, "two_poses is a recipe of the loop flow"),
        ({"flow": "pair"}, "name the recipe to start again from"),
        ({"flow": "loop"}, "a loop starts from a folder of photos"),
        ({"flow": "align", "recipe": 3}, "a change of technique says"),
    ):
        body = {"changes": [{"target": "technique", "to": to}]}
        assert says in wk.refusals(settings, *pair, body, coerce)[0]["reason"]
        with pytest.raises(StudioError) as e:
            wk.add_changes(settings, *pair, body, coerce)
        assert says in str(e.value) and e.value.extra["refused"]
    seconds = {"target": "knob", "stage": "render", "key": "seconds", "from": 1.0, "to": 2.0}
    with pytest.raises(StudioError, match="stands alone"):
        wk.add_changes(
            settings, *pair, {"changes": [seconds, {"target": "technique", "to": {"flow": "align"}}]}, coerce
        )
    three = create_job(settings, "loop", folder=str(stills), seq="tiny")
    three["inputs"] = [*three["inputs"], three["inputs"][0]]
    with pytest.raises(StudioError, match="holds 3 photos"):
        turn(settings, (find_job(settings, three["id"]), three), "pair")
    assert len(job_dirs(settings)) == 2 and not (pair[0] / "work.json").exists()


def test_a_loop_of_two_stills_can_become_a_transition(settings: Settings, job: Job) -> None:
    """The way on from a still that no fit held. Mutation: the inputs of a loop, which carry no role, not taken."""
    got = turn(settings, job, "pair")
    made = read_json(find_job(settings, got["job"]) / "job.json")
    assert [i["role"] for i in made["inputs"]] == ["A", "B"]
    assert [i["sha256"] for i in made["inputs"]] == [i["sha256"] for i in job[1]["inputs"]]


def test_the_marks_go_along_when_the_photo_is_the_same(settings: Settings, pair: Job) -> None:
    """Asked by builder B3b. Mutations: the sha256 not compared (a mark lands on another photo), the masks left behind,
    a mark on a clip's frame taken, or a mark left out without its sentence."""
    d, j = pair
    other = {"sha256": "0" * 64, "w": 64, "h": 48}
    frame = {"kind": "draft", "name": "m", "frame": 3}
    rows = [mark(d, j, "m1", 0, "red"), mark(d, j, "m2", 1, "red"), mark(d, j, "m3", 0, "blue", image=other)]
    write_marks(d, *rows, mark(d, j, "m4", 0, "green", on=frame))
    got = turn(settings, pair, "director")["marks"]
    sd = job_dirs(settings)[-1]
    held = read_json(sd / "marks/marks.json")
    assert (got["copied"], got["kept"], held["next"]) == (2, False, 9)
    assert [(m["id"], m["partner"]) for m in held["marks"]] == [("m1", "m2"), ("m2", "m1")]
    assert (sd / "marks/m1_r1.png").read_bytes() == b"mask m1" and (sd / "marks/m2_r1.json").is_file()
    assert not (sd / "marks/m3_r1.png").exists()
    assert [s.split(" ", 3)[2] for s in got["left"]] == ["m3", "m4"]
    assert "another photo" in got["left"][0] and "a frame of a clip" in got["left"][1]


def test_a_loops_marks_say_which_photo_of_the_pair_they_stand_on(settings: Settings, job: Job) -> None:
    """The layer tables read a mark by its photo's role, and a loop's photo has none. Mutation: the row copied as is."""
    d, j = job
    write_marks(d, mark(d, j, "m1", 0, "red"), mark(d, j, "m2", 1, "red"))
    turn(settings, job, "pair")
    rows = read_json(job_dirs(settings)[-1] / "marks/marks.json")["marks"]
    assert [(m["on"]["role"], m["partner"]) for m in rows] == [("A", "m2"), ("B", "m1")]


def test_marks_he_edited_in_the_sibling_stay(settings: Settings, pair: Job) -> None:
    """Mutations: a second press writing over his edits there, or never bringing a mark he added here since."""
    d, j = pair
    write_marks(d, mark(d, j, "m1", 0, "red"))
    turn(settings, pair, "director")
    sd = job_dirs(settings)[-1]
    write_marks(d, mark(d, j, "m1", 0, "red"), mark(d, j, "m2", 1, "red"))
    assert turn(settings, pair, "director")["marks"] == {"copied": 2, "left": [], "kept": False}
    held = read_json(sd / "marks/marks.json")
    held["marks"][0]["label"] = "his word"
    write_json(sd / "marks/marks.json", held)
    assert turn(settings, pair, "director")["marks"] == {"copied": 0, "left": [], "kept": True}
    assert read_json(sd / "marks/marks.json")["marks"][0]["label"] == "his word"


def test_the_route_answers_with_the_job_to_open(client: Client, fixture_pair: str) -> None:
    """Mutation: the answer without `technique`: the page and the proposals then cannot open the sibling."""
    code, made, _ = client.post("/api/jobs", {"flow": "pair", "fixture": fixture_pair})
    assert code == 201
    change = {"target": "technique", "to": {"flow": "align", "recipe": "aligned_wipe"}, "by": "director"}
    code, got, _ = client.post(f"/api/jobs/{made['id']}/work/changes", {"changes": [change]})
    said = got["technique"]
    assert code == 200 and got["pending"] == [] and said["opened"] and said["missing"] == ["an outline"]
    code, work, _ = client.get(f"/api/jobs/{said['job']}/work")
    assert {(p["stage"], p["key"], p["to"]) for p in work["pending"]} == {
        ("align", "mode", "surface"),
        ("finish", "field", 200.0),
    }


# ---------------------------------------------------------------- the chains, flow by flow


def related(settings: Settings, certainty: float = 0.93) -> None:
    """The tmp root's transitions.py reads every pair as one scene. The studio's own --class would mark the report as
    forced, and a forced class says nothing about the photos (registry/signals.py)."""
    text = settings.transitions.read_text()
    assert text.count('cls = a.force_class or "B"') == 1 and '"mean_certainty": 0.93 if' in text
    text = text.replace('cls = a.force_class or "B"', 'cls = a.force_class or "A"')
    settings.transitions.write_text(text.replace('"mean_certainty": 0.93 if', f'"mean_certainty": {certainty} if'))


def drafts(d: Path) -> list[Json]:
    return [r for r in records(d) if r["stage"] == "render"]


def test_a_pair_goes_from_a_new_job_to_a_draft(settings: Settings, runner: Runner, pair: Job) -> None:
    """Acceptance: no press between. Mutations: the recipe's start values left out (a 1 s morph), the relation read at a
    size its class cannot be trusted at, or the note without its numbers."""
    related(settings)
    d, j = pair
    cut(runner, pair)
    c = ended(d)
    assert (c["state"], walk(c)) == ("done", [("verdict", "done"), ("relation", "done"), ("render", "done")]), c
    knobs = drafts(d)[0]["knobs"]
    assert (knobs["preset"], knobs["seconds"], knobs["draft"]) == ("morph", 2.0, 480)
    assert c["steps"][2]["note"] == "Flow morph: 120 matched points over one plane, certainty 0.93: the same spot."
    view = first_cut.choice_view(d, j)
    assert (view["now"]["recipe"], view["now"]["here"]) == ("flow_morph", True)
    assert view["now"]["says"] == HINTS["recipe.flow_morph"]["what"]
    assert [(x["recipe"], x["here"]) for x in view["chips"]] == [("repaint_in_place", True)] and view["chips"][0][
        "asks"
    ]


def test_two_unrelated_photos_get_no_preset_as_a_result(
    settings: Settings, runner: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What test_chain.py pinned before: the chain of a class B pair ended `done` with a preset. It never does. Reveal's
    refusal is an answer on the way. Mutations: the draft made anyway, the refusal read as a failure, the two ways on
    dropped, or a 40-word sentence that names neither."""
    monkeypatch.setenv("FAKE_REFUSE", "align")
    d, j = pair
    cut(runner, pair)
    c = ended(d)
    assert (c["state"], c["ways"]) == ("failed", ["marks", "director"])
    assert walk(c) == [("verdict", "done"), ("relation", "done"), ("render", "skipped")]
    assert c["steps"][0]["note"] == say("cut.verdict_refused") and drafts(d) == []
    assert c["stopped"].startswith(
        "The two photos share no geometry: 0 matched points, and 30 over one plane are needed."
    )
    assert "Mark what becomes what, or let the director plan the clip." in c["stopped"]
    view = first_cut.choice_view(d, j)
    assert view["now"] is None and "through_the_window" in [x["recipe"] for x in view["chips"]]
    cut(runner, pair)  # both reads are kept, so a second press costs no run
    assert walk(ended(d)) == [("verdict", "skipped"), ("relation", "skipped"), ("render", "skipped")]


def test_a_relation_read_at_480_px_is_read_again(settings: Settings, runner: Runner, pair: Job) -> None:
    """A job of before 2026-12-27. Mutation: any relation on disk taken for a read (`_has` in place of `_related`)."""
    related(settings)
    d, _ = pair
    cut(runner, pair)
    ended(d)
    report = read_json(d / "relation/report.json")
    write_json(d / "relation/report.json", {**report, "spec": {**report["spec"], "max_long_edge": 480}})
    cut(runner, pair)
    assert walk(ended(d))[:2] == [("verdict", "skipped"), ("relation", "done")]


def test_what_waits_wins_over_the_recipe(settings: Settings, runner: Runner, pair: Job) -> None:
    """Mutation: the recipe's start value written over a change he made."""
    related(settings)
    change = {"target": "knob", "stage": "render", "key": "seconds", "from": 1.0, "to": 0.5}
    wk.add_changes(settings, *pair, {"changes": [change]}, coerce)
    cut(runner, pair)
    assert ended(pair[0])["state"] == "done"
    rec = drafts(pair[0])[0]
    assert rec["knobs"]["seconds"] == 0.5 and [c["to"] for c in rec["changes"]] == [0.5]


def test_the_technique_he_pressed_is_the_one_the_next_cut_takes(settings: Settings, runner: Runner, pair: Job) -> None:
    """Mutations: his press not read as the answer to the recipe's question, or a recipe that needs marks rendered
    without them (a morph of two unrelated photos)."""
    related(settings)
    turn(settings, pair, "pair", "repaint_in_place")
    cut(runner, pair)
    ended(pair[0])
    assert drafts(pair[0])[0]["knobs"]["preset"] == "luma"
    assert first_cut.choice_view(*pair)["now"]["recipe"] == "repaint_in_place"
    turn(settings, pair, "pair", "hand_anchored")
    cut(runner, pair)
    c = ended(pair[0])
    assert c["state"] == "failed" and say("cut.needs_marks") in c["stopped"] and "marks" in c["ways"]
    assert len(drafts(pair[0])) == 1


def test_a_before_and_after_tries_the_loose_match_after_a_refusal(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutations: the chain ended by the strict refusal, the loose match run beside a strict one that holds, or the clip
    made from the match that was refused."""
    monkeypatch.setenv("FAKE_FEW", "reshot")
    j = create_job(settings, "align", fixture=fixture_pair)
    at = find_job(settings, j["id"]), j
    cut(runner, at)
    c = ended(at[0])
    assert (c["state"], walk(c)) == ("done", [("align", "done"), ("align", "done"), ("render", "done")]), c["stopped"]
    assert [r["state"] for r in records(at[0])] == ["refused", "done", "done"]
    assert drafts(at[0])[0]["knobs"]["mode"] == "loose" and c["steps"][2]["note"].startswith("The loose match rests on")
    assert first_cut.choice_view(*at) == {"now": None, "note": c["steps"][2]["note"], "chips": []}
    monkeypatch.setenv("FAKE_FEW", "reshot,loose")
    other = create_job(settings, "align", fixture=fixture_pair, seq="other")
    cut(runner, (find_job(settings, other["id"]), other))
    c = ended(find_job(settings, other["id"]))
    assert (c["state"], c["stopped"], c["ways"]) == ("failed", say("cut.no_alignment"), ["transition", "outline"])


def test_a_fit_below_its_bar_is_not_called_one_that_holds(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """wall_1 on 2026-12-27: "the strict match holds" stood over a fit that failed its bar. Mutation: the weak state not
    read, in either sentence."""
    monkeypatch.setenv("FAKE_BELOW", "reshot")
    j = create_job(settings, "align", fixture=fixture_pair)
    at = find_job(settings, j["id"]), j
    cut(runner, at)
    c = ended(at[0])
    assert c["state"] == "done" and c["steps"][1]["note"] == say("cut.strict_weak")
    assert "below its bar" in c["steps"][2]["note"] and "holds" not in c["steps"][2]["note"]


def test_an_outline_calls_for_the_surface_fit(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Mutations: the strict match run on a subject somebody outlined, or the surface fit asked for without an outline
    started all the same."""
    j = create_job(settings, "align", fixture=fixture_pair)
    at = find_job(settings, j["id"]), j
    mode = {"target": "knob", "stage": "align", "key": "mode", "from": "reshot", "to": "surface"}
    wk.add_changes(settings, *at, {"changes": [mode]}, coerce)
    cut(runner, at)
    c = ended(at[0])
    assert (c["stopped"], c["ways"], records(at[0])) == (say("cut.needs_outline"), ["outline"], [])
    wk.discard(settings, *at, {"all": True})
    image = {"sha256": j["inputs"][0]["sha256"], "w": 64, "h": 48}
    outline = {"id": "subject_1", "still": "A", "kind": "polygon", "role": "subject", "image": image, "label": ""}
    write_json(
        at[0] / "annotations.json", [{**outline, "pts": [[5, 5], [60, 5], [60, 40]], "at": "2026-12-27T16:00:00"}]
    )
    cut(runner, at)
    c = ended(at[0])
    assert c["state"] == "done", c["stopped"]
    assert [r["knobs"]["mode"] for r in records(at[0])] == ["surface", "surface"]
    assert first_cut.choice_view(*at)["now"]["recipe"] == "aligned_wipe"
    assert first_cut.ON_SUBJECT == SUBJECT_FLOOR


def test_a_fit_that_misses_the_outlined_subject_makes_no_clip(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The surface refused and the loose match held on points elsewhere. Mutation: the wipe made from them all the
    same."""
    monkeypatch.setenv("FAKE_SURFACE", "faint")
    j = create_job(settings, "align", fixture=fixture_pair)
    at = find_job(settings, j["id"]), j
    image = {"sha256": j["inputs"][0]["sha256"], "w": 64, "h": 48}
    outline = {"id": "subject_1", "still": "A", "kind": "polygon", "role": "subject", "image": image, "label": ""}
    corner = [[0, 0], [0.2, 0], [0.2, 0.2]]
    write_json(at[0] / "annotations.json", [{**outline, "pts": corner, "at": "2026-12-27T16:00:00"}])
    cut(runner, at)
    c = ended(at[0])
    assert [(r["knobs"]["mode"], r["state"]) for r in records(at[0])] == [("surface", "refused"), ("loose", "done")]
    assert (c["stopped"], c["ways"], drafts(at[0])) == (say("cut.points_miss"), ["outline"], [])


def test_a_directed_clip_of_any_two_photos_waits_for_marks(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """Mutations: a chain that dies on "no plan yet" without a way on, or a plan by rule that no run takes."""
    a, b = (str(settings.fixtures / f"{fixture_pair}_{s}.jpg") for s in "SF")
    j = create_director_job(settings, a=a, b=b, seq="two")
    at = find_job(settings, j["id"]), j
    cut(runner, at)
    c = ended(at[0])
    assert (c["stopped"], c["ways"]) == (say("cut.no_marks"), ["marks", "director"])
    sha = [i["sha256"] for i in j["inputs"]]
    paint(at[0], *({**m, "image": {"sha256": sha["AB".index(m["side"])], "w": 64, "h": 48}} for m in WINDOW_MARKS))
    cut(runner, at)
    c = ended(at[0])
    assert (c["state"], walk(c)) == ("done", [("plan", "done"), ("resolve", "done"), ("render", "done")]), c["stopped"]
    assert drafts(at[0])[0]["knobs"]["plan"] == "job:through_the_window"


def test_a_lost_still_of_two_offers_a_transition(settings: Settings, runner: Runner, job: Job) -> None:
    """Mutation: the way on dropped, which leaves him with settings alone, or offered for three stills."""
    text = settings.loop_seq.read_text()
    bad = text.replace(UNFIT, '"method": "identity",').replace(
        '"trusted": True,\n        }', '"trusted": False,\n        }'
    )
    settings.loop_seq.write_text(bad)
    cut(runner, job)
    c = ended(job[0])
    assert (c["state"], c["ways"]) == ("failed", ["transition"])
    assert turn(settings, job, "pair")["opened"]


def test_every_recipe_says_how_he_graded_it() -> None:
    """Mutation: a recipe without its row, or a sentence that calls a clip accepted that he only liked or picked."""
    for r in RECIPES:
        row = HINTS[f"recipe.{r['id']}"]
        assert row["source"].startswith(r["source"].split(".md")[0]) and row["source"].endswith(
            f"row {r['source'][-1]}"
        )
        assert row["what"].startswith("You accepted this") == (r["status"] == "ACCEPTED"), r["id"]


def test_the_first_cut_over_http(client: Client, settings: Settings, fixture_pair: str) -> None:
    """The start screen's three calls. Mutation: the choice's route left out."""
    related(settings)
    code, made, _ = client.post("/api/jobs", {"flow": "pair", "fixture": fixture_pair})
    base = f"/api/jobs/{made['id']}"
    assert code == 201 and client.get(f"{base}/choice")[1] == {"now": None, "note": None, "chips": []}
    assert client.post(f"{base}/chain", {"kind": "first_cut"})[0] == 202
    wait_for(lambda: client.get(base)[1]["chain"]["state"] == "done")
    assert client.get(f"{base}/choice")[1]["now"]["title"] == "Flow morph"


# ------------------------------------------------------------------ a second job only with a plan (2026-12-27)


def test_a_recipe_without_marks_opens_no_empty_job(settings: Settings, runner: Runner, pair: Job) -> None:
    """The critique's finding 4: a press on "One light becomes the other" opened a second job that asked him the same
    again. His press is kept here with its question, and the marks he then paints lead on. Mutation: the sibling opened
    whatever the marks say, or the press forgotten."""
    cut(runner, pair)
    ended(pair[0])
    n = len(job_dirs(settings))
    got = turn(settings, pair, "director", "light_onto_light")
    assert (got["job"], got["opened"], got["missing"]) == (pair[1]["id"], False, ["marks"]) and got["note"]
    assert len(job_dirs(settings)) == n
    now = first_cut.choice_view(*pair)["now"]
    assert (now["recipe"], now["here"], now["missing"]) == ("light_onto_light", False, ["marks"])
    assert now["asks"].endswith("?") and all(any(ch.isdigit() for ch in c) for c in now["measured"])
    write_marks(pair[0], *(mark(*pair, f"m{i + 1}", i, "red") for i in (0, 1)))
    now = first_cut.choice_view(*pair)["now"]
    assert (now["missing"], now["asks"]) == ([], None)  # his marks answered the question
    direct = turn(settings, pair, "director", by="marks")  # "make a directed clip from these marks" names no recipe
    assert direct["opened"] and siblings.answer_of(find_job(settings, direct["job"])) == "light_onto_light"
    assert turn(settings, pair, "director", "light_onto_light")["job"] == direct["job"]


def test_marks_that_decide_no_plan_leave_no_job(
    client: Client, settings: Settings, runner: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Row 17 of the follow-ups: two painted men gave no plan and an empty director job in the list. Mutation: the job
    left there, one of an earlier press taken away, or the job for the director's own plan refused."""
    d, j = pair
    write_marks(d, *(mark(d, j, f"m{i + 1}", i, "red") for i in (0, 1)))
    said: Json = {"plan": None, "why": "neither is a window"}
    monkeypatch.setattr(tables, "ensure_tables", lambda *_: SimpleNamespace(doc={}))
    monkeypatch.setattr(tables, "decide", lambda *_: said)
    body = {"changes": [{"target": "technique", "to": {"flow": "director"}}], "by": "marks"}
    n, url = len(job_dirs(settings)), f"/api/jobs/{j['id']}/work/changes"
    code, got, _ = client.post(url, body)
    assert (code, got["undecided"], len(job_dirs(settings))) == (409, True, n), got
    assert got["error"] == "your marks do not decide a plan alone: neither is a window"
    said["plan"] = {"a": "plan"}
    code, got, _ = client.post(url, body)
    assert code == 200 and got["technique"]["opened"] and len(job_dirs(settings)) == n + 1
    said["plan"] = None
    assert client.post(url, body)[0] == 200 and len(job_dirs(settings)) == n + 1  # it is there from before
    alone = create_pair_job(settings, a=j["inputs"][0]["path"], b=j["inputs"][1]["path"], seq="alone")
    code, got, _ = client.post(f"/api/jobs/{alone['id']}/work/changes", {**body, "by": "owner"})
    assert code == 200 and got["technique"]["opened"]  # "let the director plan it": Claude writes into that job


def test_a_discarded_recipe_is_named_no_more(settings: Settings, runner: Runner, pair: Job) -> None:
    """The drive's F11. Mutation: the answer left in choice.json when its start values are taken back."""
    related(settings)
    cut(runner, pair)
    ended(pair[0])
    made = first_cut.choice_view(*pair)["now"]["recipe"]
    turn(settings, pair, "pair", "repaint_in_place")
    assert first_cut.choice_view(*pair)["now"]["recipe"] == "repaint_in_place" != made
    ids = [p["id"] for p in wk.work_view(settings, *pair)["pending"]]
    wk.discard(settings, *pair, {"keys": ids[:1]})
    assert first_cut.choice_view(*pair)["now"]["recipe"] == "repaint_in_place"
    wk.discard(settings, *pair, {"all": True})
    assert first_cut.choice_view(*pair)["now"]["recipe"] == made


def test_a_reason_written_before_loses_what_nobody_measured(settings: Settings, runner: Runner, pair: Job) -> None:
    """A job of this afternoon holds the old sentence in choice.json. Mutation: the kept row shown as it is."""
    cut(runner, pair)
    ended(pair[0])
    old: Json = {"recipe": "light_onto_light", "title": "x", "flow": "director", "status": "ACCEPTED", "level": "named"}
    old |= {"why": "0 matched points; both photos show a light of like size", "caution": None, "asks": None}
    write_json(pair[0] / "choice.json", {"answer": "light_onto_light", "fit": {**old, "missing": []}, "at": "2099"})
    now = first_cut.choice_view(*pair)["now"]
    assert "like size" not in now["why"] and now["asks"] and now["measured"]
