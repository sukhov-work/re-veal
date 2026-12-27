"""The runner: one subprocess per stage run, its record on disk, reconciliation after a restart, cancel.

Every heavy call is a subprocess of the main venv's python in its own process group, with stdout and stderr in the
record's log.txt. A stage's outputs are written to a `.part` path and renamed on exit 0, so an output that exists is
one that finished; `done` marks the record. A finished render is never overwritten (a new name), nor is the output of a
stage that carries `keep` (the align flow's completed export); a rerun of the registration moves the previous prep
aside (in/<seq>_prev_<stamp>, keys.jpg copied forward), a rerun of the readers replaces its folder, and a new page keeps
the previous one beside its record and under its round. After a restart a `running` or `cancelling` record whose process
is gone is reconciled from its files (done, refused, cancelled) or marked lost, never left pending. A record names the
server that runs it (`server_pid`, `server_started`): another server leaves it alone while that one lives, and takes it
over once it is gone (backlog T88, T119).

A run that starts takes its stage's pending changes out of the job's working state (jobs/work.py `run_started`), whoever
started it, and one that ends without its result puts them back (`run_ended`). A run that ended moves the job's chain on
(runner/chain.py), after its record is written and outside the state lock.

Locks, in the order a thread may take them: the chain's (`<job>/stages`), the start's (`<job>/cache`, `starting`), a
record's (`_writing`: this server's own lock, then the record's folder), the working state's (`<job>`). All but the
first half of `_writing` hold between servers too.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import fnmatch
import itertools
import os
import shutil
import signal
import subprocess
import threading
import time
from collections.abc import Iterator
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import (
    Json,
    inside,
    log,
    md5_file,
    now_iso,
    read_json,
    rel,
    sha256_file,
    stamp,
    tail_lines,
    write_json,
)
from reveal_studio.jobs.candidates import candidates, rounds
from reveal_studio.jobs.grades import write_import_request
from reveal_studio.jobs.plans import run_warnings
from reveal_studio.jobs.records import outputs_of, progress_of, record_dir, records
from reveal_studio.jobs.rounds import open_round
from reveal_studio.jobs.store import job_dirs
from reveal_studio.jobs.takes import clear_previews, same_picture
from reveal_studio.jobs.work import locked, run_ended, run_started, takes
from reveal_studio.registry.flows import identity_of
from reveal_studio.runner import chain
from reveal_studio.runner.argv import ScriptFlags, argv_for, coerce

__all__ = ["Runner", "progress_of"]


UNKNOWN = "?"
"""A process's start time when ps itself failed: the process is then taken for alive."""


def started_at(pid: int) -> str:
    """When the process started, to the second (ps, in the C locale and UTC, so every server reads the same text); ""
    when no such process runs or it only waits to be reaped. A pid and its start name one process: a reused pid has
    another start."""
    env = {**os.environ, "LC_ALL": "C", "TZ": "UTC"}
    try:
        out = subprocess.run(
            ["ps", "-o", "stat=", "-o", "lstart=", "-p", str(pid)], capture_output=True, text=True, timeout=5, env=env
        ).stdout
    except (OSError, subprocess.SubprocessError):
        return UNKNOWN
    stat, _, start = out.strip().partition(" ")
    return "" if stat.startswith("Z") else " ".join(start.split())


def script_of(rec: Json) -> str | None:
    """The script a record runs, as its own argv names it (argv[1], repo-relative): the pid check and cancel look for
    it in the process's arguments, whatever flow's script it is."""
    argv = rec.get("argv") or []
    return str(argv[1]) if len(argv) > 1 else None


def _same(name: str, patterns: list[str]) -> bool:
    """Whether an output's file name is one of the stage's identity files (STUDIO.md §4: equal md5s say "unchanged")."""
    return any(fnmatch.fnmatchcase(name, p) for p in patterns)


def _remove(p: Path) -> None:
    if p.is_dir():
        shutil.rmtree(p)
    else:
        p.unlink()


def link_inputs(names: list[str], inputs: list[Json], folder: Path, root: Path) -> None:
    """The files a script reads from the folder it writes into (a stage's `links`; wall_pairs.py verify-after reads the
    stills it measures there), each a relative link to the run's last input of that name, so the export they belong to
    is only read. A relative link holds when the .part folder is renamed beside itself."""
    by_name = {Path(i["path"]).name: root / i["path"] for i in inputs}
    folder.mkdir(parents=True)
    for name in names:
        os.symlink(os.path.relpath(by_name[name], folder), folder / name)


def drop_work(folder: Path, names: list[str]) -> None:
    """Takes the links and the stage's `scratch` out of a .part folder whose run ended: its result alone is kept. A
    failed run leaves no result, so its folder goes once it is empty; its log says why it failed."""
    for name in names:
        p = folder / name
        if p.is_symlink() or p.exists():
            shutil.rmtree(p) if p.is_dir() and not p.is_symlink() else p.unlink()
    if names and folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()


def copied_anyway(settings: Settings, rec: Json) -> str:
    """For a copy into fixtures/ that was cut (cancelled, or its server stopped) after its photos got their names: the
    sentence that says so, else "". Without it the name reads "taken" and nothing says why (review F7). The sha256s
    tell this pair from another one of that name."""
    if rec["stage"] != "import_fixture":
        return ""
    name = str((rec.get("knobs") or {}).get("name") or "")
    for side, want in zip(("S", "F"), rec.get("inputs") or [], strict=False):
        found = settings.fixtures / f"{name}_{side}{Path(want['path']).suffix}"
        if not found.is_file() or sha256_file(found) != want["sha256"]:
            return ""
    return f"; the copy had finished: both photos are in fixtures/ as {name}, and no request for their row was written"


def _new_record(d: Path, stage: str) -> Path:
    """The run's own folder under stages/, made here: <stamp>_<stage>, then _2, _3 while another run holds the name."""
    base = f"{stamp()}_{stage}"
    for k in itertools.count(1):
        p = d / "stages" / (base if k == 1 else f"{base}_{k}")
        try:
            p.mkdir(parents=True)
            return p
        except FileExistsError:
            continue
    raise AssertionError  # the count has no end


def ungraded_round(d: Path, stage: str, knobs: Json) -> list[Json]:
    """The warning of a full render that starts while the last round has no grade: one row {text, key, round}, which the
    page shows as a chip. Until 2026-12-27 it was a refusal (a new round's first full render waited for the words). The
    review page keeps its own gate (views/page.py)."""
    if stage != "render" or int(knobs.get("draft", 0) or 0):
        return []
    rs = rounds(d)
    if not rs or rs[-1].get("grade") or rs[-1].get("ungraded_by_his_word"):
        return []
    n = rs[-1]["n"]
    return [{"text": f"round {n} has no grade yet", "key": "chip.ungraded", "round": n}]


def _written_since(p: Path, term: str | None, rec: Json) -> bool:
    """Whether the stage's terminal file (`p` itself for a file, else `p/term`) was written after the record started:
    a run that finished, not an output an earlier run left (an in-place page, a relation or a prep that a rerun
    replaces)."""
    f = p / term if (p.is_dir() and term) else p
    try:
        return f.is_file() and f.stat().st_mtime >= dt.datetime.fromisoformat(rec["started"]).timestamp()
    except (OSError, ValueError, KeyError):
        return False


class Runner:
    """Holds the children this process started (`procs`), the records re-attached after a restart (`watching`), the
    records left to another live server (`left`, one log line each), the lock every record write takes (`state_lock`)
    and this server's own name on its records (`me`: its pid and its start). The first three name a record by its job's
    folder and its id: two jobs that start one stage in one second share the id (review F2)."""

    def __init__(self, settings: Settings, flags: ScriptFlags) -> None:
        self.settings = settings
        self.flags = flags
        self.procs: dict[tuple[str, str], subprocess.Popen[bytes]] = {}
        self.watching: set[tuple[str, str]] = set()
        self.left: set[tuple[str, str]] = set()
        self.state_lock = threading.Lock()
        self.me = (os.getpid(), started_at(os.getpid()))
        self._starts = threading.local()

    progress_of = staticmethod(progress_of)

    def _rel(self, p: Path) -> str:
        return rel(p, self.settings.root)

    @contextlib.contextmanager
    def starting(self, d: Path) -> Iterator[None]:
        """One start at a time in a job, between threads and servers: whoever picks a free name holds this until the
        run's record is on disk, so two runs never write into one `.part` folder. The thread that holds it may enter
        again. cache/ is what is locked, because the chain and the working state hold the job's other two folders."""
        held: set[str] = self._starts.__dict__.setdefault("held", set())
        if str(d) in held:
            yield
            return
        (d / "cache").mkdir(exist_ok=True)
        with locked(d / "cache"):
            held.add(str(d))
            try:
                yield
            finally:
                held.discard(str(d))

    @contextlib.contextmanager
    def _writing(self, rec_dir: Path) -> Iterator[None]:
        """Holds a record while it is read and written: between this server's threads, and between servers. Two that
        saw one run end then finish it one after the other, and the second one finds it finished."""
        with self.state_lock, locked(rec_dir):
            yield

    def start_stage(self, d: Path, job: Json, stage: Json, knobs: Json | None, extra: Json | None = None) -> Json:
        with self.starting(d):
            return self._start_stage(d, job, stage, knobs, extra)

    def _start_stage(self, d: Path, job: Json, stage: Json, knobs: Json | None, extra: Json | None = None) -> Json:
        """Starts one run of a script stage into a new record; refuses (409) what the gates refuse. `extra` adds keys to
        the record before its first write: `changes` (the pending changes this run took), `part` (it renders some steps
        of a plan alone; `knobs` then names the whole plan, so the next run starts from that one) and `chain` (the
        chain that started it)."""
        knobs = coerce(stage, knobs)
        if stage["kind"] != "script":
            raise StudioError(f"the {stage['name']} stage is not a process", 400)
        if stage["name"] == "registration":
            busy = [r["id"] for r in records(d) if r["state"] in ("running", "cancelling")]
            if busy:
                raise StudioError(f"the registration waits: {', '.join(busy)} still read the prep", 409)
        rec_dir = _new_record(d, stage["name"])
        rid = rec_dir.name
        try:
            argv, out_final, out_part, inputs = argv_for(self.settings, self.flags, stage, d, job, knobs, rec_dir)
            # what a run warns about never refuses it: the rulings, and a last round without a grade
            warnings = run_warnings(self.settings, d, stage["name"], knobs, job["flow"])
            warnings += ungraded_round(d, stage["name"], knobs)
            script = self.settings.root / argv[1]  # the record stamps the md5 of the script it runs
            if not script.is_file():
                raise StudioError(f"{argv[1]} is missing: the {stage['name']} stage cannot start", 409)
            script_md5 = md5_file(script)
            if out_final.exists() and (stage["name"] == "render" or stage.get("keep")):
                raise StudioError(
                    f"{self._rel(out_final)} exists: choose another name (a finished render is never overwritten)", 409
                )
            for r in records(d):
                if r["state"] == "running" and r.get("out_part") == self._rel(out_part):
                    raise StudioError(f"{r['id']} is still running into {self._rel(out_part)}", 409)
            in_place = out_part == out_final  # a script that writes its output in place (director_page.py)
            previous = None
            if in_place:
                if out_final.is_file():  # the previous file is kept beside the record, since nothing is renamed
                    previous = f"previous_{out_final.name}"
                    shutil.copy2(out_final, rec_dir / previous)
            elif out_part.exists():
                _remove(out_part)
            links = list(stage.get("links") or [])
            if links:
                link_inputs(links, inputs, out_part, self.settings.root)
        except StudioError:
            shutil.rmtree(rec_dir, ignore_errors=True)
            raise
        with open(rec_dir / "log.txt", "ab") as logf:
            p = subprocess.Popen(
                argv,
                cwd=str(self.settings.root),
                stdout=logf,
                stderr=subprocess.STDOUT,
                start_new_session=True,
                env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1"},
            )
        rec: Json = {
            "id": rid,
            "stage": stage["name"],
            "state": "running",
            "argv": argv,
            "pid": p.pid,
            "server_pid": self.me[0],
            "server_started": self.me[1],
            "started": now_iso(),
            "ended": None,
            "wall_s": None,
            "exit_code": None,
            "knobs": knobs,
            "inputs": inputs,
            "outputs": [],
            "script_md5": script_md5,
            "out_part": self._rel(out_part),
            "out_final": self._rel(out_final),
            "terminal": stage["terminal"],
            "log": "log.txt",
            "ui_version": self.settings.ui_version,
            "warnings": warnings,
        }
        if in_place:
            rec["in_place"] = True
            rec["previous"] = previous
        if links or stage.get("scratch"):
            rec["work"] = links + list(stage.get("scratch") or [])  # finalize takes these out of the finished folder
        rec |= extra or {}
        rec |= takes(d, job, rec)
        self.procs[d.name, rid] = p  # before the record: a poll that reads a running record finds its child here
        write_json(rec_dir / "stage.json", rec)
        run_started(d, job, rec)
        threading.Thread(target=self._wait, args=(d, rid, p), daemon=True).start()
        log(f"{job['id']} {rid}: pid {p.pid}: {' '.join(argv)}")
        return rec

    def _wait(self, d: Path, rid: str, p: subprocess.Popen[bytes]) -> None:
        rc = p.wait()
        try:
            self.finalize(d, rid, rc)
        finally:  # after the record: a poll that found neither the child nor its process would write "lost"
            self.procs.pop((d.name, rid), None)
        self.advance_chain(d)

    def advance_chain(self, d: Path) -> Json | None:
        """The job's chain, moved on when the record at its cursor has ended (runner/chain.py); None without one. Safe
        to call at any time and from any thread: a chain whose record still runs, or that another live server drives,
        is only read. A sequence that waits for this job is told when nothing of it runs any more."""
        c = chain.advance(self, d)
        if c is None or c["state"] != "running":
            self._tell_sequence(d)
        return c

    def _tell_sequence(self, d: Path) -> None:
        """Moves the chain of the sequence whose joint this job makes (job.json `joint_of`), when it waits for this
        job. In a thread of its own: the caller may hold that chain's lock (runner/joints.py reads a joint's job while
        it does)."""
        of = (read_json(d / "job.json") or {}).get("joint_of")
        if not of:
            return
        up = next(self.settings.runs.glob(f"*/studio/{of['job']}/job.json"), None)
        c = chain.read_chain(up.parent) if up else None
        if up is None or c is None or c["state"] != "running" or c["cursor"] >= len(c["steps"]):
            return
        if c["steps"][c["cursor"]].get("job") == d.name:
            threading.Thread(target=self.advance_chain, args=(up.parent,), daemon=True).start()

    def finalize(self, d: Path, rid: str, rc: int | None) -> Json | None:
        """Writes the terminal state of a record from its exit code (None: unknown, after a restart) and its files."""
        rec_dir = d / "stages" / rid
        root = self.settings.root
        with self._writing(rec_dir):
            rec: Json | None = read_json(rec_dir / "stage.json")
            if not rec or rec["state"] not in ("running", "cancelling"):
                return rec
            # started here, or claimed from a server that is gone: no other server writes this record
            ours = self._owner(rec) == self.me
            marked = (rec_dir / "done").exists()
            if rc is None and marked and not ours:
                return rec  # another server wrote the done marker and writes the record next (backlog T88)
            out_part = (root / rec["out_part"]) if rec.get("out_part") else None
            out_final = (root / rec["out_final"]) if rec.get("out_final") else None
            term = rec.get("terminal")
            have = False
            if out_part is not None and out_part.exists():
                have = (out_part / term).exists() if out_part.is_dir() else True
            in_place = out_part is not None and out_part == out_final
            if in_place and rc is None and out_final is not None:
                # after a restart an in-place file was written by this run when it is newer than the record's start
                # (Fable review F5): done, and a page opens its round; an older file is the previous run's
                have = _written_since(out_final, term, rec)
            moved = False
            if rc is None and ours and not have and not in_place and out_final is not None:
                # the server that ran it renamed the .part and stopped before it wrote the record: finished (T119)
                have = moved = out_final.exists() and _written_since(out_final, term, rec)
            lines = [ln for ln in tail_lines(rec_dir / "log.txt", 60) if ln.strip()]
            failed_line = next((ln for ln in reversed(lines) if ln.startswith("FAILED:")), None)
            if rec["state"] == "cancelling":
                rec["state"] = "cancelled"
                rec["reason"] = "cancelled; the server restarted before the record was written" + copied_anyway(
                    self.settings, rec
                )
                if (
                    out_part is not None
                    and out_part.exists()
                    and ".part" in out_part.name
                    and inside(out_part, self.settings.runs)
                ):
                    _remove(out_part)
                    rec["note"] = "the .part folder was removed"
            elif (rc == 0 or rc is None) and have and out_part is not None and out_final is not None:
                if in_place or moved:
                    pass  # written in place (the previous file was copied beside the record first), or already renamed
                elif out_final.exists():
                    if rec["stage"] == "registration":
                        prev = base = out_final.with_name(out_final.name + "_prev_" + stamp())
                        k = 1
                        while prev.exists():  # a rerun in the same second as the one before
                            k += 1
                            prev = base.with_name(f"{base.name}_{k}")
                        os.replace(out_final, prev)
                        if (prev / "keys.jpg").exists():  # the existing pages link in/<seq>/keys.jpg
                            shutil.copy2(prev / "keys.jpg", out_part / "keys.jpg")
                        rec["note"] = (
                            f"the previous prep moved to {rel(prev, root)}; "
                            "the renders and readers made from it are stale"
                        )
                    elif rec["stage"] == "page":
                        prev = rec_dir / "previous_index.html"
                        shutil.copy2(out_final, prev)
                        rec["note"] = "the previous page is kept under its round and beside this record"
                    elif out_final.is_dir():
                        shutil.rmtree(out_final)  # readers: derived files, replaced
                    else:
                        out_final.unlink()
                if not in_place and not moved:
                    drop_work(out_part, rec.get("work") or [])
                    os.replace(out_part, out_final)
                rec["state"] = "done"
                if rc is None:
                    rec["note"] = (
                        rec.get("note", "")
                        + " finished after a restart: the exit code is unknown; the terminal file was present"
                    ).strip()
                (rec_dir / "done").write_text(now_iso())
            elif failed_line and (rc == 2 or rc is None):
                rec["state"] = "refused"
                rec["reason"] = failed_line
                if (
                    out_part is not None
                    and out_part.exists()
                    and ".part" in out_part.name
                    and inside(out_part, self.settings.runs)
                ):  # a refusal's work folder (reveal.py align writes jobs/<id>/ under --out) goes, as a cancel's does
                    _remove(out_part)
                    rec["note"] = "the .part folder was removed"
            elif rc is None and not ours and self._finished_elsewhere(rec_dir, rec, out_final, term, in_place):
                return read_json(rec_dir / "stage.json") or rec  # that server's record stands; nothing is written here
            elif rc is None:
                rec["state"] = "lost"
                rec["reason"] = "the server restarted while the stage ran and no terminal file was found" + (
                    copied_anyway(self.settings, rec) or ": run it again"
                )
                if (
                    out_part is not None
                    and out_part.exists()
                    and ".part" in out_part.name
                    and inside(out_part, self.settings.runs)
                ):
                    _remove(out_part)
                    rec["note"] = "the partial .part folder was removed"
            else:
                rec["state"] = "failed"
                rec["reason"] = (lines[-1] if lines else f"exit {rc} with an empty log")[-300:]
                if out_part is not None:
                    drop_work(out_part, rec.get("work") or [])
            rec["ended"] = now_iso()
            try:
                rec["wall_s"] = round(
                    (
                        dt.datetime.fromisoformat(rec["ended"]) - dt.datetime.fromisoformat(rec["started"])
                    ).total_seconds(),
                    1,
                )
            except ValueError:
                rec["wall_s"] = None
            rec["exit_code"] = rc
            # a server that stopped between its marker and its record may have opened the page's round already
            opened = marked and any(r.get("record") == rid for r in rounds(d))
            if rec["state"] == "done" and not opened:
                try:
                    self.after_done(d, rec)
                except Exception as e:  # a full disk: a page without a round is no finished page, and a rerun opens one
                    (rec_dir / "done").unlink(missing_ok=True)
                    rec["state"] = "failed"
                    what = (
                        "the photos are in fixtures/ and the request for their row was not written"
                        if rec["stage"] == "import_fixture"
                        else "the page was written and its round did not open"
                    )
                    rec["reason"] = f"{what}: {type(e).__name__}: {e}"
            run_ended(d, rec)  # before the record says how it ended: whoever reads that finds the changes back
            write_json(rec_dir / "stage.json", rec)
        if (
            rec["state"] == "done" and out_final is not None
        ):  # the md5s outside the lock: a render with --frames holds 50–300 files
            outputs = outputs_of(self.settings, out_final)
            if rec["stage"] == "readers":
                outputs += [
                    {
                        "path": rel(q, root),
                        "md5": md5_file(q),
                        "bytes": q.stat().st_size,
                        "note": "written beside the prep by readers (a plan's depth effects read it there)",
                    }
                    for q in sorted(out_final.parent.glob("depth_k*.npy"))
                ]
            patterns = identity_of((read_json(d / "job.json") or {}).get("flow"), rec["stage"])
            mine = sorted((Path(o["path"]).name, o["md5"]) for o in outputs if _same(Path(o["path"]).name, patterns))
            prev_recs = [
                r
                for r in records(d)
                if r["stage"] == rec["stage"] and r["state"] == "done" and r["id"] != rid and r.get("outputs")
            ]
            unchanged = None
            if mine and prev_recs:
                theirs = sorted(
                    (Path(o["path"]).name, o["md5"])
                    for o in prev_recs[-1]["outputs"]
                    if _same(Path(o["path"]).name, patterns)
                )
                if theirs == mine:
                    unchanged = prev_recs[-1]["id"]
            with self._writing(rec_dir):
                fresh: Json = read_json(rec_dir / "stage.json")
                fresh["outputs"] = outputs
                if fresh.get("preview"):
                    same = same_picture(d, fresh)
                    fresh |= {} if same is None else {"same": same}
                if unchanged:
                    fresh["unchanged_from"] = (
                        unchanged  # STUDIO.md §4: a rerun whose outputs' md5s equal the previous run's says so
                    )
                write_json(rec_dir / "stage.json", fresh)
            rec = fresh
            if rec.get("preview"):
                clear_previews(self.settings, d)
        log(f"{d.name} {rid}: {rec['state']}" + (f" ({rec.get('reason')})" if rec.get("reason") else ""))
        return rec

    @staticmethod
    def _finished_elsewhere(rec_dir: Path, rec: Json, out_final: Path | None, term: str | None, in_place: bool) -> bool:
        """For a record that names no server (made before 2026-12-26; a named one goes by its owner, `reconcile`),
        before a gone process's record is marked lost: whether another server finalizes it (the phase B drive's
        defect 2, backlog T88: two servers watched one render, and the second wrote "lost" 2 ms after the first wrote
        "done"; the state lock holds inside one process only). Its done marker, the terminal file it renamed into
        out_final after this record started, or a terminal state on disk says so."""
        if (rec_dir / "done").exists():
            return True
        if not in_place and out_final is not None and out_final.exists() and _written_since(out_final, term, rec):
            return True
        disk = read_json(rec_dir / "stage.json") or {}
        return disk.get("state") not in (None, "running", "cancelling")

    def after_done(self, d: Path, rec: Json) -> None:
        """What a finished stage adds to the job: a page opens a round (jobs/rounds.py: page.md5 beside the page), and a
        pair copied into fixtures/ writes the request for its catalogue row (jobs/grades.py; phase C, decision 13a).
        finalize calls it under the state lock before the record reads `done`, so a page that is done has its round
        (T134); nothing here takes that lock."""
        if rec["stage"] not in ("page", "import_fixture"):
            return
        job: Json = read_json(d / "job.json")
        if rec["stage"] == "import_fixture":
            write_import_request(self.settings, d, job, rec["id"])
            return
        page = self.settings.root / rec["out_final"]
        variants = list(rec["knobs"].get("variants") or [])  # [] = every full render in name order (backlog T76)
        names = variants or [c["name"] for c in candidates(self.settings, d, job) if c["kind"] == "full"]
        open_round(d, page, names, variants=variants, record=rec["id"], override=rec["knobs"].get("override") or None)

    def pid_alive(self, pid: int, rec: Json | None = None) -> bool:
        """Whether the pid runs; with a record, whether it runs that record's own script (its argv[1]) into that
        record's .part path, so a live child of any flow re-attaches and a stranger reusing the pid is never one."""
        try:
            os.kill(pid, 0)
        except OSError:
            return False
        try:
            args = subprocess.run(
                ["ps", "-o", "args=", "-p", str(pid)], capture_output=True, text=True, timeout=5
            ).stdout
        except (OSError, subprocess.SubprocessError):
            return True
        if rec is None:
            return bool(args.strip())
        script = script_of(rec)
        needle = rec.get("out_part") or "\0"
        if rec.get("in_place"):  # the page script names the folder it writes into, never the file
            needle = str(Path(needle).parent)
        return bool(script) and str(script) in args and needle in args

    def _watch_pid(self, d: Path, rid: str, pid: int) -> None:
        while self.pid_alive(pid):
            time.sleep(1)
        self.watching.discard((d.name, rid))
        self.finalize(d, rid, None)
        self.advance_chain(d)

    @staticmethod
    def _owner(rec: Json) -> tuple[int, str] | None:
        """The server that runs the record, as `me` names one; None for a record made before 2026-12-26."""
        pid = rec.get("server_pid")
        return None if pid is None else (int(pid), str(rec.get("server_started")))

    def _owned_elsewhere(self, rec: Json) -> bool:
        """Whether another server that still lives runs the record (or drives the chain, which names its server the same
        way): its pid runs and started when the record says."""
        owner = self._owner(rec)
        if owner is None or owner == self.me:
            return False
        now = started_at(owner[0])
        return now != "" and (now == owner[1] or UNKNOWN in (now, owner[1]))

    def _claim(self, d: Path, rid: str) -> Json | None:
        """Writes this server's name on a running record whose own server is gone, and returns the record; None when it
        is no longer running or another server took it first. The record's lock makes the check and the write one step
        between servers."""
        rec_dir = d / "stages" / rid
        with self._writing(rec_dir):
            rec: Json | None = read_json(rec_dir / "stage.json")
            if not rec or rec["state"] not in ("running", "cancelling") or self._owned_elsewhere(rec):
                return None
            rec["server_pid"], rec["server_started"] = self.me
            write_json(rec_dir / "stage.json", rec)
            return rec

    def reconcile(self, d: Path, rec: Json) -> Json:
        """A running record whose process this server did not start. Another live server runs it: left alone, since that
        server writes its end. Else, once claimed: alive → watched; gone → done from its files, else lost."""
        if rec.get("state") not in ("running", "cancelling") or (d.name, rec["id"]) in self.procs:
            return rec
        if self._owned_elsewhere(rec):
            if (d.name, rec["id"]) not in self.left:
                self.left.add((d.name, rec["id"]))
                log(f"{d.name} {rec['id']}: left to the studio server that runs it (pid {rec['server_pid']})")
            return rec
        if self._owner(rec) not in (None, self.me):
            claimed = self._claim(d, rec["id"])
            if claimed is None:
                return read_json(d / "stages" / rec["id"] / "stage.json") or rec
            log(f"{d.name} {rec['id']}: taken over from the server pid {rec['server_pid']}, which is gone")
            rec = claimed
        if self.pid_alive(rec["pid"], rec):
            if (d.name, rec["id"]) not in self.watching:
                self.watching.add((d.name, rec["id"]))
                threading.Thread(target=self._watch_pid, args=(d, rec["id"], rec["pid"]), daemon=True).start()
                log(f"{d.name} {rec['id']}: pid {rec['pid']} still runs after a restart; re-attached")
            return rec
        out = self.finalize(d, rec["id"], None) or rec
        self.advance_chain(d)
        return out

    def reconcile_all(self) -> int:
        """Reconciles every running or cancelling record of every job, then moves every chain that a server left
        running; returns how many records it found."""
        n = 0
        for d in job_dirs(self.settings):
            for r in records(d):
                if r.get("state") in ("running", "cancelling"):
                    self.reconcile(d, r)
                    n += 1
            self.advance_chain(d)
        if n:
            left = f", {len(self.left)} of them left to the server that runs them" if self.left else ""
            log(f"reconciled {n} running record(s) at start{left}")
        return n

    def cancel(self, d: Path, rid: str) -> Json:
        """SIGTERM to the record's process group after the pid identity check, SIGKILL after 5 s; the .part removed."""
        rec_dir = record_dir(d, rid)
        rec: Json = read_json(rec_dir / "stage.json")
        if rec["state"] == "running" and (d.name, rid) not in self.procs and not self.pid_alive(rec["pid"], rec):
            return self.reconcile(d, rec)  # the process is gone (or the pid is a stranger's): no signal
        with self._writing(rec_dir):
            rec = read_json(rec_dir / "stage.json")
            if rec["state"] != "running":
                raise StudioError(f"{rid} is {rec['state']}, not running", 409)
            rec["state"] = "cancelling"
            write_json(rec_dir / "stage.json", rec)
        with contextlib.suppress(ProcessLookupError):
            os.killpg(rec["pid"], signal.SIGTERM)
        p = self.procs.get((d.name, rid))
        deadline = time.time() + 5
        while self.pid_alive(rec["pid"]) and time.time() < deadline:
            time.sleep(0.2)
        if self.pid_alive(rec["pid"]):
            with contextlib.suppress(ProcessLookupError):
                os.killpg(rec["pid"], signal.SIGKILL)
        if p is not None:
            with contextlib.suppress(subprocess.TimeoutExpired):
                p.wait(timeout=5)
        self.procs.pop((d.name, rid), None)
        with self._writing(rec_dir):
            rec = read_json(rec_dir / "stage.json")
            rec["state"] = "cancelled"
            rec["ended"] = now_iso()
            rec["wall_s"] = round(
                (dt.datetime.fromisoformat(rec["ended"]) - dt.datetime.fromisoformat(rec["started"])).total_seconds(), 1
            )
            rec["reason"] = "cancelled by you" + copied_anyway(self.settings, rec)
            out_part = (self.settings.root / rec["out_part"]) if rec.get("out_part") else None
            if (
                out_part is not None
                and out_part.exists()
                and ".part" in out_part.name
                and inside(out_part, self.settings.runs)
            ):
                _remove(out_part)
                rec["note"] = "the .part folder was removed"
            run_ended(d, rec)
            write_json(rec_dir / "stage.json", rec)
        log(f"{d.name} {rid}: cancelled")
        return rec
