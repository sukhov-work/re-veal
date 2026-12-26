"""What the owner and the session write into a job: request files, his grade per round (his text, or the picks of a
two-photo flow with his text), the frames he marks, and the request that hands a copied fixture pair to a session."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json, rel, stamp, write_json
from reveal_studio.jobs.candidates import candidate, candidates, rounds
from reveal_studio.registry.schema import NAME_RE

REQUEST_KINDS = ("skeptic", "plan", "reading", "director", "keyframe")
"""The requests about a job's renders. The kind `import` has its own writer (`write_import_request`)."""
# The picks shape of the director rounds (benchmarks/runs/2026-10-17/director_r11/director_picks_11.json), checked as
# the workbench checked it (scripts/research/director_ui.py:688-707); the pair and director flows grade in it.
PICK_TOP = frozenset({"date", "page", "best", "clips"})
PICK_CLIP = frozenset({"acceptable", "note", "props"})
PICK_CLIP_OPT = frozenset({"frames", "render", "draft"})
PICK_PROPS = frozenset({"one_picture", "transforms", "not_invented"})


def owner_frames(d: Path) -> list[Any]:
    """The frames he marked, as saved under owner_frames/ (an unreadable file reads as None)."""
    return [read_json(f) for f in sorted((d / "owner_frames").glob("*.json"))]


def write_request(settings: Settings, d: Path, job: Json, kind: str, body: Json) -> Json:
    """requests/<kind>_<stamp>.json with the candidates' md5s, his brief and marks, and the answer's expected shape."""
    if kind == "import":
        return write_import_request(settings, d, job)
    if kind not in REQUEST_KINDS:
        raise StudioError("a request kind is skeptic, plan, reading, director, keyframe or import", 400)
    cands = candidates(settings, d, job)
    pool = [c["name"] for c in cands if c["kind"] == "full"]
    wall = kind == "skeptic" and job.get("flow") == "align"
    if wall:  # decision 50: this flow asks a skeptic about its completed exports only
        pool = [c["name"] for c in cands if c.get("stage") == "finish"]
        if not pool:
            raise StudioError("a skeptic compares completed exports, and this job holds none: make one first", 409)
    names = body.get("candidates") or pool
    chosen = []
    for n in names:
        c = next((c for c in cands if c["name"] == n and c["kind"] == "full"), None)
        if not c:
            raise StudioError(f"no full render {n}", 404)
        if wall and n not in pool:
            raise StudioError(f"{n} is a plain export: a skeptic is asked about completed ones", 400)
        chosen.append(
            {
                "name": n,
                "path": c["path"],
                "md5_mp4": c["md5_mp4"],
                "frames": c["frames"],
                "canvas": c["canvas"],
                "plan_sha256": c.get("plan_sha256"),
                # which clip the md5 is of (a completed export holds three), and the correction on trial
                **({"mp4": c["mp4"], "field": c.get("field_sigma_before_px")} if wall else {}),
            }
        )
    (d / "requests").mkdir(exist_ok=True)
    fname = f"{kind}_{stamp()}.json"
    req = {
        "kind": kind,
        "at": now_iso(),
        "job": job["id"],
        "job_dir": rel(d, settings.root),
        "root": job["root"],
        "seq": job["seq"],
        "brief": str(body.get("brief", "")),
        "candidates": chosen,
        "crops": body.get("crops") or [],
        "owner_frames": owner_frames(d),
        "answer": {
            "file": f"answers/{fname}",
            "shape": {
                "at": "<iso>",
                "candidates": {
                    "<name>": {
                        "verdict": "READY | READY WITH A NOTE | NOT READY",
                        "judged_md5": "<the md5_mp4 judged>",
                        "note": "<one line>",
                        **(
                            {"look": "<what to look at, one line>", "faults": "<the faults to expect, one line>"}
                            if job.get("flow") == "director"
                            else {}
                        ),
                    }
                },
                "report": f"answers/{fname[:-5]}.md (the crops beside it)",
            },
        },
    }
    write_json(d / "requests" / fname, req)
    log(f"{d.name}: request {fname} ({len(chosen)} candidates)")
    return {"file": rel(d / "requests" / fname, settings.root), "name": fname}


def write_import_request(settings: Settings, d: Path, job: Json, record: str | None = None) -> Json:
    """requests/import_<stamp>.json for the pair the stage `import_fixture` copied into fixtures/: the two copies, the
    draft row for fixtures/MANIFEST.md and the metrics of the job's alignments, for a session to fill the row and append
    it. One request per copied pair: a second call answers the one that exists. The Runner calls it when the stage is
    done (`record`); POST /api/jobs/<id>/requests/import calls it again when that write failed."""
    copied = read_json(d / "fixture_import" / "import.json")
    if not isinstance(copied, dict):
        raise StudioError("no pair of this job was copied into fixtures/: run the stage `add to fixtures` first", 409)
    for f in sorted((d / "requests").glob("import_*.json")):
        if (read_json(f) or {}).get("name") == copied.get("name"):
            return {"file": rel(f, settings.root), "name": f.name}
    aligned = {p.parent.name: (read_json(p) or {}).get("metrics") for p in sorted((d / "align").glob("*/metrics.json"))}
    fname = f"import_{stamp()}.json"
    req = {
        "kind": "import",
        "at": now_iso(),
        "job": job["id"],
        "job_dir": rel(d, settings.root),
        "root": job["root"],
        "seq": job["seq"],
        "brief": f"Fill the draft row of {copied.get('name')} and append it to the table in fixtures/MANIFEST.md.",
        "name": copied.get("name"),
        "record": record,
        "row": copied.get("row"),
        "columns": copied.get("columns"),
        "photos": {"before": copied.get("before"), "after": copied.get("after")},
        "alignments": {m: v for m, v in aligned.items() if not m.endswith(".part")},
        "candidates": [],
        "answer": {"file": f"answers/{fname}", "shape": {"at": "<iso>", "row": "<the row as appended>"}},
    }
    write_json(d / "requests" / fname, req)
    log(f"{d.name}: request {fname} (the pair {copied.get('name')} in fixtures/)")
    return {"file": rel(d / "requests" / fname, settings.root), "name": fname}


def check_picks(obj: Any) -> None:
    """The picks object as the workbench took it: exactly date, page, best and clips; best and clips objects; per clip
    acceptable, note and props, with frames, render and draft allowed; props exactly the three boxes. 400 otherwise."""
    if not isinstance(obj, dict) or set(obj) != PICK_TOP:
        keys = sorted(obj) if isinstance(obj, dict) else type(obj).__name__
        raise StudioError(f"picks keys must be exactly {sorted(PICK_TOP)}, not {keys}", 400)
    if not isinstance(obj["best"], dict) or not isinstance(obj["clips"], dict):
        raise StudioError("picks: best and clips must be objects", 400)
    for tag, c in obj["clips"].items():
        if not isinstance(c, dict) or not (PICK_CLIP <= set(c) <= PICK_CLIP | PICK_CLIP_OPT):
            raise StudioError(f"picks: clip {tag}: keys {sorted(c) if isinstance(c, dict) else c!r}", 400)
        if not isinstance(c["props"], dict) or set(c["props"]) != PICK_PROPS:
            raise StudioError(f"picks: clip {tag}: props must be exactly {sorted(PICK_PROPS)}", 400)


def save_picks(d: Path, picks: Any) -> Path:
    """picks/<flow>_picks_<stamp>.json after the shape check (director_picks_ for a director job, as the rounds of
    2026-10 named them); a second save in the same second gets _2, _3."""
    check_picks(picks)
    flow = str((read_json(d / "job.json") or {}).get("flow") or "director")
    base = d / "picks" / f"{flow}_picks_{stamp()}"  # director_picks_<stamp>.json for a director job
    p, k = base.with_suffix(".json"), 1
    while p.exists():
        k += 1
        p = base.with_name(f"{base.name}_{k}.json")
    write_json(p, picks)
    return p


def save_grade(d: Path, body: Json) -> Json:
    """His words verbatim for a round (the latest by default) with the page md5, or 'ungraded by his word'. With
    `picks` (a two-photo flow's grade) the picks file is written first and the round's grade is {at, page_md5, picks,
    text}: the file's path in the job folder and his words, which may be empty since the picks carry his notes."""
    rs = rounds(d)
    if not rs:
        raise StudioError("no round yet: build the page first", 409)
    try:
        n = int(body.get("round") or rs[-1]["n"])
    except (TypeError, ValueError):
        raise StudioError("round is a number", 400) from None
    r = next((r for r in rs if r["n"] == n), None)
    if not r:
        raise StudioError(f"no round {n}", 404)
    if body.get("ungraded_by_his_word"):
        r["ungraded_by_his_word"] = {"at": now_iso(), "words": str(body.get("words", ""))}
    elif "picks" in body:
        p = save_picks(d, body["picks"])
        text = str(body.get("text") or "").strip()
        r["grade"] = {"at": now_iso(), "page_md5": r["page_md5"], "picks": str(p.relative_to(d)), "text": text}
    else:
        text = str(body.get("text", "")).strip()
        if not text:
            raise StudioError("the grade text is empty: type your words first, or leave the round ungraded", 400)
        r["grade"] = {"text": text, "at": now_iso(), "page_md5": r["page_md5"]}
    write_json(d / "rounds" / str(n) / "round.json", r)
    log(f"{d.name}: round {n} {'graded' if r.get('grade') else 'marked ungraded by his word'}")
    return r


def mark_frame(settings: Settings, d: Path, job: Json, body: Json) -> Json:
    """owner_frames/<kind>_<name>_f<i>.json: the frame index, the render's md5 and his note."""
    kind: Any = body.get("kind", "full")
    name: Any = body.get("name")
    i: Any = body.get("frame")
    c = candidate(settings, d, job, kind, name)
    try:
        i = int(i)
    except (TypeError, ValueError):
        raise StudioError("frame is a number", 400) from None
    if i < 0 or (c.get("frames") and i >= int(c["frames"])):
        raise StudioError(f"frame {i} is outside 0..{int(c['frames']) - 1}", 400)
    (d / "owner_frames").mkdir(exist_ok=True)
    f = d / "owner_frames" / f"{kind}_{name}_f{i:04d}.json"
    obj = {
        "kind": kind,
        "name": name,
        "frame": i,
        "md5_mp4": c["md5_mp4"],
        "note": str(body.get("note", "")),
        "at": now_iso(),
    }
    write_json(f, obj)
    return obj


def unmark_frame(d: Path, body: Json) -> Json:
    """Removes the mark `mark_frame` wrote for {kind, name, frame} and returns it; 404 when that frame has none. The
    render is not looked up, so a mark whose render is gone can be removed too (T106)."""
    kind: Any = body.get("kind", "full")
    name: Any = body.get("name")
    if kind not in ("full", "draft") or not isinstance(name, str) or not NAME_RE.match(name):
        raise StudioError("a render is full|draft/<name>", 400)
    try:
        i = int(body.get("frame"))  # type: ignore[arg-type]  # 2026-12-26: a missing or odd value is the 400 below
    except (TypeError, ValueError):
        raise StudioError("frame is a number", 400) from None
    f = d / "owner_frames" / f"{kind}_{name}_f{i:04d}.json"
    if not f.is_file():
        raise StudioError(f"frame {i} of the {kind} render {name} carries no mark", 404)
    obj: Json = read_json(f) or {"kind": kind, "name": name, "frame": i}
    f.unlink()
    log(f"{d.name}: the mark on frame {i} of {kind} {name} removed")
    return obj
