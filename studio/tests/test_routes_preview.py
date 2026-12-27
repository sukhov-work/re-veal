"""The look a changed setting gets by itself (server/routes_preview.py) and what a preview leaves alone (jobs/work.py):
the pending changes, the base, the settings the next run starts from.

Mutations applied to a copy on 2026-12-27 are named in the report e_bw_editor_wiring.md."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_director_job, create_job, create_pair_job, find_job
from reveal_studio.registry.hints_editor import HINTS
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.preview import preview_frames
from reveal_studio.runner.process import Runner
from reveal_studio.server.routes_preview import WAITS, preview
from reveal_studio.views.job import job_view
from reveal_studio.views.timeline import timeline_view

from .conftest import PAIR, Client, wait_record
from .test_director_flow import write_director_pair

Job = tuple[Path, Json]


@pytest.fixture
def pair(settings: Settings, runner: Runner, fixture_pair: str) -> Job:
    """A pair job with one draft at the defaults, made as he would make it."""
    j = create_pair_job(settings, fixture=fixture_pair)
    d = find_job(settings, j["id"])
    code, got = preview(runner, d, j, {})
    assert code == 202 and wait_record(d, got["record"])["state"] == "done"
    rec = read_json(d / "stages" / got["record"] / "stage.json") or {}
    write_json(d / "stages" / got["record"] / "stage.json", {k: v for k, v in rec.items() if k != "preview"})
    return d, j


def change(settings: Settings, job: Job, *rows: Json) -> list[str]:
    """Stores the changes and returns their ids, as the page does before it asks for a look."""
    d, j = job
    wk.add_changes(settings, d, j, {"changes": list(rows)}, coerce)
    return [wk.id_of(r) for r in rows]


def knob(key: str, was: Any, to: Any, stage: str = "render") -> Json:
    return {"target": "knob", "stage": stage, "key": key, "from": was, "to": to}


def plan(path: str, was: Any, to: Any) -> Json:
    return {"target": "plan", "path": path, "from": was, "to": to}


def test_a_pair_gets_a_draft_that_takes_nothing(settings: Settings, runner: Runner, pair: Job) -> None:
    """Mutations: the key `preview` left out of the record; `run_started` taking the changes of a preview (nothing is
    left to undo); the next run's settings read from the preview; `looks` out of the view."""
    d, j = pair
    base = wk.effective(settings, d, j)["knobs"]["render"]
    keys = change(settings, pair, knob("seconds", base["seconds"], 2.4))
    code, got = preview(runner, d, j, {"keys": keys, "at": 0.5})
    assert (code, got["what"], got["clip"]["kind"]) == (202, "draft", "draft")
    rec = wait_record(d, got["record"])
    assert rec["state"] == "done" and rec["preview"] is True
    assert (rec["knobs"]["seconds"], rec["knobs"]["draft"]) == (2.4, 480)
    assert [p["key"] for p in wk.read_work(d)["pending"]] == ["seconds"]
    wk.discard(settings, d, j, {"all": True})
    assert wk.effective(settings, d, j)["knobs"]["render"]["seconds"] == base["seconds"]
    v = job_view(runner, d, j)
    assert v["work"]["looks"] == [f"draft:{got['clip']['name']}"]
    assert [c["kind"] for c in v["candidates"]] == ["draft", "draft"]


def test_the_preview_on_screen_holds_the_changes(settings: Settings, runner: Runner, pair: Job) -> None:
    """The timeline of the shown preview is its own, with handles that work, though the change still waits. Mutation:
    a preview read as a clip of another base."""
    d, j = pair
    was = wk.effective(settings, d, j)["knobs"]["render"]["seconds"]
    keys = change(settings, pair, knob("seconds", was, 2.4))
    got = preview(runner, d, j, {"keys": keys})[1]
    wait_record(d, got["record"])
    model = timeline_view(settings, d, j, "draft", got["clip"]["name"])
    source = model["source"]
    assert (source["stale"], source["base_differs"], source["pending"]) == (False, False, 1)
    assert model["length"]["change"]["from"] == 2.4


def test_going_on_from_a_preview_makes_it_the_base(settings: Settings, runner: Runner, pair: Job) -> None:
    """Mutations: the named record looked for among the runs without the previews (the base is then the last draft), or
    `on` out of the view (the job then opens on another clip than the one he edits)."""
    d, j = pair
    was = wk.effective(settings, d, j)["knobs"]["render"]["seconds"]
    got = preview(runner, d, j, {"keys": change(settings, pair, knob("seconds", was, 2.4))})[1]
    wait_record(d, got["record"])
    wk.base_on(settings, d, j, {**got["clip"], "discard": True})
    assert wk.effective(settings, d, j)["knobs"]["render"]["seconds"] == 2.4
    assert wk.work_brief(settings, d, j)["on"] == f"draft:{got['clip']['name']}"


def test_settings_a_clip_holds_already_are_not_rendered_again(settings: Settings, runner: Runner, pair: Job) -> None:
    """After a change is taken back the page asks with no key: the first draft answers. Mutation: the clip looked for
    with its size or its name, or an older script's clip taken."""
    d, j = pair
    first = candidates(settings, d, j)[0]["name"]
    n = len(records(d))
    assert preview(runner, d, j, {}) == (200, {"what": "have", "clip": {"kind": "draft", "name": first}})
    assert len(records(d)) == n
    with settings.transitions.open("a") as f:
        f.write("\n# another version\n")
    code, got = preview(runner, d, j, {})
    assert (code, got["what"]) == (202, "draft") and wait_record(d, got["record"])["state"] == "done"


def test_one_run_at_a_time(settings: Settings, runner: Runner, pair: Job) -> None:
    """Mutation: the check for a running render dropped."""
    d, j = pair
    rec = records(d)[-1]
    folder = d / "stages" / "20991231-000000_render"
    folder.mkdir()
    write_json(folder / "stage.json", {**rec, "id": folder.name, "state": "running"})
    keys = change(settings, pair, knob("color", wk.effective(settings, d, j)["knobs"]["render"]["color"], 0.4))
    assert preview(runner, d, j, {"keys": keys}) == (200, {"what": "wait", "why": "busy"})


def test_a_loops_changed_leg_renders_alone(settings: Settings, runner: Runner, registered: Job) -> None:
    """Mutations: the hold before the leg taken for it; the part's record without `preview`."""
    d, j = registered
    keys = change(settings, registered, knob("plan", "", "frozen:tiny_a1"), plan("/timeline/1/n", 2, 4))
    code, got = preview(runner, d, j, {"keys": keys})
    assert (code, got["what"], got["steps"], got["left_out"]) == (202, "part", [1], [])
    rec = wait_record(d, got["record"])
    assert rec["state"] == "done" and rec["preview"] and rec["part"]["steps"] == [1]
    assert wk.read_work(d)["pending"] != []


@pytest.mark.parametrize(
    ("key", "why"),
    [
        ("plan:/timeline/0/hold", "length"),
        ("plan:/timeline/0/key", "parts"),
        ("plan:/timeline", "parts"),
        ("plan:/effects", "parts"),
        ("plan:/effects/0/z", "whole"),
        ("plan:/matte/thr", "whole"),
        ("knob:render.fps", "whole"),
        ("knob:registration.long", "step"),
    ],
)
def test_what_acts_on_the_whole_loop_waits(
    settings: Settings, runner: Runner, registered: Job, key: str, why: str
) -> None:
    """Mutation: a row of `_leg_of` that starts a run for a change no leg stands for."""
    d, j = registered
    change(settings, registered, knob("plan", "", "frozen:tiny_a1"))
    n = len(records(d))
    assert preview(runner, d, j, {"keys": [key]}) == (200, {"what": "wait", "why": why})
    assert len(records(d)) == n


def test_several_parts_at_once_wait(settings: Settings, runner: Runner, registered: Job) -> None:
    """ "20 % faster" changes every part in one press. Mutation: the last part taken for the change."""
    d, j = registered
    keys = change(
        settings,
        registered,
        knob("plan", "", "frozen:tiny_a1"),
        plan("/timeline/1/n", 2, 4),
        plan("/timeline/3/n", 2, 4),
    )
    assert preview(runner, d, j, {"keys": keys}) == (200, {"what": "wait", "why": "several"})


def test_a_leg_that_cannot_stand_alone_waits(settings: Settings, runner: Runner, registered: Job) -> None:
    """Mutation: the check of cut_plan left to the run, which would answer an error in place of a sentence."""
    d, j = registered
    change(settings, registered, knob("plan", "", "frozen:tiny_a1"), plan("/timeline/1/method", "rife", "cut"))
    assert preview(runner, d, j, {"keys": ["plan:/timeline/1/method"]})[1] == {"what": "wait", "why": "alone"}


@pytest.fixture
def directed(settings: Settings) -> Job:
    write_director_pair(settings.root)
    j = create_director_job(settings, PAIR)
    return find_job(settings, j["id"]), j


def test_a_directed_clip_gets_the_frames_of_the_changed_beat(settings: Settings, runner: Runner, directed: Job) -> None:
    """Mutations: the beat looked for by its label with the index left on; the middle one frame on; the playhead's
    share read as a frame; the end shown for a start that moved."""
    d, j = directed
    model = timeline_view(settings, d, j)
    beat = next(it for it in model["tracks"][0]["items"] if it["kind"] == "beat")
    key = f"set:render.{beat['label']}.window[1]"
    n, mid = model["frames"], (beat["a"] + min(beat["b"], model["frames"]) - 1) // 2
    code, got = preview(runner, d, j, {"keys": [key], "at": 0})
    assert (code, got["what"], got["n"]) == (200, "frames", n)
    assert got["frames"] == [{"frame": 0, "of": "playhead"}, {"frame": mid, "of": "middle"}]
    at = mid / (n - 1)
    end = preview(runner, d, j, {"keys": [key], "at": at})[1]["frames"]
    start = preview(runner, d, j, {"keys": [key.replace("[1]", "[0]")], "at": at})[1]["frames"]
    assert end == [{"frame": mid, "of": "playhead"}, {"frame": min(beat["b"], n) - 1, "of": "end"}]
    assert start[1] == {"frame": beat["a"], "of": "start"}
    assert preview(runner, d, j, {"keys": ["set:render.sky.radius"], "at": 1})[1]["frames"] == [
        {"frame": n - 1, "of": "playhead"}
    ]
    assert preview(runner, d, j, {"keys": ["knob:render.seconds"]})[1] == {"what": "wait", "why": "length"}
    assert [r for r in records(d) if r["stage"] == "render"] == []


def test_a_before_and_after_has_no_look_here(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """Its fine-tune moves the picture in the page. Mutation: the flow's default a run."""
    j = create_job(settings, "align", fixture=fixture_pair)
    d = find_job(settings, j["id"])
    assert preview(runner, d, j, {"keys": ["knob:render.style"]}) == (200, {"what": "wait", "why": "whole"})


def test_the_route_answers_and_refuses(client: Client, fixture_pair: str) -> None:
    """Mutation: the route out of FLOW_ROUTES, or `at` taken without a check."""
    made = client.post("/api/jobs", {"flow": "pair", "fixture": fixture_pair})[1]
    url = f"/api/jobs/{made['id']}/work/preview"
    assert client.post(url, {"keys": ["knob:relation.long"]})[:2] == (200, {"what": "wait", "why": "step"})
    for body in ({"keys": "seconds"}, {"keys": [1]}, {"at": 2}, {"at": True}):
        code, got, _ = client.post(url, body)
        assert code == 400 and got["field"] in ("keys", "at")


def test_every_reason_to_wait_has_its_sentence() -> None:
    """Mutation: a reason without a row in registry/hints_editor.py (the page would say nothing)."""
    assert [w for w in WAITS if f"preview.{w}" not in HINTS] == []


def test_a_question_for_frames_is_checked_like_a_change(settings: Settings, directed: Job) -> None:
    """The review's N2: `seconds: "x"` answered 500, and `end_band: "--out"` rendered a frame. Mutation: the body taken
    as it comes."""
    d, j = directed
    for given, code in (({"seconds": "x"}, 400), ({"fps": 0}, 400), ({"set": {"end_band": "--out"}}, 400)):
        with pytest.raises(StudioError) as e:
            preview_frames(settings, d, j, {"frames": [1], **given})
        assert e.value.code == code, given


def test_equal_frames_are_named_and_old_ones_cleared(settings: Settings, directed: Job) -> None:
    """Mutation: `same` told from the settings, or the folders of old questions left for good."""
    d, j = directed
    assert preview_frames(settings, d, j, {"frames": [1, 5]})["same"] is None
    got = preview_frames(settings, d, j, {"frames": [1, 5], "set": {"end_band": 0.2}})
    assert got["same"] in (True, False)
    for i in range(6):
        preview_frames(settings, d, j, {"frames": [1], "set": {"end_band": round(0.21 + i / 100, 2)}})
    asked = [p for p in (d / "cache/frames").iterdir() if (p / "run.json").is_file()]
    assert len(asked) == 5
