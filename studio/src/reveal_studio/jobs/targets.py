"""What a request tells the director beside the clips: the settings it may change, what never to propose, what his marks
say, what the job's files measured, and the caps (design note of 2026-12-27, section 5; jobs/grades.py write_request).

`targets` lists every setting a change may name, one row each:

  {"target": "knob", "stage": "render", "key": "seconds", "called": "the clip's length", "type": "float",
   "range": [0.1, 10], "usual": [0.1, 10], "default": 1.0, "now": 1.5, "what": "<its hint>"}
  {"target": "set", "stage": "render", "key": "pane_becomes_view.window", ...}
  {"target": "plan", "path": "/timeline/<i>/n", "at": {"/timeline/1/n": 8, "/timeline/3/n": null}, ...}
  {"target": "technique", "to": [{"flow", "recipe", "title", "when"}, ...]}

- `now` is the value the next render takes: the last run's settings with the changes he has not rendered yet
  (jobs/work.py). A change's `from` is compared with it. Where a clip was made with another value, `differs` says so.
- `range` is a rule: a value outside it is refused (jobs/changes.py). `usual` is the span of the clips he accepted
  (registry/ranges.py) and refuses nothing.
- A loop's plan row holds one key of one kind of step, and `at` its place in every such step of the plan now (null: the
  key is absent). The keys of the methods the plan does not use stand short under `methods`; a request for a first plan
  gets the whole grammar.
- A director job's rows are the `--set` keys that the concept it renders reads.

`rulings` is what the settings of now hold although he ruled it out; the whole table of ruled-out values is
`knowledge.never`. This module reads the job's files and writes one thing: the marks' overlay pictures.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, rel
from reveal_studio.jobs.changes import _path as at_path
from reveal_studio.jobs.changes import same, set_default
from reveal_studio.jobs.marks import FILE, known_sizes, marks_for_request
from reveal_studio.jobs.marks_space import DIRECTOR_LONG, common_canvas
from reveal_studio.jobs.store import TABLES, photo_tables, prep_dir, table_photo
from reveal_studio.jobs.work import Working
from reveal_studio.registry.called import called_entry, called_knob, called_set
from reveal_studio.registry.common import USD_MAX
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.knowledge import knowledge_for
from reveal_studio.registry.ranges import ranges_view
from reveal_studio.registry.recipes import family
from reveal_studio.registry.rulings import stage_warnings
from reveal_studio.registry.schema import (
    GROUPS,
    METHODS,
    PLAN_SCHEMA,
    Entry,
    element_groups,
)
from reveal_studio.registry.signals import signals_for

USD = 1.0
"""The dollars one run of Claude may cost while nobody says more."""
STAGES: dict[str, tuple[str, ...]] = {
    "loop": ("registration", "render"),
    "pair": ("render",),
    "director": ("render",),
    "align": ("align", "render", "finish"),
}
"""The stages whose settings the director may change, per flow: those that make the clip."""
NOT_HIS = frozenset({"name", "draft", "plan", "set", "windows"})
"""Knobs that change no picture: a run's name and draft size belong to one press, the plan is the base the changes stand
on, `--set` has rows of its own, and `windows` is measured only."""
PLAN_NOT = frozenset({"seq", "in", "title", "gag", "crf", "gif_long"})
"""Plan keys that change no frame."""
SIGNALS_NOT = frozenset({"marks", "clip", "maps", "scaled"})
"""Signals a request holds elsewhere or that say nothing to a reader: the line-up's matrices."""
CLIP_NOT = frozenset({"plan", "knobs", "made", "step_of"})
"""What a request leaves out of the clip's signals: the plan and the knobs stand in it already, the two per-frame lists
name steps the clip shows."""
METHOD_GROUPS = [g for g in GROUPS if g.split(".")[0] in METHODS]
EFFECT_GROUPS = [g for g in GROUPS if g.startswith("effect.")]


def request_parts(settings: Settings, d: Path, job: Json, kind: str, chosen: list[Json], body: Json) -> Json:
    """The keys a request gains for the director: see the head of this module. `chosen` are the clips it asks about."""
    w = Working(settings, d, job)
    first = settings.root / chosen[0]["path"] if len(chosen) == 1 else None
    signals = signals_for(d, job, first)
    marks = marks_for_request(settings, d, job)
    knobs = w.knobs(w.pending) if w.flow != "director" or w.plan(w.pending) is not None else {}
    plan = w.plan(w.pending)
    parts: Json = {
        "flow": w.flow,
        "caps": {"usd": usd_of((body.get("caps") or {}).get("usd"))},
        "targets": targets_of(w, knobs, plan, whole=kind == "plan"),
        "plan": plan,
        "waiting": [{k: v for k, v in p.items() if k in ("target", "path", "stage", "key", "to")} for p in w.pending],
        "differs": {c["name"]: rows for c in chosen if (rows := differs(c, knobs, plan))},
        "rulings": held_rulings(w, knobs, plan, signals),
        "knowledge": knowledge_for(w.flow),
        "signals": short_signals(signals),
        "marks": marks["marks"],
        "overlays": marks["overlays"],
        "photos": photos_of(settings, d, job),
    }
    if w.flow == "loop" and kind != "plan":
        parts["methods"] = other_methods(plan)
    if w.flow == "director":
        parts |= scene_of(settings, d, job)
    return parts


def usd_of(v: Any) -> float:
    if v is None:
        return USD
    if isinstance(v, bool) or not isinstance(v, int | float) or not 0 < v <= USD_MAX:
        why = f"the cap of one run is an amount in dollars, above 0 and up to {USD_MAX:g}"
        raise StudioError(why, 400, {"field": "usd"})
    return float(v)


# ------------------------------------------------------------------ the settings


def _row(base: Json, typ: str, choices: Any, rng: Any, usual: Any, default: Any, what: str) -> Json:
    """One row without the fields that say nothing: a range nobody stated, choices a number does not have."""
    more = {"type": typ, "choices": choices, "range": rng, "usual": usual, "default": default}
    return {**base, **{k: v for k, v in more.items() if v is not None}, "what": what}


def _usual(flow: str, key: str) -> list[float] | None:
    r = ranges_view(flow).get(key)
    return [r["min"], r["max"]] if r else None


def targets_of(w: Working, knobs: dict[str, Json], plan: Json | None, whole: bool) -> list[Json]:
    """Every setting a change may name. `whole`: a first plan is asked for: the plan is one row, its grammar whole."""
    rows = knob_rows(w, knobs)
    if w.flow == "loop":
        rows += plan_rows({} if whole or plan is None else plan)
    elif w.flow == "director":
        if plan is not None and not whole:
            rows = [_concepts(r, plan) if r["key"] == "concept" else r for r in rows]
            rows += set_rows(w, knobs["render"])
        if whole:
            rows.append({"target": "plan", "path": "", "called": "the whole plan", "type": "object"})
    rows.append(technique_row(w.flow))
    return rows


def knob_rows(w: Working, knobs: dict[str, Json]) -> list[Json]:
    out = []
    for stage in STAGES[w.flow]:
        held = knobs.get(stage) or {k["key"]: k["default"] for k in w.stages[stage]["knobs"]}
        for k in w.stages[stage]["knobs"]:
            if k["key"] in NOT_HIS:
                continue
            base = {"target": "knob", "stage": stage, "key": k["key"], "called": called_knob(w.flow, stage, k["key"])}
            rng = (k.get("range_by_mode") or {}).get(str(held.get("mode"))) or k["range"]
            row = _row(base, k["type"], k["choices"], rng, _usual(w.flow, f"{stage}.{k['key']}"), None, k["what"])
            out.append({**row, "default": k["default"], "now": held.get(k["key"])})
    return out


def _places(plan: Json) -> dict[str, list[tuple[str, Json]]]:
    """The objects of a loop plan by schema group: ("/timeline/1", the step), and the items of a step's own lists."""
    out: dict[str, list[tuple[str, Json]]] = {"plan": [("", plan)]} if plan else {}
    if isinstance(plan.get("matte"), dict):
        out["matte"] = [("/matte", plan["matte"])]
    for name in ("timeline", "effects"):
        for i, el in enumerate(plan.get(name) or []):
            groups = element_groups(name, el, ["plan"])
            for g in groups:
                out.setdefault(g, []).append((f"/{name}/{i}", el))
            for key in el if isinstance(el, dict) else {}:
                items = el[key] if isinstance(el[key], list) else []
                for j, item in enumerate(items):
                    for g in element_groups(key, item, groups):
                        out.setdefault(g, []).append((f"/{name}/{i}/{key}/{j}", item))
    return out


PATTERN = {"timeline[": "/timeline/<i>/", "effects[": "/effects/<i>/", "matte.": "/matte/"}


def pattern_of(e: Entry) -> str:
    """An entry's place as a pointer with letters for the indexes: `/timeline/<i>/sheets/<j>/carry`."""
    path = e["path"]
    head = next((new for old, new in PATTERN.items() if path.startswith(old)), "/")
    inner = path.split(".")[1:-1] if head != "/matte/" else []
    return head + "".join(f"{part.split('[')[0]}/<j>/" for part in inner) + e["key"]


def plan_rows(plan: Json) -> list[Json]:
    """The rows of a loop's plan: the keys of the steps it has; for an empty plan, the whole grammar by kind of step."""
    places = _places(plan)
    out: list[Json] = [{"target": "plan", "path": "", "called": "the whole plan", "type": "object"}]
    if plan:
        lists = {"/timeline": "a list of steps", "/effects": "a list of effects"}
        out += [{"target": "plan", "path": p, "called": what, "type": "list"} for p, what in lists.items()]
    for e in PLAN_SCHEMA:
        if (e["key"] in PLAN_NOT and e["group"] == "plan") or (plan and e["group"] not in places):
            continue
        base: Json = {"target": "plan", "path": pattern_of(e), "called": called_entry(e)}
        what = str(HINTS[e["hint"]]["what"])
        row = _row(base, e["type"], e["choices"], e["range"], _usual("loop", e["path"]), e["default"], what)
        row |= {k: v for k, v in (("units", e["units"]), ("needed", e["required"] or None)) if v}
        if plan:
            row["at"] = {f"{ptr}/{e['key']}": obj.get(e["key"]) for ptr, obj in places[e["group"]]}
        else:
            row["of"] = GROUPS[e["group"]][2]
        out.append(row)
    return out


def _short(e: Entry) -> str:
    rng = f"{e['range'][0]:g} to {e['range'][1]:g}" if e["range"] else ""
    default = "" if e["default"] is None else f"default {json.dumps(e['default'])}"
    choices = " | ".join(map(str, e["choices"] or []))
    return ", ".join(filter(None, [choices or e["type"], rng, default, e["units"], "needed" if e["required"] else ""]))


def other_methods(plan: Json | None) -> Json:
    """The methods and the effects the plan does not use, each with its keys in short: what a change of
    `/timeline/<i>/method` or a new row of `/effects` has to bring."""
    used = _places(plan or {})
    out: Json = {}
    for g in [*METHOD_GROUPS, *EFFECT_GROUPS]:
        if g not in used:
            out[g] = {e["key"]: _short(e) for e in PLAN_SCHEMA if e["group"] == g}
    return {k: v for k, v in out.items() if v}


NEEDS_KIND = {"a disc container": ("disc",), "a quad or rect container": ("quad", "rect")}


def _reads(row: Json, concept: Json) -> bool:
    """Whether the concept's container is one the key is read under (registry/director.py `when`)."""
    kind = at_path(concept, "container.kind")
    return all(kind in kinds for words, kinds in NEEDS_KIND.items() if str(row["when"]).startswith(words))


def _concepts(row: Json, plan: Json) -> Json:
    """The row of the knob `concept` with the plan's own ideas as its choices; an empty value is the first one."""
    ideas = [c for c in plan["concepts"] if isinstance(c, dict)]
    return {
        **row,
        "choices": [c.get("id") for c in ideas],
        "what": "; ".join(f"{c.get('id')}: {c.get('idea')}" for c in ideas),
    }


def set_rows(w: Working, render: Json) -> list[Json]:
    """The `--set` keys the rendered concept reads, each beat's under its own name."""
    concept = w.concept(w.pending, render)
    beats = [(str(t.get("name")), str(t.get("by"))) for t in concept.get("transforms") or [] if isinstance(t, dict)]
    out = []
    for r in SET_KEYS:
        if r["readonly"] or not _reads(r, concept):
            continue
        named = [f"{name}.{r['key']}" for name, by in beats if by in (r["kinds"] or {})]
        for key in named if r["scope"] == "transform" else [r["set_key"]]:
            own = set_default(concept, key)
            row = _row(
                {"target": "set", "stage": "render", "key": key, "called": called_set(key)},
                r["type"],
                r["choices"],
                r["range"],
                _usual("director", r["hint"]),
                None,
                str(HINTS[r["hint"]]["what"]),
            )
            out.append({**row, "default": own, "now": render["set"].get(key, own)})
    return out


def technique_row(flow: str) -> Json:
    keys = ("flow", "title", "when", "status")
    to = [{"recipe": r["id"], **{k: r[k] for k in keys}} for r in family(flow)]  # type: ignore[literal-required]  # 2026-12-27: keys of Recipe
    return {"target": "technique", "called": "another way to make the clip", "to": to}


# ------------------------------------------------------------------ the state of now against the clip


def differs(clip: Json, knobs: dict[str, Json], plan: Json | None) -> list[str]:
    """Where the settings of now are not the ones the clip was made with. The words a reader needs, one per setting."""
    held = clip.get("knobs")
    if not isinstance(held, dict):
        return ["no run of this job made the clip, so its settings are not known"]
    now = knobs.get("render") or {}
    out = []
    first = next((c.get("id") for c in (plan or {}).get("concepts") or [] if isinstance(c, dict)), None)
    for k, v in now.items():
        unnamed = k == "concept" and {held.get(k) or first, v or first} == {first}  # an empty concept is the first one
        if k not in ("name", "draft", "plan") and k in held and not unnamed and not same(held[k], v):
            out.append(f"{k}: {json.dumps(held[k])} in the clip, {json.dumps(v)} now")
    if plan is not None and now.get("plan") != held.get("plan"):
        out.append(f"the plan: {held.get('plan')} in the clip, {now.get('plan')} now")
    return out


def held_rulings(w: Working, knobs: dict[str, Json], plan: Json | None, signals: Json) -> list[Json]:
    """The ruled-out values the settings of now hold, a loop's plan and a condition of the photos included."""
    out = []
    for stage in STAGES[w.flow]:
        hits = stage_warnings(stage, knobs.get(stage) or {}, plan if stage == "render" else None, signals)
        out += [{k: h[k] for k in ("path", "value", "why")} for h in hits]
    return out


def _round(v: Any) -> Any:
    if isinstance(v, float):
        return round(v, 3)
    if isinstance(v, list):
        return [_round(x) for x in v]
    return {k: _round(x) for k, x in v.items()} if isinstance(v, dict) else v


def short_signals(signals: Json) -> Json:
    """The signals with three decimals, without what the request holds elsewhere (his marks, the clip's plan)."""
    out = {k: v for k, v in signals.items() if k not in SIGNALS_NOT}
    clip = {k: v for k, v in (signals.get("clip") or {}).items() if k not in CLIP_NOT}
    return dict(_round(out | ({"clip": clip} if clip else {})))


# ------------------------------------------------------------------ the pictures and the scene


def photos_of(settings: Settings, d: Path, job: Json) -> list[Json]:
    """The photos a run looks at beside the clips: a loop's stills as they were lined up, else the job's own photos. The
    script hands Claude reduced copies, never these files."""
    if job["flow"] == "loop":
        prep = prep_dir(settings, job)
        frames = (read_json(prep / "prep.json") or {}).get("frames") or []
        rows = [{"called": f"still {i}", "path": rel(prep / f"k{i}.png", settings.root)} for i in range(len(frames))]
        return [r for r in rows if (settings.root / r["path"]).is_file()]
    sizes = known_sizes(settings, d, job)
    return [
        {"called": f"photo {i.get('role')}", "path": i.get("link") or i["path"], "sha256": i["sha256"], "size": size}
        for i, size in zip(job.get("inputs") or [], sizes, strict=True)
    ]


ELEMENT = ("id", "label", "group", "mark", "area_share", "median_disparity")
PAINTED = ("mark", "side", "element", "partner", "meaning", "label", "box", "mean_L", "fit", "light")
"""What marks_to_layers.py measured of a mark on the canvas: its corners, its disc, the light inside it."""


def scene_of(settings: Settings, d: Path, job: Json) -> Json:
    """A director job's scene as the renderer reads it: the canvas both photos stand on, the things of each photo with
    their ids and boxes from the layer tables, and what his marks measure there. A photo without a table has no row."""
    roots = {k: str(job.get(k) or rel(getattr(settings, k), settings.root)) for k in ("layers_dir", "mattes_dir")}
    painted = d / TABLES / "current"
    if (d / FILE).is_file() and painted.exists():  # a catalogued pair's tables with what he painted in them
        roots = {f"{k}_dir": rel(d, settings.root) + f"/{TABLES}/current/{k}" for k in ("layers", "mattes")}
    layers = settings.root / roots["layers_dir"]
    out: Json = {"pair": job["pair"], "canvas": None, **roots, "elements": {}}
    for side in ("A", "B"):
        table = read_json(layers / table_photo(job, side) / "layers.json") or {}
        out["canvas"] = out["canvas"] or table.get("canvas")
        # a catalogued table keeps an element's place under `bbox`, one made from his marks under `box`
        rows = [
            {**{k: e[k] for k in ELEMENT if e.get(k) is not None}, "box": e.get("bbox") or e.get("box")}
            for e in table.get("elements") or []
        ]
        out["elements"][side] = sorted(rows, key=lambda e: -float(e.get("area_share") or 0))
    if out["canvas"] is None:
        a, b = [*known_sizes(settings, d, job), None, None][:2]
        out["canvas"] = list(common_canvas(a, b, DIRECTOR_LONG)) if a and b else None
    marked = (read_json(painted / "tables.json") or {}).get("marks") or []
    out["painted"] = [{k: m[k] for k in PAINTED if m.get(k) is not None} for m in marked]
    out["mattes"] = {side: m.get("count") for side, m in photo_tables(settings, job)[1].items()}
    return out


# ------------------------------------------------------------------ the file


def request_text(req: Json) -> str:
    """The request as JSON that a person can read: a short value on its key's line, a list with a row a line."""
    return _text(req, 0) + "\n"


def _text(v: Any, depth: int) -> str:
    flat = json.dumps(v, ensure_ascii=False)
    pad = " " * (depth + 1)
    if len(flat) <= 160 and depth:
        return flat
    if isinstance(v, dict) and v:
        body = [f"{pad}{json.dumps(k)}: {_text(x, depth + 1)}" for k, x in v.items()]
        return "{\n" + ",\n".join(body) + "\n" + " " * depth + "}"
    if isinstance(v, list) and any(isinstance(x, dict) for x in v):
        return "[\n" + ",\n".join(pad + json.dumps(x, ensure_ascii=False) for x in v) + "\n" + " " * depth + "]"
    return flat
