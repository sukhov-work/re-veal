"""The two tables beside the registry that the timeline route serves (the design note of 2026-12-27, section 7): where a
slider starts and ends (registry/ranges.py) and what a setting acts on (registry/affects.py). Every row is walked
against the plan schema, the knob tables and the director's `--set` table. Every test names the mutation that turns it
red."""

from __future__ import annotations

from typing import Any

import pytest

from reveal_studio.registry.affects import AFFECTS, ITEM_KINDS, SET_PREFIXES, affects_view, set_affect
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import ALL_FLOWS
from reveal_studio.registry.ranges import RANGES, Range, ranges_view
from reveal_studio.registry.schema import PLAN_SCHEMA
from reveal_studio.registry.sequence import PLAN_KEYS

ROWS = [(flow, r) for flow, rows in RANGES.items() for r in rows]
SETS = {r["hint"]: r for r in SET_KEYS if not r["readonly"]}


def settings_of(flow: str) -> dict[str, dict[str, Any]]:
    """Every setting of a flow by the key the two tables use: its knobs, a loop's schema entries, a director's rows."""
    out = {f"{s['name']}.{k['key']}": k for s in ALL_FLOWS[flow]["stages"] for k in s["knobs"]}
    if flow == "loop":
        out |= {e["path"]: dict(e) for e in PLAN_SCHEMA}
    return out | (SETS if flow == "director" else PLAN_KEYS if flow == "sequence" else {})


def numbers(x: Any) -> list[float]:
    """The numbers of a default: itself, a list's, a table C row's per kind."""
    if isinstance(x, dict):
        return [n for v in x.values() for n in numbers(v)]
    if isinstance(x, list):
        return [n for v in x for n in numbers(v)]
    return [float(x)] if isinstance(x, int | float) and not isinstance(x, bool) else []


@pytest.mark.parametrize(("flow", "row"), ROWS, ids=lambda x: x if isinstance(x, str) else x["key"])
def test_a_range_names_a_number_setting_and_holds_its_default(flow: str, row: Range) -> None:
    """Mutation: a key misspelled, the two ends exchanged, or a span of accepted values that leaves the default out
    (matte.thr from 6 to 10) turns its row red."""
    known = settings_of(flow)
    assert row["key"] in known, f"{row['key']} is no setting of the {flow} flow"
    entry = known[row["key"]]
    assert entry["type"] in ("int", "float", "list") and not entry.get("choices")
    assert row["min"] < row["max"] and 0 < row["step"] <= row["max"] - row["min"]
    assert row["source"].strip()
    for n in numbers(entry["default"]) + numbers(entry.get("kinds")):
        assert row["min"] <= n <= row["max"], f"the default {n} lies outside"
    if entry["type"] == "int":
        assert all(float(row[k]).is_integer() for k in ("min", "max", "step"))  # type: ignore[literal-required]


def test_a_range_the_registry_states_is_repeated_as_it_is() -> None:
    """Every range a script states has its row, with the same two ends and the same wider ones per mode. Mutation: the
    pair's seconds up to 12 in place of 10, or a stated range without a row, turns this red."""
    stated = 0
    for flow in ALL_FLOWS:
        rows = ranges_view(flow)
        for key, entry in settings_of(flow).items():
            if not entry.get("range"):
                continue
            stated += 1
            assert key in rows, f"{flow}: {key} states a range and has no row"
            assert [rows[key]["min"], rows[key]["max"]] == entry["range"], key
            assert rows[key].get("by_mode", {}) == (entry.get("range_by_mode") or {}), key
    assert stated == 1 + 5 + 2 + 8 + 1  # the loop's schema, the pair, the director's table, align, the sequence


def test_no_key_has_two_rows() -> None:
    """Mutation: a second row for `crop` turns this red (ranges_view would drop the first without a word)."""
    for flow, rows in RANGES.items():
        assert len(ranges_view(flow)) == len(rows), flow
    assert ranges_view("nothing") == {} and affects_view("nothing") == {}


# ------------------------------------------------------------------ what a setting acts on


def test_every_setting_the_editor_shows_says_what_it_acts_on() -> None:
    """All 158 entries of the loop's schema, the pair's 14 render knobs, the align fine-tune and export knobs, and every
    `--set` row that changes a render. Mutation: a schema group without a row raises at import; an align knob left out
    turns this red."""
    assert {e["path"] for e in PLAN_SCHEMA} <= set(AFFECTS["loop"])
    assert set(SETS) <= set(AFFECTS["director"]) and len(SETS) == 104
    for flow, stages in {
        "loop": ("render",),
        "pair": ("render",),
        "align": ("align", "render", "finish"),
        "sequence": ("render",),
    }.items():
        knobs = {k for k in settings_of(flow) if k.split(".")[0] in stages and "[" not in k}
        assert knobs <= set(AFFECTS[flow]), flow
    assert {k for k in settings_of("director") if k.startswith("render.")} - set(AFFECTS["director"]) == {"render.set"}
    for flow, rows in AFFECTS.items():
        assert set(rows) <= set(settings_of(flow)), flow


@pytest.mark.parametrize("flow", list(AFFECTS))
def test_a_row_names_known_kinds_and_a_region_the_page_can_draw(flow: str) -> None:
    """A region's key stands beside its setting: one box or point, two numbers that are a point, or the align flow's
    window. Mutation: a slide's setting that names `box_c`, or an item kind the timeline does not have, turns this
    red."""
    groups: dict[str, dict[str, str]] = {}
    for e in PLAN_SCHEMA:
        groups.setdefault(e["group"], {})[e["key"]] = e["type"]
    where = {e["path"]: e["group"] for e in PLAN_SCHEMA}
    for key, row in AFFECTS[flow].items():
        assert set(row["items"]) <= set(ITEM_KINDS), key
        assert row["shows"] in ("picture", "timeline", "measure", None), key
        if row["region"] in (None, "frame"):
            continue
        assert isinstance(row["region"], list)
        if key == "finish.win45":
            assert row["region"] == ["win45"]
            continue
        types = [groups[where[key]].get(k) for k in row["region"]]
        assert types in (["box"], ["point"], ["float", "float"]), key


def test_a_length_shows_on_the_timeline_and_a_pace_in_the_measure() -> None:
    """The three places, one setting each, and a setting that shows nowhere. Mutation: `n` said to show in the picture,
    or the ease on the timeline, turns this red."""
    loop, pair = affects_view("loop"), affects_view("pair")
    assert loop["timeline[*].n"] == {"items": ["leg", "chain"], "region": None, "shows": "timeline"}
    assert loop["timeline[*].ease"]["shows"] == "measure"
    assert loop["timeline[method=rife].local[*].feather"] == {"items": ["leg"], "region": ["box"], "shows": "picture"}
    assert loop["effects[kind=breath].cx"]["region"] == ["cx", "cy"]
    assert loop["title"] == pair["render.name"] == {"items": [], "region": None, "shows": None}
    assert pair["render.seconds"] == {"items": ["transition"], "region": None, "shows": "timeline"}


def test_a_set_key_takes_the_first_prefix_that_fits() -> None:
    """The order of the table decides: `end_scale` is the camera's, `end_band` the end effect's, and `<name>.mix` is not
    `<name>.mix_window`. Mutation: the `end_` row put before `end_scale` turns this red."""
    assert SET_PREFIXES[-1][0] == ""
    assert set_affect("end_scale")["items"] == ["camera"] and set_affect("end_band")["items"] == ["effect"]
    assert set_affect("end_window")["shows"] == set_affect("<name>.window")["shows"] == "timeline"
    assert set_affect("<name>.mix")["shows"] == "picture" and set_affect("<name>.mix_window")["shows"] == "measure"
    assert set_affect("sky.key_band") == {"items": [], "region": "frame", "shows": "picture"}
