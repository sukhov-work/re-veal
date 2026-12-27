#!/usr/bin/env python3
"""A second look at rendered clips by a headless Claude Code run (the studio's stage `look`, 2026-12-27).

  second_look.py --request JOB/requests/skeptic_<stamp>.json --out JOB/answers/skeptic_<stamp>.json
                 --claude PATH [--model claude-opus-5-6] [--usd 1.0] [--print-command]

The script reads a job's request file, fills the brief of its kind, starts `claude -p` as its child and prints what the
run does as plain lines while it works: what Claude says, each tool with its target, the time and the cost. Claude
writes a draft, a report and crops into one folder, answers/<request>/, and nowhere else. The script checks the draft
against the request and only then puts it where the studio looks for an answer, so a run that was cut, or one that wrote
a wrong shape, never reads as answered.

Two kinds of request (2026-12-27). `skeptic_...` asks about clips: a verdict and a note for each, and at most five
proposals (second_look_brief.md). `plan_...` asks for the first plan or the first settings while there is no clip
(director_plan_brief.md): one proposal. A proposal is a list of changes of settings, whose shape both briefs take from
director_changes.md; the studio checks every value and applies it on his press (jobs/proposals.py). A proposal of a
wrong shape is kept in the answer with the reason, so a verdict that was paid for is never lost with it.

What Claude sees beside the clips it gets as copies in its folder: reduced pictures of the photos, and the pictures of
his marks. For a director job (--layers-dir) the renderer resolves a proposed plan before the answer counts, and what it
said stands in the proposal under `resolve`.

Exit 0 means that the answer file exists in that shape. Any other end prints one FAILED: line last and exits 1.

This is the one script of the repo whose child opens a network connection: the clips' frames and the copies of the photos
go to Anthropic through the account that `claude` is signed in with. The studio starts it on the owner's press only. The child reads the request
and the clips it names, runs this venv's python inside Claude Code's sandbox (no network, no write outside the folder)
and loads no hook, no CLAUDE.md, no memory, no skill and no MCP server: `claude_command` has the reason for each flag.

Standard library only, but for the pictures: cv2 writes them, and a photo it does not read (HEIC, RAW) goes through
transitions.py.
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
HERE = Path(__file__).resolve().parent
BRIEFS = {"skeptic": HERE / "second_look_brief.md", "plan": HERE / "director_plan_brief.md"}
CHANGES = HERE / "director_changes.md"
SCHEMA = HERE / "plans/SCHEMA.md"
RENDERER = HERE / "director_render.py"
MODELS = ("claude-opus-5-6", "claude-sonnet-5-6")
VERDICTS = ("READY", "READY WITH A NOTE", "NOT READY")
"""The studio's own three (registry/schema.py VERDICTS); any other word would leave the clip without a verdict."""
DRAFT = "answer.json"
REPORT = "report.md"
LIMIT_MIN = 30
"""A run that takes longer is stopped: a connection that hangs would otherwise hold the stage for good."""
LINE_MAX = 600
USD = 1.0
MOST = 5
"""The most proposals an answer keeps; a plan is one."""
PICTURE = 1600
"""The long side of a photo's copy in px; a director's canvas keeps its own size, since the plan names its px."""
TARGETS = ("plan", "knob", "set", "technique")
CONFIDENCE = ("high", "medium", "low")
RESOLVE_S = 180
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
    if not isinstance(req, dict) or req.get("kind") not in BRIEFS:
        raise Failed(f"{p.name} asks for nothing that Claude answers here")
    if req["kind"] == "skeptic" and not req.get("candidates"):
        raise Failed(f"{p.name} asks for no second look: it names no clip")
    return req


def clips_of(req: Json) -> list[Json]:
    """The request's clips with their files: in each candidate's folder, the mp4 whose md5 the request names. A clip
    that was rendered again since has another md5, and a verdict on it would count for nothing."""
    out = []
    for c in req.get("candidates") or []:
        folder = (ROOT / str(c["path"])).resolve()
        mp4 = next((f for f in sorted(folder.glob("*.mp4")) if md5_file(f) == c.get("md5_mp4")), None)
        if mp4 is None:
            raise Failed(f"the clip {c['name']} is not the one the request names: ask for a new second look")
        out.append({**c, "folder": folder, "file": mp4})
    return out


def of_flow(text: str, flow: str) -> str:
    """A brief's text for one flow: what stands under `[flow: <another>]` is left out, up to the next such line or
    `[end]`."""
    out, on = [], True
    for line in text.splitlines(keepends=True):
        m = re.fullmatch(r"\[(?:flow: (\w+)|end)\]\s*", line)
        if m:
            on = m.group(1) in (None, flow)
        elif on:
            out.append(line)
    return "".join(out)


def never_rows(req: Json) -> str:
    """What the request says must not be proposed, a line each."""
    rows = (req.get("knowledge") or {}).get("never") or []
    out = []
    for r in rows:
        where = "" if r.get("scope") in (None, "", "everywhere") else f" ({r['scope']})"
        out.append(f"- {r.get('what')}{where}" + (f": {r['why']}" if r.get("why") else ""))
    return "\n".join(out) or "- The request names nothing."


def brief_text(request: Path, req: Json, clips: list[Json], work: Path, usd: float, pictures: list[str]) -> str:
    rows = []
    for i, c in enumerate(clips, 1):
        size = "x".join(str(n) for n in c.get("canvas") or [])
        rows.append(f"{i}. {c['name']}: {c['file']} ({c.get('frames')} frames, {size}, md5 {c['md5_mp4']})")
    flow = str(req.get("flow") or "")
    changes = string.Template(of_flow(CHANGES.read_text(), flow)).substitute(never=never_rows(req))
    grammar = flow == "director" and req["kind"] == "plan"
    if grammar and not SCHEMA.is_file():
        raise Failed(f"the grammar of a director's plan is missing: {SCHEMA.name} beside the plans")
    fields = {
        "request": str(request),
        "request_kb": str(max(1, round(request.stat().st_size / 1024))),
        "work": str(work),
        "python": sys.executable,
        "clips": "\n".join(rows),
        "count": str(len(clips)),
        "pictures": "".join(["- Pictures, copies in your folder:\n", *(f"  - {p}\n" for p in pictures)] if pictures else []),
        "changes": changes,
        "schema": SCHEMA.read_text() if grammar else "",
        "usd": f"{usd:.2f}",
        "draft": DRAFT,
        "report": REPORT,
    }
    return string.Template(of_flow(BRIEFS[req["kind"]].read_text(), flow)).substitute(fields)


# ------------------------------------------------------------------ the pictures


def read_photo(p: Path) -> Any:
    """A photo as cv2 holds it, turned upright by its EXIF; None when nothing here reads it."""
    import cv2

    im = cv2.imread(str(p)) if p.is_file() else None
    if im is not None or not p.is_file():
        return im
    try:  # HEIC and RAW: the tool's own reader
        sys.path.insert(0, str(ROOT))
        import transitions

        return cv2.cvtColor(transitions.load_image_rgb(p), cv2.COLOR_RGB2BGR)
    except Exception as e:
        say(f"{p.name} is not read here: {type(e).__name__}: {e}")
        return None


def pictures_of(req: Json, work: Path) -> list[str]:
    """Copies into the work folder, since Claude may read nothing else: each photo, reduced, or cut as the canvas of a
    director's plan shows it, and the photos with his marks drawn on. One line of the brief for each."""
    import cv2

    out: list[str] = []
    folder = work / "photos"
    folder.mkdir(exist_ok=True)
    canvas = req.get("canvas")
    for row in req.get("photos") or []:
        im = read_photo((ROOT / str(row["path"])).resolve())
        name = str(row["called"]).replace(" ", "_") + ".jpg"
        if im is None:
            out.append(f"{row['called']}: could not be read here")
            continue
        h, w = im.shape[:2]
        if canvas:
            W, H = int(canvas[0]), int(canvas[1])
            k = max(W / w, H / h)
            rw, rh = max(W, round(w * k)), max(H, round(h * k))
            im = cv2.resize(im, (rw, rh), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR)
            x, y = (rw - W) // 2, (rh - H) // 2
            im = im[y : y + H, x : x + W]
            words = f"photos/{name}, {row['called']} on the canvas, {W}x{H}: its px are the plan's"
        else:
            k = min(1.0, PICTURE / max(w, h))
            if k < 1:
                im = cv2.resize(im, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
            size = f"{im.shape[1]}x{im.shape[0]}"
            words = f"photos/{name}, {row['called']}, {size}" + (f", {k:.4f} of its {w}x{h}" if k < 1 else ", its own size")
        cv2.imwrite(str(folder / name), im, [cv2.IMWRITE_JPEG_QUALITY, 90])
        out.append(words)
    for o in req.get("overlays") or []:
        p = (ROOT / str(o["path"])).resolve()
        if p.is_file():
            (work / "marks").mkdir(exist_ok=True)
            shutil.copy2(p, work / "marks" / p.name)
            out.append(f"marks/{p.name}, his marks on {marked_on(o.get('on') or {})}, {o.get('scale')} of its size")
    return out


def marked_on(on: Json) -> str:
    if on.get("kind") == "photo":
        return f"photo {on['role']}" if on.get("role") else f"still {on.get('index')}"
    return f"frame {on.get('frame')} of the {on.get('kind')} render {on.get('name')}"


# ------------------------------------------------------------------ the child


def claude_command(claude: str, model: str, usd: float, request: Path, clips: list[Json], work: Path) -> list[str]:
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
        "--max-budget-usd",
        f"{usd:g}",  # the run ends when it has cost this much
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
        """What Claude says. `LOOK i n` opens its work on clip i, and becomes the studio's progress line; it sometimes
        writes the clip's name in place of i (the real run of 2026-12-27, 16:34)."""
        for line in text.splitlines():
            m = re.fullmatch(r"\W*LOOK (\S+) (\d+)\W*", line)
            if m and int(m.group(2)) == self.count:
                if self.count > 1 and m.group(1).isdecimal() and 1 <= int(m.group(1)) <= self.count:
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


def read_draft(draft: Path) -> Json:
    try:
        got = json.loads(draft.read_text())
    except OSError:
        raise Failed("Claude ended without writing its answer") from None
    except ValueError:
        raise Failed("Claude's answer is not JSON") from None
    return got if isinstance(got, dict) else {}


def check(got: Json, req: Json) -> dict[str, Json]:
    """The draft's candidates, when they answer the request: every clip, one of the three verdicts, the md5 that was
    asked about, and a line of text under every other key the request's shape names."""
    cands = got.get("candidates")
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
        out[name] = {k: one_line(v) if isinstance(v, str) else v for k, v in row.items()}
    return out


def one_line(text: str) -> str:
    return " ".join(text.split())


def problem_of(p: Any) -> str | None:
    """Why a proposal cannot be read as one, or None. What the values are worth is the studio's to check."""
    if not isinstance(p, dict):
        return "it is no JSON object"
    for key in ("title", "why"):
        if not isinstance(p.get(key), str) or not p[key].strip():
            return f"it has no {key}"
    changes = p.get("changes")
    if not isinstance(changes, list) or not changes:
        return "it lists no change"
    for c in changes:
        if not isinstance(c, dict) or c.get("target") not in TARGETS:
            return f"a change has no target; it is one of {', '.join(TARGETS)}"
        if "to" not in c:
            return "a change has no new value under `to`"
    return None


def proposal(p: Any, k: int, req: Json) -> Json:
    """One proposal in the answer's own shape. Its number is its place in the list; a field of a wrong shape is left out
    and named under `dropped`, and a proposal that is none carries the reason under `problem`."""
    why = problem_of(p)
    given: Json = p if isinstance(p, dict) else {}
    names = [c["name"] for c in req.get("candidates") or []]
    out: Json = {"id": f"p{k}"}
    for key in ("title", "why", "expect"):
        if isinstance(given.get(key), str) and given[key].strip():
            out[key] = one_line(given[key])
    out["changes"] = given.get("changes") if isinstance(given.get("changes"), list) else []
    frames, conf, render = given.get("frames"), given.get("confidence"), given.get("render")
    clip = given.get("clip") if given.get("clip") in names else names[0] if names else None
    last = next((c.get("frames") for c in req.get("candidates") or [] if c["name"] == clip), None)
    if isinstance(frames, list) and len(frames) == 2 and all(isinstance(f, int) and f >= 0 for f in frames):
        out["frames"] = [min(f, last - 1) if isinstance(last, int) else f for f in sorted(frames)]
    if conf in CONFIDENCE:
        out["confidence"] = conf
    out["render"] = {"draft": 480}
    if isinstance(render, dict) and isinstance(render.get("steps"), list) and render["steps"]:
        out["render"]["steps"] = render["steps"]
    if clip:
        out["clip"] = clip
    dropped = [key for key, v in (("frames", frames), ("confidence", conf)) if v is not None and key not in out]
    return {**out, **({"dropped": dropped} if dropped else {}), **({"problem": why} if why else {})}


def proposals_of(got: Json, req: Json) -> tuple[list[Json], int]:
    """The answer's proposals, the most useful first, and how many were left out. None is dropped without a line."""
    raw, most = got.get("proposals"), 1 if req["kind"] == "plan" else MOST
    if raw is None:
        return [], 0
    if not isinstance(raw, list):
        raw = [raw]
    out = [proposal(p, k, req) for k, p in enumerate(raw[:most], 1)]
    for p in out:
        if "problem" in p:
            say(f"The proposal {p.get('title') or p['id']} cannot be used: {p['problem']}.")
    if len(raw) > most:
        say(f"It wrote {len(raw)} proposals; the first {most} count.")
    return out, max(0, len(raw) - most)


# ------------------------------------------------------------------ a director's plan, tried by the renderer


def whole_plan(p: Json) -> Json | None:
    """The plan a proposal brings whole, or None."""
    for c in p["changes"]:
        if isinstance(c, dict) and c.get("target") == "plan" and c.get("path") in ("", None):
            return c["to"] if isinstance(c.get("to"), dict) else None
    return None


def resolve_command(a: argparse.Namespace, plan: Path, out: Path, concept: str) -> list[str]:
    argv = [sys.executable, str(RENDERER), str(plan), str(out), "--resolve-only", "--concept", concept]
    argv += ["--max-long", "1920", "--layers-dir", a.layers_dir, "--mattes-dir", a.mattes_dir]
    return argv + (["--photo-a", a.photo_a, "--photo-b", a.photo_b] if a.photo_a else [])


def try_plan(a: argparse.Namespace, p: Json, req: Json, work: Path) -> Json:
    """{ok, said, unplaced}: whether the renderer finds everything the plan names. It draws no frame, 6 to 10 s."""
    plan = whole_plan(p) or {}
    plan.setdefault("pair", req.get("pair"))
    if plan["pair"] != req.get("pair"):
        return {"ok": False, "said": f"the plan is for {plan['pair']}, and this job's pair is {req.get('pair')}"}
    concepts = plan.get("concepts")
    if not isinstance(concepts, list) or not concepts or not isinstance(concepts[0], dict) or not concepts[0].get("id"):
        return {"ok": False, "said": "the plan holds no concept with an id"}
    file, out = work / f"plan_{p['id']}.json", work / f"resolve_{p['id']}"
    file.write_text(json.dumps(plan, indent=1))
    argv = resolve_command(a, file, out, str(concepts[0]["id"]))
    try:
        r = subprocess.run(argv, check=False, cwd=ROOT, capture_output=True, text=True, timeout=RESOLVE_S)
    except subprocess.TimeoutExpired:
        return {"ok": False, "said": f"the renderer took longer than {RESOLVE_S} s to read the plan"}
    (work / f"resolve_{p['id']}.log").write_text(json.dumps(argv) + "\n" + r.stdout[-4000:] + r.stderr[-4000:])
    if r.returncode:
        why = ([x for x in (r.stderr or r.stdout).splitlines() if x.strip()] or ["it gave no reason"])[-1][:240]
        if why.startswith("KeyError: "):
            why = f"a part of it has no {why[10:]}"
        return {"ok": False, "said": f"the renderer cannot read the plan: {why}"}
    with contextlib.suppress(OSError, ValueError):
        missing = json.loads((out / "info.json").read_text()).get("unplaced") or []
        if missing:
            what = "; ".join(f"{m.get('name')}: {m.get('why')}" for m in missing)
            return {"ok": False, "said": f"the renderer cannot place {what}", "unplaced": missing}
        return {"ok": True, "said": "the renderer found everything the plan names"}
    return {"ok": False, "said": "the renderer wrote no result for the plan"}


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


def end_of(told: Transcript, code: int, note: str, usd: float, draft: Path) -> None:
    """Refuses a run that did not end well. One that reached its cap after it had written its answer counts."""
    if told.end is None:
        raise Failed(f"Claude stopped before its result (exit {code})" + (f": {note[:200]}" if note else ""))
    if told.end.get("subtype") == "error_max_budget_usd":
        if draft.is_file():
            say(f"The run reached its cap of ${usd:.2f} after it had written its answer.")
            return
        raise Failed(f"the run reached its cap of ${usd:.2f} before it gave an answer")
    if told.end.get("is_error") or code:
        why = Transcript.first_line(told.end.get("result") or told.end.get("errors") or told.end.get("subtype"))
        raise Failed(f"the run ended with an error: {why}")


def spent(end: Json | None, usd: float) -> Json:
    """What the run cost at the API's list price, its turns and its time, beside the cap it had."""
    e = end or {}
    out: Json = {"cap_usd": usd}
    if isinstance(e.get("total_cost_usd"), int | float):
        out["usd"] = round(float(e["total_cost_usd"]), 4)
    out |= {k: e[old] for k, old in (("turns", "num_turns"), ("ms", "duration_ms")) if e.get(old)}
    return out


def look(a: argparse.Namespace) -> None:
    request, out = Path(a.request).resolve(), Path(a.out).resolve()
    req = read_request(request)
    if out.name != request.name:
        raise Failed(f"the answer to {request.name} carries the same name, not {out.name}")
    if out.exists():
        raise Failed(f"{request.name} is answered already")
    clips = clips_of(req)
    work = out.with_suffix("")
    command = claude_command(a.claude, a.model, a.usd, request, clips, work)
    if a.print_command:
        print(json.dumps(command, indent=1))
        return
    work.mkdir(parents=True, exist_ok=True)
    for old in (DRAFT, REPORT):  # an earlier attempt's words are not this run's
        (work / old).unlink(missing_ok=True)
    pictures = pictures_of(req, work)
    if req["kind"] == "plan" and not any((work / "photos").iterdir()):
        raise Failed("no photo of this job could be read, so there is nothing to plan from")
    names = ", ".join(c["name"] for c in clips)
    what = f"the request and the frames of {names}" if clips else "the request and copies of your photos"
    say(f"Claude gets {what}. It writes in answers/{work.name}/ only, and may cost ${a.usd:.2f}.")
    told = Transcript(work, len(clips))
    try:
        brief = brief_text(request, req, clips, work, a.usd, pictures)
        code, note = run_claude(command, brief, work, told.line)
    finally:
        shutil.rmtree(work / ".claude", ignore_errors=True)  # an empty folder that the program leaves where it stands
    end_of(told, code, note, a.usd, work / DRAFT)
    got = read_draft(work / DRAFT)
    rows = check(got, req) if clips else {}
    proposals, left_out = proposals_of(got, req)
    if req["kind"] == "plan" and not proposals:
        raise Failed("Claude's answer holds no proposal")
    for p in proposals:
        if a.layers_dir and "problem" not in p and whole_plan(p) is not None:
            say("The renderer reads the plan, without drawing a frame.")
            p["resolve"] = try_plan(a, p, req, work)
            say(p["resolve"]["said"][0].upper() + p["resolve"]["said"][1:] + ".")
    answer: Json = {
        "at": dt.datetime.now().isoformat(timespec="milliseconds"),
        "by": f"{a.model}, a run the studio started",
        "candidates": rows,
        "proposals": proposals,
        "cost": spent(told.end, a.usd),
    }
    if left_out:
        answer["left_out"] = left_out
    if isinstance(got.get("note"), str) and got["note"].strip():
        answer["note"] = one_line(got["note"])
    if (work / REPORT).is_file():
        answer["report"] = f"answers/{work.name}/{REPORT}"
    else:
        say("It wrote no report; its answer stands without one.")
    place(answer, out)
    for name, row in rows.items():
        say(f"{name}: {row['verdict']}. {row['note']}")
    for p in proposals:
        if "problem" not in p:
            say(f"It proposes: {p['title']}")


def dollars(text: str) -> float:
    v = float(text)
    if not 0 < v <= 100:
        raise argparse.ArgumentTypeError("an amount above 0 and up to 100")
    return v


def main() -> int:
    ap = argparse.ArgumentParser(description="Have a headless Claude Code run look at a job's rendered clips.")
    ap.add_argument("--request", required=True, metavar="FILE", help="the job's request, requests/<kind>_<stamp>.json")
    ap.add_argument("--out", required=True, metavar="FILE", help="the answer the studio reads, answers/<the same name>")
    ap.add_argument("--claude", required=True, metavar="PROGRAM", help="the claude program")
    ap.add_argument("--model", default=MODELS[0], choices=MODELS, help="the model that looks (default %(default)s)")
    ap.add_argument("--usd", type=dollars, default=USD, help="the most the run may cost, in dollars (default %(default)s)")
    ap.add_argument("--layers-dir", default="", help="a director job's layer tables: a proposed plan is then resolved")
    ap.add_argument("--mattes-dir", default="", help="the mattes beside those tables")
    ap.add_argument("--photo-a", default="", help="photo A of a director job made from two picked photos")
    ap.add_argument("--photo-b", default="", help="photo B of the same job")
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
