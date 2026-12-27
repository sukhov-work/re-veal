"""A chain: several runs of a job, one after another, from one press. `<job>/chain.json`:

  {"id": "chain_<stamp>", "kind": "first_cut" | "improve" | "apply" | "full",
   "state": "running" | "paused" | "done" | "failed" | "cancelled", "cursor": 1, "caps": {"looks": 2, "usd": 1.0},
   "stopped": null | "<why it ended>", "at": ..., "ended": null | ..., "given": {"brief", "clip", "model"},
   "server_pid": ..., "server_started": ..., "pressed": [pid, start], "left": null | {"looks": 2},
   "steps": [{"stage", "knobs", "choose", "record", "state": "waiting" | "running" | "done" | "skipped" | "failed",
              "note"}],
   "ways": ["marks", "director"]}

`ways` names what a stopped chain offers next (registry/hints_start.py `way.…`). A step with `refusal_ok` goes on when
its run is refused, because the refusal is an answer: Reveal's verdict, the strict match before the loose one.

`advance` is the only thing that moves a chain. It reads the record at the cursor and acts on what it finds: nothing
while that run lives, the next step once it is done, the end when it failed or was cancelled. It holds a lock of its
own, and it can be called at any time: after a run ended (runner/process.py `_wait`, `_watch_pid`, `reconcile`), at a
server's start and on every read of the job, so a chain that a stopped server left goes on with the next one. A step is
written as running before its run starts, and the run's record names its chain: a server that stopped between the two
finds the run again.

A step that costs money starts on his press only (the main thread's ruling 1 of 2026-12-27). `pressed` names the server
he pressed in, by pid and start; `server_pid` names the one that moves the chain now. Another server takes over the
steps that cost nothing, and before a look the chain becomes `paused`: `left` says how many looks wait, the steps keep
their state, and `resume_chain` goes on from there.

A step that waits for another job (`wait`; the joints of a sequence, runner/joints.py) has no record: WAITS is asked how
it goes, and a chain that is stopped then stops that job too.

A step with `choose` asks a function of runner/choosers.py for its knobs. The step of a builtin stage (the loop's plan)
starts no process: its chooser has saved the plan, which becomes the job's base plan.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json, stamp
from reveal_studio.jobs.changes import number, shown, whole
from reveal_studio.jobs.records import records
from reveal_studio.jobs.work import locked, set_base_plan, write_whole
from reveal_studio.registry.common import LOOKS_MAX, USD_MAX
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.hints_sequence import say
from reveal_studio.runner.choosers import CHOOSERS, Choice, Pass, Stop, Wait, not_lined_up, start
from reveal_studio.runner.first_cut import first_cut
from reveal_studio.runner.first_cut import step as step  # the kinds beside the first cut write their steps with it
from reveal_studio.runner.improve import GIVEN, apply_steps, improve, last_word
from reveal_studio.runner.joints import carry_on, full_size, stop_waiting

if TYPE_CHECKING:
    from reveal_studio.runner.process import Runner

FILE = "chain.json"
CAPS: Json = {"looks": 2, "usd": 1.0}
"""What a chain may spend while nobody asks for more: the director's rounds, and the dollars of each."""
LIVE = ("running", "cancelling")
LOST = "the server restarted and the run was lost"
PAID = ("look",)
"""The stages whose run costs money: a look starts the `claude` program."""
PAUSED = "The studio stopped during the rounds. {looks}, ${usd:.2f} at most each. Press to go on."
"""What a paused chain says; tests/test_prose.py runs the prose checker over it."""


def read_chain(d: Path) -> Json | None:
    c = read_json(d / FILE)
    return c if isinstance(c, dict) else None


# ------------------------------------------------------------------ the kinds

KINDS: dict[str, Callable[[Runner, Path, Json, Json], list[Json]]] = {
    "first_cut": first_cut,
    "improve": improve,
    "apply": apply_steps,
    "full": full_size,
}
"""The chains by name, each with the function that writes its steps from the job and the chain's caps, with what the
press sent beside them under `given` (runner/improve.py GIVEN). `improve` is the director's rounds and `apply` a
proposal that needs more than one stage (both runner/improve.py). `full` joins a sequence at its own size
(runner/joints.py)."""
OF_SEQUENCE = ("first_cut", "full")
"""The chains of a sequence. A look at a clip and a proposal belong to the job of one transition."""
WAITS: dict[str, Callable[[Runner, Path, Json], tuple[bool, str | None]]] = {"joint": carry_on}
"""What a step that another job works for is asked while the chain moves: (whether it still waits, why the chain has to
end or None). It writes the step's own state; it is called with the chain's lock held."""
ENDS: dict[str, Callable[[Path, Json], str | None]] = {"improve": last_word}
"""What a chain says when all its steps ran, for the kinds that end by a cap."""


def read_caps(raw: Any) -> Json:
    if raw is not None and (not isinstance(raw, dict) or set(raw) - set(CAPS)):
        raise StudioError(f"caps is {{looks, usd}}, not {shown(raw)}", 400)
    caps = {**CAPS, **{k: v for k, v in (raw or {}).items() if v is not None}}
    if not whole(caps["looks"]) or not 1 <= caps["looks"] <= LOOKS_MAX:
        raise StudioError(f"looks is a whole number from 1 to {LOOKS_MAX}, not {shown(caps['looks'])}", 400)
    if not number(caps["usd"]) or not 0 < caps["usd"] <= USD_MAX:
        raise StudioError(f"usd is an amount above 0 and up to {USD_MAX:g}, not {shown(caps['usd'])}", 400)
    return caps


# ------------------------------------------------------------------ start, advance, cancel


def start_chain(runner: Runner, d: Path, job: Json, body: Json) -> Json:
    """POST /api/jobs/<id>/chain {kind, caps}: writes the chain and starts its first step. 409 while another chain of
    the job runs. A first step that is refused ends the chain `failed`, with the reason in the answer."""
    kind = body.get("kind")
    if kind not in KINDS:
        raise StudioError(f"a chain is one of {list(KINDS)}, not {shown(kind)}", 400)
    if job["flow"] == "sequence" and kind not in OF_SEQUENCE:
        raise StudioError(say("sequence.one_at_a_time"), 400)
    caps = read_caps(body.get("caps"))
    steps_of = KINDS[kind]
    given = {k: body[k] for k in GIVEN if body.get(k)}
    with locked(_stages(d)):
        now = read_chain(d)
        if now is not None and now["state"] == "running":
            raise StudioError(f"a chain of this job is running already ({now['id']}): cancel it first", 409)
        c: Json = {
            "id": f"chain_{stamp()}",
            "kind": kind,
            "state": "running",
            "cursor": 0,
            "caps": caps,
            "stopped": None,
            "at": now_iso(),
            "ended": None,
            "server_pid": runner.me[0],
            "server_started": runner.me[1],
            "pressed": list(runner.me),
            "left": None,
            "steps": steps_of(runner, d, job, {**caps, "given": given}),
            "ways": [],
            "given": given,
        }
        write_whole(d / FILE, c)
        log(f"{d.name}: {c['id']} ({kind}): {', '.join(s['stage'] for s in c['steps'])}")
        return _move(runner, d, c)


def advance(runner: Runner, d: Path) -> Json | None:
    """The job's chain, moved as far as it can go now; None without one."""
    c = read_chain(d)
    if c is None or c["state"] != "running":
        return c
    with locked(d / "stages"):
        c = read_chain(d)
        if c is None or c["state"] != "running" or runner._owned_elsewhere(c):
            return c
        return _move(runner, d, c)


def resume_chain(runner: Runner, d: Path) -> Json:
    """POST /api/jobs/<id>/chain/resume: his press on a paused chain. The looks that are left start in this server."""
    with locked(_stages(d)):
        c = read_chain(d)
        if c is None or c["state"] != "paused":
            raise StudioError("no chain of this job is paused", 409)
        read_caps(c["caps"])  # a chain written before the ceilings may hold more
        c |= {"state": "running", "stopped": None, "ended": None, "left": None, "pressed": list(runner.me)}
        write_whole(d / FILE, c)
        log(f"{d.name}: {c['id']} goes on")
        return _move(runner, d, c)


def _stages(d: Path) -> Path:
    """The folder whose lock is the chain's."""
    (d / "stages").mkdir(exist_ok=True)
    return d / "stages"


def _pause(d: Path, c: Json) -> None:
    n = sum(s["stage"] in PAID for s in c["steps"][c["cursor"] :])
    looks = "1 look is left" if n == 1 else f"{n} looks are left"
    c |= {"state": "paused", "left": {"looks": n}, "ended": now_iso()}
    c["stopped"] = PAUSED.format(looks=looks, usd=c["caps"]["usd"])
    write_whole(d / FILE, c)
    log(f"{d.name}: {c['id']} paused, {looks}")


def _move(runner: Runner, d: Path, c: Json) -> Json:
    """Walks the cursor on until a run is under way or the chain has ended. The caller holds the chain's lock."""
    c["server_pid"], c["server_started"] = runner.me
    job: Json = read_json(d / "job.json")
    while c["state"] == "running":
        if c["cursor"] >= len(c["steps"]):
            says = ENDS.get(c["kind"])
            _end(d, c, "done", says(d, c) if says else None)
            break
        st = c["steps"][c["cursor"]]
        if st["state"] in ("done", "skipped"):
            stop = not_lined_up(runner, job) if st["stage"] == "registration" else None
            if stop is not None:
                c["ways"] = list(stop.ways)
                _end(d, c, "failed", stop.reason)
                break
            c["cursor"] += 1
        elif st["state"] == "waiting":
            if st["stage"] in PAID and c.get("pressed") != list(runner.me):
                _pause(d, c)
                break
            _begin(runner, d, job, c, st)
        elif _runs(runner, d, c, st):
            break
        write_whole(d / FILE, c)
    return c


def _begin(runner: Runner, d: Path, job: Json, c: Json, st: Json) -> None:
    """Starts a waiting step: its chooser, then its run. Whatever goes wrong here ends the chain with the reason; an
    error let out would end the thread and leave the chain running for good."""
    st["state"] = "running"
    write_whole(d / FILE, c)
    with runner.starting(d):
        _started(runner, d, job, c, st)


def _started(runner: Runner, d: Path, job: Json, c: Json, st: Json) -> None:
    try:
        stage = stage_def(job["flow"], st["stage"])
        got = CHOOSERS[st["choose"]](runner, d, job, st) if st["choose"] else Choice(st["knobs"] or {}, st["note"])
        if isinstance(got, Stop):
            st["state"], c["ways"] = "skipped", list(got.ways)
            _end(d, c, "done" if got.done else "failed", got.reason)
            return
        if isinstance(got, Pass):
            st["state"], st["note"] = "skipped", got.note
            return
        if isinstance(got, Wait):
            st["note"], st["wait"] = got.note, got.what
            return
        st["note"] = got.note
        if stage["kind"] != "script":
            st["knobs"], st["state"] = got.knobs, "done"
            if got.knobs.get("plan"):
                set_base_plan(d, got.knobs["plan"])
            return
        rec = start(runner, d, job, stage, got, {"chain": c["id"]})
        st["record"], st["knobs"] = rec["id"], rec["knobs"]
    except StudioError as e:
        _end(d, c, "failed", f"the step {st['stage']} did not start: {e}")
    except Exception as e:
        log(f"{d.name}: {c['id']} {st['stage']}: {type(e).__name__}: {e}")
        _end(d, c, "failed", f"the step {st['stage']} did not start: {type(e).__name__}: {e}")


def _runs(runner: Runner, d: Path, c: Json, st: Json) -> bool:
    """Reads the run of the step at the cursor: true while it lives; a run that ended is written into the step."""
    if st.get("wait"):
        return _waits(runner, d, c, st)
    recs = records(d)
    if st["record"] is None:  # a server stopped between the step's write and its record's
        used = {s["record"] for s in c["steps"]}
        mine = [r for r in recs if r.get("chain") == c["id"] and r["stage"] == st["stage"] and r["id"] not in used]
        if not mine:
            st["state"] = "waiting"
            return False
        st["record"], st["knobs"] = mine[-1]["id"], mine[-1]["knobs"]
    rec = next((r for r in recs if r["id"] == st["record"]), None)
    # a child of this server has its md5s written after its state: it leaves `procs` once both are on disk
    if rec is not None and (rec["state"] in LIVE or (d.name, rec["id"]) in runner.procs):
        return True
    if rec is not None and rec["state"] == "done":
        st["state"] = "done"
        return False
    if rec is not None and rec["state"] == "refused" and st.get("refusal_ok"):
        st["state"], st["note"] = "done", st["refusal_ok"]
        return False
    if rec is None or rec["state"] == "lost":
        _end(d, c, "failed", LOST)
    elif rec["state"] == "cancelled":
        _end(d, c, "cancelled", f"you stopped the step {st['stage']}")
    else:
        _end(d, c, "failed", f"the step {st['stage']} {rec['state']}: {rec.get('reason') or 'no reason was written'}")
    return False


def _waits(runner: Runner, d: Path, c: Json, st: Json) -> bool:
    """Asks how a step goes that another job works for: true while it goes on. What it says is on disk before this
    returns, so a server that stops here leaves the name of that job behind."""
    before = json.dumps(st)
    try:
        on, why = WAITS[st["wait"]](runner, d, st)
    except Exception as e:  # as in `_begin`: an error let out would leave the chain running for good
        log(f"{d.name}: {c['id']} {st['stage']}: {type(e).__name__}: {e}")
        on, why = False, f"{st['note'].rstrip('.')}: the step {st['stage']} stopped: {type(e).__name__}: {e}"
    if why is not None:
        _end(d, c, "failed", why)
    elif json.dumps(st) != before:
        write_whole(d / FILE, c)
    return on


def _end(d: Path, c: Json, state: str, stopped: str | None = None) -> None:
    c["state"], c["stopped"], c["ended"], c["left"] = state, stopped, now_iso(), None
    for s in c["steps"]:
        if s["state"] == "running":
            s["state"] = "failed"
        elif s["state"] == "waiting":
            s["state"] = "skipped"
    write_whole(d / FILE, c)
    log(f"{d.name}: {c['id']} {state}" + (f" ({stopped})" if stopped else ""))


def cancel_chain(runner: Runner, d: Path) -> Json:
    """POST /api/jobs/<id>/chain/cancel: ends the chain, then stops the run it had started. The chain is written first,
    so the run that ends starts nothing after it. A paused chain ends too: he wants no more of its looks."""
    c = read_chain(d)
    if c is None or c["state"] not in ("running", "paused"):
        raise StudioError("no chain of this job is running", 409)
    with locked(d / "stages"):
        c = read_chain(d)
        if c is None or c["state"] not in ("running", "paused"):
            raise StudioError("no chain of this job is running", 409)
        st = c["steps"][c["cursor"]] if c["cursor"] < len(c["steps"]) else {}
        rid = st.get("record")
        _end(d, c, "cancelled", "cancelled by you")
    if st.get("wait"):
        stop_waiting(runner, st)
    rec = next((r for r in records(d) if r["id"] == rid), None)
    if rec is not None and rec["state"] == "running":
        try:
            runner.cancel(d, rec["id"])
        except StudioError as e:  # it ended by itself in between
            log(f"{d.name}: {c['id']}: {e}")
    return c
