"""The stages more than one flow shares, defined once: Reveal's verdict, the optional branch under the import of the
pair and director flows (phase B design, decision 3, 2026-11-05).

A shared stage's name is reserved in every flow. runner/argv.py routes it to runner/argv_common.py before the flow's
own argv module, and registry/flows.py finds its identity patterns even where no flow's stage list holds it yet.
"""

from __future__ import annotations

from typing import Any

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

COMMON_STAGES: dict[str, dict[str, Any]] = {"verdict": VERDICT_STAGE}
