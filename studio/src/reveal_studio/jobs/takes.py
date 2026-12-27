"""Which clips of a job are takes and which are only looks, which he kept, and the clearing of old previews (the main
thread's ruling 9 of 2026-12-27).

- A *preview* is the draft that a changed setting renders by itself (`preview` in its record, server/routes_preview.py).
  It leaves the list of clips when a newer one comes, and the five newest of a job stay on disk.
- He *keeps* a clip with one press (jobs/grades.py `keep_clip`) or by "acceptable" in a grade: a picks file names it,
  and the newest file that names it decides. A preview he kept is a take: it stays in the list and on disk.

A clip is named by its kind and its folder's name, as everywhere (jobs/candidates.py).
"""

from __future__ import annotations

import shutil
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.fs import Json, inside, log, read_json
from reveal_studio.jobs.records import records

KEEP_PREVIEWS = 5
"""How many previews of a job stay on disk, the newest ones."""
PREFIX = "preview_"
"""Before the name of every preview, so none takes the name that a real draft would get."""
Clip = tuple[str, str]


def picked(d: Path) -> list[Clip]:
    """The clips he kept, the one he kept last at the end."""
    out: list[Clip] = []
    files = [f for f in (d / "picks").glob("*.json") if f.is_file()]
    for f in sorted(files, key=lambda p: (p.stat().st_mtime_ns, p.name)):
        doc = read_json(f)
        doc = doc if isinstance(doc, dict) else {}
        best = {str(v) for v in (doc.get("best") or {}).values()}
        best |= {f"{k}_{v}" for k, v in (doc.get("best") or {}).items()}  # a director's stem and its tag
        rows = [(n, c) for n, c in (doc.get("clips") or {}).items() if isinstance(c, dict)]
        for name, c in sorted(rows, key=lambda r: r[0] in best):  # the best of a file counts as kept last
            clip = ("draft" if c.get("draft") else "full", str(name))
            out = [x for x in out if x != clip] + ([clip] if c.get("acceptable") is True else [])
    return out


def clip_of(rec: Json) -> Clip:
    """The clip a render's record made."""
    kind = "draft" if (rec.get("knobs") or {}).get("draft") else "full"
    return kind, Path(str(rec.get("out_final"))).name


def previews(d: Path) -> list[Json]:
    """The records of the job's finished previews that he did not keep, oldest first."""
    mine = [r for r in records(d) if r.get("preview") and r["state"] == "done"]
    kept = set(picked(d)) if mine else set()
    return [r for r in mine if clip_of(r) not in kept]


def looks(settings: Settings, d: Path, recs: list[Json] | None = None) -> list[Clip]:
    """The clips on disk that are no takes: previews and renders of some steps alone, but for the ones he kept. `recs`
    are the job's records when the caller has read them."""
    rows = records(d) if recs is None else recs
    made = [r for r in rows if r["state"] == "done" and (r.get("part") or r.get("preview"))]
    kept = set(picked(d)) if made else set()
    there = [clip_of(r) for r in made if (settings.root / r["out_final"]).is_dir()]
    return [c for c in dict.fromkeys(there) if c not in kept]


def clear_previews(settings: Settings, d: Path) -> list[str]:
    """Takes the folders of all but the newest previews off the disk, with what the page cached of them, and returns
    their names. A record stays, so its command can make the clip again. The clip he went on from stays too."""
    base = ((read_json(d / "work.json") or {}).get("base") or {}).get("records") or {}
    gone = []
    for r in previews(d)[:-KEEP_PREVIEWS]:
        out = settings.root / r["out_final"]
        if r["id"] in base.values() or not out.is_dir() or not inside(out, settings.runs):
            continue
        shutil.rmtree(out)
        cached = [("frames", f"draft_{out.name}_*"), ("thumbs", f"render_draft_{out.name}_*")]
        for p in [p for folder, name in cached for p in (d / "cache" / folder).glob(name)]:
            shutil.rmtree(p) if p.is_dir() else p.unlink(missing_ok=True)
        gone.append(out.name)
    if gone:
        log(f"{d.name}: {len(gone)} old preview(s) cleared: {', '.join(gone)}")
    return gone


def same_picture(d: Path, rec: Json) -> bool | None:
    """Whether a preview is byte for byte the clip made before it at its size, of the same steps; None when there is no
    such clip. `rec` holds its outputs' md5s."""

    def mp4(r: Json) -> str | None:
        return next((o["md5"] for o in r.get("outputs") or [] if str(o["path"]).endswith(".mp4")), None)

    def what(r: Json) -> tuple[object, object]:
        return (r.get("knobs") or {}).get("draft"), (r.get("part") or {}).get("steps")

    before = [
        r
        for r in records(d)
        if r["stage"] == rec["stage"] and r["state"] == "done" and r["id"] != rec["id"]
        if r["started"] <= rec["started"] and what(r) == what(rec) and mp4(r)
    ]
    return mp4(before[-1]) == mp4(rec) if before and mp4(rec) else None
