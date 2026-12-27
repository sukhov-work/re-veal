"""The real `claude --help` of this laptop knows every flag and value that second_look.py starts the program with,
and the script's own --help the flags of the stage `look` (2026-12-27). Nothing here starts a run: `--help` prints and
ends, and `--print-command` stops before the child."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from reveal_studio.fs import md5_file
from reveal_studio.registry.common import LOOK_STAGE

from ..conftest import REPO
from ..test_align_flow import help_options

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "scripts/research/second_look.py"
CLAUDE = shutil.which("claude")

if not MAIN_PY.exists() or CLAUDE is None:
    pytest.skip(f"the main venv ({MAIN_PY}) or the claude program is absent", allow_module_level=True)


def printed(*argv: str) -> str:
    p = subprocess.run(argv, cwd=str(REPO), capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    return p.stdout


@pytest.fixture(scope="module")
def command(tmp_path_factory: pytest.TempPathFactory) -> list[str]:
    """The child's command for a request over one small file that stands for a clip."""
    d = tmp_path_factory.mktemp("job")
    (d / "clip").mkdir()
    (d / "clip/transition.mp4").write_bytes(b"not a clip: --print-command opens none")
    clip = {"name": "c1", "path": str(d / "clip"), "md5_mp4": md5_file(d / "clip/transition.mp4")}
    request = d / "skeptic_20261227-000000.json"
    request.write_text(json.dumps({"kind": "skeptic", "candidates": [clip]}))
    out = d / "answers" / request.name
    text = printed(
        *(str(MAIN_PY), SCRIPT, "--request", str(request), "--out", str(out)),
        *("--claude", str(CLAUDE), "--print-command"),
    )
    assert not out.parent.exists()  # nothing is written for a command that is only printed
    argv: list[str] = json.loads(text)
    return argv


def test_the_real_program_knows_every_flag_and_value(command: list[str]) -> None:
    """Thirteen since the budget's (2026-12-27). Mutation: a flag the program does not list (--max-turns, which it takes
    and does not name), or a renamed permission mode."""
    text = printed(str(CLAUDE), "--help")
    flags = [a for a in command[1:] if re.fullmatch(r"--?[a-zA-Z][a-zA-Z-]*", a)]
    assert len(flags) == 13 and "--max-budget-usd" in flags
    unknown = [f for f in flags if not re.search(rf"(?<![\w-]){re.escape(f)}(?![\w-])", text)]
    assert unknown == []
    said = " ".join(text.split())
    for value in ("stream-json", "dontAsk"):
        assert value in command and f'"{value}"' in said, value


def test_the_stages_flags_are_the_scripts(command: list[str]) -> None:
    """The last four name a director job's scene (runner/argv_common.py). Mutation: a flag renamed in the script or in
    the registry, or another model or cap by default."""
    options = help_options(printed(str(MAIN_PY), SCRIPT, "--help"))
    model, usd = (next(k for k in LOOK_STAGE["knobs"] if k["key"] == key) for key in ("model", "usd"))
    own = {"--request", "--out", "--claude", model["flag"], usd["flag"], "--print-command"}
    scene = {"--layers-dir", "--mattes-dir", "--photo-a", "--photo-b"}
    assert set(options) - {"--help"} == own | scene
    assert command[command.index("--max-budget-usd") + 1] == f"{usd['default']:g}"
    assert command[command.index("--model") + 1] == model["default"]
    assert Path(command[0]) == Path(str(CLAUDE))
