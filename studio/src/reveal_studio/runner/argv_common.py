"""The argv of the stages more than one flow shares (registry/common.py): Reveal's verdict and the second look.

`reveal.py align A B --out <job>/verdict.part`, the strict reshot profile as the workbench ran it
(scripts/research/director_ui.py:430-446): A and B are the job's two linked photos, the inputs their sha256s. The
verdict folder sits in the job folder, beside the pair's relation and outside a director's run/ folder.

`second_look.py --request <job>/requests/<request>.json --out <job>/answers/<request>.json --claude PATH --model M --usd
N`: the answer is written in place, once and whole, so the final path has no .part twin. A request for a director job's
first plan adds the layer tables its elements came from, `--layers-dir L --mattes-dir M` (and `--photo-a`, `--photo-b`
for two picked photos), so that the script lets the renderer read the plan before the answer counts.
"""

from __future__ import annotations

import os
import re
from collections.abc import Callable
from pathlib import Path

from reveal_studio.config import ENV_CLAUDE, Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, md5_file, read_json, rel
from reveal_studio.jobs.store import by_path
from reveal_studio.runner.argv import Argv, ScriptFlags, flags_of, script_rel

REQUEST_RE = re.compile(r"(skeptic|plan)_[0-9]{8}-[0-9]{6}")
"""The id of a request Claude answers at once: its file's name under requests/ without the suffix (jobs/grades.py)."""


def argv_verdict(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    by = {i.get("role"): i for i in job.get("inputs") or []}
    if "A" not in by or "B" not in by:
        raise StudioError("Reveal's verdict needs the job's two photos, A and B", 409)
    a, b = by["A"], by["B"]
    out_final, out_part = d / "verdict", d / "verdict.part"
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "align",
        a.get("link") or a["path"],
        b.get("link") or b["path"],
        "--out",
        rel(out_part, settings.root),
    ]
    inputs = [{"path": a["path"], "sha256": a["sha256"]}, {"path": b["path"], "sha256": b["sha256"]}]
    return argv, out_final, out_part, inputs


def no_claude(settings: Settings) -> str:
    """Why no second look can run on this laptop, as the page says it; empty when the program is there."""
    p = settings.claude
    if p is None:
        return "There was no claude program on the PATH when this studio started."
    if not (p.is_file() and os.access(p, os.X_OK)):
        return f"The claude program is not at {p} ({ENV_CLAUDE}, or the PATH when this studio started)."
    return ""


def argv_look(
    settings: Settings, flags: ScriptFlags, stage: Json, d: Path, job: Json, knobs: Json, rec_dir: Path
) -> Argv:
    name = knobs["request"]
    request = d / "requests" / f"{name}.json"
    if not REQUEST_RE.fullmatch(name) or not request.is_file():
        raise StudioError(f"no request {name!r} for a second look in this job", 404)
    answer = d / "answers" / request.name
    if answer.exists():
        raise StudioError(f"{name} is answered already: ask for a new second look", 409)
    why = no_claude(settings)
    if why:
        raise StudioError(why, 409)
    low, high = next(k["range"] for k in stage["knobs"] if k["key"] == "usd")
    if not low <= knobs["usd"] <= high:
        raise StudioError(f"the cap of a run is {low:g} to {high:g} dollars, not {knobs['usd']:g}", 400)
    argv = [
        str(settings.python),
        script_rel(settings, stage["script"]),
        "--request",
        rel(request, settings.root),
        "--out",
        rel(answer, settings.root),
        "--claude",
        str(settings.claude),
        *flags_of(stage, knobs),
    ]
    asked = read_json(request) or {}
    if asked.get("kind") == "plan" and asked.get("layers_dir"):
        argv += ["--layers-dir", asked["layers_dir"], "--mattes-dir", asked["mattes_dir"]]
        if by_path(job):
            by = {i["role"]: i for i in job["inputs"]}
            argv += [x for s in "AB" for x in (f"--photo-{s.lower()}", by[s].get("link") or by[s]["path"])]
    clips = [{"path": c["path"], "md5": c["md5_mp4"]} for c in asked.get("candidates") or []]
    return argv, answer, answer, [{"path": rel(request, settings.root), "md5": md5_file(request)}, *clips]


ARGV: dict[str, Callable[[Settings, ScriptFlags, Json, Path, Json, Json, Path], Argv]] = {
    "verdict": argv_verdict,
    "look": argv_look,
}
"""A shared stage's argv by its name: runner.argv.argv_for looks here before the flow's own module."""
