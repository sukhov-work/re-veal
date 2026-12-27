"""The words of the marks he paints on photos (2026-12-27): the colours, the meanings, the tools and the engines.

A mark's `meaning` in marks.json is the meaning's own words. The sentence a meaning shows stands in
registry/hints_marks.py, under `mark.<slug>`; every sentence of a row here is a key of that table.
"""

from __future__ import annotations

from typing import Any

COLOURS: list[dict[str, str]] = [
    {"id": "red", "hex": "#ff4d4d"},
    {"id": "blue", "hex": "#3d8bff"},
    {"id": "green", "hex": "#2fd06a"},
    {"id": "yellow", "hex": "#ffe34d"},
    {"id": "violet", "hex": "#9a6bff"},
    {"id": "cyan", "hex": "#2fe0e0"},
    {"id": "pink", "hex": "#ff6ad0"},
    {"id": "white", "hex": "#f4f4f2"},
]
"""The eight colours, in the order the page offers them. They name things on a photo and nothing else on the page wears
them; amber, the colour of the one next action, is not among them."""
COLOUR_IDS = tuple(c["id"] for c in COLOURS)

BECOMES = "becomes"
IN_FRONT = "stays in front"
STILL = "must not move"
ONLY_THIS = "only this changes"
SUBJECT = "the subject"
KEEP = "do not cut"
LOOK = "look here"
MEANINGS: list[dict[str, Any]] = [
    {"id": BECOMES, "hint": "mark.becomes", "flows": ["pair", "loop", "director"]},
    {"id": IN_FRONT, "hint": "mark.in_front", "flows": ["director"]},
    {"id": STILL, "hint": "mark.must_not_move", "flows": ["pair", "loop"]},
    {"id": ONLY_THIS, "hint": "mark.only_this", "flows": ["loop"]},
    {"id": SUBJECT, "hint": "mark.subject", "flows": ["align"]},
    {"id": KEEP, "hint": "mark.do_not_cut", "flows": ["align"]},
    {"id": LOOK, "hint": "mark.look_here", "flows": []},
]
"""`flows`: where the meaning sets a value (jobs/marks_changes.py; the director's through its layer table). Every mark
goes to the director's request whatever its meaning."""
MEANING_IDS = tuple(m["id"] for m in MEANINGS)

TOOLS = ("brush", "click", "polygon", "box", "whole")
"""How a stroke's points are read: a line of a radius, one point, a filled outline, two opposite corners; `whole` has no
points and takes the whole photo ("the whole of photo A goes into this window")."""
ENGINES = ("auto", "elements", "grabcut", "exact", "flood")
"""scripts/research/select_region.py's engines; `auto` is its own choice among them."""
