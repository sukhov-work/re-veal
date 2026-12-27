"""The second look as a run of the studio (2026-12-27): the shared stage `look`, the real second_look.py over the fake
`claude` of tests/fakes/, its transcript, the answers it refuses, a cancel and a restart in the middle, and what the
page reads of it. No test starts the real program. Every assertion names the mutation that turns it red."""

from __future__ import annotations

import json
import subprocess
import threading
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from reveal_studio import cli
from reveal_studio.config import Settings, resolve_settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, now_iso, read_json, write_json
from reveal_studio.jobs.candidates import candidates, requests_of
from reveal_studio.jobs.grades import write_request
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_job
from reveal_studio.registry.common import LOOK_STAGE, OFF_STRIP
from reveal_studio.registry.flows import ALL_FLOWS, STAGE_NAMES, stage_def
from reveal_studio.registry.schema import VERDICTS
from reveal_studio.runner.argv_common import no_claude
from reveal_studio.runner.process import Runner
from reveal_studio.server.app import App, StudioServer
from reveal_studio.views.job import job_row, job_view
from reveal_studio.views.models import open_requests

from .conftest import FLAGS, REPO, Client, free_port, wait_for, wait_record

SCRIPT = "scripts/research/second_look.py"


@pytest.fixture
def looker(with_claude: Settings) -> Runner:
    return Runner(with_claude, FLAGS)


@pytest.fixture
def job(looker: Runner, fixture_pair: str) -> tuple[Path, Json]:
    """A pair job with two full renders, c1 and c2."""
    s = looker.settings
    j = create_job(s, "pair", fixture=fixture_pair)
    d = s.root / j["root"]
    for name in ("c1", "c2"):
        rec = looker.start_stage(d, j, stage_def("pair", "render"), {"name": name, "seconds": 0.4})
        assert wait_record(d, rec["id"])["state"] == "done"
    return d, j


def ask(looker: Runner, d: Path, j: Json, *names: str, brief: str = "the lounge") -> str:
    """A request over the named clips; its id, the knob `request`."""
    body = {"brief": brief, "candidates": list(names or ("c1", "c2"))}
    return str(write_request(looker.settings, d, j, "skeptic", body)["name"]).removesuffix(".json")


def start(looker: Runner, d: Path, j: Json, request: str, **knobs: Any) -> Json:
    return looker.start_stage(d, j, stage_def(j["flow"], "look"), {"request": request, **knobs})


def look(looker: Runner, d: Path, j: Json, request: str, **knobs: Any) -> Json:
    return wait_record(d, start(looker, d, j, request, **knobs)["id"])


def transcript(d: Path, rec: Json) -> list[str]:
    return (d / "stages" / rec["id"] / "log.txt").read_text().splitlines()


def alive(pid: int) -> bool:
    out = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return bool(out) and not out.startswith("Z")


# ---------------------------------------------------------------- the stage and the settings


def test_the_look_is_a_shared_stage_that_no_flow_lists() -> None:
    """Mutation: the stage put into a flow's list (the strip then draws a tile for it, and the loop's snapshot moves),
    a third model, or stage_def without its fallback (the run route answers 404)."""
    assert {"look": LOOK_STAGE} == OFF_STRIP and "look" in STAGE_NAMES
    assert all(s["name"] != "look" for f in ALL_FLOWS.values() for s in f["stages"])
    assert all(stage_def(flow, "look") is LOOK_STAGE for flow in ALL_FLOWS)
    knobs = {k["key"]: k for k in LOOK_STAGE["knobs"]}
    assert list(knobs) == ["request", "model", "usd"] and knobs["model"]["default"] == "claude-opus-5-6"
    assert (knobs["usd"]["default"], knobs["usd"]["flag"]) == (1.0, "--usd")
    assert knobs["model"]["choices"] == ["claude-opus-5-6", "claude-sonnet-5-6"]
    with pytest.raises(StudioError) as e:  # the fallback holds the look alone, not the verdict of two photos
        stage_def("loop", "verdict")
    assert e.value.code == 404


def test_the_script_and_the_studio_name_the_same_models_and_verdicts() -> None:
    """The script imports nothing of the package, so the two lists are compared here. Mutation: a word changed in one of
    them (every answer of a run would then be refused, or read as no verdict)."""
    text = (REPO / SCRIPT).read_text()
    models = next(k["choices"] for k in LOOK_STAGE["knobs"] if k["key"] == "model")
    assert f"MODELS = {json.dumps(models).replace('[', '(').replace(']', ')')}" in text
    assert f"VERDICTS = {json.dumps(list(VERDICTS)).replace('[', '(').replace(']', ')')}" in text


def test_the_claude_program_comes_from_the_environment_or_its_path(root: Path, tmp_path: Path) -> None:
    """Mutation: shutil.which called without the given environment's PATH (these tests would find the real program)."""

    def found(**env: str) -> Settings:
        return resolve_settings(root=root, env=env)

    exe = tmp_path / "bin" / "claude"
    exe.parent.mkdir()
    exe.write_text("#!/bin/sh\n")
    exe.chmod(0o755)
    assert found().claude is None and "no claude program on the PATH" in no_claude(found())
    assert found(PATH=str(exe.parent)).claude == exe and no_claude(found(PATH=str(exe.parent))) == ""
    gone = found(PATH=str(exe.parent), REVEAL_STUDIO_CLAUDE="/nowhere/claude")
    assert gone.claude == Path("/nowhere/claude") and "not at /nowhere/claude" in no_claude(gone)
    exe.chmod(0o644)  # a file that cannot run is no program
    assert "not at" in no_claude(replace(found(), claude=exe))


def test_check_prints_the_script_and_the_program(
    root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """Mutation: one of the two rows left out of flow_rows."""
    exe = tmp_path / "claude"
    exe.write_text("#!/bin/sh\n")
    exe.chmod(0o755)
    monkeypatch.setenv("REVEAL_STUDIO_CLAUDE", str(exe))
    cli.main(["check", "--root", str(root)])
    out = capsys.readouterr().out
    assert f"second look   {SCRIPT} md5 " in out and f"claude        {exe}\n" in out
    monkeypatch.setenv("REVEAL_STUDIO_CLAUDE", str(tmp_path / "gone"))
    cli.main(["check", "--root", str(root)])
    assert "claude        MISSING: The claude program is not at" in capsys.readouterr().out


# ---------------------------------------------------------------- a run that answers


def test_a_run_answers_the_request(looker: Runner, job: tuple[Path, Json]) -> None:
    """One press: the script's argv is on the record, the answer stands where the studio reads it, and both clips carry
    their verdict. Mutation: the script's `place` left out, or the draft written under its final name's folder only."""
    d, j = job
    request = ask(looker, d, j)
    rec = look(looker, d, j, request)
    rel = f"{j['root']}/requests/{request}.json"
    answer = f"{j['root']}/answers/{request}.json"
    s = looker.settings
    assert rec["argv"] == [
        *(str(s.python), SCRIPT, "--request", rel, "--out", answer),
        *("--claude", str(s.claude), "--model", "claude-opus-5-6", "--usd", "1.0"),
    ]
    assert (rec["state"], rec["exit_code"]) == ("done", 0) and [o["path"] for o in rec["outputs"]] == [answer]
    assert [i["path"].rsplit("/", 1)[-1] for i in rec["inputs"]] == [f"{request}.json", "c1", "c2"]
    got = read_json(s.root / answer)
    assert set(got) == {"at", "by", "candidates", "proposals", "cost", "report"}
    assert got["by"].startswith("claude-opus-5-6") and got["proposals"] == []
    assert got["cost"] == {"cap_usd": 1.0, "usd": 0.2018, "turns": 7, "ms": 83400}
    assert got["candidates"]["c1"]["note"] == "c1 doubles at the middle."  # the note is one line, whatever Claude wrote
    assert (d / got["report"]).read_text() == "a report\n"
    assert {c["name"]: c["verdict"]["verdict"] for c in candidates(s, d, j)} == dict.fromkeys(
        ("c1", "c2"), "READY WITH A NOTE"
    )
    assert not any(c["unjudged"] for c in candidates(s, d, j))
    work = d / "answers" / request
    assert sorted(p.name for p in work.iterdir()) == ["answer.json", "crop.jpg", "photos", "report.md", "seen.json"]
    assert sorted(p.name for p in (d / "answers").iterdir()) == [request, f"{request}.json"]


def test_the_transcript_is_plain_lines(looker: Runner, job: tuple[Path, Json]) -> None:
    """What Claude says, each tool with its target, a step that failed, the count of the clips, the time and the cost.
    Mutation: `LOOK i n` printed as it came, a tool's raw input printed, or a failed step passed over in silence."""
    d, j = job
    lines = transcript(d, look(looker, d, j, ask(looker, d, j)))
    assert lines[1:] == [
        "Claude Code 2.1.358 starts with claude-opus-5-6, signed in with your account.",
        "PROGRESS 0 2",
        "I open c1 and count its frames.",
        "> runs: Cut crops of c1",
        "PROGRESS 1 2",
        "I open c2 and count its frames.",
        "> runs: Cut crops of c2",
        "> looks at crop.jpg",
        "> runs: git status",
        "> refused: the run may not do that",
        "> runs: python x.py",
        "> that step failed: OSError: no such clip",
        "> writes answer.json",
        "The run ended: 1 min 23 s, 7 turns, $0.20 at the API's list price.",
        "c1: READY WITH A NOTE. c1 doubles at the middle.",
        "c2: READY WITH A NOTE. c2 doubles at the middle.",
    ]
    assert lines[0].startswith("Claude gets the request and the frames of c1, c2.")


def test_the_child_is_as_narrow_as_the_trial_proved(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The settings of the trial of 2026-12-27 (c_second_look.md). Mutation: one of the flags dropped, his settings let
    in, the sandbox off or its folder widened, or the session's variables handed on."""
    d, j = job
    request = ask(looker, d, j)
    for key in ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_USE_VERTEX"):
        monkeypatch.setenv(key, "x")
    look(looker, d, j, request, model="claude-sonnet-5-6")
    work = (d / "answers" / request).resolve()
    seen = read_json(work / "seen.json")
    argv: list[str] = seen["argv"]
    assert argv[:8] == [
        *("-p", "--model", "claude-sonnet-5-6", "--output-format", "stream-json", "--verbose"),
        *("--safe-mode", "--setting-sources"),
    ]
    assert argv[8:17] == [
        *("", "--strict-mcp-config", "--no-session-persistence", "--max-budget-usd", "1"),
        *("--permission-mode", "dontAsk", "--tools", "Read,Write,Edit,Bash"),
    ]
    given = json.loads(argv[argv.index("--settings") + 1])
    assert given["disableAllHooks"] is True and given["autoMemoryEnabled"] is False
    assert given["includeGitInstructions"] is False
    box = given["sandbox"]
    assert box["enabled"] and box["failIfUnavailable"] and not box["allowUnsandboxedCommands"]
    assert not box["autoAllowBashIfSandboxed"] and box["network"] == {"allowedDomains": [], "strictAllowlist": True}
    assert box["filesystem"]["allowWrite"] == [str(work)] and box["filesystem"]["denyRead"] == ["~/"]
    rules = argv[argv.index("--allowedTools") + 1 :]
    clips = [f"Read(/{(d / j['seq'] / n).resolve()}/**)" for n in ("c1", "c2")]
    assert rules[:4] == [f"Read(/{d.resolve()}/requests/{request}.json)", *clips, f"Edit(/{work}/**)"]
    assert len(rules) == 5 and rules[4].startswith("Bash(/") and rules[4].endswith(" *)")
    assert not {"--bare", "--dangerously-skip-permissions", "--add-dir"} & set(argv)
    # the session's own variables stay behind; how he signs in goes along
    assert not {"CLAUDECODE", "CLAUDE_CODE_SESSION_ID"} & set(seen["env"]) and "CLAUDE_CODE_USE_VERTEX" in seen["env"]
    assert "$" not in seen["brief"] and str(work) in seen["brief"] and "`LOOK i 2`" in seen["brief"]


def test_the_answers_shape_of_another_flow_is_asked_for(looker: Runner, job: tuple[Path, Json]) -> None:
    """A director's request names `look` and `faults` beside the note, and the page prints them. Mutation: `check`
    reading the three fixed keys only."""
    d, j = job
    request = ask(looker, d, j, "c1")
    p = d / "requests" / f"{request}.json"
    req = read_json(p)
    req["answer"]["shape"]["candidates"]["<name>"] |= {"look": "<…>", "faults": "<…>"}
    write_json(p, req)
    assert look(looker, d, j, request)["state"] == "done"
    row = read_json(d / "answers" / f"{request}.json")["candidates"]["c1"]
    assert (row["look"], row["faults"]) == ("the look", "the faults")


# ---------------------------------------------------------------- a run that does not


@pytest.mark.parametrize(
    ("mode", "reason"),
    [
        ("silent", "Claude ended without writing its answer"),
        ("broken", "Claude's answer is not JSON"),
        ("verdict", "Claude's verdict on c2 is none of READY, READY WITH A NOTE, NOT READY"),
        ("md5", "Claude's verdict on c2 is about another clip: the md5 differs"),
        ("missing", "Claude's answer gives no verdict on c2"),
        ("error", "the run ended with an error: Not logged in · Please run /login"),
        ("dies", "Claude stopped before its result (exit 1): error: unknown option"),
    ],
)
def test_a_run_without_a_sound_answer_fails_and_says_why(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch, mode: str, reason: str
) -> None:
    """The request stays open and nothing reads as answered, so the bar offers another try, which then answers it.
    Mutation: the draft written straight to answers/<request>.json (a wrong shape then counts as an answer), or a check
    dropped."""
    d, j = job
    monkeypatch.setenv("FAKE_CLAUDE", mode)
    request = ask(looker, d, j)
    rec = look(looker, d, j, request)
    assert (rec["state"], rec["exit_code"], rec["reason"]) == ("failed", 1, f"FAILED: {reason}")
    assert transcript(d, rec)[-1] == f"FAILED: {reason}"
    (q,) = requests_of(looker.settings, d)
    assert not q["answered"] and all(c["unjudged"] for c in candidates(looker.settings, d, j))
    monkeypatch.delenv("FAKE_CLAUDE")
    assert look(looker, d, j, request)["state"] == "done" and requests_of(looker.settings, d)[0]["answered"]


def test_an_earlier_attempts_draft_never_answers_for_a_later_one(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the unlink of the old draft left out of `look`."""
    d, j = job
    request = ask(looker, d, j, "c1")
    monkeypatch.setenv("FAKE_CLAUDE", "slow=5")
    rec = start(looker, d, j, request)
    work = d / "answers" / request
    wait_for(lambda: (work / "seen.json").is_file())
    looker.cancel(d, rec["id"])
    md5 = read_json(d / "requests" / f"{request}.json")["candidates"][0]["md5_mp4"]
    old = {"c1": {"verdict": "READY", "judged_md5": md5, "note": "the earlier attempt's"}}
    write_json(work / "answer.json", {"candidates": old})
    monkeypatch.setenv("FAKE_CLAUDE", "silent")
    assert look(looker, d, j, request)["state"] == "failed" and not (d / "answers" / f"{request}.json").exists()


def test_what_cannot_start_is_refused_before_a_run(
    settings: Settings, looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: a guard of argv_look dropped: an answered request asked again, a name that leaves the folder, a
    request of another kind, a model that is not one of the two, or no program."""
    d, j = job
    request = ask(looker, d, j)
    for name, code in ((request, 409), ("../requests/" + request, 404), ("skeptic_20200101-000000", 404), ("", 404)):
        with pytest.raises(StudioError) as e:
            start(Runner(settings, FLAGS), d, j, name)
        assert e.value.code == code, name
    with pytest.raises(StudioError, match="the model is one of"):
        start(looker, d, j, request, model="claude-haiku-4-5")
    monkeypatch.setenv("FAKE_CLAUDE", "slow=3")
    rec = start(looker, d, j, request)
    with pytest.raises(StudioError, match="is still running into"):
        start(looker, d, j, request)
    assert wait_record(d, rec["id"])["state"] == "done"
    with pytest.raises(StudioError, match="answered already"):
        start(looker, d, j, request)
    assert [r["stage"] for r in records(d)] == ["render", "render", "look"]  # a refusal leaves no record


def test_a_clip_rendered_again_since_the_request_is_not_looked_at(looker: Runner, job: tuple[Path, Json]) -> None:
    """Mutation: clips_of taking the folder's first mp4 (the run would then judge a clip that nobody asked about)."""
    d, j = job
    request = ask(looker, d, j, "c1")
    with open(d / j["seq"] / "c1" / "transition.mp4", "ab") as f:
        f.write(b"x")
    rec = look(looker, d, j, request)
    assert rec["reason"] == "FAILED: the clip c1 is not the one the request names: ask for a new second look"
    assert not (d / "answers" / request).exists()  # Claude never started


def test_a_session_that_answers_meanwhile_keeps_its_answer(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The request file stays the second way. Mutation: os.replace in place of the hard link."""
    d, j = job
    monkeypatch.setenv("FAKE_CLAUDE", "slow=2")
    request = ask(looker, d, j)
    rec = start(looker, d, j, request)
    wait_for(lambda: (d / "answers" / request / "seen.json").is_file())
    write_json(d / "answers" / f"{request}.json", {"at": "a session", "candidates": {}})
    rec = wait_record(d, rec["id"])
    assert rec["state"] == "failed" and "a session answered this request" in rec["reason"]
    assert read_json(d / "answers" / f"{request}.json")["at"] == "a session"


# ---------------------------------------------------------------- a cancel and a restart


@pytest.mark.parametrize("mode", ["slow=60", "stubborn=60"])
def test_a_cancel_ends_the_script_and_its_child(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch, mode: str
) -> None:
    """A child that ignores SIGTERM is killed before the script ends. Mutation: `stop` left out of run_claude (the
    script then ends at once, the studio sees its pid gone, and the stubborn child works on)."""
    d, j = job
    monkeypatch.setenv("FAKE_CLAUDE", mode)
    request = ask(looker, d, j)
    rec = start(looker, d, j, request)
    seen = d / "answers" / request / "seen.json"
    wait_for(lambda: seen.is_file() and read_json(seen))
    child = read_json(seen)["pid"]
    assert alive(child)
    done = looker.cancel(d, rec["id"])
    assert (done["state"], done["reason"]) == ("cancelled", "cancelled by you")
    wait_for(lambda: not alive(child) and not alive(rec["pid"]), timeout=5)
    assert not (d / "answers" / f"{request}.json").exists()


def test_a_run_outlives_a_restart_of_the_studio(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A second Runner on the same tree finds the live child by the answer's folder in its arguments, watches it and
    finishes the record. Mutation: the answer's path left out of the argv (the record then reads lost while Claude
    works)."""
    d, j = job
    monkeypatch.setenv("FAKE_CLAUDE", "slow=3")
    request = ask(looker, d, j)
    rec = start(looker, d, j, request)
    path = d / "stages" / rec["id"] / "stage.json"
    gone = read_json(path) | {"server_pid": 999_999, "server_started": "gone"}
    write_json(path, gone)
    after = Runner(looker.settings, FLAGS)
    assert after.reconcile_all() == 1 and read_json(path)["state"] == "running"
    assert job_view(after, d, j)["look"]["runs"][0]["state"] == "running"
    assert wait_record(d, rec["id"])["state"] == "done"
    assert (d / "answers" / f"{request}.json").is_file()


@pytest.mark.parametrize(("log", "state"), [("FAILED: no answer\n", "refused"), ("a line\n", "lost")])
def test_a_run_that_died_with_the_studio_is_no_answer(
    looker: Runner, job: tuple[Path, Json], log: str, state: str
) -> None:
    """Mutation: the script writing the draft under the answer's own name: the file is there, so a restart reads the
    run as done."""
    d, j = job
    request = ask(looker, d, j)
    rid = "20261227-000000_look"
    answer = f"{j['root']}/answers/{request}.json"
    (d / "answers" / request).mkdir(parents=True)
    write_json(d / "answers" / request / "answer.json", {"candidates": {}})
    rec = {"id": rid, "stage": "look", "state": "running", "argv": ["python", SCRIPT], "pid": 999_999}
    rec |= {"started": now_iso(), "knobs": {"request": request}, "inputs": [], "outputs": [], "terminal": None}
    write_json(d / "stages" / rid / "stage.json", rec | {"out_part": answer, "out_final": answer})
    (d / "stages" / rid / "log.txt").write_text(log)
    looker.reconcile_all()
    assert read_json(d / "stages" / rid / "stage.json")["state"] == state


# ---------------------------------------------------------------- what the page reads


def test_the_job_view_carries_the_newest_run_of_each_request(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the earlier attempt shown for a request that was tried again, the last line read from a PROGRESS line,
    a tile or a graph line for a stage the flow does not list, or a key added to the rail's row."""
    d, j = job
    first_view = job_view(looker, d, j)["look"]
    assert (first_view["off"], first_view["runs"]) == ("", []) and len(first_view["stamp"]) == 12
    before = set(job_row(looker.settings, d, looker) or {})
    request = ask(looker, d, j)
    monkeypatch.setenv("FAKE_CLAUDE", "silent")
    first = look(looker, d, j, request)
    monkeypatch.setenv("FAKE_CLAUDE", "slow=3")
    second = start(looker, d, j, request)
    wait_for(lambda: job_view(looker, d, j)["look"]["runs"][0]["line"] == "runs: Cut crops of c1")
    v = job_view(looker, d, j)
    (run,) = v["look"]["runs"]
    keys = {"id", "request", "kind", "model", "usd", "state", "started", "wall_s", "reason", "log_bytes"}
    keys |= {"progress", "line"}
    assert set(run) == keys and run["log_bytes"] == len((d / "stages" / run["id"] / "log.txt").read_bytes())
    assert (run["id"], run["state"], run["request"]) == (second["id"], "running", request) and first["id"] != run["id"]
    assert (run["progress"]["i"], run["progress"]["n"]) == (0, 2)
    assert "look" not in [s["name"] for s in v["stages"]] and "look" not in v["graph"]["ports"]
    row = job_row(looker.settings, d, looker) or {}
    assert set(row) == before and [r["stage"] for r in row["running"]] == ["look"]
    (waits,) = open_requests(looker.settings)
    assert waits["looking"] is True
    wait_record(d, second["id"])
    (run,) = job_view(looker, d, j)["look"]["runs"]
    assert (run["state"], run["line"], run["progress"]) == ("done", "", None)
    assert open_requests(looker.settings) == []


def test_a_request_that_a_later_answer_covers_waits_for_nothing(
    looker: Runner, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch
) -> None:
    """A look that was stopped and asked for again with other words. Mutation: `superseded` left at False (the bar then
    offers the stopped look for good), or true for a request with a clip the later one leaves out."""
    d, j = job
    stamps = iter(f"20261227-0000{i:02d}" for i in range(9))
    monkeypatch.setattr("reveal_studio.jobs.grades.stamp", lambda: next(stamps))
    both, one = ask(looker, d, j), ask(looker, d, j, "c1")
    last = ask(looker, d, j, "c1", brief="the left hand")
    assert look(looker, d, j, last)["state"] == "done"
    state = {q["name"]: (q["answered"], q["superseded"]) for q in requests_of(looker.settings, d)}
    assert state == {f"{both}.json": (False, False), f"{one}.json": (False, True), f"{last}.json": (True, False)}
    assert [r["name"] for r in open_requests(looker.settings)] == [f"{both}.json"]


@pytest.fixture
def web(looker: Runner) -> Iterator[Client]:
    s = replace(looker.settings, port=free_port())
    httpd = StudioServer(App(settings=s, flags=FLAGS, runner=Runner(s, FLAGS)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield Client(s.port)
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_the_press_over_http(web: Client, job: tuple[Path, Json], monkeypatch: pytest.MonkeyPatch) -> None:
    """The page's two calls, the transcript as it grows by byte range, and the cancel. Mutation: the run route closed to
    a shared stage, or the log not served."""
    _, j = job
    base = f"/api/jobs/{j['id']}"
    assert web.get("/api/registry")[1]["shared"]["look"]["title"] == "a second look by Claude"
    monkeypatch.setenv("FAKE_CLAUDE", "slow=60")
    code, body, _ = web.post(f"{base}/requests/skeptic", {"candidates": ["c1"], "brief": "the lounge"})
    assert code == 201
    knobs = {"request": body["name"].removesuffix(".json"), "model": "claude-opus-5-6"}
    code, body, _ = web.post(f"{base}/stages/look/run", {"knobs": knobs})
    assert code == 202 and body["state"] == "running"
    log = f"{base}/file/stages/{body['record']}/log.txt"
    wait_for(lambda: b"Cut crops of c1" in web.get(log)[1])
    code, text, h = web.get(log)
    assert code == 200 and h["content-type"].startswith("text/plain")
    assert web.get(log, {"Range": "bytes=10-"})[:2] == (206, text[10:])
    assert web.get(log, {"Range": f"bytes={len(text)}-"})[0] == 416  # nothing new yet
    code, rec, _ = web.post(f"{base}/stages/{body['record']}/cancel")
    assert code == 200 and rec["state"] == "cancelled"
