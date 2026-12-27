# Brief BW: the editor's wiring (what the first build left, live previews, a leg's speed curve on the timeline)

You are builder BW of the Reveal studio's page. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md`
and follow it exactly. Then the design note's section 7, and in `.claude/claude-docs/research/2026-12-27/agents/`:
`e_f2_editor_view.md` IN FULL (the editor as built, what was driven, what was not), `e_f3_timeline_model.md`
("Contracts as built"; its notes for the page), `e_f1_changes_chain.md` ("Contracts as built"),
`e_b4_directed_any_pair.md` (`director/frames`, `dPreviewFrames`), `e_wave1_integration.md` (its list "for wave 2").
Read `DESIGN.md`. Your report: `.claude/claude-docs/research/2026-12-27/agents/e_bw_editor_wiring.md`.

## Why
The owner: "there should be more settings and they should provide more diret feedback of what they affect"; "the
timeline itself should be more interactive with ability to add/change properties and stuff for the frames, retime ,
etc ( think e.g final cut ) ... make sure timeline really gives us control over clip(s)". The first build of the editor
(builder F2) drew the view and the timeline and stored edits; several controls were built and never driven, and a
changed setting still shows nothing until he renders.

## What you build
1. **Finish and drive what F2 left** (its report's "not done"): "render this part" (`work/render` with `steps`, placed
   on the timeline by `source.part.offset`), "go on from this clip" (`base_differs`, the item's `go_on` request, the
   route `work/base`), redo, zoom, a box or a point of a plan drawn on the picture, the chain's steps and its stop in
   the bar. The branch of `renderPanel` that `web/js/editor.js` wraps moves into `web/js/panels.js`. Each is driven
   with real clicks; a control that cannot be made to work is removed, never left dead.
2. **A setting shows its effect without a full render.** A switch "live" in the properties tab, on by default. When a
   setting changes and the pointer is released:
   - a pair: a 480 draft starts by itself (about 3 s) and the picture shows the same frame of the new draft beside the
     old one (the comparator's A/B exists), with the changed setting named above it;
   - a loop: the changed leg alone renders ("render this part", about 5 s at 480 px) and plays in place; a change that
     acts on the whole clip (an effect, the matte) says so and waits for his press;
   - a directed clip: the frames at the playhead and at the changed beat's middle render through `director/frames`
     (builder B4 measured about 5 s through the server against 0.3 to 1.8 s for the bare renderer: find where the time
     goes and say; do not change `scripts/research/director_render.py`);
   - a before and after: the fine-tune already moves the picture at once (`alPreview`); keep it.
   A newer change cancels a preview that has not started. One preview at a time. The record of a preview draft is a
   normal draft; previews never count as candidates on the review page (say how you keep them apart, with the server
   builder's fields, not by a name pattern in the page).
3. **A leg's speed curve on the timeline.** Builder BC adds, in this wave, a default-off plan key `curve` on a loop's
   leg (a list of points `[u, t]`: `u` the share of the leg's frames, `t` how far the change has come; it replaces the
   leg's `ease` when present) and puts into the timeline's model, per leg, `curve: {points, change, ease_points}`
   (`ease_points` is the present ease as points, so the page can draw it before he edits). Draw the curve inside the
   leg's bar. A point is dragged up and down and left and right between its neighbours; a double press on the line
   adds a point; Delete removes the selected one; "back to the ease" removes the key. Each release posts one change of
   the whole list. Read BC's "Contracts as built" in `e_bc_leg_curve.md` as soon as it exists; until then draw from
   `ease_points` of a fixture in your probe folder.
4. **What a setting acts on** is shown for every setting that has a row in `registry/affects.py`, not only the focused
   one: a small word beside the setting ("this leg", "the whole clip", "the box on the picture"), and the highlight on
   focus as built.

## You own
`web/js/editor.js`, `web/js/timeline.js`, `web/js/changes.js`, `web/js/inspector.js`, `web/js/viewer.js`,
`web/js/panels.js`, `web/css/editor.css`, `web/css/timeline.css`, `registry/hints_editor.py`, and a new
`server/routes_preview.py` with its test if the previews need a server field or route (keep it small; builder F1's
`runner/process.py` and `jobs/work.py` are edit-only for you, for a field that marks a preview draft). Edit-only:
`web/js/plan.js`, `web/js/director.js`, `web/js/align.js`, `web/js/pair.js`, `web/index.html`, `tests/test_page.py`,
`tests/test_server.py`, `tests/test_registry.py`, `tests/test_views.py`. Builders beside you: B1 (`web/js/look.js`; the
director tab's mount in `web/js/editor.js` is edit-only for it), B3b (`web/js/marks.js`; the overlay's mount in
`web/js/viewer.js` and `web/js/editor.js` is edit-only for it), B2b (`web/js/home.js`, `web/js/next.js`; the "keep this
one" button's place in `web/js/editor.js` is edit-only for it), BC (Python and `scripts/research/loop_seq.py`).
Re-read a file before each edit.

## Acceptance (real clicks in your headless Chrome on new jobs; quote what you observed)
- A pair job of `match_4`: moving the seconds slider ends, with no other press, in a new draft and an A/B of the same
  frame; a second move before the first preview started cancels it.
- A loop job of the angel stills: a changed `n` of one leg plays that leg alone within 10 s; a curve point dragged on
  a leg survives a reload, and the 480 draft's record holds the `curve` key (when BC's key is in the tree; else say).
- A director job of `mismatch_3`: a moved beat's end shows two new frames; "go on from this clip" on an older draft
  makes a later change land on that draft's plan.
- Every control of the editor was pressed once in a drive, and the list of presses with their results is in the report.
- At 1440×900 and 1280×800 the editor still shows the picture, the timeline and the step series without a scroll.
- The detector at 0 on the editor at 2560×1440, 1440×900 and 1280×800.
- `make -C studio qa` and `make -C studio test` green.
