"""A sequence job on disk (2026-12-27; registry/sequence.py has the plan's grammar): what its files are, whose shape the
joined clip takes, and where each transition stands. Everything here is read from the job folders on each call.

  raw/<seq>/<nn>_<name>         a link to each original; job.json `inputs` lists them and only grows
  plans/<name>.json             the versions of the sequence
  read/<stamp>/probe.json       what the stage `read` found out about the files, with a small picture of each
  joints/<stamp>/<key>/a.png, b.png    the two frames of a joint. A key names the joint and what the frames are: the two
                                files, the two frame numbers and the canvas. So a trim that moves a frame has another
                                key, and nothing is ever written over a picture that a job links
  joints.json                   {<key>: {"joint", "job", "seconds", "at"}}: the job that makes the transition of
                                those two frames, and the length that was last made there because it was asked from
                                here. `short` {"seconds", "why"} is a length whose run failed or was stopped there

`view` is the sequence as everything else reads it: the plan with what the files hold, each part's length on the
timeline and each joint's state (STATES). A joint's job is a pair job whose job.json holds `joint_of`; a change of
technique there opens a director job beside it, and the clip is taken from whichever of the two holds the newer one:
the clip he kept ("keep this one"), else the newest one he asked for.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json, rel, sha256_file, write_json
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import PHOTO_EXTS, _job_dir, find_job, save_job, slug
from reveal_studio.jobs.work import locked
from reveal_studio.registry.hints_sequence import say
from reveal_studio.registry.schema import NAME_RE
from reveal_studio.registry.sequence import (
    CANVAS_LONG,
    CLIP_EXTS,
    HOLD_S,
    PHOTO_FPS,
    RESERVED_NAMES,
    count_at,
    neighbours,
    next_item_id,
    sequence_problems,
)

JOINTS = "joints.json"
STATES = ("unread", "cut", "new", "moved", "length", "short", "making", "none", "draft", "ready")
"""Where a joint stands: its files are not read; he asked for a plain cut; no transition was made; one was made of other
frames; it waits for another length; that length could not be made, so the one before stands there; it is being made;
none could be made, so a plain cut stands there; it is made as a draft; it is made in full. A draft join takes `draft`
too, and the next draft tries `short` again, as it does `none`."""
HDR = ("arib-std-b67", "smpte2084")
"""The transfer curves of the two HDR formats; join_clips.py reads both without tone mapping."""
RAW = (".dng", ".arw")
"""The RAW photos that join_clips.py develops; no such file was at hand when its branch was written."""
GUESS_S = 2.0
"""A transition's length on the timeline before anything says more: what a flow morph takes (registry/recipes.py)."""
FLOWS = ("pair", "director")
"""The flows whose clip runs from the first frame to the second. An align job's export has a shape of its own."""


# ------------------------------------------------------------------ the files


def kind_of(p: Path) -> str | None:
    ext = p.suffix.lower()
    return "photo" if ext in PHOTO_EXTS else "clip" if ext in CLIP_EXTS else None


def _source(settings: Settings, given: Any) -> Path:
    if not isinstance(given, str) or not given.strip():
        raise StudioError("a file of the sequence is named by its path", 400, {"field": "files"})
    p = Path(given).expanduser()
    p = (p if p.is_absolute() else settings.root / p).resolve()
    if not p.is_file():
        raise StudioError(f"{p} is not a file", 400, {"field": "files"})
    if kind_of(p) is None:
        raise StudioError(
            f"{p.name} is no photo and no clip the studio reads ({', '.join(sorted(PHOTO_EXTS | CLIP_EXTS))})",
            400,
            {"field": "files"},
        )
    return p


def _rows(settings: Settings, d: Path, seq: str, held: list[Json], sources: list[Path]) -> list[Json]:
    """The input row of each file, in the order given: the one the job has already, else a new link."""
    out: list[Json] = []
    raw = d / "raw" / seq
    raw.mkdir(parents=True, exist_ok=True)
    for p in sources:
        sha = sha256_file(p)
        row = next((r for r in [*held, *out] if r["path"] == str(p) and r["sha256"] == sha), None)
        if row is None:
            n = 1 + len({r["link"] for r in [*held, *out]})
            link = raw / f"{n:02d}_{p.name[-200:]}"  # a script's sentence names the link
            os.symlink(p, link)
            row = {
                "name": p.name,
                "kind": kind_of(p),
                "path": str(p),
                "sha256": sha,
                "bytes": p.stat().st_size,
                "link": str(link.relative_to(settings.root)),
            }
        out.append(row)
    return out


def item_of(iid: str, row: Json) -> Json:
    """A new item of the plan: a photo with its hold, a clip from its first frame to its last."""
    out: Json = {"id": iid, "kind": row["kind"], "path": row["path"], "sha256": row["sha256"]}
    return out | ({"hold_s": HOLD_S} if row["kind"] == "photo" else {})


def create_sequence_job(settings: Settings, files: Any, seq: str | None = None) -> Json:
    """A sequence job from the photos and clips he picked, in that order: a link and a sha256 each, and the first
    version of the sequence. Nothing is read yet."""
    if not isinstance(files, list) or not files:
        raise StudioError("choose the photos and clips of the sequence, two or more", 400, {"field": "files"})
    sources = [_source(settings, f) for f in files]
    seq = seq or slug(f"{sources[0].stem}_and_{len(sources) - 1}" if len(sources) > 1 else sources[0].stem, "sequence")
    if not NAME_RE.match(seq):
        raise StudioError(
            "the sequence's name is letters, digits, dash and underscore, 60 at most", 400, {"field": "seq"}
        )
    if seq in RESERVED_NAMES:
        raise StudioError(f"{seq!r} is a folder of the job itself: choose another name", 400, {"field": "seq"})
    jid, d = _job_dir(settings, "sequence", seq)
    rows = _rows(settings, d, seq, [], sources)
    items: list[Json] = []
    for row in rows:
        items.append(item_of(next_item_id({i["id"] for i in items}), row))
    job: Json = {
        "id": jid,
        "flow": "sequence",
        "created": now_iso(),
        "ui_version": settings.ui_version,
        "root": rel(d, settings.root),
        "seq": seq,
        "inputs": list({r["link"]: r for r in rows}.values()),
        "adopted": False,
    }
    save_job(settings, d, job)
    from reveal_studio.jobs.plans import save_plan  # it reads this flow's validator from the registry

    plan = {"canvas": {"like": None}, "items": items, "joints": {}}
    save_plan(settings, d, job, seq, plan, words="the files as you picked them", author="owner")
    log(f"job {jid}: {len(items)} item(s) linked under {rel(d / 'raw' / seq, settings.root)}")
    return job


def add_files(settings: Settings, d: Path, files: Any) -> list[Json]:
    """Links more files into the job and answers their input rows; one the job has already keeps its link. A file whose
    item is taken out again stays linked, so an undo finds it."""
    if not isinstance(files, list) or not files:
        raise StudioError("choose a photo or a clip to add", 400, {"field": "files"})
    sources = [_source(settings, f) for f in files]
    with locked(d):
        job: Json = read_json(d / "job.json")
        held: list[Json] = job["inputs"]
        rows = _rows(settings, d, job["seq"], held, sources)
        known = {r["link"] for r in held}
        job["inputs"] = held + list({r["link"]: r for r in rows if r["link"] not in known}.values())
        write_json(d / "job.json", job)
    return rows


def used_ids(d: Path) -> set[str]:
    """The ids of every item a version of the sequence held, so a new item never takes over the joints of an old one."""
    return {str(it.get("id")) for p in (d / "plans").glob("*.json") for it in (read_json(p) or {}).get("items") or []}


# ------------------------------------------------------------------ what the files hold


def facts_of(d: Path) -> dict[str, Json]:
    """What the stage `read` wrote about each file, by its link; the newest reading of a file counts. `picture`
    becomes a path inside the job folder."""
    out: dict[str, Json] = {}
    for p in sorted(d.glob("read/*/probe.json")):
        if p.parent.name.endswith(".part"):
            continue
        for row in (read_json(p) or {}).get("files") or []:
            pic = {"picture": f"read/{p.parent.name}/{row['picture']}"} if row.get("picture") else {}
            out[row["file"]] = {**row, **pic}
    return out


def _row_of(job: Json, item: Json) -> Json | None:
    """The input an item of the plan names."""
    rows = [r for r in job.get("inputs") or [] if (r["path"], r["sha256"]) == (item["path"], item["sha256"])]
    return rows[0] if rows else None


def unread(d: Path, job: Json, plan: Json) -> list[Json]:
    """The inputs of the plan's items that no reading holds, each once, in the order of the items."""
    known, out = facts_of(d), {}
    for it in plan["items"]:
        row = _row_of(job, it)
        if row is not None and row["link"] not in known:
            out[row["link"]] = row
    return list(out.values())


def plan_faults(d: Path, job: Json, plan: Any) -> list[tuple[str, str]]:
    """What is wrong with a sequence for this job: its grammar, a file that the job does not link, and a trim past the
    frames that the clip holds."""
    found = sequence_problems(plan)
    if found:
        return found
    known = facts_of(d)
    for i, it in enumerate(plan["items"]):
        row = _row_of(job, it)
        if row is None:
            found.append((f"/items/{i}", f"{Path(it['path']).name} is no file of this job: add it to the sequence"))
            continue
        n = (known.get(row["link"]) or {}).get("frames")
        first, end = it.get("in") or 0, it.get("out")
        if n and first >= n:
            found.append(
                (f"/items/{i}/in", f"{row['name']} holds {n} frames, so it starts at 0 to {n - 1}, not {first}")
            )
        elif n and end is not None and end > n:
            found.append((f"/items/{i}/out", f"{row['name']} holds {n} frames, so it ends at 1 to {n}, not {end}"))
    return found


# ------------------------------------------------------------------ whose shape and rate the joined clip takes


def _even(x: float) -> int:
    return max(2, round(x) & ~1)


def canvas_of(size: list[int]) -> list[int]:
    """An item's size as the canvas: its long side at most CANVAS_LONG, both sides even (join_clips.py canvas_of)."""
    s = min(1.0, CANVAS_LONG / max(size))
    return [_even(size[0] * s), _even(size[1] * s)]


def _canvas(plan: Json, items: list[Json]) -> Json:
    """{size, fps, like, of, why}: the item whose shape it is, and the reason in words. The main thread's rule of
    2026-12-27: the first clip's size and rate, without a clip the first photo's size at 30 frames a second."""
    like = next((i for i in items if i["id"] == (plan.get("canvas") or {}).get("like")), None)
    clip = next((i for i in items if i["kind"] == "clip"), None)
    of = like or clip or items[0]
    rate = of if of["kind"] == "clip" else clip
    if like is None:
        why = "first_clip" if clip else "first_photo"
    elif like["kind"] == "clip":
        why = "like_clip"
    else:
        why = "like_photo" if clip else "like_photo_alone"
    size = canvas_of(of["size"]) if of["size"] else None
    fps = PHOTO_FPS if rate is None else rate["fps"]
    return {"size": size, "fps": fps, "like": like["id"] if like else None, "of": of["id"], "why": say(f"canvas.{why}")}


# ------------------------------------------------------------------ the sequence with its files


def _notes(f: Json) -> list[str]:
    """What the join leaves out of a clip or cannot do for it, as keys of registry/hints_sequence.py: he meets each
    where the clip's settings stand."""
    colour = f.get("colour") or {}
    out = ["note.sound"] if f.get("sound") else []
    # what the studio renders carries no sound, no turn and no colour tag: a clip with one of them comes from elsewhere
    if f.get("sound") or f.get("turn") or colour.get("matrix"):
        out.append("note.untried")
    if Path(str(f.get("file"))).suffix.lower() in RAW:
        out.append("note.raw")
    if colour.get("transfer") in HDR:
        out.append("note.hdr")
    if f.get("even_times") is False:
        out.append("note.uneven")
    if f.get("errors"):
        out.append("note.damaged")
    return out


def _item_view(job: Json, known: dict[str, Json], it: Json) -> Json:
    row = _row_of(job, it) or {"name": Path(it["path"]).name, "link": None}
    f = known.get(str(row["link"])) or {}
    error = str(f["error"]).replace(Path(row["link"]).name, row["name"]) if f.get("error") else None
    out: Json = {k: it[k] for k in ("id", "kind", "path", "sha256")}
    out |= {"name": row["name"], "link": row["link"], "size": f.get("size"), "picture": f.get("picture")}
    out |= {"error": error, "read": bool(f), "notes": _notes(f)}
    if it["kind"] == "photo":
        return out | {"hold_s": it.get("hold_s", HOLD_S)}
    n = f.get("frames")
    end = it["out"] if it.get("out") is not None else n
    says = {k: f.get(k) for k in ("fps", "even_times", "turn", "colour", "sound")}
    return out | says | {"frames": n, "in": it.get("in") or 0, "out": end}


def _length(it: Json, fps: float | None) -> int | None:
    """An item's frames in the joined clip; None while its file is not read."""
    if not fps:
        return None
    if it["kind"] == "photo":
        return count_at(it["hold_s"], 1, fps)
    return count_at(it["out"] - it["in"], it["fps"], fps) if it["fps"] and it["out"] is not None else None


def view(settings: Settings, d: Path, job: Json, plan: Json) -> Json:
    """The sequence as the timeline, the runner and the page read it: {canvas, items, joints}. An item has `n`, its
    frames in the joined clip. A joint has `state` and `why`, `job` and `clip` (its transition), `n`, and `stills`,
    its two pictures once they are written."""
    known = facts_of(d)
    items = [_item_view(job, known, it) for it in plan["items"]]
    canvas = _canvas(plan, items)
    for it in items:
        it["n"] = _length(it, canvas["fps"])
    bound = read_json(d / JOINTS) or {}
    asked = plan.get("joints") or {}
    joints = [_joint(settings, d, jid, a, b, asked.get(jid), canvas, bound) for jid, a, b in neighbours(items)]
    return {"canvas": canvas, "items": items, "joints": joints}


# ------------------------------------------------------------------ a joint


def _frame_at(it: Json, last: bool) -> int | None:
    """The clip's frame that stands at a joint; None for a photo."""
    if it["kind"] == "photo":
        return None
    return int(it["out"] - 1 if last else it["in"])


def key_of(jid: str, a: Json, b: Json, size: list[int]) -> str:
    """The name of a joint's two frames: another trim, another file or another canvas gives another one."""
    what = [a["sha256"], _frame_at(a, True), b["sha256"], _frame_at(b, False), size]
    return f"{jid}_{hashlib.sha256(json.dumps(what).encode()).hexdigest()[:8]}"


def stills_of(d: Path, key: str) -> Json | None:
    """The two pictures of a joint's frames, as paths of the job; None while the stage `stills` did not write them."""
    for p in sorted(d.glob(f"joints/*/{key}"), reverse=True):
        if not p.parent.name.endswith(".part") and (p / "a.png").is_file() and (p / "b.png").is_file():
            return {"a": str((p / "a.png").relative_to(d)), "b": str((p / "b.png").relative_to(d))}
    return None


def _joint(
    settings: Settings, d: Path, jid: str, a: Json, b: Json, asked: Any, canvas: Json, bound: dict[str, Json]
) -> Json:
    out: Json = {"id": jid, "between": [a["id"], b["id"]], "asked": asked, "key": None, "stills": None}
    out |= {"job": None, "clip": None, "n": 0, "est": False}
    if asked == 0:
        return out | {"state": "cut", "why": say("joint.cut")}
    fps = canvas["fps"]
    if a["n"] is None or b["n"] is None or not canvas["size"]:
        return out | {"state": "unread", "why": say("joint.unread"), "n": _guess(asked, fps), "est": True}
    key = key_of(jid, a, b, canvas["size"])
    out |= {"key": key, "stills": stills_of(d, key)}
    mine = bound.get(key)
    if mine is None or _job(settings, mine["job"]) is None:  # none was made, or he deleted that job's folder
        others = (r for k, r in bound.items() if r["joint"] == jid and k != key)
        older = max(others, key=lambda r: str(r["at"]), default=None)
        was = shown_clip(settings, older["job"]) if older else None
        state = "moved" if was else "new"
        why = say("joint.moved_marked" if was and was["marked"] else f"joint.{state}")
        length = asked or (was["seconds"] if was else None)
        return out | {"state": state, "why": why, "was": was, "n": _guess(length, fps), "est": True}
    clip = shown_clip(settings, mine["job"])
    out |= {"job": clip["job"] if clip else mine["job"], "clip": clip}
    n = count_at(max(1, clip["frames"] - 2), clip["fps"], fps) if clip else 0
    if busy(settings, mine["job"]) or (clip and clip["job"] != mine["job"] and busy(settings, clip["job"])):
        length = asked or (clip["seconds"] if clip else None)
        return out | {"state": "making", "why": say("joint.making"), "n": _guess(length, fps), "est": True}
    if clip is None:
        told = stopped(settings, mine["job"])
        return out | {"state": "none", "why": told["why"] or say("joint.none"), "asks": told["asks"]}
    if asked is not None and asked != mine.get("seconds") and abs(asked - clip["seconds"]) > 0.5 / clip["fps"]:
        short = mine.get("short") or {}
        if short.get("seconds") == asked:
            return out | {"state": "short", "why": f"{say('joint.short')} {short['why']}", "n": n}
        return out | {"state": "length", "why": say("joint.length"), "n": _guess(asked, fps), "est": True}
    state = "ready" if clip["full"] else "draft"
    return out | {"state": state, "why": say(f"joint.{state}"), "n": n}


def _guess(seconds: float | None, fps: float | None) -> int:
    """The frames of a transition that is not made yet: transitions.py renders at 30 a second, and the join leaves out
    its first frame and its last."""
    return count_at(max(1, round((seconds or GUESS_S) * PHOTO_FPS) - 2), PHOTO_FPS, fps or PHOTO_FPS)


# ------------------------------------------------------------------ the job of a joint and its clip


def bind(d: Path, key: str, row: Json) -> None:
    """Notes which job makes the transition of a joint's two frames, or changes what was noted."""
    with locked(d):
        held = read_json(d / JOINTS) or {}
        write_json(d / JOINTS, {**held, key: {**(held.get(key) or {}), **row, "at": now_iso()}})


def _job(settings: Settings, jid: str) -> tuple[Path, Json] | None:
    try:
        d = find_job(settings, jid)
    except StudioError:
        return None  # he deleted its folder
    job = read_json(d / "job.json")
    return (d, job) if isinstance(job, dict) else None


def family(settings: Settings, jid: str) -> list[tuple[Path, Json]]:
    """A joint's job, then the directed clips that a change of technique opened beside it."""
    own = _job(settings, jid)
    if own is None:
        return []
    out = [own]
    for p in sorted(settings.runs.glob(f"*/studio/director_{own[1]['seq']}_*/job.json")):
        job = read_json(p)
        if isinstance(job, dict) and job.get("sibling_of") == jid:
            out.append((p.parent, job))
    return out


def busy(settings: Settings, jid: str) -> bool:
    """Whether something runs in the job."""
    at = _job(settings, jid)
    if at is None:
        return False
    chain = read_json(at[0] / "chain.json") or {}
    return chain.get("state") == "running" or any(r["state"] in ("running", "cancelling") for r in records(at[0]))


def stopped(settings: Settings, jid: str) -> Json:
    """Why the job has no clip: {why, asks, state}. `asks` is true when its first cut stopped with a question for him,
    whose answer another run cannot find; a run that failed or that he stopped is tried again with the next draft."""
    at = _job(settings, jid)
    chain = (read_json(at[0] / "chain.json") or {}) if at else {}
    return {"why": chain.get("stopped"), "asks": bool(chain.get("ways")), "state": chain.get("state")}


def _kept(d: Path, job: Json) -> tuple[str, str, str] | None:
    """The clip of his newest "keep this one" or grade: (when, kind, name)."""
    for p in sorted((d / "picks").glob("*.json"), reverse=True):
        picks = read_json(p) or {}
        for group, tag in (picks.get("best") or {}).items():
            name = f"{group}_{tag}" if job["flow"] == "director" else str(tag)
            row = (picks.get("clips") or {}).get(name)
            if isinstance(row, dict):
                return str(picks.get("date")), "draft" if row.get("draft") else "full", name
    return None


SIZE_KNOBS = ("name", "draft", "max_long")


def _twin(cands: list[Json], recs: dict[str, Json], c: Json) -> Json | None:
    """The newest full render with a draft's settings."""

    def knobs(x: Json) -> Json:
        held = (recs.get(str(x.get("record"))) or {}).get("knobs") or {}
        return {k: v for k, v in held.items() if k not in SIZE_KNOBS}

    same = [x for x in cands if x["kind"] == "full" and knobs(x) and knobs(x) == knobs(c)]
    return same[-1] if same else None


def _clip_view(job: Json, c: Json, rec: Json | None, full: Json | None, kept: bool) -> Json:
    """A joint's clip; `marked` when his marks are in it, which lie on these two frames alone."""
    fps, n = float(c.get("fps") or PHOTO_FPS), int(c["frames"])
    marked = job["flow"] == "director" or bool(((rec or {}).get("knobs") or {}).get("anchors"))
    return {
        "job": job["id"],
        "flow": job["flow"],
        "kind": c["kind"],
        "name": c["name"],
        "path": f"{c['path']}/{c['mp4']}",
        "md5": c["md5_mp4"],
        "fps": fps,
        "frames": n,
        "seconds": round(n / fps, 3),
        "preset": c.get("preset"),
        "record": c.get("record"),
        "marked": marked,
        "kept": kept,
        "full": {k: full[k] for k in ("name", "frames")} | {"path": f"{full['path']}/{full['mp4']}"} if full else None,
    }


def shown_clip(settings: Settings, jid: str) -> Json | None:
    """The clip that stands for a joint's transition: the one he kept last, in the joint's job or in a directed one
    beside it, else the newest one that was asked for. A preview of one setting is a look and never stands here."""
    found: list[tuple[bool, str, str, Json]] = []
    for d, job in family(settings, jid):
        recs = {r["id"]: r for r in records(d)}
        looks = {k for k, r in recs.items() if r.get("preview") or r.get("part")}
        cands = [c for c in candidates(settings, d, job) if c.get("record") not in looks and c.get("frames")]
        cands.sort(key=lambda c: (str(c["mtime"]), str(c.get("record"))))
        if not cands:
            continue
        pick = _kept(d, job)
        c = next((x for x in cands if pick and (x["kind"], x["name"]) == pick[1:]), None)
        kept, at = c is not None, pick[0] if pick and c else str(cands[-1]["mtime"])
        c = c or cands[-1]
        full = c if c["kind"] == "full" else _twin(cands, recs, c)
        found.append((kept, at, str(c.get("record")), _clip_view(job, c, recs.get(str(c.get("record"))), full, kept)))
    return max(found, key=lambda x: x[:3])[3] if found else None


def older_job(d: Path, jid: str, key: str) -> str | None:
    """The job that made this joint's transition from other frames, the newest one."""
    rows = [r for k, r in (read_json(d / JOINTS) or {}).items() if r["joint"] == jid and k != key]
    return str(max(rows, key=lambda r: str(r["at"]))["job"]) if rows else None


# ------------------------------------------------------------------ the copy a script reads


def for_script(settings: Settings, v: Json, clips: bool, full: bool = False) -> Json:
    """The sequence as join_clips.py takes it. With `clips` a joint names the file of its transition, null for a plain
    cut; without, a joint is named after its two frames, which is the folder the stage `stills` writes."""
    items = []
    for it in v["items"]:
        row: Json = {"id": it["id"], "kind": it["kind"], "path": it["link"], "sha256": it["sha256"]}
        keys = ("hold_s",) if it["kind"] == "photo" else ("fps", "frames", "in", "out")
        items.append(row | {k: it[k] for k in keys})
    joints = []
    for j in v["joints"]:
        if not clips:
            if j["key"] and not j["stills"]:
                joints.append({"id": j["key"], "between": j["between"]})
            continue
        row = {"id": j["id"], "between": j["between"], "path": None}
        c = j["clip"]
        if c is not None:
            use = c["full"] if full and c["full"] else c
            row |= {"path": use["path"], "fps": c["fps"], "frames": use["frames"], "job": c["job"]}
            row |= {"clip": {"kind": "full" if use is c["full"] else c["kind"], "name": use["name"]}}
        joints.append(row)
    canvas = copy.deepcopy({k: v["canvas"][k] for k in ("size", "fps")})
    return {"canvas": canvas, "items": items, "joints": joints}
