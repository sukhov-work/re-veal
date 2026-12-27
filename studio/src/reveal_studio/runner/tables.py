"""A director job's own layer tables, made from his marks before the renderer reads them (2026-12-27).

director_render.py finds the things of a photo in a layer table. A catalogued pair has one per photo in the shared
folder; two photos he picked have none, and what he painted is in no table of either. The script
scripts/research/marks_to_layers.py turns the marks into tables in 1 to 2 s, a short child of the main venv's python.

  <job>/tables/<key>/layers, mattes, tables.json   one state of the marks; never written again
  <job>/tables/<key>.run.json                      the argv that made it, its time and what it printed
  <job>/tables/current                             a link to the newest

The key is a hash of all that goes in: the marks, both photos, the script and the tables underneath. So "the marks are
newer than the tables" is a key without a folder, no clock is compared, and the argv in an old record still names the
tables that its clip was rendered with.

Which jobs read them: every job made from two picked photos; a catalogued job only for a plan or a setting that names a
painted thing (an id above the catalogued ones). Every other plan of a catalogued job renders from the shared tables, so
a mark he paints for the next clip cannot change an earlier one.

`plan_from_marks` is the first plan by rule: the tables of the marks as they are now, then jobs/marks_plan.decide.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, md5_file, now_iso, read_json, rel, sha256_file, write_json
from reveal_studio.jobs.marks_plan import decide
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.siblings import answer_of
from reveal_studio.jobs.store import TABLES, by_path, load_job, table_photo
from reveal_studio.jobs.work import effective, free_name, plan_names
from reveal_studio.runner.argv import script_rel

SCRIPT = "marks_to_layers"
MARKS = "marks/marks.json"
LIMIT_S = 120.0
ID_KEYS = frozenset({"ids", "front_ids", "a_elements", "parallax_A_elements"})
"""The keys of a plan or a `--set` table that hold element ids (director_render.py)."""
LOCKS: dict[str, threading.Lock] = {}


@dataclass(frozen=True)
class Tables:
    """One set of tables: its folder, what the script wrote about every mark, and the argv that made it."""

    folder: Path
    doc: Json
    argv: list[str]
    made: bool

    @property
    def layers(self) -> Path:
        return self.folder / "layers"

    @property
    def mattes(self) -> Path:
        return self.folder / "mattes"

    def as_input(self, root: Path) -> Json:
        """The row a stage's record holds: the file, its sha256 and the argv that made it."""
        f = self.folder / "tables.json"
        return {"path": rel(f, root), "sha256": sha256_file(f), "made_by": self.argv}


def shared_roots(settings: Settings, job: Json) -> tuple[Path, Path]:
    """The layer and matte roots the job recorded at its import, else the server's own."""
    out = []
    for given, default in ((job.get("layers_dir"), settings.layers_dir), (job.get("mattes_dir"), settings.mattes_dir)):
        p = Path(given) if isinstance(given, str) and given else default
        out.append(p if p.is_absolute() else settings.root / p)
    return out[0], out[1]


def _photos(job: Json) -> list[Json]:
    by = {i.get("role"): i for i in job.get("inputs") or []}
    if "A" not in by or "B" not in by:
        raise StudioError("the layer tables need the job's two photos, A and B", 409)
    return [by["A"], by["B"]]


def _key(settings: Settings, d: Path, job: Json) -> str:
    marks = d / MARKS
    under: list[Any] = [None, None]
    if not by_path(job):
        layers, _ = shared_roots(settings, job)
        files = [layers / table_photo(job, side) / "layers.json" for side in ("A", "B")]
        under = [sha256_file(f) if f.is_file() else None for f in files]
    parts = {
        "pair": job["pair"],
        "photos": [i["sha256"] for i in _photos(job)],
        "marks": sha256_file(marks) if marks.is_file() else None,
        "under": under,
        "script": md5_file(getattr(settings, SCRIPT)),
    }
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()[:12]


def _argv(settings: Settings, d: Path, job: Json, out: Path) -> list[str]:
    a, b = _photos(job)
    argv = [
        str(settings.python),
        script_rel(settings, SCRIPT),
        str(job["pair"]),
        rel(out, settings.root),
        "--photo-a",
        a.get("link") or a["path"],
        "--photo-b",
        b.get("link") or b["path"],
    ]
    if (d / MARKS).is_file():
        argv += ["--marks", rel(d / MARKS, settings.root)]
    if not by_path(job):
        layers, mattes = shared_roots(settings, job)
        argv += ["--base-layers", rel(layers, settings.root), "--base-mattes", rel(mattes, settings.root)]
    return argv


def _run(settings: Settings, argv: list[str], record: Path) -> None:
    """Runs the script and keeps what it said; its FAILED: line is the refusal's sentence."""
    t0, at = time.time(), now_iso()
    env = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    code: int | None = None
    try:
        # 2026-12-27: S603: the argv is a list of the studio's own words and paths of the job
        p = subprocess.run(
            argv,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=LIMIT_S,
            cwd=str(settings.root),
            env=env,
        )
        code, said = p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        said = f"stopped after {LIMIT_S:g} s"
    write_json(
        record,
        {"argv": argv, "started": at, "wall_s": round(time.time() - t0, 2), "exit_code": code, "log": said[-4000:]},
    )
    if code == 0:
        return
    lines = [x for x in said.splitlines() if x.strip()]
    why = next((x[len("FAILED: ") :] for x in reversed(lines) if x.startswith("FAILED: ")), None)
    log(f"{SCRIPT}: exit {code}: {(lines or ['no output'])[-1]}")
    raise StudioError(f"the marks did not become layer tables: {why or (lines or ['no output'])[-1]}", 409)


def read_tables(folder: Path) -> Tables | None:
    doc = read_json(folder / "tables.json")
    if not isinstance(doc, dict):
        return None
    run = read_json(folder.with_name(folder.name + ".run.json")) or {}
    return Tables(folder, doc, list(run.get("argv") or []), False)


def ensure_tables(settings: Settings, d: Path, job: Json) -> Tables:
    """The tables of the marks as they are now: the ones on disk, else made here. One at a time per job."""
    if not Path(getattr(settings, SCRIPT)).is_file():
        raise StudioError(f"{script_rel(settings, SCRIPT)} is missing: the marks cannot become layer tables", 409)
    with LOCKS.setdefault(str(d), threading.Lock()):
        key = _key(settings, d, job)
        folder = d / TABLES / key
        found = read_tables(folder)
        made = found is None
        if found is None:
            folder.parent.mkdir(exist_ok=True)
            _run(settings, _argv(settings, d, job, folder), folder.with_name(key + ".run.json"))
            found = read_tables(folder)
            if found is None:
                raise StudioError("marks_to_layers.py ended without its tables.json", 500)
            log(f"{d.name}: layer tables {key} from {len(found.doc['marks'])} marks")
        link = folder.parent / "current"
        if not link.is_symlink() or os.readlink(link) != key:
            tmp = link.with_name(f"current.{os.getpid()}.tmp")
            tmp.unlink(missing_ok=True)
            os.symlink(key, tmp)
            os.replace(tmp, link)
        return Tables(found.folder, found.doc, found.argv, made)


def current_tables(d: Path) -> Tables | None:
    """The newest tables on disk, whatever the marks say now; None before the first."""
    link = d / TABLES / "current"
    return read_tables(link.resolve()) if link.is_symlink() else None


def fresh(settings: Settings, d: Path, job: Json) -> bool:
    """Whether the newest tables hold the marks as they are now."""
    link = d / TABLES / "current"
    return link.is_symlink() and os.readlink(link) == _key(settings, d, job)


def element_ids(o: Any) -> set[int]:
    """Every element id a concept or a `--set` table names, on either photo."""
    out: set[int] = set()
    if isinstance(o, dict):
        for k, v in o.items():
            if str(k).rsplit(".", 1)[-1] in ID_KEYS and isinstance(v, list):
                out |= {int(x) for x in v if isinstance(x, int) and not isinstance(x, bool)}
            else:
                out |= element_ids(v)
    elif isinstance(o, list):
        for v in o:
            out |= element_ids(v)
    return out


def _highest(settings: Settings, job: Json) -> int:
    """The highest element id of the job's two shared tables."""
    layers, _ = shared_roots(settings, job)
    ids = [0]
    for side in ("A", "B"):
        t = read_json(layers / table_photo(job, side) / "layers.json") or {}
        ids += [int(e["id"]) for e in t.get("elements") or [] if isinstance(e, dict) and "id" in e]
    return max(ids)


def tables_for(settings: Settings, d: Path, job: Json, concept: Json, table: Json) -> Tables | None:
    """The job's own tables when this concept with this `--set` table needs them, made first when the marks changed;
    None when it renders from the shared ones."""
    if by_path(job):
        return ensure_tables(settings, d, job)
    if not (d / MARKS).is_file():
        return None
    named = element_ids(concept) | element_ids(table)
    return ensure_tables(settings, d, job) if named and max(named) > _highest(settings, job) else None


def settled(settings: Settings, view: Json, by: str) -> None:
    """After a change of technique that made a directed job for a recipe or for his marks: 409 when the marks decide no
    plan, and the job, a minute old at most and empty, goes again (`_followups.md` row 17). A job made for the
    director's own plan stays, since Claude writes into it. `view` is what jobs/work.py `switch` answered."""
    t = view.get("technique") or {}
    if t.get("flow") != "director" or not t.get("opened") or not (t.get("recipe") or by == "marks"):
        return
    d, job = load_job(settings, t["job"])
    if effective(settings, d, job)["plan"] is not None:
        return
    try:
        if not (d / MARKS).is_file():
            raise StudioError("you have marked nothing yet: paint what becomes what on the two photos", 409)
        got = decide(ensure_tables(settings, d, job).doc, answer_of(d))
        if got["plan"] is None:
            raise StudioError(f"your marks do not decide a plan alone: {got['why']}", 409, {"undecided": True})
    except StudioError:
        shutil.rmtree(d)
        log(f"{d.name}: taken back, the marks decide no plan")
        raise


def plan_from_marks(settings: Settings, d: Path, job: Json, name: str | None = None) -> Json:
    """Saves the plan his marks decide: {name, ref, path, recipe, title, why, used, left, notes, words}. Marks that
    decide nothing are a 409 with the reason; the director's own run is the way on then."""
    if not (d / MARKS).is_file():
        raise StudioError("you have marked nothing yet: paint what becomes what on the two photos", 409)
    tables = ensure_tables(settings, d, job)
    got = decide(tables.doc, answer_of(d))
    if got["plan"] is None:
        raise StudioError(f"your marks do not decide a plan alone: {got['why']}", 409, {"undecided": True})
    named = name or free_name(got["recipe"], plan_names(d))
    saved = save_plan(settings, d, job, named, got["plan"], None, f"{got['words']} {got['why']}", "generator")
    return {
        "name": saved["name"],
        "ref": saved["ref"],
        "path": saved["path"],
        **{k: got[k] for k in ("recipe", "title", "why", "used", "left", "notes", "words")},
    }
