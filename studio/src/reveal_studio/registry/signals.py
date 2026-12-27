"""What a job's own files say about its photos and its newest clip: the `signals` the recipes, the scoped rulings and the
fault table read (design note of 2026-12-27, section 6).

`signals_for(d, job)` reads what the stages already wrote and computes nothing on a picture. A signal that no file holds
is absent, and no trigger reads an absent signal as a yes. No signal holds the job's, the sequence's or a photo's name.

Two photos (transitions.py's report.json, Reveal's metrics.json and geometry.json, annotations.json):
  relation_long    the long edge the relation was read at, in px; 0 is the photos' own size
  pair_class       "A", one geometry found, or "B" (transitions.py:834: 30 matched points and a sane homography)
  matched_points   the points on that homography
  certainty        the flow's forward and backward agreement, 0 to 1; class A only, since class B always reports 0.5
  move_px          the median move at the read's size
  reveal           {"state": "passed" | "weak" | "refused", "mode", "method", "points", "rmse_px", "changed_pct",
                    "on_subject": the share of the points inside the drawn outline}
  outline          true when an outline of the subject is drawn on the first photo

Several stills (prep.json, readers/readers.json, probe/probe.json, lit.json, zoom.json):
  stills           the count of photos of the job (two photos have it too)
  lines            per still but the first: {"i", "how": "points" | "pattern" | "lost" | "cut", "points", "cc"}
  lost, cut        the stills no fit held, and those declared a cut
  lab              per pair of neighbours, the share of the picture that differs by more than 14 Lab levels
  fades            the pairs on which the optical-flow morph found no fit
  watched          the watched box that sits farthest off after the final fit: {"name", "box", "px"}
  copies           the stills that are a lit or an enlarged copy of another one
  depth_maps, canvas, crop, long, maps, scaled, lock_window

His marks (marks/marks.json, written by the marks builder):
  marks            [{"id", "on": the photo's index, "colour", "meaning", "label", "partner", "share": of the photo's area,
                    "size": [w, h] in px, "box": fractions of the photo}]

The judgement no file holds:
  kind             what kind of change this is, a key of registry/recipes.py KINDS. `signals_for` never sets it. The
                   caller adds it from his press or the director's answer; a mark names it on its own.

The clip (the newest finished render, or the folder the caller names):
  clip             see clip_signals
"""

from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any, TypeGuard

from reveal_studio.fs import Json, read_json
from reveal_studio.registry.marks import BECOMES

Signals = dict[str, Any]
NO_FIT_FLOW = "saliency-panzoom"
"""The method transitions.py falls back to when it finds no shared geometry (a pair's class B; probe.json's `flow`)."""
FULL_READ = 1920
"""The relation is read at 1920 px (design note, decision 11): at 480 px three of 21 pairs read as class B that hold 70
to 1,186 matched points at 1920 px (e_recipes_pairs.md C)."""
SPACES = re.compile(r"\s+")


def number(v: Any) -> TypeGuard[float]:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def full_read(s: Signals) -> bool:
    """Whether the relation was read at a size its class can be trusted at."""
    long = s.get("relation_long")
    return number(long) and (long == 0 or long >= FULL_READ)


# ------------------------------------------------------------------ the job's folders


def base_of(d: Path, rel_path: str) -> Path | None:
    """The folder a record's repo-relative path starts at: the first parent of the job folder that holds it."""
    p = Path(rel_path)
    if p.is_absolute():
        return Path("/") if p.exists() else None
    return next((q for q in d.parents if (q / p).exists()), None)


def run_root(d: Path, job: Json) -> Path:
    """The run folder: the job folder, its run/ folder, or an adopted folder that lies outside the job."""
    root = str(job.get("root") or "")
    base = base_of(d, root) if root else None
    return base / root if base else d


def finished(d: Path, *stages: str) -> list[Json]:
    """The records of these stages that ended with a result or a refusal, newest first."""
    found = [read_json(p) for p in (d / "stages").glob("*/stage.json")]
    rows = [r for r in found if isinstance(r, dict) and r.get("stage") in stages]
    rows = [r for r in rows if r.get("state") in ("done", "refused")]
    return sorted(rows, key=lambda r: (str(r.get("started") or ""), str(r.get("id") or "")), reverse=True)


def out_of(d: Path, rec: Json) -> Path | None:
    path = str(rec.get("out_final") or "")
    base = base_of(d, path) if path else None
    return base / path if base else None


# ------------------------------------------------------------------ two photos


def relation_signals(report: Any) -> Signals:
    """The relation as one report.json of transitions.py states it."""
    if not isinstance(report, dict) or report.get("class") not in ("A", "B"):
        return {}
    out: Signals = {
        "relation_long": (report.get("spec") or {}).get("max_long_edge", 0),
        "pair_class": report["class"],
        "matched_points": report.get("sparse_inliers"),
        "move_px": report.get("median_disp_px"),
    }
    if report["class"] == "A":
        out["certainty"] = report.get("mean_certainty")
    return {k: v for k, v in out.items() if v is not None}


def _relation(d: Path, root: Path, job: Json) -> Signals:
    """The relation read at the largest size among the relation stage and the job's own renders; a render whose class
    was forced says nothing about the photos."""
    reports = [read_json(d / "relation/report.json")]
    reports += [read_json(p) for p in sorted((root / str(job.get("seq") or "-")).glob("*/report.json"))]
    free = [r for r in reports if isinstance(r, dict) and not (r.get("spec") or {}).get("force_class")]
    reads = [s for s in map(relation_signals, free) if s]
    return max(reads, key=lambda s: s["relation_long"] or math.inf, default={})


def inside_share(points: Any, corners: Any) -> float | None:
    """The share of the points inside the polygon, by the even-odd rule."""
    if not points or not corners or len(corners) < 3:
        return None

    def inside(x: float, y: float) -> bool:
        hit = False
        x1, y1 = corners[-1]
        for x2, y2 in corners:
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                hit = not hit
            x1, y1 = x2, y2
        return hit

    return round(sum(inside(x, y) for x, y in points) / len(points), 4)


def reveal_signals(metrics: Any, geometry: Any = None, outline: Any = None) -> Json | None:
    """Reveal's reading of the two photos from the files one alignment left."""
    m = metrics.get("metrics") if isinstance(metrics, dict) else None
    if not isinstance(m, dict):
        return None
    out = {
        "state": "passed" if m.get("passed") else "weak",
        "mode": metrics.get("mode"),
        "method": m.get("method"),
        "points": m.get("inliers"),
        "rmse_px": m.get("rmse_px"),
        "changed_pct": m.get("changed_pct"),
        "on_subject": inside_share((geometry or {}).get("points_a"), outline),
    }
    return {k: v for k, v in out.items() if v is not None}


def _reveal(d: Path, outline: Any) -> Json | None:
    """The newest answer of Reveal: a verdict, an alignment, or a refusal."""
    for rec in finished(d, "verdict", "align"):
        if rec["state"] == "refused":
            return {"state": "refused", "mode": (rec.get("knobs") or {}).get("mode") or "reshot"}
        folder = out_of(d, rec)
        got = folder and reveal_signals(
            read_json(folder / "metrics.json"), read_json(folder / "geometry.json"), outline
        )
        if got:
            return got
    return None


def _outline(d: Path, job: Json) -> list[Any] | None:
    """The outline drawn on the job's own first photo (jobs/annotations.py): none when the photo changed since."""
    shas = {i.get("sha256") for i in job.get("inputs") or [] if i.get("role") == "A"}
    for a in read_json(d / "annotations.json") or []:
        if isinstance(a, dict) and a.get("role") == "subject" and (a.get("image") or {}).get("sha256") in shas:
            pts = a.get("pts")
            return pts if isinstance(pts, list) else None
    return None


# ------------------------------------------------------------------ his marks


def _mark(m: Json) -> Json:
    """One mark, its box as fractions of its photo."""
    image, box = m.get("image") or {}, m.get("bbox")
    w, h, share = image.get("w"), image.get("h"), m.get("area_share")
    size = [w, h] if number(w) and number(h) and w * h > 0 else None
    frac = [v / size[i % 2] for i, v in enumerate(box)] if size and isinstance(box, list) and len(box) == 4 else None
    return {
        **{k: m.get(k) for k in ("id", "colour", "partner")},
        "on": m["on"]["index"],
        "meaning": m.get("meaning") or BECOMES,
        "label": SPACES.sub(" ", str(m.get("label") or "")).strip(),
        "share": share if number(share) else None,
        "size": size,
        "box": [round(v, 4) for v in frac] if frac else None,
    }


def mark_signals(rows: Any, shas: list[Any] | None = None) -> list[Json]:
    """The marks on the job's photos as the triggers read them (jobs/marks.py writes them). A mark on a clip's frame
    points at a fault, not at a thing of a photo, so it is left out; so is a mark on a photo whose bytes changed since,
    when `shas` names the job's inputs."""
    held = rows.get("marks") if isinstance(rows, dict) else rows
    out = []
    for m in held if isinstance(held, list) else []:
        on = (m.get("on") or {}) if isinstance(m, dict) else {}
        i = on.get("index")
        if on.get("kind") != "photo" or not isinstance(i, int):
            continue
        if shas is None or (i < len(shas) and (m.get("image") or {}).get("sha256") == shas[i]):
            out.append(_mark(m))
    return out


# ------------------------------------------------------------------ several stills


def _line(i: int, fr: Json) -> Json:
    method = str(fr.get("method") or "")
    how = "points"
    if method.startswith("cut"):
        how = "cut"
    elif method == "identity" or fr.get("trusted") is False:
        how = "lost"
    elif method.startswith("ecc"):
        how = "pattern"
    direct = fr.get("direct") or {}
    points = fr.get("inliers") if fr.get("inliers") is not None else direct.get("inliers")
    row = {"i": i, "how": how, "points": points, "cc": fr.get("cc")}
    return {k: v for k, v in row.items() if v is not None}


def _watched(prep: Json) -> Json | None:
    """The watched box whose content sits farthest off after the final fit."""
    boxes: Json = prep["windows"] if isinstance(prep.get("windows"), dict) else {}
    far: Json | None = None
    for fr in prep.get("frames") or []:
        for name, w in ((fr.get("windows") or {}) if isinstance(fr, dict) else {}).items():
            fit = ((w or {}).get("fits") or {}).get("final") or {}
            if not number(fit.get("dx")) or not number(fit.get("dy")):
                continue
            px = round(math.hypot(fit["dx"], fit["dy"]), 2)
            if far is None or px > far["px"]:
                far = {"name": name, "box": boxes.get(name) or w.get("box"), "px": px}
    return far


def _lines(prep: Any) -> Signals:
    """How the registration placed each still."""
    if not isinstance(prep, dict) or not prep.get("frames"):
        return {}
    frames = prep["frames"]
    lines = [_line(i, fr) for i, fr in enumerate(frames) if i and "method" in fr]
    return {
        "stills": len(frames),
        "lines": lines,
        **{how: [r["i"] for r in lines if r["how"] == how] for how in ("lost", "cut")},
        "maps": [fr.get("H_to_canvas") for fr in frames],
        "scaled": [s.get("scaled") for s in prep.get("sources") or []],
        "watched": _watched(prep),
        **{k: prep.get(k) for k in ("canvas", "crop", "long", "lock_window")},
    }


def _pairs(table: Any) -> list[Json]:
    rows = table.get("pairs") if isinstance(table, dict) else None
    return [p for p in rows or [] if isinstance(p, dict)]


def loop_signals(prep: Any, readers: Any = None, probe: Any = None, copies: list[int] | None = None) -> Signals:
    """What the registration, the readers and the probe say about a set of stills."""
    lab = [p["lab_above_14"] for p in _pairs(readers) if number(p.get("lab_above_14"))]
    morphs = [(p, ((p.get("methods") or {}).get("morph") or {}).get("flow")) for p in _pairs(probe)]
    fades = [[p["a"], p["b"]] for p, flow in morphs if flow == NO_FIT_FLOW]
    out = _lines(prep) | {"lab": lab or None, "fades": fades or None, "copies": copies or None}
    return {k: v for k, v in out.items() if v is not None}


def _copies(prep_dir: Path) -> list[int]:
    """The stills that loop_develop.py lit (lit.json) and loop_pin.py enlarged (zoom.json), by their number."""
    names: list[str] = []
    for f in ("lit.json", "zoom.json"):
        got = read_json(prep_dir / f)
        names += list(got) if isinstance(got, dict) else []
    return sorted(int(n) for n in (re.sub(r"\D", "", x) for x in names) if n)


def _loop(root: Path, job: Json) -> Signals:
    folder = root / "in" / str(job.get("seq") or "-")
    s = loop_signals(
        read_json(folder / "prep.json"),
        read_json(folder / "readers/readers.json"),
        read_json(folder / "probe/probe.json"),
        _copies(folder),
    )
    if "lines" in s:
        s["depth_maps"] = all((folder / f"depth_k{i}.npy").is_file() for i in range(s["stills"]))
    return s


# ------------------------------------------------------------------ the clip


REPORT_KEYS = ("class", "method", "sparse_inliers", "mean_certainty", "median_disp_px", "n_frames")
INFO_KEYS = (
    *("frames", "fps", "seconds", "step_first", "step_last", "step_max", "motion_pauses", "motion_jumps", "quad"),
    *("b_inside_first", "guard_share_max", "residual_edge_max", "halo_ring_max", "motion", "layers"),
)


def clip_signals(flow: str, folder: Path, knobs: Json | None = None) -> Json | None:
    """One finished clip: the knobs it was made with, and the numbers its script wrote beside it.

    loop: `plan`, `steps` (the mean change from frame to frame, in grey levels), `made` and `step_of` (per frame, how it
    was made and which step of the plan it belongs to), `seam_step`, `dexp_max`. pair: report.json's class, method and
    counts. director: info.json's measures and its resolved beats (`layers`); signals_for adds the plan it rendered."""
    out: Json = {"kind": "draft" if "drafts" in folder.parts else "full", "name": folder.name, "knobs": knobs or {}}
    if flow == "loop":
        measure, rows, plan = (read_json(folder / f) for f in ("measure.json", "frames.json", "plan.json"))
        if not isinstance(measure, dict) or not isinstance(plan, dict):
            return None
        rows = rows if isinstance(rows, list) else []
        out |= {k: measure.get(k) for k in ("frames", "fps", "steps", "seam_step", "dexp_max")}
        out |= {"plan": plan, "made": [r.get("generated") for r in rows], "step_of": [r.get("step") for r in rows]}
    elif flow == "pair":
        report = read_json(folder / "report.json")
        if not isinstance(report, dict):
            return None
        out |= {k: report.get(k) for k in REPORT_KEYS}
    elif flow == "director":
        info = read_json(folder / "info.json")
        if not isinstance(info, dict):
            return None
        out |= {k: info.get(k) for k in INFO_KEYS}
    elif not (folder / "metrics.json").is_file():
        return None
    return {k: v for k, v in out.items() if v is not None}


def _plan_of(d: Path, ref: Any) -> Any:
    """The director plan a record names: saved in the job, or frozen under scripts/research/plans/."""
    kind, _, name = str(ref or "").partition(":")
    frozen = f"scripts/research/plans/{name}.json"
    base = base_of(d, frozen) if kind == "frozen" else None
    return read_json(base / frozen if base else d / "plans" / f"{name}.json") if name else None


def _clip(d: Path, job: Json, folder: Path | None) -> Json | None:
    """The clip in `folder`, else the newest one he asked for: a preview or a part of a clip is a look, and no rule
    speaks of it (the drive of 2026-12-27, F3)."""
    flow = str(job.get("flow") or "")
    for rec in finished(d, "render"):
        if folder is None and (rec.get("preview") or rec.get("part")):
            continue
        made = out_of(d, rec)
        if made is not None and (folder is None or made == folder.resolve() or made == folder):
            got = clip_signals(flow, made, rec.get("knobs"))
            if got and flow == "director":
                plan = _plan_of(d, (rec.get("knobs") or {}).get("plan"))
                got |= {"plan": plan} if isinstance(plan, dict) else {}
            if got:
                return got
    return clip_signals(flow, folder) if folder is not None else None


def signals_for(d: Path, job: Json, clip: Path | None = None) -> Signals:
    """Every signal the job's files hold. `clip` names a render's folder; without it the newest finished render is read."""
    root = run_root(d, job)
    out: Signals = {"stills": len(job.get("inputs") or [])}
    if job.get("flow") == "loop":
        out |= _loop(root, job)
    else:
        outline = _outline(d, job)
        out |= _relation(d, root, job)
        out |= {"outline": outline is not None, "reveal": _reveal(d, outline)}
    shas = [i.get("sha256") for i in job.get("inputs") or []]
    out |= {"marks": mark_signals(read_json(d / "marks/marks.json"), shas), "clip": _clip(d, job, clip)}
    return {k: v for k, v in out.items() if v is not None}
