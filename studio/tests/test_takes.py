"""A job's clips as takes (jobs/takes.py, views/takes.py), old previews cleared, jobs put away and a drive's jobs (the
main thread's rulings 8 and 9 of 2026-12-27; the critique's findings 10 and 11; the Fable review's N3)."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import ENV_DRIVE, Settings, resolve_settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.grades import keep_clip, save_picks, write_request
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_job, create_pair_job, find_job, is_hidden, job_dirs, put_away
from reveal_studio.jobs.takes import KEEP_PREVIEWS, picked
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.signals import signals_for
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.choosers import run_now
from reveal_studio.runner.process import Runner
from reveal_studio.server.app import App, StudioServer
from reveal_studio.server.routes_preview import preview
from reveal_studio.views.job import job_row, job_view
from reveal_studio.views.models import open_requests

from .conftest import FLAGS, FROZEN_PLAN, Client, run, wait_for, wait_record

Job = tuple[Path, Json]


@pytest.fixture
def pair(settings: Settings, runner: Runner, fixture_pair: str) -> Job:
    j = create_pair_job(settings, fixture=fixture_pair)
    d = find_job(settings, j["id"])
    drafted(runner, (d, j))
    return d, j


def drafted(runner: Runner, at: Job, **given: Any) -> Json:
    d, j = at
    rec = run_now(runner, d, j, stage_def(j["flow"], "render"), {"draft": 480, **given})
    assert wait_record(d, rec["id"])["state"] == "done"
    return rec


def turn(settings: Settings, at: Job, key: str, was: Any, to: Any) -> str:
    row = {"target": "knob", "stage": "render", "key": key, "from": was, "to": to}
    wk.add_changes(settings, *at, {"changes": [row]}, coerce)
    return wk.id_of(row)


def looked(runner: Runner, at: Job, *keys: str) -> Json:
    code, got = preview(runner, *at, {"keys": list(keys)})
    assert code == 202, got
    rec = wait_record(at[0], got["record"])
    assert rec["state"] == "done"
    return rec


def listed(runner: Runner, at: Job) -> list[Json]:
    return list(job_view(runner, *at)["candidates"])


def test_a_take_says_what_it_changed(settings: Settings, runner: Runner, pair: Job) -> None:
    """Mutation: the changes counted against the first take, or a setting named by its key."""
    d, j = pair
    turn(settings, pair, "seconds", 1.0, 2.5)
    drafted(runner, pair)
    turn(settings, pair, "preset", "morph", "luma")
    run_now(runner, d, j, stage_def("pair", "render"), {})
    wait_for(lambda: all(r["state"] == "done" and r["outputs"] for r in records(d)))
    rows = sorted(listed(runner, pair), key=lambda c: next(r["started"] for r in records(d) if r["id"] == c["record"]))
    assert [c["what"] for c in rows] == [
        [],
        ["the clip's length 1 → 2.5"],
        ["the full size", "the preset, the kind of transition morph → luma"],
    ]
    assert all((c["kept"], c["preview"], c["no_still"]) == (False, False, False) for c in rows)
    assert rows[0]["thumb"] == f"/api/jobs/{j['id']}/thumb/render/draft/{rows[0]['name']}?v={rows[0]['md5_mp4'][:8]}"


def test_a_loops_take_names_the_step(settings: Settings, runner: Runner, registered: Job) -> None:
    """Mutation: the two plans compared as wholes ("the whole plan"), or by their names."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    run(runner, d, j, "render", {"plan": "job:mine", "draft": 480})
    change = {"target": "plan", "path": "/timeline/1/n", "from": 2, "to": 6}
    wk.add_changes(settings, d, j, {"changes": [change]}, coerce)
    drafted(runner, registered)
    short = {**FROZEN_PLAN, "timeline": FROZEN_PLAN["timeline"][:3]}
    save_plan(settings, d, j, "short", short)
    run(runner, d, j, "render", {"plan": "job:short", "draft": 480})
    said = {c["name"]: c["what"] for c in listed(runner, registered)}
    assert said["mine"] == [] and said["mine_v2"] == ["step 1, to still 1: the length in frames 2 → 6"]
    assert said["short"] == ["the steps of the clip: 4 → 3"]


def test_one_preview_is_listed_and_a_kept_one_is_a_take(settings: Settings, runner: Runner, pair: Job) -> None:
    """The newest preview stands in the list and leaves it when a newer one comes, unless he kept it. Mutation: a kept
    preview still under `looks`; every preview listed; the name of a real draft given to a preview."""
    d, j = pair
    names = []
    for s in (2.0, 3.0, 4.0):
        key = turn(settings, pair, "seconds", (s - 1), s)
        names.append(Path(looked(runner, pair, key)["out_final"]).name)
        if s == 2.0:
            got = keep_clip(settings, d, j, {"kind": "draft", "name": names[0]})
            assert got["name"] == names[0]
    assert all(n.startswith("preview_") for n in names)
    rows = {c["name"]: c for c in listed(runner, pair)}
    assert names[1] not in rows and {names[0], names[2]} < set(rows)
    assert (rows[names[0]]["preview"], rows[names[0]]["kept"]) == (False, True)
    assert (rows[names[2]]["preview"], rows[names[2]]["kept"]) == (True, False)
    v = wk.work_brief(settings, d, j)
    assert v["looks"] == [f"draft:{names[1]}", f"draft:{names[2]}"] and v["pending"] == 1  # what waits stays waiting
    row = job_row(settings, d, runner)
    assert row is not None and row["kept"] == {"kind": "draft", "name": names[0]} and f"/{names[0]}?v=" in row["thumb"]


def test_a_kept_preview_is_what_the_next_render_starts_from(settings: Settings, runner: Runner, pair: Job) -> None:
    """The second drive's A2 and A3: the bar named a kept preview, "render full" made the clip before it, and a second
    look at it was refused. Mutations: the record left a preview, the changes it holds left waiting, a change it does
    not hold thrown away with them, or a preview he did not keep taken for the start."""
    d, j = pair
    turn(settings, pair, "seconds", 1.0, 2.6)
    first = Path(drafted(runner, pair)["out_final"]).name
    key = turn(settings, pair, "seconds", 2.6, 1.4)
    look = Path(looked(runner, pair, key)["out_final"]).name
    turn(settings, pair, "preset", "morph", "luma")  # set after the preview, so it is in no clip yet
    assert wk.work_brief(settings, d, j)["from"] == f"draft:{first}"
    with pytest.raises(StudioError, match="no draft of that name"):
        write_request(settings, d, j, "skeptic", {"candidates": [f"draft:{look}"]})
    keep_clip(settings, d, j, {"kind": "draft", "name": look})
    v = wk.work_view(settings, d, j)
    assert [(p["key"], p["from"], p["to"]) for p in v["pending"]] == [("preset", "morph", "luma")]
    assert v["effective"]["knobs"]["render"]["seconds"] == 1.4
    brief = wk.work_brief(settings, d, j)
    assert brief["from"] == f"draft:{look}" and "looks" not in brief
    assert signals_for(d, j)["clip"]["name"] == look
    asked = write_request(settings, d, j, "skeptic", {"candidates": [f"draft:{look}"]})["name"]
    rows = read_json(d / "requests" / asked)["candidates"]
    assert [(c["kind"], c["name"]) for c in rows] == [("draft", look)]
    rec = run_now(runner, d, j, stage_def("pair", "render"), {"draft": 0})
    assert wait_record(d, rec["id"])["knobs"]["seconds"] == 1.4


def test_a_kept_preview_that_is_not_the_newest_take_moves_nothing(
    settings: Settings, runner: Runner, pair: Job
) -> None:
    """He asked for a draft since, and then went on from the first clip. Mutation: the settings taken from the newest
    take although he named another one."""
    d, j = pair
    first = Path(records(d)[0]["out_final"]).name
    key = turn(settings, pair, "seconds", 1.0, 1.4)
    look = Path(looked(runner, pair, key)["out_final"]).name
    turn(settings, pair, "seconds", 1.4, 3.0)
    drafted(runner, pair)
    wk.base_on(settings, d, j, {"kind": "draft", "name": first})
    turn(settings, pair, "seconds", 1.0, 3.5)
    keep_clip(settings, d, j, {"kind": "draft", "name": look})
    assert [(p["from"], p["to"]) for p in wk.work_view(settings, d, j)["pending"]] == [(1.0, 3.5)]
    assert wk.work_brief(settings, d, j)["from"] == f"draft:{first}"


def test_a_draft_names_the_full_render_of_its_settings(settings: Settings, runner: Runner, pair: Job) -> None:
    """The second drive's A5: the bar offered "render full" beside a draft that was rendered full. Mutations: the two
    matched by name, or by what the full one changed; and `apart` without the older clip or with the present one."""
    d, j = pair
    turn(settings, pair, "seconds", 1.0, 2.0)
    drafted(runner, pair)
    old, new = (Path(r["out_final"]).name for r in records(d))
    rec = run_now(runner, d, j, stage_def("pair", "render"), {"draft": 0, "name": "whole"})
    assert wait_record(d, rec["id"])["state"] == "done"
    rows = {c["name"]: c for c in listed(runner, pair)}
    assert (rows[new]["full"], rows[old]["full"], rows["whole"]["full"]) == ("whole", None, None)
    assert (rows[new]["apart"], rows[old]["apart"], rows["whole"]["apart"]) == (False, True, False)


def test_the_five_newest_previews_stay_on_disk(settings: Settings, runner: Runner, pair: Job) -> None:
    """Ruling 9, with a kept one and the one he went on from. Mutation: a kept preview cleared, a real draft cleared, or
    a cleared name given to the next preview, whose pictures the browser may still hold."""
    d, j = pair
    draft = Path(records(d)[0]["out_final"]).name
    recs = []
    for i in range(KEEP_PREVIEWS + 3):
        key = turn(settings, pair, "seconds", 1.0 if not i else 1.0 + 0.5 * i, 1.5 + 0.5 * i)
        recs.append(looked(runner, pair, key))
        if i == 0:
            keep_clip(settings, d, j, {"kind": "draft", "name": Path(recs[0]["out_final"]).name})
    there = {p.name for p in (d / "drafts" / j["seq"]).iterdir()}
    names = [Path(r["out_final"]).name for r in recs]
    assert there == {draft, names[0], *names[-KEEP_PREVIEWS:]}, there
    turn(settings, pair, "seconds", 1.5 + 0.5 * (KEEP_PREVIEWS + 2), 2.0)  # the length of the second, cleared one
    again = Path(looked(runner, pair, "knob:render.seconds")["out_final"]).name
    assert again not in names and again.startswith("preview_")


def test_a_preview_says_when_it_changed_nothing(settings: Settings, runner: Runner, pair: Job) -> None:
    """The critique's finding 6: a setting moved and the clip came out byte for byte the same. Mutation: `same` taken
    from the settings, or compared with a clip of another size."""
    key = turn(settings, pair, "anchor_falloff", 0.45, 0.2)
    rec = looked(runner, pair, key)
    assert rec["same"] is True
    row = next(c for c in listed(runner, pair) if c["preview"])
    assert row["same"] is True
    key = turn(settings, pair, "seconds", 1.0, 3.0)
    assert looked(runner, pair, key)["same"] is False


def test_no_rule_speaks_of_a_preview(settings: Settings, runner: Runner, pair: Job) -> None:
    """The drive's F3: a card stood there, measured on a preview he had thrown away. Mutation: the newest finished
    render taken whatever it is."""
    d, j = pair
    key = turn(settings, pair, "seconds", 1.0, 3.0)
    looked(runner, pair, key)
    assert signals_for(d, j)["clip"]["name"] == Path(records(d)[0]["out_final"]).name


def test_what_he_kept_is_the_newest_word(settings: Settings, pair: Job) -> None:
    """A grade may take a clip back. Mutation: every picks file counted alike."""
    d, j = pair
    name = Path(records(d)[0]["out_final"]).name
    keep_clip(settings, d, j, {"kind": "draft", "name": name})
    assert picked(d) == [("draft", name)]
    last = read_json(sorted((d / "picks").glob("*.json"))[-1])
    last["clips"][name]["acceptable"] = False
    save_picks(d, last)
    assert picked(d) == []


# ------------------------------------------------------------------ jobs put away


@pytest.fixture
def drive(settings: Settings) -> Iterator[Client]:
    s = replace(settings, drive=True)
    httpd = StudioServer(App(settings=s, flags=FLAGS, runner=Runner(s, FLAGS)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield Client(s.port)
    httpd.shutdown()
    httpd.server_close()


def test_a_drives_jobs_stay_out_of_his_list(drive: Client, settings: Settings, stills: Path) -> None:
    """Ruling 8: marked when it is made and put away from the start. Mutation: the mark left out of a job's file, the
    filter left out of the list, or `?all=1` not read."""
    mine = create_job(settings, "loop", folder=str(stills), seq="mine")
    code, made, _ = drive.post("/api/jobs", {"flow": "loop", "folder": str(stills), "seq": "drives"})
    assert code == 201 and made["job"]["drive"] is True and "drive" not in mine
    short, whole = (drive.get(p)[1] for p in ("/api/jobs", "/api/jobs?all=1"))
    assert [r["id"] for r in short] == [mine["id"]]
    assert {r["id"]: (r["hidden"], r["drive"]) for r in whole} == {mine["id"]: (False, False), made["id"]: (True, True)}
    code, row, _ = drive.post(f"/api/jobs/{made['id']}/hide", {"hidden": False})
    assert (code, row["hidden"], row["drive"]) == (200, False, True)
    assert len(drive.get("/api/jobs")[1]) == 2
    assert drive.post(f"/api/jobs/{mine['id']}/hide", {"hidden": True})[1]["hidden"] is True
    assert [r["id"] for r in drive.get("/api/jobs")[1]] == [made["id"]]
    code, body, _ = drive.post(f"/api/jobs/{mine['id']}/hide", {"hidden": "yes"})
    assert (code, body["field"]) == (400, "hidden")
    assert drive.get(f"/api/jobs/{mine['id']}")[0] == 200  # put away, never closed


@pytest.mark.parametrize("flow", ["loop", "pair", "align", "director", "sequence"])
def test_every_kind_of_job_is_marked(settings: Settings, stills: Path, flow: str) -> None:
    """Mutation: one creator that writes its job.json by itself."""
    photos = [str(p) for p in sorted(stills.glob("*.jpg"))]
    s = replace(settings, drive=True)
    given: dict[str, Any] = {
        "loop": {"folder": str(stills)},
        "sequence": {"files": photos},
    }.get(flow, {"a": photos[0], "b": photos[1]})
    made = create_job(s, flow, **given)
    d = find_job(s, made["id"])
    assert read_json(d / "job.json")["drive"] is True and is_hidden(d, made)
    assert "drive" not in create_job(settings, flow, **given)


def test_a_job_put_away_waits_for_no_answer(settings: Settings, job: Job) -> None:
    """Its open request leaves the list of what waits for Claude. Mutation: the requests of every job listed."""
    d, _ = job
    write_json(d / "requests" / "skeptic_20261227-000000.json", {"kind": "skeptic", "candidates": []})
    assert len(open_requests(settings)) == 1
    put_away(d, True)
    assert open_requests(settings) == []


def test_the_environment_says_that_a_drive_runs(root: Path) -> None:
    for value, want in (("1", True), ("", False), ("0", False)):
        assert resolve_settings(root=root, env={ENV_DRIVE: value}).drive is want


def test_a_row_without_a_clip_shows_its_first_photo(settings: Settings, runner: Runner, job: Job) -> None:
    d, j = job
    row = job_row(settings, d, runner)
    assert row is not None and (row["thumb"], row["kept"]) == (f"/api/jobs/{j['id']}/thumb/raw/0", None)


def test_jobs_of_one_instant_stand_in_one_order(settings: Settings, stills: Path) -> None:
    """The workflow of a337c86 on Linux: three jobs of one second came in the order of the folder's own listing.
    Mutation: the sort without the id."""
    made = [create_job(settings, "loop", folder=str(stills), seq=s) for s in ("b", "c", "a")]
    assert [d.name for d in job_dirs(settings)] == [j["id"] for j in made]  # as they were made
    for j in made:
        write_json(find_job(settings, j["id"]) / "job.json", {**j, "created": "2026-12-27T16:20:34.000"})
    ids = [d.name for d in job_dirs(settings)]
    assert ids == sorted(j["id"] for j in made)


def test_one_order_whatever_the_folder_lists_first(
    settings: Settings, stills: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    made = [create_job(settings, "loop", folder=str(stills), seq=s) for s in ("a", "b", "c")]
    for j in made:
        write_json(find_job(settings, j["id"]) / "job.json", {**j, "created": "2026-12-27T16:20:34.000"})
    want, real = job_dirs(settings), Path.glob
    monkeypatch.setattr(Path, "glob", lambda self, *a: iter(sorted(real(self, *a), reverse=True)))
    assert job_dirs(settings) == want
