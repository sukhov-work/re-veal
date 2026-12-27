"""A first director plan from his marks, by rule and without a model (2026-12-27).

Two of the director's techniques are decided by the marks alone, and he accepted a clip of each on 2026-10-20:

- through the window (`mismatch_3`): a mark on photo B becomes his mark over most of photo A. Photo A sits in that part
  of photo B at the start; the camera pulls back out of it.
- light onto light (`mismatch_4`): a bright disc in a mark on photo A becomes the bright disc in its partner on photo B.

`decide` reads tables.json (scripts/research/marks_to_layers.py: every mark's shape, its light, its place on the pair's
canvas) and answers with a plan in the grammar of scripts/research/plans/SCHEMA.md, or with the reason why the marks do
not decide. It never guesses: every mark the plan leaves out stands in `left` with its reason, and those are the
director's work. No pixel is read here.

The start values are the recipes' own (registry/recipes.py, `start`: the accepted clips' values), with three differences
that marks bring. The first two were measured on 2026-12-27 on the photos of `mismatch_3`:
- The accepted pane changed through one generated still. No still exists here, so the chain runs from A to B directly
  (`params.direct`) over its whole window. He has not seen that look.
- The accepted clip lifted 25 things of photo B in front of the pane and started them outside the frame. With only the
  painted things known, a lone lifted thing arrives late and a smear shows in its place, so it moves with the camera
  (push 0), and only what he marked or what covers a part of the pane is lifted.
- The lights are measured inside his marks, so their radius and luma cuts are this pair's, not the accepted one's; and
  without a marked dark band photo B's sky opens outward (`OUTWARD_SKY`).

Every threshold below is PROVISIONAL: it rests on one or two pairs.
"""

from __future__ import annotations

import copy
import math

from reveal_studio.fs import Json
from reveal_studio.registry.recipes import BY_ID

WINDOW, LIGHT = "through_the_window", "light_onto_light"
SURFACE_SHARE = 0.5
"""A mark over this share of photo A counts as the whole photo; marks_to_layers.py calls it a surface."""
PANE_OVERLAP = 0.7
"""How well four corners must cover the mark on B before it is taken for a pane: his painted window reads 0.99, the two
people of the same pair 0.64 and 0.69."""
PANE_SHARE = 0.04
"""The smallest pane, as a share of the picture. Under it the clip would start at more than five times the size."""
ROUND_LEAD = 0.05
"""By how much the circle must cover a mark better than four corners before the mark is taken for a round one."""
IN_PANE = 0.02
"""A painted thing with this share of itself inside the pane stands before it."""
LIGHT_ROUND, LIGHT_CUT, LIGHT_OF_MARK = 0.75, 150, 0.1
"""A light: how round its disc is, the luma it is cut at, and its share of the mark (a lamp somewhere in a mark over the
whole photo is no subject)."""
LIGHT_RATIO = (0.5, 1.25)
"""B's radius over A's. The accepted pair reads 0.85. A light that shrinks to less is another technique."""
DARK_L, BAND_WIDTH = 0.35 * 255, 0.5
"""A dark band: its mean luma, the bound director_render.py uses for a dark mass, and its width as a share of the
picture."""
SQUEEZE = (0.75, 1.35)
"""The pane's shape against the photo's: outside this the note says how far photo A is squeezed."""

NO_STILL = (
    "No generated still is used. The pane changes by a direct chain from photo A to photo B over its whole window. "
    "The clips you accepted on 2026-10-20 passed through one generated still; you have not seen this look yet."
)
NO_STILL_LIGHT = "No generated still is used, as in the clip you accepted on 2026-10-20."
OUTWARD_SKY = (
    "You marked no dark band, such as a skyline, that becomes another. So photo B's sky opens from the light outward, "
    "which the clip you accepted on 2026-10-20 did not do; you have not seen this look yet."
)
TITLES = {WINDOW: "through the window", LIGHT: "light onto light"}


def start_values(recipe: str) -> Json:
    """The recipe's start values by their `--set` key; a beat's key names its kind (`<recede>.window`)."""
    start = BY_ID[recipe]["start"]
    return {} if callable(start) else {c["key"]: copy.deepcopy(c["to"]) for c in start}


def _name(m: Json) -> str:
    """A mark as the page names it: his label, else its colour."""
    return str(m.get("label") or f"the {m.get('colour')} mark")


def _pairs(doc: Json) -> list[tuple[Json, Json]]:
    """The marks that say "this becomes that": (the one on photo A, its partner on photo B)."""
    by = {m["mark"]: m for m in doc["marks"]}
    out = []
    for a in doc["marks"]:
        b = by.get(a.get("partner"))
        if b and a["side"] == "A" and b["side"] == "B" and a["meaning"] == b["meaning"] == "becomes":
            out.append((a, b))
    return out


# ------------------------------------------------------------------ the two readings


def is_light(m: Json, canvas: list[int]) -> bool:
    """Whether a mark holds a bright disc that is its subject."""
    li = m.get("light")
    if not li:
        return False
    area = math.pi * float(li["radius"]) ** 2
    mark = float(m["share"]) * canvas[0] * canvas[1]
    return li["roundness"] >= LIGHT_ROUND and li["cut_L"] >= LIGHT_CUT and area >= LIGHT_OF_MARK * mark


def pane_problem(a: Json, b: Json, canvas: list[int]) -> str | None:
    """Why a pair is no "photo A inside a part of photo B"; None when it is one."""
    if a["share"] < SURFACE_SHARE:
        share = round(100 * float(a["share"]))
        return f"{_name(a)} covers {share} % of photo A; a window needs a mark over half of it or more"
    fit = b["fit"]
    quad = fit.get("quad")
    if quad is None or max(quad["overlap"], fit["disc"]["overlap"]) < PANE_OVERLAP:
        return f"{_name(b)} on photo B has no four sides that photo A could fill"
    if fit["disc"]["overlap"] > quad["overlap"] + ROUND_LEAD:
        return f"{_name(b)} on photo B is round, and a pane has four corners"
    if _area(quad["points"]) < PANE_SHARE * canvas[0] * canvas[1]:
        return f"{_name(b)} on photo B is too small to hold photo A"
    return None


def _why_not(a: Json, b: Json, canvas: list[int], wanted: str | None = None) -> str:
    """Why a pair decides nothing: a light with no light to land on, else no pane. `wanted` is the recipe he pressed:
    the reason then speaks of what that one needs, and of no other (the critique of 2026-12-27, finding 4)."""
    lit = [is_light(a, canvas), is_light(b, canvas)]
    if wanted == LIGHT and not any(lit):
        both = f"neither {_name(a)} on photo A nor {_name(b)} on photo B"
        return f"{both} holds a bright round light: paint close round it"
    if lit[0] != lit[1]:
        bright, dark = ((a, "A"), (b, "B")) if lit[0] else ((b, "B"), (a, "A"))
        return (
            f"{_name(bright[0])} on photo {bright[1]} is a bright disc, and {_name(dark[0])} on photo {dark[1]} is "
            "none: paint close round the light"
        )
    return str(pane_problem(a, b, canvas))


def _area(q: list[list[float]]) -> float:
    n = len(q)
    return 0.5 * abs(sum(q[i][0] * q[(i + 1) % n][1] - q[(i + 1) % n][0] * q[i][1] for i in range(n)))


def _is_band(m: Json, canvas: list[int]) -> bool:
    x0, _, x1, _ = m["box"]
    return bool(m["mean_L"] < DARK_L and x1 - x0 >= BAND_WIDTH * canvas[0])


# ------------------------------------------------------------------ the two concepts


def window_concept(doc: Json, a: Json, b: Json) -> tuple[Json, list[str], list[str]]:
    """Photo A in the pane: the concept, the marks it uses beside the pair, and what he should know."""
    w, h = doc["canvas"]
    v = start_values(WINDOW)
    quad = b["fit"]["quad"]["points"]
    before = [
        m
        for m in doc["marks"]
        if m["side"] == "B"
        and m["mark"] != b["mark"]
        and (m["meaning"] == "stays in front" or (m.get("inside") or {}).get(b["mark"], 0) >= IN_PANE)
    ]
    spec: Json = {"points": quad, "front_ids": sorted(m["element"] for m in before), "front_margin": v["front_margin"]}
    full_table = bool(doc["tables"]["B"]["base"])
    if not full_table:
        spec["front_groups"] = []  # only what he marked: a painted table knows nothing of the rest of photo B
    x0, y0, x1, y1 = b["fit"]["rect"]["box"]
    notes = []
    shape = (math.dist(quad[0], quad[1]) + math.dist(quad[3], quad[2])) / max(
        1.0, math.dist(quad[1], quad[2]) + math.dist(quad[0], quad[3])
    )
    squeeze = shape / (w / h)
    if not SQUEEZE[0] <= squeeze <= SQUEEZE[1]:
        way = "narrower" if squeeze < 1 else "wider"
        notes.append(f"Photo A ends {way} in the pane than it is: {squeeze:.2f} times its own shape.")
    if not full_table and not before:
        notes.append("Nothing of photo B stands before the pane. Mark what should, and give it 'stays in front'.")
    concept = {
        "id": "c1",
        "rank": 1,
        "idea": f"The camera pulls back out of photo A until it sits in {_name(b)} on photo B, then the pane becomes "
        "what photo B shows there.",
        "motion": {"kind": "continuous", "edge": 0.35, "overlap": 0.1},
        "reveal": {"guard": True},
        "container": {
            "in": "B",
            "kind": "quad",
            "spec": spec,
            "rim": "glass",
            "params": {"reflect": v["reflect"], "feather_px": v["cont_feather"]},
        },
        "anchors": [
            {
                "a": {"kind": "box", "box": [0, 0, w - 1, h - 1]},
                "b": {"kind": "box", "box": [x0, y0, x1, y1]},
                "how": f"The whole of photo A goes onto the four corners fitted to {_name(b)}, which cover "
                f"{round(100 * b['fit']['quad']['overlap'])} % of your mark.",
            }
        ],
        "pullback": {
            "ease": "smootherstep",
            "parallax": {
                "kind": "depth",
                "gain": v["parallax_gain"],
                "gain_A": v["parallax_gain_A"],
                "push": v["parallax_push"] if full_table else 0.0,
            },
            "params": {},
        },
        "transforms": [
            {
                "name": "pane_becomes_view",
                "a": {"kind": "all"},
                "b": None,
                "by": "keyframe_chain",
                "window": v["<keyframe_chain>.window"],
                "mix": "none",
                "params": {"keyframes": [], "frame": "A", "direct": True},
                "note": NO_STILL,
            }
        ],
        "end_effect": _end(v),
        "helper": None,
        "knobs": [
            {
                "name": "pane_becomes_view.window[0]",
                "range": [0.2, 0.5],
                "default": v["<keyframe_chain>.window"][0],
                "what": "When the pane starts to change; later leaves photo A whole in the pane for longer.",
            },
            {
                "name": "container.params.feather_px",
                "range": [1, 40],
                "default": v["cont_feather"],
                "what": "How soft the pane's edge is, in px of the clip.",
            },
            {
                "name": "container.params.reflect",
                "range": [0.0, 0.35],
                "default": v["reflect"],
                "what": "How much of photo B's glass shows over photo A in the pane.",
            },
        ],
        "risk": "The change inside the pane is a declared dissolve: photo A and photo B stand over each other in it "
        "for about a third of the clip.",
    }
    return concept, [m["mark"] for m in before], notes


def _end(v: Json) -> Json:
    return {"kind": v["end_kind"], "window": v["end_window"], "params": {"band": v["end_band"]}}


def light_concept(doc: Json, a: Json, b: Json, band: tuple[Json, Json] | None) -> Json:
    """The disc of photo A lands on the disc of photo B; the dark band of the two photos moves with it when he marked
    one."""
    w, h = doc["canvas"]
    v, la, lb = start_values(LIGHT), a["light"], b["light"]
    ra, rb = float(la["radius"]), float(lb["radius"])

    def around(li: Json, reach: float) -> list[int]:
        cx, cy, r = li["center"][0], li["center"][1], max(12.0, reach * li["radius"])
        return [round(max(0, cx - r)), round(max(0, cy - r)), round(min(w, cx + r)), round(min(h, cy + r))]

    disc_a = {"kind": "circle_fit", "box": around(la, 2.0), "min_L": la["cut_L"]}
    frac = round(lb["cut_L"] / max(1.0, lb["peak_L"]), 3)
    disc_b = {"kind": "bright_disc", "box": around(lb, 2.4), "frac": frac}
    scale = round(rb / ra, 3)
    depth: Json = {"kind": "depth", "gain": v["parallax_gain"], "gain_A": v["parallax_gain_A"]}
    transforms: list[Json] = [
        {
            "name": "colours_move",
            "a": {"kind": "all"},
            "b": {"kind": "box", "box": [0, 0, w, h]},
            "by": "colour",
            "window": v["<colour>.window"],
            "mix": "none",
            "params": {},
            "note": "A lead, not a beat: photo A's colours move toward photo B's from the first frame.",
        }
    ]
    if band:
        ids_a, ids_b = [band[0]["element"]], [band[1]["element"]]
        transforms.append(
            {
                "name": "band_onto_band",
                "a": {"kind": "element", "ids": ids_a},
                "b": {"kind": "element", "ids": ids_b},
                "by": "morph_to",
                "window": v["<morph_to>.window"],
                "mix": "edge",
                "params": {"map": "box", "mass": "dark"},
                "note": f"{_name(band[0])} becomes {_name(band[1])}: a dark band onto a dark band.",
            }
        )
    transforms.append(
        {
            "name": "light_onto_light",
            "a": disc_a,
            "b": disc_b,
            "by": "recede",
            "window": v["<recede>.window"],
            "mix": "luma",
            "params": {
                "end_radius": rb,
                "soften": 0.0,
                "end_shape": v["<recede>.end_shape"],
                "blob_frac": frac,
                "blob_L": la["cut_L"],
                "profile": "linear",
                "mix_window": [0.6, 0.95],
                "reveal_ahead": True,
            },
            "note": f"Measured inside your two marks: radius {ra:g} px on photo A and {rb:g} px on photo B, cut at "
            f"luma {la['cut_L']} and {lb['cut_L']}.",
        }
    )
    sky: Json = {"stars": False, "key_window": v["sky.key_window"], "key_band": v["sky.key_band"]}
    sky.update(radial_near_at=0.2, radial_end_at=0.9)
    if band:
        sky.update(shape="radial", radial_end=1.6, radial_width=0.35)
    else:
        # measured on the accepted pair at 480 px without its band (2026-12-27): under the accepted sky a disc of photo
        # A stays round the light with pieces of its city in it (ring depth 7.2, 6 jumps); outward 0.0 and none
        sky.update(shape="radial_out", radial_width=0.6)
    return {
        "id": "c1",
        "rank": 1,
        "idea": f"{_name(a)} on photo A settles onto {_name(b)} on photo B while the camera draws back a little, and "
        "the rest of photo A gives way to photo B round it.",
        "motion": {"kind": "continuous", "edge": 0.35, "overlap": 0.1},
        "reveal": {"guard": True, "ramp": 0.08, "band": 0.01},
        "container": {
            "in": "B",
            "kind": "disc",
            "spec": {"center": lb["center"], "radius": rb},
            "rim": "soft",
            "params": {"sky": sky},
        },
        "anchors": [
            {"a": disc_a, "b": disc_b, "how": f"Light on light; the camera ends at {scale:g} times, the radii's ratio."}
        ],
        # A's depth moves the marked band alone: over a whole sky it drew vertical stripes (his grade of 2026-10-17)
        "pullback": {
            "ease": "smootherstep",
            "parallax": {**depth, **({"a_elements": [band[0]["element"]]} if band else {"sources": ["B"]})},
            "params": {"end_scale": scale},
        },
        "transforms": transforms,
        "end_effect": _end(v),
        "helper": None,
        "knobs": [
            {
                "name": "pullback.params.end_scale",
                "range": [round(scale * 0.92, 3), round(scale * 1.08, 3)],
                "default": scale,
                "what": "How small photo A ends; the default lands the light on the light by its radius.",
            },
            {
                "name": "light_onto_light.window[0]",
                "range": [0.1, 0.4],
                "default": v["<recede>.window"][0],
                "what": "When the light starts to settle; earlier opens photo B's sky sooner.",
            },
        ],
        "risk": "Photo A's sky gives way to photo B's along a circle round the light. Two skies far apart in colour "
        "read as a crossfade there.",
    }


# ------------------------------------------------------------------ the decision


def _why_left(m: Json) -> str:
    if m["meaning"] == "stays in front":
        if m["side"] == "A":
            return "only a thing of photo B can stand in front"
        return "nothing passes behind a light, so nothing can stand in front of it"
    if m["group"] == "person" and m.get("partner"):
        return "a person onto a person needs the director: every morph of one was turned down"
    if m.get("partner"):
        return "this pair needs the director: the rule holds one idea at a time"
    return "it has no partner on the other photo"


def _answer(doc: Json, recipe: str, why: str, concept: Json, used: list[str], notes: list[str]) -> Json:
    words = NO_STILL if recipe == WINDOW else NO_STILL_LIGHT
    left = [{"mark": m["mark"], "name": _name(m), "why": _why_left(m)} for m in doc["marks"] if m["mark"] not in used]
    names = {s: ", ".join(_name(m) for m in doc["marks"] if m["side"] == s) for s in ("A", "B")}
    plan: Json = {
        "pair": doc["pair"],
        # director_page.py prints every one of these four keys
        "planner": {
            "model": "none: a rule of the studio (jobs/marks_plan.py)",
            "temperature": 0,
            "prompt_sha256": str(doc.get("marks_sha256") or ""),
            "brief": "your marks",
        },
        "reading": {"a": f"Your marks: {names['A']}.", "b": f"Your marks: {names['B']}."},
        "relation": "unrelated",
        "rule": {
            "recipe": recipe,
            "why": why,
            "used": used,
            "left": left,
            "notes": notes,
            "marks_sha256": doc.get("marks_sha256"),
        },
        "concepts": [concept],
    }
    return {
        "recipe": recipe,
        "title": TITLES[recipe],
        "why": why,
        "used": used,
        "left": left,
        "notes": notes,
        "words": words,
        "plan": plan,
    }


def _undecided(reason: str) -> Json:
    return {
        "recipe": None,
        "title": None,
        "why": reason,
        "used": [],
        "left": [],
        "notes": [],
        "words": "",
        "plan": None,
    }


def decide(doc: Json, wanted: str | None = None) -> Json:
    """{recipe, title, why, used, left, notes, words, plan}: the plan the marks decide, or `plan` None with the reason
    in `why`. `doc` is tables.json as marks_to_layers.py writes it. What the marks hold is measured there, in the
    photos: a label is not asked for, and `wanted`, the recipe he pressed, changes the reason alone."""
    canvas = [int(v) for v in doc["canvas"]]
    pairs = _pairs(doc)
    if not pairs:
        return _undecided("no mark on photo A has a partner of the same colour on photo B")
    lights = [(a, b) for a, b in pairs if is_light(a, canvas) and is_light(b, canvas)]
    panes = [(a, b) for a, b in pairs if (a, b) not in lights and pane_problem(a, b, canvas) is None]
    if len(lights) + len(panes) > 1:
        what = ", ".join(_name(b) for _, b in lights + panes)
        return _undecided(f"more than one pair could lead the clip ({what}): the director chooses one")
    if lights:
        return _light(doc, lights[0], pairs)
    if panes:
        a, b = panes[0]
        concept, before, notes = window_concept(doc, a, b)
        why = (
            f"{_name(a)} covers {round(100 * float(a['share']))} % of photo A, and four corners cover "
            f"{round(100 * b['fit']['quad']['overlap'])} % of {_name(b)} on photo B."
        )
        return _answer(doc, WINDOW, why, concept, [a["mark"], b["mark"], *before], notes)
    return _undecided("; ".join(_why_not(a, b, canvas, wanted) for a, b in pairs))


def _light(doc: Json, pair: tuple[Json, Json], pairs: list[tuple[Json, Json]]) -> Json:
    a, b = pair
    ratio = float(b["light"]["radius"]) / float(a["light"]["radius"])
    if not LIGHT_RATIO[0] <= ratio <= LIGHT_RATIO[1]:
        lo, hi = LIGHT_RATIO
        return _undecided(
            f"the light of photo B is {ratio:.2f} times the one of photo A; the rule holds from {lo:g} to {hi:g}"
        )
    canvas = [int(v) for v in doc["canvas"]]
    band = next(((x, y) for x, y in pairs if x is not a and _is_band(x, canvas) and _is_band(y, canvas)), None)
    concept = light_concept(doc, a, b, band)
    used = [a["mark"], b["mark"], *([band[0]["mark"], band[1]["mark"]] if band else [])]
    why = (
        f"Both marks hold a bright disc: radius {a['light']['radius']:g} px on photo A and "
        f"{b['light']['radius']:g} px on photo B."
    )
    return _answer(doc, LIGHT, why, concept, used, [] if band else [OUTWARD_SKY])
