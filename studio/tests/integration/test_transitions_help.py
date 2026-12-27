"""The real transitions.py, run by the main venv, carries every flag the pair flow's knobs and argv use, with the
registry's choices; the registry copies its help sentences verbatim; the defaults and the ranges are the CLI's and
TransitionSpec.clamp's (read from the module's TCFG and PRESETS in a child of the main venv: the package never imports
the tool)."""

from __future__ import annotations

import json
import re
import subprocess

import pytest

from reveal_studio.registry import pair
from reveal_studio.registry.flows import stage_def

from ..conftest import REPO
from ..test_pair_flow import help_flags

pytestmark = pytest.mark.integration

MAIN_PY = REPO / ".venv/bin/python"
SCRIPT = "transitions.py"
ARGV_FLAGS = ["--out", "--max-long", "--seconds"]
"""The flags runner/argv_pair.py writes beside the knobs' own: --out for both stages, --max-long from draft or
max_long, --seconds for the relation."""

if not MAIN_PY.exists() or not (REPO / SCRIPT).is_file():
    pytest.skip(f"the main venv ({MAIN_PY}) or {SCRIPT} is absent", allow_module_level=True)


def help_text() -> str:
    p = subprocess.run(
        [str(MAIN_PY), SCRIPT, "pair", "--help"], cwd=str(REPO), capture_output=True, text=True, timeout=120
    )
    assert p.returncode == 0, p.stderr
    return p.stdout


def knobs() -> dict[str, dict[str, object]]:
    return {str(k["key"]): k for k in stage_def("pair", "render")["knobs"]}


def test_every_flag_of_the_render_and_the_relation_is_in_pair_help() -> None:
    """Mutation: a knob's flag renamed in the registry (--anchor_falloff for --anchor-falloff) turns this red."""
    flags = help_flags(help_text())
    want = [str(k["flag"]) for k in knobs().values() if k["flag"]] + ARGV_FLAGS
    assert [f for f in want if f not in flags] == []
    assert set(flags) - {"--help"} == set(want)  # every flag of the CLI has a knob or an argv rule


def test_the_choices_are_the_clis() -> None:
    """Mutation: a preset the CLI lacks, or the empty class choice dropped, turns this red."""
    usage = " ".join(help_text().split("positional arguments")[0].split())
    for flag, key in (
        ("--preset", "preset"),
        ("--canvas", "canvas"),
        ("--class", "force_class"),
        ("--camera", "camera"),
    ):
        m = re.search(rf"\[{re.escape(flag)} \{{([^}}]*)\}}", usage)
        assert m, flag
        assert m.group(1).split(",") == knobs()[key]["choices"], flag


SAID = {
    "--color": "color path strength 0..1",
    "--warp": "geometric warp amount 0..1",
    "--max-long": "cap the canvas long edge (0 = native)",
    "--canvas": "canvas aspect: finish = the AFTER photo's ratio (default); common = the smaller width and "
    "height of the two",
    "--anchors": '"ax,ay,bx,by;..." canvas pixels, A -> B, >= 3 pairs',
    "--anchor-falloff": "anchors: fade the anchored field to zero at the canvas border over this fraction of the "
    "short edge (default 0.45; 0 = the plain MLS field, whose frame edge shows; T16)",
    "--class": "force the pair class",
    "--camera": "class B camera move: flat = the pan-and-zoom as is; ramp = near content (bottom rows) moves more, "
    "no model; model = the same from Depth Anything V2 Small (needs `transitions.py warmup` once)",
    "--zoom": "class B zoom fraction per frame, clamped to [0.02, 0.5]",
}
"""The tool's own sentences on 2026-12-27, when the page's were written anew in plain words (registry/pair.py)."""


def test_the_help_still_says_what_the_plain_sentences_were_written_from() -> None:
    """The page says each setting in plain words since 2026-12-27 (the critique's finding 7), so the two texts are held
    apart: a help that changed turns this red, and the sentence in registry/pair.py is then read again beside it.
    Mutation: a word of the tool's help changed."""
    flags = help_flags(help_text())
    assert {f: said for f, said in flags.items() if said and f in SAID} == SAID
    assert {str(k["flag"]) for k in knobs().values() if k["flag"] and flags.get(str(k["flag"]))} <= set(SAID)


def test_the_defaults_and_the_ranges_are_the_tools() -> None:
    """Mutation: a range not stated by clamp, a default that differs from the CLI's (fps 25), or a preset added to the
    registry turns this red."""
    keys = {
        "fps": "c['fps']",
        "seconds": "[c['min_seconds'], c['max_seconds']]",
        "zoom": "list(c['zoom_range'])",
        "classb_zoom": "c['classb_zoom']",
        "falloff": "c['anchor_falloff']",
        "falloff_max": "c['anchor_falloff_max']",
        "presets": "list(t.PRESETS)",
    }
    code = (
        "import json, transitions as t; c = t.TCFG; print(json.dumps({"
        + ", ".join(f"'{k}': {v}" for k, v in keys.items())
        + "}))"
    )
    p = subprocess.run([str(MAIN_PY), "-c", code], cwd=str(REPO), capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    t = json.loads(p.stdout.strip().splitlines()[-1])
    k = knobs()
    assert (k["fps"]["default"], k["seconds"]["range"], k["zoom"]["range"]) == (t["fps"], t["seconds"], t["zoom"])
    assert (k["zoom"]["default"], k["anchor_falloff"]["default"]) == (t["classb_zoom"], t["falloff"])
    assert k["anchor_falloff"]["range"] == [0.0, t["falloff_max"]]
    assert (k["color"]["range"], k["warp"]["range"]) == ([0.0, 1.0], [0.0, 1.0])  # clamp: min(1, max(0, x))
    assert t["presets"] == pair.PRESETS and k["seconds"]["default"] == 1.0 and k["color"]["default"] == 0.7
