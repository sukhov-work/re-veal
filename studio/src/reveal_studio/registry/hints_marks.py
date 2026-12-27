"""The marks' sentences (2026-12-27), merged into registry/hints.HINTS; a key here is in no other table (the merge raises
on a duplicate). `mark.<slug>` says what a meaning does (registry/marks.py names the keys), `marks.…` is a sentence the
server answers with when the marks set something or cannot (jobs/marks_changes.py). A sentence with a number in it is
built there. The rows of the page's own controls (`control.mk_…`, `region.mk_…`) and the sentences it says while he paints
(`marks.page_…`) follow; js/marks.js reads both.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

HINTS: dict[str, dict[str, Any]] = {
    # what a mark can mean
    "mark.becomes": H(
        "This thing turns into the thing of the same colour on the other photo. On one photo alone it says that the thing goes away or arrives."
    ),
    "mark.in_front": H("This thing stands before everything else while the photos change. A directed clip reads it."),
    "mark.must_not_move": H("This thing keeps its place on the screen while the rest changes."),
    "mark.only_this": H("The change happens inside this place, on its own faster curve. A loop reads it."),
    "mark.subject": H(
        "The outline the surface match fits inside. Paint it on the before photo, over the part whose relief stayed the same."
    ),
    "mark.do_not_cut": H("No crop of the export may cut this place. Paint it on the after photo."),
    "mark.look_here": H("Shows the director a place. It changes no setting."),
    # what the marks could not set, and why
    "marks.none": H("No mark is painted yet."),
    "marks.stale": H(
        "This mark was painted on another photo than the job holds now, so nothing reads it. Paint it again."
    ),
    "marks.on_frame": H(
        "A mark on a frame of a clip goes to the director as a note. Paint on a photo to set a value from it."
    ),
    "marks.look": H("This mark goes to the director's request and changes no setting."),
    "marks.director": H("A directed clip reads the marks as its layers, so they set nothing here."),
    "marks.no_flow": H("This kind of job does not read this meaning; the director still sees the mark."),
    "marks.pair_alone": H(
        "This colour stands on one photo only, and a pair's morph needs both. Paint the thing it turns into in the same colour on the other photo."
    ),
    "marks.whole_pair": H(
        "A morph moves things inside a photo, so a photo marked whole sets nothing here. A directed clip can put the whole photo into a place of the other one."
    ),
    "marks.unread_photo": H(
        "The size of one photo is not known yet, so the matched points wait. Open both photos once, then ask again."
    ),
    "marks.no_prep": H("The photos of this loop are not lined up yet. Run the registration, then use the marks again."),
    "marks.no_plan": H("This loop has no plan yet. Make a first plan, then use the marks again."),
    "marks.no_map": H(
        "The registration left no map from this photo to the clip's frame, so its marks cannot be placed. Line the photos up first."
    ),
    "marks.no_leg": H("No step of the plan goes between the photos this mark stands on, so it sets nothing."),
    "marks.registration_first": H(
        "The registration has to run with the new box before the matched points fit. Run it, then use the marks again."
    ),
    "marks.subject_on_before": H("The subject's outline belongs on the before photo. Paint it there."),
    "marks.keep_on_after": H("A place no crop may cut belongs on the after photo. Paint it there."),
    "marks.surface": H("Only the surface match reads the subject's outline, so the match is set to it."),
    # ---- the page (builder B3b): the tools over the photos, in the order the bar holds them
    "control.marks_open": H(
        "Paint on your photos to say what becomes what. One colour is one thing, and the same colour on the other photo says what it turns into."
    ),
    "control.mk_brush": H(
        "Paint over a thing; its region is found when you let go. Another stroke in the same colour adds to it. With Option held a stroke cuts, as “not this” does."
    ),
    "control.mk_not": H("Paint over what is not part of the chosen colour's thing. Its region is cut there."),
    "control.mk_click": H(
        "Press once on a thing to select it. It finds a whole thing on a photo of the catalogue; on any other photo a brush stroke finds more."
    ),
    "control.mk_box": H("Drag a box over a place. The region is the box, exactly as drawn."),
    "control.mk_polygon": H("Press each corner in turn, then the first one again. The region is the outline as drawn."),
    "control.mk_whole": H(
        "Press a photo to mark all of it, for a photo that goes whole into a place of the other one."
    ),
    "control.mk_erase": H("Press a marked thing to take its mark off this photo. Undo brings it back."),
    "control.mk_colour": H(
        "One colour is one thing. Paint it on both photos to say that one becomes the other. The keys 1 to 8 choose a colour."
    ),
    "control.mk_take_thing": H(
        "The region is the whole thing under your stroke. On a photo of the catalogue that can be a whole building. Then choose “near the stroke”."
    ),
    "control.mk_take_near": H("The region grows from your stroke to the edges around it. It takes about a second."),
    "control.mk_take_paint": H("The region is what you painted, to the pixel. Nothing is guessed."),
    "control.mk_size": H("The width of the brush, as a share of the photo's longer side. The keys [ and ] change it."),
    "control.mk_undo": H("Takes your last stroke back, or brings back the mark you took off. Cmd-Z does the same."),
    "control.mk_view": H("Which pictures you paint on: the photos of the job, or the frame of the clip on screen."),
    "control.mk_step": H("The two neighbouring stills of the loop you paint on, the earlier one first."),
    "control.mk_solo": H("Shows this photo alone and larger, or both again."),
    "control.mk_near": H("Finds the region again, only near your stroke."),
    "control.mk_right": H("Keeps the region as it is. The marks can then be used."),
    "control.mk_done": H("Closes the painting tools. Your marks stay in the job."),
    # the list of marks in the right panel, and what they set
    "region.mk_list": H(
        "Every thing you painted, one row a colour, with the photos that hold it. Point at a row to see its region on the picture."
    ),
    "control.mk_pick": H("Goes on painting this thing: its colour becomes the chosen one."),
    "control.mk_label": H("Your word for this thing, such as people or wall. The director reads it."),
    "control.mk_meaning": H(
        "What the mark says about the thing. The meanings this kind of job sets a value from stand first."
    ),
    "control.mk_remove": H("Takes this mark off every photo that holds it."),
    "region.mk_set": H(
        "The settings your marks would change, each with its value now and the new one. Nothing changes until you press “use the marks”."
    ),
    "control.mk_use": H("Stores these settings in the job. The next render takes them."),
    "control.mk_direct": H(
        "Opens a directed clip of these two photos with your marks in it, makes its plan by rule and renders a 480 draft."
    ),
    "chip.mark_refused": H(
        "The studio made no region of this stroke. The reason stands beside it, and the marks are as before."
    ),
    "chip.mark_stale": H("Painted on another photo than the job holds now, so nothing reads it. Paint it again."),
    # what the page says while you paint; a word in braces is filled in there
    "marks.page_first": H("Paint over a thing on a photo."),
    "marks.page_first_why": H("One colour is one thing. The same colour on the other photo says what it turns into."),
    "marks.page_frame": H("Paint over what is wrong on this frame, and write it in a word on the right."),
    "marks.page_framed": H("This place is marked."),
    "marks.page_frame_why": H("The director gets the place and your word with the next request."),
    "marks.page_align": H("Paint the subject on Before, or what no crop may cut on After."),
    "marks.page_other": H("{colour} is on {here}. Paint on {there} what it becomes."),
    "marks.page_other_why": H("The colour stays chosen, so the two belong together."),
    "marks.page_use": H("Your marks change {n}."),
    "marks.page_nothing": H("Your marks set nothing yet."),
    "marks.page_held": H("Your marks are in the settings already."),
    "marks.page_reading": H("Reading what your marks set…"),
    "marks.page_direct": H("These two photos share no geometry, so a morph has nothing to follow."),
    "marks.page_direct_why": H("A directed clip reads your marks as its layers."),
    "marks.page_director": H("Your marks are the layers of this clip."),
    "marks.page_undecided": H("These marks do not decide a clip yet."),
    "marks.page_undecided_how": H(
        "A plan comes from marks in two cases: photo A whole with its place on photo B, or one bright round light on each photo. The director can plan any other."
    ),
    "marks.page_in_plan": H("The plan uses it."),
    "marks.page_left_out": H("Not in the plan."),
    "marks.page_goes_in": H("A whole photo goes into a place of the other one."),
    "marks.page_kept": H("The directed clip keeps the marks you changed there, not the ones of this job."),
    "marks.page_plan": H("Making the plan from your marks…"),
    "marks.page_working": H("Finding what you painted…"),
    "marks.page_took": H("{colour} holds {what}: {share} of {photo}."),
    "marks.page_large": H("Too much? Choose “near the stroke”, or cut with “not this”."),
    "marks.page_too_much": H("That is far more than you painted."),
    "marks.page_big": H("Is the {colour} region right?"),
    "marks.page_big_why": H("It holds more than ten times what you painted. Answer in the line over the photos."),
    "marks.page_dead": H("Your marks change nothing in this clip."),
    "marks.page_fix": H("Not right? Cut with “not this”, or paint more of it."),
    "marks.page_no_mark": H("No {colour} mark stands on {photo}, so there is nothing to cut. Paint the thing first."),
    "marks.page_undone": H("Your last stroke is taken back."),
    "marks.page_back": H("The mark you took off is back."),
    "marks.page_erased": H("The {colour} mark is off {photo}. Undo brings it back."),
    "marks.page_no_photo": H(
        "The studio cannot read this photo (HEIC or RAW), so it takes no mark. Give a job a JPG or PNG copy."
    ),
    "marks.page_gone": H("This photo is not where the job found it, so it takes no mark. A frame of the clip does."),
    "marks.page_no_photos": H("This older job lists no photos. You can still mark a frame of its clip."),
    "marks.page_empty": H("This older job lists no photos and holds no clip, so there is nothing to paint on."),
    "marks.page_old_server": H(
        "The studio that serves this page is older than the page. Start it again to paint marks."
    ),
    "marks.page_stored": H("Your marks are in the settings now."),
}
