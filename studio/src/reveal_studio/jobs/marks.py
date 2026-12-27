"""The regions he paints on a job's photos, or on a frame of a clip (2026-12-27): `<job>/marks/`.

  marks/marks.json       {"version": 1, "next": 3, "marks": [row, ...]}, the rows in the order they were made; an id is
                         never given twice
  marks/<id>_r<n>.png    a mark's mask, one 8-bit channel, 0 or 255, at the photo's full size after EXIF; the name
                         changes with every revision, and the row's `mask` names the one of now
  marks/<id>_r<n>.json   the request that made it: `made_by.argv` reads it, so the mask can be made again from a shell
  marks/frame_*.jpg      the clip's frame a mark was painted on, copied, since the decoded frames are a cache
  marks/overlay_*.jpg    a photo with its marks drawn, for the director's request

  a row: {"id", "on", "colour", "label", "meaning", "partner", "mask", "bbox", "outline", "parts", "area_share",
          "points", "too_much", "image": {"sha256", "w", "h"},
          "made_by": {"engine", "asked", "elements", "seconds", "argv"},
          "strokes": [{"tool", "pts", "r", "not"}], "rev", "at"}

Every coordinate is a pixel of the whole photo after EXIF (of the frame itself, for a mark on a frame). A colour names
one thing: one mark per colour on a photo, and in a two-photo job the same colour on the other photo is its `partner`.
`image` names the bytes the mark was painted on; when the job's photo is another one, `load` calls the mark `stale` and
nothing computes with it. What the marks set is jobs/marks_changes.py; where a pixel lies on a canvas is marks_space.py.

A stroke becomes a region in a short child of the main venv's python (scripts/research/select_region.py). The lock on
marks/ is held while it runs, so two quick strokes on one mark are taken one after the other and neither is lost.
"""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, now_iso, read_json, rel, sha256_file, write_json
from reveal_studio.jobs.annotations import inside
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.store import prep_dir
from reveal_studio.jobs.work import locked, write_whole
from reveal_studio.registry.marks import BECOMES, COLOUR_IDS, COLOURS, ENGINES, MEANING_IDS, TOOLS

FOLDER = "marks"
FILE = "marks/marks.json"
LIMIT_S = 60.0
"""How long one child may take; the slowest region measured on 2026-12-27 took 1.2 s."""
LABEL_MAX = 200
STROKES_MAX = 200
POINTS_MAX = 20000
OVERLAY_LONG = 1600
DEVELOPS = (".heic", ".heif", ".hif", ".dng", ".arw")
"""The photos that cv2 does not read and the tools do."""
BODY = frozenset(
    {"on", "size", "colour", "label", "meaning", "tool", "strokes", "mark", "drop_last", "engine", "tolerance"},
)
EDITS = frozenset({"colour", "label", "meaning"})
FrameOf = Callable[[Json], Path]
"""The folder of a candidate's decoded frames (media/pictures.py `frames_dir`), handed in: jobs may not import media."""


# ------------------------------------------------------------------ the file


def _file(d: Path) -> Json:
    held = read_json(d / FILE)
    ok = isinstance(held, dict) and isinstance(held.get("marks"), list)
    return held if ok else {"version": 1, "next": 1, "marks": []}


def on_photo(mark: Json) -> bool:
    return bool(mark["on"]["kind"] == "photo")


def load(settings: Settings, d: Path, job: Json) -> list[Json]:
    """The job's marks, each with `stale`: painted on other bytes than the job's photo, or the clip, holds now."""
    out = []
    for m in _file(d)["marks"]:
        on = m["on"]
        if on_photo(m):
            rows = job.get("inputs") or []
            now = rows[on["index"]].get("sha256") if on["index"] < len(rows) else None
            stale = now != m["image"]["sha256"]
        else:
            try:
                stale = candidate(settings, d, job, on["kind"], on["name"])["md5_mp4"] != m["image"].get("md5_mp4")
            except StudioError:  # the clip is gone
                stale = True
        out.append({**m, "stale": stale})
    return out


def mask_file(d: Path, mid: str) -> Path:
    row = next((m for m in _file(d)["marks"] if m["id"] == mid), None)
    if row is None:
        raise StudioError(f"no mark {mid}", 404)
    return d / str(row["mask"])


def known_sizes(settings: Settings, d: Path, job: Json) -> list[list[int] | None]:
    """Each photo's [w, h] after EXIF, from what is on disk already: the job's own record, the page's picture of it, the
    registration, a mark. None where none of them knows it; nothing is decoded (media/marks.py measures the rest)."""
    prep = read_json(prep_dir(settings, job) / "prep.json")
    of_sha = {s.get("sha256"): s.get("native") for s in (prep.get("sources") or [] if isinstance(prep, dict) else [])}
    of_sha |= {m["image"]["sha256"]: [m["image"]["w"], m["image"]["h"]] for m in _file(d)["marks"] if on_photo(m)}
    out: list[list[int] | None] = []
    for i, row in enumerate(job.get("inputs") or []):
        sha = str(row.get("sha256"))
        page = read_json(d / "cache" / "photos" / f"{i}_{sha[:8]}.json")
        page = page or read_json(d / "cache" / "photos" / f"{i}_{sha[:8]}_full.json")
        size = row.get("native") or (page.get("size") if isinstance(page, dict) else None) or of_sha.get(sha)
        out.append([int(size[0]), int(size[1])] if isinstance(size, list) and len(size) == 2 else None)
    return out


# ------------------------------------------------------------------ the child


def run_child(settings: Settings, command: str, request: Json, file: Path | None = None) -> tuple[Json, list[str]]:
    """One run of select_region.py: its answer and its argv. The request goes through `file` when one is named, which
    stays, else through stdin. A refusal of the script's own is a 409 with its sentence."""
    argv = [str(settings.python), rel(settings.select_region, settings.root), command]
    if file is not None:
        write_json(file, request)
    argv.append(rel(file, settings.root) if file is not None else "-")
    text = None if file is not None else json.dumps(request)
    try:
        # 2026-12-27: S603: the argv is a list of the studio's own words and a path it made
        p = subprocess.run(  # noqa: S603
            argv, input=text, capture_output=True, text=True, timeout=LIMIT_S, cwd=str(settings.root)
        )
        answer = json.loads(p.stdout)
    except subprocess.TimeoutExpired:
        raise StudioError(f"the selection took longer than {LIMIT_S:g} s and was stopped", 504) from None
    except (OSError, ValueError) as e:
        why = str(e) if isinstance(e, OSError) else p.stderr.strip()[-400:]
        log(f"select_region {command}: {why}")
        raise StudioError("the selection did not run; the studio's log holds the reason", 500) from None
    if not answer.pop("ok", False):
        raise StudioError(str(answer.get("error")), 409)
    return answer, argv


# ------------------------------------------------------------------ the body of a stroke


def _bad(text: str, field: str) -> StudioError:
    return StudioError(text, 400, {"field": field})


def _choice(v: Any, choices: Sequence[str], what: str, field: str) -> str:
    if v not in choices:
        raise _bad(f"{what} is one of {', '.join(choices)}, not {v!r}", field)
    return str(v)


def _label(v: Any) -> str:
    if not isinstance(v, str) or len(v) > LABEL_MAX:
        raise _bad(f"a label is text, {LABEL_MAX} characters at most", "label")
    return v.strip()


def _number(v: Any) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)


def _stroke(raw: Any, tool: str) -> Json:
    if not isinstance(raw, dict):
        raise _bad("a stroke is {pts: [[x, y], ...], r, not}", "strokes")
    tool = _choice(raw.get("tool") or tool, TOOLS, "a tool", "tool")
    if tool == "whole":
        return {"tool": tool, "pts": [], "r": 0.0, "not": False}
    if not isinstance(raw.get("pts"), list):
        raise _bad("a stroke is {pts: [[x, y], ...], r, not}", "strokes")
    pts = raw["pts"]
    if not all(isinstance(p, list) and len(p) == 2 and _number(p[0]) and _number(p[1]) for p in pts):
        raise _bad("a stroke's points are [x, y], in pixels of the whole photo", "strokes")
    need = {"polygon": 3, "box": 2}.get(tool, 1)
    if len(pts) < need or (tool == "box" and len(pts) != 2):
        raise _bad({"polygon": "a polygon has three corners or more", "box": "a box is two opposite corners"}.get(
            tool, "a stroke has one point or more"), "strokes")  # fmt: skip
    r: Any = raw.get("r")
    if tool in ("brush", "click") and not (_number(r) and r > 0):
        raise _bad("a brush stroke carries its radius r, in pixels of the whole photo", "strokes")
    held = [[round(float(x), 1), round(float(y), 1)] for x, y in pts]
    return {"tool": tool, "pts": held, "r": round(float(r or 0), 1), "not": raw.get("not") is True}


def _strokes(body: Json, before: list[Json]) -> list[Json]:
    """The mark's strokes with the new ones at the end. None new is right only for a mark that has some: the region is
    then made again, by another engine. `drop_last` takes the last stroke back and nothing else."""
    raw = body.get("strokes")
    if body.get("drop_last") is not None:
        if body["drop_last"] is not True or raw:
            raise _bad("drop_last is true and comes without strokes", "drop_last")
        if len(before) < 2:
            raise _bad("a mark's only stroke goes with the mark: remove the mark", "drop_last")
        return before[:-1]
    if body.get("tool") == "whole" and not raw:
        raw = [{}]  # one press: the tool says it all
    if raw is not None and not isinstance(raw, list):
        raise _bad("strokes is a list", "strokes")
    out = [*before, *(_stroke(s, str(body.get("tool") or "brush")) for s in raw or [])]
    if not out:
        raise _bad("a mark needs one stroke or more", "strokes")
    if len(out) > STROKES_MAX or sum(len(s["pts"]) for s in out) > POINTS_MAX:
        raise _bad(f"a mark holds {STROKES_MAX} strokes and {POINTS_MAX} points at most", "strokes")
    return out


def _on(body: Json, job: Json) -> Json:
    """What the mark is painted on, in one form: a photo by its index or its role, or a frame of a render."""
    on = body.get("on")
    if not isinstance(on, dict):
        raise _bad('`on` says what is painted on: {"kind": "photo", "index": 0}, or a frame of a clip', "on")
    kind = _choice(on.get("kind", "photo"), ("photo", "full", "draft"), "the kind", "on")
    if kind != "photo":
        frame = on.get("frame")
        if type(frame) is not int or frame < 0:
            raise _bad("a frame is a number, 0 or more", "on")
        return {"kind": kind, "name": str(on.get("name") or ""), "frame": frame}
    rows = job.get("inputs") or []
    i = on.get("index")
    if i is None and on.get("role") is not None:
        i = next((k for k, r in enumerate(rows) if r.get("role") == on["role"]), None)
    if type(i) is not int or not 0 <= i < len(rows):
        raise _bad(f"this job has no such photo; it holds {len(rows)}, counted from 0", "on")
    return {"kind": "photo", "index": i, "role": rows[i].get("role"), "name": rows[i].get("name")}


def place(on: Json) -> tuple[Any, ...]:
    """What tells one painted picture from another."""
    return ("photo", on["index"]) if on["kind"] == "photo" else (on["kind"], on["name"], on["frame"])


# ------------------------------------------------------------------ the picture under the strokes


def _picture(settings: Settings, d: Path, job: Json, on: Json, frame_of: FrameOf) -> tuple[Path, Json]:
    """The file the child reads, and what names its bytes. A photo that changed since the job was made is refused."""
    if on["kind"] != "photo":
        c = candidate(settings, d, job, on["kind"], on["name"])
        p = frame_of(c) / f"f{on['frame']:04d}.jpg"
        if not p.is_file():
            raise StudioError(f"the {on['kind']} render {on['name']} has no frame {on['frame']}", 404)
        kept = _frame_file(d, on)
        shutil.copy2(p, kept)
        return kept, {"sha256": sha256_file(kept), "md5_mp4": c["md5_mp4"]}
    row = job["inputs"][on["index"]]
    p = (settings.root / row["link"]) if row.get("link") else Path(row["path"])
    if not p.is_file():
        raise StudioError(f"{row.get('name')} is not where the job found it", 409)
    sha = sha256_file(p)
    if sha != row.get("sha256"):
        raise StudioError(f"{row.get('name')} changed since this job was made: start a new job to mark it", 409)
    made = developed(settings, d, job, on["index"])
    return (made["file"] if made else p), {"sha256": sha}


def developed(settings: Settings, d: Path, job: Json, i: int) -> Json | None:
    """A HEIC or RAW photo as a JPEG of all its pixels, made once under cache/photos/: {file, size}; None for a photo
    cv2 reads itself. The tools' own readers develop it (select_region.py `develop`), so a pixel of the JPEG is the same
    pixel of the photo and a mark needs no other coordinates. A size that differs from the one the job recorded for the
    photo is refused, since every mark would then lie beside its thing."""
    row = job["inputs"][i]
    if Path(str(row.get("name", ""))).suffix.lower() not in DEVELOPS:
        return None
    dest = d / "cache" / "photos" / f"{i}_{str(row['sha256'])[:8]}_full.jpg"
    known = read_json(dest.with_suffix(".json"))
    if not (isinstance(known, dict) and dest.is_file()):
        dest.parent.mkdir(parents=True, exist_ok=True)
        with locked(dest.parent):  # two tabs that open the marks at once develop it once
            known = read_json(dest.with_suffix(".json"))
            if not (isinstance(known, dict) and dest.is_file()):
                photo = str(row.get("link") or row["path"])
                known = run_child(settings, "develop", {"photo": photo, "out": rel(dest, settings.root)})[0]
                write_json(dest.with_suffix(".json"), known)
    native = row.get("native")
    if isinstance(native, list) and [int(v) for v in native] != known["size"]:
        have, want = (f"{w}×{h}" for w, h in (known["size"], native))
        raise StudioError(f"{row.get('name')} develops to {have} px here, and the job holds it as {want} px", 409)
    return {"file": dest, "size": known["size"]}


def _frame_file(d: Path, on: Json) -> Path:
    return d / FOLDER / f"frame_{on['kind']}_{on['name']}_f{on['frame']:04d}.jpg"


def _table(settings: Settings, job: Json, on: Json) -> str | None:
    """The layer table of a catalogued photo, by its own name and its own bytes: a table lies under a fixture's name,
    and another photo may carry the same one. Always the catalogue's folder, never one that holds painted layers."""
    if on["kind"] != "photo":
        return None
    row = job["inputs"][on["index"]]
    stem = Path(str(row.get("name"))).stem
    folder = settings.layers_dir / stem
    if not (folder / "layers.npz").is_file():
        return None
    fixture = settings.fixtures / str(row.get("name"))
    same = fixture.is_file() and sha256_file(fixture) == row.get("sha256")
    return rel(folder, settings.root) if same else None


# ------------------------------------------------------------------ a stroke, an edit, a removal


def _link(rows: list[Json], job: Json) -> None:
    """Writes each row's `partner`: in a job of two photos, the mark of the same colour on the other one. A loop's
    colour may stand on many stills, so it is matched per step when the changes are built."""
    two = [r.get("role") for r in job.get("inputs") or []] == ["A", "B"]
    for m in rows:
        other = [x for x in rows if x is not m and x["colour"] == m["colour"] and place(x["on"]) != place(m["on"])]
        mine = [x["id"] for x in other if on_photo(x)] if two and on_photo(m) else []
        m["partner"] = mine[0] if mine else None


def _free_colour(rows: list[Json], colour: str, on: Json, mid: str | None) -> None:
    held = next((m for m in rows if m["colour"] == colour and place(m["on"]) == place(on) and m["id"] != mid), None)
    if held is not None:
        raise StudioError(
            f"{colour} is the mark {held['id']} on this picture already: add the stroke to it, or take another colour",
            409,
            {"field": "colour", "mark": held["id"]},
        )


def _words(body: Json, old: Json | None, rows: list[Json], on: Json, colour: str) -> tuple[str, str]:
    """The label and the meaning: the body's, else the mark's own, else those of the same colour on another photo."""
    like = old or next((m for m in rows if m["colour"] == colour and on_photo(m) and on["kind"] == "photo"), None) or {}
    label = _label(body["label"]) if body.get("label") is not None else str(like.get("label") or "")
    given = body.get("meaning")
    meaning = _choice(given, MEANING_IDS, "a meaning", "meaning") if given else str(like.get("meaning") or BECOMES)
    return label, meaning


def _known_keys(body: Json, keys: frozenset[str]) -> None:
    odd = sorted(set(body) - keys)
    if odd:
        raise _bad(f"no key {odd[0]!r}; the keys are {', '.join(sorted(keys))}", odd[0])


def _engine(body: Json, old: Json | None) -> str:
    """The engine asked for now. A new stroke on a mark goes on with the engine he asked for last; `auto` chooses again,
    since a "not this" stroke may rule the first choice out."""
    given = body.get("engine")
    if given:
        return _choice(given, ENGINES, "the engine", "engine")
    return str(old["made_by"]["asked"]) if old else "auto"


def _in_photo(strokes: list[Json], size: Any, known: list[int] | None) -> None:
    """Refuses points of the reduced picture on the screen: they would sit in the photo's corner and still look right.
    The page sends the size it counted in as `size`; without it, only a point well outside the photo shows it."""
    if size is not None and known and size != known:
        raise _bad(f"the points are counted in {size}, and the photo is {known[0]}×{known[1]} px", "size")
    if known:
        w, h = known
        over = [
            p for s in strokes for p in s["pts"] if not (-0.1 * w <= p[0] <= 1.1 * w and -0.1 * h <= p[1] <= 1.1 * h)
        ]
        if over:
            raise _bad(f"the point {over[0]} lies outside the photo ({w}×{h} px)", "strokes")


def save_mark(settings: Settings, d: Path, job: Json, body: Json, frame_of: FrameOf) -> Json:
    """POST marks: runs the selection for the strokes, stores the mark and returns its row. `mark` names one to go on
    with: its strokes and the new ones are taken together, so a second stroke adds and a "not this" stroke cuts;
    `drop_last` takes its last stroke back, and the mark keeps its id and its place in the list. A selection that fails
    leaves the mark, its mask and its strokes as they were."""
    _known_keys(body, BODY)
    folder = d / FOLDER
    folder.mkdir(exist_ok=True)
    with locked(folder):
        held = _file(d)
        rows: list[Json] = held["marks"]
        old = _old(rows, body.get("mark"))
        on = old["on"] if old and body.get("on") is None else _on(body, job)
        if old and place(on) != place(old["on"]):
            raise _bad(f"{old['id']} is on another picture: a mark stays on its own", "on")
        colour = _choice(body.get("colour") or (old or {}).get("colour"), COLOUR_IDS, "a colour", "colour")
        _free_colour(rows, colour, on, old["id"] if old else None)
        label, meaning = _words(body, old, rows, on, colour)
        strokes = _strokes(body, old["strokes"] if old else [])
        sizes = known_sizes(settings, d, job)
        _in_photo(strokes, body.get("size"), sizes[on["index"]] if on["kind"] == "photo" else None)
        picture, image = _picture(settings, d, job, on, frame_of)
        mid, rev = (old["id"], old["rev"] + 1) if old else (f"m{held['next']}", 1)
        stem, asked = f"{mid}_r{rev}", _engine(body, old)
        request = {
            "photo": rel_link(picture, settings.root),
            "out": rel(folder / f"{stem}.png", settings.root),
            "engine": asked,
            "tolerance": _tolerance(body),
            "strokes": strokes,
            "others": _rivals([m for m in rows if m["id"] != mid and place(m["on"]) == place(on)], strokes),
            "table": _table(settings, job, on),
        }
        try:
            answer, argv = run_child(settings, "select", request, folder / f"{stem}.json")
            if body.get("size") is not None and body["size"] != answer["size"]:
                raise _bad(f"the points are counted in {body['size']}, and the photo is {answer['size']}", "size")
        except StudioError:
            for p in (folder / f"{stem}.json", folder / f"{stem}.png"):
                p.unlink(missing_ok=True)
            raise
        w, h = answer.pop("size")
        row: Json = {
            "id": mid,
            "on": on,
            "colour": colour,
            "label": label,
            "meaning": meaning,
            "partner": None,
            "mask": f"{FOLDER}/{stem}.png",
            **{k: answer[k] for k in ("bbox", "outline", "parts", "area_share", "points")},
            "image": {**image, "w": w, "h": h},
            "too_much": _too_much(strokes, answer),
            "made_by": {
                "engine": answer["engine"],
                "asked": asked,
                "elements": answer["elements"],
                "seconds": round(sum(answer["timing"].values()), 3),
                "argv": argv,
            },
            "strokes": strokes,
            "rev": rev,
            "at": now_iso(),
        }
        rows = [row if m["id"] == mid else m for m in rows] if old else [*rows, row]
        _link(rows, job)
        write_whole(d / FILE, {**held, "next": held["next"] + (0 if old else 1), "marks": rows})
        if old:
            _drop_files(d, old)
    took = row["made_by"]["seconds"]
    log(f"{d.name}: mark {mid} ({colour}, {meaning}) by {answer['engine']} in {took} s, {row['area_share']:.2%}")
    return row


TOO_MUCH = 10
"""A region of more than this many times its stroke is held for his word (the critique of 2026-12-27, finding 15: a
stroke on a galaxy's core took 96 % of the photo)."""


def _too_much(strokes: list[Json], answer: Json) -> bool:
    """Whether the region is far larger than what he painted. Only a brush says how large the thing is: a click has no
    size, and a drawn shape is taken as drawn."""
    brushed = any(s["tool"] == "brush" and not s["not"] for s in strokes)
    painted = float(answer.get("stroke_share") or 0)
    return bool(brushed and painted and answer["area_share"] > TOO_MUCH * painted)


def _old(rows: list[Json], mid: Any) -> Json | None:
    if mid is None:
        return None
    row = next((m for m in rows if m["id"] == mid), None)
    if row is None:
        raise StudioError(f"no mark {mid}", 404)
    return row


def _rivals(others: list[Json], strokes: list[Json]) -> list[Json]:
    """The strokes of the other colours, which are surely not this one. A drawn shape round the new strokes is no rival:
    the thing lies in it (a window in a marked wall, a man in a photo marked whole)."""
    mine = [p for s in strokes if not s["not"] for p in s["pts"]]

    def round_mine(s: Json) -> bool:
        pts = s["pts"]
        if s["tool"] == "box":
            (x0, y0), (x1, y1) = pts
            pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
        return s["tool"] == "whole" or (s["tool"] in ("polygon", "box") and any(inside(x, y, pts) for x, y in mine))

    return [s for m in others for s in m["strokes"] if not s["not"] and not round_mine(s)]


def _tolerance(body: Json) -> float:
    v: Any = body.get("tolerance", 12)
    if not _number(v) or not 0 < v <= 100:
        raise _bad("the tolerance is a number above 0, 100 at most", "tolerance")
    return float(v)


def rel_link(p: Path, root: Path) -> str:
    """A path under the root as the repo names it, a link left as a link: its target may lie outside."""
    return str(p.relative_to(root)) if p.is_relative_to(root) else str(p)


def _drop_files(d: Path, row: Json) -> None:
    for name in (str(row["mask"]), str(row["mask"])[: -len(".png")] + ".json"):
        (d / name).unlink(missing_ok=True)


def edit_mark(d: Path, job: Json, mid: str, body: Json) -> Json:
    """POST marks/<mid>: the label, the meaning, the colour; the region stays."""
    _known_keys(body, EDITS)
    with locked(_folder(d, mid)):
        held = _file(d)
        row = _old(held["marks"], mid) or {}
        if body.get("colour") is not None:
            colour = _choice(body["colour"], COLOUR_IDS, "a colour", "colour")
            _free_colour(held["marks"], colour, row["on"], mid)
            row["colour"] = colour
        if body.get("label") is not None:
            row["label"] = _label(body["label"])
        if body.get("meaning") is not None:
            row["meaning"] = _choice(body["meaning"], MEANING_IDS, "a meaning", "meaning")
        _link(held["marks"], job)
        write_whole(d / FILE, held)
    return row


def remove_mark(d: Path, job: Json, mid: str) -> None:
    with locked(_folder(d, mid)):
        held = _file(d)
        row = _old(held["marks"], mid) or {}
        held["marks"] = [m for m in held["marks"] if m["id"] != mid]
        _link(held["marks"], job)
        write_whole(d / FILE, held)
        _drop_files(d, row)
    log(f"{d.name}: mark {mid} removed")


def _folder(d: Path, mid: str) -> Path:
    """marks/, once the job has that mark: a job without marks gets no folder from a wrong id."""
    mask_file(d, mid)
    return d / FOLDER


# ------------------------------------------------------------------ what the director's request carries


def marks_for_request(settings: Settings, d: Path, job: Json) -> Json:
    """{"marks": [every row that is not stale, without its strokes], "overlays": [...]}: per painted photo or frame one
    JPEG with each mark's outline and number in its colour and a legend line, under marks/. An overlay's name follows
    its content, so an older request keeps the picture it was written with. Both lists are empty, and nothing is
    written, for a job without marks."""
    rows = [m for m in load(settings, d, job) if not m["stale"]]
    drop = ("strokes", "stale", "outline", "parts", "rev", "made_by")
    out: Json = {"marks": [{k: v for k, v in m.items() if k not in drop} for m in rows], "overlays": []}
    for i, m in enumerate(rows, 1):
        out["marks"][i - 1]["n"] = i
        out["marks"][i - 1]["engine"] = m["made_by"]["engine"]
    numbers = {m["id"]: i for i, m in enumerate(rows, 1)}
    for at in dict.fromkeys(place(m["on"]) for m in rows):
        out["overlays"].append(_overlay(settings, d, job, [m for m in rows if place(m["on"]) == at], numbers))
    return out


def _overlay(settings: Settings, d: Path, job: Json, marks: list[Json], numbers: dict[str, int]) -> Json:
    on = marks[0]["on"]
    rgb = {c["id"]: [int(c["hex"][i : i + 2], 16) for i in (1, 3, 5)] for c in COLOURS}
    drawn, legend = [], []
    for m in marks:
        n = numbers[m["id"]]
        text = f"{n}  {m['colour']}: {m['label'] or 'no label'} ({m['meaning']})"
        legend.append({"n": n, "mark": m["id"], "colour": m["colour"], "label": m["label"], "meaning": m["meaning"]})
        at = m["points"]["centroid"]
        drawn.append(
            {"n": n, "rgb": rgb[m["colour"]], "at": at, "text": text, **{k: m[k] for k in ("outline", "parts")}}
        )
    seed = hashlib.sha256(json.dumps([marks[0]["image"], drawn]).encode()).hexdigest()[:8]
    where = f"photo{on['index']}" if on_photo(marks[0]) else f"{on['kind']}_{on['name']}_f{on['frame']:04d}"
    out = d / FOLDER / f"overlay_{where}_{seed}.jpg"
    if on_photo(marks[0]):
        row = job["inputs"][on["index"]]
        made = developed(settings, d, job, on["index"])
        photo = rel(made["file"], settings.root) if made else row.get("link") or row["path"]
    else:
        photo = rel(_frame_file(d, on), settings.root)
    request = {"photo": photo, "out": rel(out, settings.root), "long": OVERLAY_LONG, "marks": drawn}
    answer = run_child(settings, "overlay", request)[0]
    return {
        "on": on,
        "file": str(out.relative_to(d)),
        "path": rel(out, settings.root),
        "size": answer["size"],
        "scale": answer["scale"],
        "legend": legend,
    }
