"""The job's clips as takes: what each one changed against the take before it, in words, with its picture and whether he
kept it (the critique of 2026-12-27, finding 10)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.plans import resolve_plan
from reveal_studio.jobs.takes import looks, picked
from reveal_studio.jobs.work import Working
from reveal_studio.registry.flows import stage_def
from reveal_studio.views.proposals import change_words

SAID = 4
"""The most changes a take names; the rest are counted."""
ASIDE = ("name", "draft", "plan", "set")
"""What `what` compares another way, or not at all: a clip's name, its size, its plan, its `--set` table."""
UNSAID = ("title", "gag", "provenance", "seq", "in", "pair")
"""The keys of a plan that show in no frame."""


def _plan(settings: Settings, d: Path, job: Json, rec: Json) -> Any:
    ref = (rec.get("part") or {}).get("of") or (rec.get("knobs") or {}).get("plan")
    try:
        return read_json(resolve_plan(settings, d, str(ref), job["flow"])) if ref else None
    except StudioError:
        return None


def _plan_rows(a: Any, b: Any) -> list[Json]:
    """The changes from one plan to the next, a value each; a list whose length moved is one change."""
    out: list[Json] = []

    def walk(x: Any, y: Any, path: str) -> None:
        if isinstance(x, dict) and isinstance(y, dict):
            for k in dict.fromkeys([*x, *y]):
                if path or k not in UNSAID:
                    walk(x.get(k), y.get(k), f"{path}/{k}")
        elif isinstance(x, list) and isinstance(y, list) and len(x) == len(y) and any(isinstance(v, dict) for v in x):
            for i, (v, w) in enumerate(zip(x, y, strict=True)):
                walk(v, w, f"{path}/{i}")
        elif x != y:
            out.append({"target": "plan", "path": path, "from": x, "to": y})

    walk(a, b, "")
    return out


def _said(job: Json, plan: Any, c: Json) -> str:
    w = change_words(job, plan, c)
    lists = isinstance(c["from"], list) and isinstance(c["to"], list)
    if c["target"] == "plan" and c["path"].count("/") == 1 and lists:
        return f"{w['what']}: {len(c['from'])} → {len(c['to'])}"  # "the steps of the clip: 4 → 3"
    return f"{w['what']} {w['from']} → {w['to']}"


def changes_between(settings: Settings, d: Path, job: Json, a: Json, b: Json) -> list[str]:
    """What the run `b` changed against the run `a`, a sentence each."""
    ka, kb = a.get("knobs") or {}, b.get("knobs") or {}
    out = ["the full size"] if ka.get("draft") and not kb.get("draft") else []
    rows: list[Json] = [
        {"target": "knob", "stage": b["stage"], "key": k["key"], "from": ka.get(k["key"]), "to": kb.get(k["key"])}
        for k in stage_def(job["flow"], b["stage"])["knobs"]
        if k["key"] not in ASIDE and ka.get(k["key"], k["default"]) != kb.get(k["key"], k["default"])
    ]
    sa, sb = ka.get("set") or {}, kb.get("set") or {}
    rows += [
        {"target": "set", "stage": "render", "key": k, "from": sa.get(k), "to": sb.get(k)}
        for k in dict.fromkeys([*sa, *sb])
        if sa.get(k) != sb.get(k)
    ]
    pa, pb = _plan(settings, d, job, a), _plan(settings, d, job, b)
    if isinstance(pa, dict) and isinstance(pb, dict):
        rows += _plan_rows(pa, pb)
    out += [_said(job, pb, c) for c in rows]
    return out if len(out) <= SAID else [*out[: SAID - 1], f"{len(out) - SAID + 1} more"]


def _same_but_size(settings: Settings, d: Path, job: Json, a: Json, b: Json) -> bool:
    """Whether two renders hold the same settings and the same plan, their names and their sizes aside."""
    ka, kb = a.get("knobs") or {}, b.get("knobs") or {}
    keys = [(k["key"], k["default"]) for k in stage_def(job["flow"], "render")["knobs"] if k["key"] not in ASIDE]
    if a["stage"] != b["stage"] or a.get("part") or b.get("part") or (ka.get("set") or {}) != (kb.get("set") or {}):
        return False
    if any(ka.get(k, default) != kb.get(k, default) for k, default in keys):
        return False
    if ka.get("plan") == kb.get("plan"):  # a saved plan never changes under its name
        return True
    return not _plan_rows(_plan(settings, d, job, a), _plan(settings, d, job, b))


def _directed(settings: Settings, d: Path, job: Json, rec: Json) -> bool:
    """A directed clip that goes from A to B with no generated still between: two pictures lie over each other in it."""
    if job["flow"] != "director":
        return False
    plan, cid = _plan(settings, d, job, rec), (rec.get("knobs") or {}).get("concept")
    rows = [c for c in (plan or {}).get("concepts") or [] if isinstance(c, dict)]
    c = next((x for x in rows if x.get("id") == cid), rows[0] if rows else {})
    return any((t.get("params") or {}).get("direct") is True for t in c.get("transforms") or [] if isinstance(t, dict))


def takes_of(settings: Settings, d: Path, job: Json, cands: list[Json], recs: list[Json]) -> list[Json]:
    """The candidates the page lists, in the order given, each with `thumb`, `kept`, `preview`, `what`, `no_still` and,
    for a preview, `same`. A draft names in `full` the newest full render of its own settings, null without one. `apart`
    says that a clip was made with other settings than the ones the next render starts from. Of the previews he did not
    keep, the newest one alone is listed."""
    by_out = {r.get("out_final"): r for r in recs if r["state"] == "done"}
    kept, only_looks = set(picked(d)), set(looks(settings, d, recs))
    made = {id(c): by_out.get(c["path"]) or {} for c in cands}
    passing = [c for c in cands if made[id(c)].get("preview") and (c["kind"], c["name"]) not in kept]
    newest = max(passing, key=lambda c: str(made[id(c)]["started"]), default=None)
    before: Json | None = None
    said: dict[int, list[str]] = {}
    for c in sorted(cands, key=lambda c: str(made[id(c)].get("started") or c["mtime"])):
        rec = made[id(c)]
        if not rec:
            continue
        if before and before["stage"] == rec["stage"]:
            said[id(c)] = changes_between(settings, d, job, before, rec)
        if (c["kind"], c["name"]) not in only_looks:
            before = rec
    wholes = [(made[id(c)], c["name"]) for c in cands if c["kind"] == "full" and made[id(c)].get("stage") == "render"]
    wholes.sort(key=lambda w: str(w[0]["started"]), reverse=True)
    base = Working(settings, d, job).record_of("render") if wholes or len(cands) > 1 else None
    out = []
    for c in cands:
        rec = made[id(c)]
        if c in passing and c is not newest:
            continue
        drawn = wholes if c["kind"] == "draft" and rec else []
        twin = next((n for r, n in drawn if _same_but_size(settings, d, job, rec, r)), None)
        v = re.sub(r"[^0-9a-f]", "", str(c.get("md5_mp4") or ""))[:8]
        c |= {
            "thumb": f"/api/jobs/{job['id']}/thumb/render/{c['kind']}/{c['name']}?v={v}" if v else None,
            "kept": (c["kind"], c["name"]) in kept,
            "preview": c is newest,
            "what": said.get(id(c), []),
            "no_still": _directed(settings, d, job, rec),
            "full": twin,
            "apart": bool(base and rec.get("stage") == "render" and not _same_but_size(settings, d, job, rec, base)),
        }
        out.append(c | ({"same": rec["same"]} if c is newest and "same" in rec else {}))
    return out
