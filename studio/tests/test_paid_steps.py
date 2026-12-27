"""A step that costs money starts on his press only (the main thread's rulings 1 and 2 of 2026-12-27; the Fable review's
F1 and F5). The first test plays the review's two scenarios with real servers over HTTP and uses no name that commit
a337c86 lacks: it is red there, where the second server ran the looks that were left."""

from __future__ import annotations

import subprocess
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs.records import records
from reveal_studio.runner import chain
from reveal_studio.runner.first_cut import step
from reveal_studio.runner.process import Runner, started_at
from reveal_studio.server.app import App, StudioServer
from reveal_studio.views.job import job_view

from .conftest import FLAGS, Client, fake_claude, run, wait_for
from .test_runner import dead_pid
from .test_two_servers import Server

Job = tuple[Path, Json]
ENDED = ("done", "failed", "cancelled", "paused")


def looks(d: Path) -> list[Json]:
    return [r for r in records(d) if r["stage"] == "look"]


def ended(d: Path) -> Json:
    c: Json = wait_for(lambda: (c := read_json(d / "chain.json")) and c["state"] in ENDED and c, 40)
    return c


@pytest.fixture
def looker(with_claude: Settings) -> Runner:
    return Runner(with_claude, FLAGS)


@pytest.fixture
def drafted(looker: Runner, registered: Job) -> Job:
    """A loop with a draft: what the rounds start from."""
    run(looker, *registered, "render", {"plan": "frozen:tiny_a1", "draft": 480})
    return registered


@pytest.fixture
def seen(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("FAKE_CLAUDE", "ready=9")  # a proposal per look, and never READY


def left_rounds(d: Path, at: int, **over: Any) -> Json:
    """The rounds of three looks as a server that is gone would have left them, the cursor on step `at`."""
    c: Json = {
        **{"id": "chain_20261227-000000", "kind": "improve", "state": "running", "cursor": at},
        **{"caps": {"looks": 3, "usd": 1.0}, "stopped": None, "at": "2026-12-27T00:00:00.000", "ended": None},
        "given": {},
        "ways": [],
    }
    steps = [step("look", "next_look")]
    steps += [step("render", "next_change", {"draft": 480}), step("look", "next_look")] * 2
    c["steps"] = [{**s, "state": "done" if i < at else s["state"]} for i, s in enumerate(steps)]
    c["server_pid"], c["server_started"] = dead_pid(), "Thu Jan 1 00:00:00 1970"
    c |= {"pressed": [c["server_pid"], c["server_started"]], **over}
    write_json(d / "chain.json", c)
    return c


@pytest.mark.parametrize("second_first", [True, False], ids=["another live server", "a restart"])
def test_no_look_starts_in_a_server_where_he_pressed_nothing(
    settings: Settings, drafted: Job, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, second_first: bool
) -> None:
    """He presses in one server, which stops during the first of three looks. The other one, up all along or started
    after, finishes that look and the draft, which cost nothing more, and starts none. Mutation: the pause before a
    look left out."""
    d, j = drafted
    monkeypatch.setenv("REVEAL_STUDIO_CLAUDE", str(fake_claude(tmp_path)))
    monkeypatch.setenv("FAKE_CLAUDE", "ready=9")
    servers = [Server(settings, tmp_path, "pressed")]
    try:
        if second_first:
            servers.append(Server(settings, tmp_path, "other"))
        body = {"kind": "improve", "caps": {"looks": 3, "usd": 0.5}}
        code, c, _ = servers[0].client.post(f"/api/jobs/{j['id']}/chain", body)
        assert code == 202, c
        wait_for(lambda: looks(d))
        servers[0].stop()
        if not second_first:
            servers.append(Server(settings, tmp_path, "other"))
        other = servers[1]
        until = time.time() + 12
        while time.time() < until and (read_json(d / "chain.json") or {})["state"] == "running":
            assert other.client.get("/api/jobs")[0] == 200  # what every open page asks for, every few seconds
            other.client.get(f"/api/jobs/{j['id']}")
            time.sleep(0.2)
        time.sleep(1.5)
        assert len(looks(d)) == 1, [(r["id"], r["server_pid"], r["state"]) for r in looks(d)]
        c = read_json(d / "chain.json")
        assert (c["state"], c["left"]) == ("paused", {"looks": 2}), c
        code, c, _ = other.client.post(f"/api/jobs/{j['id']}/chain/resume", {})
        assert (code, c["state"]) == (202, "running"), c
        assert ended(d)["state"] == "done" and len(looks(d)) == 3
    finally:
        for s in servers:
            if s.proc.poll() is None:
                s.stop()
            print(s.log.read_text())


@pytest.mark.usefixtures("seen")
def test_a_paused_chain_says_what_is_left_and_his_press_goes_on(looker: Runner, drafted: Job) -> None:
    """Mutation: `left` counted from the first step, the waiting steps closed as a stop closes them, or `pressed` not
    moved to the server he pressed in."""
    d, j = drafted
    left_rounds(d, 0)
    c = looker.advance_chain(d)
    assert c is not None and (c["state"], c["cursor"], c["left"]) == ("paused", 0, {"looks": 3})
    assert c["stopped"] == "The studio stopped during the rounds. 3 looks are left, $1.00 at most each. Press to go on."
    assert {s["state"] for s in c["steps"]} == {"waiting"} and not looks(d)
    assert job_view(looker, d, j)["chain"] == c == looker.advance_chain(d)
    c = chain.resume_chain(looker, d)
    assert (c["state"], c["left"], c["stopped"]) == ("running", None, None)
    c = ended(d)
    assert c["state"] == "done" and len(looks(d)) == 3
    with pytest.raises(StudioError, match="no chain of this job is paused") as e:
        chain.resume_chain(looker, d)
    assert e.value.code == 409


@pytest.mark.usefixtures("seen")
def test_the_steps_that_cost_nothing_go_on_without_him(looker: Runner, drafted: Job) -> None:
    """The first look was made and paid; the draft of its proposal is rendered, and the second look waits. Mutation: the
    pause at the take-over itself."""
    d, j = drafted
    chain.start_chain(looker, d, j, {"kind": "improve", "caps": {"looks": 1}})
    first = ended(d)["steps"][0]
    left_rounds(d, 1)
    c = read_json(d / "chain.json")
    c["steps"][0] = first
    write_json(d / "chain.json", c)
    looker.advance_chain(d)
    c = ended(d)
    assert (c["state"], c["cursor"], c["left"]) == ("paused", 2, {"looks": 2}), c
    assert c["steps"][1]["state"] == "done" and len(looks(d)) == 1


@pytest.mark.usefixtures("seen")
def test_a_look_whose_record_was_never_written_is_not_started_again(looker: Runner, drafted: Job) -> None:
    """A server that stopped between the step's write and the record's (the review's unproved case). Mutation: a step
    set back to waiting begins before anybody asks whose press it was."""
    d, _j = drafted
    c = left_rounds(d, 0)
    c["steps"][0]["state"] = "running"
    write_json(d / "chain.json", c)
    got = looker.advance_chain(d)
    assert got is not None and (got["state"], got["left"]) == ("paused", {"looks": 3}) and not looks(d)


def test_a_chain_of_before_today_is_paused_too(looker: Runner, drafted: Job) -> None:
    """Its file names no press. Mutation: a missing `pressed` read as his."""
    d, _j = drafted
    c = left_rounds(d, 0)
    write_json(d / "chain.json", {k: v for k, v in c.items() if k != "pressed"})
    got = looker.advance_chain(d)
    assert got is not None and got["state"] == "paused"


def test_a_live_servers_rounds_are_only_read(looker: Runner, drafted: Job) -> None:
    """The case of two live servers on one tree. Mutation: `_owned_elsewhere` answering False."""
    d, _j = drafted
    other = subprocess.Popen(["sleep", "60"])
    try:
        c = left_rounds(d, 0, server_pid=other.pid, server_started=started_at(other.pid))
        assert looker.advance_chain(d) == c == read_json(d / "chain.json")
    finally:
        other.kill()
        other.wait()


def test_a_paused_chain_can_be_stopped_or_replaced(looker: Runner, drafted: Job) -> None:
    """Mutation: a paused chain read as a running one, which refuses the next press."""
    d, j = drafted
    left_rounds(d, 0)
    looker.advance_chain(d)
    c = chain.cancel_chain(looker, d)
    assert (c["state"], c["left"], {s["state"] for s in c["steps"]}) == ("cancelled", None, {"skipped"})
    left_rounds(d, 0)
    looker.advance_chain(d)
    assert chain.start_chain(looker, d, j, {"kind": "first_cut"})["state"] == "running"
    assert ended(d)["state"] == "done"


@pytest.mark.parametrize(
    ("caps", "why"),
    [
        ({"looks": 6}, "looks is a whole number from 1 to 5, not 6"),
        ({"looks": 100_000, "usd": 100}, "looks is a whole number from 1 to 5, not 100000"),
        ({"usd": 5.01}, "usd is an amount above 0 and up to 5, not 5.01"),
    ],
)
def test_the_server_holds_the_ceilings(looker: Runner, drafted: Job, caps: Json, why: str) -> None:
    """Ruling 2, on each way in. Mutation: either ceiling left out of `read_caps`, of the look's own knob, of a request,
    or of a chain that another version left on disk."""
    d, j = drafted
    with pytest.raises(StudioError) as e:
        chain.start_chain(looker, d, j, {"kind": "improve", "caps": caps})
    assert (e.value.code, str(e.value)) == (400, why)
    left_rounds(d, 0, caps={"looks": 3, "usd": 1.0, **caps})
    looker.advance_chain(d)
    with pytest.raises(StudioError):
        chain.resume_chain(looker, d)
    assert not looks(d)


def test_one_look_holds_the_ceiling_too(looker: Runner, drafted: Job) -> None:
    d, j = drafted
    httpd = StudioServer(App(settings=looker.settings, flags=FLAGS, runner=looker))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        c = Client(looker.settings.port)
        clip = [f"draft:{x['name']}" for x in c.get(f"/api/jobs/{j['id']}")[1]["candidates"]]
        base = f"/api/jobs/{j['id']}"
        assert c.post(f"{base}/requests/skeptic", {"candidates": clip, "caps": {"usd": 6}})[0] == 400
        code, q, _ = c.post(f"{base}/requests/skeptic", {"candidates": clip, "caps": {"usd": 1}})
        assert code == 201
        request = q["name"].removesuffix(".json")
        code, body, _ = c.post(f"{base}/stages/look/run", {"knobs": {"request": request, "usd": 6}})
        assert (code, body["error"]) == (400, "the cap of a run is 0.05 to 5 dollars, not 6")
        assert c.post(f"{base}/chain/resume", {})[0] == 409
    finally:
        httpd.shutdown()
        httpd.server_close()
    assert not looks(d)
