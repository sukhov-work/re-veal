"""The completed exports of an align job (phase C, decisions 45 to 50): what `wall_pairs.py render-after` wrote under
<pair>/finish_<name>/, read for the align view's key `completed`, one row per export:

  {"name", "path", "record", "mtime", "mp4", "md5_mp4", "size",
   "field", "field_max_px",       the smooth field's width and its largest move, px of BEFORE; 0 and null without one
   "ungraded", "verdict",         decision 48: a field waits for a skeptic's answer that names this export
   "fit_changed",                 the surface fit is another one now, so this export takes no new measure
   "chips": [{"key", "text"}],
   "real_share",                  the share of the frame where BEFORE is real, not filled in
   "keep": [...],                 the keep boxes the script was given, and which crops hold each
   "views": [...],                the three views: the full frame, real pixels only, 4:5
   "measures": [...],             the joint measures, oldest first
   "files": [...]}                what a link saves

A view names a rectangle of AFTER's frame, its clip, and three pictures cut to that rectangle: After, Before and the
filled part as an overlay, each in the shape of the align view's `sources`. A cut is made on its first request
(server/routes_align.get_cut, media/align.cut_picture).

A measure's reading of the control shift is the control's median less the measure's own: the control moves AFTER by a
known amount on top of whatever offset the export has. A median over no joint is null here; the script writes 0.0.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json, rel
from reveal_studio.jobs.candidates import cached_md5, candidates, verdicts
from reveal_studio.jobs.store import job_root
from reveal_studio.media.align import cut_size
from reveal_studio.media.pair import step_series
from reveal_studio.runner.argv_align import fit_changed

VIEWS = (
    ("full", "Full frame", "video_native", None),
    ("real", "Real pixels only", "video_real_pixels", "real_rectangle"),
    ("4x5", "4:5", "video_4x5", "window_4x5"),
)
"""A view's key and label, the clip's block of render.json and the block of its rectangle (None: the whole frame)."""
CUTS = (("after", "After", "after.jpg"), ("before", "Before", "before.jpg"), ("filled", "Filled in", "filled.png"))
"""The pictures of a view, After first: the wipe's left side."""
REAL_FLOOR = 0.9
"""Under this share of real BEFORE pixels a view says that it is filled in (STUDIO.md section 14, his answer of
2026-11-18 on the generated fill)."""
FILES = {
    "reveal_native.mp4": "clip",
    "reveal_real_pixels.mp4": "clip",
    "reveal_4x5.mp4": "clip",
    "after.png": "photo",
    "before_aligned.png": "photo",
    "after.jpg": "photo",
    "before_aligned.jpg": "photo",
    "before_coverage.png": "mask",
}
"""The files a person saves, the clips first."""
CONTROL = "control_shift_2_-1.5"
DECODED = ("frames", "size", "fps", "darkest_mean")
"""What a decode of a clip tells of it."""
DECODING = threading.Lock()
"""One decode of an export's clips at a time: a second request then reads what the first one kept."""


def _chip(key: str, text: str) -> Json:
    return {"key": key, "text": text}


def view_rects(info: Json) -> dict[str, list[int]]:
    """Each view's rectangle [x, y, w, h] in AFTER px, from render.json."""
    w, h = info["size"]
    return {key: [0, 0, w, h] if block is None else [int(info[block][k]) for k in "xywh"] for key, _, _, block in VIEWS}


def _md5s(d: Path, c: Json, rec: Json | None) -> dict[str, str | None]:
    """Each file's md5: the record's outputs, else hashed once and kept."""
    known = {Path(o["path"]).name: str(o["md5"]) for o in (rec or {}).get("outputs") or [] if o.get("path")}
    return {n: known.get(n) or cached_md5(d, c["dir"] / n) for n in FILES}


def _views(info: Json, base: str, files: str, md5: dict[str, str | None]) -> list[Json]:
    """`base` is the cut route's prefix, `files` the file route's, for this export."""
    out: list[Json] = []
    tag = f"?m={(md5['before_aligned.jpg'] or 'x')[:8]}"
    for (key, label, clip, block), rect in zip(VIEWS, view_rects(info).values(), strict=True):
        share = info["before_real_share_of_frame"] if block is None else info[block]["before_real_share"]
        chips = [_chip("align.filled_in", "filled in")] if share < REAL_FLOOR else []
        if block and any(not k[f"inside_{block}"] for k in info.get("keep") or []):
            chips.append(_chip("align.cuts_keep_box", "cuts a kept box"))
        sources = []
        for name, word, file in CUTS:
            (w, h), (fw, fh) = cut_size(rect, False), cut_size(rect, True)
            row = {"key": f"{key}.{name}", "view": key, "label": word, "path": f"{base}/{key}/fit/{file}{tag}"}
            full = {"path": f"{base}/{key}/large/{file}{tag}", "w": fw, "h": fh}
            sources.append({**row, "w": w, "h": h, "full": full})
        v = info.get(clip) or {}
        out.append(
            {
                "key": key,
                "label": label,
                "rect": rect,
                "real_share": share,
                "chips": chips,
                "clip": {
                    "name": v.get("file"),
                    "url": files + str(v.get("file")),
                    "md5": md5.get(str(v.get("file"))),
                    "size": v.get("size"),
                    "frames": v.get("frames"),
                }
                if v
                else None,
                "sources": sources,
            }
        )
    return out


def _median(row: Json, key: str) -> float | None:
    """A median, or None when no joint was measured for it: the script writes 0.0 then."""
    return row[key] if row["joints_v" if key.startswith("dx") else "joints_h"] else None


def _shift(measured: float | None, control: float | None) -> float | None:
    return None if measured is None or control is None else round(control - measured, 2)


def _reading(v: Json) -> Json:
    """verify.json as the page shows it: the export's own offsets, and what the measure read of the known shift."""
    own, ctl = v["measure"], v[CONTROL]
    dx, dy = _median(own, "dx_median"), _median(own, "dy_median")
    return {
        "strip_px": v.get("strip_px"),
        "joints": [own["joints_v"], own["joints_h"]],
        "dx": dx,
        "dy": dy,
        "dx_abs": _median(own, "dx_abs_median"),
        "dy_abs": _median(own, "dy_abs_median"),
        "control": {
            "shift": ctl["shift_control"],
            "dx": _shift(dx, _median(ctl, "dx_median")),
            "dy": _shift(dy, _median(ctl, "dy_median")),
        },
        "zones": [
            {
                "zone": a["zone"],
                "n_v": a["n_v"],
                "dx": a["dx_med"],
                "n_h": a["n_h"],
                "dy": a["dy_med"],
                "control_dx": _shift(a["dx_med"], b["dx_med"]),
                "control_dy": _shift(a["dy_med"], b["dy_med"]),
            }
            for a, b in zip(own["zones"], ctl["zones"], strict=True)
        ],
    }


def measures(settings: Settings, folder: Path, recs: list[Json]) -> list[Json]:
    """The finished joint measures of an export, <export>/measures/<stamp>/verify.json, oldest first."""
    made = {r.get("out_final"): r for r in recs if r["stage"] == "measure" and r["state"] == "done"}
    out = []
    for f in sorted((folder / "measures").glob("*/verify.json")):
        v = read_json(f)
        if f.parent.name.endswith(".part") or not isinstance(v, dict):
            continue
        rec = made.get(rel(f.parent, settings.root)) or {}
        out.append({"record": rec.get("id"), "at": rec.get("started") or f.parent.name, **_reading(v)})
    return out


def completed_exports(settings: Settings, d: Path, job: Json, recs: list[Json]) -> list[Json]:
    """The completed exports in name order, each as the module's docstring lists it."""
    out: list[Json] = []
    given = verdicts(d)
    by_id = {r["id"]: r for r in recs}
    for c in (c for c in candidates(settings, d, job) if c["stage"] == "finish"):
        folder: Path = c["dir"]
        info: Json = read_json(folder / "render.json") or {}
        rec = by_id.get(c["record"] or "")
        md5 = _md5s(d, c, rec)
        field = float(info.get("field_sigma_before_px") or 0)
        vd = given.get(c["name"])
        graded = vd is not None and vd["judged_md5"] == c["md5_mp4"]
        files = f"/api/jobs/{job['id']}/file/{folder.relative_to(job_root(settings, job))}/"
        out.append(
            {
                **{k: c[k] for k in ("name", "path", "record", "mtime", "mp4", "md5_mp4")},
                "size": info["size"],
                "field": field,
                "field_max_px": info.get("field_max_before_px"),
                "ungraded": field > 0 and not graded,
                "verdict": vd if graded else None,
                "fit_changed": fit_changed(settings, job, rec),
                "chips": [_chip("align.field_ungraded", "field ungraded")] if field > 0 and not graded else [],
                "real_share": info["before_real_share_of_frame"],
                "keep": info.get("keep") or [],
                "views": _views(info, f"/api/jobs/{job['id']}/align/cut/{c['name']}", files, md5),
                "measures": measures(settings, folder, recs),
                "files": [
                    {"name": n, "kind": kind, "url": files + n, "bytes": (folder / n).stat().st_size}
                    for n, kind in FILES.items()
                    if (folder / n).is_file()
                ],
            }
        )
    return out


def clip_decodes(settings: Settings, d: Path, export: Json) -> list[Json]:
    """Each clip of a completed export as decoded: its frames, size, rate and darkest frame's mean (STUDIO.md section
    14: a video is decoded after it is written). Kept under cache/steps/ by the clip's md5."""
    out: list[Json] = []
    folder = settings.root / export["path"]
    with DECODING:
        for v in (v for v in export["views"] if v["clip"]):
            clip = v["clip"]
            what: Json = {"dir": folder, "mp4": clip["name"], "kind": "full", "name": f"{export['name']}_{v['key']}"}
            dec: dict[str, Any] = step_series(d, {**what, "md5_mp4": clip["md5"]})
            n = dec.get("frames") or 0  # 0: the clip does not open, and nothing else was read of it
            read = {k: dec.get(k) if n else None for k in DECODED}
            out.append({"view": v["key"], "name": clip["name"], **read, "frames": n})
    return out
