"""How a run starts and ends when several want to at once (the Fable review's F2, and the test of test_chain.py that
failed about 1 time in 15), and what a run without a result gives back (F3)."""

from __future__ import annotations

import os
import signal
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from reveal_studio import fs
from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.records import records
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner import chain
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.choosers import prepare, start
from reveal_studio.runner.process import Runner

from .conftest import FLAGS, FROZEN_PLAN, Client, run, wait_for, wait_record
from .test_runner import dead_pid

Job = tuple[Path, Json]


def at_once(n: int, do: Callable[[int], Any]) -> list[Any]:
    """`do(i)` in n threads that start together; an error is that thread's result."""
    gate, out = threading.Barrier(n), [None] * n

    def one(i: int) -> None:
        gate.wait()
        try:
            out[i] = do(i)
        except Exception as e:
            out[i] = e  # type: ignore[call-overload]  # 2026-12-27: a list of whatever the threads gave

    threads = [threading.Thread(target=one, args=(i,)) for i in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return out


# ------------------------------------------------------------------ starts


def test_six_presses_at_once_start_one_run(client: Client, registered: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """The review's probe: four of six presses wrote into one `.part` folder. Mutation: `run_now` without the start
    lock, or without the look for the run that goes on."""
    d, j = registered
    monkeypatch.setenv("FAKE_SLOW", "render=1")
    save_plan(client_settings(d), d, j, "mine", FROZEN_PLAN)
    url = f"/api/jobs/{j['id']}/work/render"
    got = at_once(6, lambda _: Client(client.port).post(url, {"draft": 480}))
    codes = sorted(code for code, _, _ in got)
    assert codes == [202, 409, 409, 409, 409, 409], got
    rec = next(body["record"] for code, body, _ in got if code == 202)
    assert {body["error"] for code, body, _ in got if code == 409} == {f"this run goes on already ({rec})"}
    assert wait_record(d, rec)["state"] == "done"
    assert [r["id"] for r in records(d) if r["stage"] == "render"] == [rec]
    assert client.post(url, {"draft": 480})[0] == 202  # once it ended, the same press makes another draft
    wait_for(lambda: all(r["state"] == "done" for r in records(d)))


def client_settings(d: Path) -> Settings:
    from reveal_studio.config import resolve_settings

    return resolve_settings(root=d.parents[4], port=1, runs_date="2026-11-05", open_browser=False, env={})


def test_a_chains_step_and_his_press_never_share_a_folder(
    settings: Settings, runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Three tries of three collided in the review. Each run that starts has a folder of its own, and none fails.
    Mutation: the start lock left out of `_begin` or of `run_now`."""
    d, j = registered
    monkeypatch.setenv("FAKE_SLOW", "render=0.3")
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    stage = stage_def("loop", "render")

    def press(i: int) -> Json:
        if i:
            return start(runner, d, j, stage, prepare(runner, d, j, stage, {"draft": 480 + i}))
        return chain.start_chain(runner, d, j, {"kind": "first_cut"})

    def locked_press(i: int) -> Json:
        with runner.starting(d):
            return press(i)

    for _ in range(4):
        got = at_once(3, lambda i: press(0) if not i else locked_press(i))
        assert not [x for x in got if isinstance(x, Exception)], got
        wait_for(lambda: all(r["state"] not in ("running", "cancelling") for r in records(d)))
        wait_for(lambda: (chain.read_chain(d) or {})["state"] != "running")
        assert (chain.read_chain(d) or {})["state"] == "done"
    made = [r for r in records(d) if r["stage"] == "render"]
    assert len(made) == 12 == len({r["out_final"] for r in made}) and {r["state"] for r in made} == {"done"}


def test_a_start_may_be_entered_twice_by_its_thread(runner: Runner, job: Job) -> None:
    """Mutation: a lock taken again by the thread that holds it, which waits for itself for good."""
    d, _ = job
    with runner.starting(d), runner.starting(d):
        pass
    other = threading.Event()
    with runner.starting(d):
        t = threading.Thread(target=lambda: [x.__enter__() for x in [runner.starting(d)]] and other.set())
        t.daemon = True
        t.start()
        assert not other.wait(0.3)
    assert other.wait(5)


# ------------------------------------------------------------------ ends


def ends(d: Path, rid: str, *servers: Runner) -> Callable[[int], Json | None]:
    """Each server ends the run twice: from the exit code its child gave it, and from the files alone."""
    return lambda k: servers[k % 2].finalize(d, rid, 0 if k < 2 else None)


def test_two_servers_that_see_one_run_end_finish_it_once(
    settings: Settings, runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """What made the flaky test fail: both read `running`, and one renamed the other's file away. Mutation: the lock
    round a record's end held in this process's own runner alone (`state_lock` without the folder's)."""
    d, _ = registered
    second, done = Runner(settings, FLAGS), []
    monkeypatch.setattr(Runner, "after_done", lambda self, d, rec: done.append(rec["id"]))
    for i in range(12):
        argv = ["x", "scripts/research/loop_seq.py"]
        part, rid = d / "drafts/tiny" / f"c{i}.part", f"20261227-0000{i:02d}_render"
        write_json(part / "measure.json", {"frames": 9, "md5_mp4": "x"})
        final = part.with_name(f"c{i}")
        rel = {"out_part": str(part.relative_to(settings.root)), "out_final": str(final.relative_to(settings.root))}
        rec = {"id": rid, "stage": "render", "state": "running", "argv": argv, "pid": 1, "started": fs.now_iso()}
        rec |= {"server_pid": runner.me[0], "server_started": runner.me[1], "knobs": {"draft": 480}, "inputs": []}
        write_json(d / "stages" / rid / "stage.json", {**rec, **rel, "terminal": "measure.json", "outputs": []})
        got = at_once(4, ends(d, rid, runner, second))
        assert not [x for x in got if isinstance(x, Exception)], got
        assert read_json(d / "stages" / rid / "stage.json")["state"] == "done" and final.is_dir()
    assert len(done) == 12


def test_two_writers_of_one_record_both_land_whole(tmp_path: Path) -> None:
    """`FileNotFoundError: … .json.tmp` stood on the page once (the critique's finding 20). Mutation: one fixed name for
    the file that is renamed."""
    p = tmp_path / "stage.json"
    bodies = [{"who": k, "text": str(k) * 200_000} for k in range(8)]
    got = at_once(8, lambda i: [write_json(p, bodies[i]) for _ in range(20)])
    assert not [x for x in got if isinstance(x, Exception)], got
    assert read_json(p) in bodies and [q.name for q in tmp_path.iterdir()] == ["stage.json"]
    assert oct(p.stat().st_mode & 0o777) == "0o644"


# ------------------------------------------------------------------ what a run without a result gives back


def longer(settings: Settings, at: Job) -> None:
    change = {"target": "plan", "path": "/timeline/1/n", "from": 2, "to": 6}
    wk.add_changes(settings, *at, {"changes": [change]}, coerce)


@pytest.mark.parametrize("end", ["failed", "refused", "lost", "cancelled"])
def test_a_run_without_a_result_gives_its_changes_back(
    settings: Settings, runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch, end: str
) -> None:
    """The review's F3 for each of the four ends: the change waits again, named, and the plan is the one it was made on.
    Mutation: `run_ended` left out of `finalize` or of `cancel`, or the base plan left at the failed run's."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    good = run(runner, d, j, "render", {"plan": "job:mine", "draft": 480})
    longer(settings, registered)
    stage = stage_def("loop", "render")
    env = {"failed": ("FAKE_FAIL", "render"), "refused": ("FAKE_REFUSE", "render")}
    monkeypatch.setenv(*env.get(end, ("FAKE_SLOW", "render=30")))
    rec = start(runner, d, j, stage, prepare(runner, d, j, stage, {"draft": 480}))
    path = d / "stages" / rec["id"] / "stage.json"
    if end in ("lost", "cancelled"):
        v = wk.work_view(settings, d, j)
        assert (v["pending"], v["effective"]["plan"]["timeline"][1]["n"]) == ([], 6)  # the run holds it meanwhile
    if end in ("lost", "cancelled"):  # the server that started it writes nothing more
        monkeypatch.setattr(runner, "finalize", lambda *_: None)
    if end == "cancelled":
        write_json(path, {**read_json(path), "server_pid": dead_pid(), "server_started": "gone"})
        Runner(settings, FLAGS).cancel(d, rec["id"])
    elif end == "lost":  # its server and the run are gone; the next server finds neither
        os.killpg(rec["pid"], signal.SIGKILL)
        wait_for(lambda: not runner.procs)
        write_json(path, {**read_json(path), "server_pid": dead_pid(), "server_started": "gone"})
        Runner(settings, FLAGS).reconcile_all()
    wait_record(d, rec["id"])
    assert read_json(path)["state"] == end
    v = wk.work_view(settings, d, j)
    assert [(p["path"], p["from"], p["to"]) for p in v["pending"]] == [("/timeline/1/n", 2, 6)]
    failed = v["pending"][0]["failed"]
    assert (failed["record"], failed["state"]) == (rec["id"], end) and failed["reason"]
    assert v["base"]["plan"] == "job:mine" and v["effective"]["plan"]["timeline"][1]["n"] == 6
    v = wk.discard(settings, d, j, {"all": True})
    assert v["effective"]["plan"]["timeline"][1]["n"] == 2
    for k in ("FAKE_SLOW", "FAKE_FAIL", "FAKE_REFUSE"):
        monkeypatch.setenv(k, "")
    again = run(Runner(settings, FLAGS), d, j, "render", {"plan": "job:mine", "draft": 480, "name": "again"})
    assert again["state"] == "done" and good["state"] == "done"


def test_a_run_that_ends_well_gives_nothing_back(settings: Settings, runner: Runner, registered: Job) -> None:
    """Mutation: the ends not told apart."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    longer(settings, registered)
    stage = stage_def("loop", "render")
    rec = start(runner, d, j, stage, prepare(runner, d, j, stage, {"draft": 480}))
    assert wait_record(d, rec["id"])["state"] == "done"
    v = wk.work_view(settings, d, j)
    assert v["pending"] == [] and v["base"]["plan"] == rec["knobs"]["plan"] != "job:mine"


def test_a_newer_change_of_the_same_place_wins(
    settings: Settings, runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """He changed the length again while the run went on. Mutation: what comes back put after what waits, or beside
    it."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    longer(settings, registered)
    stage = stage_def("loop", "render")
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    rec = start(runner, d, j, stage, prepare(runner, d, j, stage, {"draft": 480}))
    now = {"target": "plan", "path": "/timeline/1/n", "from": 6, "to": 9}
    hold = {"target": "plan", "path": "/timeline/0/hold", "from": 3, "to": 5}
    wk.add_changes(settings, d, j, {"changes": [now]}, coerce)
    runner.cancel(d, rec["id"])
    v = wk.work_view(settings, d, j)
    assert [(p["path"], p["to"]) for p in v["pending"]] == [("/timeline/1/n", 9)]
    wk.add_changes(settings, d, j, {"changes": [hold]}, coerce)
    assert [s.get("n", s.get("hold")) for s in wk.effective(settings, d, j)["plan"]["timeline"]] == [5, 9, 2, 2]


def test_a_setting_that_broke_a_draft_is_not_the_next_ones(
    settings: Settings, runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A run from the strip names its settings itself. Mutation: the next draft's settings read from the last run,
    whatever its end."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    run(runner, d, j, "render", {"plan": "job:mine", "draft": 480, "fps": 30})
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    rec = runner.start_stage(
        d, j, stage_def("loop", "render"), {"plan": "job:mine", "draft": 480, "fps": 12, "name": "x"}
    )
    assert wk.effective(settings, d, j)["knobs"]["render"]["fps"] == 12  # while it goes on
    runner.cancel(d, rec["id"])
    assert wk.effective(settings, d, j)["knobs"]["render"]["fps"] == 30


def test_an_error_of_the_start_leaves_no_folder(runner: Runner, registered: Job) -> None:
    d, j = registered
    before = sorted(p.name for p in (d / "stages").iterdir())
    with pytest.raises(StudioError):
        runner.start_stage(d, j, stage_def("loop", "render"), {"plan": "job:none", "draft": 480})
    assert sorted(p.name for p in (d / "stages").iterdir()) == before
