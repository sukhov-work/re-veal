"""The real wall_pairs.py, run by the main venv, carries every option and command the align flow's completed export and
joint measure use, with the registry's sentences and defaults; and the real reveal.py declines a pair with the sentences
of registry/align.REFUSALS and no other (phase C, 2026-12-26).

The package imports neither script, so the file names and the sentences are read in their source."""

from __future__ import annotations

import ast
import os
import re
import subprocess

import pytest

from reveal_studio.registry import align
from reveal_studio.registry.flows import stage_def
from reveal_studio.views import finish

from ..conftest import REPO
from ..test_align_flow import help_options
from ..test_wall_flow import FINISH_FLAGS, MEASURE_FLAGS, UNUSED

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "scripts/research/wall_pairs.py"

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)

SOURCE = (REPO / SCRIPT).read_text()
KNOBS = {k["key"]: k for n in ("finish", "measure") for k in stage_def("align", n)["knobs"]}


@pytest.fixture(scope="module")
def text() -> str:
    env = {**os.environ, "COLUMNS": "100"}
    argv = [str(MAIN_PY), SCRIPT, "--help"]
    p = subprocess.run(argv, cwd=str(REPO), capture_output=True, text=True, timeout=120, env=env)
    assert p.returncode == 0, p.stderr
    return p.stdout


def test_the_script_has_the_two_commands_and_every_flag(text: str) -> None:
    """Mutation: a flag renamed in the registry or in the argv, or an option of the script nobody listed, turns this
    red."""
    commands = re.search(r"\{(fit[^}]*)\}", text)
    assert commands and {"render-after", "verify-after"} <= set(commands.group(1).split(","))
    flags = {k["flag"] for k in KNOBS.values() if k["flag"]}
    assert flags | FINISH_FLAGS | MEASURE_FLAGS | UNUSED == set(help_options(text)) - {"--help"}


def test_the_knobs_sentences_and_defaults_are_the_scripts(text: str) -> None:
    """The help names the commands an option is read by before its sentence. Mutation: a sentence reworded away from
    the help, or a strip of 64 by default, turns this red."""
    options = help_options(text)
    for key in ("field", "win45", "strip"):
        said = options[KNOBS[key]["flag"]][1].partition(": ")[2]
        assert said and KNOBS[key]["what"].startswith(said), key
    assert "default 96" in options["--strip"][1] and KNOBS["strip"]["default"] == 96
    assert re.search(r'add_argument\("--field", type=float, default=0\.0', SOURCE) and KNOBS["field"]["default"] == 0.0


def test_the_files_and_the_keys_the_views_read_are_the_ones_the_script_writes() -> None:
    """Mutation: a file renamed in views/finish.py, in the measured stills or in the terminal files turns this red."""
    for name in (*finish.FILES, *align.FIT_FILES, *align.MEASURED_FILES, "render.json", "verify.json", "_verify"):
        assert f'"{name}"' in SOURCE, name
    for _key, _label, clip, block in finish.VIEWS:
        assert f'info["{clip}"]' in SOURCE and (block is None or f'"{block}": {{' in SOURCE), clip
    assert f'"{finish.CONTROL}": verify(tmp, (2.0, -1.5), st)' in SOURCE
    assert "allv, allh = (v[:, 2] if len(v) else np.array([0.0]))" in SOURCE  # why the view asks for the joints' count


def sentences(tree: ast.AST) -> list[str]:
    """How every AlignError raised inside `tree` begins: its first constant text."""
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and getattr(n.exc.func, "id", "") == "AlignError":
            arg = n.exc.args[0]
            choices = [arg.body, arg.orelse] if isinstance(arg, ast.IfExp) else [arg]
            for c in choices:
                first: ast.expr = c
                while isinstance(first, ast.BinOp | ast.JoinedStr):
                    first = first.left if isinstance(first, ast.BinOp) else first.values[0]
                assert isinstance(first, ast.Constant), ast.dump(c)[:200]
                out.append(str(first.value))
    return out


def test_the_refusals_are_the_sentences_the_tool_declines_a_pair_with() -> None:
    """The fit itself (surface_fit with its size test, and the ladder's estimate_alignment) declines the pair;
    run_alignment adds one for a fit that bends the photo. Mutation: a sentence reworded in the tool, one added to its
    fit, or a sentence about the outline or the model files taken for a refusal, turns this red."""
    tree = ast.parse((REPO / "reveal.py").read_text())
    by = {n.name: sentences(n) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    declines = by["surface_fit"] + by["_subject_size"] + by["estimate_alignment"] + by["run_alignment"]
    assert len(declines) == 7  # 6 before the tool named a subject that is too small (2026-12-26)
    assert [s for s in declines if not s.startswith(align.REFUSALS)] == []
    assert all(any(s.startswith(r) for s in declines) for r in align.REFUSALS)
    others = by["surface_ready"] + by["parse_subject"] + by["_subject_mask"] + by["load_image_rgb"] + by["tune_given"]
    others += by["_surface_match"]  # the matcher fails its self-test: the photos are not the cause
    assert len(others) >= 11 and [s for s in others if s.startswith(align.REFUSALS)] == []
