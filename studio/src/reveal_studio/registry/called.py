"""What a setting is called in a sentence: the words a proposal's card shows in place of a bare key (2026-12-27).

A name is the first clause of the setting's own hint, "The clip's length in seconds; seconds times fps ..." being "the
clip's length in seconds". NAMED holds the names of the settings whose hint starts with a value, a condition or a whole
sentence. Both are keyed by the hint's key: `knob.<flow>.<stage>.<key>`, a plan entry's `hint`, a `--set` row's `hint`.
The director's request carries the same names (jobs/targets.py), so what Claude writes and what the card shows agree.
"""

from __future__ import annotations

import re

from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import stage_def
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.schema import GROUPS, PLAN_SCHEMA, Entry, element_groups, entry_for

LONGEST = 60
"""The characters of a name on a card; a longer first clause needs a row in NAMED."""

NAMED: dict[str, str] = {
    # a pair's render
    "knob.pair.render.preset": "the preset, the kind of transition",
    "knob.pair.render.color": "how strongly the colours change on the way",
    "knob.pair.render.name": "the clip's name",
    "knob.pair.render.warp": "how gently the movement starts and stops",
    "knob.pair.render.canvas": "the clip's shape",
    "knob.pair.render.anchors": "the matched points",
    "knob.pair.render.anchor_falloff": "how far from the frame's edge a point's pull fades",
    "knob.pair.render.force_class": "the pair's class, one scene or two",
    "knob.pair.render.camera": "the camera's move on two different scenes",
    "knob.pair.render.zoom": "the camera's zoom on two different scenes",
    "knob.pair.render.max_long": "the full render's long side",
    # a review page, the same four fields in every flow
    "knob.pair.page.title": "the page's title",
    "knob.pair.page.intro": "the text under the title",
    "knob.pair.page.footer": "the line at the end",
    "knob.pair.page.variants": "the clips on the page",
    "knob.loop.page.title": "the page's title",
    "knob.loop.page.intro": "the text under the title",
    "knob.loop.page.footer": "the line at the end",
    "knob.loop.page.variants": "the clips on the page",
    "knob.director.page.head": "an HTML file under the title",
    "knob.director.page.keyframes": "the list of the generated stills",
    # a loop
    "knob.loop.probe.long": "the size the in-betweens are tried at",
    "knob.loop.probe.pairs": "the stills whose in-betweens are tried",
    "knob.loop.render.plan": "the plan",
    "knob.loop.render.name": "the clip's name",
    "knob.loop.render.draft": "the draft's long side",
    "knob.loop.measure.render": "the clip that is measured",
    "knob.loop.measure.windows": "the boxes that are measured",
    "knob.loop.measure.ref": "the frame the boxes are read from",
    "knob.loop.registration.long": "the size the stills are lined up at",
    "knob.loop.registration.ref": "the still the others are lined up to",
    "knob.loop.registration.cut": "the stills joined by a cut",
    "knob.loop.registration.bg_depth": "how much of the far part the line-up reads",
    "knob.loop.registration.min_inliers": "how many matched points a still needs",
    "knob.loop.registration.ecc_refine": "a second, finer line-up on the far part",
    "knob.loop.registration.depth_maps": "the depth maps",
    "knob.loop.registration.lock_window": "the box that must not move",
    "knob.loop.registration.windows": "the boxes that are measured",
    "knob.loop.render.fps": "frames per second",
    # a directed clip
    "knob.director.render.concept": "the plan's idea that is rendered",
    "knob.director.render.name": "the clip's tag",
    "knob.director.render.draft": "the draft's long side",
    "knob.director.render.max_long": "the full render's long side",
    "knob.director.render.fps": "frames per second",
    "knob.director.render.set": "the changed settings",
    "knob.director.resolve.concept": "the plan's idea that is checked",
    "knob.director.resolve.max_long": "the long side it is checked at",
    "knob.director.resolve.set": "the changed settings",
    # a before and after
    "knob.align.align.dx": "sideways",
    "knob.align.align.dy": "up or down",
    "knob.align.align.rot": "rotate",
    "knob.align.align.scale": "size",
    "knob.align.align.kh": "lean left or right",
    "knob.align.align.kv": "lean back or forward",
    "knob.align.align.exposure": "match the light",
    "knob.align.render.style": "wipe or fade",
    "knob.align.import_fixture.name": "the pair's name in the catalogue",
    "knob.align.render.name": "the clip's name",
    "knob.align.render.mode": "the match the clip is made from",
    "knob.align.finish.name": "the export's name",
    "knob.align.measure.name": "the export that is measured",
    "knob.align.measure.strip": "the length of a measured strip",
    "knob.align.finish.field": "the width of the field that bends Before",
    "knob.align.finish.win45": "the part the 4:5 clip shows",
    # a sequence
    "knob.sequence.render.name": "the clip's name",
    "knob.sequence.render.draft": "the draft's long side",
    "knob.sequence.render.plan": "the version of the sequence",
    "knob.sequence.render.crf": "how strongly the file is compressed",
    # the loop's plan
    "plan.matte": "how the changed part is found",
    "plan.matte.thr": "how different a pixel must be to count as changed",
    "plan.matte.grow": "how far the changed part is widened",
    "plan.matte.feather": "the soft edge of the changed part",
    "plan.matte.min_share": "the smallest changed part that counts",
    "plan.matte.all": "the whole frame counts as changed",
    "plan.title": "the title",
    "plan.gag": "the idea in one line",
    "plan.timeline.key": "the still that is held",
    "plan.timeline.hold": "the hold's length in frames",
    "plan.timeline.to": "the still it goes to",
    "plan.timeline.n": "the length in frames",
    "plan.timeline.method": "how the frames between are made",
    "plan.timeline.ease": "the pace",
    "plan.timeline.curve": "the pace, drawn by points",
    "plan.timeline.through": "the stills it passes on the way",
    "plan.timeline.weights": "the share of time each still gets",
    "plan.timeline.soft": "how much it slows near a still",
    "plan.timeline.knot_margin": "how close to a still the made frames come",
    "plan.timeline.margin": "how close to a still the made frames come",
    "plan.timeline.local": "the boxes with a pace of their own",
    "plan.timeline.rife_scale": "the scale the flow is read at",
    "plan.timeline.rife_scales": "the scales the flow is read at, per leg",
    "plan.timeline.leg_anchors": "the matched points",
    "plan.timeline.local.box": "the box",
    "plan.timeline.morph.preset": "the morph's kind",
    "plan.timeline.morph.anchors": "the matched points",
    "plan.timeline.morph.falloff": "how fast a matched point lets go",
    "plan.timeline.morph.warp": "how gently the movement starts and stops",
    "plan.timeline.morph.color": "how strongly the colours change on the way",
    "plan.timeline.teleport.out_box": "the box of what goes away",
    "plan.timeline.teleport.in_box": "the box of what arrives",
    "plan.timeline.teleport.mode": "how it goes away",
    "plan.timeline.teleport.span": "how long the squeeze takes",
    "plan.timeline.teleport.glow": "the glow of the squeeze",
    "plan.timeline.teleport.box_thr": "how different a pixel in the box must be to move",
    "plan.timeline.rewind.from": "the frame it plays back from",
    "plan.timeline.rewind.stride": "how many frames it skips on the way back",
    "plan.timeline.snap.blur_frac": "the length of the blur",
    "plan.timeline.slide.mode": "fly or dissolve",
    "plan.timeline.slide.window": "when the flight starts and ends",
    "plan.timeline.slide.window_out": "when the person fades out",
    "plan.timeline.slide.window_in": "when the person fades in",
    "plan.timeline.slide.slide_ease": "the pace of the flight",
    "plan.timeline.slide.blur": "the blur of the flight",
    "plan.timeline.slide.blur_k": "how strong the flight's blur is",
    "plan.timeline.slide.floor_y": "the row where the floor begins",
    "plan.timeline.slide.donor_box_b": "the box the empty spot is filled from",
    "plan.timeline.rise.ghoul_box": "the box of the person who rises",
    "plan.timeline.rise.man_box": "the box of the person in front",
    "plan.timeline.rise.direction": "up or down",
    "plan.timeline.rise.window": "when the rise starts and ends",
    "plan.timeline.rise.floor_y": "the row where the floor begins",
    "plan.timeline.rise.man_box_other": "the box of the person in front on the other still",
    "plan.timeline.slices.families": "one or two sets of bands",
    "plan.timeline.slices.width2": "the width of the second set of bands",
    "plan.timeline.slices.slide": "the way the cards slide",
    "plan.timeline.slices.travel": "how far the cards travel",
    "plan.timeline.slices.wrap": "whether a card comes round again",
    "plan.timeline.slices.ramp": "how long a band takes to appear",
    "plan.timeline.slices.lattice_axis": "the axis of the lattice",
    "plan.timeline.slices.period": "the frames between two changes of a card",
    "plan.timeline.slices.shadow": "the shadow under a card's edge",
    "plan.timeline.sheets.motion": "the way the sheets move",
    "plan.timeline.sheets.valid_feather": "the soft edge of a carried picture",
    "plan.timeline.sheets.overlap_alpha": "how solid the front sheet is over the back one",
    "plan.timeline.sheets.shadow": "the shadow ahead of the front sheet",
    "plan.timeline.sheets.shadow_from": "the sheet that casts the shadow",
    "plan.timeline.sheets.parallax": "how much near things move more than far ones",
    "plan.timeline.sheets.edge_depth": "how far the wipe's edge bends with the depth",
    "plan.timeline.sheets.shutter": "the sheets' motion blur",
    "plan.timeline.sheets.sheet.name": "the sheet's name",
    "plan.timeline.sheets.sheet.side": "the side the sheet comes from",
    "plan.timeline.sheets.sheet.layer": "the depths the sheet covers",
    "plan.timeline.sheets.sheet.layer_y": "the rows the sheet covers",
    "plan.timeline.sheets.object.lead": "how early the object changes before its sheet",
    "plan.timeline.sheets.object.linger": "how long the object stays after its sheet",
    "plan.timeline.sheets.object.seasons": "the stills that show the object",
    "plan.timeline.repaint.overlap": "how far the steps of the repaint overlap",
    "plan.timeline.repaint.zone_erode": "how far the repainted zone is narrowed",
    "plan.effects.kind": "the effect's kind",
    "plan.effects.breath.z": "how far the breath pushes in",
    "plan.effects.breath.cx": "the breath's centre, left to right",
    "plan.effects.breath.cy": "the breath's centre, top to bottom",
    "plan.effects.breath.depth_k": "how much the breath follows the depth",
    "plan.effects.breath.ref_at": "the point that keeps its place in the breath",
    "plan.effects.breath.sigma": "the blur of the depth",
    "plan.effects.parallax.amp": "how far the sway goes",
    "plan.effects.parallax.ref": "the depth that keeps its place in the sway",
    "plan.effects.parallax.ref_at": "the point that keeps its place in the sway",
    "plan.effects.parallax.dir": "the direction of the sway",
    "plan.effects.parallax.shape": "the wave of the sway",
    "plan.effects.parallax.dir2": "the second direction of the sway",
    "plan.effects.glow.thr": "how bright a pixel must be to glow",
    # the director's --set table
    "set.motion": "the motion model",
    "set.guard": "photo B stays hidden until its beat arrives",
    "set.end_scale": "how small photo A ends",
    "set.front_ids": "the things that always stand in front",
    "set.cont_feather": "the soft edge of the frame photo A sits in",
    "set.parallax_sources": "the photos whose near things move more",
    "set.parallax_gain": "how much near things move more than far ones",
    "set.parallax_gain_A": "how much near things of photo A move more",
    "set.parallax_blur": "the blur of the depth",
    "set.parallax_A_elements": "the things of photo A that move by depth",
    "set.parallax_push": "how far outside the frame the front starts",
    "set.push_floor": "the least depth the front's move counts with",
    "set.front_in": "when the front of photo B has faded in",
    "set.front_margin": "how much nearer a thing must be to stand in front",
    "set.front_hole_max": "the largest hole that is filled in the front",
    "set.plate_fill": "how the place behind the front is filled",
    "set.front_per_element": "one layer for each thing in front",
    "set.plate": "the filled place under a thing that leaves",
    "set.key_end": "when photo A's sky is gone",
    "set.reflect": "how strong the glass reflects",
    "set.end_window": "when the end effect starts and ends",
    "set.end_kind": "the order in which photo B takes over",
    "set.end_band": "how soft the end effect is",
    "set.end_radius_px": "the radius the end effect starts from",
    "set.vacated_first": "photo B shows first where a thing has left",
    "set.sky.radial_end": "how small the sky's window ends",
    "set.sky.radial_width": "how soft the edge of the sky's window is",
    "set.sky.radial_near_at": "when the sky's window reaches the frame's edge",
    "set.sky.radial_end_at": "when the sky's window is at its smallest",
    "set.sky.follow": "how closely the sky's window follows the light",
    "set.sky.follow_power": "how fast the sky's window shrinks with the light",
    "set.sky.band": "where the sky's fade runs",
    "set.sky.inner": "how far from the light the sky's fade starts",
    "set.sky.ring": "what shows in the ring a shrinking light leaves",
    "set.sky.out_from": "how far from the light photo B's sky starts",
    "set.sky.out_at": "when photo B's sky reaches the far corner",
    "set.sky.out_border": "the soft border of photo A's sky",
    "set.sky.key_window": "when photo A's sky gives way",
    "set.sky.key_band": "how soft the change of the sky is",
    "set.sky.stars": "photo B's stars come through first",
    "set.sky.star_window": "when the stars come through",
    "set.tr.window": "when the beat starts and ends",
    "set.tr.mix": "the order in which photo B shows in the beat",
    "set.tr.skip": "the beat is left out",
    "set.tr.plate": "the filled place under the thing",
    "set.tr.hole_reveal": "photo B shows where the thing was",
    "set.tr.hole_from": "when photo B starts to show where the thing was",
    "set.tr.hole_over": "how long photo B takes to show where the thing was",
    "set.tr.a_elements": "the things of photo A the beat moves",
    "set.tr.a_group": "the group of things of photo A the beat moves",
    "set.tr.feather": "the soft edge of the thing",
    "set.tr.strength": "how far the colours change",
    "set.tr.end_radius": "how small the light ends",
    "set.tr.soften": "how soft the light's edge grows",
    "set.tr.profile": "how the light shrinks",
    "set.tr.end_shape": "the shape the light ends in",
    "set.tr.blob_search": "how far round the light its target is looked for",
    "set.tr.blob_frac": "how bright the target's core must be",
    "set.tr.limb_flatten": "how even the light's edge is made",
    "set.tr.rim_in": "where the light's soft rim starts",
    "set.tr.blob_L": "how bright a pixel must be to belong to the light",
    "set.tr.blob_reach": "how far the light's glow is taken along",
    "set.tr.min_L": "how dark a thing in front of the light must be to stay",
    "set.tr.plate_reach": "how far the glow under the light is read",
    "set.tr.fill_in": "how long the filling of the light's dark lines takes",
    "set.tr.width": "how thin the line ends",
    "set.tr.stretch": "how far the line stretches",
    "set.tr.thin_power": "how fast the line thins",
    "set.tr.mass": "whether bright or dark parts lead",
    "set.tr.map": "how the thing is laid onto its target",
    "set.tr.rotate": "the thing turns onto its target's axis",
    "set.tr.iso": "the thing keeps its proportions",
    "set.tr.ot_weight": "how freely the parts of the thing flow",
    "set.tr.ot_grid": "how finely the parts of the thing flow",
    "set.tr.ot_eps": "how smooth the flow of the thing's parts is",
    "set.tr.work_px": "the size the move is computed at",
    "set.tr.grow_matte": "the outline grows toward its target",
    "set.tr.direction": "the direction the thing leaves in",
    "set.tr.fade": "how long the thing fades as it leaves",
    "set.tr.keyframes": "the generated stills between",
    "set.tr.frame": "whose layout the generated stills have",
    "set.tr.lead": "how the thing is carried to its place",
    "set.tr.face_guide": "faces are laid on faces",
    "set.tr.matte_grow": "how far the outline is widened after the move",
    "set.tr.guide": "the first move follows the two boxes",
    "set.tr.damp": "how much an unsure move is held back",
    "set.tr.times": "when each still between is reached",
    "set.tr.arc_floor": "the least time a still move gets",
    "set.tr.reveal_ahead": "photo B may show before the beat arrives",
    "set.tr.arrive": "when photo B may show",
    "set.tr.mix_window": "when the thing turns into its target",
    "set.tr.mix_ramp": "how softly the thing turns into its target",
}

CHOICES: dict[str, str] = {
    # how B replaces A at the end of a directed clip
    "luma_reveal": "the bright parts of A first",
    "edge_reveal": "from the rim inward",
    "b_luma_reveal": "the bright parts of B first",
    "radial_reveal": "the far parts first",
    "b_blob": "on the bright spot of B",
    # what remains of A's sky
    "radial_out": "B grows outward from the light",
}
"""The words for the values of a list that are the script's own names. A value that is a plain word needs no row; one with
an underscore does (a test)."""


def first_clause(text: str) -> str:
    """The words of a sentence up to its first stop, its first letter in lower case."""
    clause = re.split(r"[;:,(.\[]", text)[0].strip()
    return re.sub(r"^[A-Z](?=[a-z])", lambda m: m.group(0).lower(), clause)


def called(hint: str, what: str = "") -> str:
    """The name of a setting by its hint's key; `what` is the sentence of a knob, which has no row of its own."""
    return NAMED.get(hint) or first_clause(what or str((HINTS.get(hint) or {}).get("what") or hint))


def called_knob(flow: str, stage: str, key: str) -> str:
    what = next((k["what"] for k in stage_def(flow, stage)["knobs"] if k["key"] == key), key)
    return called(f"knob.{flow}.{stage}.{key}", what)


def called_entry(e: Entry) -> str:
    return called(e["hint"])


def called_set(key: str) -> str:
    """A `--set` key: `sky.key_band`, `end_band`, or a beat's own key, `<beat>.window` or `<beat>.window[1]`."""
    bare, _, index = key.partition("[")
    head, dot, rest = bare.partition(".")
    named = {r["set_key"]: r for r in SET_KEYS}
    row = named.get(bare) or named.get(f"<name>.{rest}")
    if row is None:
        return bare
    ends = {"0]": ", the start", "1]": ", the end"}
    beat = "" if not dot or head == "sky" else f"{head.replace('_', ' ')}: "
    return beat + called(row["hint"]) + ends.get(index, "")


def place_of(plan: object, toks: list[str]) -> tuple[list[str], str]:
    """The schema groups of a loop plan's object at a pointer's parent, and that object in words: "leg 1, still 0 to
    still 2"."""
    if len(toks) < 2 or toks[0] not in ("timeline", "effects") or not isinstance(plan, dict):
        return ["matte"] if toks[:1] == ["matte"] and len(toks) > 1 else ["plan"], ""
    rows = plan.get(toks[0])
    if not isinstance(rows, list) or not toks[1].isdecimal() or int(toks[1]) >= len(rows):
        return [], f"step {toks[1]}"
    i, el = int(toks[1]), rows[int(toks[1])]
    if not isinstance(el, dict):
        return [], f"step {i}"
    groups = element_groups(toks[0], el, ["plan"])
    if toks[0] == "effects":
        return groups, f"the effect {el.get('kind')}"
    where = f"step {i}, " + (f"to still {el['to']}" if "to" in el else f"the hold on still {el.get('key')}")
    if len(toks) >= 4 and isinstance(el.get(toks[2]), list):  # an item of a step's own list: its boxes, its sheets
        e = entry_for(groups, toks[2])
        return [str(e["item"])] if e and e["item"] in GROUPS else [], where
    return groups, where


def called_plan(plan: object, toks: list[str]) -> str:
    """A pointer into a loop plan in words: "step 1, to still 1: the length in frames"."""
    if not toks:
        return "the whole plan"
    if len(toks) == 1 and toks[0] in ("timeline", "effects"):
        return {"timeline": "the steps of the clip", "effects": "the effects"}[toks[0]]
    groups, where = place_of(plan, toks)
    if len(toks) == 2 and where:
        return where
    e = entry_for(groups, toks[-1])
    name = called_entry(e) if e else toks[-1].replace("_", " ")
    return f"{where}: {name}" if where else name


def unnamed() -> list[str]:
    """The settings whose first clause is no name: too long, a bare key, one of the values, or the code's own words. Each
    needs a row in NAMED (a test)."""
    rows = [(e["hint"], e["key"], e["choices"]) for e in PLAN_SCHEMA]
    rows += [(r["hint"], r["key"], r["choices"]) for r in SET_KEYS if not r["readonly"]]
    out = []
    for hint, key, choices in rows:
        name = called(hint)
        odd = name in (key, *(choices or [])) or "_" in name or "params" in name or "only" in name.split()[-1:]
        if odd or not 4 <= len(name) <= LONGEST:
            out.append(f"{hint}: {name}")
    return out
