"""The flow table every layer dispatches by (phase B's generalization slice, 2026-11-05): the flow entries' shape, the
enabled flows, the union of stage names, the shared stages and the identity patterns the Runner reads.

What one flow holds (its stages, hints, routes, argv, views and page entries) is pinned in that flow's own test file:
tests/test_registry.py and tests/test_loop_snapshot.py for the loop, tests/test_pair_flow.py and
tests/test_director_flow.py for the other two.
"""

from __future__ import annotations

import tomllib
from pathlib import Path

from reveal_studio.registry.common import COMMON_STAGES, LOOK_STAGE, VERDICT_STAGE
from reveal_studio.registry.flows import ALL_FLOWS, FLOWS, STAGE_NAMES, identity_of

FLOW_KEYS = {"title", "what", "enabled", "stages"}
SPEC_KEYS = {"full", "draft", "terminal", "mp4"}
"""The keys the spec reader needs; `record_knobs`, `fields` and `review` are optional."""


def test_every_flow_entry_has_the_shared_shape() -> None:
    """Mutation: a flow entry without `enabled` (the page then offers it) or a candidates spec missing its mp4 name
    (the frames decode then opens nothing) turns this red."""
    # align since phase C, 2026-12-26; the sequence since 2026-12-27
    assert list(ALL_FLOWS) == ["loop", "pair", "director", "align", "sequence"]
    for name, f in ALL_FLOWS.items():
        assert set(f) >= FLOW_KEYS, name
        assert isinstance(f["enabled"], bool) and isinstance(f["stages"], list), name
        assert isinstance(f["title"], str) and f["title"] and len(f["what"]) > 20, name
        if f.get("candidates") is not None:
            assert set(f["candidates"]) >= SPEC_KEYS, name
    assert "candidates" not in ALL_FLOWS["loop"]  # the loop keeps its own reader of measure.json


def test_the_packages_description_names_every_flow() -> None:
    """It lagged behind a new flow twice (backlog T158 and T219). Mutation: the sequence out of the line again, or a
    sixth flow without a word here."""
    said = {
        "loop": "the loop",
        "pair": "the pair transition",
        "director": "the director plan",
        "align": "a before and an after lined up",
        "sequence": "a sequence of photos and clips",
    }
    toml = tomllib.loads((Path(__file__).resolve().parents[1] / "pyproject.toml").read_text())
    assert set(said) == set(ALL_FLOWS)
    assert [f for f, words in said.items() if words not in toml["project"]["description"]] == []


def test_the_enabled_flows_are_the_ones_whose_flag_is_set() -> None:
    """Mutation: FLOWS built from every flow (a disabled flow then reaches POST /api/jobs) turns this red."""
    assert {k: f for k, f in ALL_FLOWS.items() if f["enabled"]} == FLOWS
    assert all(f["stages"] for f in FLOWS.values())  # an enabled flow has stages to run


def test_the_stage_names_are_the_union_in_flow_order() -> None:
    """Mutation: STAGE_NAMES built from the enabled flows only (a disabled flow's job then reads its stages as plan
    paths in the rulings) turns this red once a disabled flow has a stage; today it is the loop's ten. Since 2026-12-27
    the shared stages that no flow lists come last, so a hint may name one."""
    union = [s["name"] for f in ALL_FLOWS.values() for s in f["stages"]]
    assert [*dict.fromkeys(union), "look"] == STAGE_NAMES
    assert len(STAGE_NAMES) == len(set(STAGE_NAMES))


def test_a_shared_stage_is_one_definition_wherever_a_flow_lists_it() -> None:
    """Reveal's verdict is defined once (registry/common.py). Mutation: a flow listing its own copy of `verdict`
    (two argv rules for one name) turns this red."""
    assert COMMON_STAGES == {"verdict": VERDICT_STAGE, "look": LOOK_STAGE}  # the second look, 2026-12-27
    for f in ALL_FLOWS.values():
        for s in f["stages"]:
            if s["name"] in COMMON_STAGES:
                assert s is COMMON_STAGES[s["name"]], s["name"]
    assert (VERDICT_STAGE["script"], VERDICT_STAGE["terminal"], VERDICT_STAGE["parent"]) == (
        "reveal",
        "metrics.json",
        "import",
    )
    assert VERDICT_STAGE["branch"] is True and VERDICT_STAGE["stale_after"] == [] and VERDICT_STAGE["knobs"] == []


def test_identity_of_reads_the_flow_then_the_shared_stage() -> None:
    """The Runner's "unchanged" files come from the stage definition. Mutation: identity_of reading the loop's
    patterns for every flow (a pair's verdict compared by loop.mp4) turns this red."""
    assert identity_of("loop", "render") == ["loop.mp4"]
    assert identity_of("loop", "registration") == ["*.png", "*.npy"]
    assert identity_of("loop", "page") == [] and identity_of("loop", "probe") == []
    # the two stills and never metrics.json, whose random `id` differs on every run (2026-12-26)
    assert identity_of("pair", "verdict") == ["before.jpg", "after_aligned.jpg"]
    assert identity_of("director", "verdict") == ["before.jpg", "after_aligned.jpg"]
    assert identity_of("pair", "no-such-stage") == [] and identity_of(None, "render") == []
