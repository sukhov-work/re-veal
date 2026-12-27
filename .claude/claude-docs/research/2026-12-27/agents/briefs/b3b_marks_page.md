# Brief B3b: marks on the page (brush, selection, colours, "this becomes that")

You are builder B3b of the Reveal studio's page (vanilla JavaScript and CSS under `studio/src/reveal_studio/web/`, no
build step). First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and follow it exactly. Then the
design note's section 8, and in `.claude/claude-docs/research/2026-12-27/agents/`: `e_b3a_marks_backend.md` ("Contracts
as built": the six routes, the palette, the meanings, `tool: "whole"`, the order for an align job), `e_b4_directed_any_pair.md`
("Contracts as built": `director/tables`, `director/plan_from_marks`, `director/frames`, a director job from two
paths), `e_f2_editor_view.md` (the editor view: where the picture is drawn, how a panel mounts), `e_select_video.md`
part 1 (what the selection is good and bad at: 1.4 and the measured cases), `e_wave1_integration.md`. Read `DESIGN.md`
and `PRODUCT.md`. Your report: `.claude/claude-docs/research/2026-12-27/agents/e_b3b_marks_page.md`.

## Why
The owner: "i want to be able to simply highlight relevant parts of the picture A/B (or all frames/ frame 1-2-5 etc)
( dynamic, on preview ,with different colors like magic selection in Photosho + rough raw paintbrush mark mode ( you
will infer targets from it + optional descriptio/frames feedback)) and you will use this info to actually build
transition and direct motion , preset , and other settings for best results, essentially instead of me describing
yoou on mismatches that pic A has people that have to transition in to people on pic B and wall has to become window
pane etc , this can be visually annotated."

## What you build (`web/js/marks.js`, `web/css/marks.css`)
1. A marking mode on the editor's picture, for every flow, on any photo of the job (A and B side by side for a pair,
   a before and after or a directed clip; any still of a loop, chosen from the timeline or a strip) and on the shown
   frame of a clip.
2. Tools, in a small bar beside the picture: brush (with a size), "not this" brush, a click that selects, a box, a
   polygon (reuse `web/js/draw.js`), "the whole photo" (`tool: "whole"`), an eraser that removes a mark, undo of the
   last stroke. A stroke is drawn at once in its colour while the pointer moves; on release it is posted as points
   with a radius in the photo's full pixels, and the answer's outline replaces the raw stroke (the region the server
   found). While the server works the stroke stays, dimmed. A refusal shows its sentence beside the picture.
3. Colours: the server's palette of eight. One colour is one thing. The same colour on photo A and on photo B means
   "this becomes that": after a mark on one photo the bar says so and the same colour stays active on the other. A list
   of the marks stands in the right panel's "properties" tab while the mode is on: a swatch, a field for his own word
   ("people", "wall"), the meaning (the server's list; "becomes" by default), which photos hold it, remove. Hovering a
   row lights its outlines on the picture, and hovering an outline lights its row.
4. What the render will not see is dimmed: the route gives each photo's `crop`.
5. "Use the marks": the panel shows what the marks would set, in the server's own words (`GET .../marks/changes`:
   the notes), each as "what it is called on the page: from → to", and one amber button stores them (for an align job
   post the `annotations` list first, then the changes, as the contract says). In a pair or a directed clip of two
   photos that share no geometry the same place offers "make a directed clip from these marks": it opens or uses the
   director job of the same two photos, calls `director/tables` and `director/plan_from_marks`, and renders a 480 draft
   (builder B4's routes; builder B2b builds the `technique` change that opens the sibling job in this wave: use its
   route when it is in the tree, else create the director job from the two paths yourself and say so).
6. A mark on a frame of a clip has the meaning "look here" and a note; it shows on the timeline's marks track (the
   model has that track; builder BW owns `web/js/timeline.js`) and goes to the director with the next request (builder
   B1 reads the marks on the server; you post nothing extra).
7. Keys: `b` brush, `n` not this, `v` click select, `e` eraser, digits 1 to 8 the colours, `[` and `]` the brush size
   while the mode is on, Escape leaves the mode. Add them to the keys list. Every tool has a hint in
   `registry/hints_marks.py` (builder B3a made the file for the meanings; you add the tools' rows).

## You own
`web/js/marks.js`, `web/css/marks.css`, `registry/hints_marks.py` (your rows). Edit-only: `web/index.html` (your tags),
`web/js/viewer.js` and `web/js/editor.js` (the overlay's mount on the picture and the mode's switch; builder BW owns
both and edits them in this wave: re-read before each edit, a few lines), `web/js/draw.js`, `tests/test_page.py`,
`tests/test_server.py` (the pinned lists), `tests/test_registry.py` (the hint counts).

## Acceptance (drive with real pointer events in your headless Chrome; quote what you observed and save pictures)
- On a new pair job of `mismatch_3` (photos by path from `fixtures/`): a brush stroke over the man in yellow on photo
  A gives a region in under 2 s; a "not this" stroke cuts it; the same colour on photo B marks a man there; the panel
  lists one thing on both photos; "make a directed clip from these marks" ends in a 480 draft of a director job, and
  you look at its montage and say what you see, including what looks wrong.
- On a new loop job of the angel stills: two marks of one colour on the two stills, "use the marks", a 480 draft whose
  record's plan holds the `leg_anchors` rows.
- On an align job of `wall_1`: a mark with the meaning "the subject" becomes the outline that the surface fit reads.
- A reload keeps every mark. A job made before today shows no mark and the mode still opens.
- The detector at 0 on the editor with the mode on, at 2560×1440, 1440×900 and 1280×800.
- `make -C studio qa` and `make -C studio test` green.
