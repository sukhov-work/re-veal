#!/usr/bin/env python3
"""A stand-in for the `claude` program in the unit tests: `claude -p … --output-format stream-json` with the brief on
stdin, as scripts/research/second_look.py starts it. Its events are the ones a real run of version 2.1.358 printed on
2026-12-27 (init, assistant blocks, tool results, result), with the keys the script reads.

It works in its own folder, as the real run does: a report, a crop and the draft answer `answer.json`. It keeps what it
was started with in `seen.json` there. FAKE_CLAUDE steers it:
- `silent` ends without an answer; `verdict` gives a verdict of its own words; `md5` judges another clip; `missing`
  leaves the last clip out; `broken` writes half a JSON; `error` ends as a refused sign-in does; `dies` prints one line
  on stderr and no result;
- `slow=3` waits that many seconds after it opened the first clip; `stubborn=3` does so and ignores SIGTERM.
"""

from __future__ import annotations

import json
import os
import re
import signal
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path.cwd()
MODE, _, SECONDS = os.environ.get("FAKE_CLAUDE", "").partition("=")


def emit(**event: Any) -> None:
    print(json.dumps(event), flush=True)


def assistant(*blocks: dict[str, Any]) -> None:
    emit(type="assistant", message={"role": "assistant", "content": list(blocks)}, parent_tool_use_id=None)


def text(t: str) -> dict[str, Any]:
    return {"type": "text", "text": t}


def tool(name: str, **given: Any) -> dict[str, Any]:
    return {"type": "tool_use", "id": "toolu_1", "name": name, "input": given}


def result(content: Any, error: bool = False) -> None:
    block = {"type": "tool_result", "tool_use_id": "toolu_1", "content": content, "is_error": error}
    emit(type="user", message={"role": "user", "content": [block]}, parent_tool_use_id=None)


def ended(error: bool = False, said: str = "") -> None:
    emit(type="result", subtype="success", is_error=error, duration_ms=83_400, num_turns=7, total_cost_usd=0.2018)
    if said:
        print(said, file=sys.stderr)


def main() -> int:
    argv, brief = sys.argv[1:], sys.stdin.read()
    if MODE == "stubborn":
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    marks = {k: v for k, v in os.environ.items() if k.startswith(("CLAUDE", "AI_AGENT"))}
    (HERE / "seen.json").write_text(json.dumps({"argv": argv, "brief": brief, "env": marks, "pid": os.getpid()}))
    model = argv[argv.index("--model") + 1]
    if MODE == "dies":
        print("a notice", file=sys.stderr)
        print("error: unknown option", file=sys.stderr)
        return 1
    emit(type="system", subtype="init", model=model, claude_code_version="2.1.358", apiKeySource="none", tools=["Bash"])
    if MODE == "error":
        assistant(text("Not logged in · Please run /login"))
        emit(type="result", subtype="success", is_error=True, result="Not logged in · Please run /login", num_turns=1)
        return 1
    clips = re.findall(r"^\d+\. (\S+): (/.+\.mp4) \(.* md5 (\w{32})\)$", brief, re.M)
    rows: dict[str, Any] = {}
    for i, (name, path, md5) in enumerate(clips, 1):
        assistant(text(f"LOOK {i} {len(clips)}\nI open {name} and count its frames."))
        assistant(tool("Bash", command=f"python {HERE}/cut.py", description=f"Cut crops of {name}"))
        result("frames 12")
        if i == 1 and SECONDS:
            time.sleep(float(SECONDS))
        assert Path(path).is_file(), path
        rows[name] = {"verdict": "READY WITH A NOTE", "judged_md5": md5, "note": f"{name} doubles\nat the middle."}
    (HERE / "crop.jpg").write_bytes(b"a crop")
    assistant(tool("Read", file_path=str(HERE / "crop.jpg")))
    result([{"type": "image", "source": {"type": "base64", "data": "AAAA"}}])
    assistant(tool("Bash", command="git status"))
    result("Permission to use Bash has been denied because Claude Code is running in don't ask mode.", error=True)
    assistant(tool("Bash", command="python x.py\nmore"))
    result("Exit code 1\nTraceback (most recent call last):\nOSError: no such clip", error=True)
    last = clips[-1][0]
    if MODE == "verdict":
        rows[last]["verdict"] = "LOOKS FINE"
    elif MODE == "md5":
        rows[last]["judged_md5"] = "0" * 32
    elif MODE == "missing":
        rows.pop(last)
    asked = json.loads(Path(re.findall(r"^- The request: (.+)$", brief, re.M)[0]).read_text())
    for key in set(asked["answer"]["shape"]["candidates"]["<name>"]) - {"verdict", "judged_md5", "note"}:
        for row in rows.values():
            row[key] = f"the {key}"
    if MODE != "silent":
        (HERE / "report.md").write_text("a report\n")
        body = json.dumps({"candidates": rows})
        (HERE / "answer.json").write_text(body[: len(body) // 2] if MODE == "broken" else body)
        assistant(tool("Write", file_path=str(HERE / "answer.json"), content="…"))
        result("File created successfully")
    (HERE / ".claude" / ".cc-writes").mkdir(parents=True)  # what the real program leaves in its folder
    ended()
    return 0


if __name__ == "__main__":
    sys.exit(main())
