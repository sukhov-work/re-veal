"""The editor's hints (2026-12-27): the view a job opens on, its timeline, the changes no run holds yet and a chain's steps
in the next bar. Merged into registry.hints.HINTS; a key here is in no other table (the merge raises on a duplicate). The
settings the editor shows keep the rows of their own flow: it draws the same forms as the strip view.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

HINTS: dict[str, dict[str, Any]] = {
    # the view
    "control.view_editor": H(
        "The picture, the timeline under it and the settings of what you choose, on one screen. A job opens here."
    ),
    "control.rail_fold": H("Folds the list of jobs to one button, or opens it again. The picture takes the width."),
    "control.ed_take": H(
        "Shows this take on the picture. Each one is named by what changed since the take before it. A dashed frame is a preview, and a star marks the one you kept."
    ),
    "control.ed_tab_properties": H(
        "The settings of the bar you chose on the timeline. With none chosen, those of the whole clip."
    ),
    "control.ed_tab_director": H(
        "Say in your words what you want of the clip on screen. Claude looks at its frames, and what it says stands here."
    ),
    "control.ed_requests": H("Opens every request of this job with its answer, in the strip view."),
    "control.ed_plan_back": H("Puts the plan you loaded aside and shows the plan this job renders from."),
    "control.ed_place": H(
        "Sets these numbers on the picture: drag a box over the place, or press the point. The numbers stay in their fields."
    ),
    "region.ed_picture": H("What lies over the picture, the subject's outline and the boxes no crop may cut."),
    # the timeline
    "region.timeline": H(
        "The clip from its first frame to its last. Press anywhere to go to that frame. Drag the end of a bar to make it longer or shorter, and its middle to move it."
    ),
    "region.tl_clips": H(
        "The parts of the clip in their order. A violet line marks frames that a model drew. Choose a part to see its settings."
    ),
    "region.tl_effects": H("The effects. Each one runs over the whole clip."),
    "region.tl_marks": H("The faults you noted, in red, and the generated stills a plan names, in violet."),
    "region.tl_measure": H(
        "How much the picture changes from each frame to the next, measured on the clip on screen. A red band is a stall, a red line a jump. It is dim while changes wait for a render."
    ),
    "control.tl_zoom": H("Widens the timeline round the playhead, or fits it to the window again."),
    "control.tl_base": H(
        "This clip was made from another plan or other settings than the ones you edit now. This makes them the ones you edit."
    ),
    "control.tl_add_hold": H("Adds a still that rests, after the chosen bar or at the end."),
    "control.tl_add_leg": H("Adds a transition to the next still, after the chosen bar or at the end."),
    "control.tl_split": H("Cuts the chosen bar in two where the playhead stands, or in its middle."),
    "control.tl_duplicate": H("Puts a copy of the chosen bar after it."),
    "control.tl_remove": H("Takes the chosen bar out of the clip. Cmd-Z brings it back."),
    "control.tl_part": H(
        "Renders the chosen transition alone as a small draft. Its frames are those of the whole clip, but without the plan's effects."
    ),
    "region.tl_curve": H(
        "The line in the bar. It climbs from the first photo to the next one: steep is fast, flat is a rest. Drag a point, press the line twice for a new one, and Delete takes one away."
    ),
    "control.tl_ease": H("Takes your points off this leg, so it runs on its ease again."),
    "control.mark_off": H(
        "This is a preview, and it leaves when a newer one comes. Keep it first, or note the fault on a clip you asked for."
    ),
    "editor.stopped": H("The settings and the timeline open with the first clip or the first plan."),
    "chip.ed_broken": H("The studio could not read this file of the job. Everything else of the job is here."),
    # what a changed setting shows by itself
    "control.ed_live": H(
        "When you let go of a setting, a small preview of it renders by itself, in 3 to 10 seconds. Off, a change waits for your press."
    ),
    "region.acts_on": H(
        "What this setting acts on. While you are in its field, that part is marked on the timeline or on the picture."
    ),
    "chip.preview": H(
        "A small draft that shows your last change. Your changes still wait for a render you ask for. The review page never lists a preview."
    ),
    "chip.preview_frame": H(
        "This one frame was rendered with your change. The other frames of the clip are as they were before it."
    ),
    "chip.no_preview": H("The preview could not be made, for the reason beside this. Your change is kept."),
    "control.preview_sides": H(
        "The clip before your change, and with it, at the same place. The A key goes from one to the other."
    ),
    "control.preview_frame": H("Goes to a frame that was rendered with your change."),
    "control.preview_close": H("Puts the comparison away. The clip stays on screen, and your change stays."),
    "control.preview_home": H("Goes back to the whole clip that was on screen before this part."),
    "preview.whole": H("This acts on the whole clip, so it waits for your press. Render a draft to see it."),
    "preview.length": H("The timeline shows the new length already. Render a draft to see it move."),
    "preview.parts": H("The timeline shows the new parts already. Render a draft to see them move."),
    "preview.several": H("Several parts changed at once. Render a draft to see them."),
    "preview.alone": H("This leg uses the frames around it, so it cannot be shown alone. Render a draft to see it."),
    "preview.step": H("An earlier step reads this setting. Run that step to see the change."),
    "preview.busy": H("A render of this job is running, so this change has no preview. Your change is kept."),
    "preview.same": H("This changed nothing in the picture."),
    "preview.ready": H("The preview is ready. It stands in the list of clips over the picture."),
    # the changes no run holds yet
    "region.work": H(
        "What you changed since the last render, with the old value and the new one. The job's folder keeps them, so a reload does not lose them. The next render takes them all."
    ),
    "control.work_discard": H("Takes back every change that no render holds yet."),
    "control.work_drop": H("Takes this one change back."),
    "control.work_undo": H("Puts the value back that stood here before."),
    "chip.changed_since": H("The clip on screen was made before your changes. Render a draft to see them."),
    "chip.other_base": H("The clip on screen was made from another plan or other settings than the ones you edit."),
    "chip.part": H("This small clip holds the chosen part alone. The timeline still shows the whole loop."),
    "chip.tab_only": H("The studio could not write your changes to the job's folder. A reload of this tab loses them."),
    "chip.change_refused": H(
        "The studio did not take this value, for the reason beside it. It stays in its field until you change it or take it back."
    ),
    "chip.ed_failed": H(
        "The render that held this change stopped, for the reason beside this. Set another value or take the change back."
    ),
    "chip.no_timeline": H("The studio could not build the timeline; the reason stands beside this."),
    # a chain of steps
    "control.chain_stop": H("Stops the running step and the ones after it. What is finished stays."),
    "chip.step_waiting": H("This step starts when the one before it is done."),
    "chip.step_running": H("This step runs now."),
    "chip.step_done": H("This step is done; its result is in the job."),
    "chip.step_skipped": H("This step was not needed."),
    "chip.step_failed": H("This step stopped. The bar says why."),
}
