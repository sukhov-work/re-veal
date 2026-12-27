"""The shell's hints: the regions and controls every flow shares since the page's structure of 2026-12-26 (the start
screen, the rail, the next bar, the folding inspector). Merged into registry.hints.HINTS; a key here must be in no flow's
table (the merge raises on a duplicate). The flows' own controls keep their rows in hints.py, hints_pair.py and
hints_director.py; the rows of the page's words follow the critique's table (benchmarks/runs/2026-12-26/studio).
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.entries import H

HINTS: dict[str, dict[str, Any]] = {
    # the regions
    "region.home": H(
        "Where every job starts. Pick what to make and choose the photos, and a first draft is made by itself. The jobs you worked on stand in the list on the left."
    ),
    "region.next": H(
        "What comes next for the clip on screen, and why. The amber button does it, and the buttons beside it are the other ways on."
    ),
    "region.settings": H(
        "What the next run of this stage takes: the settings that matter first, the rest behind one line. A setting's hint holds its sentence, its default and the last run's value. The buttons that run it are in the bar above."
    ),
    "region.numbers": H("The measures of the render on screen, each with its bar where one is recorded."),
    "region.record": H(
        "What ran last on this stage: its log, the command that repeats it from a shell, the files it read and wrote, and the earlier runs. It opens by itself after a failure."
    ),
    # the start screen and the rail
    "control.home": H("The start screen: a new job, or one you worked on before. The open job stays as it is."),
    "control.job_away": H(
        "Takes this job out of the list. Nothing is deleted: “show the jobs put away” brings it back."
    ),
    "control.job_back": H("Puts this job back into the list."),
    "control.jobs_away": H(
        "Shows the jobs you put away and the ones a test of the studio made, or goes back to your list."
    ),
    "control.jobs_older": H(
        "Shows or hides the scenes after the newest five. A clip you kept holds its scene at the top."
    ),
    "chip.kept": H("The clip of this job that you kept as the best one."),
    "control.recent": H("Fills the form with the paths you used before. This browser keeps them; no file does."),
    "control.forget": H(
        'Clears the paths this browser kept for the forms and your "go on" answers. A warning you answered shows again. No job and no file is touched.'
    ),
    "control.job_filter": H(
        "Shows the jobs whose name, kind, source folder or date holds this text. Escape clears it."
    ),
    "control.job_group": H("Shows or hides the earlier jobs of the same scene."),
    "control.rail_task": H("Opens the job on the stage that runs or waits."),
    "control.models": H(
        "The models on this laptop, each checked against its manifest. The studio never downloads one: a missing model is fetched from the shell."
    ),
    "control.keys": H("Every key the page answers to. The question mark opens the same list."),
    "control.view_large": H(
        "The strip with large pictures: one tile per stage with its thumbnail, detail and wall time."
    ),
    # the next bar
    "control.next_settings": H("Goes to the settings of that stage, in the column on the right."),
    "control.next_log": H("Opens the record of the run that stopped, with the end of its log and its command."),
    "control.next_go_on": H(
        "Takes the result as it is. The bar moves to the next step and does not ask again for this run."
    ),
    "control.next_compare": H(
        "Puts the still over the one the others were fitted to, with a line to drag between them. An edge that jumps at the line is a shift."
    ),
    "control.next_fix": H("Goes to the stage where you change the clip: the plan, or the render's settings."),
    "control.next_field": H("Opens the plan in the editor on the field that is empty."),
    "control.next_anyway": H("Renders with this plan as it is, and does not ask again for it in this visit."),
    "control.next_not_now": H("Closes the question; nothing runs."),
    "control.next_more": H(
        "Shows the whole of the sentence, over the page. A press beside it closes it, and so does Escape."
    ),
    "control.render_draft": H(
        "Renders the clip small, at the long edge the draft setting holds, with the settings beside it. The clips you have stay as they are.",
        default=480,
        stage="render",
        source="GUIDE.md",
    ),
    # the viewer
    "control.unmark_frame": H(
        "Takes your mark and its note off this frame. With a new note typed, the press saves that note instead."
    ),
    "control.box_draw": H(
        "Draws a box on the picture and writes its corners into the field, beside the ones it holds. The registration's boxes stand on still 0, the measure's on the frame you see. By keyboard the arrows and Enter set the corners."
    ),
    "control.box_save": H("Adds the box to the field in the script's own pixels. The next run of this stage reads it."),
    # the second look as a run (2026-12-27)
    "region.look": H(
        "What Claude says and does while it looks at your clips, as it happens. An indented line is a step it takes: a file it opens, a script it runs. The whole text stays in the run's log.",
        stage="look",
    ),
    "control.look_ask": H(
        "Writes the request and starts Claude at once, on this laptop. It looks at the checked clips frame by frame and gives each a verdict. The clips' frames go to Anthropic through the account that claude is signed in with.",
        stage="look",
    ),
    "control.look_again": H(
        "Starts Claude on the request that is written: the same clips and the same words. The clips' frames go to Anthropic through the account that claude is signed in with.",
        stage="look",
    ),
    "control.look_words": H("Opens the place for your words: what to look at in the clip, or what should change."),
    "control.look_model": H("The Claude model that looks at the clips.", default="claude-opus-5-6", stage="look"),
    "control.look_report": H(
        "Opens what Claude wrote about the clips: each fault with its frames and its place in the picture. The crops lie beside it in the job's answers folder.",
        stage="look",
    ),
    "chip.replaced": H("A later request looked at the same clips and was answered, so this one waits for nothing."),
    # the settings and the plan
    "control.more_settings": H("The settings that rarely change. The count says how many differ from the last run."),
    "control.starter_plan": H(
        "Writes a first plan into this job and opens it. Two stills: hold 12 frames, 8 in-betweens there and 8 back, a sine ease. More stills: one motion through all of them and back.",
        stage="plan",
        source="loops.md §4",
    ),
    "control.page_footer": H(
        "One line at the end of the review page. A page built without a second look says so here.", stage="page"
    ),
    "control.page_words": H(
        "What the review page says around the clips. Every field is filled in or may stay empty.", stage="page"
    ),
    "control.judge_clips": H("Shows the clips beside the forms, frame by frame, with the compare modes."),
    "control.judge_page": H("Shows the review page as it was built, as you would grade it in its own tab."),
    "control.director_grade_skip": H(
        "Leaves the round without a grade, and it takes none after that. The page and its renders stay.",
        stage="grades",
    ),
    # the chips
    "chip.not_lined_up": H(
        "No fit held for this still: neither the matched points nor the alignment that follows them. It is used as it was shot, so a shift against the others stays in the loop.",
        stage="registration",
        source="loop_seq.py prep",
    ),
    "chip.other_scene": H(
        "The plan names another scene than this job's. Its holds, boxes and depth values were set on those photos. A render asks once before it takes it.",
        stage="render",
    ),
}
