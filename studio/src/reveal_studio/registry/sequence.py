"""The sequence flow (2026-12-27): photos and clips in one list, a joint between neighbours, one joined clip.

The sequence itself is the flow's plan, saved under plans/ like a loop's, so its changes wait in work.json, an undo takes
them back, and every joined clip names the version it was made from:

  {"canvas": {"like": "i2" | null},
   "items": [{"id": "i1", "kind": "clip", "path": "/…/a.mp4", "sha256": "…", "in": 0, "out": 80},
             {"id": "i2", "kind": "photo", "path": "/…/b.jpg", "sha256": "…", "hold_s": 2.0}],
   "joints": {"i1-i2": 1.5}}

- Frame numbers are the clip's own, from 0. `in` absent is 0 and `out` absent is the clip's end; `out` is the first frame
  that is not shown. How many frames a clip has is no part of the plan: the stage `read` writes it (jobs/sequence.py).
- `canvas.like` names the item whose shape the joined clip takes. Null, or an item that has left the sequence: the first
  clip's, else the first photo's.
- There is a joint between each two neighbours, named after them, so it keeps its transition when an item elsewhere moves.
  `joints` holds what was asked of one: how many seconds its transition takes, and 0 is a plain cut. A joint that is not
  there leaves the length to the transition's own job. A row of two items that stand apart now is kept and does nothing.

A joint's transition is made in a job of its own, of the pair flow or of the director flow, from two stills: the last
frame shown before the joint and the first one after it. Those jobs and their clips are looked up when they are needed.

This module holds the stages and the rules that need no file: the plan's check, the joints of a list of items, and how
many frames a part has. The stage that joins is named `render`, as in every flow: the Runner, the pending changes and the
page find a flow's clip by that name. `read` is not named `probe`, a stage of the loop with words of its own on the page.
"""

from __future__ import annotations

import itertools
import math
import re
from typing import Any

from reveal_studio.errors import StudioError
from reveal_studio.registry.entries import K

CLIP_EXTS = frozenset({".mp4", ".mov", ".m4v", ".avi", ".mkv", ".webm", ".mpg", ".mpeg", ".mts", ".m2ts", ".3gp"})
"""What a clip's file may be named. The script reads whatever the bundled ffmpeg reads; this list keeps a text file or a
RAW format it does not know out of a sequence."""
HOLD_S = 2.0
"""How long a photo stands when nobody says more."""
HOLD_MAX_S = 60.0
SECONDS_MIN, SECONDS_MAX = 0.1, 10.0
"""The transitions transitions.py renders (registry/pair.py); tests/test_sequence_flow.py compares the two."""
CANVAS_LONG = 1920
"""The long side of the joined clip at most: what the transitions of the pair flow are rendered at."""
PHOTO_FPS = 30.0
"""The rate of a sequence without a clip."""
ID_RE = re.compile(r"i[1-9]\d{0,3}")
JOINT_RE = re.compile(rf"{ID_RE.pattern}-{ID_RE.pattern}")

SEQUENCE_STAGES: list[dict[str, Any]] = [
    {
        "name": "import",
        "title": "import",
        "kind": "builtin",
        "optional": False,
        "terminal": None,
        "what": "The photos and clips of the sequence, read where they are. Each is a link under raw/ that keeps its extension, with a sha256. The originals are never copied or changed.",
        "knobs": [],
    },
    {
        "name": "read",
        "title": "read the files",
        "kind": "script",
        "optional": False,
        "stale_after": [],
        "backend": "join_clips.py probe",
        "script": "join_clips",
        "terminal": "probe.json",
        "identity": [],
        "keep": True,
        "what": "Each new file is read once. A clip is decoded to its end: its upright size, its rate and how many frames it really holds. Writes probe.json and a small picture of each file.",
        "knobs": [],
    },
    {
        "name": "stills",
        "title": "frames at the joints",
        "kind": "script",
        "optional": False,
        "stale_after": [],
        "backend": "join_clips.py stills",
        "script": "join_clips",
        "terminal": "stills.json",
        "identity": [],
        "keep": True,
        "what": "The two frames each transition is made from: the last one shown before the joint and the first one after it, cut to the shape of the joined clip. A frame that is there already is not written again.",
        "knobs": [],
    },
    {
        "name": "joints",
        "title": "transitions",
        "kind": "builtin",
        "optional": False,
        "terminal": None,
        "what": "One transition for each joint, made in a job of its own from the two frames. You can open that job and change everything about it. The sequence takes the clip you kept there, else its newest one.",
        "knobs": [],
    },
    {
        "name": "render",
        "title": "joined clip",
        "kind": "script",
        "optional": False,
        "stale_after": [],
        "backend": "join_clips.py join",
        "script": "join_clips",
        "terminal": "join.json",
        "identity": ["sequence.mp4"],
        "what": "Every photo, clip and transition written once into one clip, at one size and one rate. The frames of the result are counted and compared with the sum of its parts. Sound is dropped. A finished clip is never overwritten.",
        "knobs": [
            K(
                "name",
                "str",
                "",
                "the clip's folder name; a name that exists is refused, and an empty one becomes the name of the sequence's version",
            ),
            K("draft", "int", 0, "join at this long side (480 for a draft); 0 joins at the full size"),
            K("plan", "plan", "", "the version of the sequence to join"),
            K("crf", "int", 16, "libx264's quality, lower is better (16)", "--crf", rng=[0, 40]),
        ],
    },
]

FLOW: dict[str, Any] = {
    "title": "sequence",
    "what": "Photos and clips one after another, with a transition between neighbours, joined into one clip.",
    "enabled": True,
    "stages": SEQUENCE_STAGES,
    "candidates": {
        "full": ["{root}/{seq}"],
        "draft": ["{root}/drafts/{seq}"],
        "terminal": "join.json",
        "mp4": "sequence.mp4",
        "record_knobs": ["plan"],
        "fields": ["cuts"],
        "review": False,
    },
}
"""`review` False: a sequence has no review page and no round, so no clip of it reads `unjudged`; "keep this one" works."""

RESERVED_NAMES = frozenset(
    {"read", "joints", "drafts", "raw", "stages", "plans", "requests", "answers", "rounds", "picks", "cache", "marks"}
    | {"owner_frames"}
)
"""The job folder's own folders: a sequence of one of these names would put its full clips inside one of them."""


PLAN_KEYS: dict[str, dict[str, Any]] = {
    "items[*].hold_s": {"key": "hold_s", "type": "float", "default": HOLD_S},
    "items[*].in": {"key": "in", "type": "int", "default": 0},
    "items[*].out": {"key": "out", "type": "int", "default": None},
    "joints.*": {"key": "seconds", "type": "float", "default": None},
}
"""The settings of the plan that a hand changes, by the keys registry/ranges.py and registry/affects.py use."""


# ------------------------------------------------------------------ the rules that need no file


def count_at(n: float, rate: float, fps: float) -> int:
    """How many frames n frames at `rate` become at `fps`; a photo's hold is n seconds at the rate 1. The line is
    join_clips.py's own, in its order and in plain floats: exact fractions give another count in some places
    (e_b5a_join_script.md). tests/integration/test_sequence_script.py compares the two over whole joins."""
    return max(1, math.floor(n * fps / rate + 0.5))


def joint_id(a: str, b: str) -> str:
    return f"{a}-{b}"


def neighbours(items: list[dict[str, Any]]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    """The joints of a list of items: (id, the item before, the item after)."""
    return [(joint_id(a["id"], b["id"]), a, b) for a, b in itertools.pairwise(items)]


def next_item_id(taken: set[str]) -> str:
    return f"i{1 + max((int(i[1:]) for i in taken if ID_RE.fullmatch(i)), default=0)}"


def _number(v: Any, low: float, high: float) -> bool:
    return isinstance(v, int | float) and not isinstance(v, bool) and low <= v <= high


def _frame(v: Any) -> bool:
    return v is None or (isinstance(v, int) and not isinstance(v, bool) and v >= 0)


KEYS = {
    "photo": {"id", "kind", "path", "sha256", "hold_s"},
    "clip": {"id", "kind", "path", "sha256", "in", "out"},
}


def sequence_problems(plan: Any) -> list[tuple[str, str]]:
    """What is wrong with a sequence plan, as (a JSON pointer, a sentence); empty when it is sound. How many frames a clip
    holds is not known here (jobs/sequence.py `plan_faults` adds that)."""
    if not isinstance(plan, dict):
        return [("", "a sequence is a JSON object")]
    out: list[tuple[str, str]] = []
    odd = sorted(set(plan) - {"canvas", "items", "joints", "provenance", "title", "seq"})
    if odd:
        out.append((f"/{odd[0]}", f"a sequence has no {odd[0]!r}"))
    items = plan.get("items")
    if not isinstance(items, list) or not items:
        return [*out, ("/items", "a sequence holds one photo or clip, or more")]
    for i, it in enumerate(items):
        out += _item_problems(f"/items/{i}", it)
    if out:
        return out
    ids = [it["id"] for it in items]
    if len(set(ids)) < len(ids):
        out.append(("/items", "two items of the sequence have one id"))
    canvas = plan.get("canvas")
    like = canvas.get("like") if isinstance(canvas, dict) and not set(canvas) - {"like"} else "?"
    if like is not None and not (isinstance(like, str) and ID_RE.fullmatch(like)):
        out.append(("/canvas", "the shape is taken from one item, named by its id, or from the first clip"))
    return out + _joint_problems(plan.get("joints"))


def _item_problems(ptr: str, it: Any) -> list[tuple[str, str]]:
    kind = it.get("kind") if isinstance(it, dict) else None
    if kind not in KEYS:
        return [(ptr, "an item is a photo or a clip")]
    odd = sorted(set(it) - KEYS[kind])
    if odd:
        return [(f"{ptr}/{odd[0]}", f"a {kind} has no {odd[0]!r}")]
    if not isinstance(it.get("id"), str) or not ID_RE.fullmatch(it["id"]):
        return [(f"{ptr}/id", "an item's id is i and a number, such as i1")]
    if not all(isinstance(it.get(k), str) and it[k] for k in ("path", "sha256")):
        return [(ptr, "an item names its file and the file's sha256")]
    if kind == "photo":
        held = it.get("hold_s", HOLD_S)
        ok = _number(held, 0.04, HOLD_MAX_S)
        return [] if ok else [(f"{ptr}/hold_s", f"a photo stands for 0.04 to {HOLD_MAX_S:g} seconds, not {held}")]
    bad = [k for k in ("in", "out") if not _frame(it.get(k))]
    if bad:
        return [(f"{ptr}/{bad[0]}", f"a clip is trimmed to a whole frame, from 0 up, not to {it[bad[0]]}")]
    if it.get("out") is not None and it["out"] <= (it.get("in") or 0):
        return [(f"{ptr}/out", "a clip shows one frame or more: its end lies after its start")]
    return []


def _joint_problems(joints: Any) -> list[tuple[str, str]]:
    if not isinstance(joints, dict):
        return [("/joints", "the lengths of the joints stand by the joint's name, such as i1-i2")]
    bad = [k for k in joints if not JOINT_RE.fullmatch(k)]
    if bad:
        return [(f"/joints/{bad[0]}", f"a joint is named after its two items, such as i1-i2, not {bad[0]!r}")]
    why = f"a transition takes 0.1 to {SECONDS_MAX:g} seconds, and 0 is a plain cut"
    return [
        (f"/joints/{k}", why)
        for k, s in joints.items()
        if not (_number(s, 0, 0) or _number(s, SECONDS_MIN, SECONDS_MAX))
    ]


def validate_sequence_plan(plan: Any) -> None:
    """Raises on the first problem: the check every saved plan passes (jobs/plans.py VALIDATORS)."""
    found = sequence_problems(plan)
    if found:
        raise StudioError(f"{found[0][1]} ({found[0][0] or '/'})", 400)
