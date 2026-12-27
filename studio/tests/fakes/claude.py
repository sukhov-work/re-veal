#!/usr/bin/env python3
"""A stand-in for the `claude` program in the unit tests: `claude -p … --output-format stream-json` with the brief on
stdin, as scripts/research/second_look.py starts it. Its events are the ones a real run of version 2.1.358 printed on
2026-12-27 (init, assistant blocks, tool results, result), with the keys the script reads.

It works in its own folder, as the real run does: a report, a crop and the draft answer `answer.json`. It keeps what it
was started with in `seen.json` there. FAKE_CLAUDE steers it:
- `silent` ends without an answer; `verdict` gives a verdict of its own words; `md5` judges another clip; `missing`
  leaves the last clip out; `broken` writes half a JSON; `error` ends as a refused sign-in does; `dies` prints one line
  on stderr and no result;
- `slow=3` waits that many seconds after it opened the first clip; `stubborn=3` does so and ignores SIGTERM;
- `budget` ends at the cap without an answer, `budget_late` after it wrote one.

Proposals (2026-12-27; the request's `targets` say what may change, as for the real program):
- `propose`: NOT READY with two proposals, the second with a value out of its range;
- `ready=2`: NOT READY with one proposal, until the job's second answer, which says READY and proposes nothing;
- `odd`: seven proposals, one without a title, one with a target nobody knows, one with frames that are no pair;
- `none`: NOT READY and no proposal; `text`: a text in place of the list.
A request for a plan is answered with one proposal: a loop's or a director job's whole plan, else a setting.
`unplaced` names a thing the renderer cannot place in the director's plan, `chatty` writes two plans.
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


def proposal(asked: dict[str, Any], step: int = 0) -> dict[str, Any]:
    """One change that the studio's check takes, from the request's own rows: what a real run does with more thought."""
    rows = {t.get("key") or t.get("path"): t for t in asked["targets"]}
    flow = asked["flow"]
    if flow == "loop":
        at = "/timeline/1/n"
        now = rows["/timeline/<i>/n"]["at"][at]
        change = {"target": "plan", "path": at, "from": now, "to": now + 4 + step}
    elif flow == "director":
        change = {
            "target": "set",
            "stage": "render",
            "key": "end_band",
            "from": rows["end_band"]["now"],
            "to": 0.4 + step,
        }
    else:
        now = rows["seconds"]["now"]
        change = {"target": "knob", "stage": "render", "key": "seconds", "from": now, "to": round(now + 0.2 + step, 2)}
    return {
        "title": "Give the change\nmore time",
        "why": "Frames 1 to 3: the square jumps.",
        "changes": [change],
        "frames": [1, 3],
        "expect": "It moves over more frames.",
        "confidence": "high",
        "render": {"draft": 480},
    }


def out_of_range(asked: dict[str, Any]) -> dict[str, Any]:
    p = proposal(asked)
    p["title"] = "Far too much time"
    p["changes"][0]["to"] = {"loop": -3, "director": "wide"}.get(asked["flow"], 50)
    return p


def plan_for(asked: dict[str, Any]) -> dict[str, Any]:
    """The one proposal of a run without a clip."""
    p = {"title": "One slow change", "why": "Both photos show the same square.", "expect": "A calm clip."}
    if asked["flow"] == "loop":
        steps = [{"key": 0, "hold": 4}, {"to": 1, "n": 5, "method": "rife", "ease": "sine"}]
        steps += [{"key": 1, "hold": 4}, {"to": 0, "n": 5, "method": "rife", "ease": "sine"}]
        plan: dict[str, Any] = {"title": "one slow change", "timeline": steps}
    elif asked["flow"] == "director":
        beat = {"name": "lift", "by": "keyframe_chain", "window": [0.2, 1.0], "params": {"direct": True}}
        beat |= {"a": {"kind": "all"}, "b": None, "mix": "none"}
        if MODE == "unplaced":
            beat["name"] = "unplaced"
        plan = {"pair": asked["pair"], "relation": "unrelated", "concepts": [{"id": "c1", "idea": "it brightens"}]}
        plan["concepts"][0] |= {"transforms": [beat], "helper": None, "container": {"in": "B", "kind": "none"}}
    else:
        return {**proposal(asked), **p}
    return {**p, "changes": [{"target": "plan", "path": "", "to": plan}]}


def proposals(asked: dict[str, Any]) -> Any:
    if asked["kind"] == "plan":
        return [plan_for(asked)] * (2 if MODE == "chatty" else 1)
    if MODE == "propose":
        return [proposal(asked), out_of_range(asked)]
    if MODE == "ready":
        return [] if ready(asked) else [proposal(asked)]
    if MODE == "odd":
        good = proposal(asked)
        untitled = {k: v for k, v in good.items() if k != "title"}
        stranger = {**good, "changes": [{"target": "colour", "to": 1}]}
        return [good, untitled, stranger, {**good, "frames": "all of them"}, good, good, good]
    return "slow it down" if MODE == "text" else []


def ready(asked: dict[str, Any]) -> bool:
    """Whether this is the look that finds nothing: the job's answers so far, and this one."""
    return MODE == "ready" and len(list(HERE.parent.glob("skeptic_*.json"))) + 1 >= int(SECONDS)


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
    asked = json.loads(Path(re.findall(r"^- The request: (.+)$", brief, re.M)[0]).read_text())
    if MODE == "budget":
        emit(type="result", subtype="error_max_budget_usd", is_error=True, num_turns=9, total_cost_usd=1.0312)
        return 1
    rows: dict[str, Any] = {}
    for i, (name, path, md5) in enumerate(clips, 1):
        assistant(text(f"LOOK {i} {len(clips)}\nI open {name} and count its frames."))
        assistant(tool("Bash", command=f"python {HERE}/cut.py", description=f"Cut crops of {name}"))
        result("frames 12")
        if i == 1 and SECONDS and MODE in ("slow", "stubborn"):
            time.sleep(float(SECONDS))
        assert Path(path).is_file(), path
        rows[name] = {"verdict": "READY WITH A NOTE", "judged_md5": md5, "note": f"{name} doubles\nat the middle."}
        if MODE in ("propose", "ready", "odd", "none", "text"):
            rows[name]["verdict"] = "READY" if ready(asked) else "NOT READY"
    (HERE / "crop.jpg").write_bytes(b"a crop")
    assistant(tool("Read", file_path=str(HERE / "crop.jpg")))
    result([{"type": "image", "source": {"type": "base64", "data": "AAAA"}}])
    assistant(tool("Bash", command="git status"))
    result("Permission to use Bash has been denied because Claude Code is running in don't ask mode.", error=True)
    assistant(tool("Bash", command="python x.py\nmore"))
    result("Exit code 1\nTraceback (most recent call last):\nOSError: no such clip", error=True)
    last = clips[-1][0] if clips else ""
    if MODE == "verdict":
        rows[last]["verdict"] = "LOOKS FINE"
    elif MODE == "md5":
        rows[last]["judged_md5"] = "0" * 32
    elif MODE == "missing":
        rows.pop(last)
    for key in set(asked["answer"]["shape"]["candidates"].get("<name>") or {}) - {"verdict", "judged_md5", "note"}:
        for row in rows.values():
            row[key] = f"the {key}"
    if MODE != "silent":
        (HERE / "report.md").write_text("a report\n")
        whole: dict[str, Any] = {"candidates": rows, "proposals": proposals(asked)}
        if not clips:
            whole = {"note": "A calm\nchange.", "proposals": whole["proposals"]}
        body = json.dumps(whole)
        (HERE / "answer.json").write_text(body[: len(body) // 2] if MODE == "broken" else body)
        assistant(tool("Write", file_path=str(HERE / "answer.json"), content="…"))
        result("File created successfully")
    (HERE / ".claude" / ".cc-writes").mkdir(parents=True)  # what the real program leaves in its folder
    if MODE == "budget_late":
        emit(type="result", subtype="error_max_budget_usd", is_error=True, num_turns=9, total_cost_usd=1.0312)
        return 1
    ended()
    return 0


if __name__ == "__main__":
    sys.exit(main())
