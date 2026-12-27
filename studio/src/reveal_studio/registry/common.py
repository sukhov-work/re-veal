"""The stages more than one flow shares, defined once: Reveal's verdict, the optional branch under the import of the
pair and director flows (phase B design, decision 3, 2026-11-05), and the second look by Claude (2026-12-27).

A shared stage's name is reserved in every flow. runner/argv.py routes it to runner/argv_common.py before the flow's
own argv module, and registry/flows.py finds its identity patterns even where no flow's stage list holds it yet.

The second look stands in no flow's list (OFF_STRIP): it answers the request of a flow's own `skeptic` stage, whose tile
shows where it stands. Every flow's jobs run it; the job view carries its runs under `look` (views/look.py).
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import K

VERDICT_STAGE: dict[str, Any] = {
    "name": "verdict",
    "title": "Reveal's verdict",
    "kind": "script",
    "optional": True,
    "parent": "import",
    "branch": True,
    "stale_after": [],
    "backend": "reveal.py align",
    "script": "reveal",
    "terminal": "metrics.json",
    # metrics.json holds a random `id`, so it differs on every run; the two stills repeat byte for byte (2026-12-26)
    "identity": ["before.jpg", "after_aligned.jpg"],
    "what": "Reveal's strict alignment of B onto A, run on demand. A refusal ends with a FAILED: line, which says why: most often the photos share too little detail to align. On success it writes metrics.json and two full-resolution aligned stills, the align flow's outputs.",
    "knobs": [],
}

LOOKS_MAX = 5
USD_MAX = 5.0
"""What the server lets one press spend, whatever a request says (the main thread's ruling 2 of 2026-12-27): looks a
chain, and dollars a look."""

LOOK_STAGE: dict[str, Any] = {
    "name": "look",
    "title": "a second look by Claude",
    "kind": "script",
    "optional": True,
    "parent": "skeptic",
    "branch": True,
    "stale_after": [],
    "backend": "claude -p",
    "script": "second_look",
    "terminal": None,  # written in place: its output is the answer file itself, answers/<request>.json
    "identity": [],
    "what": "Claude looks at the clips you checked and says what to change. Each clip gets a verdict and a note, and each proposal can be applied. Before the first clip it looks at your photos and plans. What it sees goes to Anthropic through the account that claude is signed in with.",
    "knobs": [
        K("request", "str", "", "the request this run answers: its file's name under requests/, without .json"),
        K(
            "model",
            "str",
            "claude-opus-5-6",
            "the Claude model that looks",
            "--model",
            choices=["claude-opus-5-6", "claude-sonnet-5-6"],
        ),
        K(
            "usd",
            "float",
            1.0,
            "the most this run may cost, in dollars; Claude stops there",
            "--usd",
            rng=[0.05, USD_MAX],
        ),
    ],
}

OFF_STRIP: dict[str, dict[str, Any]] = {"look": LOOK_STAGE}
"""The shared stages no flow lists: every flow's jobs run them, and no strip holds a tile for them."""
COMMON_STAGES: dict[str, dict[str, Any]] = {"verdict": VERDICT_STAGE, **OFF_STRIP}
