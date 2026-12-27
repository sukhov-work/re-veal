"""A chain of runs from one press (runner/chain.py) and its choosers (runner/choosers.py): the first cut of every flow,
what ends a chain, a restart in the middle, and the starter plan against the page's own.

A restart is played as tests/test_runner.py plays it: another Runner on the same folder, over files a server that died
would have left. Mutations applied to a copy on 2026-12-27 are named in the report e_f1_changes_chain.md."""

from __future__ import annotations

import json
import os
import re
import subprocess
import threading
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_director_job, create_job, find_job
from reveal_studio.runner import chain, choosers, first_cut
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner, started_at
from reveal_studio.views import job as job_module
from reveal_studio.views.job import job_row, job_view

from .conftest import FLAGS, FROZEN_PLAN, PAIR, Client, run, wait_for, wait_record, write_stills
from .test_director_flow import R12, write_director_pair
from .test_runner import dead_pid, hand_record

Job = tuple[Path, Json]
ENDED = ("done", "failed", "cancelled")

STARTER = {
    2: '{"seq":"tiny","title":"starter: holds of 12, 8 in-betweens each way","timeline":[{"key":0,"hold":12},'
    '{"to":1,"n":8,"method":"rife","ease":"sine"},{"key":1,"hold":12},{"to":0,"n":8,"method":"rife","ease":"sine"}]}',
    5: '{"seq":"tiny","title":"starter: one motion through the 5 stills and back, 40 in-betweens","timeline":'
    '[{"key":0,"hold":12},{"to":0,"through":[1,2,3,4],"n":40,"method":"rife","ease":"linear","soft":0.5,'
    '"knot_margin":0.04}]}',
}
"""JSON.stringify of js/plan.js starterPlan for a job of 2 and of 5 stills, printed by node on 2026-12-27."""


def cut(runner: Runner, at: Job, **body: Any) -> Json:
    return chain.start_chain(runner, *at, {"kind": "first_cut", **body})


def ended(d: Path, timeout: float = 30) -> Json:
    """The chain once it has ended; it is read from its file, so nothing here moves it."""
    c: Json = wait_for(lambda: (c := chain.read_chain(d)) and c["state"] in ENDED and c, timeout)
    return c


def walk(c: Json) -> list[tuple[str, str]]:
    return [(s["stage"], s["state"]) for s in c["steps"]]


# ---------------------------------------------------------------- the starter plan


@pytest.mark.parametrize("n", [2, 5])
def test_the_starter_plan_is_the_pages_own(n: int) -> None:
    """The same bytes, key order included. Mutation: any number of the recipe, or a key moved."""
    got = json.dumps(choosers.starter_plan("tiny", n), separators=(",", ":"))
    assert got == STARTER[n]


# ---------------------------------------------------------------- a first cut


def test_a_first_cut_of_a_new_loop_needs_no_press(settings: Settings, runner: Runner, job: Job) -> None:
    """Acceptance: registration, a first plan by recipe and a 480 draft, then `done`. Mutation: advance not called after
    finalize (the chain stops at its first step), the plan step run as a process, or the draft's size left out."""
    d, j = job
    c = cut(runner, job)
    assert (c["kind"], c["state"], c["cursor"], c["caps"]) == ("first_cut", "running", 0, {"looks": 2, "usd": 1.0})
    assert walk(c) == [("registration", "running"), ("plan", "waiting"), ("render", "waiting")]
    c = ended(d)
    assert (c["state"], c["stopped"], c["cursor"]) == ("done", None, 3), c
    assert walk(c) == [("registration", "done"), ("plan", "done"), ("render", "done")]
    recs = records(d)
    assert [r["id"] for r in recs] == [c["steps"][0]["record"], c["steps"][2]["record"]]
    assert all(r["state"] == "done" and r["chain"] == c["id"] for r in recs)
    assert c["steps"][1]["record"] is None and c["steps"][1]["knobs"] == {"plan": "job:two_poses"}
    assert c["steps"][2]["knobs"] == recs[1]["knobs"] == {"plan": "job:two_poses", "name": "", "draft": 480, "fps": 25}
    saved = read_json(d / "plans" / "two_poses.json")
    assert (saved["seq"], [s.get("hold") or s["n"] for s in saved["timeline"]]) == ("tiny", [9, 8, 9, 8])
    notes = [s["note"] for s in c["steps"]]
    assert notes[0] == "The registration with the settings it starts from."
    assert re.fullmatch(r"Two poses, gentle: 2 stills, lined up on \d+ matched points or more\.", notes[1]), notes[1]
    assert notes[2] == "A 480 px draft of the plan two_poses with the settings it starts from."
    assert (saved["provenance"]["author"], saved["provenance"]["words"]) == ("generator", notes[1])
    assert (d / "drafts" / "tiny" / "two_poses" / "loop.mp4").is_file()
    v = job_view(runner, d, j)
    assert v["chain"] == c and v["work"]["base"]["plan"] == "job:two_poses"


def test_a_plan_without_a_recipe_is_the_playbooks_start(
    runner: Runner, job: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The start of before 2026-12-27, where no recipe fits the stills: its plan, its author and its note. Mutation: a
    chain that ends there, or a plan saved without its words."""
    monkeypatch.setattr(first_cut, "choose", lambda *_: [])
    cut(runner, job)
    c = ended(job[0])
    assert c["state"] == "done" and c["steps"][1]["knobs"] == {"plan": "job:starter"}
    assert c["steps"][1]["note"] == "The playbook's first plan for 2 stills: holds of 12, 8 in-betweens each way."
    saved = read_json(job[0] / "plans" / "starter.json")
    assert {k: saved[k] for k in ("seq", "title", "timeline")} == json.loads(STARTER[2])
    assert (saved["provenance"]["author"], saved["provenance"]["words"]) == (
        "generator",
        "starter: the playbook's first recipe for 2 stills",
    )


def test_a_second_first_cut_passes_over_what_is_there(settings: Settings, runner: Runner, registered: Job) -> None:
    """The steps from the first not-done one; the pending changes come along. Mutation: the registration run again, a
    second starter plan, or the defaults without the changes that wait (they would be gone and in no record)."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    change = {"target": "plan", "path": "/timeline/1/n", "from": 2, "to": 6}
    wk.add_changes(settings, d, j, {"changes": [change]}, coerce)
    c = cut(runner, registered)
    assert walk(c) == [("registration", "skipped"), ("plan", "skipped"), ("render", "running")] and c["cursor"] == 2
    c = ended(d)
    assert c["state"] == "done" and c["steps"][2]["note"] == "A 480 px draft of the plan mine_v2 with your 1 change."
    assert read_json(d / "plans" / "mine_v2.json")["timeline"][1]["n"] == 6 and wk.read_work(d)["pending"] == []
    assert [r["stage"] for r in records(d)] == ["registration", "render"]


def test_a_first_cut_in_every_flow(settings: Settings, runner: Runner, root: Path) -> None:
    """Mutation: a director render without the pair's newest plan (a 400), an align export asked for a draft size, or
    a second export under the first one's name (a 409). The pair flow's chain is in tests/test_first_cut.py: the fake
    reads every pair as unrelated, and no preset is made of one."""
    write_director_pair(root)
    j = create_director_job(settings, PAIR)
    director = find_job(settings, j["id"]), j
    align = create_job(settings, "align", fixture=PAIR)
    for at, first in (
        (director, [("resolve", "done")]),
        ((find_job(settings, align["id"]), align), [("align", "done"), ("align", "skipped")]),
    ):
        cut(runner, at)
        c = ended(at[0])
        assert (c["state"], walk(c)) == ("done", [*first, ("render", "done")]), c["stopped"]
        assert c["steps"][-1]["knobs"].get("draft") == (None if at[1]["flow"] == "align" else 480)
        cut(runner, at)
        again = ended(at[0])
        assert walk(again) == [*((s, "skipped") for s, _ in first), ("render", "done")], again["stopped"]
    assert c["steps"][-1]["knobs"]["style"] == "wipe"
    last = records(director[0])[-1]
    assert (last["knobs"]["plan"], last["knobs"]["name"]) == (f"frozen:{R12}", "v2")


# ---------------------------------------------------------------- what ends it


def test_a_failing_stage_ends_the_chain_with_the_reason(
    runner: Runner, job: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Acceptance. Mutation: a failed record read as done, or the steps after it left waiting."""
    monkeypatch.setenv("FAKE_FAIL", "render")
    cut(runner, job)
    c = ended(job[0])
    assert c["state"] == "failed" and c["stopped"] == "the step render failed: RuntimeError: the fake render failed"
    assert walk(c) == [("registration", "done"), ("plan", "done"), ("render", "failed")] and c["ended"]
    monkeypatch.setenv("FAKE_FAIL", "")
    monkeypatch.setenv("FAKE_REFUSE", "prep")
    other = create_job(runner.settings, "loop", folder=str(write_stills(job[0].parent / "s")), seq="other")
    cut(runner, (runner.settings.root / other["root"], other))
    c = ended(runner.settings.root / other["root"])
    assert walk(c) == [("registration", "failed"), ("plan", "skipped"), ("render", "skipped")]
    assert c["stopped"] == "the step registration refused: FAILED: the fake prep refuses this input"


def test_a_step_that_cannot_start_ends_the_chain(
    settings: Settings, runner: Runner, job: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A refusal and a defect alike, from the thread that ends the run before it. Mutation: the exception let out of
    _begin ends that thread and leaves the chain running for good."""
    settings.loop_seq.rename(settings.loop_seq.with_suffix(".gone"))
    c = cut(runner, job)
    assert c["state"] == "failed" and c["stopped"].startswith("the step registration did not start: scripts/research/")
    settings.loop_seq.with_suffix(".gone").rename(settings.loop_seq)

    def broken(*_: Any) -> Any:
        raise KeyError("a defect")

    monkeypatch.setitem(choosers.CHOOSERS, "loop_starter_plan", broken)
    cut(runner, job)
    c = ended(job[0])
    assert (c["state"], c["stopped"]) == ("failed", "the step plan did not start: KeyError: 'a defect'")
    assert records(job[0])[-1]["state"] == "done"


UNFIT = '"method": "sift+magsac" + (" + lock" if wins else ""),'


def test_a_still_that_no_fit_held_stops_the_chain(settings: Settings, runner: Runner, job: Job) -> None:
    """His job of 2026-11-08: the registration read `done` over `method: identity`, `trusted: false`. The chain stops
    there, and a second one stops too, though the registration is done. Mutation: the rule read after a run only (the
    second chain then renders over the bad still), or `identity` compared without `trusted`."""
    d, _ = job
    text = settings.loop_seq.read_text()
    assert UNFIT in text and text.count('"trusted": True,\n        }') == 1
    bad = text.replace(UNFIT, '"method": "identity",')
    bad = bad.replace('"trusted": True,\n        }', '"trusted": False,\n        }')
    settings.loop_seq.write_text(bad)
    cut(runner, job)
    c = ended(d)
    assert c["state"] == "failed" and c["stopped"].startswith("Still 1, IMG_0002.jpg, did not line up with the others")
    assert walk(c) == [("registration", "done"), ("plan", "skipped"), ("render", "skipped")]
    assert not (d / "plans").exists() and len(c["stopped"].split()) <= 40
    c = cut(runner, job)
    assert c["state"] == "failed" and c["stopped"].startswith("Still 1, IMG_0002.jpg,")
    assert walk(c)[0] == ("registration", "skipped") and len(records(d)) == 1
    # a still that a cut joins is not registered on purpose, and a trusted one is no fault
    prep = read_json(d / "in" / "tiny" / "prep.json")
    for method, trusted in (("cut (identity, excluded from the crop)", False), ("identity", True)):
        prep["frames"][1] |= {"method": method, "trusted": trusted}
        write_json(d / "in" / "tiny" / "prep.json", prep)
        assert choosers.not_lined_up(runner, job[1]) is None, method


def test_a_choosers_stop_ends_the_chain_well_or_badly(
    runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The hook of builder B1's rounds: READY ends a chain `done`, and the steps follow the caps. Mutation: every stop
    read as a failure, or the kind's function called without the caps."""
    for stop, state in ((choosers.Stop("the clip is READY", done=True), "done"), (choosers.Stop("no"), "failed")):
        monkeypatch.setitem(choosers.CHOOSERS, "loop_starter_plan", lambda *_, stop=stop: stop)
        c = cut(runner, registered)
        assert (c["state"], c["stopped"]) == (state, stop.reason)
        assert walk(c) == [("registration", "skipped"), ("plan", "skipped"), ("render", "skipped")]
    rounds = [chain.step("plan", "loop_starter_plan") for _ in range(9)]
    monkeypatch.setitem(chain.KINDS, "improve", lambda r, d, j, caps: rounds[: caps["looks"]])
    c = chain.start_chain(runner, *registered, {"kind": "improve", "caps": {"looks": 3}})
    assert (c["kind"], len(c["steps"]), c["state"]) == ("improve", 3, "failed")


def test_a_cancel_ends_the_chain_and_stops_its_run(
    runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Acceptance. Mutation: the run stopped before the chain is written (its end then starts the next step), or the
    chain ended and the run left alive."""
    d, _ = registered
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    c = cut(runner, registered)
    rid = c["steps"][2]["record"]
    assert rid and read_json(d / "stages" / rid / "stage.json")["state"] == "running"
    with pytest.raises(StudioError, match="a chain of this job is running already") as e:
        cut(runner, registered)
    assert e.value.code == 409
    out = chain.cancel_chain(runner, d)
    assert (out["state"], out["stopped"]) == ("cancelled", "cancelled by you")
    rec = read_json(d / "stages" / rid / "stage.json")
    assert rec["state"] == "cancelled" and not runner.pid_alive(rec["pid"])
    assert chain.read_chain(d) == out and walk(out)[2] == ("render", "failed")
    with pytest.raises(StudioError, match="no chain of this job is running"):
        chain.cancel_chain(runner, d)


def test_cancelling_the_run_itself_cancels_its_chain(
    runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The strip's own cancel button. Mutation: a cancelled record read as a failure."""
    d, _ = registered
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    c = cut(runner, registered)
    runner.cancel(d, c["steps"][2]["record"])
    c = ended(d)
    assert (c["state"], c["stopped"]) == ("cancelled", "you stopped the step render")


@pytest.mark.parametrize(
    ("body", "code", "says"),
    [
        ({"kind": "polish"}, 400, "a chain is one of ['first_cut', 'improve', 'apply', 'full']"),
        ({}, 400, "a chain is one of"),
        ({"kind": "improve"}, 409, "there is no clip to improve yet"),  # its rounds: tests/test_proposals.py
        ({"kind": "first_cut", "caps": {"looks": 0}}, 400, "looks is a whole number from 1 to 5, not 0"),
        ({"kind": "first_cut", "caps": {"usd": "one"}}, 400, "usd is an amount above 0"),
        ({"kind": "first_cut", "caps": {"hours": 1}}, 400, "caps is {looks, usd}"),
    ],
)
def test_an_unknown_kind_and_a_bad_cap_are_refused(runner: Runner, job: Job, body: Json, code: int, says: str) -> None:
    """Mutation: a kind looked up without a check (a 500), or the caps stored as they came."""
    with pytest.raises(StudioError) as e:
        chain.start_chain(runner, *job, body)
    assert (e.value.code, says in str(e.value)) == (code, True), str(e.value)
    assert chain.read_chain(job[0]) is None


# ---------------------------------------------------------------- a restart in the middle


def left_chain(d: Path, runner: Runner, record: str | None, owner: tuple[int, str] | None = None) -> Json:
    """The chain of a registered job as a server that died would have left it, its render step running."""
    c: Json = {
        "id": "chain_20261227-000000", "kind": "first_cut", "state": "running", "cursor": 2, "caps": dict(chain.CAPS),
        "stopped": None, "at": "2026-12-27T00:00:00.000", "ended": None,
        "steps": [
            chain.step("registration", "defaults", done=True),
            chain.step("plan", "loop_starter_plan", done=True),
            {**chain.step("render", "defaults", {"draft": 480}), "record": record, "state": "running"},
        ],
    }  # fmt: skip
    c["server_pid"], c["server_started"] = owner or (dead_pid(), "Thu Jan 1 00:00:00 1970")
    write_json(d / chain.FILE, c)
    return c


@pytest.mark.parametrize("whole", [True, False], ids=["the run had finished", "the run was cut"])
def test_a_restart_ends_the_chain_done_or_failed(settings: Settings, registered: Job, whole: bool) -> None:
    """Acceptance: never `running`. The rail's poll reconciles the record by finalize itself, with neither a wait thread
    nor a watch. Mutation: reconcile without advance_chain leaves the chain running until somebody opens the job."""
    d, _ = registered
    part = d / "drafts" / "tiny" / "x.part"
    part.mkdir(parents=True)
    if whole:
        (part / "loop.mp4").write_bytes(b"whole")
        write_json(part / "measure.json", {"frames": 9, "md5_mp4": "x"})
    rid = "20261227-000001_render"
    hand_record(d, rid, "render", dead_pid(), part, part.with_name("x"), "measure.json", settings)
    left_chain(d, Runner(settings, FLAGS), rid)
    assert job_row(settings, d, Runner(settings, FLAGS)) is not None
    c = chain.read_chain(d)
    assert c is not None and (c["state"], c["stopped"]) == (
        ("done", None) if whole else ("failed", "the server restarted and the run was lost")
    )
    assert c["server_pid"] == os.getpid()


def test_a_server_that_stopped_after_the_record_leaves_no_running_chain(settings: Settings, registered: Job) -> None:
    """The record is done and nobody moved the chain: no record is left to reconcile. Mutation: reconcile_all looking at
    the running records only."""
    d, _ = registered
    left_chain(d, Runner(settings, FLAGS), records(d)[0]["id"])
    assert Runner(settings, FLAGS).reconcile_all() == 0
    assert (chain.read_chain(d) or {})["state"] == "done"


def test_a_restart_goes_on_from_the_cursor(settings: Settings, job: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """The registration's child outlives its server: the next server watches it and starts the plan and the draft.
    Mutation: _watch_pid without advance_chain."""
    d, j = job
    prep = d / "in" / "tiny"
    rid = "20261227-000002_registration"
    part = prep.with_name("tiny.part")
    rec = hand_record(d, rid, "registration", 0, part, prep, "prep.json", settings)
    argv = [str(settings.python), "scripts/research/loop_seq.py", "prep", f"{j['root']}/raw/tiny", "--out"]
    child = subprocess.Popen(
        [*argv, rec["out_part"]],
        cwd=str(settings.root),
        start_new_session=True,
        env={**os.environ, "FAKE_SLOW": "prep=1.2"},
    )
    threading.Thread(target=child.wait, daemon=True).start()
    write_json(d / "stages" / rid / "stage.json", {**rec, "pid": child.pid})
    c = left_chain(d, Runner(settings, FLAGS), None)
    c["cursor"] = 0
    c["steps"][0] |= {"record": rid, "state": "running", "note": ""}
    c["steps"][1] |= {"state": "waiting", "note": ""}
    c["steps"][2] |= {"state": "waiting"}
    write_json(d / chain.FILE, c)
    second = Runner(settings, FLAGS)
    second.reconcile_all()
    assert (chain.read_chain(d) or {})["state"] == "running"
    c = ended(d)
    assert c["state"] == "done" and walk(c) == [("registration", "done"), ("plan", "done"), ("render", "done")], c


def test_a_second_runner_on_the_same_folder_starts_no_step_twice(
    settings: Settings, runner: Runner, job: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two runners see each run end. Mutation: the chain's lock removed, or the cursor moved by whoever comes: one of
    the steps then has two records."""
    d, j = job
    monkeypatch.setenv("FAKE_SLOW", "prep=0.6,render=0.6")
    cut(runner, job)
    second = Runner(settings, FLAGS)
    second.reconcile_all()

    def polled() -> Json | None:
        v = job_view(second, d, j)
        return v if v["chain"]["state"] in ENDED else None

    assert wait_for(polled)["chain"]["state"] == "done"
    assert [r["stage"] for r in records(d)] == ["registration", "render"]


def test_a_run_started_before_the_chain_was_written_is_found_again(
    settings: Settings, runner: Runner, registered: Job
) -> None:
    """A server stopped between the start and the chain's write. The record names its chain. Mutation: the step begun
    again leaves two drafts from one press; a step with no such run is begun."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    rec = run(runner, d, j, "render", {"plan": "job:mine", "draft": 480})
    left = left_chain(d, runner, None)
    write_json(d / "stages" / rec["id"] / "stage.json", {**rec, "chain": left["id"]})
    c = Runner(settings, FLAGS).advance_chain(d)
    assert c is not None and (c["state"], c["steps"][2]["record"]) == ("done", rec["id"])
    left_chain(d, runner, None)
    write_json(d / "stages" / rec["id"] / "stage.json", rec)  # a run of nobody's chain
    third = Runner(settings, FLAGS)
    third.advance_chain(d)
    c = ended(d)
    assert c["state"] == "done" and c["steps"][2]["record"] not in (None, rec["id"])


def test_a_chain_of_a_live_server_is_only_read(settings: Settings, registered: Job) -> None:
    """Backlog T88's rule for a chain. Mutation: ownership not asked lets a second server start the next step."""
    d, j = registered
    save_plan(settings, d, j, "mine", FROZEN_PLAN)
    other = subprocess.Popen(["sleep", "60"])
    try:
        left = left_chain(d, Runner(settings, FLAGS), None, (other.pid, started_at(other.pid)))
        r = Runner(settings, FLAGS)
        assert r.advance_chain(d) == left == chain.read_chain(d)
        assert r.reconcile_all() == 0 and len(records(d)) == 1
    finally:
        other.kill()
        other.wait()
    r.advance_chain(d)
    assert ended(d)["state"] == "done" and len(records(d)) == 2


def test_a_view_reads_the_chain_before_what_the_chain_makes(
    runner: Runner, registered: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A view that says `done` holds the draft: on 2026-12-27, at a load of 66, one did not. Mutation: the chain read
    where its key is written, after the candidates."""
    read: list[str] = []

    def spy(name: str, real: Any) -> Any:
        return lambda *a: (read.append(name), real(*a))[1]

    monkeypatch.setattr(runner, "advance_chain", spy("chain", runner.advance_chain))
    monkeypatch.setattr(job_module, "candidates", spy("candidates", job_module.candidates))
    job_view(runner, *registered)
    assert read[:2] == ["chain", "candidates"]


def test_a_chain_over_http(client: Client, stills: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The chain rides on the job view the page polls. Mutation: a route or the view's key left out."""
    code, made, _ = client.post("/api/jobs", {"flow": "loop", "folder": str(stills), "seq": "tiny"})
    assert code == 201
    base = f"/api/jobs/{made['id']}"
    assert client.get(base)[1]["chain"] is None
    code, c, _ = client.post(f"{base}/chain", {"kind": "first_cut", "caps": {"usd": 2}})
    assert code == 202 and c["caps"] == {"looks": 2, "usd": 2}
    v = wait_for(lambda: (v := client.get(base)[1])["chain"]["state"] in ENDED and v)
    assert v["chain"]["state"] == "done" and [x["kind"] for x in v["candidates"]] == ["draft"]
    monkeypatch.setenv("FAKE_SLOW", "render=30")
    assert client.post(f"{base}/chain", {"kind": "first_cut"})[0] == 202
    code, c, _ = client.post(f"{base}/chain/cancel")
    assert (code, c["state"]) == (200, "cancelled")
    assert client.post(f"{base}/chain", {"kind": "polish"})[0] == 400


def test_wait_record_sees_a_chains_runs_whole(runner: Runner, job: Job) -> None:
    """The next step starts once the run before it has its md5s on disk. Mutation: advance called before the child
    leaves `procs`, or on a record whose outputs are not written yet."""
    d, _ = job
    cut(runner, job)
    ended(d)
    first, second = records(d)
    assert first["outputs"] and second["started"] >= first["ended"] and wait_record(d, second["id"])["outputs"]
