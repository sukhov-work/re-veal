"""Settings: the repo root, the main venv's python, the scripts each flow runs, their folders and the job folders,
resolved once.

Resolution order for every setting: an explicit argument (the CLI's flag) > the environment (REVEAL_STUDIO_ROOT,
REVEAL_STUDIO_PY, REVEAL_STUDIO_PORT, REVEAL_STUDIO_LOCK, REVEAL_STUDIO_RUNS_DATE, REVEAL_STUDIO_LAYERS_DIR,
REVEAL_STUDIO_MATTES_DIR, REVEAL_STUDIO_CLAUDE, REVEAL_STUDIO_DIALOG) > discovery > an error that names what is missing.
Discovery of the root walks up from the working folder for a folder holding both `reveal.py` and `AGENTS.md`, then up
from this package's own location (the last resort; nothing else in the package reads its own path to find the repo).
The scripts and folders are derived from the root; a missing one raises nothing here, because the loop flow runs
without the others (`reveal-studio check` names it MISSING). Two programs stand outside the root, `claude` and the one
that opens the file dialog: each is the environment's, else the PATH's.
"""

from __future__ import annotations

import datetime as dt
import os
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from reveal_studio import __version__

DEFAULT_PORT = 8380
BODY_CAP = 2 * 1024 * 1024
ROOT_MARKERS = ("reveal.py", "AGENTS.md")
ENV_ROOT = "REVEAL_STUDIO_ROOT"
ENV_PY = "REVEAL_STUDIO_PY"
ENV_PORT = "REVEAL_STUDIO_PORT"
ENV_LOCK = "REVEAL_STUDIO_LOCK"
ENV_RUNS_DATE = "REVEAL_STUDIO_RUNS_DATE"
ENV_LAYERS = "REVEAL_STUDIO_LAYERS_DIR"
"""Mirrors --layers-dir, as REVEAL_STUDIO_RUNS_DATE mirrors --runs-date."""
ENV_MATTES = "REVEAL_STUDIO_MATTES_DIR"
ENV_CLAUDE = "REVEAL_STUDIO_CLAUDE"
"""The `claude` program the second look runs, when it is not the one on the PATH (2026-12-27)."""
ENV_DIALOG = "REVEAL_STUDIO_DIALOG"
"""The program that opens the file dialog, when it is not the PATH's `osascript`: a drive plays it (2026-12-27)."""
ENV_DRIVE = "REVEAL_STUDIO_DRIVE"
"""1 in the environment of a server that a drive or a review runs: every job it makes says `drive`, and stays out of the
owner's list until he asks for the jobs put away (2026-12-27)."""
LOOP_SEQ = Path("scripts/research/loop_seq.py")
TRANSITIONS = Path("transitions.py")
"""The pair flow's relation and render."""
REVEAL = Path("reveal.py")
"""Reveal's verdict, the optional branch the pair and director flows share, and the align flow's two stages."""
DIRECTOR_RENDER = Path("scripts/research/director_render.py")
DIRECTOR_PAGE = Path("scripts/research/director_page.py")
FIXTURE_IMPORT = Path("scripts/research/fixture_import.py")
"""The align flow's copy of a photo pair into fixtures/ (2026-12-26)."""
WALL_PAIRS = Path("scripts/research/wall_pairs.py")
"""The align flow's completed export and its joint measure (2026-12-26)."""
SECOND_LOOK = Path("scripts/research/second_look.py")
"""The second look at rendered clips, a stage every flow shares; its child is the `claude` program (2026-12-27)."""
SELECT_REGION = Path("scripts/research/select_region.py")
"""Painted strokes to a region, one short child per stroke; the marks start it, not a stage (2026-12-27)."""
MARKS_TO_LAYERS = Path("scripts/research/marks_to_layers.py")
"""A director job's layer tables from his marks, made before the renderer reads them (2026-12-27)."""
JOIN_CLIPS = Path("scripts/research/join_clips.py")
"""What a clip is, one of its frames, and the join of a sequence of photos and clips (2026-12-27)."""
DIRECTOR_PLANS = Path("scripts/research/plans")
"""The frozen director plans (the loop's are FROZEN_PLANS, the loops/ folder inside it)."""
FIXTURES = Path("fixtures")
"""The fixture pairs <group>_<N>_S.<ext> and <group>_<N>_F.<ext>."""
LAYERS_DIR = Path("benchmarks/runs/2026-09-28/layers_v3")
"""director_render.py's default --layers-dir (its --help, 2026-11-05)."""
MATTES_DIR = Path("benchmarks/runs/2026-10-17/mattes")
"""director_render.py's default --mattes-dir (its --help, 2026-11-05)."""
RUNS = Path("benchmarks/runs")
FROZEN_PLANS = Path("scripts/research/plans/loops")
LOCK_NAME = "studio.lock"


class ConfigError(Exception):
    """The settings cannot be resolved; the message names the missing file, folder or value."""


@dataclass(frozen=True)
class Settings:
    """Where everything is. Every module takes this (or the App that holds it) explicitly."""

    root: Path
    python: Path
    loop_seq: Path
    runs: Path
    frozen_plans: Path
    transitions: Path
    reveal: Path
    director_render: Path
    director_page: Path
    fixture_import: Path
    wall_pairs: Path
    second_look: Path
    select_region: Path
    marks_to_layers: Path
    join_clips: Path
    claude: Path | None
    dialog: Path | None
    director_plans: Path
    fixtures: Path
    layers_dir: Path
    mattes_dir: Path
    port: int
    lock_path: Path
    runs_date: str
    ui_version: str
    body_cap: int
    open_browser: bool
    drive: bool = False


def missing_markers(folder: Path) -> list[str]:
    """The marker files of a Reveal repo root that `folder` lacks (empty for a root)."""
    return [m for m in ROOT_MARKERS if not (folder / m).is_file()]


def discover_root(cwd: Path, package_file: Path | None = None) -> Path | None:
    """The first folder at or above `cwd`, then above `package_file`, that holds reveal.py and AGENTS.md."""
    cwd = cwd.resolve()
    for d in (cwd, *cwd.parents):
        if not missing_markers(d):
            return d
    if package_file is not None:
        for d in package_file.resolve().parents:
            if not missing_markers(d):
                return d
    return None


def _port(value: str | int, source: str) -> int:
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise ConfigError(f"the port from {source} is not a number: {value!r}") from None
    if not 0 < port < 65536:
        raise ConfigError(f"the port from {source} is outside 1..65535: {port}")
    return port


def _runs_date(value: str, source: str) -> str:
    """The date folder new jobs go under (benchmarks/runs/<date>/studio/), written as YYYY-MM-DD: any other text could
    name a folder that `job_dirs` never lists."""
    try:
        same = dt.date.fromisoformat(value).isoformat() == value
    except ValueError:
        same = False
    if not same:
        raise ConfigError(f"the runs date from {source} is not a date as 2026-11-05: {value!r}")
    return value


def _absolute(p: str | Path, cwd: Path) -> Path:
    q = Path(p).expanduser()
    return q if q.is_absolute() else cwd / q


def _folder(arg: str | Path | None, from_env: str | None, default: Path, cwd: Path) -> Path:
    """The flag's folder, else the environment's, else the default under the root; a relative one is read against
    the working folder, as the lock is."""
    if arg is not None:
        return _absolute(arg, cwd)
    if from_env:
        return _absolute(from_env, cwd)
    return default


def _program(env: Mapping[str, str], key: str, name: str, cwd: Path) -> Path | None:
    """A program outside the root: the environment's path as it is given, else the one on that environment's PATH, else
    None (a second look then waits for a session, a file is typed in place of picked, and the page says why)."""
    if env.get(key):
        return _absolute(env[key], cwd)
    found = shutil.which(name, path=env.get("PATH", ""))
    return Path(found) if found else None


def resolve_settings(
    *,
    root: str | Path | None = None,
    python: str | Path | None = None,
    port: int | None = None,
    lock: str | Path | None = None,
    runs_date: str | None = None,
    layers_dir: str | Path | None = None,
    mattes_dir: str | Path | None = None,
    open_browser: bool = True,
    env: Mapping[str, str] | None = None,
    cwd: Path | None = None,
    package_file: Path | None = None,
) -> Settings:
    """Settings from the arguments, then the environment, then discovery; ConfigError names what is missing."""
    env = os.environ if env is None else env
    cwd = Path.cwd() if cwd is None else cwd
    if package_file is None:
        package_file = Path(__file__)
    if root is not None:
        source, found = "--root", _absolute(root, cwd)
    elif env.get(ENV_ROOT):
        source, found = ENV_ROOT, _absolute(env[ENV_ROOT], cwd)
    else:
        source = "discovery"
        discovered = discover_root(cwd, package_file)
        if discovered is None:
            raise ConfigError(
                f"no repo root: no folder at or above {cwd}, or above the package, holds both "
                f"{' and '.join(ROOT_MARKERS)}; pass --root PATH or set {ENV_ROOT}"
            )
        found = discovered
    if not found.is_dir():
        raise ConfigError(f"the root {found} (from {source}) is not a folder")
    missing = missing_markers(found)
    if missing:
        raise ConfigError(
            f"the root {found} (from {source}) has no {' and no '.join(missing)}: "
            f"a Reveal repo root holds {' and '.join(ROOT_MARKERS)}"
        )
    found = found.resolve()
    if python is not None:
        py = _absolute(python, cwd)
    elif env.get(ENV_PY):
        py = _absolute(env[ENV_PY], cwd)
    else:
        py = found / ".venv/bin/python"
    if port is not None:
        the_port = _port(port, "--port")
    elif env.get(ENV_PORT):
        the_port = _port(env[ENV_PORT], ENV_PORT)
    else:
        the_port = DEFAULT_PORT
    if lock is not None:
        lock_path = _absolute(lock, cwd)
    elif env.get(ENV_LOCK):
        lock_path = _absolute(env[ENV_LOCK], cwd)
    else:
        lock_path = found / RUNS / LOCK_NAME
    if runs_date:
        date = _runs_date(runs_date, "--runs-date")
    elif env.get(ENV_RUNS_DATE):
        date = _runs_date(env[ENV_RUNS_DATE], ENV_RUNS_DATE)
    else:
        date = dt.date.today().isoformat()
    return Settings(
        root=found,
        python=py,
        loop_seq=found / LOOP_SEQ,
        runs=found / RUNS,
        frozen_plans=found / FROZEN_PLANS,
        transitions=found / TRANSITIONS,
        reveal=found / REVEAL,
        director_render=found / DIRECTOR_RENDER,
        director_page=found / DIRECTOR_PAGE,
        fixture_import=found / FIXTURE_IMPORT,
        wall_pairs=found / WALL_PAIRS,
        second_look=found / SECOND_LOOK,
        select_region=found / SELECT_REGION,
        marks_to_layers=found / MARKS_TO_LAYERS,
        join_clips=found / JOIN_CLIPS,
        claude=_program(env, ENV_CLAUDE, "claude", cwd),
        dialog=_program(env, ENV_DIALOG, "osascript", cwd),
        director_plans=found / DIRECTOR_PLANS,
        fixtures=found / FIXTURES,
        layers_dir=_folder(layers_dir, env.get(ENV_LAYERS), found / LAYERS_DIR, cwd),
        mattes_dir=_folder(mattes_dir, env.get(ENV_MATTES), found / MATTES_DIR, cwd),
        port=the_port,
        lock_path=lock_path,
        runs_date=date,
        ui_version=f"reveal-studio {__version__}",
        body_cap=BODY_CAP,
        open_browser=open_browser,
        drive=env.get(ENV_DRIVE) == "1",
    )
