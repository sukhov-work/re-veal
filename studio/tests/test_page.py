"""The page's source read as text (no test runs JavaScript): what the structure of 2026-12-26 promises and a later
edit could drop without an id going missing. Each assertion names the mutation that turns it red."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from reveal_studio.registry.flows import ALL_FLOWS

HERE = Path(__file__).resolve().parent
WEB = next(p for p in (HERE.parent / "src" / "reveal_studio" / "web", HERE / "web") if p.is_dir())
JS = {p.stem: p.read_text() for p in (WEB / "js").glob("*.js")}


def groups_of(flow: str) -> list[tuple[str, list[str]]]:
    """The groups a flow registers on the page: the first `groups:[…]` in the script that names the flow's entry."""
    src = JS["next"] if flow == "loop" else JS[flow]
    m = re.search(r"groups:(\[\[.*?\]\]\])", src)
    assert m, f"{flow} registers no groups"
    return [(g[0], g[1]) for g in json.loads(m.group(1).replace("'", '"'))]


@pytest.mark.parametrize("flow", ["loop", "pair", "director", "align"])
def test_every_stage_stands_in_one_group_or_rides_its_parent(flow: str) -> None:
    """Mutation: 'plan' dropped from the loop's Make group (its tile vanishes from the compact strip), or a stage named
    twice."""
    stages = ALL_FLOWS[flow]["stages"]
    named = [n for _, ns in groups_of(flow) for n in ns]
    assert sorted(named) == sorted(s["name"] for s in stages if not s.get("parent"))
    assert all(s["parent"] in named for s in stages if s.get("parent"))


def test_one_amber_button_a_screen() -> None:
    """The next bar draws the amber button of a job's screen, and each start form its own. Mutation: `btn primary` put
    back on a panel's button (the plan's save, the grade's save, the graph's yes)."""
    found = {n: t.count("btn primary") + t.count("' primary'") for n, t in JS.items()}
    assert {n: c for n, c in found.items() if c} == {"next": 1, "pair": 1, "director": 1, "align": 1}
    assert (WEB / "index.html").read_text().count("btn primary") == 2


def test_the_pinned_prep_is_guarded() -> None:
    """Leftover N2: a prep of loop_pin.py holds no reference size and no crop. Mutation: either guard removed."""
    assert "pr.reference!=null&&pr.reference_size?" in JS["panels"] and "(pr.crop?" in JS["panels"]


def test_the_gate_names_no_single_candidate() -> None:
    """T104: one line may cover several renders. Mutation: gateMessage prints the server's reason as it came."""
    assert "gateReason(c.unjudged_reason)" in JS["panels"] and "'no second look yet'" in JS["panels"]


def test_long_values_keep_their_whole_text() -> None:
    """T121. Mutation: the title dropped from a knob's field, or the id list printed whole."""
    assert "whole=text.length>18?' title=" in JS["inspector"] and "ids.slice(0,8)" in JS["director"]


def test_a_render_on_screen_is_fetched_once() -> None:
    """T107. Mutation: the key comparison removed from loadRender."""
    assert "if(S.render&&S.renderKey===key){renderViewer();syncInspector();return;}" in JS["viewer"]


def test_nothing_on_the_page_speaks_of_its_reader_as_he() -> None:
    """Ruling 34. Mutation: 'his words' back in a label. Comments and the state names of the records are left out."""
    for name, text in JS.items():
        code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("//"))
        assert not re.findall(r"\bhis (?:words|note|word)\b(?!')", re.sub(r"ungraded\(? by his word", "", code)), name
