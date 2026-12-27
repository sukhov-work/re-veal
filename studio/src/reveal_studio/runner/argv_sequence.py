"""The sequence flow's argv (2026-12-27): one function per script stage, each one run of `join_clips.py`.

  read     join_clips.py probe FILE… --out <job>/read/<stamp>.part         the files no reading holds yet
  stills   join_clips.py stills <record>/sequence.json --out <job>/joints/<stamp>.part    the joints without their two
  frames render   join_clips.py join <record>/sequence.json --out <job>/<seq>/<name>.part [--long N] --crf Q --progress
           a draft (`draft` above 0) goes under <job>/drafts/<seq>/

The sequence is the job's effective plan: the changes that wait are in what `read` and `stills` do, and `render` reads
the version its knob `plan` names, which the working state has just saved with them. `sequence.json` in the record's
folder is that plan with each file's link, its frames and the file of each transition, so the argv repeats the run
from a shell.

A join refuses a joint whose transition is still to be made, because a plain cut would stand there unasked: a first
cut or a full one makes the transitions first (runner/joints.py).
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, rel, sha256_file, write_json
from reveal_studio.jobs.plans import resolve_plan
from reveal_studio.jobs.sequence import for_script, plan_faults, unread, view
from reveal_studio.jobs.store import job_root
from reveal_studio.jobs.work import effective
from reveal_studio.registry.schema import NAME_RE
from reveal_studio.runner.argv import Argv, ScriptFlags, flags_of, script_rel

WAITING = ("new", "moved", "length", "making")
"""The states of a joint whose transition another run has to make first."""


def _script(settings: Settings, stage: Json, command: str) -> list[str]:
    return [str(settings.python), script_rel(settings, stage["script"]), command]


def _stamped(d: Path, folder: str, rec_dir: Path) -> tuple[Path, Path]:
    """The output of a stage that keeps every run: a folder named after the record."""
    return d / folder / rec_dir.name, d / folder / f"{rec_dir.name}.part"


def _originals(rows: list[Json]) -> list[Json]:
    return [{"path": r["path"], "sha256": r["sha256"]} for r in rows]


def _plan(settings: Settings, d: Path, job: Json) -> Json:
    plan: Json | None = effective(settings, d, job)["plan"]
    if plan is None:
        raise StudioError("this job has no sequence yet", 409)
    return plan


def unreadable(v: Json) -> str | None:
    """The sentence for a file that the reading refused; the sequence cannot be joined with it."""
    bad = next((i for i in v["items"] if i["error"]), None)
    return f"{bad['error']}. Take it out of the sequence, or choose another file." if bad else None


def argv_read(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    rows = unread(d, job, _plan(settings, d, job))
    if not rows:
        raise StudioError("every file of the sequence is read already", 409)
    out_final, out_part = _stamped(d, "read", rec_dir)
    argv = [*_script(settings, stage, "probe"), *(r["link"] for r in rows), "--out", rel(out_part, settings.root)]
    return argv, out_final, out_part, _originals(rows)


def _ready(settings: Settings, d: Path, job: Json, plan: Json) -> Json:
    """The sequence with its files, all of them read and none refused."""
    v = view(settings, d, job, plan)
    why = unreadable(v)
    if why:
        raise StudioError(why, 409)
    if any(i["n"] is None for i in v["items"]):
        raise StudioError("the files of the sequence are not read yet: read them first", 409)
    return v


def argv_stills(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    v = _ready(settings, d, job, _plan(settings, d, job))
    doc = for_script(settings, v, clips=False)
    if not doc["joints"]:
        raise StudioError("every joint has its two frames already", 409)
    out_final, out_part = _stamped(d, "joints", rec_dir)
    write_json(rec_dir / "sequence.json", doc)
    argv = [
        *_script(settings, stage, "stills"),
        rel(rec_dir / "sequence.json", settings.root),
        "--out",
        rel(out_part, settings.root),
    ]
    named = {x for j in doc["joints"] for x in j["between"]}
    return argv, out_final, out_part, _originals([i for i in v["items"] if i["id"] in named])


def names(v: Json, j: Json) -> str:
    """The two files beside a joint, as the page says them: "a.mp4 and b.jpg"."""
    by = {i["id"]: i["name"] for i in v["items"]}
    return " and ".join(by[x] for x in j["between"])


def argv_render(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    ref = str(knobs.get("plan") or "")
    plan_path = resolve_plan(settings, d, ref, "sequence")
    plan = read_json(plan_path)
    faults = plan_faults(d, job, plan)
    if faults:
        raise StudioError(faults[0][1], 409)
    v = _ready(settings, d, job, plan)
    late = next((j for j in v["joints"] if j["state"] in WAITING), None)
    if late:
        raise StudioError(f"the transition between {names(v, late)} is not made yet: {late['why']}", 409)
    name = str(knobs.get("name") or "").strip() or ref.split(":", 1)[1]
    if not NAME_RE.match(name):
        raise StudioError("a clip's name is letters, digits, dash and underscore (60 at most)", 400)
    draft = int(knobs.get("draft") or 0)
    if draft < 0:
        raise StudioError("draft is 0 or a long side in px", 400)
    root = job_root(settings, job)
    base = (root / "drafts" / job["seq"]) if draft else (root / job["seq"])
    doc = for_script(settings, v, clips=True, full=not draft)
    # a name is tried out with a record folder that does not exist (runner/choosers.py free_run_name): nothing is
    # written
    if rec_dir.is_dir():
        write_json(rec_dir / "sequence.json", doc)
    argv = [
        *_script(settings, stage, "join"),
        rel(rec_dir / "sequence.json", settings.root),
        "--out",
        rel(base / f"{name}.part", settings.root),
        *(["--long", str(draft)] if draft else []),
        *flags_of(stage, knobs),
        "--progress",
    ]
    clips = [{"path": j["path"]} for j in doc["joints"] if j["path"]]
    inputs = [{"path": rel(plan_path, settings.root), "sha256": sha256_file(plan_path)}, *_originals(v["items"])]
    return argv, base / name, base / f"{name}.part", inputs + clips


SEQUENCE_ARGV: dict[str, Callable[[Settings, ScriptFlags, Json, Path, Json, Json, Path], Argv]] = {
    "read": argv_read,
    "stills": argv_stills,
    "render": argv_render,
}


def argv_for(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    """The sequence stage's argv; a script stage without a builder here is refused as no process."""
    fn = SEQUENCE_ARGV.get(stage["name"])
    if fn is None:
        raise StudioError(f"the {stage['name']} stage is not a process", 400)
    return fn(settings, flags, stage, d, job, knobs, rec_dir)
