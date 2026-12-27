"""The proposals as the page draws them: GET /api/jobs/<id>/proposals (jobs/proposals.py has the states).

  {"proposals": [{...the proposal..., "words": [{"what", "from", "to", "hint"}]}], "caps": {"usd", "looks"},
   "last": {"request", "verdict", "note", "cost"} | null}

`words` says every change in the page's own words, "the clip's length: 1.5 → 2" (registry/called.py). `last` is the
newest answer: what Claude said of the one clip it looked at, and what the run cost.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.changes import Coerce, tokens
from reveal_studio.jobs.proposals import proposals_of
from reveal_studio.jobs.work import effective
from reveal_studio.registry.called import CHOICES, called_knob, called_plan, called_set, place_of
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import flow_def
from reveal_studio.registry.recipes import BY_ID
from reveal_studio.registry.schema import entry_for

LONGEST = 60


def _list(v: Any) -> list[Any]:
    return v if isinstance(v, list) else []


def value_words(v: Any) -> str:
    """A value on a card: yes and no, the numbers of a list, how many parts a structure has."""
    if v is None:
        return "not set"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, list) and not any(isinstance(x, dict | list) for x in v):
        text = ", ".join(value_words(x) for x in v) or "empty"
    elif isinstance(v, list):
        text = f"{len(v)} parts" if len(v) != 1 or not isinstance(v[0], dict) else value_words(v[0]) or "1 part"
    elif isinstance(v, dict):
        flat = {
            k: x
            for k, x in v.items()
            if not isinstance(x, dict) and not any(isinstance(y, dict | list) for y in _list(x))
        }
        text = ", ".join(f"{k} {value_words(x)}" for k, x in flat.items())
    else:
        text = f"{v:g}" if isinstance(v, float) else CHOICES.get(str(v), str(v))
    return text if len(text) <= LONGEST else text[: LONGEST - 1] + "…"


def plan_words(plan: Any, flow: str) -> str:
    """A whole plan in a few words: a loop's steps and frames, a directed clip's idea."""
    if not isinstance(plan, dict):
        return "no plan yet"
    if flow == "loop":
        rows = [s for s in plan.get("timeline") or [] if isinstance(s, dict)]
        frames = sum(int(n) for s in rows if isinstance(n := s.get("n", s.get("hold", 1)), int))
        return f"{len(rows)} steps, {frames} frames"
    first = next((c for c in plan.get("concepts") or [] if isinstance(c, dict)), {})
    return str(first.get("idea") or "a plan of its own")


def _plan_row(c: Json, plan: Any, flow: str) -> Json:
    toks = tokens(c["path"])
    if not toks:
        return {"what": "the whole plan", "from": plan_words(c.get("from"), flow), "to": plan_words(c["to"], flow)}
    row = {"what": called_plan(plan, toks), "from": value_words(c.get("from")), "to": value_words(c["to"])}
    if toks[-1] == "-":
        kind = c["to"].get("kind") or c["to"].get("method") if isinstance(c["to"], dict) else None
        return {
            "what": "a new effect" if toks[0] == "effects" else "a new step",
            "from": "",
            "to": str(kind or row["to"]),
        }
    if len(toks) == 2 and c["to"] is None:
        return {**row, "from": "there", "to": "taken out"}
    e = entry_for(place_of(plan, toks)[0], toks[-1])
    return {**row, "hint": e["hint"]} if e else row


def change_words(job: Json, plan: Any, c: Json) -> Json:
    """One change as the card shows it. A change of a wrong shape shows its own JSON, so that nothing is hidden."""
    flow, target = str(job["flow"]), c.get("target")
    try:
        if target == "technique":
            to = c["to"]
            title = BY_ID[to["recipe"]]["title"] if to.get("recipe") in BY_ID else str(to.get("recipe") or "")
            return {
                "what": "the technique",
                "from": flow_def(flow)["title"],
                "to": title or flow_def(to["flow"])["title"],
            }
        if target == "plan":
            return _plan_row(c, plan, flow)
        what, hint = "", ""
        if target == "knob":
            what, hint = called_knob(flow, c["stage"], c["key"]), f"knob.{c['stage']}.{c['key']}"
        elif target == "set":
            bare = str(c["key"]).partition("[")[0]
            named = {bare, "<name>." + bare.partition(".")[2]}
            what = called_set(str(c["key"]))
            hint = next((r["hint"] for r in SET_KEYS if r["set_key"] in named), "")
        if what:
            row = {"what": what, "from": value_words(c.get("from")), "to": value_words(c["to"])}
            return {**row, "hint": hint} if hint else row
    except (KeyError, TypeError, AttributeError, StudioError):
        pass
    return {"what": "a change nobody can read", "from": "", "to": json.dumps(c, ensure_ascii=False)[:LONGEST]}


def reason_words(text: str, c: Json, what: str) -> str:
    """The check's reason with the setting's own name in place of its key: "the clip's length is 0.1 to 10, not 50"."""
    for key in (f"{c.get('stage')}.{c.get('key')}", str(c.get("path") or ""), str(c.get("key") or "")):
        if key and text.startswith(f"{key} "):
            return what + text[len(key) :]
    return text


def in_words(job: Json, plan: Any, p: Json) -> Json:
    """The proposal with its changes in words, and its reasons naming the settings as the changes do."""
    words = [change_words(job, plan, c) for c in p["changes"]]
    rows = [
        {**r, "reason": reason_words(r["reason"], p["changes"][r["index"]], words[r["index"]]["what"])}
        for r in p["refused"]
    ]
    said = next(
        (new["reason"] for old, new in zip(p["refused"], rows, strict=True) if old["reason"] == p["reason"]), None
    )
    return {**p, "words": words, "refused": rows, "reason": said or p["reason"]}


def last_answer(d: Path) -> Json | None:
    """The newest answer in short. None before the first."""
    files = [p for p in (d / "answers").glob("*.json") if p.name.startswith(("skeptic_", "plan_"))]
    if not files:
        return None
    f = max(files, key=lambda p: p.stem.split("_", 1)[1])
    got = read_json(f) or {}
    one = list((got.get("candidates") or {}).values())
    said = one[0] if len(one) == 1 else {}
    return {
        "request": f.stem,
        "verdict": said.get("verdict"),
        "note": said.get("note") or got.get("note") or "",
        "cost": got.get("cost"),
        "left_out": got.get("left_out", 0),
    }


def proposals_view(settings: Settings, d: Path, job: Json, coerce: Coerce, caps: Json) -> Json:
    rows = proposals_of(settings, d, job, coerce)
    plan = effective(settings, d, job)["plan"] if rows else None
    return {
        "proposals": [in_words(job, plan, p) for p in rows],
        "caps": caps,
        "last": last_answer(d),
    }
