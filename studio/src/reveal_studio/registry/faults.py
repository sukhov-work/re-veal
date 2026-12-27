"""The fault table: 97 faults that he, a skeptic or a measure named, each with what answered it, and the proposals that
a number on disk can make alone (design note of 2026-12-27, sections 2 and 5).

The rows are section E of `e_recipes_pairs.md` (55, for two photos) and of `e_recipes_loops.md` (42, for several stills);
a row's `source` names the report and the row. Words in double quotes are his, as the report copied them.

A row: {id, flow, fault, who, sign, fix, did, status, source}.
- `sign`: the measure and the bar that show the fault, or null when an eye found it and no file holds it.
- `fix`: change templates in the shape of a proposal's changes, without `from`. `<leg>`, `<sheet>`, `<effect>`, `<c>` stand
  for an index, `<recede>` for the concept's beat of that kind. [] means that no setting of the studio does it.
- `did`: what was changed, in the report's words, cut short.
- `status`: what became of it: in an accepted clip, picked, liked, better, open (no grade), refused, or none known.

`rule_proposals(flow, signals)` runs the rows whose sign is a number on disk (RULES) on the job's newest clip and
returns proposals. The bars: loops.md §6 (a stall is two steps or more under 0.3, a jump three times the mean of its
neighbours); a value he ruled out (registry/rulings.py); a number of the clip he refused or accepted, which `why` then
says. The rule of stalls and jumps flags 4 of the 20 clips on his accepted pages and passes two he refused
(e_recipes_loops.md, result), so a proposal that rests on it has the confidence `low`.
"""

from __future__ import annotations

from typing import TypedDict

from reveal_studio.fs import Json
from reveal_studio.registry.fault_rules import RULES, to_knob, to_plan, to_set, to_technique
from reveal_studio.registry.signals import Signals

__all__ = ["FAULTS", "RULES", "Fault", "rule_proposals"]


class Fault(TypedDict):
    id: str
    flow: str
    fault: str
    who: str
    sign: str | None
    fix: list[Json]
    did: str
    status: str
    source: str


Row = tuple[int, str, str, str, str | None, list[Json], str, str]
"""The row's number in its report, the flow, the fault, who named it, the sign, the fix, what was done, the status."""

HE, SK, SE, ME = "he", "a skeptic", "the session", "a measure"
YES, OPEN, BETTER, LIKED, PICK, NO = "in an accepted clip", "open", "better", "liked", "picked", "refused"
NONE = "no known fix"

# One row a line, so the table reads and diffs against the report's.
# fmt: off
PAIR_ROWS: list[Row] = [
    (1, 'pair', '"you can see next frame square borders"', HE, None, [], 'The move of the whole frame became a pan and zoom that always covers the frame; built in since.', 'fixed, still a fade'),
    (2, 'pair', '"hard ugly visible frame edges"', HE, 'anchor_falloff is 0 and points are set', [to_knob('render', 'anchor_falloff', 0.45)], 'anchor_falloff 0 to 0.45, the default since.', 'fixed'),
    (3, 'pair', '"image plane 3d flip"', HE, 'four matched points or fewer on two photos that share no geometry', [to_technique('director', 'through_the_window')], 'A few points over the whole frame gave way to a container, or to points inside one thing.', 'technique switched'),
    (4, 'pair', '"morph_3s too slow"', HE, '3 seconds or more on a median move of 64 px or less, nothing repainted', [to_knob('render', 'seconds', 2.0)], '3 seconds to 1 or 2.', PICK),
    (5, 'pair', '"i wish the boxes … didn\'t shift at all"', HE, None, [], 'A flow field held still on the object, in tr14_variants.py; the studio has no stage for it.', PICK),
    (6, 'pair', '"fades out and new one fades in"', HE, None, [to_technique('pair', 'repaint_in_place')], 'The new paint arrives in the order of brightness or from its own edges.', LIKED),
    (7, 'pair', '"melt is too wobly"', HE, None, [], "The swirl stays 24 px away from the object's edge.", LIKED),
    (8, 'pair', 'Boxes pinned "so they don;t float"', HE, None, [], "The pin moved from the wall round the box to the box's own details.", OPEN),
    (9, 'pair', '"hard jumps and visible cuts and stops"', HE, None, [], 'Joined clips became one drawing with overlapping fronts.', OPEN),
    (10, 'pair', '"you cropped parts of boxes"', HE, None, [], 'No crop.', 'fixed'),
    (11, 'pair', 'A pop inside a still hold', ME, None, [], 'One key frame per clip in the encoder.', 'fixed'),
    (12, 'pair', 'Two photos of one scene show everything twice', HE, 'class B on two photos somebody called one scene', [to_technique('pair', 'hand_anchored')], '7, then 29 points marked by hand.', LIKED),
    (13, 'pair', 'The gaze dissolves inside the eye', HE, None, [], 'Points on the irises and the corners of the eyes, not on the sockets.', LIKED),
    (14, 'director', '"very juny patchy dirty"', HE, None, [], 'Patches in a noise order were dropped.', 'refused for good'),
    (15, 'director', '"decorations in 2d scene"', HE, None, [to_plan('/concepts/<c>/transforms/<t>/by', 'morph_to')], 'A thing becomes its counterpart; it no longer slides.', PICK),
    (16, 'director', '"very linear manner"', HE, None, [to_set('motion', 'continuous')], 'A softer ease was not enough; the motion model answered it later.', 'not enough'),
    (17, 'director', '"morphs into some duplicate final picture"', HE, None, [], 'Every pixel belongs to one layer.', 'fixed'),
    (18, 'director', '"clouds skewed alot"', HE, None, [], 'A cap on how far a cloud may bend.', 'fixed'),
    (19, 'director', '"reveal with solid margin"', HE, None, [], 'One map for the whole ground; it still read as a wipe.', NONE),
    (20, 'director', '"crudely cut out … rough edges"', HE, None, [], 'Soft mattes in place of hard masks.', 'fixed'),
    (21, 'director', '"some boundary where it crossfades to final B shot"', HE, None, [], 'The frames beside both ends equal the photos.', 'fixed'),
    (22, 'director', '"a bit off center"', HE, None, [], "A circle fitted to the sun's edge, not to its brightest spot.", 'fixed'),
    (23, 'director', '"still too large at the end"', HE, None, [to_set('<recede>.end_radius', 25)], "The light's end radius 87 px to 25 px.", 'fixed'),
    (24, 'director', 'The people of photo B show at once on the first frame', ME, 'step_first in info.json; 20 to 33 levels then, 0.2 to 0.8 after', [], "Photo A fills a clear pane and B's front became a layer; built in since.", 'fixed'),
    (25, 'director', '"missing Z depth/ parallax"', HE, None, [to_plan('/concepts/<c>/pullback/parallax/kind', 'depth')], 'Depth on both photos.', LIKED),
    (26, 'director', '"frame A cheaply dissolves into background"', HE, None, [to_technique('director', 'through_the_window')], 'The end reveal became a chain through one generated picture.', YES),
    (27, 'director', '"( iris wipe )"', HE, None, [to_set('sky.stars', True), to_set('sky.star_window', [0.08, 0.7]), to_set('sky.key_band', 0.35)], 'The stars come first, then a wide soft key for the sky.', 'not named again'),
    (28, 'director', '"weird pauses and in very linear way"', HE, 'motion_pauses and motion_jumps in info.json, without the motion model', [to_set('motion', 'continuous')], 'An ease per layer became one continuous motion: 28 pauses and 11 jumps to 17 and 0.', BETTER),
    (29, 'director', '"reveal man in B (because of tear"', HE, 'b_inside_first in info.json lies before the end of the first beat, guard off', [to_set('guard', True)], "The guard hides a beat's target until the beat delivers it.", 'fixed'),
    (30, 'director', 'A pale silhouette where the guard waits', SK, None, [], 'The exit was held until the guard lets go.', NONE),
    (31, 'director', '"crossfaded into forest … during single frame"', HE, "the chain's last stretch lasts 0.75 seconds or less, as in the refused clip", [to_set('<keyframe_chain>.window', [0.3, 0.92]), to_set('<keyframe_chain>.times', [0.4])], 'The chain ends later and reaches its generated still earlier; the dissolve took 1.1 seconds, not 0.24.', YES),
    (32, 'director', '"overlapped several foreground people"', HE, 'front_per_element is false, or parallax_push is 2.5 or more', [to_set('front_per_element', True), to_set('parallax_push', 1.5)], 'One front layer per thing, and a front that starts nearer to the frame.', YES),
    (33, 'director', '"obscures part of the ceiling"', HE, None, [], "The ceiling's number in front_ids keeps it in front.", 'fixed'),
    (34, 'director', '"blurred square shape" of the sky', HE, 'sky.shape is frame', [to_set('sky.shape', 'radial')], 'The sky leaves as a ring.', 'fixed, then row 35'),
    (35, 'director', '"too distinct orange halo"', HE, 'halo_ring_max in info.json is 10.7 or more, as in the clip he named', [to_set('sky.shape', 'radial_out'), to_set('sky.out_border', False)], 'The sky leaves outward and without a border: 10.7 levels to 0.', OPEN),
    (36, 'director', '"a bit of limb around sun"', HE, None, [to_set('<recede>.window', [0.15, 0.6])], 'The light shrinks in the first 0.6 of the clip.', OPEN),
    (37, 'director', '"concentric bands" on the sun', HE, None, [to_set('<recede>.soften', 0), to_set('<recede>.limb_flatten', 0.55), to_set('<recede>.plate_reach', 1.6)], 'One radius in place of four.', BETTER),
    (38, 'director', '"neither by the centers nor by shapes"', HE, "info.json lists no end_blob for the light's beat", [to_set('<recede>.end_shape', 'b_blob')], 'The light lands on the shape of the other one, not on a fixed radius.', BETTER),
    (39, 'director', 'An orange ring from the glow', SE, None, [to_set('<recede>.blob_L', 220)], 'The brightness cut 110 to 220 keeps the glow out of the disc.', YES),
    (40, 'director', 'Vertical bands in the sky', HE, None, [], 'Depth on the bridge only, through parallax_A_elements.', 'fixed'),
    (41, 'director', 'A smeared column beside the pane', SK, 'front_margin is under 0.3 while a pane holds photo A', [to_set('front_margin', 0.3)], 'front_margin 0.05 to 0.3.', 'fixed'),
    (42, 'director', "A layer's box vanishes in one step", ME, None, [], 'The beat moves one element, not a box.', 'fixed'),
    (43, 'director', '"too many random layered details juggling"', HE, None, [to_set('<morph_to>.skip', True)], 'The beats of the crowd and the flag were left out.', BETTER),
    (44, 'director', "A dark band along the streak's path", SK, None, [to_set('<line_to>.reveal_ahead', True)], 'The second photo shows ahead of the streak.', 'fixed'),
    (45, 'director', 'The first step cuts', ME, 'step_first in info.json; 46 levels then', [], 'A camera that turns about a corner; automatic since.', 'fixed'),
    (46, 'director', '"should have been a rapid zoom out"', HE, None, [], 'The frame of photo A ends at half its size on the skyline of B.', OPEN),
    (47, 'director', '"move him onto man B": a rigid glide', HE, None, [], 'An eased lead by the face.', NONE),
    (48, 'director', 'Two faces at once', HE, None, [], 'Face landmarks as the guide, then drawn frames in between.', NONE),
    (49, 'director', '"ugle and regression", a patchy sky', HE, None, [], 'Nothing answered it: a day and a night with nothing shared.', NONE),
    (50, 'pair', '"horrible neural slop"', HE, None, [], 'Generation frame by frame was dropped.', 'refused for good'),
    (51, 'pair', 'The clip cuts instead of a transition', ME, None, [], 'The video model was dropped.', 'refused for good'),
    (52, 'align', 'A fit that passed lies on the wrong plane', SE, "under a tenth of Reveal's points lie inside the outline", [to_knob('align', 'mode', 'surface')], 'The fit follows the relief inside his outline.', YES),
    (53, 'align', "The second photo's text and credit are cut", HE, "the export keeps the first photo's frame", [to_knob('render', 'frame', 'after')], 'The second photo keeps its full frame.', YES),
    (54, 'align', 'The joints jump at the seam', SE, None, [to_knob('finish', 'field', 200.0)], 'A smooth field of 200 px on top of the fit: 0.65 and 1.07 px to 0.44.', YES),
    (55, 'align', 'Invented ground looks fake', SK, None, [], 'Noise in three bands; built in since.', YES),
]
# fmt: on
CHAIN = {"to": "<last>", "through": ["<inner>"], "n": "<sum>", "method": "rife", "ease": "linear", "soft": 0.5}

# fmt: off
LOOP_ROWS: list[Row] = [
    (1, 'loop', 'It stops at every photo in the middle', HE, 'a hold of 2 frames or more on a photo the motion passes', [to_plan('/timeline/<leg>', CHAIN)], 'The holds and the legs became one chain, linear, soft 0.5.', YES),
    (2, 'loop', 'Held photos break a long transformation', HE, 'as row 1', [to_plan('/timeline/<leg>', CHAIN)], 'Seven inner holds became chains without a hold.', YES),
    (3, 'loop', 'Too slow, too fast', HE, None, [to_plan('/timeline/<leg>/n', '<per cent of n>'), to_plan('/timeline/<hold>/hold', '<per cent of hold>')], 'The in-betweens and the holds scaled together by his per cent.', YES),
    (4, 'loop', '"more fluid"', HE, None, [to_plan('/timeline/<leg>/ease', 'sine')], 'The ease became sine; one leg went from 3 and 5 frames to 6 and 8.', YES),
    (5, 'loop', 'The end needs a ramp', HE, None, [to_plan('/timeline/<leg>/ease', 'accel'), to_plan('/timeline/<leg>/weights', ['<short last legs>'])], 'One chain that speeds up, its last two legs at a weight of 0.55.', YES),
    (6, 'loop', 'It stalls after the snap, then slows', SK, 'two steps or more under 0.3 inside a chain', [to_plan('/timeline/<leg>/ease', 'linear'), to_plan('/timeline/<leg>/knot_margin', 0.04)], 'Linear, the first leg with a double weight, knot_margin 0.04.', YES),
    (7, 'loop', 'A leg starts late and lands in one frame', SK, 'two steps or more under 0.3 inside one leg', [to_plan('/timeline/<leg>/margin', 0.04)], 'margin 0 to 0.04.', YES),
    (8, 'loop', 'The head stutters on landing', SK, 'a jump inside a leg that slows down', [to_plan('/timeline/<leg>/ease', 'linear')], 'The slowing ease became linear with 3 frames.', YES),
    (9, 'loop', 'A kick after a hold', SK, None, [to_plan('/timeline/<leg>', {'to': '<next>', 'through': [], 'n': 13, 'method': 'rife', 'ease': 'linear', 'soft': 0.75, 'knot_margin': 0})], 'The leg left the long chain for a step of its own.', YES),
    (10, 'loop', 'The picture freezes as the breath turns', SK, 'two steps or more under 0.3 in a hold under a breath', [to_plan('/effects/-', {'kind': 'parallax', 'amp': 0.014})], 'A slow sway of the depth beside the breath.', YES),
    (11, 'loop', 'The finished subject passes too fast', HE, None, [], 'An enlarged copy of that photo and a slow chain through it; loop_pin.py makes the copy.', YES),
    (12, 'loop', 'A see-through body on a sidestep', SK, '4 frames or more on a big move without matched points', [to_plan('/timeline/<leg>/n', 3)], '7 and 8 frames to 3.', YES),
    (13, 'loop', 'Two faces on a turn', SK, None, [to_plan('/timeline/<leg>/n', 1)], '2 frames to 1, or a cut.', YES),
    (14, 'loop', 'A ghost beside a lunging head', SK, 'as row 12', [to_plan('/timeline/<leg>/n', 3)], '4 frames to 3.', YES),
    (15, 'loop', 'A prop doubles through a blurred photo', SK, None, [to_plan('/timeline/<leg>/weights', ['<0.001 for that leg>'])], "That leg's weight 1.4 to 0.001, a jump.", YES),
    (16, 'loop', 'Teeth fade in through closed lips', SK, None, [to_plan('/timeline/<leg>/local', [{'box': '<the mouth>', 'ease': 'snap'}])], 'A box on the mouth with a fast ease of its own.', YES),
    (17, 'loop', 'Plain cross-fades between photos', HE, 'a dissolve between two photos in a set of more than two', [to_plan('/timeline/<leg>/method', 'rife'), to_plan('/timeline/<leg>/leg_anchors', '<matched points>')], 'Drawn in-betweens with matched points.', YES),
    (18, 'loop', 'A thing fades in place instead of leaving', SK, None, [to_plan('/timeline/<leg>/leg_anchors', '<rows that end outside the frame>')], 'The thing slides out of the frame.', BETTER),
    (19, 'loop', 'Two heads in one', HE, None, [to_plan('/timeline/<leg>/leg_anchors', '<21 to 29 points on the face>')], '6 coarse points became 21 to 29 landmarks.', YES),
    (20, 'loop', 'A melting body turns transparent', SK, None, [to_plan('/timeline/<leg>/leg_anchors', '<the outline inside a ring of held points>')], "The outline's points inside a ring of 12 held points.", YES),
    (21, 'loop', 'A thin stick vanishes or doubles; many people double', SK, None, [], 'Points marked by hand doubled the people.', 'he accepted it'),
    (22, 'loop', 'A person squeezed to a beam', HE, "the teleport's mode is squeeze, its default", [to_plan('/timeline/<leg>/method', 'slide'), to_plan('/timeline/<leg>/mode', 'dissolve')], 'The teleport became a slide; he refused its flight too, see row 23.', 'then row 23'),
    (23, 'loop', 'A person flying across', HE, "the slide's mode is fly, its default", [to_plan('/timeline/<leg>/mode', 'dissolve'), to_plan('/timeline/<leg>/window_out', [0.0, 0.55]), to_plan('/timeline/<leg>/window_in', [0.45, 1.0])], 'She fades out in place and in at the other place.', YES),
    (24, 'loop', 'A figure rising, pasted in front', HE, 'a rise in the plan', [to_plan('/timeline/<leg>', {'to': '<next>', 'n': 3, 'method': 'snap', 'blur_frac': 0.022})], 'The rise became a snap of 3 frames with a short blur.', YES),
    (25, 'loop', 'A pale halo round her', SK, None, [to_plan('/timeline/<leg>/matte_a', {'kind': 'grabcut', 'erode': 0.0})], "The matte's erode 0.004 to 0.", YES),
    (26, 'loop', "A neighbour's strip or forearm comes along; boots stay", SK, None, [to_plan('/timeline/<leg>/matte_a', {'kind': 'grabcut', 'exclude': ["<the neighbour's box>"]})], "A cut-out by GrabCut, with the neighbour's box left out.", YES),
    (27, 'loop', 'A grey square or an old head where she lands', SK, None, [to_plan('/timeline/<leg>/fill', 'donor+vertical'), to_plan('/timeline/<leg>/donor_box_b', '<the other person>')], 'The place is filled from the other photo.', YES),
    (28, 'loop', 'A pattern of cells', HE, 'slices in the plan', [to_technique('loop', 'other_season')], 'Slices became two sheets.', YES),
    (29, 'loop', 'Pictures drift out of register', HE, "a sheet's carry is above 0, as its default is", [to_plan('/timeline/<leg>/sheets/<sheet>/carry', 0.0)], 'carry 1, 0.2 and 0.12 to 0.', YES),
    (30, 'loop', 'The wipe moves the wrong way, flat', HE, "the sheets' motion is normal, its default", [to_plan('/timeline/<leg>/motion', 'lateral'), to_plan('/timeline/<leg>/edge_depth', 120)], 'The edge moves sideways and bends with the depth.', YES),
    (31, 'loop', 'A shiny tube between two sheets', SK, 'both edges cast a shadow', [to_plan('/timeline/<leg>/shadow_from', 'front'), to_plan('/timeline/<leg>/shadow', 0.25)], 'Only the front edge casts a shadow, softer.', YES),
    (32, 'loop', 'A smudge runs ahead of the edge', SK, "an object's lead is 8 frames or more", [to_plan('/timeline/<leg>/objects/<object>/lead', 4)], 'lead 8 to 4.', YES),
    (33, 'loop', 'A sliver stays at the last frame and jumps at the seam', SK, None, [], 'The travel includes the bend and the feather; built in since.', YES),
    (34, 'loop', 'Motion blur wipes out both pictures', SK, "the sheets' shutter is above 0.1", [to_plan('/timeline/<leg>/shutter', 0.0)], 'shutter 0.3 to 0.1, and 0 in the accepted clip.', YES),
    (35, 'loop', 'The object of the joke changes shape', SK, 'a watched box sits more than 2.14 px off after the fit', [to_knob('registration', 'lock_window', '<the box>'), to_plan('/matte/all', True)], 'The registration holds the object still, and the whole frame is drawn.', YES),
    (36, 'loop', 'The subject slides between photos', SK, None, [], 'The photos are placed by the point where the subject stands; loop_pin.py does it.', YES),
    (37, 'loop', 'The background pulses between holds', SE, None, [], "The photos' tones were matched before the registration, by loop_develop.py.", YES),
    (38, 'loop', 'The seam flashes', SK, None, [], 'The photos were levelled over the whole set, by loop_pin.py.', YES),
    (39, 'loop', 'The breath does not suit it', HE, None, [to_plan('/effects/<effect>', None)], 'The breath was taken off.', YES),
    (40, 'loop', 'A light effect lights the wall, or burns a blob', SK, None, [], 'A smaller box and softer gains in loop_develop.py.', YES),
    (41, 'loop', 'A mirrored strip at the border under a sway', SK, None, [to_plan('/effects/<effect>/amp', 0.004), to_plan('/crop', 0.99)], 'amp 0.005 to 0.004, and a crop of 0.99.', YES),
    (42, 'loop', 'The bloom ends at a straight edge', SK, None, [to_plan('/effects/<effect>/box', '<the whole lamp>')], 'The box covers the whole lamp.', YES),
]
# fmt: on


def _rows(rows: list[Row], report: str, letter: str) -> list[Fault]:
    keys = ("flow", "fault", "who", "sign", "fix", "did", "status")
    named_rows = [
        dict(zip(keys, r[1:], strict=True)) | {"id": f"{letter}{r[0]}", "source": f"{report} E row {r[0]}"}
        for r in rows
    ]
    return [Fault(**r) for r in named_rows]  # type: ignore[typeddict-item]  # 2026-12-27: the keys are Row's, in order


FAULTS: list[Fault] = [
    *_rows(PAIR_ROWS, "e_recipes_pairs.md", "p"),
    *_rows(LOOP_ROWS, "e_recipes_loops.md", "l"),
    {
        "id": "p_preset",
        "flow": "pair",
        "fault": '"just cross-dissolve/ fade with primitive movement animation"',
        "who": HE,
        "sign": "class B, without matched points, in a finished clip",
        "fix": [to_technique("director", "through_the_window")],
        "did": "No preset was ever picked as a result on unrelated photos; the two accepted ones are directed clips.",
        "status": "technique switched",
        "source": "e_recipes_pairs.md B, needs a condition, row 1; F, first render without a question",
    },
]
BY_ID: dict[str, Fault] = {f["id"]: f for f in FAULTS}

SURE = {"high": 0, "medium": 1, "low": 2}


def rule_proposals(flow: str, signals: Signals) -> list[Json]:
    """The proposals the numbers on disk make for the job's clip, the surest first, in the shape of the design note's
    section 2, with the fault's row under `fault` and the clip's name under `clip`. [] when no sign fires."""
    out = []
    clip = signals.get("clip") or {}
    for fid, rule in RULES.items():
        row = BY_ID[fid]
        found = rule(signals) if row["flow"] == flow else None
        if not found or not found["changes"]:
            continue
        steps = found.get("steps")
        out.append(
            {
                "id": f"rule_{fid}",
                **{k: found[k] for k in ("title", "why")},
                "changes": [c | {"by": "recipe"} for c in found["changes"]],
                "frames": found.get("frames") or None,
                **{k: found[k] for k in ("expect", "confidence")},
                "render": {"draft": 480, **({"steps": steps} if steps else {})},
                "fault": fid,
                "clip": {k: clip[k] for k in ("kind", "name") if k in clip} or None,
            }
        )
    return sorted(out, key=lambda p: SURE[p["confidence"]])
