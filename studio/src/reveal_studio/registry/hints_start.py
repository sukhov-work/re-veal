"""The sentences of the first cut and of the start screen (2026-12-27), merged into registry/hints.HINTS.

`recipe.<id>` says how the owner graded clips made that way; its `source` is the row of the two reports the count was read
from. `cut.…` is what a first cut says when it stops or passes a step (runner/first_cut.py reads it from here, so the
prose test covers it). `way.…` are the buttons that lead on from a stop, `control.…` the page's own controls.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

PAIRS, LOOPS = "e_recipes_pairs.md F row {}", "e_recipes_loops.md A and F row {}"

HINTS: dict[str, dict[str, Any]] = {
    # how he graded each technique
    "recipe.aligned_wipe": H("You accepted this on two pairs of photos.", source=PAIRS.format(1)),
    "recipe.flow_morph": H(
        "This is your usual start for two photos of one spot.",
        source=PAIRS.format(2),
    ),
    "recipe.repaint_in_place": H("You liked this on one pair of photos; expect to change it.", source=PAIRS.format(3)),
    "recipe.hand_anchored": H("You liked this on one pair of photos; expect to change it.", source=PAIRS.format(4)),
    "recipe.through_the_window": H("You accepted this twice, on one pair of photos.", source=PAIRS.format(5)),
    "recipe.light_onto_light": H("You accepted this on one pair of photos.", source=PAIRS.format(6)),
    "recipe.light_into_far_light": H(
        "This came closest on one pair of photos; expect to change it.", source=PAIRS.format(7)
    ),
    "recipe.subject_becomes_subject": H(
        "You called this better on one pair of photos; expect to change it.", source=PAIRS.format(8)
    ),
    "recipe.two_poses": H("You accepted this on five sets of photos.", source=LOOPS.format(1)),
    "recipe.quick_gesture": H("You accepted this on two sets of photos.", source=LOOPS.format(2)),
    "recipe.one_motion": H("You accepted this on three sets of photos.", source=LOOPS.format(3)),
    "recipe.appears": H("You accepted this on one set of photos.", source=LOOPS.format(4)),
    "recipe.changes_place": H("You accepted this on one set of photos.", source=LOOPS.format(5)),
    "recipe.holds_still": H("You accepted this on one set of photos.", source=LOOPS.format(6)),
    "recipe.other_season": H("You accepted this on one set of photos.", source=LOOPS.format(7)),
    "recipe.one_subject": H("You accepted this on one set of photos.", source=LOOPS.format(8)),
    # what a technique needs from your marks, said while you paint (js/next.js markRow)
    "need.through_the_window": H(
        "Mark photo A whole. Then draw the window, the screen or the frame it goes into on photo B, in the same colour."
    ),
    "need.light_onto_light": H(
        "Paint the sun, the moon or the lamp on photo A. Then paint the light it becomes on photo B, in the same colour."
    ),
    "need.light_into_far_light": H(
        "Paint the light on photo A. Then paint the small, far light it becomes on photo B, in the same colour."
    ),
    "need.subject_becomes_subject": H(
        "Paint the person or the thing on photo A. Then paint the one it becomes on photo B, in the same colour."
    ),
    "need.director": H(
        "Claude reads them with your words and plans the clip. You see the plan before anything is rendered."
    ),
    "need.hand_anchored": H("Paint the same thing on both photos in one colour, and a second thing in another colour."),
    "need.changes_place": H(
        "Paint the person on the first photo. Then paint the same person at the new place on the other photo, in the same colour."
    ),
    "need.holds_still": H("Paint what must stay in its place, and choose “must not move” for it on the right."),
    "need.one_subject": H("Paint the same person or thing on each photo, in one colour."),
    # a directed clip whose plan goes straight from A to B (`no_still` of a clip, views/job.py)
    "clip.no_still": H(
        "For a while two pictures lie over each other in the pane, because this clip has no generated still between them. The studio cannot make one yet."
    ),
    "control.clip_file": H(
        "Saves the clip on screen as an MP4 file into your downloads folder. The line below names the clip and its size."
    ),
    # what a first cut says when it stops or passes a step
    "cut.verdict_refused": H(
        "Reveal found too little in common to line the two photos up. That is an answer, not a fault."
    ),
    "cut.needs_marks": H("It needs your marks first: paint the same thing in one colour on both photos."),
    "cut.no_marks": H(
        "A directed clip needs to know what becomes what. Mark it on both photos, or let the director plan the clip."
    ),
    "cut.needs_outline": H(
        "This fit reads only what lies inside the subject's outline, and none is drawn. Draw it on the before photo."
    ),
    "cut.other_plan": H(
        "This pair has a plan already, and it makes another kind of clip. To get the one you pressed, mark what becomes what on both photos."
    ),
    "cut.held_plan": H("Your marks made this plan, and it holds the values of this recipe already."),
    "cut.strict_holds": H("The strict match holds, so the loose one is not needed."),
    "cut.strict_weak": H("The strict match found a fit below its bar. The loose one waits for your word."),
    "cut.after_refusal": H("The match before found too little detail, so the loose one runs: it has wider limits."),
    "cut.no_alignment": H(
        "The two photos do not line up: no match found enough shared detail. A transition turns one into the other without lining them up."
    ),
    "cut.points_miss": H(
        "Almost none of the matched points lie on the subject you outlined, so the wipe can jump on it. Fit on its surface, or draw the outline again."
    ),
    # the ways on from a stop, as buttons
    "way.marks": H(
        "Opens the picture for marking. One colour on both photos says that this becomes that; the clip is then planned from your marks."
    ),
    "way.director": H(
        "Opens a directed clip of the same two photos beside this job and starts Claude to write its plan. The photos go to Anthropic through the account that claude is signed in with."
    ),
    "way.transition": H("Opens a transition of the same two photos beside this job and makes its first cut."),
    "way.outline": H("Opens the before photo to draw round the subject. The surface fit reads what lies inside it."),
    # the bar's controls
    "control.first_cut": H(
        "Makes a first draft by itself: it reads the photos, picks the technique that fits them and renders a small clip. You can stop it at any step."
    ),
    "control.first_cut_open": H(
        "Makes the job and opens it without running anything, so you take each step yourself in the strip view."
    ),
    "control.recipe_chip": H(
        "Another way to make this clip. A press makes a small draft of it, here or in a job beside this one with the same photos. The clip you have stays. One that needs your marks asks for them first."
    ),
    "region.recipe": H(
        "The technique this clip was made with, the numbers that called for it, and how you graded clips made this way. The buttons beside it are other ways the same photos allow."
    ),
    "control.keep_clip": H(
        "Keeps this clip as the best one of the job. Its name then stands in the list of jobs, and nothing else changes."
    ),
    # the start screen's pictures
    "control.photo_a": H("The photo the clip starts on. It is read where it lies and never changed."),
    "control.photo_b": H("The photo the clip ends on. It is read where it lies and never changed."),
    "control.photo_before": H("The earlier photo. It is read where it lies and never changed."),
    "control.photo_after": H("The later photo. It is read where it lies and never changed."),
    "control.photos_folder": H(
        "The folder with the photos of one scene, two or more JPG files. They are taken in the order of their names."
    ),
    "control.run_sequence": H("Which of the run's photo sets to open. A run folder can hold more than one."),
}


def say(key: str) -> str:
    """The sentence of a row, for the server's own texts."""
    return str(HINTS[key]["what"])
