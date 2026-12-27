"""What the sessions learned, as one JSON object per flow for the director's request (design note of 2026-12-27,
section 5): the recipes without their triggers, the fault rows, and what must never be proposed, with its scope.

A recipe's `start` and a fault's `fix` are written short, as {"<target> <key>": value}: "knob render.seconds", "set guard",
"plan /timeline/<leg>/n", "technique". The director writes a change in the full shape, which its brief shows.

A flow gets what its clip can use. A job on two photos can switch among three flows, so each of them gets the eight
recipes for two photos and its own fault rows. The bound is 30 KB a flow as the request's file writes it, and
tests/test_faults.py measures it."""

from __future__ import annotations

from typing import Any

from reveal_studio.fs import Json
from reveal_studio.registry.faults import FAULTS, Fault
from reveal_studio.registry.recipes import RECIPES, Recipe
from reveal_studio.registry.rulings import NEVER_PROPOSE, RULINGS, SCOPED, Ruling, flow_of


def _value(v: Any) -> str:
    """A ruled-out value in words."""
    if not isinstance(v, dict):
        return f"= {str(v).lower() if isinstance(v, bool) else v}"
    words = {"min": "{} or more", "above": "above {}", "below": "below {}", "max_points": "{} points or fewer"}
    for key, text in words.items():
        if key in v:
            return text.format(v[key])
    return "any" if "any" in v else " or ".join(map(str, v["in"]))


def _short(changes: list[Json]) -> Json:
    """Changes as {"<target> <key>": value}."""
    out: Json = {}
    for c in changes:
        if c["target"] == "technique":
            out["technique"] = c["to"]
            continue
        key = c["path"] if c["target"] == "plan" else c["key"] if c["target"] == "set" else f"{c['stage']}.{c['key']}"
        out[f"{c['target']} {key}"] = c["to"]
    return out


def _recipe(r: Recipe) -> Json:
    """A recipe as JSON. A loop's start is its plan for the fewest stills it takes."""
    start: Any = r["start"]
    start = start(3 if r["kind"] in ("one_motion", "one_subject") else 2, {}) if callable(start) else _short(start)
    keys = ("id", "title", "flow", "kind", "when", "asks", "show_first", "status", "evidence", "provisional", "needs")
    out: Json = {k: r[k] for k in keys if r[k]}  # type: ignore[literal-required]  # 2026-12-27: keys of Recipe
    out["start"] = start
    out |= {"gap": r["gap"]} if r["gap"] else {}
    return out | {"source": r["source"]}


def _fault(f: Fault) -> Json:
    row = {**f, "fix": _short(f["fix"])}
    return {k: v for k, v in row.items() if k != "flow" and v}


def _ruling(r: Ruling, scope: str) -> Json:
    return {"what": f"{r['knob']} {_value(r['value'])}", "scope": scope, "why": r["why"], "source": r["source"]}


def never_for(flow: str) -> list[Json]:
    """What the director must not propose for a flow: the ruled-out values, those ruled out under a condition, and what
    no setting names."""
    rows = [_ruling(r, "everywhere") for r in RULINGS if flow_of(r["knob"]) == flow]
    rows += [_ruling(r, r["when"]["says"]) for r in SCOPED if flow_of(r["knob"]) == flow]
    return rows + [{k: n[k] for k in ("what", "scope", "source")} for n in NEVER_PROPOSE if flow in n["flows"]]


def knowledge_for(flow: str) -> Json:
    """{"recipes": [...], "faults": [...], "never": [...]} for one flow, plain JSON."""
    return {
        "recipes": [_recipe(r) for r in RECIPES if (r["flow"] == "loop") == (flow == "loop")],
        "faults": [_fault(f) for f in FAULTS if f["flow"] == flow],
        "never": never_for(flow),
    }
