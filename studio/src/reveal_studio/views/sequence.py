"""The sequence flow's views (2026-12-27): the tiles, the job view's key `sequence`, the joined clip as the viewer
reads it, and the structure edits of the timeline (views/timeline.py draws the model).

`sequence` on the job view is the effective sequence (jobs/sequence.py `view`) with a picture's address per item, and
`behind`: the joints whose transition is another one than the newest joined clip holds, since a transition is changed in
its own job, where no change of the sequence says so.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.sequence import add_files, item_of, unread, used_ids
from reveal_studio.jobs.sequence import view as sequence_view
from reveal_studio.jobs.work import add_changes, effective, work_view
from reveal_studio.media.pair import step_series
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.sequence import next_item_id
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner
from reveal_studio.views.base import TileContext, TileFn, attempt_note, base_render_view, done_wall, file_url

UNFINISHED = ("failed", "cancelled", "refused", "lost")
TAGS = {"photo": "photo", "clip": "clip", "joint": "transition"}


# ------------------------------------------------------------------ the sequence against a joined clip


def joined(c: Json) -> dict[str, Json]:
    """The parts of a joined clip by the id of their item or joint."""
    return {str(p["id"]): p for p in (read_json(Path(c["dir"]) / "join.json") or {}).get("parts") or []}


def behind(v: Json, c: Json) -> list[str]:
    """The joints that stand otherwise in the sequence than in this clip: another transition, a cut in place of one, or
    one where a cut was. A transition still to be made counts, since the clip cannot hold it."""
    parts, out = joined(c), []
    for j in v["joints"]:
        now, used = j["clip"], (parts.get(j["id"]) or {}).get("file")
        files = {now["path"], (now["full"] or {}).get("path")} if now else set()
        if (used is None) != (now is None) or (used is not None and used not in files):
            out.append(j["id"])
    return out


def _view(settings: Settings, d: Path, job: Json) -> Json | None:
    plan = effective(settings, d, job)["plan"]
    return sequence_view(settings, d, job, plan) if plan else None


def pictures(settings: Settings, d: Path, job: Json, v: Json) -> Json:
    """The view with each item's picture as an address the page can open."""
    for it in v["items"]:
        rel = it["picture"]
        it["picture"] = f"/api/jobs/{job['id']}/file/{rel}" if rel else None
    return v


def extras(settings: Settings, d: Path, job: Json) -> Json:
    """The flow's key on the job view; None for a job whose plan is gone."""
    from reveal_studio.jobs.candidates import candidates

    v = _view(settings, d, job)
    if v is None:
        return {"sequence": None}
    clips = sorted(candidates(settings, d, job), key=lambda c: (str(c["mtime"]), str(c.get("record"))))
    return {"sequence": pictures(settings, d, job, v) | {"behind": behind(v, clips[-1]) if clips else []}}


# ------------------------------------------------------------------ the tiles


def _seen(ctx: TileContext) -> Json | None:
    v: Json | None = ctx.once("sequence", lambda: _view(ctx.settings, ctx.d, ctx.job))
    return v


def _count(n: int, one: str) -> str:
    return f"{n} {one}" + ("" if n == 1 else "s")


def tile_import(ctx: TileContext, v: Json, latest: Json | None) -> None:
    kinds = Counter(i["kind"] for i in (_seen(ctx) or {"items": []})["items"])
    v["state"] = "done"
    v["detail"] = " · ".join(_count(kinds[k], k) for k in ("clip", "photo") if kinds[k])
    pic = next((i["picture"] for i in (_seen(ctx) or {"items": []})["items"] if i["picture"]), None)
    v["thumb"] = f"/api/jobs/{ctx.job['id']}/file/{pic}" if pic else None


def tile_read(ctx: TileContext, v: Json, latest: Json | None) -> None:
    s = _seen(ctx)
    if s is None:
        return
    left = sum(1 for i in s["items"] if not i["read"])
    bad = [i for i in s["items"] if i["error"]]
    v["detail"] = f"{_count(left, 'file')} to read" if left else _count(len(s["items"]), "item") + " read"
    if bad:
        v["detail"] += f" · {_count(len(bad), 'file')} cannot be used"
        v["warnings"] = [{"key": "chip.sq_unreadable", "text": f"cannot be used: {bad[0]['name']}"}]


def tile_stills(ctx: TileContext, v: Json, latest: Json | None) -> None:
    s = _seen(ctx)
    keyed = [j for j in (s or {"joints": []})["joints"] if j["key"]]
    v["detail"] = f"{sum(1 for j in keyed if j['stills'])} of {_count(len(keyed), 'joint')}" if keyed else "none yet"


def tile_joints(ctx: TileContext, v: Json, latest: Json | None) -> None:
    """The transitions have no run of their own here: the tile counts how the joints stand."""
    s = _seen(ctx)
    at = Counter(j["state"] for j in (s or {"joints": []})["joints"])
    made, cuts = at["ready"] + at["draft"] + at["short"], at["cut"] + at["none"]
    late = at["new"] + at["moved"] + at["length"] + at["unread"]
    words = [_count(made, "transition")] if made else []
    words += [_count(cuts, "plain cut")] if cuts else []
    words += [f"{late} to make"] if late else []
    v["state"] = "running" if at["making"] else "none" if late or not at else "done"
    v["detail"] = " · ".join(words) or "one item, no joint"


def tile_render(ctx: TileContext, v: Json, latest: Json | None) -> None:
    full, drafts = ctx.full, ctx.drafts
    v["detail"] = f"{len(full)} full, {_count(len(drafts), 'draft')}"
    if latest and latest["state"] in UNFINISHED and (full or drafts):
        v["last_attempt"] = f"{latest['state']}: {(latest.get('knobs') or {}).get('name') or latest['id']}"
        v["reason"] = attempt_note(latest)
        v["state"], v["wall_s"] = "done", done_wall(ctx.by.get("render", []))
    if full or drafts:
        last = max(full or drafts, key=lambda c: str(c["mtime"]))
        v["thumb"] = f"/api/jobs/{ctx.job['id']}/thumb/render/{last['kind']}/{last['name']}"


TILES: dict[str, TileFn] = {
    "import": tile_import,
    "read": tile_read,
    "stills": tile_stills,
    "joints": tile_joints,
    "render": tile_render,
}
"""The sequence flow's tile function per stage name."""


# ------------------------------------------------------------------ the joined clip


def frame_tags(c: Json, order: list[str]) -> list[Json]:
    """One row a frame: what it shows, and `step`, the place of its part among the bars of the timeline (`order`)."""
    out: list[Json] = []
    for p in sorted(joined(c).values(), key=lambda p: int(p["first"])):
        at = order.index(p["id"]) if p["id"] in order else -1
        row = {"tag": TAGS[p["kind"]], "step": at, "generated": False}
        out += [{"i": i, **row} for i in range(p["first"], p["last"] + 1)]
    return out


def bars_of(v: Json) -> list[str]:
    """The ids of the timeline's bars, in their order: an item, the joint after it, the next item."""
    out: list[str] = []
    for i, it in enumerate(v["items"]):
        out += [it["id"], *([v["joints"][i]["id"]] if i < len(v["joints"]) else [])]
    return out


def render_view(settings: Settings, d: Path, job: Json, kind: str, name: str) -> Json:
    """GET /api/jobs/<id>/render/<kind>/<name> for a sequence: the base view with the parts, the plain cuts and the step
    series of the decoded clip."""
    from reveal_studio.jobs.plans import resolve_plan

    own = base_render_view(settings, d, job, kind, name, 30.0)
    c = dict(own, dir=settings.root / own["path"])
    doc = read_json(c["dir"] / "join.json") or {}
    plan = read_json(resolve_plan(settings, d, own["plan"], "sequence")) if own.get("plan") else None
    own["frames_tags"] = frame_tags(c, bars_of(sequence_view(settings, d, job, plan)) if plan else [])
    own["join"] = {k: x for k, x in doc.items() if k != "encoder"}
    own["steps"] = step_series(d, c).get("steps") or []
    own["join_url"] = file_url(settings, d, job, f"{own['path']}/join.json")
    return own


# ------------------------------------------------------------------ the structure edits


def _remove(items: list[Json], i: int, args: Json) -> tuple[list[Json], str | None]:
    if len(items) == 1:
        raise StudioError("the last item of a sequence stays: add another one first", 400)
    left = [*items[:i], *items[i + 1 :]]
    return left, left[min(i, len(left) - 1)]["id"]


def _move(items: list[Json], i: int, args: Json) -> tuple[list[Json], str | None]:
    if args.get("dir") not in ("left", "right"):
        raise StudioError("dir is left or right", 400)
    k = i + (1 if args["dir"] == "right" else -1)
    if not 0 <= k < len(items):
        raise StudioError(f"this item is the {'last' if k > i else 'first'} one", 400)
    out = list(items)
    out[i], out[k] = out[k], out[i]
    return out, items[i]["id"]


OPS = {"remove": _remove, "move": _move}
"""The edits of the list that the timeline offers beside "add", which takes files (`add_items`)."""


def _store(settings: Settings, d: Path, job: Json, items: list[Json], new: list[Json], item: str | None) -> Json:
    """The edit as one change of the whole list, so one undo takes it back. The answer is a loop op's
    (views/timeline.py timeline_op): the change, the item to select next and the new work view."""
    change = {"target": "plan", "path": "/items", "from": items, "to": new}
    work = add_changes(settings, d, job, {"changes": [change], "by": "owner"}, coerce)
    return {"changes": [change], "item": item, "note": None, "stored": True, "work": work}


def _items(settings: Settings, d: Path, job: Json) -> list[Json]:
    plan = effective(settings, d, job)["plan"]
    if plan is None:
        raise StudioError("this job has no sequence", 409)
    rows: list[Json] = plan["items"]
    return rows


def sequence_op(settings: Settings, d: Path, job: Json, op: str, item: Any, args: Json) -> Json:
    fn = OPS.get(op)
    if fn is None:
        raise StudioError(f"the op is one of {', '.join(OPS)}", 400)
    items = _items(settings, d, job)
    i = next((k for k, it in enumerate(items) if it["id"] == item), None)
    if i is None:
        raise StudioError(f"no item {item!r} in the sequence", 404)
    new, at = fn(items, i, args)
    return _store(settings, d, job, items, new, at)


def add_items(runner: Runner, d: Path, job: Json, body: Json) -> Json:
    """POST /api/jobs/<id>/sequence/add {files, after}: puts the picked files into the sequence, after the item or joint
    `after` names, else at the end, and starts reading the ones that no reading holds. The answer is an op's, with
    `reading`, the record of that run or null."""
    settings = runner.settings
    items = _items(settings, d, job)
    after = str(body.get("after") or "").split("-")[0]
    at = next((k + 1 for k, it in enumerate(items) if it["id"] == after), len(items))
    taken = used_ids(d) | {it["id"] for it in items}
    new: list[Json] = []
    for row in add_files(settings, d, body.get("files")):
        iid = next_item_id(taken)
        taken.add(iid)
        new.append(item_of(iid, row))
    job = read_json(d / "job.json")  # it lists the new files now
    got = _store(settings, d, job, items, [*items[:at], *new, *items[at:]], new[-1]["id"])
    return {**got, "reading": read_now(runner, d, job), "work": work_view(settings, d, job)}


def read_now(runner: Runner, d: Path, job: Json) -> str | None:
    """Reads the files that no reading holds, so the timeline knows how long they are. Nothing starts while a run of the
    stage is under way: the next chain reads what is left."""
    plan = effective(runner.settings, d, job)["plan"]
    if not plan or not unread(d, job, plan):
        return None
    try:
        rec = runner.start_stage(d, job, stage_def("sequence", "read"), {})
    except StudioError:
        return None
    return str(rec["id"])
