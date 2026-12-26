"""The align flow's argv: one function per script stage.

  align           reveal.py align A B --out <job>/align/<mode>.part --mode <mode> --emit [--subject ...] [--dx=N ...]
  render          reveal.py align A B --out <job>/<pair>/<name>.part --video --mode ... --style ... --aspect ...
                  --seconds ... --frame ... [--subject ...] [--dx=N ...]
  import_fixture  scripts/research/fixture_import.py --before A --after B --name <name> --out <job>/fixture_import.part
  finish          scripts/research/wall_pairs.py render-after --out <job>/<pair>/finish_<name>.part
                  --fit <job>/align/surface --before A --after B --wall <polygon> [--keep X,Y,W,H ...]
                  [--win45 X,Y,W,H] --field <width> --progress
  measure         scripts/research/wall_pairs.py verify-after --out <export>/measures/<stamp>.part
                  --fit <job>/align/surface --before A --after B --wall <polygon> --strip <px>

A and B are the job's links under raw/<pair>/, which keep the extension reveal.py picks its reader by.

An export repeats the alignment he reviewed: its fine-tune values and its subject polygon are those of the last
finished `align` run of the same mode, read from that run's record, and not what the page or annotations.json holds
now. Without such a run an export starts from the automatic fit and the polygon drawn on the job.

The surface mode waits for a completed export or a measure that reads its fit, since its end replaces the folder.

A completed export reads the surface mode's fit from its files, so it is refused without them, while that mode runs, and
when the fit carries fine-tune values: wall_pairs.py takes none, and the export would differ from what he reviewed. Its
polygon is that run's, its keep boxes the ones on the job now. A measure reads one completed export's stills and is
refused once the surface fit is another than the one that export was made with. verify-after has no use for --field, so
the argv leaves it out; it reads the stills from its own --out folder, where the Runner links them (the stage's
`links`).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, rel, sha256_file
from reveal_studio.jobs.annotations import load, polygon_arg, subject
from reveal_studio.jobs.candidates import candidate
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import job_root
from reveal_studio.registry.align import (
    FINISH_PREFIX,
    FIT_FILES,
    FIXTURE_NAME_RE,
    MATCH_NAMES,
    MEASURED_FILES,
    MODES,
    RESERVED_NAMES,
    TUNE_KEYS,
)
from reveal_studio.registry.schema import NAME_RE
from reveal_studio.runner.argv import Argv, ScriptFlags, flags_of, script_rel


def photos(job: Json) -> tuple[Json, Json]:
    """The job's inputs A (BEFORE) and B (AFTER); 409 when either is missing (a job made by hand)."""
    by = {i.get("role"): i for i in job.get("inputs") or []}
    if "A" not in by or "B" not in by:
        raise StudioError("an align job needs its two photos, BEFORE and AFTER", 409)
    return by["A"], by["B"]


def _inputs(a: Json, b: Json) -> list[Json]:
    return [{"path": a["path"], "sha256": a["sha256"]}, {"path": b["path"], "sha256": b["sha256"]}]


def _mode(knobs: Json) -> str:
    """The mode, checked here because it names a folder."""
    mode = str(knobs.get("mode") or MODES[0])
    if mode not in MODES:
        raise StudioError(f"the mode is one of {MODES}, not {mode!r}", 400)
    return mode


def tune_flags(knobs: Json) -> list[str]:
    """The fine-tune knobs that are set, one `--key=value` each. The equals sign because argparse reads a value like
    -1e-05 after a space as an option."""
    return [f"--{k}={knobs[k]}" for k in TUNE_KEYS if knobs.get(k) is not None]


def reviewed(settings: Settings, d: Path, mode: str) -> Json | None:
    """The record that wrote align/<mode>/ as it stands: the mode's last finished run."""
    folder = rel(d / "align" / mode, settings.root)
    return next(
        (
            r
            for r in reversed(records(d))
            if r["stage"] == "align" and r["state"] == "done" and r.get("out_final") == folder
        ),
        None,
    )


def subject_of(rec: Json | None, flag: str = "--subject") -> str | None:
    """The polygon a run was started with, from its own argv (a completed export's is its `--wall`)."""
    argv: list[Any] = (rec or {}).get("argv") or []
    return str(argv[argv.index(flag) + 1]) if flag in argv else None


def _drawn_subject(d: Path, job: Json) -> str:
    """The polygon drawn on the job's BEFORE; refused before the script starts when there is none."""
    a = subject(d, job)
    if a is not None:
        return polygon_arg(a["pts"])
    if any(x.get("role") == "subject" for x in load(d, job)):
        raise StudioError(
            "the subject's outline was drawn on another photo: draw it again on this job's BEFORE photo", 409
        )
    raise StudioError(
        "the surface mode fits the subject inside an outline, and none is drawn: draw the subject's outline on the "
        "BEFORE photo first",
        409,
    )


def _live(d: Path, *stages: str) -> list[Json]:
    return [r for r in records(d) if r["stage"] in stages and r["state"] in ("running", "cancelling")]


def _fit_is_free(d: Path) -> None:
    """Refuses a surface alignment while a script reads the fit it would replace (review N6)."""
    busy = _live(d, "finish", "measure")
    if busy:
        raise StudioError(f"{busy[0]['id']} reads the surface fit: wait until it is done", 409)


def argv_align(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    a, b = photos(job)
    mode = _mode(knobs)
    if mode == "surface":
        _fit_is_free(d)
    out_final = job_root(settings, job) / "align" / mode
    out_part = out_final.with_name(mode + ".part")
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "align",
        a.get("link") or a["path"],
        b.get("link") or b["path"],
        "--out",
        rel(out_part, settings.root),
        "--mode",
        mode,
        "--emit",
        *(["--subject", _drawn_subject(d, job)] if mode == "surface" else []),
        *tune_flags(knobs),
    ]
    return argv, out_final, out_part, _inputs(a, b)


def render_name(knobs: Json) -> str:
    """The knob `name`, else <match>_<style>_<aspect> with the aspect's colon as x (strict_wipe_9x16)."""
    name = str(knobs.get("name") or "").strip()
    match = MATCH_NAMES.get(str(knobs.get("mode")), knobs.get("mode"))
    return name or f"{match}_{knobs.get('style')}_{knobs.get('aspect')}".replace(":", "x")


def _exports_dir(settings: Settings, job: Json) -> Path:
    """<job>/<pair>/, where both kinds of export go."""
    seq = str(job["seq"])
    if seq in RESERVED_NAMES:
        raise StudioError(
            f"the pair's name {seq!r} is a folder of the job itself, so its exports would sit inside another stage's "
            "folder: make the job again under another name",
            409,
        )
    return job_root(settings, job) / seq


def argv_render(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    a, b = photos(job)
    base = _exports_dir(settings, job)
    mode = _mode(knobs)
    name = render_name(knobs)
    if not NAME_RE.match(name):
        raise StudioError("an export's name is letters, digits, dash and underscore (60 at most)", 400)
    rec = reviewed(settings, d, mode)
    outline = (subject_of(rec) or _drawn_subject(d, job)) if mode == "surface" else None
    out_final = base / name
    out_part = out_final.with_name(name + ".part")
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "align",
        a.get("link") or a["path"],
        b.get("link") or b["path"],
        "--out",
        rel(out_part, settings.root),
        "--video",
        *flags_of(stage, knobs),
        *(["--subject", outline] if outline else []),
        *tune_flags((rec or {}).get("knobs") or {}),
    ]
    return argv, out_final, out_part, _inputs(a, b)


def argv_import_fixture(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    a, b = photos(job)
    if job.get("fixture"):
        raise StudioError(f"this pair is the fixture {job['fixture']}: its photos are in fixtures/ already", 409)
    name = str(knobs.get("name") or "").strip()
    if not name:
        raise StudioError("name the pair as <group>_<n>, for example match_6", 400)
    if not FIXTURE_NAME_RE.match(name):
        raise StudioError(
            f"the name {name!r} is not <group>_<n>: lowercase letters and digits, one underscore, a number, as match_6",
            400,
        )
    copied = read_json(job_root(settings, job) / "fixture_import" / "import.json")
    if isinstance(copied, dict):  # a second copy would replace this record of the first one (review F8)
        raise StudioError(f"this pair is in fixtures/ already, as {copied.get('name')}", 409)
    out_final = job_root(settings, job) / "fixture_import"
    out_part = out_final.with_name("fixture_import.part")
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "--before",
        a.get("link") or a["path"],
        "--after",
        b.get("link") or b["path"],
        "--name",
        name,
        "--out",
        rel(out_part, settings.root),
    ]
    return argv, out_final, out_part, _inputs(a, b)


def surface_fit(settings: Settings, d: Path, job: Json) -> Path:
    """align/surface/, once it holds a finished fit that wall_pairs.py can read (decision 45)."""
    folder = job_root(settings, job) / "align" / "surface"
    if any((r.get("knobs") or {}).get("mode") == "surface" for r in _live(d, "align")):
        raise StudioError("the surface alignment is running, and this step reads its fit: wait until it is done", 409)
    if not all((folder / n).is_file() for n in FIT_FILES):
        raise StudioError(
            "a completed export and its measure read the fit of a surface alignment, and this job has none: run the "
            "stage `align` in the mode surface first",
            409,
        )
    return folder


def _whole_box(pts: list[Any]) -> str:
    """A keep box as the script takes it, X,Y,W,H in whole px: its two corners in any order, rounded outward."""
    (x1, y1), (x2, y2) = pts
    x, y = math.floor(min(x1, x2)), math.floor(min(y1, y2))
    return f"{x},{y},{math.ceil(max(x1, x2)) - x},{math.ceil(max(y1, y2)) - y}"


def _window(text: str, fit: Path) -> str:
    """The knob win45, checked before the script starts: argparse answers a bad one without a FAILED: line, a window
    outside the photo is cut short without a word, and one of another shape comes out stretched. The 2 px are the
    script's own rounding to an even width."""
    try:
        v = [int(q) for q in text.split(",")]
    except ValueError:
        v = []
    if len(v) != 4 or min(v) < 0 or 0 in v[2:]:
        raise StudioError(f"win45 is X,Y,W,H in whole px of the AFTER photo, not {text!r}", 400)
    x, y, w, h = v
    size = (read_json(fit / "geometry.json") or {}).get("size_b")
    if size and (x + w > size[0] or y + h > size[1]):
        raise StudioError(f"win45 {text} leaves the AFTER photo, which is {size[0]}×{size[1]} px", 400)
    if abs(w - 0.8 * h) > 2:
        raise StudioError(f"win45 is {w}×{h} px, not 4:5: at that height it is {round(0.8 * h)} px wide", 400)
    return ",".join(str(q) for q in v)


def finish_name(knobs: Json) -> str:
    """finish_<name>, or finish_field<width> for an empty name (200 gives finish_field200, 0.5 finish_field0p5)."""
    name = str(knobs.get("name") or "").strip() or f"field{knobs['field']:g}".replace(".", "p")
    return FINISH_PREFIX + name


def argv_finish(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    a, b = photos(job)
    base = _exports_dir(settings, job)
    fit = surface_fit(settings, d, job)
    rec = reviewed(settings, d, "surface")
    tuned = {k: v for k, v in _tune_of(rec).items() if k != "exposure" and v != (1.0 if k == "scale" else 0.0)}
    if tuned:
        raise StudioError(
            f"the surface alignment carries {', '.join(f'{k} {v:g}' for k, v in tuned.items())} set by hand, and the "
            "completed export reads the automatic fit alone: run the surface alignment again without them",
            409,
        )
    if not math.isfinite(knobs["field"]) or knobs["field"] < 0:
        raise StudioError("field is a width in px, or 0 for the homography alone", 400)
    name = finish_name(knobs)
    if not NAME_RE.match(name):
        raise StudioError("a completed export's name is letters, digits, dash and underscore (53 at most)", 400)
    window = str(knobs.get("win45") or "").strip()
    boxes = [_whole_box(s["pts"]) for s in load(d, job) if s.get("role") == "keep" and not s["stale"]]
    out_final = base / name
    out_part = out_final.with_name(name + ".part")
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "render-after",
        "--out",
        rel(out_part, settings.root),
        "--fit",
        rel(fit, settings.root),
        "--before",
        a.get("link") or a["path"],
        "--after",
        b.get("link") or b["path"],
        "--wall",
        subject_of(rec) or _drawn_subject(d, job),
        *(x for box in boxes for x in ("--keep", box)),
        *(["--win45", _window(window, fit)] if window else []),
        "--field",
        str(knobs["field"]),
        "--progress",
    ]
    return argv, out_final, out_part, _inputs(a, b) + _hashed(settings, fit, FIT_FILES)


def _tune_of(rec: Json | None) -> Json:
    """The fine-tune values a run was given."""
    knobs = (rec or {}).get("knobs") or {}
    return {k: knobs[k] for k in TUNE_KEYS if knobs.get(k) is not None}


def _hashed(settings: Settings, folder: Path, names: tuple[str, ...]) -> list[Json]:
    return [{"path": rel(folder / n, settings.root), "sha256": sha256_file(folder / n)} for n in names]


def fit_changed(settings: Settings, job: Json, rec: Json | None) -> bool:
    """Whether align/surface/ holds another fit than the one a completed export (its record) read; False when either
    is unknown (an export written from the shell). A rerun with the same outline gives the same bytes."""
    now = job_root(settings, job) / "align" / "surface" / FIT_FILES[0]
    inputs: list[Json] = (rec or {}).get("inputs") or []
    read = next((i.get("sha256") for i in inputs if Path(i["path"]).name == FIT_FILES[0]), None)
    return bool(read) and now.is_file() and sha256_file(now) != read


def argv_measure(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    a, b = photos(job)
    name = str(knobs.get("name") or "").strip()
    if not name:
        raise StudioError("choose the completed export to measure, for example finish_field200", 400)
    c = candidate(settings, d, job, "full", name)
    if c["stage"] != "finish":
        raise StudioError(f"{name} is a plain export: the joint measure reads a completed one", 400)
    if knobs["strip"] < 1:
        raise StudioError("strip is a length in px, 1 or more", 400)
    fit = surface_fit(settings, d, job)
    rec = next((r for r in records(d) if r["id"] == c["record"]), None)
    if fit_changed(settings, job, rec):
        raise StudioError(
            f"the surface alignment has another fit now than the one {name} was made with, so its joints would be read "
            "in the wrong place: make a new completed export and measure that one",
            409,
        )
    # a new folder under the export per run, named by the record's stamp; the export's own files are only read
    out_final = c["dir"] / "measures" / rec_dir.name.replace(f"_{stage['name']}", "", 1)
    out_part = out_final.with_name(out_final.name + ".part")
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "verify-after",
        "--out",
        rel(out_part, settings.root),
        "--fit",
        rel(fit, settings.root),
        "--before",
        a.get("link") or a["path"],
        "--after",
        b.get("link") or b["path"],
        "--wall",
        subject_of(rec, "--wall") or subject_of(reviewed(settings, d, "surface")) or _drawn_subject(d, job),
        *flags_of(stage, knobs),
    ]
    inputs = _inputs(a, b) + _hashed(settings, c["dir"], MEASURED_FILES) + _hashed(settings, fit, FIT_FILES[:1])
    return argv, out_final, out_part, inputs


ALIGN_ARGV: dict[str, Callable[[Settings, ScriptFlags, Json, Path, Json, Json, Path], Argv]] = {
    "import_fixture": argv_import_fixture,
    "align": argv_align,
    "render": argv_render,
    "finish": argv_finish,
    "measure": argv_measure,
}


def argv_for(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    """The align flow's argv by stage; a script stage without a builder here is refused as no process."""
    fn = ALIGN_ARGV.get(stage["name"])
    if fn is None:
        raise StudioError(f"the {stage['name']} stage is not a process", 400)
    return fn(settings, flags, stage, d, job, knobs, rec_dir)
