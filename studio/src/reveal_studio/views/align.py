"""The align flow's views: its stage tiles, the align view (GET /api/jobs/<id>/align, and the job view's `align`) and
an export's render view. What a completed export holds is views/finish.py's.

The align view:

  {"modes":   {mode: run | null},           one run per mode of reveal.py; null when the mode never ran
   "inliers": {mode: summary | null},       the inlier map's numbers; the points stay in geometry.json
   "annotations": [...],                    jobs/annotations.load
   "bars":    {mode: {...}},                what each mode asks of a fit (registry/align.BARS)
   "photos":  {"A": {...} | null, "B": ...}, each photo before any run: a reduced picture and the whole one's size
   "sources": [...],                        the pictures the viewer can show, per finished mode
   "exports": [...],                        the finished exports with their files
   "completed": [...],                      the completed exports of a surface alignment (views/finish.py)
   "judge": bool,                           whether the skeptic has something to compare: a completed export exists
   "fixture": {...} | null}                 the pair as copied into fixtures/

A run's `chip` is the word for what the mode holds:
- "done"; "below the bar" when the tool wrote `passed` false (it exits 0 then);
- "refused" when the tool cannot fit this pair (registry/align.REFUSALS), "failed" for every other reason, since the
  tool exits 2 with a FAILED: line for both (decision 8);
- "running", "cancelling", "cancelled" and "lost" as the record says.
When the mode's last run left no result and an earlier one stands, the chip and the numbers are the earlier one's, and
`last_attempt` says what the last run did.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.annotations import inside, load, polygon_arg, subject
from reveal_studio.jobs.candidates import cached_md5, candidates, verdicts
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import job_root
from reveal_studio.media.align import picture_size
from reveal_studio.media.pair import step_series
from reveal_studio.media.pictures import photo_picture
from reveal_studio.registry.align import BARS, MATCH_NAMES, MODES, REFUSALS, TUNE_KEYS
from reveal_studio.registry.flows import identity_of
from reveal_studio.runner.argv_align import subject_of
from reveal_studio.views.base import TileContext, TileFn, attempt_note, base_render_view, done_wall, skeptic_state
from reveal_studio.views.finish import clip_decodes, completed_exports

UNFINISHED = ("failed", "refused", "lost", "cancelled")
THUMB_SUFFIXES = (".jpg", ".jpeg", ".png")
"""The originals the studio's thumbnails read (cv2.imread); any other shows the first alignment's preview instead."""
SUBJECT_FLOOR = 0.1
"""Under this share of inliers inside the subject's outline the map carries its chip (decision 12)."""
SPREAD_FLOOR = 0.15
"""Under this share of BEFORE inside the hull of the fit's points, the page asks for a look at the rest of the picture
and no longer says of the whole of it that the photos line up; it never says that the fit is wrong. PROVISIONAL
(2026-12-26, 20 fits of 10 fixture pairs; benchmarks/runs/2026-12-26/studio/agents/c_critique_final.md, finding 3, and
c_studio_fixes.md). Under it: wall_2 strict 3.5 % and loose 4.0 %, wall_1 strict 7.8 % and loose 11.2 %, all on the
wrong part of the photo, and mismatch_7 strict 3.7 %, right on its far buildings alone. Over it: match_1 loose 16.5 %,
match_3 strict 19.8 %, wall_2 surface 22.1 %, wall_1 surface 33.3 %, and match_1, match_2, match_4 and match_5 strict at
37.2 to 73.7 %. The nearest right fit stands 1.5 points above it."""
DEFAULT_FPS = 30
"""reveal.py's CFG video_fps; the decode reads the real one."""
STILLS = {"before": "before.jpg", "after": "after_aligned.jpg"}
PREVIEWS = {"preview_before": "preview_before.jpg", "preview_after": "preview_after.jpg"}
EXPORT_FILES = {
    "transition.mp4": "clip",
    "before.jpg": "photo",
    "after_aligned.jpg": "photo",
    "after.png": "photo",
    "before_aligned.png": "photo",
    "before_coverage.png": "mask",
}
"""The files of an export a person saves, the clip first: the stills of either frame."""


# ------------------------------------------------------------------ the runs


def chip_of(rec: Json, metrics: Json | None) -> str:
    """The word for one record: decision 8's reading of the exit code, the reason and `passed`."""
    state = str(rec["state"])
    if state == "done" and (metrics or {}).get("passed") is False:
        return "below the bar"
    if state == "refused" and not str(rec.get("reason") or "").removeprefix("FAILED: ").startswith(REFUSALS):
        return "failed"
    return state


def _outputs(rec: Json) -> dict[str, str]:
    return {Path(o["path"]).name: str(o["md5"]) for o in rec.get("outputs") or [] if o.get("path")}


def _unchanged(done: list[Json]) -> bool:
    """Whether the mode's last two finished runs wrote the same stills. The record's own `unchanged_from` compares with
    the stage's last run in any mode, so a strict run after a loose one never carries it."""
    if len(done) < 2:
        return False
    names = identity_of("align", "align")
    new, old = _outputs(done[-1]), _outputs(done[-2])
    return all(n in new and new[n] == old.get(n) for n in names)


def _file(d: Path, job: Json, folder: Path, name: str, rec: Json) -> str | None:
    """The file route's URL with the file's md5, so a rerun's picture has another URL; None when the file is absent."""
    f = folder / name
    if not f.is_file():
        return None
    md5 = _outputs(rec).get(name) or cached_md5(d, f) or "x"
    return f"/api/jobs/{job['id']}/file/{f.relative_to(d)}?m={md5[:8]}"


def run_view(settings: Settings, d: Path, job: Json, mode: str, recs: list[Json]) -> Json | None:
    """One mode's run; None when the mode never ran."""
    mine = [r for r in recs if r["stage"] == "align" and (r.get("knobs") or {}).get("mode") == mode]
    if not mine:
        return None
    latest, done = mine[-1], [r for r in mine if r["state"] == "done"]
    folder = job_root(settings, job) / "align" / mode
    status = read_json(folder / "metrics.json") if done else None
    v: Json = {
        "mode": mode,
        "state": latest["state"],
        "record": latest["id"],
        "reason": latest.get("reason"),
        "chip": chip_of(latest, None),
        "last_attempt": None,
        "wall_s": latest.get("wall_s"),
        "metrics": None,
        "stills": None,
    }
    if not done or not isinstance(status, dict):
        return v
    rec = done[-1]
    metrics: Json = status.get("metrics") or {}
    if latest["state"] in UNFINISHED:
        v["last_attempt"] = attempt_note(dict(latest, state=v["chip"]))
        v["wall_s"] = rec.get("wall_s")
        v["chip"] = chip_of(rec, metrics)
    elif latest["state"] == "done":
        v["chip"] = chip_of(rec, metrics)
    knobs = rec.get("knobs") or {}
    v.update(
        {
            "done_record": rec["id"],
            "metrics": metrics,
            "auto_exposure": status.get("auto_exposure"),
            "note": status.get("note"),
            "params": status.get("params"),
            "limits": status.get("limits"),
            "tune": {k: knobs[k] for k in TUNE_KEYS if knobs.get(k) is not None},
            "stills": {k: _file(d, job, folder, f, rec) for k, f in {**STILLS, **PREVIEWS}.items()},
            "before_full": _file(d, job, folder, "before_full.jpg", rec),
            "geometry": _file(d, job, folder, "geometry.json", rec),
            "mask": _mask_url(d, job, folder, mode, rec),
            "unchanged": _unchanged(done),
        }
    )
    if mode == "surface":
        drawn = subject(d, job)
        v["outline_moved"] = drawn is None or polygon_arg(drawn["pts"]) != subject_of(rec)
    return v


def _mask_url(d: Path, job: Json, folder: Path, mode: str, rec: Json) -> str | None:
    url = _file(d, job, folder, "change_mask.png", rec)
    return url and f"/api/jobs/{job['id']}/align/mask/{mode}.png?{url.rsplit('?', 1)[1]}"


def spread(pts: list[Any], size: list[int]) -> float | None:
    """The share of the photo inside the convex hull of the points (Andrew's monotone chain; both in px of the whole
    photo): 0 for points on one line, None without points."""
    if not pts:
        return None

    def chain(ps: list[tuple[float, float]]) -> list[tuple[float, float]]:
        out: list[tuple[float, float]] = []
        for p in ps:
            while len(out) > 1 and _turn(out[-2], out[-1], p) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    ps = sorted({(float(x), float(y)) for x, y in pts})
    hull = chain(ps) + chain(ps[::-1])
    twice = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(hull, hull[1:] + hull[:1], strict=True))
    return round(abs(twice) / 2 / (size[0] * size[1]), 4)


def _turn(a: tuple[float, float], b: tuple[float, float], c: tuple[float, float]) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _map_chip(n: int | None, total: int) -> str | None:
    """The map's chip under a tenth of the points inside the outline (decision 12), with the count it has."""
    if n is None or n / total >= SUBJECT_FLOOR:
        return None
    return f"{n} of {total} points on the subject" if n else "no inlier on the subject"


def inlier_summary(settings: Settings, d: Path, job: Json, run: Json | None) -> Json | None:
    """The inlier map's numbers from geometry.json: the tool's count, the points it wrote, how much of BEFORE they span,
    and how many of them lie in the subject's outline. The shares are computed on each read, so a new outline needs no
    new run. None before a run."""
    if run is None or not run.get("geometry"):
        return None
    g = read_json(job_root(settings, job) / "align" / run["mode"] / "geometry.json")
    if not isinstance(g, dict):
        return None
    pts = g.get("points_a") or []
    outline = subject(d, job)
    n = sum(inside(x, y, outline["pts"]) for x, y in pts) if outline and pts else None
    share = None if n is None else round(n / len(pts), 4)
    span = spread(pts, g["size_a"]) if g.get("size_a") else None
    return {
        **{k: g.get(k) for k in ("mode", "method", "inliers", "rmse_px", "passed", "held_out")},
        **{k: g.get(k) for k in ("size_a", "size_b", "crop", "full_scale")},
        "points": len(pts),
        "inside": n,
        "share": share,
        "chip": _map_chip(n, len(pts)),
        "spread": span,
        "narrow": span is not None and span < SPREAD_FLOOR,
        "geometry": run["geometry"],
        "picture": run["before_full"],
    }


# ------------------------------------------------------------------ the align view


def _source(folder: Path, key: str, mode: str, label: str, path: str | None, name: str) -> list[Json]:
    size = picture_size(folder / name) if path else None
    if not size:
        return []
    return [{"key": f"{mode}.{key}", "mode": mode, "label": label, "path": path, "w": size[0], "h": size[1]}]


def sources(settings: Settings, job: Json, modes: dict[str, Json | None]) -> list[Json]:
    """The viewer's pictures per finished mode, After first (the wipe's left side). After and Before are the previews,
    each with its full-size still under `full` for 1:1 and 2x; the mask lies on their frame; the inlier map is BEFORE
    uncropped, on which the page draws the points of geometry.json times `full_scale`."""
    out: list[Json] = []
    for mode, run in modes.items():
        if not run or not run["stills"]:
            continue
        folder = job_root(settings, job) / "align" / mode
        for side, label in (("after", "After"), ("before", "Before")):
            row = _source(folder, side, mode, label, run["stills"][f"preview_{side}"], f"preview_{side}.jpg")
            full = picture_size(folder / STILLS[side])
            if row and full:
                row[0]["full"] = {"path": run["stills"][side], "w": full[0], "h": full[1]}
            out += row
        out += _source(folder, "mask", mode, "Change mask", run["mask"], "preview_before.jpg")
        out += _source(folder, "inliers", mode, "Inlier map", run["before_full"], "before_full.jpg")
    return out


def photos(settings: Settings, d: Path, job: Json) -> dict[str, Json | None]:
    """Each photo as it can be looked at and drawn on before any run: a reduced picture (`path`, `w`, `h`) and the whole
    photo's `size` in px; None for a HEIC or a RAW one, which the first alignment makes a picture of (backlog T147)."""
    out: dict[str, Json | None] = {"A": None, "B": None}
    for i, row in enumerate(job.get("inputs") or []):
        pic = photo_picture(settings, d, job, i)
        if pic and row.get("role") in out:
            url = f"/api/jobs/{job['id']}/photo/{i}.jpg?m={str(row['sha256'])[:8]}"
            out[row["role"]] = {"path": url, "w": pic["w"], "h": pic["h"], "size": pic["size"]}
    return out


def exports(settings: Settings, d: Path, job: Json) -> list[Json]:
    """The finished exports of reveal.py in name order, each with its settings, Reveal's metrics and the files a link
    saves."""
    out: list[Json] = []
    for c in (c for c in candidates(settings, d, job) if c["stage"] == "render"):
        folder: Path = c["dir"]
        base = f"/api/jobs/{job['id']}/file/{folder.relative_to(job_root(settings, job))}/"
        files = [
            {"name": n, "kind": kind, "url": base + n, "bytes": (folder / n).stat().st_size}
            for n, kind in EXPORT_FILES.items()
            if (folder / n).is_file()
        ]
        keys = ("name", "path", "record", "mtime", "md5_mp4", "mode", "style", "aspect", "seconds", "frame", "metrics")
        out.append({**{k: c.get(k) for k in keys}, "params": c.get("params"), "files": files})
    return out


def fixture_view(d: Path) -> Json | None:
    """The pair as the stage `import_fixture` copied it, with the request that carries its row to a session."""
    copied = read_json(d / "fixture_import" / "import.json")
    if not isinstance(copied, dict):
        return None
    asked = [
        f.name
        for f in sorted((d / "requests").glob("import_*.json"))
        if (read_json(f) or {}).get("name") == copied.get("name")
    ]
    return {
        **{k: copied.get(k) for k in ("name", "at", "row", "before", "after")},
        "request": asked[0] if asked else None,
        "answered": bool(asked) and (d / "answers" / asked[0]).exists(),
    }


def align_view(settings: Settings, d: Path, job: Json) -> Json:
    recs = records(d)
    modes = {m: run_view(settings, d, job, m, recs) for m in MODES}
    completed = completed_exports(settings, d, job, recs)
    return {
        "modes": modes,
        "bars": BARS,
        "inliers": {m: inlier_summary(settings, d, job, run) for m, run in modes.items()},
        "annotations": load(d, job),
        "photos": photos(settings, d, job),
        "sources": sources(settings, job, modes),
        "exports": exports(settings, d, job),
        "completed": completed,
        "judge": bool(completed),
        "fixture": fixture_view(d),
    }


def extras(settings: Settings, d: Path, job: Json) -> Json:
    """The align flow's key on the job view."""
    return {"align": align_view(settings, d, job)}


# ------------------------------------------------------------------ the tiles


def _view(ctx: TileContext) -> Json:
    v: Json = ctx.once("align", lambda: align_view(ctx.settings, ctx.d, ctx.job))
    return v


def _held(ctx: TileContext) -> list[Json]:
    """The runs that hold a result, in the tool's order of modes."""
    return [r for r in _view(ctx)["modes"].values() if r and r["metrics"] is not None]


def tile_import(ctx: TileContext, v: Json, latest: Json | None) -> None:
    by = {i.get("role"): i for i in ctx.job.get("inputs") or []}
    v["state"] = "done"
    v["detail"] = " · ".join(f"{w} {by[r]['name']}" for r, w in (("A", "before"), ("B", "after")) if r in by)
    held = _held(ctx)
    if held:
        v["thumb"] = held[0]["stills"]["preview_before"]
    elif Path(str((by.get("A") or {}).get("name", ""))).suffix.lower() in THUMB_SUFFIXES:
        v["thumb"] = f"/api/jobs/{ctx.job['id']}/thumb/raw/0"


def tile_import_fixture(ctx: TileContext, v: Json, latest: Json | None) -> None:
    held = _view(ctx)["fixture"]
    if held:
        row = "its row is answered" if held["answered"] else "its row waits for a session"
        v["detail"] = f"{held['name']} in fixtures/; {row}"
        if latest and latest["state"] in UNFINISHED:
            v["last_attempt"], v["reason"], v["state"] = latest["state"], attempt_note(latest), "done"
    elif ctx.job.get("fixture"):
        v["detail"] = f"already the fixture {ctx.job['fixture']}"
    elif not latest:
        v["detail"] = "optional, not run"


def _numbers(run: Json) -> str:
    m = run["metrics"]
    return (
        f"{MATCH_NAMES[run['mode']]} · {m.get('inliers')} points · drift {m.get('rmse_px')} px · "
        f"{m.get('confidence')} of 100"
    )


def tile_align(ctx: TileContext, v: Json, latest: Json | None) -> None:
    """The tile reads the last run's mode, or the last finished one's when the last run left no result."""
    if not latest:
        v["detail"] = "not run"
        return
    view, held = _view(ctx), _held(ctx)
    run = view["modes"].get((latest.get("knobs") or {}).get("mode")) or {}
    v["state"] = run.get("chip") or latest["state"]
    if latest["state"] in UNFINISHED and held:
        done = next(r for r in reversed(ctx.by["align"]) if r["state"] == "done")
        run = view["modes"][done["knobs"]["mode"]]
        v["last_attempt"] = f"{chip_of(latest, None)}: {latest['knobs']['mode']}"
        v["reason"] = attempt_note(dict(latest, state=chip_of(latest, None)))
        v["state"], v["wall_s"] = run["chip"], done.get("wall_s")
    if v["state"] == "below the bar":
        v["chip_key"] = "align.below_the_bar"
    if run.get("metrics") is not None and latest["state"] not in ("running", "cancelling"):
        others = [MATCH_NAMES[r["mode"]] for r in held if r["mode"] != run["mode"]]
        v["detail"] = _numbers(run) + (f" · also {', '.join(others)}" if others else "")
        v["thumb"] = run["stills"]["preview_after"]
        s = view["inliers"][run["mode"]]
        if s and s["chip"]:
            v["warnings"] = [{"key": "align.no_inlier_on_subject", "text": s["chip"]}]
    elif latest.get("reason"):
        v["detail"] = str(latest["reason"])[:160]


def tile_review(ctx: TileContext, v: Json, latest: Json | None) -> None:
    held = _held(ctx)
    if not held:
        v["detail"] = "waits for an alignment"
        return
    v["state"], v["chip_key"] = "ready", "align.ready"
    v["detail"] = f"{', '.join(MATCH_NAMES[r['mode']] for r in held)} to compare"
    v["thumb"] = held[0]["stills"]["preview_before"]


def _exports_tile(ctx: TileContext, v: Json, latest: Json | None, rows: list[Json], word: str) -> Json | None:
    """The tile of a stage that writes exports: how many it holds, and the last run beside them when that one failed.
    Returns the newest export."""
    n = len(rows)
    v["detail"] = f"{n} {word}" + ("" if n == 1 else "s")
    if latest:
        v["state"] = chip_of(latest, None)
    if latest and latest["state"] in UNFINISHED and n:
        v["last_attempt"] = f"{v['state']}: {(latest.get('knobs') or {}).get('name') or latest['id']}"
        v["reason"] = attempt_note(dict(latest, state=v["state"]))
        v["detail"] += f" · last attempt {v['last_attempt']}"
        v["state"], v["wall_s"] = "done", done_wall(ctx.by.get(v["name"], []))
    if not latest and n:
        v["state"] = "done"  # an export written from the shell
    return max(rows, key=lambda c: str(c["mtime"])) if n else None


def tile_render(ctx: TileContext, v: Json, latest: Json | None) -> None:
    last = _exports_tile(ctx, v, latest, _view(ctx)["exports"], "export")
    if last:
        v["thumb"] = f"/api/jobs/{ctx.job['id']}/thumb/render/full/{last['name']}"


def tile_finish(ctx: TileContext, v: Json, latest: Json | None) -> None:
    rows = _view(ctx)["completed"]
    last = _exports_tile(ctx, v, latest, rows, "completed export")
    if last:
        v["thumb"] = last["views"][0]["sources"][1]["path"]
    elif not latest:
        ready = (_view(ctx)["modes"]["surface"] or {}).get("metrics") is not None
        v["detail"] = "optional, not run" if ready else "waits for a surface alignment"
    if any(e["ungraded"] for e in rows):
        v["warnings"] = [{"key": "align.field_ungraded", "text": "field ungraded"}]


def tile_measure(ctx: TileContext, v: Json, latest: Json | None) -> None:
    """The newest measure of any completed export, with what it read of the shift it was given."""
    runs = [(e["name"], m) for e in _view(ctx)["completed"] for m in e["measures"]]
    if not runs:
        if not latest:
            v["detail"] = "optional, not run" if _view(ctx)["completed"] else "waits for a completed export"
        return
    name, m = max(runs, key=lambda r: str(r[1]["at"]))
    v["detail"] = f"{name} · off by {_px(m['dx'])} and {_px(m['dy'])} px · the control reads " + (
        f"{_px(m['control']['dx'])} and {_px(m['control']['dy'])}"
    )
    if latest and latest["state"] in UNFINISHED:
        v["last_attempt"] = latest["state"]
        v["reason"] = attempt_note(latest)
        v["state"], v["wall_s"] = "done", done_wall(ctx.by.get("measure", []))


def _px(value: float | None) -> str:
    return "none" if value is None else f"{value:.2f}"


def tile_skeptic(ctx: TileContext, v: Json, latest: Json | None) -> None:
    asked = [r for r in ctx.reqs if r["kind"] == "skeptic"]
    if asked:
        v["state"], v["detail"] = skeptic_state(ctx.settings, asked[-1])
    else:
        v["detail"] = "no request yet" if _view(ctx)["judge"] else "waits for a completed export"
    v["verdicts"] = verdicts(ctx.d)


TILES: dict[str, TileFn] = {
    "import": tile_import,
    "import_fixture": tile_import_fixture,
    "align": tile_align,
    "review": tile_review,
    "render": tile_render,
    "finish": tile_finish,
    "measure": tile_measure,
    "skeptic": tile_skeptic,
}
"""The align flow's tile function per stage name."""


# ------------------------------------------------------------------ an export's render view


def render_view(settings: Settings, d: Path, job: Json, kind: str, name: str) -> Json:
    """GET /api/jobs/<id>/render/full/<name> for an align job: the base view, the decoded step series, and the clip's
    own frame count, size, rate and darkest frame, since metrics.json holds none of them. A completed export adds its
    row of the align view under `completed`, and `clips`: the decode of each of its three clips, about 11 s for a wall
    pair on the first read and kept after it."""
    own = base_render_view(settings, d, job, kind, name, DEFAULT_FPS)
    dec = step_series(d, dict(own, dir=settings.root / own["path"]))
    own["steps"] = dec.get("steps") or []
    own["decode"] = {k: dec.get(k) for k in ("frames", "size", "fps", "darkest_mean")}
    own["frames"] = dec.get("frames")
    own["canvas"] = dec.get("size")
    own["fps"] = dec.get("fps") or own["fps"]
    if own["stage"] == "finish":
        done = next(e for e in completed_exports(settings, d, job, records(d)) if e["name"] == name)
        own.update({"files": done["files"], "completed": done, "clips": clip_decodes(settings, d, done)})
        return own
    row: list[Any] = [e for e in exports(settings, d, job) if e["name"] == name]
    own["files"] = row[0]["files"] if row else []
    return own
