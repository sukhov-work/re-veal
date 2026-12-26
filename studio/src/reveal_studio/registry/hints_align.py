"""The align flow's hints (phase C, 2026-12-26), merged into registry/hints.HINTS; a key here is in no other flow's
table (the merge raises on a duplicate). `control.align_` names a control and a knob, `align.` a chip or a measure.

A knob's row is built from the knob (`_knob_rows`), so its sentence, default and range live in registry/align.py only:
control.align_<knob> for the alignment, control.align_export_<knob> for the export, control.align_fixture_<knob> for
the copy into fixtures/, control.align_finish_<knob> for the completed export and control.align_measure_<knob> for its
joint measure. A measure's meaning is HANDOFF.md section 3.4's or the tool's own docstring.
"""

from __future__ import annotations

from typing import Any

from reveal_studio.registry.align import ALIGN_STAGES, STUDIO_FRAME
from reveal_studio.registry.entries import H

M = "reveal.py metrics.json"
G = "reveal.py geometry.json"
R = "wall_pairs.py render.json"
V = "wall_pairs.py verify.json"
KNOB_PREFIX = {
    "align": "control.align_",
    "render": "control.align_export_",
    "import_fixture": "control.align_fixture_",
    "finish": "control.align_finish_",
    "measure": "control.align_measure_",
}
"""The hint prefix of a stage's knobs: `control.align_dx`, `control.align_export_aspect`, `control.align_fixture_name`."""


def _knob_rows() -> dict[str, dict[str, Any]]:
    return {
        KNOB_PREFIX[s["name"]] + k["key"]: H(k["what"], k["default"], k["range"], stage=s["name"])
        for s in ALIGN_STAGES
        for k in s["knobs"]
    }


HINTS: dict[str, dict[str, Any]] = {
    **_knob_rows(),
    # the new-job form
    "control.align_new_job": H(
        "Opens the form for a new align job: a fixture pair by name, or the paths of a before and an after photo. Each photo is linked with its sha256; nothing is copied."
    ),
    "control.align_pair": H(
        "A pair from fixtures/: <name>_S.<ext> is the before photo and <name>_F.<ext> the after photo. The pair's name becomes the job's name.",
        source="jobs/store.py fixture_photos",
    ),
    "control.align_before": H(
        "The earlier photo, by path, absolute or relative to the repo root. The after photo is warped onto it. Reveal reads JPEG, PNG, WebP, TIFF, BMP, HEIC, DNG and ARW.",
        source="reveal.py ACCEPT_EXTS",
    ),
    "control.align_after": H(
        "The later photo, by path, absolute or relative to the repo root. It is warped onto the before photo; the file itself is never changed."
    ),
    "control.align_job_name": H(
        "The pair's name: letters, digits, dash and underscore. Empty takes the fixture's name, or the two file names joined. The exports go under <name>/."
    ),
    "control.align_create": H("Makes the job: links the two photos, hashes them, and opens the job on its first step."),
    # the alignment
    "control.align_run": H(
        "Lines up the two photos with the settings on the right. match_4 took about 4.5 s on 2026-12-26 and a hard pair about 20 s. A rerun replaces the result of its own mode only.",
        stage="align",
    ),
    "control.align_result": H(
        "Picks which finished fit you look at, with its match score beside the name. The clip and the saved photos are made from the one you pick.",
        stage="review",
    ),
    "control.align_loose": H(
        "Runs the alignment again in the loose mode, with wider limits for photos that only resemble each other. The strict result stays beside it.",
        stage="align",
        source="HANDOFF.md §2a",
    ),
    "control.align_surface": H(
        "Runs the surface mode: it fits the relief of the subject (joints, cracks, seams) inside the outline you drew. For a subject repainted whole, which leaves no shared picture to match.",
        stage="align",
        source="reveal.py surface_fit",
    ),
    "control.align_tune_fold": H(
        "The seven sliders of Reveal's own page: move, turn, resize, lean and light. Unset ones leave the automatic fit alone. In a field the up and down arrows step it. A change takes effect when the alignment runs again.",
        stage="align",
        source="HANDOFF.md §2a; reveal.py align --help",
    ),
    "control.align_tune_reset": H("Clears the seven values, so the next run is the automatic fit.", stage="align"),
    "control.align_tune_undo": H(
        "Puts the sliders back to the values of the run on screen. Nothing runs.", stage="align"
    ),
    # the review
    "control.align_compare": H(
        "Opens the two photos in the wipe: After on the left of the line, Before on the right, as the exported clip shows them.",
        stage="review",
    ),
    "control.align_mask": H(
        "Lays the changed region over the photo, with a slider for its strength. The mask is the tool's own: where the two aligned photos differ, holes filled, 21 px wider.",
        stage="review",
        source="HANDOFF.md §3.4",
    ),
    "control.align_map": H(
        "Shows the whole before photo with every point the fit rests on. Where no point sits, nothing holds the alignment: look at the edges there.",
        stage="review",
        source=G,
    ),
    "control.align_outline": H("Shows the outline you drew over the two photos.", stage="review"),
    "control.align_edge": H(
        "Opens the wipe with its line on that edge of your subject. An edge that jumps at the line is a shift the fit did not see.",
        stage="review",
    ),
    "control.align_edges_hold": H(
        "Your word that the subject's edges meet. The bar goes on to the clip and does not ask again for this fit and this outline.",
        stage="review",
    ),
    "control.align_no_match": H(
        "Shows the ways on when the photos do not meet: the other match, the fit on a repainted surface, and the sliders. Nothing runs yet and nothing is lost.",
        stage="review",
    ),
    "control.align_to_transition": H(
        "Opens the form of a transition with these two photos filled in. It turns one photo into the other and asks for no shared detail.",
    ),
    # the drawing
    "control.align_canvas": H(
        "Press each corner in turn, or drag a box. By keyboard the arrows move the crosshair 1 %, with Shift 10 %, with Alt one pixel; Enter sets a corner, Backspace takes it back, Escape gives up."
    ),
    "control.align_draw_save": H(
        "Saves the shape in px of the full photo. A new outline replaces the one before; a finished alignment keeps the outline it ran with."
    ),
    "control.align_draw_undo": H("Takes the last corner back."),
    "control.align_draw_cancel": H("Gives up the drawing. The shape saved before stays."),
    "control.align_corners": H(
        "The outline's corners as numbers, x,y; x,y; x,y in px of the full photo. Type them to set an outline exactly, or to bring one over from another job.",
        stage="align",
    ),
    "control.align_draw_subject": H(
        "Draws the subject's outline on the before photo, corner by corner. The inlier map counts its points inside it, and the surface mode fits inside it. One outline per job.",
        stage="align",
    ),
    "control.align_draw_keep": H(
        "Draws a box on the after photo over content no crop may cut, such as a signature or a caption. Any number of boxes.",
        stage="review",
    ),
    "control.align_shape_remove": H(
        "Removes this shape from the job. A finished alignment keeps the outline it ran with."
    ),
    # the export
    "control.align_export_run": H(
        "Aligns once more with the values you reviewed and writes the photos and the clip, in 5.5 to 7.4 s on match_4. A finished export is never overwritten: give the next one another name.",
        stage="render",
    ),
    "control.align_save_clip": H(
        "Puts the clip into your downloads folder. The export stays in the job.", stage="render"
    ),
    "control.align_save_photos": H(
        "Saves the two photos at full size to your downloads folder, on the frame the settings name. Before a clip on After's frame is saved, only the alignment's pair exists, on Before's frame; the button then says so.",
        stage="render",
    ),
    "control.align_open_export": H("Goes to the export: the clip's change, shape, length and frame.", stage="render"),
    "control.align_clip": H("Opens this clip frame by frame, with its two saved photos to compare.", stage="render"),
    # the completed export, its measure and the skeptic
    "control.align_open_finish": H(
        "Goes to the completed export: the after photo's whole frame, with what the before photo never showed filled in.",
        stage="finish",
    ),
    "control.align_done": H("Shows this completed export: its three views, its clips and its field.", stage="finish"),
    "control.align_finish_run": H(
        "Warps the before photo onto the after photo's whole frame, fills in what it never showed, and writes the photos and three clips. A wall pair took about 23 s on 2026-12-26. It needs a surface alignment.",
        stage="finish",
        source="scripts/research/wall_pairs.py render-after",
    ),
    "control.align_view_full": H(
        "Shows the after photo's whole frame. Where the before photo ended, the picture on its side is filled in; the overlay shows where.",
        stage="finish",
        source=R,
    ),
    "control.align_view_real": H(
        "Shows the largest rectangle in which every pixel of the before photo is real.", stage="finish", source=R
    ),
    "control.align_view_4x5": H(
        "Shows the 4:5 window: the one you gave in win45, or the largest one of real pixels.", stage="finish", source=R
    ),
    "control.align_filled": H(
        "Lays the filled-in part over the photo in magenta. Those pixels are made up: the ground's own colours at the bottom, the after photo recoloured at the top. Nothing is measured there.",
        stage="finish",
        source="before_coverage.png",
    ),
    "control.align_measure_run": H(
        "Measures the joints on the photos of one completed export, in about 4 s. The export itself is only read; each measure keeps its own folder under it.",
        stage="measure",
        source="scripts/research/wall_pairs.py verify-after",
    ),
    "control.align_skeptic": H(
        "Writes requests/skeptic_<stamp>.json over the checked completed exports with your words. A Claude session answers with a verdict per export; that answer takes the chip field ungraded away.",
        stage="skeptic",
    ),
    # the copy into fixtures/
    "control.align_fixture_run": H(
        "Copies the two photos into fixtures/ under the name you give, and writes a request with the draft row for its catalogue. Your originals stay where they are.",
        stage="import_fixture",
    ),
    "control.align_fixture_request": H(
        "Writes the request for the catalogue row again, when the photos were copied and the first request was not written.",
        stage="import_fixture",
    ),
    # the chips
    "align.not_tried": H("This way of matching has not run on this pair yet.", stage="align"),
    "align.fixture_copied": H(
        "Both photos were copied into fixtures/ and their sha256s matched the originals.", stage="import_fixture"
    ),
    "align.clip_broken": H("The clip's file does not decode: play it, or make the export again.", stage="finish"),
    "align.below_the_bar": H(
        "The fit finished and misses its mode's bar: at least 30 inliers within 2 px for strict, 12 within 4 px for loose, 85 % of the held-out windows for surface. Check the edges before you use it.",
        stage="align",
        source="reveal.py CFG, MODES",
    ),
    "align.refused": H(
        "The tool could not fit this pair in this mode, and nothing was written: the photos share too little detail, or the surface inside your outline is too small or too faint. The loose mode takes photos that differ more.",
        stage="align",
        source="reveal.py estimate_alignment, surface_fit",
    ),
    "align.failed": H(
        "The run stopped for another reason than the photos' content, and the reason is beside it: a missing photo, a value outside its limits, a missing model.",
        stage="align",
    ),
    "align.no_inlier_on_subject": H(
        "Under a tenth of the points sit inside your outline; the chip says how many. Check the subject's edges in the wipe; the surface mode is the second way to fit it. match_4 reads 0 of 481 on its box and is aligned.",
        stage="align",
        source="STUDIO.md §14",
    ),
    "align.outline_moved": H(
        "The outline changed after the surface mode ran. The result and its export keep the outline of that run; run the alignment again to use the new one.",
        stage="align",
    ),
    "align.stale_shape": H(
        "This shape was drawn on another photo than the job's. Nothing uses it: draw it again or remove it."
    ),
    "align.last_attempt": H(
        "The last run left no result. What you see is the result of the run before it.", stage="align"
    ),
    "align.unchanged": H("The last two runs of this mode wrote the same two photos, byte for byte.", stage="align"),
    "align.ready": H("A finished alignment is there to compare. Nothing runs on this stage.", stage="review"),
    "align.field_ungraded": H(
        "This export carries the smooth field, a correction on top of the fit, and no skeptic's answer names it yet. The joint measure does not count: it reads the same joints the field was made from.",
        stage="finish",
        source="STUDIO.md §14",
    ),
    "align.fit_changed": H(
        "The surface alignment has another fit now than the one this export was made with. The export stands as it is and takes no new measure.",
        stage="finish",
    ),
    "align.filled_in": H(
        "The before photo is real on under 90 % of this view. The script made up the rest: the ground's own colours at the bottom, the after photo recoloured at the top.",
        stage="finish",
        source="STUDIO.md §14",
    ),
    "align.cuts_keep_box": H(
        "This view cuts through a box you marked to keep, before or after the export was made. Nothing is refused: use another view, or give the 4:5 window yourself in win45.",
        stage="finish",
        source=R,
    ),
    # the measures
    "align.method": H(
        "The matcher whose fit won: sift, learned, or surface for the fit on a subject's relief. A name that ends in +sim fitted shift, turn and size only.",
        source=M + "; HANDOFF.md §2a",
    ),
    "align.inliers": H(
        "The matched points the fit kept: strict asks for 30, loose for 12. In the surface mode it counts the held-out windows that agree with the fit. Counts of two matchers do not compare.",
        source=M + "; HANDOFF.md §5b",
    ),
    "align.groove": H(
        "Points matched on the relief inside your outline, the joints, cracks and seams that paint does not hide, in the first of two rounds.",
        source=M,
    ),
    "align.rmse_px": H(
        "How far the kept points land from their partners, in px of the tool's 1600 px copy, before the last polishing step. Strict asks for 2 px or less, loose for 4.",
        source=M,
    ),
    "align.confidence": H(
        "0 to 100, from the points alone: 70 parts for their error, 30 for their number, less when a small shift would match the surroundings better. The surface mode scores its held-out windows instead.",
        source=M + "; HANDOFF.md §3.4",
    ),
    "align.passed": H("Whether the fit met its mode's bars for the number of points and their error.", source=M),
    "align.changed_pct": H(
        "The share of the common area the tool counts as changed between the two photos. The change mask shows where.",
        source=M,
    ),
    "align.auto_exposure": H(
        "The strength, in percent, of the light matching the tool chose for the after photo by itself. 0 when the two photos had the same light, and on the after photo's own frame.",
        source=M,
    ),
    "align.ecc_rho": H(
        "The correlation the last polishing step reached. Empty when that step did not run or was not kept.", source=M
    ),
    "align.peripheral_ssim": H(
        "The likeness of the unchanged surroundings. Its ceiling depends on the scene, about 0.55 for real photos that are aligned: never compare it across pairs.",
        source=M + "; HANDOFF.md §3.4",
    ),
    "align.sharpness": H(
        "How much the likeness of the surroundings drops when the photo moves 3 px. It follows the scene's texture, so it is a diagnostic and no score.",
        source=M + "; HANDOFF.md §3.4",
    ),
    "align.local_max": H(
        "Whether no small shift matches the surroundings better than this fit. No means the points and the picture disagree; the confidence is then cut to 0.6 of itself.",
        source=M + "; HANDOFF.md §3.4",
    ),
    "align.edge_overlap": H(
        "The share of the after photo's edges within 3 px of an edge of the before photo. It cannot see a shift under about 4 px.",
        source=M + "; HANDOFF.md §3.4",
    ),
    "align.luma_distance": H(
        "The distance between the two photos' brightness histograms in the unchanged area. Above 0.05 the tool matches the light by itself.",
        source=M + "; reveal.py CFG expo_auto_bhatta",
    ),
    "align.residual": H(
        "Whether the smooth correction after the homography was kept. The loose and surface modes never use it.",
        source=M,
    ),
    "align.params": H(
        "The seven fine-tune values the run applied, with the light matching the tool chose by itself among them.",
        source=M,
    ),
    "align.share": H(
        "The points inside your outline over all points of the map. The page counts them on each read, so a new outline needs no new run.",
        source=G,
    ),
    "align.spread": H(
        "How much of the before photo the points span: the area inside the line drawn round the outermost ones. The fit speaks for that part; under 15 % the bar asks you to look at the rest.",
        source="views/align.py SPREAD_FLOOR; " + G,
    ),
    "align.saved": H("The clips and the completed exports this pair holds. The export stage lists them."),
    "align.held_out": H(
        "The surface mode keeps a quarter of its windows out of the fit and judges it by them: how many agree within 3 px, and their error in px of the full photo.",
        source=G,
    ),
    "align.wall": H("The seconds the run took, from its record.", stage="align"),
    # a completed export and its joint measure
    "align.field": H(
        "The width in px of the smooth field this export was made with; 0 is the fit alone.", stage="finish", source=R
    ),
    "align.field_max": H(
        "The furthest the field moves a pixel, in px of the before photo. The script caps it at 4.",
        stage="finish",
        source=R + "; wall_pairs.py FIELD_CAP",
    ),
    "align.real_share": H(
        "The share of this view in which the before photo is real. The rest is filled in.", stage="finish", source=R
    ),
    "align.keep": H(
        "The boxes you marked to keep, as the script was given them, and which views hold each one whole.",
        stage="finish",
        source=R,
    ),
    "align.joints": H(
        "How many joints were found on both photos: upright ones, which show a sideways offset, and level ones, which show an offset up or down. A median of one or two joints says little.",
        stage="measure",
        source=V,
    ),
    "align.joint_dx": H(
        "The median sideways offset of the upright joints, After against Before, in px of the before photo; positive is to the right. Empty when no upright joint was found.",
        stage="measure",
        source=V,
    ),
    "align.joint_dy": H(
        "The median offset of the level joints, After against Before, in px of the before photo; positive is down. Empty when no level joint was found.",
        stage="measure",
        source=V,
    ),
    "align.joint_control": H(
        "What the same measure reads when After is moved on purpose by 2 px right and 1.5 px up. The nearer it reads to 2.00 and -1.50, the more its other numbers can be trusted.",
        stage="measure",
        source=V,
    ),
    "align.zones": H(
        "The outline's area in three rows of three, r0c0 at the top left. Each zone shows its joints, their median offset, and what the control reads there.",
        stage="measure",
        source=V,
    ),
    # an export
    "align.export_frame": H(
        "The photo that keeps its frame. After: the after photo stays as it is and the before photo is warped onto it. Before: Reveal's own rule, the other way round.",
        default=STUDIO_FRAME,
        stage="render",
        source="STUDIO.md §14",
    ),
    "align.coverage": H(
        "before_coverage.png: white where the warped before photo has real pixels, black where its frame ended. The clip stays inside the white.",
        stage="render",
        source="reveal.py export_after_frame",
    ),
    "align.decode_frames": H(
        "The frames counted in the finished clip: 137 at 4.6 s and 30 frames a second.", stage="render"
    ),
    "align.decode_size": H("The clip's size in px, read from the finished file.", stage="render"),
    "align.decode_fps": H(
        "The clip's frames per second, read from the finished file. The tool writes 30.", stage="render"
    ),
    "align.decode_darkest": H(
        "The mean brightness of the darkest frame, 0 to 255. A value near 0 means a black frame got into the clip.",
        stage="render",
    ),
    "align.steps": H(
        "The change between neighbouring frames of the finished clip, mean grey difference from 0 to 1 on a 480 px copy. The holds read near 0.",
        stage="render",
        source="media/pair.py",
    ),
}
