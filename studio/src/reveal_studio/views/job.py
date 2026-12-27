"""The job as the page reads it: the strip's stage tiles (with the stale rule), the rail's row, the view, a record.

The tiles come from each flow's table of tile functions (views/tiles_loop.py, views/pair.py, views/director.py,
views/align.py, views/sequence.py) over
the base tile of views/base.py; the job view is the keys every flow shares, the second look's runs (views/look.py)
among them, plus the flow's own (its `extras`).
"""

from __future__ import annotations

import contextlib
from collections.abc import Callable, Iterator
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, inside, log, md5_file, read_json, rel
from reveal_studio.jobs.candidates import candidates, requests_of, rounds
from reveal_studio.jobs.grades import owner_frames
from reveal_studio.jobs.plans import plans_of
from reveal_studio.jobs.records import elapsed_of, progress_of, record_detail, records
from reveal_studio.jobs.store import is_hidden, job_root
from reveal_studio.jobs.takes import looks, picked
from reveal_studio.jobs.work import work_brief
from reveal_studio.media.pictures import PHOTO_SUFFIXES
from reveal_studio.registry.common import OFF_STRIP
from reveal_studio.registry.flows import flow_def
from reveal_studio.runner.process import Runner
from reveal_studio.views import align, director, pair, sequence, tiles_loop
from reveal_studio.views.base import ExtrasFn, TileContext, TileFn, base_tile, mark_stale
from reveal_studio.views.look import look_view
from reveal_studio.views.measures import probe_view
from reveal_studio.views.takes import takes_of
from reveal_studio.views.tiles_loop import prep_summary, readers_summary

IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png")
TILES: dict[str, dict[str, TileFn]] = {
    "loop": tiles_loop.TILES,
    "pair": pair.TILES,
    "director": director.TILES,
    "align": align.TILES,
    "sequence": sequence.TILES,
}
"""Each flow's tile functions by stage name; a stage without one shows its base tile."""
EXTRAS: dict[str, ExtrasFn] = {
    "loop": tiles_loop.extras,
    "pair": pair.extras,
    "director": director.extras,
    "align": align.extras,
    "sequence": sequence.extras,
}
"""Each flow's own keys on the job view."""
CANDIDATE_KEYS: dict[str, Callable[[Json], Json]] = {"director": director.candidate_keys}
"""A flow's keys on each candidate of the job view that its terminal file does not hold as such."""


def stage_views(runner: Runner, d: Path, job: Json, broken: list[Json] | None = None) -> list[Json]:
    """One tile per stage of the job's flow: state, detail, wall time, thumbnail, history, stale and generated."""
    by: dict[str, list[Json]] = {}
    for r in [runner.reconcile(d, r) for r in records(d)]:
        by.setdefault(r["stage"], []).append(r)
    ctx = TileContext(runner.settings, d, job, by)
    stages: list[Json] = flow_def(job["flow"])["stages"]
    table = TILES.get(job["flow"], {})
    views: list[Json] = []
    for s in stages:
        hist = by.get(s["name"], [])
        v = base_tile(d, s, hist)
        fn = table.get(s["name"])
        if fn is not None:
            with sound(d, broken if broken is not None else [], f"stage {s['name']}"):
                fn(ctx, v, hist[-1] if hist else None)
        views.append(v)
    mark_stale(views, stages, by)
    return views


def _port(settings: Settings, d: Path, job: Json, path: str) -> Json:
    """A node's port: the file's name and path, and the URL the viewer opens when it is an image of the job."""
    p = Path(path)
    out: Json = {"name": p.name, "path": path}
    full = p if p.is_absolute() else settings.root / p
    if p.suffix.lower() in IMAGE_SUFFIXES:
        for base in (job_root(settings, job), d):
            if inside(full, base):
                out["url"] = f"/api/jobs/{job['id']}/file/{rel(full, base)}"
                break
    return out


def graph_view(settings: Settings, d: Path, job: Json, recs: list[Json]) -> Json:
    """The graph view's ports and lines: {"ports": {stage: {"in": [port], "out": [port]}}, "edges": [{from, to,
    file}]}. A stage's ports are the files its latest done record (else its latest record) read and wrote; the
    import's are the originals and the plan's the plan files a render read, since builtin stages write no record. A
    line joins a file one record wrote, matched by path, to the stage whose latest record read it."""
    latest: dict[str, Json] = {}
    for r in recs:
        latest[r["stage"]] = r
    used = {
        s: next((r for r in reversed(recs) if r["stage"] == s and r.get("state") == "done"), latest[s]) for s in latest
    }
    originals = [i["path"] for i in job.get("inputs") or [] if i.get("path")]
    plans = sorted(
        {
            i["path"]
            for r in recs
            if r["stage"] == "render"
            for i in r.get("inputs") or []
            if str(i.get("path", "")).endswith(".json") and not str(i["path"]).endswith("prep.json")
        }
    )
    ports: dict[str, Json] = {
        "import": {"in": [], "out": [_port(settings, d, job, p) for p in originals]},
        "plan": {"in": [], "out": [_port(settings, d, job, p) for p in plans]},
    }
    writer: dict[str, str] = dict.fromkeys(originals, "import") | dict.fromkeys(plans, "plan")
    for r in recs:
        if r.get("state") == "done":
            writer.update({o["path"]: r["stage"] for o in r.get("outputs") or [] if o.get("path")})
    edges: list[Json] = []
    seen: set[tuple[str, str, str]] = set()
    for name, r in used.items():
        ins = [i["path"] for i in r.get("inputs") or [] if i.get("path")]
        outs = [o["path"] for o in r.get("outputs") or [] if o.get("path")]
        ports[name] = {
            "in": [_port(settings, d, job, p) for p in ins],
            "out": [_port(settings, d, job, p) for p in outs],
        }
        for p in ins:
            key = (writer.get(p, ""), name, Path(p).name)
            if key[0] and key[0] != name and key not in seen:
                seen.add(key)
                edges.append({"from": key[0], "to": name, "file": key[2]})
    return {"ports": ports, "edges": edges}


def job_view(runner: Runner, d: Path, job: Json) -> Json:
    """GET /api/jobs/<id>: the job, its stages (reconciled), candidates, plans, requests, rounds, the loop's prep,
    readers and probe (None for a job of another flow: the page's shared scripts read them), the graph, the page, the
    second look, the working state in short (how many changes wait, and the base; GET .../work has the rest), the chain
    (None without one; reading it moves on a chain whose server is gone), and the flow's own keys (the loop's frozen
    plans; a pair's or a director's keys from its view module)."""
    settings = runner.settings
    chain = runner.advance_chain(d)  # before every other read: a view whose chain is done holds what the chain made
    cands = candidates(settings, d, job)
    more = CANDIDATE_KEYS.get(job["flow"])
    for c in cands:
        if more is not None:
            c.update(more(c))
        c.pop("dir", None)
    page = job_root(settings, job) / "index.html"
    broken = broken_files(d)
    stages = stage_views(runner, d, job, broken)
    recs = records(d)  # after the tiles, which reconcile them
    cands = takes_of(settings, d, job, cands, recs)
    v: Json = {
        "job": job,
        "stages": stages,
        "candidates": cands,
        "plans": plans_of(settings, d),
        "frozen_plans": [],
        "requests": requests_of(settings, d),
        "rounds": rounds(d),
        "prep": prep_summary(settings, job),
        "readers": readers_summary(settings, job),
        "probe": probe_view(settings, job),
        # the graph draws the flow's stages, so a run of a stage it does not list draws no line
        "graph": graph_view(settings, d, job, [r for r in recs if r["stage"] not in OFF_STRIP]),
        "look": look_view(settings, d, recs),
        "work": work_brief(settings, d, job),
        "chain": chain,
        "page": {
            "exists": page.exists(),
            "md5": md5_file(page) if page.exists() else None,
            "url": f"/api/jobs/{job['id']}/file/index.html",
        },
        "owner_frames": owner_frames(d),
        "script_flags": runner.flags.as_dict(),
        "broken": broken,
    }
    extras = EXTRAS.get(job["flow"])
    if extras is not None:
        with sound(d, broken, "job"):
            v.update(extras(settings, d, job))
    return v


KEPT = ("work.json", "chain.json", "choice.json", "proposals.json", "marks/marks.json", "annotations.json")
"""The files of a job that hold more than one run."""


def broken_files(d: Path) -> list[Json]:
    """The job's files that are there and cannot be read: [{what, why}]. The job opens without them, and says so."""
    out = []
    for p in [*(d / x for x in KEPT), *sorted((d / "stages").glob("*/stage.json"))]:
        if p.is_file() and not isinstance(read_json(p), dict | list):
            run = p.parent.name if p.name == "stage.json" else None
            why = LEFT_OUT.format(run) if run else BROKEN.format(p.name)
            out.append({"what": str(p.relative_to(d)), "why": why})
    return out


BROKEN = "The file {} cannot be read, so what it held is left out."
LEFT_OUT = "The record of the run {} cannot be read, so the run is left out."


@contextlib.contextmanager
def sound(d: Path, broken: list[Json], what: str) -> Iterator[None]:
    """One part of the view: an error in it is named under `broken`, and the job opens without that part."""
    try:
        yield
    except Exception as e:  # whatever a half-written file holds, he can still reach his other clips
        log(f"{d.name}: the view of {what}: {type(e).__name__}: {e}")
        odd = f"its files hold something the studio cannot read ({type(e).__name__})"
        why = str(e) if isinstance(e, StudioError) else odd
        broken.append({"what": what, "why": f"{why[:1].upper()}{why[1:].rstrip('.')}."})


def picture_of(settings: Settings, job: Json, clip: Json | None) -> str | None:
    """A row's picture: the clip's first frame, else the first photo when the studio can read it."""
    if clip is not None:
        v = str(clip.get("md5_mp4") or "")[:8]
        return f"/api/jobs/{job['id']}/thumb/render/{clip['kind']}/{clip['name']}?v={v}"
    first: Json = next(iter(job.get("inputs") or []), {})
    src = settings.root / first["link"] if first.get("link") else Path(str(first.get("path")))
    shows = Path(str(first.get("name"))).suffix.lower() in PHOTO_SUFFIXES and src.is_file()
    return f"/api/jobs/{job['id']}/thumb/raw/0" if shows else None


def running_entry(d: Path, rec: Json) -> Json:
    """A running record as the rail's Running list prints it: "render · a2 · 12/50 · 38 s"."""
    knobs = rec.get("knobs") or {}
    return {
        "id": rec["id"],
        "stage": rec["stage"],
        "name": knobs.get("name") or knobs.get("render"),
        "elapsed_s": elapsed_of(rec),
        "progress": progress_of(d / "stages" / rec["id"]),
    }


def job_row(settings: Settings, d: Path, runner: Runner | None = None) -> Json | None:
    """The rail's row for one job: the last render's state, the candidates, the round and the running records.

    With the Runner, a running record whose process is gone is reconciled first, as the job view does (STUDIO.md §4:
    on every read), so a record left running by a dead wait thread does not show as running in the rail.
    """
    job: Json = read_json(d / "job.json") or {}
    if not job:
        return None
    recs = records(d)
    if runner is not None:
        recs = [runner.reconcile(d, r) for r in recs]
    running = [running_entry(d, r) for r in recs if r["state"] == "running"]
    cands = candidates(settings, d, job)
    aside, kept = looks(settings, d, recs), picked(d)
    shown = sorted((c for c in cands if (c["kind"], c["name"]) not in aside), key=lambda c: str(c["mtime"]))
    best = next((c for k in reversed(kept) for c in shown if (c["kind"], c["name"]) == k), None)
    full = [c for c in cands if c["kind"] == "full"]
    rs = rounds(d)
    last_render = next((r for r in reversed(recs) if r["stage"] == "render"), None)
    last_state = last_render["state"] if last_render else ("done" if full else "none")
    if cands and last_state in ("failed", "refused", "lost", "cancelled"):
        last_state = "done"  # as the render tile: the row says what the job holds, drafts included
    source = (
        Path(job["source_folder"]).name
        if job.get("source_folder")
        else ("adopted: " + Path(job.get("adopted_from", "")).name if job.get("adopted") else None)
    )
    return {
        "id": job["id"],
        "flow": job["flow"],
        "seq": job["seq"],
        "created": job["created"],
        "adopted": job.get("adopted", False),
        "root": job["root"],
        "source": source,
        "stills": len(job.get("inputs", [])),
        "candidates": len(full),
        "unjudged": sum(1 for c in full if c["unjudged"]),
        "round": rs[-1]["n"] if rs else 0,
        "graded": bool(rs and rs[-1].get("grade")),
        "ungraded_by_his_word": bool(rs and rs[-1].get("ungraded_by_his_word")),
        "last_render": last_state,
        "last_attempt": last_render["state"] if last_render and last_render["state"] != last_state else None,
        "running": running,
        "hidden": is_hidden(d, job),
        "drive": bool(job.get("drive")),
        "kept": {"kind": best["kind"], "name": best["name"]} if best else None,
        "thumb": picture_of(settings, job, best or (shown[-1] if shown else None)),
        # the job that makes a sequence's transition: the rail and the start screen leave it out, since the sequence
        # opens it and a row for each would bury the scenes (web/js/rail.js jobGroups)
        **({"joint_of": job["joint_of"]["job"]} if job.get("joint_of") else {}),
    }


def record_view(runner: Runner, d: Path, rec: Json) -> Json:
    """GET /api/jobs/<id>/stages/<rid>: the record reconciled first, then its progress, log tail and command."""
    return record_detail(d, runner.reconcile(d, rec))
