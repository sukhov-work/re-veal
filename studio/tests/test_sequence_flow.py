"""The sequence flow on the server (2026-12-27): the plan and its check, what the files hold, where each joint stands,
the chain that makes the transitions in jobs of their own, and what it does when a server stops or he presses stop.

The scripts are the fakes of tests/fakes/; integration/test_sequence_script.py joins with the real ones. The mutations
named here were applied one at a time to a copy (report e_b5b_sequence_flow.md)."""

from __future__ import annotations

import shutil
import threading
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import sequence as sq
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.grades import keep_clip
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_job, find_job, job_dirs
from reveal_studio.registry import pair as pair_registry
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.hints_sequence import say
from reveal_studio.registry.sequence import SECONDS_MAX, SECONDS_MIN, sequence_problems
from reveal_studio.runner import chain
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner
from reveal_studio.views.job import job_view, stage_views
from reveal_studio.views.sequence import add_items, sequence_op

from .conftest import FLAGS, wait_for
from .test_chain import ended, walk
from .test_first_cut import related

Job = tuple[Path, Json]


def clip(path: Path, n: int, fps: float, size: tuple[int, int] = (64, 48), base: int = 20) -> Path:
    """A clip whose frame i is a flat grey of base + 5 i, so a still says which frame it was."""
    path.parent.mkdir(parents=True, exist_ok=True)
    vw = cv2.VideoWriter(str(path), cv2.VideoWriter.fourcc(*"mp4v"), fps, size)
    for i in range(n):
        vw.write(np.full((size[1], size[0], 3), min(255, base + 5 * i), np.uint8))
    vw.release()
    return path


def photo(path: Path, level: int = 200, size: tuple[int, int] = (80, 60)) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), np.full((size[1], size[0], 3), level, np.uint8))
    return path


@pytest.fixture
def files(tmp_path: Path) -> list[Path]:
    """A clip of 20 frames at 25, a photo, a clip of 30 frames at 30."""
    d = tmp_path / "His Files"
    return [clip(d / "walk.mp4", 20, 25), photo(d / "door.jpg"), clip(d / "street.mov", 30, 30, base=60)]


@pytest.fixture
def seq(settings: Settings, files: list[Path]) -> Job:
    j = create_job(settings, "sequence", files=[str(f) for f in files], seq="trip")
    return find_job(settings, j["id"]), j


def make(runner: Runner, at: Job, kind: str = "first_cut") -> Json:
    chain.start_chain(runner, *fresh(at), {"kind": kind})
    return ended(at[0], 60)


def fresh(at: Job) -> Job:
    return at[0], read_json(at[0] / "job.json")


def render_there(runner: Runner, jid: str, knobs: Json) -> None:
    """A draft that he renders by himself in the job of a joint."""
    d = find_job(runner.settings, jid)
    rec = runner.start_stage(d, read_json(d / "job.json"), stage_def("pair", "render"), {"draft": 480, **knobs})
    wait_for(lambda: read_json(d / "stages" / rec["id"] / "stage.json")["outputs"])


def look(settings: Settings, at: Job) -> Json:
    d, j = fresh(at)
    return sq.view(settings, d, j, wk.effective(settings, d, j)["plan"])


def change(settings: Settings, at: Job, path: str, to: Any, old: Any = None) -> Json:
    row = {"target": "plan", "path": path, "from": old, "to": to}
    return wk.add_changes(settings, *fresh(at), {"changes": [row]}, coerce)


def joins(d: Path) -> list[Json]:
    """The join.json of every joined clip, the oldest first."""
    recs = [r for r in records(d) if r["stage"] == "render" and r["state"] == "done"]
    root = d.parents[4]
    return [read_json(root / r["out_final"] / "join.json") for r in recs]


# ---------------------------------------------------------------- the plan and its check


def test_a_new_sequence_links_its_files_and_changes_nothing(settings: Settings, seq: Job, files: list[Path]) -> None:
    """Mutation: a file copied, the kinds told by the order, or the first version left unsaved."""
    d, j = seq
    assert [(i["name"], i["kind"]) for i in j["inputs"]] == [
        ("walk.mp4", "clip"),
        ("door.jpg", "photo"),
        ("street.mov", "clip"),
    ]
    assert all((settings.root / i["link"]).is_symlink() for i in j["inputs"])
    assert [(settings.root / i["link"]).resolve() for i in j["inputs"]] == [f.resolve() for f in files]
    plan = wk.effective(settings, d, j)["plan"]
    assert [(i["id"], i.get("hold_s"), i.get("out")) for i in plan["items"]] == [
        ("i1", None, None),
        ("i2", 2.0, None),
        ("i3", None, None),
    ]
    assert plan["joints"] == {} and wk.read_work(d)["pending"] == []


@pytest.mark.parametrize(
    ("given", "says"),
    [
        ([], "choose the photos and clips"),
        (["/nowhere/x.mp4"], "is not a file"),
        (["AGENTS.md"], "is no photo and no clip the studio reads"),
        ([3], "is named by its path"),
    ],
)
def test_a_sequence_of_something_else_is_refused(settings: Settings, given: list[Any], says: str) -> None:
    with pytest.raises(StudioError, match=says) as e:
        create_job(settings, "sequence", files=given)
    assert e.value.code == 400 and e.value.extra["field"] == "files" and job_dirs(settings) == []


ITEM: Json = {"id": "i1", "kind": "clip", "path": "/a.mp4", "sha256": "x"}
SOUND: Json = {
    "canvas": {"like": None},
    "items": [ITEM, {"id": "i2", "kind": "photo", "path": "/b.jpg", "sha256": "y", "hold_s": 2.0}],
    "joints": {"i1-i2": 1.5, "i1-i7": 0},
}


@pytest.mark.parametrize(
    ("change", "at"),
    [
        ({"items": []}, "/items"),
        ({"items": [ITEM, ITEM]}, "/items"),
        ({"items": [{**ITEM, "in": 4, "out": 4}]}, "/items/0/out"),
        ({"items": [{**ITEM, "in": 1.5}]}, "/items/0/in"),
        ({"items": [{**ITEM, "hold_s": 2}]}, "/items/0/hold_s"),
        ({"items": [{**ITEM, "id": "../x"}]}, "/items/0/id"),
        ({"items": [{**SOUND["items"][1], "hold_s": 0}]}, "/items/0/hold_s"),
        ({"items": [{**SOUND["items"][1], "hold_s": True}]}, "/items/0/hold_s"),
        ({"joints": {"i1-i2": 0.05}}, "/joints/i1-i2"),
        ({"joints": {"i1-i2": 11}}, "/joints/i1-i2"),
        ({"joints": {"first": 1}}, "/joints/first"),
        ({"joints": []}, "/joints"),
        ({"canvas": {"like": 3}}, "/canvas"),
        ({"canvas": {"size": [64, 48]}}, "/canvas"),
        ({"speed": 2}, "/speed"),
    ],
)
def test_the_plans_check_names_the_place(change: Json, at: str) -> None:
    """Mutation: any one of the rules left out (its row then finds nothing)."""
    assert sequence_problems(SOUND) == []
    assert [p for p, _ in sequence_problems({**SOUND, **change})][:1] == [at]


def test_a_transition_may_be_as_long_as_the_pair_flow_allows() -> None:
    knob = next(k for s in pair_registry.PAIR_STAGES for k in s["knobs"] if k["key"] == "seconds")
    assert knob["range"] == [SECONDS_MIN, SECONDS_MAX]


# ---------------------------------------------------------------- one press


def test_one_press_makes_a_joined_draft(settings: Settings, runner: Runner, seq: Job) -> None:
    """Acceptance: the files are read, both joints get a job of their own with its first cut, and everything is joined
    at 480 px. Mutations: the chain that does not wait for a joint's job (the join is then refused), the stills written
    without the canvas, or a transition's own end frames joined too."""
    related(settings)
    d, _j = seq
    c = make(runner, seq)
    assert (c["state"], c["stopped"]) == ("done", None), c
    assert walk(c) == [("read", "done"), ("stills", "done"), ("joints", "done"), ("joints", "done"), ("render", "done")]
    v = look(settings, seq)
    assert (v["canvas"]["size"], v["canvas"]["fps"], v["canvas"]["of"]) == ([64, 48], 25.0, "i1")
    assert [j["state"] for j in v["joints"]] == ["draft", "draft"]
    (doc,) = joins(d)
    # 20 frames at 25, a transition of 2 s (58 inner frames at 30), a photo of 2 s, the same again, 30 frames at 30
    assert [(p["kind"], p["frames"]) for p in doc["parts"]] == [
        ("clip", 20),
        ("joint", 48),
        ("photo", 50),
        ("joint", 48),
        ("clip", 25),
    ]
    assert [i["n"] for i in v["items"]] == [20, 50, 25] and [j["n"] for j in v["joints"]] == [48, 48]
    assert c["steps"][-1]["note"] == (
        "3 photos and clips, 2 transitions; 64×48 at 25 frames a second: the size and the rate of the first clip."
    )
    # the first joint stands between the walk's last frame and the door
    child, made = (
        find_job(settings, v["joints"][0]["job"]),
        read_json(find_job(settings, v["joints"][0]["job"]) / "job.json"),
    )
    assert made["joint_of"] == {"job": d.name, "joint": "i1-i2", "key": v["joints"][0]["key"]}
    assert [i["name"] for i in made["inputs"]] == ["walk, frame 19.png", "door.png"]
    a, b = (cv2.imread(str(settings.root / i["link"])) for i in made["inputs"])
    assert a is not None and b is not None and a.shape == b.shape == (48, 64, 3)
    assert abs(float(a.mean()) - 115) < 6 and abs(float(b.mean()) - 200) < 6
    assert [r["stage"] for r in records(child)] == ["verdict", "relation", "render"]


def test_a_second_press_makes_only_the_clip_again(settings: Settings, runner: Runner, seq: Job) -> None:
    """Mutation: a step that runs although nothing moved."""
    related(settings)
    make(runner, seq)
    jobs = len(job_dirs(settings))
    c = make(runner, seq)
    assert [s for _, s in walk(c)] == ["skipped", "skipped", "skipped", "skipped", "done"]
    assert len(job_dirs(settings)) == jobs and [x["frames"] for x in joins(seq[0])] == [191, 191]


def test_a_trim_makes_a_new_transition_and_the_old_one_comes_back(settings: Settings, runner: Runner, seq: Job) -> None:
    """The conditions of 2026-12-27: a drag makes no job and no render; the next draft makes a transition of the new
    frames, from the old one's settings; the old one stands again when the trim is undone. Mutations: a job made by the
    change, the new job without the settings, or a still written over the one that a job links."""
    related(settings)
    d, _ = seq
    make(runner, seq)
    first = look(settings, seq)["joints"][0]
    cd, cj = find_job(settings, first["job"]), read_json(find_job(settings, first["job"]) / "job.json")
    rows = [
        {"target": "knob", "stage": "render", "key": k, "from": f, "to": t}
        for k, f, t in (("color", 0.7, 0.2), ("seconds", 2.0, 1.0))
    ]
    wk.add_changes(settings, cd, cj, {"changes": rows, "force": True}, coerce)
    chain.start_chain(runner, cd, cj, {"kind": "first_cut"})
    assert ended(cd)["state"] == "done"
    jobs, still = len(job_dirs(settings)), (d / first["stills"]["a"]).read_bytes()
    change(settings, seq, "/items/0/out", 10)
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["job"], j["why"]) == ("moved", None, say("joint.moved"))
    assert j["n"] == 23 and len(job_dirs(settings)) == jobs  # 28 inner frames at 30 are 23 at 25
    c = make(runner, seq)
    assert c["state"] == "done" and [s for _, s in walk(c)] == ["skipped", "done", "done", "skipped", "done"]
    j = look(settings, seq)["joints"][0]
    assert j["job"] != first["job"] and len(job_dirs(settings)) == jobs + 1
    held = records(find_job(settings, j["job"]))[-1]["knobs"]
    assert (held["color"], held["seconds"], held["draft"]) == (0.2, 1.0, 480)
    told = [s["note"] for s in chain.read_chain(find_job(settings, j["job"]))["steps"]][-1]
    assert told.startswith("Flow morph: ")  # the same technique keeps the recipe's name
    a = cv2.imread(str(d / j["stills"]["a"]))
    assert a is not None and abs(float(a.mean()) - 65) < 6  # frame 9, the last one shown
    assert (d / first["stills"]["a"]).read_bytes() == still
    parts = joins(d)[-1]["parts"]
    assert [(p["id"], p["frames"]) for p in parts][:2] == [("i1", 10), ("i1-i2", 23)] and parts[0]["out"] == 10
    change(settings, seq, "/items/0/out", None, 10)
    back = look(settings, seq)["joints"][0]
    assert (back["job"], back["state"]) == (first["job"], "draft") and len(job_dirs(settings)) == jobs + 1


def test_another_technique_goes_along_without_the_recipes_name(settings: Settings, runner: Runner, seq: Job) -> None:
    """He chose a wipe in the transition's job. Mutation: the recipe's name over a clip it did not make, or his choice
    lost with the trim."""
    related(settings)
    make(runner, seq)
    render_there(runner, look(settings, seq)["joints"][0]["job"], {"preset": "wipe", "name": "mine"})
    change(settings, seq, "/items/0/out", 10)
    make(runner, seq)
    cd = find_job(settings, look(settings, seq)["joints"][0]["job"])
    assert records(cd)[-1]["knobs"]["preset"] == "wipe"
    assert chain.read_chain(cd)["steps"][-1]["note"] == "The settings of the transition that stood here before."
    assert "made" not in (read_json(cd / "choice.json") or {})


def test_two_frames_without_shared_geometry_stay_a_plain_cut(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The brief: the joint stops with the pair flow's sentence, the join puts a plain cut there, and the next press
    does not ask the same question again. Mutation: the whole chain failed by it, or the reason dropped."""
    monkeypatch.setenv("FAKE_FEW", "reshot")
    d, _ = seq  # the fake reads every pair as class B
    c = make(runner, seq)
    assert (c["state"], [s for _, s in walk(c)]) == ("done", ["done"] * 5)
    notes = [s["note"] for s in c["steps"] if s["stage"] == "joints"]
    assert notes[0].startswith("Between walk.mp4 and door.jpg: a plain cut. The two photos share no geometry")
    v = look(settings, seq)
    assert [(j["state"], j["asks"], j["n"]) for j in v["joints"]] == [("none", True, 0)] * 2
    (doc,) = joins(d)
    assert [p["kind"] for p in doc["parts"]] == ["clip", "photo", "clip"] and len(doc["cuts"]) == 2
    n = len(records(find_job(settings, v["joints"][0]["job"])))
    c = make(runner, seq)
    assert [s for _, s in walk(c)] == ["skipped", "skipped", "skipped", "skipped", "done"]
    assert len(records(find_job(settings, v["joints"][0]["job"]))) == n
    # he makes a clip there by himself: the next draft takes it, though the chain of that job stopped
    render_there(runner, v["joints"][0]["job"], {"seconds": 1.0})
    assert job_view(runner, *fresh(seq))["sequence"]["behind"] == ["i1-i2"]
    assert make(runner, seq)["state"] == "done" and len(joins(d)[-1]["cuts"]) == 1


def test_a_file_that_cannot_be_read_stops_with_its_name(settings: Settings, runner: Runner, tmp_path: Path) -> None:
    """Mutation: the reading that fails whole, so the good file is lost with the bad one."""
    bad = tmp_path / "broken.mp4"
    bad.write_bytes(b"no clip")
    j = create_job(settings, "sequence", files=[str(photo(tmp_path / "a.jpg")), str(bad)], seq="two")
    at = find_job(settings, j["id"]), j
    c = make(runner, at)
    assert (c["state"], [s for _, s in walk(c)][:2]) == ("failed", ["done", "skipped"])
    assert c["stopped"].startswith("broken.mp4 is not a clip") and "Take it out of the sequence" in c["stopped"]
    v = look(settings, at)
    assert v["items"][0]["size"] == [80, 60] and v["items"][1]["error"]
    sequence_op(settings, *fresh(at), "remove", "i2", {})
    assert make(runner, at)["state"] == "done"


def test_what_a_clip_loses_is_said_beside_it(settings: Settings, runner: Runner, seq: Job) -> None:
    """Sound, HDR, uneven times, a damaged file, and what was never tried: a clip from a phone, a RAW photo (the brief's
    point 7 and its addition). Mutation: one of the rows left out, or a clip of the studio's own called untried."""
    d, j = seq
    link = settings.root / j["inputs"][0]["link"]
    said = {"sound": True, "even_times": False, "colour": {"transfer": "smpte2084"}, "errors": ["a broken frame"]}
    write_json(link.with_name(link.name + ".fake.json"), said)
    runner.start_stage(d, j, stage_def("sequence", "read"), {})
    items = wait_for(lambda: (v := look(settings, seq)["items"])[0]["read"] and v)
    assert items[0]["notes"] == ["note.sound", "note.untried", "note.hdr", "note.uneven", "note.damaged"]
    assert items[2]["notes"] == [] and sq._notes({"file": "raw/two/02_door.ARW", "kind": "photo"}) == ["note.raw"]


def test_photos_alone_take_the_first_ones_shape_at_thirty(settings: Settings, runner: Runner, tmp_path: Path) -> None:
    """The main thread's rule. Mutation: the rate of the canvas left empty without a clip."""
    related(settings)
    two = [photo(tmp_path / "wide.jpg", 90, (4000, 3000)), photo(tmp_path / "tall.jpg", 120, (60, 80))]
    j = create_job(settings, "sequence", files=[str(p) for p in two])
    at = find_job(settings, j["id"]), j
    assert make(runner, at)["state"] == "done"
    c = look(settings, at)["canvas"]
    assert (c["size"], c["fps"], c["why"]) == ([1920, 1440], 30.0, say("canvas.first_photo"))
    change(settings, at, "/canvas/like", "i2")
    c = look(settings, at)["canvas"]
    assert (c["size"], c["like"]) == ([60, 80], "i2") and look(settings, at)["joints"][0]["state"] == "moved"


# ---------------------------------------------------------------- what is asked of a joint


def test_a_length_is_made_once_and_the_kept_clip_stays_kept(settings: Settings, runner: Runner, seq: Job) -> None:
    """Mutations: the length asked for again by every draft, the clip he kept earlier standing in the way of the new
    length, or his own later clip in that job overruled by the sequence."""
    related(settings)
    make(runner, seq)
    j = look(settings, seq)["joints"][0]
    cd, cj = find_job(settings, j["job"]), read_json(find_job(settings, j["job"]) / "job.json")
    keep_clip(settings, cd, cj, {"kind": j["clip"]["kind"], "name": j["clip"]["name"]})
    change(settings, seq, "/joints/i1-i2", 3.0)
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["n"]) == ("length", 73)  # 88 inner frames at 30 are 73 at 25
    make(runner, seq)
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["clip"]["seconds"], j["clip"]["kept"], j["n"]) == ("draft", 3.0, True, 73)
    n = len(records(cd))
    make(runner, seq)
    assert len(records(cd)) == n and joins(seq[0])[-1]["parts"][1]["frames"] == 73


def test_his_own_later_clip_overrules_what_the_sequence_asked(settings: Settings, runner: Runner, seq: Job) -> None:
    """The length was asked for once, and he changed it since in the transition's own job. Mutation: the length read
    as a rule, so the next draft makes his clip again at the old one."""
    related(settings)
    change(settings, seq, "/joints/i1-i2", 3.0)
    make(runner, seq)
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["clip"]["seconds"]) == ("draft", 3.0)
    render_there(runner, j["job"], {"seconds": 1.0, "name": "mine"})
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["clip"]["name"], j["n"]) == ("draft", "mine", 23)
    make(runner, seq)
    assert joins(seq[0])[-1]["parts"][1]["frames"] == 23 and look(settings, seq)["joints"][0]["clip"]["name"] == "mine"


def test_a_run_he_started_there_is_waited_for(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the joint's job asked only about what the sequence started, so a second render runs beside his."""
    related(settings)
    make(runner, seq)
    jid = look(settings, seq)["joints"][0]["job"]
    cd = find_job(settings, jid)
    n = len(records(cd))
    monkeypatch.setenv("FAKE_SLOW", "pair=0.6")
    runner.start_stage(cd, read_json(cd / "job.json"), stage_def("pair", "render"), {"draft": 480, "name": "mine"})
    assert look(settings, seq)["joints"][0]["state"] == "making"
    assert make(runner, seq)["state"] == "done" and len(records(cd)) == n + 1
    assert "/mine/" in joins(seq[0])[-1]["parts"][1]["file"]


def test_a_join_alone_never_puts_a_cut_where_a_transition_is_still_to_be_made(
    settings: Settings, runner: Runner, seq: Job
) -> None:
    """The bare run route, for a page or a shell that asks for the join only. Mutation: the check left out."""
    d, _ = seq
    with pytest.raises(StudioError, match="are not read yet") as e:
        runner.start_stage(*fresh(seq), stage_def("sequence", "render"), {"plan": "job:trip", "draft": 480})
    assert e.value.code == 409
    related(settings)
    make(runner, seq)
    change(settings, seq, "/items/0/out", 10)
    save = {"canvas": {"like": None}, "joints": {}, "items": wk.effective(settings, *fresh(seq))["plan"]["items"]}
    save_plan(settings, *fresh(seq), "short", save)
    with pytest.raises(StudioError, match=r"between walk\.mp4 and door\.jpg is not made yet: Its two frames changed"):
        runner.start_stage(*fresh(seq), stage_def("sequence", "render"), {"plan": "job:short", "draft": 480})
    assert len(joins(d)) == 1


def test_a_plain_cut_he_asked_for_makes_no_job(settings: Settings, runner: Runner, seq: Job) -> None:
    """Mutation: 0 read as "no length asked"."""
    related(settings)
    change(settings, seq, "/joints/i1-i2", 0)
    c = make(runner, seq)
    assert [s["stage"] for s in c["steps"]] == ["read", "stills", "joints", "render"]
    v = look(settings, seq)
    assert [(j["state"], j["n"]) for j in v["joints"]] == [("cut", 0), ("draft", 48)] and v["joints"][0]["job"] is None
    assert [c["id"] for c in joins(seq[0])[0]["cuts"]] == ["i1-i2"]


def test_the_full_size_makes_the_transitions_in_full_first(settings: Settings, runner: Runner, seq: Job) -> None:
    """Mutations: a full join that takes the 480 px draft of a transition, or full transitions made again each time."""
    related(settings)
    d, _ = seq
    make(runner, seq)
    jid = look(settings, seq)["joints"][0]["job"]
    cd = find_job(settings, jid)
    keep_clip(settings, cd, read_json(cd / "job.json"), {"kind": "draft", "name": "morph_2s"})  # its full twin is taken
    c = make(runner, seq, "full")
    assert c["state"] == "done", c
    v = look(settings, seq)
    assert [(j["state"], j["clip"]["full"] is not None) for j in v["joints"]] == [("ready", True)] * 2
    assert v["joints"][0]["clip"]["kind"] == "draft" and v["joints"][0]["clip"]["kept"]
    assert [r["knobs"].get("draft") for r in records(cd) if r["stage"] == "render"] == [480, 0]
    assert records(cd)[-1]["knobs"]["max_long"] == 64
    rec = [r for r in records(d) if r["stage"] == "render"][-1]
    assert "--long" not in rec["argv"] and rec["knobs"]["draft"] == 0
    used = [j["path"] for j in read_json(d / "stages" / rec["id"] / "sequence.json")["joints"]]
    assert all("/drafts/" not in p for p in used)
    n = len(records(cd))
    assert make(runner, seq, "full")["state"] == "done" and len(records(cd)) == n
    with pytest.raises(StudioError, match="another job renders its clip in one run"):
        chain.start_chain(runner, cd, read_json(cd / "job.json"), {"kind": "full"})


def test_a_directed_clip_beside_the_joints_job_takes_its_place(settings: Settings, runner: Runner, seq: Job) -> None:
    """A change of technique opens another job of the same frames; its clip is the newer one. Mutation: `joint_of` left
    out of that job (the page finds no way back), or the clip read from the joint's own job alone."""
    related(settings)
    make(runner, seq)
    j = look(settings, seq)["joints"][0]
    cd, cj = find_job(settings, j["job"]), read_json(find_job(settings, j["job"]) / "job.json")
    said = wk.add_changes(settings, cd, cj, {"changes": [{"target": "technique", "to": {"flow": "director"}}]}, coerce)
    sd = find_job(settings, said["technique"]["job"])
    assert read_json(sd / "job.json")["joint_of"] == cj["joint_of"]
    assert look(settings, seq)["joints"][0]["job"] == j["job"]  # it holds no clip yet
    out = sd / "drafts" / "plan_c1"
    clip(out / "transition.mp4", 90, 30)
    write_json(out / "info.json", {"frames": 90, "fps": 30, "canvas": [64, 48]})
    keep_clip(settings, sd, read_json(sd / "job.json"), {"kind": "draft", "name": "plan_c1"})
    now = look(settings, seq)["joints"][0]
    assert (now["job"], now["clip"]["flow"], now["clip"]["kept"], now["n"]) == (sd.name, "director", True, 73)


# ---------------------------------------------------------------- the list of items


def test_items_are_added_moved_and_taken_out(settings: Settings, runner: Runner, seq: Job, tmp_path: Path) -> None:
    """Mutations: an item that takes a used id (it would take over old joints), an edit that needs two undos, a file
    that is not read, or a move that changes the item's settings."""
    related(settings)
    make(runner, seq)
    d = seq[0]
    got = add_items(runner, *fresh(seq), {"files": [str(photo(tmp_path / "cat.png", 40))], "after": "i1-i2"})
    assert [c["path"] for c in got["changes"]] == ["/items"] and got["item"] == "i4" and got["reading"]
    wait_for(lambda: read_json(d / "stages" / got["reading"] / "stage.json")["state"] == "done")
    v = look(settings, seq)
    assert [i["id"] for i in v["items"]] == ["i1", "i4", "i2", "i3"] and v["items"][1]["size"] == [80, 60]
    assert [(j["id"], j["state"]) for j in v["joints"]] == [("i1-i4", "new"), ("i4-i2", "new"), ("i2-i3", "draft")]
    sequence_op(settings, *fresh(seq), "move", "i4", {"dir": "right"})
    assert [i["id"] for i in look(settings, seq)["items"]] == ["i1", "i2", "i4", "i3"]
    assert look(settings, seq)["joints"][0]["state"] == "draft" and len(wk.read_work(d)["pending"]) == 1
    held = wk.effective(settings, *fresh(seq))["plan"]["items"]
    assert [i.get("hold_s") for i in held] == [None, 2.0, 2.0, None]  # a move changes no item
    chain_id = make(runner, seq)["id"]  # a version of the sequence holds i4 now
    assert chain_id and wk.read_work(d)["pending"] == []
    sequence_op(settings, *fresh(seq), "remove", "i4", {})
    got = add_items(runner, *fresh(seq), {"files": [str(tmp_path / "cat.png")]})
    assert got["item"] == "i5" and got["reading"] is None  # it was read already
    sequence_op(settings, *fresh(seq), "remove", "i5", {})
    wk.discard(settings, *fresh(seq), {"all": True})
    got = sequence_op(settings, *fresh(seq), "remove", "i4", {})
    assert got["item"] == "i3" and len(wk.read_work(d)["pending"]) == 1
    for op, item, args, code in (
        ("remove", "i9", {}, 404),
        ("move", "i1", {"dir": "left"}, 400),
        ("move", "i1", {"dir": "up"}, 400),
        ("split", "i1", {}, 400),
    ):
        with pytest.raises(StudioError) as e:
            sequence_op(settings, *fresh(seq), op, item, args)
        assert e.value.code == code, op


def test_a_trim_past_the_clip_is_refused(settings: Settings, runner: Runner, seq: Job) -> None:
    """Mutation: the clip's own frames left out of the check."""
    related(settings)
    make(runner, seq)
    for path, to, says in (
        ("/items/0/out", 21, "walk.mp4 holds 20 frames, so it ends at 1 to 20, not 21"),
        ("/items/0/in", 20, "walk.mp4 holds 20 frames, so it starts at 0 to 19, not 20"),
        ("/items/1/hold_s", 90, "a photo stands for 0.04 to 60 seconds, not 90"),
    ):
        with pytest.raises(StudioError, match=says) as e:
            change(settings, seq, path, to, 2.0 if "hold" in path else None)
        assert e.value.code == 400
    assert wk.read_work(seq[0])["pending"] == []


# ---------------------------------------------------------------- the server stops, or he does


def waiting(runner: Runner, at: Job, monkeypatch: pytest.MonkeyPatch, slow: str = "pair=30") -> tuple[Path, Json]:
    """The sequence's chain while it waits for the first joint's job, whose run takes long: that job's folder and the
    run's record."""
    related(runner.settings)
    monkeypatch.setenv("FAKE_SLOW", slow)
    chain.start_chain(runner, *fresh(at), {"kind": "first_cut"})
    st = wait_for(lambda: next((s for s in chain.read_chain(at[0])["steps"] if s.get("job")), None))
    cd = find_job(runner.settings, st["job"])
    rec = wait_for(lambda: next((r for r in records(cd) if r["state"] == "running" and r["stage"] == "relation"), None))
    return cd, rec


def gone(*folders: Path) -> None:
    """Every running record and chain of these jobs as a server left them that is not there any more."""
    for d in folders:
        for f in [d / "chain.json", *(d / "stages").glob("*/stage.json")]:
            x = read_json(f)
            if x and x["state"] == "running":
                write_json(f, {**x, "server_pid": 2_000_000_000, "server_started": "long ago"})


def test_a_stop_of_the_sequence_stops_the_joints_job(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Condition 2. Mutation: the joint's job left running after the sequence was stopped."""
    cd, rec = waiting(runner, seq, monkeypatch)
    c = chain.cancel_chain(runner, seq[0])
    assert (c["state"], c["stopped"]) == ("cancelled", "cancelled by you")
    assert wait_for(lambda: read_json(cd / "stages" / rec["id"] / "stage.json")["state"] == "cancelled")
    assert chain.read_chain(cd)["state"] == "cancelled"
    time.sleep(0.3)
    assert chain.read_chain(seq[0])["state"] == "cancelled" and joins(seq[0]) == []


def test_a_joint_he_stops_himself_becomes_a_plain_cut(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Condition 2: he stops the joint's own job; the sequence goes on, names the joint, and the next draft tries it
    again. Mutation: the sequence waiting for good, or the joint passed over for ever."""
    cd, _ = waiting(runner, seq, monkeypatch)
    monkeypatch.delenv("FAKE_SLOW")
    chain.cancel_chain(runner, cd)
    c = ended(seq[0], 60)
    assert c["state"] == "done" and walk(c)[2] == ("joints", "done")
    assert c["steps"][2]["note"] == "Between walk.mp4 and door.jpg: a plain cut. Cancelled by you."
    assert [x["id"] for x in joins(seq[0])[0]["cuts"]] == ["i1-i2"]
    assert make(runner, seq)["state"] == "done" and joins(seq[0])[-1]["cuts"] == []


def test_a_server_that_stops_while_the_run_goes_on(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A restart while the sequence waits: the joint's run is alive, the next server watches it, and the sequence ends
    `done`. Mutation: the sequence not told when a watched run ends."""
    cd, _ = waiting(runner, seq, monkeypatch, "pair=1.5")
    monkeypatch.delenv("FAKE_SLOW")
    gone(seq[0], cd)
    runner.procs.clear()
    monkeypatch.setattr(runner, "advance_chain", lambda d: None)  # the old server is dead: it moves nothing
    second = Runner(settings, FLAGS)
    second.reconcile_all()
    c = ended(seq[0], 60)
    assert (c["state"], c["server_pid"]) == ("done", second.me[0]) and joins(seq[0])[0]["cuts"] == []


def test_a_run_that_a_restart_lost_ends_the_sequence_with_the_joints_name(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Condition 2: the joint's process is gone with its server. The sequence ends `failed`, never `running`, and a
    press goes on from there. Mutation: the loss taken for an answer (a plain cut stands there)."""
    cd, rec = waiting(runner, seq, monkeypatch)
    monkeypatch.delenv("FAKE_SLOW")
    gone(seq[0], cd)
    monkeypatch.setattr(runner, "advance_chain", lambda d: None)
    monkeypatch.setattr(runner, "finalize", lambda *a: None)
    runner.procs[cd.name, rec["id"]].kill()
    runner.procs[cd.name, rec["id"]].wait()
    runner.procs.clear()
    second = Runner(settings, FLAGS)
    second.reconcile_all()
    c = ended(seq[0], 60)
    assert c["state"] == "failed" and c["stopped"] == (
        "The transition between walk.mp4 and door.jpg was not finished: the server restarted and the run was lost. "
        "Press again to go on from there."
    )
    assert joins(seq[0]) == [] and make(second, seq)["state"] == "done" and joins(seq[0])[0]["cuts"] == []


def test_a_job_that_ended_while_no_server_ran(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Condition 2: the joint's chain ended with the old server, and the sequence was never told. The next server's
    start moves it. Mutation: the wait answered from the step alone, without a look at the joint's job."""
    monkeypatch.setattr(runner, "_tell_sequence", lambda d: None)
    cd, _ = waiting(runner, seq, monkeypatch, "pair=0.4")
    wait_for(lambda: chain.read_chain(cd)["state"] == "done")
    assert chain.read_chain(seq[0])["state"] == "running"
    gone(seq[0])
    second = Runner(settings, FLAGS)
    second.reconcile_all()
    assert ended(seq[0], 60)["state"] == "done"


def test_a_server_that_stops_between_the_joints_start_and_its_note(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The joint's job runs and the sequence's file does not name it yet. Mutation: the second start's refusal ("a chain
    is running already") taken for the joint's answer."""
    cd, _ = waiting(runner, seq, monkeypatch, "pair=0.6")
    c = chain.read_chain(seq[0])
    for k in ("job", "run", "chain", "tried"):
        c["steps"][2].pop(k, None)
    write_json(seq[0] / "chain.json", c)
    runner.advance_chain(seq[0])
    assert ended(seq[0], 60)["state"] == "done" and joins(seq[0])[0]["cuts"] == []
    assert sum(1 for r in records(cd) if r["stage"] == "relation") == 1


def test_many_reads_at_once_start_a_joint_once(settings: Settings, runner: Runner, seq: Job) -> None:
    """The page asks each second, and each ended run tells the sequence: eight readers from the first step to the last.
    Mutation: the chain's lock left out of `advance`."""
    related(settings)
    chain.start_chain(runner, *fresh(seq), {"kind": "first_cut"})

    def read_on() -> None:
        while (chain.read_chain(seq[0]) or {}).get("state") == "running":
            chain.advance(runner, seq[0])

    ts = [threading.Thread(target=read_on) for _ in range(8)]
    for t in ts:
        t.start()
    for t in ts:
        t.join(60)
    assert ended(seq[0], 60)["state"] == "done"
    assert [r["stage"] for r in records(seq[0])] == ["read", "stills", "render"] and len(job_dirs(settings)) == 3
    for j in look(settings, seq)["joints"]:
        assert [r["stage"] for r in records(find_job(settings, j["job"]))] == ["verdict", "relation", "render"]


# ---- the same for a single run in a joint's job: another length, or the full size


def longer(runner: Runner, at: Job, monkeypatch: pytest.MonkeyPatch, slow: str = "pair=30") -> tuple[Path, str]:
    """A made sequence whose first transition is being made again at 3 s: its job's folder and the run."""
    related(runner.settings)
    make(runner, at)
    change(runner.settings, at, "/joints/i1-i2", 3.0)
    monkeypatch.setenv("FAKE_SLOW", slow)
    chain.start_chain(runner, *fresh(at), {"kind": "first_cut"})
    st = wait_for(lambda: next((s for s in chain.read_chain(at[0])["steps"] if s.get("run")), None))
    monkeypatch.delenv("FAKE_SLOW")
    return find_job(runner.settings, st["job"]), st["run"]


def said(at: Job) -> str:
    """What the last chain says about the first joint."""
    return str(next(s for s in chain.read_chain(at[0])["steps"] if s["stage"] == "joints")["note"])


@pytest.mark.parametrize("alive", [True, False], ids=["the run goes on", "the run is lost"])
def test_a_restart_while_a_length_is_made(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch, alive: bool
) -> None:
    """The sequence waits for one run and not for a chain. Lost: it ends `failed` with the joint's name, and "press
    again" is true: the next press makes that length. Mutations: a lost record read as one that is done, or the length
    noted before its run is over (the next draft then passes over it)."""
    cd, rid = longer(runner, seq, monkeypatch, "pair=1.5" if alive else "pair=30")
    gone(seq[0], cd)
    monkeypatch.setattr(runner, "advance_chain", lambda d: None)
    if not alive:
        monkeypatch.setattr(runner, "finalize", lambda *a: None)
        runner.procs[cd.name, rid].kill()
        runner.procs[cd.name, rid].wait()
    runner.procs.clear()
    second = Runner(settings, FLAGS)
    second.reconcile_all()
    c = ended(seq[0], 60)
    if not alive:
        assert c["state"] == "failed"
        assert c["stopped"].startswith("The transition between walk.mp4 and door.jpg was not finished: the server")
        assert len(joins(seq[0])) == 1 and look(settings, seq)["joints"][0]["state"] == "length"
        c = make(second, seq)
    assert c["state"] == "done" and said(seq) == "Between walk.mp4 and door.jpg: morph_3s, 3 s."
    assert joins(seq[0])[-1]["parts"][1]["frames"] == 73 and look(settings, seq)["joints"][0]["state"] == "draft"


def test_a_stop_of_the_sequence_stops_a_length_too(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the run in the joint's job left alive, or the length forgotten with it."""
    cd, rid = longer(runner, seq, monkeypatch)
    assert chain.cancel_chain(runner, seq[0])["state"] == "cancelled"
    assert read_json(cd / "stages" / rid / "stage.json")["state"] == "cancelled"
    assert look(settings, seq)["joints"][0]["state"] == "length" and len(joins(seq[0])) == 1
    assert make(runner, seq)["state"] == "done" and joins(seq[0])[-1]["parts"][1]["frames"] == 73


@pytest.mark.parametrize("fails", [True, False], ids=["it fails", "he stops it there"])
def test_a_length_that_is_not_made_says_so_and_is_tried_again(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch, fails: bool
) -> None:
    """The clip is joined with the transition as it was, and the joint says why. Mutations: the reason dropped (the note
    then names the old clip as if nothing had been asked), the join refused, or the next draft that passes over it."""
    if fails:
        related(settings)
        make(runner, seq)
        change(settings, seq, "/joints/i1-i2", 3.0)
        monkeypatch.setenv("FAKE_FAIL", "pair")
        c, why = make(runner, seq), "RuntimeError: the fake pair failed."
        monkeypatch.delenv("FAKE_FAIL")
    else:
        cd, rid = longer(runner, seq, monkeypatch)
        runner.cancel(cd, rid)
        c, why = ended(seq[0], 60), "You stopped its render."
    assert c["state"] == "done" and said(seq) == f"Between walk.mp4 and door.jpg: its transition stays as it was. {why}"
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["why"], j["clip"]["seconds"], j["n"]) == ("short", f"{say('joint.short')} {why}", 2.0, 48)
    assert joins(seq[0])[-1]["parts"][1]["frames"] == 48
    got = {t["name"]: t["detail"] for t in stage_views(runner, *fresh(seq))}
    assert got["joints"] == "2 transitions"
    make(runner, seq)
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["clip"]["seconds"], j["n"]) == ("draft", 3.0, 73)


def test_a_trim_while_a_length_is_made_leaves_the_sequence_readable(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The joint has other frames when the run ends. Mutation: the length noted under the new frames, which no job
    makes yet (the job then opens no more)."""
    longer(runner, seq, monkeypatch, "pair=0.8")
    change(settings, seq, "/items/0/out", 10)
    c = ended(seq[0], 60)
    assert c["state"] == "failed" and "the transition between walk.mp4 and door.jpg is not made yet" in c["stopped"]
    assert look(settings, seq)["joints"][0]["state"] == "moved"
    assert all(r["job"] and r["joint"] for r in read_json(seq[0] / sq.JOINTS).values())
    assert make(runner, seq)["state"] == "done"
    assert [p["frames"] for p in joins(seq[0])[-1]["parts"]][:2] == [10, 73]


def test_a_wait_that_breaks_ends_the_sequence_with_the_joints_name(
    settings: Settings, runner: Runner, seq: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the error let out of the thread that moves the chain, which stays `running` for good."""

    def broken(*_: Any) -> Any:
        raise KeyError("a defect")

    related(settings)
    monkeypatch.setitem(chain.WAITS, "joint", broken)
    c = make(runner, seq)
    assert c["state"] == "failed"
    assert c["stopped"] == "Between walk.mp4 and door.jpg: the step joints stopped: KeyError: 'a defect'"


def test_a_joints_job_whose_folder_he_deleted_is_made_anew(settings: Settings, runner: Runner, seq: Job) -> None:
    """He clears run folders. Mutation: the lost job kept for these frames, so the joint is a plain cut for good."""
    related(settings)
    make(runner, seq)
    old = look(settings, seq)["joints"][0]["job"]
    shutil.rmtree(find_job(settings, old))
    j = look(settings, seq)["joints"][0]
    assert (j["state"], j["job"], j["why"]) == ("new", None, say("joint.new"))
    assert make(runner, seq)["state"] == "done" and joins(seq[0])[-1]["cuts"] == []
    assert look(settings, seq)["joints"][0]["job"] != old


# ---------------------------------------------------------------- the views


def test_the_tiles_and_the_job_view_say_where_the_sequence_stands(settings: Settings, runner: Runner, seq: Job) -> None:
    """Mutation: a tile that reads the last record alone."""
    related(settings)

    def tiles() -> dict[str, tuple[str, str]]:
        return {t["name"]: (t["state"], t["detail"]) for t in stage_views(runner, *fresh(seq))}

    assert tiles() == {
        "import": ("done", "2 clips · 1 photo"),
        "read": ("none", "3 files to read"),
        "stills": ("none", "none yet"),
        "joints": ("none", "2 to make"),
        "render": ("none", "0 full, 0 drafts"),
    }
    make(runner, seq)
    got = tiles()
    assert got["read"] == ("done", "3 items read") and got["stills"] == ("done", "2 of 2 joints")
    assert got["joints"] == ("done", "2 transitions") and got["render"] == ("done", "0 full, 1 draft")
    v = job_view(runner, *fresh(seq))
    assert v["sequence"]["behind"] == [] and v["sequence"]["items"][0]["picture"].endswith("/0.jpg")
    assert v["work"]["base"]["plan"] == "job:trip" and [c["frames"] for c in v["candidates"]] == [191]
