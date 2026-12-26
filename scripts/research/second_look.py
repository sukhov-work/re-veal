#!/usr/bin/env python3
"""A second look at rendered clips by a headless Claude Code run (the studio's stage `look`, 2026-12-27).

  second_look.py --request JOB/requests/skeptic_<stamp>.json --out JOB/answers/skeptic_<stamp>.json
                 --claude PATH [--model claude-opus-5-6] [--print-command]

The script reads a job's request file, fills the brief beside it (second_look_brief.md), starts `claude -p` as its child
and prints what the run does as plain lines while it works: what Claude says, each tool with its target, the time and
the cost. Claude writes a draft, a report and crops into one folder, answers/<request>/, and nowhere else. The script
checks the draft against the request and only then puts it where the studio looks for an answer, so a run that was cut,
or one that wrote a wrong shape, never reads as answered.

Exit 0 means that the answer file exists in that shape. Any other end prints one FAILED: line last and exits 1.

This is the one script of the repo whose child opens a network connection: the clips' frames go to Anthropic through
the account that `claude` is signed in with. The studio starts it on the owner's press only. The child reads the request
and the clips it names, runs this venv's python inside Claude Code's sandbox (no network, no write outside the folder)
and loads no hook, no CLAUDE.md, no memory, no skill and no MCP server: `claude_command` has the reason for each flag.

Standard library only.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import signal
import string
import subprocess
import sys
import threading
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
BRIEF = Path(__file__).with_name("second_look_brief.md")
MODELS = ("claude-opus-5-6", "claude-sonnet-5-6")
VERDICTS = ("READY", "READY WITH A NOTE", "NOT READY")
"""The studio's own three (registry/schema.py VERDICTS); any other word would leave the clip without a verdict."""
DRAFT = "answer.json"
REPORT = "report.md"
LIMIT_MIN = 30
"""A run that takes longer is stopped: a connection that hangs would otherwise hold the stage for good."""
LINE_MAX = 600
SESSION_ENV = re.compile(
    r"CLAUDECODE|AI_AGENT|CLAUDE_(PID|EFFORT)|CLAUDE_CODE_(ENTRYPOINT|EXECPATH|SSE_PORT|SESSION\w*|CHILD\w*|MESSAGING\w*|STARTER\w*)"
)
"""What a Claude Code session exports to its commands. A studio started from such a session would hand them on, and the
run would take itself for a part of that session. The sign-in's own variables are not among them."""

Json = dict[str, Any]


class Failed(Exception):
    """The reason printed after FAILED:."""


def md5_file(p: Path) -> str:
    h = hashlib.md5(usedforsecurity=False)
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def say(text: str) -> None:
    """One plain line of the transcript: no control characters, no line longer than the page can show."""
    text = "".join(c for c in text if c.isprintable()).rstrip()
    if text:
        print(text if len(text) <= LINE_MAX else text[: LINE_MAX - 2] + " …", flush=True)


# ------------------------------------------------------------------ the request


def read_request(p: Path) -> Json:
    try:
        req = json.loads(p.read_text())
    except OSError:
        raise Failed(f"there is no request {p.name}") from None
    except ValueError:
        raise Failed(f"the request {p.name} is not JSON") from None
    if not isinstance(req, dict) or req.get("kind") != "skeptic" or not req.get("candidates"):
        raise Failed(f"{p.name} asks for no second look: it names no clip")
    return req


def clips_of(req: Json) -> list[Json]:
    """The request's clips with their files: in each candidate's folder, the mp4 whose md5 the request names. A clip
    that was rendered again since has another md5, and a verdict on it would count for nothing."""
    out = []
    for c in req["candidates"]:
        folder = (ROOT / str(c["path"])).resolve()
        mp4 = next((f for f in sorted(folder.glob("*.mp4")) if md5_file(f) == c.get("md5_mp4")), None)
        if mp4 is None:
            raise Failed(f"the clip {c['name']} is not the one the request names: ask for a new second look")
        out.append({**c, "folder": folder, "file": mp4})
    return out


def brief_text(request: Path, clips: list[Json], work: Path) -> str:
    rows = []
    for i, c in enumerate(clips, 1):
        size = "x".join(str(n) for n in c.get("canvas") or [])
        rows.append(f"{i}. {c['name']}: {c['file']} ({c.get('frames')} frames, {size}, md5 {c['md5_mp4']})")
    fields = {
        "request": str(request),
        "work": str(work),
        "python": sys.executable,
        "clips": "\n".join(rows),
        "count": str(len(clips)),
        "draft": DRAFT,
        "report": REPORT,
    }
    return string.Template(BRIEF.read_text()).substitute(fields)


# ------------------------------------------------------------------ the child


def claude_command(claude: str, model: str, request: Path, clips: list[Json], work: Path) -> list[str]:
    """The headless run, narrow by construction. The brief goes in on stdin."""
    venv = {sys.prefix, str(Path(sys.prefix).resolve())}
    folders = sorted({str(c["folder"]) for c in clips})
    settings = {
        "disableAllHooks": True,
        "autoMemoryEnabled": False,
        "includeGitInstructions": False,  # nor a snapshot of the repo's branch, commits and changed files
        # python can write and connect anywhere, so a rule on its name confines nothing: the sandbox does. The run stops
        # when it cannot start, and a command never leaves it.
        "sandbox": {
            "enabled": True,
            "failIfUnavailable": True,
            "allowUnsandboxedCommands": False,
            "autoAllowBashIfSandboxed": False,
            "network": {"allowedDomains": [], "strictAllowlist": True},
            "filesystem": {
                "allowWrite": [str(work)],
                "denyRead": ["~/"],
                "allowRead": [str(work), str(request), *folders, *sorted(venv)],
            },
        },
    }
    allowed = [f"Read(/{request})", *(f"Read(/{f}/**)" for f in folders), f"Edit(/{work}/**)"]
    allowed.append(f"Bash({sys.executable} *)")
    return [
        claude,
        "-p",
        "--model",
        model,
        "--output-format",
        "stream-json",  # one event a line, as it happens
        "--verbose",  # which stream-json needs under -p
        "--safe-mode",  # no CLAUDE.md, hook, skill, plugin, MCP server or memory; the sign-in still works (--bare: not)
        "--setting-sources",
        "",  # neither his settings nor the project's: their allow rules would widen the ones below
        "--strict-mcp-config",  # no MCP server from anywhere
        "--no-session-persistence",  # no session file with his frames, and no entry in his resume list
        "--permission-mode",
        "dontAsk",  # what no rule allows is refused; nothing ever waits for an answer
        "--tools",
        "Read,Write,Edit,Bash",  # no web, no subagent
        "--settings",
        json.dumps(settings),
        "--allowedTools",
        *allowed,
    ]


def child_env() -> dict[str, str]:
    return {k: v for k, v in os.environ.items() if not SESSION_ENV.fullmatch(k)}


def stop(child: subprocess.Popen[str]) -> None:
    """Ends the child before this script ends: the studio waits for the script's own pid only."""
    if child.poll() is None:
        with contextlib.suppress(ProcessLookupError):
            child.terminate()
        try:
            child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def run_claude(command: list[str], brief: str, work: Path, on_line: Callable[[str], None]) -> tuple[int, str]:
    """Runs the child in the work folder and hands on each event it prints; its exit code and the last line of its
    stderr, which a run that worked fills with notices alone."""
    late = threading.Event()
    notes: list[str] = []
    try:
        child = subprocess.Popen(
            command,
            cwd=work,
            env=child_env(),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except OSError as e:
        raise Failed(f"the claude program did not start: {e.strerror or e}") from None

    def out_of_time() -> None:
        late.set()
        child.terminate()

    def drain() -> None:
        assert child.stderr is not None
        for line in child.stderr:
            if line.strip():
                notes[:] = [line.strip()]

    reader = threading.Thread(target=drain, daemon=True)
    reader.start()
    clock = threading.Timer(LIMIT_MIN * 60, out_of_time)
    clock.daemon = True
    clock.start()
    try:
        assert child.stdin is not None and child.stdout is not None
        with contextlib.suppress(BrokenPipeError):
            child.stdin.write(brief)
            child.stdin.close()
        for line in child.stdout:
            on_line(line)
        code = child.wait()
        reader.join(timeout=2)
    finally:
        clock.cancel()
        stop(child)
    if late.is_set():
        raise Failed(f"the run took longer than {LIMIT_MIN} minutes and was stopped")
    return code, (notes or [""])[-1]


# ------------------------------------------------------------------ the transcript


class Transcript:
    """Turns the run's events into plain lines. `end` holds the last event of the run, the result."""

    def __init__(self, work: Path, count: int) -> None:
        self.work = work
        self.count = count
        self.end: Json | None = None

    def short(self, path: str) -> str:
        p = Path(path)
        with contextlib.suppress(ValueError):
            return str(p.relative_to(self.work))
        return "/".join(p.parts[-2:])

    def line(self, raw: str) -> None:
        try:
            event = json.loads(raw)
        except ValueError:
            event = None
        if not isinstance(event, dict):  # a message of the program itself
            say(raw)
            return
        for text in self.lines(event):
            say(text)

    def lines(self, e: Json) -> Iterator[str]:
        kind = e.get("type")
        if kind == "system" and e.get("subtype") == "init":
            how = "an API key" if e.get("apiKeySource") not in (None, "none") else "your account"
            yield f"Claude Code {e.get('claude_code_version', '')} starts with {e.get('model')}, signed in with {how}."
        elif kind == "assistant":
            for block in self.blocks(e):
                if block.get("type") == "text":
                    yield from self.text(str(block.get("text", "")))
                elif block.get("type") == "tool_use":
                    yield "> " + self.tool(str(block.get("name")), block.get("input") or {})
        elif kind == "user":
            for block in self.blocks(e):
                if block.get("type") == "tool_result" and block.get("is_error"):
                    yield "> " + self.trouble(block.get("content"))
        elif kind == "result":
            self.end = e
            yield self.closing(e)

    @staticmethod
    def blocks(e: Json) -> list[Json]:
        content = (e.get("message") or {}).get("content")
        return [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []

    def text(self, text: str) -> Iterator[str]:
        """What Claude says. `LOOK i n` opens its work on clip i, and becomes the studio's progress line."""
        for line in text.splitlines():
            m = re.fullmatch(r"\W*LOOK (\d+) (\d+)\W*", line)
            if m and 1 <= int(m.group(1)) <= self.count:
                if self.count > 1:
                    yield f"PROGRESS {int(m.group(1)) - 1} {self.count}"
            elif line.strip():
                yield line

    def tool(self, name: str, given: Json) -> str:
        if name == "Bash":
            return "runs: " + (str(given.get("description") or "") or self.first_line(given.get("command")))
        path = self.short(str(given.get("file_path", "")))
        if name == "Read":
            looks = path.lower().endswith((".jpg", ".jpeg", ".png"))
            return ("looks at " if looks else "reads ") + path
        if name in ("Write", "Edit"):
            return "writes " + path
        return f"uses {name}"

    @staticmethod
    def rows(content: Any) -> list[str]:
        """The filled lines of a tool's answer, which is a text or a list of blocks."""
        if isinstance(content, list):
            content = "\n".join(str(b.get("text", "")) if isinstance(b, dict) else str(b) for b in content)
        text = re.sub(r"<sandbox_violations>.*?</sandbox_violations>|</?tool_use_error>", "", str(content or ""), flags=re.S)
        return [ln.strip()[:200] for ln in text.splitlines() if ln.strip()]

    @classmethod
    def first_line(cls, content: Any) -> str:
        return (cls.rows(content) or ["no reason given"])[0]

    @classmethod
    def trouble(cls, content: Any) -> str:
        """A step that failed: a python error says why on its last line, a refusal on its first."""
        rows = cls.rows(content) or ["no reason given"]
        if rows[0].startswith("Permission to use"):
            return "refused: the run may not do that"
        return "that step failed: " + (rows[-1] if rows[0].startswith("Exit code") else rows[0])

    @staticmethod
    def closing(e: Json) -> str:
        parts = []
        if isinstance(e.get("duration_ms"), int | float):
            s = round(e["duration_ms"] / 1000)
            parts.append(f"{s // 60} min {s % 60} s" if s >= 60 else f"{s} s")
        if e.get("num_turns"):
            parts.append(f"{e['num_turns']} turns")
        if isinstance(e.get("total_cost_usd"), int | float):
            parts.append(f"${e['total_cost_usd']:.2f} at the API's list price")
        return "The run ended" + (": " + ", ".join(parts) if parts else "") + "."


# ------------------------------------------------------------------ the answer


def check(draft: Path, req: Json) -> dict[str, Json]:
    """The draft's candidates, when they answer the request: every clip, one of the three verdicts, the md5 that was
    asked about, and a line of text under every other key the request's shape names."""
    try:
        got = json.loads(draft.read_text())
    except OSError:
        raise Failed("Claude ended without writing its answer") from None
    except ValueError:
        raise Failed("Claude's answer is not JSON") from None
    cands = got.get("candidates") if isinstance(got, dict) else None
    if not isinstance(cands, dict):
        raise Failed("Claude's answer has no list of clips under `candidates`")
    shape = (((req.get("answer") or {}).get("shape") or {}).get("candidates") or {}).get("<name>") or {}
    out: dict[str, Json] = {}
    for c in req["candidates"]:
        name, row = c["name"], cands.get(c["name"])
        if not isinstance(row, dict):
            raise Failed(f"Claude's answer gives no verdict on {name}")
        if row.get("verdict") not in VERDICTS:
            raise Failed(f"Claude's verdict on {name} is none of {', '.join(VERDICTS)}")
        if row.get("judged_md5") != c["md5_mp4"]:
            raise Failed(f"Claude's verdict on {name} is about another clip: the md5 differs")
        for key in {"note", *shape} - {"verdict", "judged_md5"}:
            if not isinstance(row.get(key), str) or not row[key].strip():
                raise Failed(f"Claude's answer on {name} has no {key}")
        out[name] = {k: " ".join(v.split()) if isinstance(v, str) else v for k, v in row.items()}
    return out


def place(answer: Json, out: Path) -> None:
    """The answer under its final name in one step, never over one that a session wrote meanwhile."""
    part = out.with_name(f".{out.name}.{os.getpid()}.part")
    part.write_text(json.dumps(answer, indent=1))
    try:
        os.link(part, out)
    except FileExistsError:
        raise Failed("a session answered this request while the run worked; its answer stands") from None
    finally:
        part.unlink()


# ------------------------------------------------------------------ the command


def look(a: argparse.Namespace) -> None:
    request, out = Path(a.request).resolve(), Path(a.out).resolve()
    req = read_request(request)
    if out.name != request.name:
        raise Failed(f"the answer to {request.name} carries the same name, not {out.name}")
    if out.exists():
        raise Failed(f"{request.name} is answered already")
    clips = clips_of(req)
    work = out.with_suffix("")
    command = claude_command(a.claude, a.model, request, clips, work)
    if a.print_command:
        print(json.dumps(command, indent=1))
        return
    work.mkdir(parents=True, exist_ok=True)
    for old in (DRAFT, REPORT):  # an earlier attempt's words are not this run's
        (work / old).unlink(missing_ok=True)
    names = ", ".join(c["name"] for c in clips)
    say(f"Claude gets the request and the frames of {names}. It writes in answers/{work.name}/ only.")
    told = Transcript(work, len(clips))
    try:
        code, note = run_claude(command, brief_text(request, clips, work), work, told.line)
    finally:
        shutil.rmtree(work / ".claude", ignore_errors=True)  # an empty folder that the program leaves where it stands
    if told.end is None:
        raise Failed(f"Claude stopped before its result (exit {code})" + (f": {note[:200]}" if note else ""))
    if told.end.get("is_error") or code:
        why = Transcript.first_line(told.end.get("result") or told.end.get("errors") or told.end.get("subtype"))
        raise Failed(f"the run ended with an error: {why}")
    rows = check(work / DRAFT, req)
    answer: Json = {
        "at": dt.datetime.now().isoformat(timespec="milliseconds"),
        "by": f"{a.model}, a run the studio started",
        "candidates": rows,
    }
    if (work / REPORT).is_file():
        answer["report"] = f"answers/{work.name}/{REPORT}"
    else:
        say("It wrote no report; its verdict stands without one.")
    place(answer, out)
    for name, row in rows.items():
        say(f"{name}: {row['verdict']}. {row['note']}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Have a headless Claude Code run look at a job's rendered clips.")
    ap.add_argument("--request", required=True, metavar="FILE", help="the job's request, requests/skeptic_<stamp>.json")
    ap.add_argument("--out", required=True, metavar="FILE", help="the answer the studio reads, answers/<the same name>")
    ap.add_argument("--claude", required=True, metavar="PROGRAM", help="the claude program")
    ap.add_argument("--model", default=MODELS[0], choices=MODELS, help="the model that looks (default %(default)s)")
    ap.add_argument("--print-command", action="store_true", help="print the claude command as JSON and start nothing")
    a = ap.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
    try:
        look(a)
    except Failed as e:
        print(f"FAILED: {e}"[:300], flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
