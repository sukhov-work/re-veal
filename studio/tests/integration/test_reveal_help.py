"""The real reveal.py, run by the main venv, carries every option the align flow's knobs and argv use, with the
registry's choices, defaults, sentences and ranges. The page offers a mode or a frame because the registry lists it,
so this test is what holds the list to the tool: an option the tool lacks turns it red (phase C, 2026-12-26).

The help states no sentence for mode, style, aspect and seconds and no range for seconds; the clamp's two ends are
read from the source of export_video. The package never imports the tool, so the defaults come from the usage text and
the source."""

from __future__ import annotations

import ast
import os
import re
import subprocess

import pytest

from reveal_studio.registry import align
from reveal_studio.registry.flows import stage_def

from ..conftest import REPO
from ..test_align_flow import ARGV_FLAGS, help_options

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "reveal.py"

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


@pytest.fixture(scope="module")
def options() -> dict[str, tuple[str, str]]:
    p = subprocess.run(
        [str(MAIN_PY), SCRIPT, "align", "--help"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        timeout=120,
        env={**os.environ, "COLUMNS": "100"},
    )
    assert p.returncode == 0, p.stderr
    return help_options(p.stdout)


def knobs(stage: str) -> dict[str, dict[str, object]]:
    return {str(k["key"]): k for k in stage_def("align", stage)["knobs"]}


def test_every_flag_of_the_flow_is_in_the_align_help(options: dict[str, tuple[str, str]]) -> None:
    """Mutation: a knob whose flag the tool lacks, or an option of the tool with neither a knob nor an argv rule,
    turns this red."""
    want = {str(k["flag"]) for s in ("align", "render") for k in knobs(s).values() if k["flag"]} | ARGV_FLAGS
    assert set(options) - {"--help"} == want


def test_the_choices_are_the_tools(options: dict[str, tuple[str, str]]) -> None:
    """Mutation: a mode the tool lacks (the page then offers a run that argparse refuses), or an aspect left out,
    turns this red."""
    for stage, key in (("align", "mode"), ("render", "mode"), ("render", "style"), ("render", "aspect")):
        k = knobs(stage)[key]
        assert options[str(k["flag"])][0] == "{" + ",".join(k["choices"]) + "}", (stage, key)  # type: ignore[arg-type]  # 2026-12-26: a knob's fields are typed as object here
    assert options["--frame"][0] == "{" + ",".join(align.FRAMES) + "}"


def test_the_sentences_are_the_helps_where_it_has_one(options: dict[str, tuple[str, str]]) -> None:
    """Mutation: a fine-tune sentence reworded away from the help turns this red."""
    for stage in ("align", "render"):
        for key, k in knobs(stage).items():
            said = options[str(k["flag"])][1] if k["flag"] else ""
            if said:
                assert k["what"] == said, key
    assert options["--exposure"][1] and options["--frame"][1]  # the parser finds a sentence inside the group


def test_the_fine_tune_ranges_are_the_helps_per_mode(options: dict[str, tuple[str, str]]) -> None:
    """Mutation: the loose limits given as the strict mode's, or a range the help does not state, turns this red."""
    tune = [k for k in knobs("align").values() if k.get("group") == align.FINE_TUNE]
    assert len(tune) == 7
    for k in tune:
        said = options[str(k["flag"])][1]
        m = re.search(r"; (-?[\d.]+) to (-?[\d.]+)(?: \(loose: (-?[\d.]+) to (-?[\d.]+)\))?$", said)
        assert m, k["key"]
        assert k["range"] == [float(m.group(1)), float(m.group(2))], k["key"]
        assert k["range_by_mode"] == ({"loose": [float(m.group(3)), float(m.group(4))]} if m.group(3) else {}), k["key"]


def test_the_defaults_and_the_seconds_clamp_are_the_tools() -> None:
    """The one default that differs on purpose is the frame's (the owner's answer of 2026-11-18). Mutation: seconds at
    5, or the clamp widened in the registry, turns this red."""
    src = (REPO / SCRIPT).read_text()
    k = knobs("render")

    def default(flag: str) -> str:
        m = re.search(rf'add_argument\("{flag}".*?default="?([^",)]+)"?', src, re.S)
        assert m, flag
        return m.group(1)

    assert {f: default(f) for f in ("--mode", "--style", "--aspect", "--seconds")} == {
        "--mode": k["mode"]["default"],
        "--style": k["style"]["default"],
        "--aspect": k["aspect"]["default"],
        "--seconds": str(k["seconds"]["default"]),
    }
    assert (default("--frame"), k["frame"]["default"]) == ("before", "after")
    m = re.search(r"seconds = float\(min\(([\d.]+), max\(([\d.]+), seconds\)\)\)", src)
    assert m and k["seconds"]["range"] == [float(m.group(2)), float(m.group(1))]
    assert re.search(r'add_argument\(f"--\{name\}", metavar="N",\s+type=int if name == "exposure" else float', src)


def test_the_bars_the_page_prints_are_the_tools() -> None:
    """The numbers stand beside a fit's own (the critique of 2026-12-26, finding 15). Read from the source: CFG holds
    the strict mode's, MODES what another mode changes. Mutation: a bar changed in either place alone turns this red."""
    tree = ast.parse((REPO / SCRIPT).read_text())
    consts = {
        t.id: n.value
        for n in tree.body
        if isinstance(n, ast.Assign)
        for t in n.targets
        if isinstance(t, ast.Name) and t.id in ("CFG", "MODES")
    }
    assert isinstance(consts["CFG"], ast.Dict)
    asked = {"min_inliers", "good_rmse"}  # the other rows hold expressions, as 2 << 30
    rows = zip(consts["CFG"].keys, consts["CFG"].values, strict=True)
    cfg = {k.value: ast.literal_eval(v) for k, v in rows if isinstance(k, ast.Constant) and k.value in asked}
    modes = ast.literal_eval(consts["MODES"])
    for mode in ("reshot", "loose"):
        p = {**cfg, **modes[mode]}
        assert align.BARS[mode] == {"inliers": p["min_inliers"], "rmse_px": p["good_rmse"]}, mode
    assert align.BARS["surface"] == {"held_share": modes["surface"]["surface_min_held_share"]}
    assert list(modes) == align.MODES == list(align.MATCH_NAMES)
