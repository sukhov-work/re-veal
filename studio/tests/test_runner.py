"""The runner's rules: a run to done (outputs, md5s, the `done` marker), progress, failed and refused, cancel, the
reconciliation after a restart, the never-overwrite rule for renders, the registration's rerun and busy rules, the
readers' replacement, the page's rounds, the round gate, the "unchanged" rule, the script probe and the lock."""

from __future__ import annotations

import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, md5_file, now_iso, read_json, rel, sha256_file, write_json
from reveal_studio.jobs.candidates import rounds
from reveal_studio.jobs.grades import save_grade
from reveal_studio.jobs.plans import run_warnings, save_plan
from reveal_studio.jobs.records import progress_of, records
from reveal_studio.jobs.store import create_director_job, create_job, create_pair_job, job_root
from reveal_studio.registry.common import VERDICT_STAGE
from reveal_studio.registry.entries import K
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner import argv_align, argv_common, argv_director, argv_loop, argv_pair, process
from reveal_studio.runner.argv import ScriptFlags, builder_of, coerce, flags_of, probe_script_flags
from reveal_studio.runner.lock import LockHeld, take_lock
from reveal_studio.runner.process import Runner, started_at
from reveal_studio.views.job import job_row, job_view

from .conftest import FLAGS, FROZEN_PLAN, run, wait_for, wait_record

RENDER = {"plan": "frozen:tiny_a1", "name": "c1", "draft": 0}


def dead_pid() -> int:
    p = subprocess.Popen([sys.executable, "-c", "pass"])
    p.wait()
    return p.pid


def hand_record(
    d: Path,
    rid: str,
    stage: str,
    pid: int,
    out_part: Path,
    out_final: Path,
    terminal: str,
    settings: Settings,
    state: str = "running",
) -> Json:
    """A record as a server that died would have left it."""
    rec: Json = {
        "id": rid,
        "stage": stage,
        "state": state,
        "argv": [str(settings.python), "scripts/research/loop_seq.py"],
        "pid": pid,
        "started": now_iso(),
        "ended": None,
        "wall_s": None,
        "exit_code": None,
        "knobs": {"name": out_final.name},
        "inputs": [],
        "outputs": [],
        "script_md5": "x",
        "out_part": rel(out_part, settings.root),
        "out_final": rel(out_final, settings.root),
        "terminal": terminal,
        "log": "log.txt",
        "ui_version": "studio A1 2026-11-04",
    }
    (d / "stages" / rid).mkdir(parents=True)
    (d / "stages" / rid / "log.txt").write_text("PROGRESS 3 9 frames\n")
    write_json(d / "stages" / rid / "stage.json", rec)
    return rec


def test_a_registration_runs_to_done_with_md5s_and_the_done_marker(
    settings: Settings, runner: Runner, job: tuple[Path, Json]
) -> None:
    d, j = job
    rec = run(runner, d, j, "registration", {"ref": 0, "depth_maps": True, "lock_window": "1,2,10,12;3,4,20,22"})
    rec_dir = d / "stages" / rec["id"]
    assert (rec["state"], rec["exit_code"]) == ("done", 0)
    assert (rec_dir / "done").exists()
    prep = d / "in" / "tiny"
    assert not (d / "in" / "tiny.part").exists()
    names = sorted(Path(o["path"]).name for o in rec["outputs"])
    assert names == ["depth_k0.npy", "depth_k1.npy", "k0.png", "k1.png", "prep.json"]
    for o in rec["outputs"]:
        assert o["md5"] == md5_file(settings.root / o["path"])
    assert rec["argv"][:4] == [str(settings.python), "scripts/research/loop_seq.py", "prep", f"{j['root']}/raw/tiny"]
    assert rec["argv"][4:] == [
        "--out",
        rel(d / "in" / "tiny.part", settings.root),
        "--long",
        "1920",
        "--ref",
        "0",
        "--bg-depth",
        "0.0",
        "--min-inliers",
        "40",
        "--depth-maps",
        "--lock-window",
        "1,2,10,12;3,4,20,22",
    ]
    assert rec["script_md5"] == md5_file(settings.loop_seq)
    assert rec["inputs"] == [{"path": i["path"], "sha256": i["sha256"]} for i in j["inputs"]]
    assert (rec["terminal"], rec["ui_version"], rec["out_final"]) == (
        "prep.json",
        "reveal-studio 0.2.0",
        rel(prep, settings.root),
    )
    assert isinstance(rec["wall_s"], float)
    assert read_json(prep / "prep.json")["frames"][1]["lock"]["shift_px"] == [-1.0, 2.0]


def test_progress_is_read_from_the_log_while_a_render_runs(
    settings: Settings, runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    d, j = registered
    monkeypatch.setenv("FAKE_SLOW", "render=1.5")
    rec = runner.start_stage(d, j, stage_def("loop", "render"), RENDER)
    prog = wait_for(lambda: progress_of(d / "stages" / rec["id"]), timeout=10)
    assert prog["phase"] == "frames" and prog["n"] == 9 and 0 <= prog["i"] <= 9
    assert rec["argv"][-4:] == ["--set", f'in="{j["root"]}/in/tiny"', "--progress", "--frames"]
    done = wait_record(d, rec["id"])
    assert done["state"] == "done"
    out = job_root(settings, j) / "tiny" / "c1"
    m = read_json(out / "measure.json")
    mp4 = next(o for o in done["outputs"] if o["path"].endswith("/loop.mp4"))
    assert mp4["md5"] == m["md5_mp4"] == md5_file(out / "loop.mp4")
    assert read_json(out / "plan.json")["in"] == f"{j['root']}/in/tiny"  # --set in= is this job's prep
    assert [i["path"] for i in done["inputs"]] == [
        "scripts/research/plans/loops/tiny_a1.json",
        f"{j['root']}/in/tiny/prep.json",
    ]
    assert done["inputs"][0]["sha256"] == sha256_file(settings.frozen_plans / "tiny_a1.json")
    assert progress_of(d / "stages" / rec["id"]) == {"i": 9, "n": 9, "phase": "measure"}


def test_a_failing_stage_is_failed_with_the_logs_last_line(
    runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    d, j = registered
    monkeypatch.setenv("FAKE_FAIL", "render")
    rec = run(runner, d, j, "render", RENDER)
    assert (rec["state"], rec["exit_code"], rec["reason"]) == ("failed", 1, "RuntimeError: the fake render failed")
    assert not (d / "stages" / rec["id"] / "done").exists()
    assert not (d / "tiny" / "c1").exists()


def test_a_refusal_is_refused_with_the_failed_line(
    runner: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    d, j = job
    monkeypatch.setenv("FAKE_REFUSE", "prep")
    rec = run(runner, d, j, "registration")
    assert (rec["state"], rec["exit_code"]) == ("refused", 2)
    assert rec["reason"] == "FAILED: the fake prep refuses this input"


def test_cancel_signals_the_group_and_removes_the_part(
    settings: Settings, runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    d, j = registered
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    rec = runner.start_stage(d, j, stage_def("loop", "render"), RENDER)
    wait_for(lambda: progress_of(d / "stages" / rec["id"]), timeout=10)
    part = settings.root / rec["out_part"]
    assert part.is_dir()
    t0 = time.time()
    out = runner.cancel(d, rec["id"])
    assert time.time() - t0 < 5
    assert (out["state"], out["reason"]) == ("cancelled", "cancelled by you")
    # whichever of cancel and the wait thread removes the .part first writes the note (T85)
    assert out["note"] == "the .part folder was removed"
    assert not part.exists()
    assert not runner.pid_alive(rec["pid"])
    assert read_json(d / "stages" / rec["id"] / "stage.json")["state"] == "cancelled"
    with pytest.raises(StudioError, match="is cancelled, not running") as e:
        runner.cancel(d, rec["id"])
    assert e.value.code == 409


def test_a_cancelled_record_the_wait_thread_finishes_keeps_the_note(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    """Backlog T85: the wait thread removed the .part folder of a cancelled record and wrote no note. Mutation: the
    note's line removed from finalize's cancelled branch turns this red."""
    d, _ = registered
    part = d / "tiny" / "s0.part"
    part.mkdir(parents=True)
    rid = "20261226-000000_render"
    hand_record(d, rid, "render", dead_pid(), part, d / "tiny" / "s0", "measure.json", settings, state="cancelling")
    out = runner.finalize(d, rid, -15)
    assert out is not None and (out["state"], out["note"]) == ("cancelled", "the .part folder was removed")
    assert not part.exists()


def test_cancel_never_signals_a_stranger_reusing_the_pid(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    d, _ = registered
    stranger = subprocess.Popen(["sleep", "30"], start_new_session=True)
    try:
        part = d / "tiny" / "s1.part"
        hand_record(
            d, "20261105-000000_render", "render", stranger.pid, part, d / "tiny" / "s1", "measure.json", settings
        )
        out = runner.cancel(d, "20261105-000000_render")
        assert out["state"] == "lost"
        assert stranger.poll() is None  # still running: no signal reached it
    finally:
        stranger.kill()
        stranger.wait()


def test_reconcile_after_a_restart_marks_a_dead_record_lost(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    d, _ = registered
    part = d / "tiny" / "r1.part"
    part.mkdir(parents=True)
    (part / "loop.mp4").write_bytes(b"half")
    rec = hand_record(
        d, "20261105-000001_render", "render", dead_pid(), part, d / "tiny" / "r1", "measure.json", settings
    )
    out = Runner(settings, FLAGS).reconcile(d, rec)
    assert out["state"] == "lost"
    assert out["reason"].startswith("the server restarted while the stage ran")
    assert out["note"] == "the partial .part folder was removed"
    assert not part.exists()
    assert out["exit_code"] is None


def test_reconcile_after_a_restart_finishes_a_complete_part(settings: Settings, registered: tuple[Path, Json]) -> None:
    d, _ = registered
    part = d / "tiny" / "r2.part"
    part.mkdir(parents=True)
    (part / "loop.mp4").write_bytes(b"whole")
    write_json(part / "measure.json", {"md5_mp4": md5_file(part / "loop.mp4"), "frames": 9})
    rec = hand_record(
        d, "20261105-000002_render", "render", dead_pid(), part, d / "tiny" / "r2", "measure.json", settings
    )
    out = Runner(settings, FLAGS).reconcile(d, rec)
    assert out["state"] == "done"
    assert out["note"] == "finished after a restart: the exit code is unknown; the terminal file was present"
    assert (d / "tiny" / "r2" / "measure.json").exists() and not part.exists()
    assert (d / "stages" / rec["id"] / "done").exists()
    assert sorted(Path(o["path"]).name for o in out["outputs"]) == ["loop.mp4", "measure.json"]


def test_reconcile_reads_a_refusal_and_a_cancel_from_the_files(
    settings: Settings, registered: tuple[Path, Json]
) -> None:
    d, _ = registered
    r = Runner(settings, FLAGS)
    rec = hand_record(
        d,
        "20261105-000003_render",
        "render",
        dead_pid(),
        d / "tiny" / "r3.part",
        d / "tiny" / "r3",
        "measure.json",
        settings,
    )
    (d / "stages" / rec["id"] / "log.txt").write_text("PROGRESS 1 9 frames\nFAILED: no prep for this plan\n")
    (d / "tiny" / "r3.part").mkdir(parents=True)
    assert r.reconcile(d, rec)["state"] == "refused"
    assert not (d / "tiny" / "r3.part").exists()  # a refusal keeps no .part folder (the phase B drive's defect 7)
    part = d / "tiny" / "r4.part"
    part.mkdir(parents=True)
    rec2 = hand_record(
        d,
        "20261105-000004_render",
        "render",
        dead_pid(),
        part,
        d / "tiny" / "r4",
        "measure.json",
        settings,
        state="cancelling",
    )
    out = r.reconcile(d, rec2)
    assert (out["state"], out["reason"]) == (
        "cancelled",
        "cancelled; the server restarted before the record was written",
    )
    assert not part.exists()


def test_reconcile_reattaches_a_live_child_and_finishes_it(settings: Settings, registered: tuple[Path, Json]) -> None:
    d, j = registered
    part = d / "tiny" / "live.part"
    rid = "20261105-000005_render"
    rec = hand_record(d, rid, "render", 0, part, d / "tiny" / "live", "measure.json", settings)
    with open(d / "stages" / rid / "log.txt", "ab") as logf:
        child = subprocess.Popen(
            [
                str(settings.python),
                "scripts/research/loop_seq.py",
                "render",
                "scripts/research/plans/loops/tiny_a1.json",
                "--out",
                rec["out_part"],
                "--set",
                f'in="{j["root"]}/in/tiny"',
                "--progress",
            ],
            cwd=str(settings.root),
            stdout=logf,
            stderr=subprocess.STDOUT,
            start_new_session=True,
            env={**os.environ, "FAKE_SLOW": "render=1.5"},
        )
    threading.Thread(target=child.wait, daemon=True).start()  # the dead server's child is reaped by launchd, not us
    rec["pid"] = child.pid
    write_json(d / "stages" / rid / "stage.json", rec)
    r = Runner(settings, FLAGS)
    assert r.reconcile(d, rec)["state"] == "running"
    assert (d.name, rid) in r.watching
    assert r.reconcile_all() == 1  # counted again, not re-attached twice
    out = wait_record(d, rid, timeout=20)
    assert out["state"] == "done"
    assert "finished after a restart" in out["note"]
    assert (d.name, rid) not in r.watching


def test_a_finished_render_is_never_overwritten(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    d, j = registered
    assert run(runner, d, j, "render", RENDER)["state"] == "done"
    n = len(records(d))
    with pytest.raises(StudioError, match=r"/tiny/c1 exists: choose another name") as e:
        runner.start_stage(d, j, stage_def("loop", "render"), RENDER)
    assert e.value.code == 409
    assert len(records(d)) == n  # the refused run left no record folder
    assert (
        run(runner, d, j, "render", {**RENDER, "draft": 480})["state"] == "done"
    )  # a draft of the same name is elsewhere
    assert (d / "drafts" / "tiny" / "c1" / "measure.json").exists()


def test_a_registration_rerun_moves_the_prep_aside_and_says_unchanged(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    d, j = registered
    first = records(d)[0]
    (d / "in" / "tiny" / "keys.jpg").write_bytes(b"the strip the pages link")
    again = run(runner, d, j, "registration", {"depth_maps": True})
    assert again["state"] == "done"
    prev = [p for p in (d / "in").iterdir() if p.name.startswith("tiny_prev_")]
    assert len(prev) == 1 and (prev[0] / "k0.png").exists()
    assert (d / "in" / "tiny" / "keys.jpg").read_bytes() == b"the strip the pages link"  # copied forward
    assert again["note"].startswith(f"the previous prep moved to {rel(prev[0], settings.root)}")
    assert again["unchanged_from"] == first["id"]  # k*.png and depth maps equal; prep.json's date differs


def test_two_registration_reruns_in_one_second_keep_both_previous_preps(
    runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Backlog T85: the second move met in/<seq>_prev_<stamp>, the wait thread raised and the record stayed running.
    Mutation: the free name's loop removed turns this red."""
    import reveal_studio.runner.process as process_mod

    d, j = registered
    monkeypatch.setattr(process_mod, "stamp", lambda: "20261226-120000")
    for _ in range(2):
        assert run(runner, d, j, "registration", {"depth_maps": True})["state"] == "done"
    prevs = sorted(p.name for p in (d / "in").glob("tiny_prev_*"))
    assert prevs == ["tiny_prev_20261226-120000", "tiny_prev_20261226-120000_2"]
    assert all((d / "in" / p / "prep.json").is_file() for p in (*prevs, "tiny"))


def test_the_registration_waits_while_another_record_runs(
    settings: Settings, runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    d, j = registered
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    rec = runner.start_stage(d, j, stage_def("loop", "render"), RENDER)
    try:
        with pytest.raises(StudioError, match=f"the registration waits: {rec['id']} still read the prep") as e:
            runner.start_stage(d, j, stage_def("loop", "registration"), {})
        assert e.value.code == 409
    finally:
        runner.cancel(d, rec["id"])


def test_a_readers_rerun_replaces_its_folder_and_lists_the_depth_maps(
    settings: Settings, runner: Runner, job: tuple[Path, Json]
) -> None:
    d, j = job
    assert run(runner, d, j, "registration")["state"] == "done"  # no depth maps: readers writes them beside the prep
    first = run(runner, d, j, "readers")
    assert first["state"] == "done"
    assert (d / "in" / "tiny" / "depth_k0.npy").exists()
    notes = [o for o in first["outputs"] if o.get("note")]
    assert sorted(Path(o["path"]).name for o in notes) == ["depth_k0.npy", "depth_k1.npy"]
    (d / "in" / "tiny" / "readers" / "stale.txt").write_text("from the previous run")
    second = run(runner, d, j, "readers")
    assert second["state"] == "done"
    assert not (d / "in" / "tiny" / "readers" / "stale.txt").exists()
    assert second["unchanged_from"] == first["id"]


def test_readers_is_refused_when_the_script_lacks_the_command(
    settings: Settings, registered: tuple[Path, Json]
) -> None:
    d, j = registered
    with pytest.raises(StudioError, match="has no readers command yet") as e:
        Runner(settings, ScriptFlags()).start_stage(d, j, stage_def("loop", "readers"), {})
    assert e.value.code == 501


def test_a_page_opens_a_round_and_keeps_the_previous_page(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    d, j = registered
    run(runner, d, j, "render", RENDER)
    p1 = run(runner, d, j, "page", {"title": "first"})
    assert p1["state"] == "done"
    r1 = wait_for(lambda: read_json(d / "rounds" / "1" / "round.json"))
    page = d / "index.html"
    assert r1["page_md5"] == md5_file(page) == (d / "page.md5").read_text().strip()
    assert (r1["candidates"], r1["record"], r1["grade"]) == (["c1"], p1["id"], None)
    assert (d / "rounds" / "1" / "index.html").read_bytes() == page.read_bytes()
    assert "<title>first</title>" in page.read_text()
    save_grade(d, {"round": 1, "text": "c1 is fine"})
    p2 = run(runner, d, j, "page", {})
    r2 = wait_for(lambda: read_json(d / "rounds" / "2" / "round.json"))
    assert (d / "stages" / p2["id"] / "previous_index.html").read_bytes() == (
        d / "rounds" / "1" / "index.html"
    ).read_bytes()
    assert p2["note"] == "the previous page is kept under its round and beside this record"
    assert "<title>tiny: round 2</title>" in page.read_text()  # the default title names the round
    assert r2["page_md5"] == md5_file(page)


def test_a_page_record_never_reads_done_before_its_round_exists(
    runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Backlog T134: the record was written done, then its outputs, then the round, so a reader in between saw a done
    page without a round, and a server that stopped there lost the round for good. Mutation: finalize calling
    after_done after the record's write turns this red (the held round's record reads done)."""
    import reveal_studio.runner.process as process_mod

    d, j = registered
    run(runner, d, j, "render", RENDER)
    gate, inside_round = threading.Event(), threading.Event()
    real = process_mod.open_round

    def held(*a: object, **k: object) -> Json:
        inside_round.set()
        gate.wait(20)
        return real(*a, **k)  # type: ignore[arg-type]  # 2026-12-26: the double passes its arguments on

    monkeypatch.setattr(process_mod, "open_round", held)
    rec = runner.start_stage(d, j, stage_def("loop", "page"), {})
    try:
        assert inside_round.wait(20)
        time.sleep(0.2)  # the old order wrote done and the outputs before the round was asked for
        tile = next(t for t in job_view(runner, d, j)["stages"] if t["name"] == "page")
        assert read_json(d / "stages" / rec["id"] / "stage.json")["state"] == tile["state"] == "running"
    finally:
        gate.set()
    assert wait_record(d, rec["id"])["state"] == "done"
    assert read_json(d / "rounds" / "1" / "round.json")["record"] == rec["id"]  # no wait: the round came first


def test_a_page_whose_round_does_not_open_is_failed_and_a_rerun_opens_it(
    runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A full disk while the round is written: the record says so and is no finished page. Mutation: the exception let
    out of finalize leaves the record running until the next poll; a record written done anyway has no round."""
    import reveal_studio.runner.process as process_mod

    d, j = registered
    run(runner, d, j, "render", RENDER)

    def full_disk(*a: object, **k: object) -> Json:
        raise OSError(28, "No space left on device")

    with monkeypatch.context() as m:
        m.setattr(process_mod, "open_round", full_disk)
        rec = run(runner, d, j, "page", {})
    assert rec["state"] == "failed" and rec["exit_code"] == 0
    assert rec["reason"].startswith("the page was written and its round did not open: OSError")
    assert not (d / "stages" / rec["id"] / "done").exists() and not (d / "rounds").exists()
    again = run(runner, d, j, "page", {})
    assert again["state"] == "done" and read_json(d / "rounds" / "1" / "round.json")["record"] == again["id"]


def test_a_poll_beside_the_wait_thread_never_calls_a_failed_stage_lost(
    runner: Runner, registered: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """With one server, the wait thread dropped the child from `procs` before it wrote the record; a poll in between
    read a running record without a child or a process and wrote "lost: the server restarted" (audit 2026-12-26, N1).
    Mutation: the pop moved back before finalize turns this red."""
    d, j = registered
    real, first = runner.finalize, threading.Event()

    def slow(d_: Path, rid: str, rc: int | None) -> Json | None:
        if rc is not None:  # the wait thread; a poll's reconcile passes None and is not held
            first.set()
            time.sleep(0.4)
        return real(d_, rid, rc)

    monkeypatch.setattr(runner, "finalize", slow)
    monkeypatch.setenv("FAKE_FAIL", "render")
    rec = runner.start_stage(d, j, stage_def("loop", "render"), RENDER)
    assert first.wait(20)
    job_view(runner, d, j)  # the page's 1 s poll
    out = wait_record(d, rec["id"])
    assert (out["state"], out["exit_code"], out["reason"]) == ("failed", 1, "RuntimeError: the fake render failed")
    wait_for(lambda: (d.name, rec["id"]) not in runner.procs)  # and the child is dropped once the record is written


def test_a_full_render_starts_over_an_ungraded_round_and_says_so(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    """Until 2026-12-27 this was a 409 (decision 5 of the editor's design note: "i have to tediouslty rank each round").
    Mutation: the refusal put back turns the first run red; the draft's early return dropped from ungraded_round gives
    the draft a warning; the rounds read without the ungraded mark gives the last run one."""
    d, j = registered
    write_json(
        d / "rounds" / "1" / "round.json",
        {"n": 1, "page_md5": "p", "candidates": [], "grade": None, "ungraded_by_his_word": None},
    )
    full = run(runner, d, j, "render", RENDER)
    assert full["state"] == "done"
    assert full["warnings"] == [{"text": "round 1 has no grade yet", "key": "chip.ungraded", "round": 1}]
    draft = run(runner, d, j, "render", {**RENDER, "draft": 480})
    assert (draft["state"], draft["warnings"]) == ("done", [])
    save_grade(d, {"round": 1, "ungraded_by_his_word": True, "words": "skip it"})
    after = run(runner, d, j, "render", {**RENDER, "name": "c2"})
    assert (after["state"], after["warnings"]) == ("done", [])


def test_a_render_with_the_same_mp4_says_unchanged(
    settings: Settings, runner: Runner, registered: tuple[Path, Json]
) -> None:
    d, j = registered
    c1 = run(runner, d, j, "render", RENDER)
    c2 = run(runner, d, j, "render", {**RENDER, "name": "c2"})
    assert c2["unchanged_from"] == c1["id"]
    plan = {**FROZEN_PLAN, "timeline": [{"key": 0, "hold": 5}, {"to": 1, "n": 3, "method": "rife"}]}
    save_plan(settings, d, j, "longer", plan, "frozen:tiny_a1")
    c3 = run(runner, d, j, "render", {"plan": "job:longer", "name": "c3"})
    assert c3["state"] == "done" and "unchanged_from" not in c3


@pytest.mark.parametrize(
    ("stage", "knobs", "code", "text"),
    [
        ("render", {"plan": "frozen:tiny_a1", "zoom": 2}, 400, "the render stage has no knob 'zoom'"),
        ("render", {"plan": "frozen:tiny_a1", "draft": "big"}, 400, "knob draft takes a int, not 'big'"),
        ("render", {"plan": "frozen:tiny_a1", "name": "a b"}, 400, "a render name is letters"),
        ("render", {"plan": "nothing"}, 400, "the plan is job:<name>"),
        ("plan", {}, 400, "the plan stage is not a process"),
    ],
)
def test_bad_knobs_are_refused_before_a_record_exists(
    runner: Runner, registered: tuple[Path, Json], stage: str, knobs: Json, code: int, text: str
) -> None:
    d, j = registered
    n = len(records(d))
    with pytest.raises(StudioError) as e:
        runner.start_stage(d, j, stage_def("loop", stage), knobs)
    assert (e.value.code, text in str(e.value)) == (code, True), str(e.value)
    assert len(records(d)) == n
    assert sorted(p.name for p in (d / "stages").iterdir()) == [r["id"] for r in records(d)]


def test_render_and_readers_need_a_prep_and_an_adopted_job_cannot_register(
    settings: Settings, runner: Runner, job: tuple[Path, Json]
) -> None:
    d, j = job
    for stage, knobs in (("render", RENDER), ("readers", {})):
        with pytest.raises(StudioError, match=r"registration first: no prep\.json") as e:
            runner.start_stage(d, j, stage_def("loop", stage), knobs)
        assert e.value.code == 409
    run_dir = settings.runs / "2026-11-04" / "old"
    write_json(run_dir / "in" / "older" / "prep.json", {"sources": []})
    adopted = create_job(settings, "loop", adopt="benchmarks/runs/2026-11-04/old", seq="older")
    ad = settings.runs / "2026-11-05" / "studio" / adopted["id"]
    with pytest.raises(StudioError, match="no raw stills to register") as e2:
        runner.start_stage(ad, adopted, stage_def("loop", "registration"), {})
    assert e2.value.code == 409


def test_coerce_types_bools_from_strings(
    runner: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    d, j = job
    rec = run(
        runner, d, j, "registration", {"depth_maps": "yes", "ecc_refine": "0", "min_inliers": "33", "bg_depth": "0.2"}
    )
    assert rec["knobs"]["depth_maps"] is True and rec["knobs"]["ecc_refine"] is False
    assert (rec["knobs"]["min_inliers"], rec["knobs"]["bg_depth"]) == (33, 0.2)
    assert "--ecc-refine" not in rec["argv"] and "--depth-maps" in rec["argv"]


def test_the_probe_reads_the_scripts_help(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    assert probe_script_flags(settings) == ScriptFlags(progress=True, frames=True, readers=True)
    monkeypatch.setenv("FAKE_NO_FLAGS", "1")
    assert probe_script_flags(settings) == ScriptFlags()
    monkeypatch.delenv("FAKE_NO_FLAGS")
    gone = Settings(**{**settings.__dict__, "python": settings.root / "no" / "python"})
    assert probe_script_flags(gone) == ScriptFlags()


def test_the_lock_admits_one_server_and_a_knowing_second(settings: Settings) -> None:
    fh = take_lock(settings, second=False)
    text = settings.lock_path.read_text()
    assert text.startswith(f"port {settings.port} pid {os.getpid()} since ")
    with pytest.raises(
        LockHeld, match=r"another studio holds .*\(port \d+ pid \d+ since .*\); stop it, or pass --second"
    ):
        take_lock(settings, second=False)
    fh2 = take_lock(settings, second=True)
    assert settings.lock_path.read_text() == text  # the second server keeps the first one's text
    fh2.close()
    fh.close()  # closing the handle drops the flock, as `serve` does at its end
    fh3 = take_lock(settings, second=False)
    fh3.close()


def test_two_starts_in_one_second_get_distinct_record_ids(runner: Runner, registered: tuple[Path, Json]) -> None:
    d, j = registered
    a = runner.start_stage(d, j, stage_def("loop", "render"), {**RENDER, "name": "x1", "draft": 480})
    b = runner.start_stage(d, j, stage_def("loop", "render"), {**RENDER, "name": "x2", "draft": 480})
    assert a["id"] != b["id"]
    for r in (a, b):
        assert wait_record(d, r["id"])["state"] == "done"


# ---------------------------------------------------------------- phase B's slice: any flow's script, the verdict

SET = K("set", "object", {}, "knob=value (JSON value); 'name.param' targets a transform's params", "--set")
OBJECT_STAGE: Json = {"name": "render", "knobs": [SET]}


def test_an_object_knob_becomes_one_set_flag_per_key_in_sorted_order() -> None:
    """The director's --set table rides one knob of type object. Mutation: the keys in the order the page sent them
    (two equal dicts then give two argv), or a value written with str() instead of JSON ("True", "[0.35, 0.97]" as a
    Python repr), turns this red."""
    knobs = coerce(
        OBJECT_STAGE, {"set": {"parallax_push": 2, "pane_becomes_view.window": [0.35, 0.97], "plate": False}}
    )
    assert flags_of(OBJECT_STAGE, knobs) == [
        "--set",
        "pane_becomes_view.window=[0.35, 0.97]",
        "--set",
        "parallax_push=2",
        "--set",
        "plate=false",
    ]
    assert coerce(OBJECT_STAGE, {"set": '{"sky.shape": "radial"}'})["set"] == {"sky.shape": "radial"}  # JSON text
    assert flags_of(OBJECT_STAGE, coerce(OBJECT_STAGE, {})) == []  # the empty default passes no flag
    a, b = coerce(OBJECT_STAGE, {}), coerce(OBJECT_STAGE, {})
    a["set"]["x"] = 1
    assert b["set"] == {} and SET["default"] == {}  # the default is copied, never shared between runs


@pytest.mark.parametrize("bad", [{"a.b.c": 1}, {"has space": 1}, [1, 2], "not json", '"text"', {"": 1}])
def test_an_object_knob_refuses_a_key_with_two_dots_or_a_non_object(bad: object) -> None:
    """director_render.py routes a --set key on its first dot; a second dot lands on a key nothing reads. Mutation:
    dropping the key check turns the first row red."""
    with pytest.raises(StudioError, match="knob set takes a object") as e:
        coerce(OBJECT_STAGE, {"set": bad})
    assert e.value.code == 400


def pair_job(settings: Settings, fixture_pair: str) -> tuple[Path, Json]:
    j = create_pair_job(settings, fixture=fixture_pair)
    return settings.root / j["root"], j


def test_the_verdict_runs_reveal_align_on_a_pair_job(settings: Settings, runner: Runner, fixture_pair: str) -> None:
    """The shared branch through the Runner on a pair job, its stage passed directly (the pair's stage list is empty
    in the slice; its argv is pinned in tests/test_pair_flow.py). Mutation: the record stamping loop_seq.py's md5, the
    verdict folder put under the run folder's renders, or the identity looked up in the loop's table (no "unchanged"
    on the rerun), turns this red."""
    d, j = pair_job(settings, fixture_pair)
    rec = wait_record(d, runner.start_stage(d, j, VERDICT_STAGE, {})["id"])
    assert (rec["state"], rec["exit_code"], rec["stage"], rec["argv"][1]) == ("done", 0, "verdict", "reveal.py")
    root = j["root"]
    assert rec["script_md5"] == md5_file(settings.reveal) != md5_file(settings.loop_seq)
    assert rec["inputs"] == [{"path": i["path"], "sha256": i["sha256"]} for i in j["inputs"]]
    assert (rec["out_final"], rec["terminal"]) == (f"{root}/verdict", "metrics.json")
    assert "metrics.json" in [Path(o["path"]).name for o in rec["outputs"]]
    assert (d / "verdict" / "metrics.json").is_file() and not (d / "verdict.part").exists()
    assert (d / "stages" / rec["id"] / "done").exists()
    again = wait_record(d, runner.start_stage(d, j, VERDICT_STAGE, {})["id"])
    # the identity comes from the shared stage: the two stills. Mutation: metrics.json there, whose random `id`
    # differs on every run (applied on 2026-12-26: this line went red)
    assert again["unchanged_from"] == rec["id"] and (d / "verdict" / "metrics.json").is_file()


def test_a_verdict_refusal_is_refused_with_reveals_failed_line(
    settings: Settings, runner: Runner, fixture_pair: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Exit 2 with a FAILED: line is a refusal: the photos share too little detail. Its work folder goes with it (the
    phase B drive's defect 7: ten job folders kept a verdict.part/). Mutation: reading exit 2 as a failure, or the
    refused branch keeping the .part folder, turns this red."""
    d, j = pair_job(settings, fixture_pair)
    monkeypatch.setenv("FAKE_REFUSE", "align")
    rec = wait_record(d, runner.start_stage(d, j, VERDICT_STAGE, {})["id"])
    assert (rec["state"], rec["exit_code"], rec["reason"]) == (
        "refused",
        2,
        "FAILED: the photos share too little detail",
    )
    assert not (d / "verdict").exists() and not (d / "verdict.part").exists()
    assert rec["note"] == "the .part folder was removed"
    monkeypatch.setenv("FAKE_REFUSE", "")
    monkeypatch.setenv("FAKE_FAIL", "align")
    rec2 = wait_record(d, runner.start_stage(d, j, VERDICT_STAGE, {})["id"])
    assert rec2["state"] == "failed" and rec2["exit_code"] == 1


def test_a_stage_whose_script_is_missing_is_refused_before_it_starts(
    settings: Settings, runner: Runner, job: tuple[Path, Json]
) -> None:
    """The record stamps the md5 of the script its own argv names. Mutation: hashing the script after the child
    started (a 500 and an orphan record folder) turns this red."""
    d, j = job
    settings.loop_seq.unlink()
    with pytest.raises(StudioError, match=r"^scripts/research/loop_seq\.py is missing: the registration stage") as e:
        runner.start_stage(d, j, stage_def("loop", "registration"), {})
    assert e.value.code == 409 and list((d / "stages").glob("*")) == []


TOOL = """import pathlib, sys, time
out = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
time.sleep(1.5)
out.mkdir(parents=True, exist_ok=True)
(out / "result.json").write_text("{}")
"""
"""A script of no flow (the record's argv[1] is tool.py): it sleeps, then writes its terminal file."""


def test_reconcile_reattaches_a_live_child_of_another_flows_script(
    settings: Settings, runner: Runner, fixture_pair: str
) -> None:
    """After a restart a live child of any script, not only loop_seq.py, is watched; before the slice it was marked
    lost and its .part folder removed while it still wrote (b_seams_research.md, key fact 2). Mutation: pid_alive
    looking for the loop script in the process's arguments marks this record lost and turns this red."""
    d, _j = pair_job(settings, fixture_pair)
    (settings.root / "tool.py").write_text(TOOL)
    rid = "20261105-000006_verdict"
    part = d / "tool.part"
    rec = hand_record(d, rid, "verdict", 0, part, d / "tool", "result.json", settings)
    rec["argv"] = [str(settings.python), "tool.py", "--out", rec["out_part"]]
    with open(d / "stages" / rid / "log.txt", "ab") as logf:
        child = subprocess.Popen(
            rec["argv"], cwd=str(settings.root), stdout=logf, stderr=subprocess.STDOUT, start_new_session=True
        )
    threading.Thread(target=child.wait, daemon=True).start()
    rec["pid"] = child.pid
    write_json(d / "stages" / rid / "stage.json", rec)
    r = Runner(settings, FLAGS)
    assert r.reconcile(d, rec)["state"] == "running" and (d.name, rid) in r.watching
    out = wait_record(d, rid, timeout=20)
    assert out["state"] == "done" and "finished after a restart" in out["note"]
    assert (d / "tool" / "result.json").is_file() and not part.exists()


def test_a_non_loop_flows_render_names_no_loop_plan_for_the_rulings(settings: Settings, fixture_pair: str) -> None:
    """Mutation: run_warnings resolving every render's plan in the loop's folder (a director plan then 404s before
    its script starts) turns this red."""
    j = create_director_job(settings, fixture_pair)
    d = settings.root / "benchmarks/runs/2026-11-05/studio" / j["id"]
    assert run_warnings(settings, d, "render", {"plan": "frozen:tiny_1_r1"}, "director") == []
    with pytest.raises(StudioError, match=r"no plan scripts/research/plans/loops/tiny_1_r1\.json"):
        run_warnings(settings, d, "render", {"plan": "frozen:tiny_1_r1"}, "loop")


def test_argv_for_routes_a_shared_stage_before_the_flow_module() -> None:
    """Mutation: the dispatcher asking the flow module first (the pair module then answers for the verdict) or a flow
    sent to another flow's module turns this red."""
    assert builder_of("pair", "verdict") is argv_common.ARGV["verdict"] is builder_of("director", "verdict")
    assert builder_of("loop", "render") is argv_loop.argv_for
    assert builder_of("pair", "render") is argv_pair.argv_for
    assert builder_of("director", "render") is argv_director.argv_for
    assert builder_of("align", "render") is argv_align.argv_for
    with pytest.raises(StudioError, match="no argv for the warp flow") as e:
        builder_of("warp", "render")
    assert e.value.code == 501


def test_a_stage_written_in_place_keeps_the_previous_file_beside_the_record(
    settings: Settings, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A script that writes its output in place (director_page.py writes run/index.html): the runner copies the
    existing file to <record>/previous_<name> before the run, removes and renames nothing, and the record says so.
    Red if start_stage removes an out_part that is the out_final, or if finalize copies the NEW file as the previous
    one (the copy must happen before the child runs)."""
    import reveal_studio.runner.process as process_mod

    d, j = job
    script = settings.root / "scripts/research/inplace.py"
    script.write_text("import sys, pathlib\npathlib.Path(sys.argv[1]).write_text('new page ' + sys.argv[2])\n")
    page = settings.root / j["root"] / "index.html"
    page.write_text("old page")

    def fake_argv(
        settings_: Settings, flags: ScriptFlags, stage: Json, d_: Path, job_: Json, knobs: Json, rec_dir: Path
    ):  # type: ignore[no-untyped-def]  # 2026-11-05: a test double of argv_for
        return (
            [str(settings_.python), "scripts/research/inplace.py", rel(page, settings_.root), rec_dir.name],
            page,
            page,
            [],
        )

    monkeypatch.setattr(process_mod, "argv_for", fake_argv)
    stage = {
        "name": "page",
        "title": "page",
        "kind": "script",
        "optional": False,
        "terminal": "index.html",
        "knobs": [],
        "what": "x",
    }
    runner = Runner(settings, FLAGS)
    rec = runner.start_stage(d, j, stage, {})
    rec = wait_record(d, rec["id"])
    assert rec["state"] == "done", rec
    assert rec["in_place"] is True and rec["previous"] == "previous_index.html"
    assert (d / "stages" / rec["id"] / "previous_index.html").read_text() == "old page"
    assert page.read_text() == "new page " + rec["id"]
    assert [o["path"] for o in rec["outputs"]] == [rel(page, settings.root)]
    # a second run keeps the first run's page as its previous copy
    rec2 = wait_record(d, runner.start_stage(d, j, stage, {})["id"])
    assert (d / "stages" / rec2["id"] / "previous_index.html").read_text() == "new page " + rec["id"]
    # a server that died while the script ran (no done marker): after a restart the page, newer than the record's
    # start, says the run finished (Fable review F5): done, and the page opens its round
    rec3 = runner.start_stage(d, j, stage, {})
    wait_record(d, rec3["id"])
    r = read_json(d / "stages" / rec3["id"] / "stage.json")
    r["state"] = "running"
    r["pid"] = dead_pid()
    write_json(d / "stages" / rec3["id"] / "stage.json", r)
    (d / "stages" / rec3["id"] / "done").unlink()
    n_rounds = len(list((d / "rounds").glob("*/round.json")))
    out = Runner(settings, FLAGS).reconcile(d, r)
    assert out["state"] == "done" and page.read_text() == "new page " + rec3["id"]
    assert len(list((d / "rounds").glob("*/round.json"))) == n_rounds + 1


def _in_place_page_record(d: Path, rid: str, settings: Settings, page: Path) -> Json:
    """A director page record as a server that died while director_page.py ran would have left it: in place (the
    out_part is the out_final, run/index.html), no done marker."""
    rec = hand_record(d, rid, "page", dead_pid(), page, page, "index.html", settings)
    rec.update(in_place=True, previous=None, knobs={"title": "", "notes": {}})
    write_json(d / "stages" / rid / "stage.json", rec)
    return rec


def test_an_in_place_record_after_a_restart_is_done_when_its_file_is_newer_than_its_start(
    settings: Settings, job: tuple[Path, Json]
) -> None:
    """Fable review F5: after a restart a gone page script's record reads its file's mtime against the record's start.
    Newer: the run wrote it, so done, and the round opens. Older: the previous run's page, so lost, the file kept. A
    done marker on disk means another server finishes the record: nothing is written and no second round opens.
    Mutation: the old rule (an in-place record after a restart is always lost) turns the first case red; dropping the
    done-marker return opens a second round in the third case."""
    d, j = job
    page = settings.root / j["root"] / "index.html"
    page.write_text("<html>the page</html>")
    rec = _in_place_page_record(d, "20261105-230001_page", settings, page)
    t0 = dt.datetime.fromisoformat(rec["started"]).timestamp()
    os.utime(page, (t0 + 1, t0 + 1))
    out = Runner(settings, FLAGS).reconcile(d, rec)
    assert (out["state"], out["exit_code"]) == ("done", None) and "finished after a restart" in out["note"]
    assert read_json(d / "rounds" / "1" / "round.json")["record"] == rec["id"]
    assert (page.parent / "page.md5").read_text().strip() == md5_file(page)
    # older than the record's start: the previous run's page; lost, and the file stays as it was
    rec2 = _in_place_page_record(d, "20261105-230002_page", settings, page)
    t2 = dt.datetime.fromisoformat(rec2["started"]).timestamp()
    os.utime(page, (t2 - 60, t2 - 60))
    out2 = Runner(settings, FLAGS).reconcile(d, rec2)
    assert out2["state"] == "lost" and page.read_text() == "<html>the page</html>"
    assert not (d / "rounds" / "2").exists()
    # another server wrote the done marker and writes the record next: this one writes nothing
    rec3 = _in_place_page_record(d, "20261105-230003_page", settings, page)
    t3 = dt.datetime.fromisoformat(rec3["started"]).timestamp()
    os.utime(page, (t3 + 1, t3 + 1))
    (d / "stages" / rec3["id"] / "done").write_text(now_iso())
    assert Runner(settings, FLAGS).reconcile(d, rec3)["state"] == "running"
    assert read_json(d / "stages" / rec3["id"] / "stage.json")["state"] == "running"
    assert not (d / "rounds" / "2").exists()


def test_a_second_server_never_writes_lost_over_a_record_another_server_finishes(
    settings: Settings, registered: tuple[Path, Json]
) -> None:
    """The phase B drive's defect 2 (backlog T88 at runtime): two servers watched one render; the first renamed the
    .part and wrote done, the second found no .part and wrote lost over it 2 ms later. Before writing lost, the
    second now looks for the terminal file in out_final, written after the record started, and re-reads the record.
    Mutation: dropping the out_final check (the second server writes lost) turns this red; the control, an out_final
    older than the record (a run that never finished), stays lost."""
    d, _ = registered
    final = d / "tiny" / "r6"
    rec = hand_record(
        d, "20261105-230004_render", "render", dead_pid(), d / "tiny" / "r6.part", final, "measure.json", settings
    )
    final.mkdir(parents=True)
    (final / "loop.mp4").write_bytes(b"whole")
    write_json(final / "measure.json", {"frames": 9})
    t0 = dt.datetime.fromisoformat(rec["started"]).timestamp()
    os.utime(final / "measure.json", (t0 + 1, t0 + 1))
    out = Runner(settings, FLAGS).reconcile(d, rec)
    assert out["state"] == "running"  # the other server's record stands: nothing is written here
    assert read_json(d / "stages" / rec["id"] / "stage.json") == rec
    assert (final / "loop.mp4").is_file()
    # the other server's write lands: the record is read back as it wrote it
    write_json(d / "stages" / rec["id"] / "stage.json", {**rec, "state": "done", "exit_code": 0})
    assert Runner(settings, FLAGS).reconcile(d, rec)["state"] == "done"
    # the control: a terminal file older than the record is an earlier run's, so the gone process's record is lost
    rec2 = hand_record(
        d,
        "20261105-230005_render",
        "render",
        dead_pid(),
        d / "tiny" / "r7.part",
        d / "tiny" / "r7",
        "measure.json",
        settings,
    )
    (d / "tiny" / "r7").mkdir(parents=True)
    write_json(d / "tiny" / "r7" / "measure.json", {"frames": 9})
    t2 = dt.datetime.fromisoformat(rec2["started"]).timestamp()
    os.utime(d / "tiny" / "r7" / "measure.json", (t2 - 60, t2 - 60))
    assert Runner(settings, FLAGS).reconcile(d, rec2)["state"] == "lost"


# ---------------------------------------------------------------- the server that runs a record (T88, T119, 2026-12-26)


@pytest.fixture
def other_server() -> Iterator[subprocess.Popen[bytes]]:
    """A live process that plays another studio server: a record names a server by its pid and its start."""
    p = subprocess.Popen(["sleep", "60"])
    yield p
    p.kill()
    p.wait()


def owned_record(d: Path, rid: str, settings: Settings, name: str, owner: tuple[int, str], pid: int = 0) -> Json:
    """A running render record that names its server, its stage's process gone unless `pid` says otherwise."""
    rec = hand_record(
        d,
        rid,
        "render",
        pid or dead_pid(),
        d / "tiny" / f"{name}.part",
        d / "tiny" / name,
        "measure.json",
        settings,
    )
    rec.update(server_pid=owner[0], server_started=owner[1])
    write_json(d / "stages" / rid / "stage.json", rec)
    return rec


def gone_server() -> tuple[int, str]:
    return (dead_pid(), "Thu Jan 1 00:00:00 1970")


def finished(folder: Path, rec: Json, after_s: float = 1) -> None:
    """The render's files as the script leaves them, `after_s` seconds after the record's start."""
    folder.mkdir(parents=True)
    (folder / "loop.mp4").write_bytes(b"whole")
    write_json(folder / "measure.json", {"frames": 9})
    t = dt.datetime.fromisoformat(rec["started"]).timestamp() + after_s
    os.utime(folder / "measure.json", (t, t))


def test_a_started_record_names_its_server(runner: Runner, registered: tuple[Path, Json]) -> None:
    """Mutation: the two keys dropped from start_stage's record (every server then takes every record over)."""
    d, _ = registered
    rec = records(d)[0]
    assert (rec["server_pid"], rec["server_started"]) == (os.getpid(), started_at(os.getpid())) == runner.me
    assert re.fullmatch(r"\w{3} \w{3} \d+ [\d:]{8} \d{4}", runner.me[1]) and started_at(dead_pid()) == ""


def test_a_live_servers_record_is_left_alone_until_that_server_is_gone(
    settings: Settings, registered: tuple[Path, Json], other_server: subprocess.Popen[bytes]
) -> None:
    """Backlog T88: a second server re-attached or finished the records of a live one. Mutation:
    _owned_elsewhere answering False finishes the record at the first poll and turns this red."""
    d, _ = registered
    rec = owned_record(d, "20261226-000001_render", settings, "o1", (other_server.pid, started_at(other_server.pid)))
    finished(d / "tiny" / "o1.part", rec)
    r = Runner(settings, FLAGS)
    assert r.reconcile_all() == 1 and r.reconcile(d, rec) == rec
    assert read_json(d / "stages" / rec["id"] / "stage.json") == rec and not r.watching
    assert (d / "tiny" / "o1.part").is_dir() and not (d / "stages" / rec["id"] / "done").exists()
    row = job_row(settings, d, r)
    assert row is not None and [x["id"] for x in row["running"]] == [rec["id"]]  # the rail still shows it running
    # a reused pid is another process: its start differs from the record's, so the server is gone
    reused = {**rec, "server_started": "Thu Jan 1 00:00:00 1970"}
    assert r._owned_elsewhere(rec) and not r._owned_elsewhere(reused)
    other_server.kill()
    other_server.wait()
    out = r.reconcile(d, rec)
    assert (out["state"], out["server_pid"]) == ("done", os.getpid()) and "finished after a restart" in out["note"]


def test_a_gone_servers_live_child_is_claimed_by_one_server_only(
    settings: Settings, registered: tuple[Path, Json], other_server: subprocess.Popen[bytes]
) -> None:
    """The server that takes a record over writes its name first, so a third one leaves it. Mutation: _claim returning
    the record without its write lets both servers watch the child."""
    d, _ = registered
    part = d / "tiny" / "o2.part"
    child = subprocess.Popen(
        [str(settings.python), "-c", "import time; time.sleep(60)", "scripts/research/loop_seq.py", str(part)],
        start_new_session=True,
    )
    try:
        rec = owned_record(d, "20261226-000002_render", settings, "o2", gone_server(), child.pid)
        rec["out_part"] = str(part)
        write_json(d / "stages" / rec["id"] / "stage.json", rec)
        first, third = Runner(settings, FLAGS), Runner(settings, FLAGS)
        first.me = (other_server.pid, started_at(other_server.pid))
        assert first.reconcile(d, rec)["state"] == "running" and (d.name, rec["id"]) in first.watching
        now = read_json(d / "stages" / rec["id"] / "stage.json")
        assert (now["server_pid"], now["server_started"]) == first.me
        assert third.reconcile(d, rec)["state"] == "running" and third.watching == set()
        assert third._claim(d, rec["id"]) is None  # nor when both found the server gone at once
    finally:
        child.kill()
        child.wait()
    assert wait_record(d, "20261226-000002_render")["state"] == "lost"


def test_a_gone_servers_renamed_output_is_done(settings: Settings, registered: tuple[Path, Json]) -> None:
    """Backlog T119: a server that stopped between its rename and its record left the record running for good, with or
    without the done marker. The control: an output older than the record is an earlier run's, so the record is lost.
    Mutation: the `moved` rule removed (lost over a finished render), or the marker's return kept for our own record."""
    d, _ = registered
    for k, marker in ((3, False), (4, True)):
        rec = owned_record(d, f"20261226-00000{k}_render", settings, f"o{k}", gone_server())
        finished(d / "tiny" / f"o{k}", rec)
        if marker:
            (d / "stages" / rec["id"] / "done").write_text(now_iso())
        out = Runner(settings, FLAGS).reconcile(d, rec)
        assert out["state"] == "done" and "the terminal file was present" in out["note"], marker
        assert sorted(Path(o["path"]).name for o in out["outputs"]) == ["loop.mp4", "measure.json"]
        assert (d / "stages" / rec["id"] / "done").is_file() and (d / "tiny" / f"o{k}" / "loop.mp4").is_file()
    old = owned_record(d, "20261226-000005_render", settings, "o5", gone_server())
    finished(d / "tiny" / "o5", old, after_s=-60)
    assert Runner(settings, FLAGS).reconcile(d, old)["state"] == "lost"


@pytest.mark.parametrize("opened", [False, True], ids=["before-the-round", "after-the-round"])
def test_a_page_whose_server_stopped_gets_one_round(
    settings: Settings, runner: Runner, registered: tuple[Path, Json], opened: bool
) -> None:
    """A server that stops after the page's done marker leaves the round unopened or opened: the server that takes the
    record over opens it in the first case only. Mutation: the `opened` check removed gives the page two rounds."""
    d, j = registered
    run(runner, d, j, "render", RENDER)
    rec = run(runner, d, j, "page", {})
    owner = gone_server()
    write_json(
        d / "stages" / rec["id"] / "stage.json",
        {**rec, "state": "running", "pid": dead_pid(), "server_pid": owner[0], "server_started": owner[1]},
    )
    if not opened:
        shutil.rmtree(d / "rounds")
    out = Runner(settings, FLAGS).reconcile(d, records(d)[-1])
    assert out["state"] == "done"
    assert [r["record"] for r in rounds(d)] == [rec["id"]]


# ---------------------------------------------------------------- the fix round of 2026-12-26 (c_review_studio.md)


def test_two_jobs_that_start_one_stage_in_one_second_keep_their_own_child(
    settings: Settings, stills: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Review F2: a record's id is <stamp>_<stage>, so two jobs share one. When the first one's run ended, the second
    one's child left `procs`, and the next poll re-attached it as if the server had restarted: a crashed run could
    then read "lost". Mutation: `procs` or `watching` keyed by the record's id alone turns this red."""
    monkeypatch.setattr(process, "stamp", lambda: "20261226-120000")
    r = Runner(settings, FLAGS)
    made = []
    for seq, slow in (("one", "0.2"), ("two", "2")):
        j = create_job(settings, "loop", folder=str(stills), seq=seq)
        d = settings.root / j["root"]
        monkeypatch.setenv("FAKE_SLOW", f"prep={slow}")
        monkeypatch.setenv("FAKE_FAIL", "prep" if seq == "two" else "")
        made.append((d, r.start_stage(d, j, stage_def("loop", "registration"), {})))
    (d1, rec1), (d2, rec2) = made
    assert rec1["id"] == rec2["id"] and len(r.procs) == 2
    assert wait_record(d1, rec1["id"])["state"] == "done"
    wait_for(lambda: (d1.name, rec1["id"]) not in r.procs)
    assert (d2.name, rec2["id"]) in r.procs and r.reconcile(d2, rec2)["state"] == "running" and not r.watching
    out = wait_record(d2, rec2["id"])
    assert (out["state"], out["exit_code"]) == ("failed", 1)


@pytest.mark.parametrize(("flow", "stage", "key"), [("align", "render", "style"), ("pair", "render", "preset")])
def test_a_value_outside_a_closed_set_is_refused(flow: str, stage: str, key: str) -> None:
    """Review N3: it reached the tool and ended as a failed record with argparse's usage line. Mutation: the check
    dropped from `coerce` turns this red."""
    s = stage_def(flow, stage)
    choices = next(k["choices"] for k in s["knobs"] if k["key"] == key)
    assert coerce(s, {key: choices[-1]})[key] == choices[-1]
    with pytest.raises(StudioError, match=f"{key} is one of") as e:
        coerce(s, {key: "$(id)"})
    assert e.value.code == 400
