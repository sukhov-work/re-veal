"""What a director plan's concept says of a setting: its value while the `--set` table leaves it alone.

scripts/research/director_render.py is the authority. jobs/changes.py `set_default` answers the same question for the
strict check; the registry stands below the jobs layer and cannot call it, so tests/test_recipes.py holds the two
against each other on every key the recipes, the rulings and the fault table use."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from reveal_studio.fs import Json
from reveal_studio.registry.director import GLOBAL_KEYS, SKY_KEYS, TRANSFORM_KEYS


def dig(obj: Any, dotted: str) -> Any:
    """The value at a dotted path of nested objects, or None."""
    for k in dotted.split("."):
        obj = obj.get(k) if isinstance(obj, dict) else None
    return obj


def concept_in(state: Json) -> Json | None:
    """The concept a director render of this state reads: the named one, else the plan's first."""
    concepts = [c for c in (state.get("plan") or {}).get("concepts") or [] if isinstance(c, dict)]
    name = ((state.get("knobs") or {}).get("render") or {}).get("concept")
    return next((c for c in concepts if name and c.get("id") == name), next(iter(concepts), None))


def row_of(key: str) -> Json:
    """The `--set` table's row of a top-level or a sky key; empty for a beat's key."""
    sky = key.startswith("sky.")
    return (SKY_KEYS.get(key.removeprefix("sky.")) if sky else GLOBAL_KEYS.get(key)) or {}


def given_in(concept: Json, key: str) -> bool:
    """Whether the plan itself writes the value of a top-level or a sky key."""
    path = row_of(key).get("plan_path")
    return bool(path) and dig(concept, str(path)) is not None


def _first(concept: Json, *paths: str, default: Any = None) -> Any:
    """The value at the first of the paths that the concept holds."""
    return next((v for v in (dig(concept, p) for p in paths) if v is not None), default)


def _key_window(c: Json) -> list[Any]:
    given = dig(c, "container.params.sky.key_window")
    ends = [_first(c, "params.key_start", default=0.0), _first(c, "params.key_end", default=0.45)]
    return given if isinstance(given, list) else ends


OWN: dict[str, Callable[[Json], Any]] = {
    "motion": lambda c: _first(c, "motion.kind", default="legacy"),
    "guard": lambda c: bool(_first(c, "reveal.guard", default=dig(c, "motion.kind") == "continuous")),
    "parallax_gain_A": lambda c: _first(c, "pullback.parallax.gain_A", "pullback.parallax.gain", default=0.3),
    "parallax_push": lambda c: _first(
        c, "pullback.parallax.push", default=2.5 if dig(c, "container.kind") in ("quad", "rect") else 0.0
    ),
    "end_scale": lambda c: _first(c, "pullback.params.end_scale", "params.end_scale"),
    "reflect": lambda c: _first(c, "container.params.reflect", "container.spec.reflect", default=0.18),
    "sky.key_window": _key_window,
    "sky.key_band": lambda c: _first(c, "container.params.sky.key_band", "params.key_band", default=0.1),
}
"""The keys that follow a rule of their own in director_render.py."""


def own_value(concept: Json, key: str) -> Any:
    """A `--set` key's value while nobody sets it: the plan's own, else the renderer's default."""
    if key in OWN:
        return OWN[key](concept)
    head, _, rest = key.partition(".")
    beat = next((t for t in concept.get("transforms") or [] if t.get("name") == head), None)
    if beat is not None:
        held = beat if rest in ("window", "mix") else beat.get("params") or {}
        row = TRANSFORM_KEYS.get(rest) or {}
        return held.get(rest, (row.get("kinds") or {}).get(str(beat.get("by"))))
    return dig(concept, str(row_of(key)["plan_path"])) if given_in(concept, key) else row_of(key).get("default")


def beats(concept: Json) -> list[Json]:
    """The concept's transforms without the colour lead and the holds, which nobody reads as a beat."""
    return [t for t in concept.get("transforms") or [] if t.get("by") not in ("colour", "hold")]
