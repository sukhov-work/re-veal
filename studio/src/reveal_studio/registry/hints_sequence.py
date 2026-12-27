"""The sentences of the sequence flow (2026-12-27), merged into registry/hints.HINTS.

`joint.…` says where a transition of the sequence stands, `canvas.…` whose shape the joined clip takes; the server reads
both from here (jobs/sequence.py, runner/joints.py), so the prose test covers them. `control.sq_…` and `region.sq_…` are
the page's own.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

HINTS: dict[str, dict[str, Any]] = {
    # where a joint stands
    "joint.unread": H("The files beside this joint are not read yet."),
    "joint.cut": H("A plain cut, as you asked."),
    "joint.new": H("No transition is made here yet. The next draft makes one from the two frames at the joint."),
    "joint.moved": H("Its two frames changed. The next render makes a new transition from the old one's settings."),
    "joint.moved_marked": H(
        "Its two frames changed, and your marks belong to the old ones. The next render makes a new transition without them."
    ),
    "joint.length": H("It waits for its new length. The next draft makes it again."),
    "joint.short": H("Its new length could not be made, so it keeps the one before. The next draft tries again."),
    "joint.making": H("Its transition is being made."),
    "joint.none": H("No transition could be made here, so the two parts stand beside each other with a plain cut."),
    "joint.draft": H("Its transition is made as a draft. A full render makes it in full first."),
    "joint.ready": H("Its transition is made."),
    "sequence.one_at_a_time": H(
        "The director works on one transition at a time: open that transition from the sequence, and ask it there."
    ),
    # what the join leaves out of a clip, or cannot do for it
    "note.sound": H("The joined clip has no sound, so this clip's sound is left out."),
    "note.hdr": H("This is an HDR clip. Its colours are read as they stand, so they can look flat beside the others."),
    "note.untried": H(
        "No clip straight from a phone or a camera was tried here yet. Look at its colours and its pace in the draft."
    ),
    "note.raw": H(
        "A RAW photo is developed with the camera's white balance. None was tried here yet, so look at its colours in the draft."
    ),
    "note.uneven": H(
        "Its frames are not evenly spaced in time. A part of it can play a little faster or slower than it was filmed."
    ),
    "note.damaged": H("The file is damaged in places: the reader complained about some of its frames."),
    "note.motion": H(
        "A transition is made from two still frames, so the motion of the clips stops at both of its ends."
    ),
    # whose shape and rate the joined clip takes
    "canvas.first_clip": H("the size and the rate of the first clip"),
    "canvas.like_clip": H("the size and the rate of the clip you chose"),
    "canvas.like_photo": H("the shape of the photo you chose, at the rate of the first clip"),
    "canvas.like_photo_alone": H("the shape of the photo you chose; there is no clip to take a rate from"),
    "canvas.first_photo": H("the shape of the first photo; there is no clip to take a rate from"),
    # the start screen's form
    "control.sequence_new_job": H(
        "Photos and clips one after another, joined into one clip with a transition between neighbours. Two clips with one transition is the shortest one."
    ),
    "control.sq_files": H(
        "The photos and clips. The file dialog gives them in the order of their names, and the arrows move one. You can add, trim and move them on the timeline later. The files are never changed."
    ),
    "control.sq_order": H("Moves this file one place earlier or later in the sequence."),
    "control.sq_version": H(
        "The versions of this sequence, the newest first: each clip was joined from one of them. Choose an older one to go on from it."
    ),
    "control.sq_name": H("The name of the sequence, which its clips take too. Letters, digits, dash and underscore."),
    # the editor on a sequence
    "control.sq_draft": H(
        "Makes a small joined clip. The transitions that are missing or out of date are made first, each in a job of its own; what is made already is taken as it is."
    ),
    "control.sq_full": H(
        "Joins everything at the sequence's own size. Each transition is rendered once at that size first, with the settings of its draft."
    ),
    "control.sq_add": H(
        "Opens the file dialog for more photos or clips. They go in after the part you chose, or at the end."
    ),
    "control.sq_move": H("Puts this item one place earlier or later in the sequence, with its trims."),
    "control.sq_remove": H("Takes this item out of the sequence. The file stays where it is, and undo brings it back."),
    "control.sq_hold": H("How long the photo stands, in seconds. You can also drag the end of its bar."),
    "control.sq_in": H(
        "The first frame of the clip that is shown, counted from 0. You can also drag the start of its bar."
    ),
    "control.sq_out": H(
        "Where the clip ends: the first frame that is not shown any more. You can also drag the end of its bar, or its middle to show another stretch of a trimmed clip."
    ),
    "control.sq_whole": H("Shows the clip from its first frame to its last again."),
    "control.sq_seconds": H(
        "How long the transition takes. The next draft makes it again at this length, in the transition's own job."
    ),
    "control.sq_keep_length": H("Takes your wish for another length back, so the transition stays as it is."),
    "control.sq_cut": H(
        "No transition here: the two parts stand beside each other. Its job stays, so you can take it back."
    ),
    "control.sq_uncut": H("Puts a transition here again. The next draft takes the one that was made, or makes one."),
    "control.sq_open": H(
        "Opens the job that makes this transition, with everything the editor can do to two photos: another technique, marks, the director. The sequence takes the clip you keep there, else the newest one."
    ),
    "control.sq_back": H("Back to the sequence that this transition belongs to."),
    "control.sq_like": H(
        "Whose shape and rate the joined clip takes. The others are scaled to fill it and cut at the edges. The long side is 1,920 px at most."
    ),
    "region.sq_item": H("One photo or clip of the sequence, with what you can change about it here."),
    "region.sq_joint": H("Where two items meet, and the transition that leads from the one to the other."),
    "region.sq_parts": H("The parts of the joined clip on screen, each with its first and its last frame."),
    "chip.sq_unreadable": H("A file of the sequence that the reader refused. Take it out, or choose another one."),
}


def say(key: str) -> str:
    """The sentence of a row, for the server's own texts."""
    return str(HINTS[key]["what"])
