# Brief FX-B: the fix round on the editor (the settings panel, the timeline, the picture, the takes, the marks)

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/fx_common.md` and follow it. Your report:
`e_fx_b_editor.md`.

## Yours, in this order
1. **The drive's defects in the editor** (`e_acceptance.md`): D1 (with a length change waiting, the mark's panel edits
   another frame and can delete another mark's note), D2 (a mark set on a leg's preview is out of sight after a
   reload), D5 and every other FAIL row that names the editor, the timeline, the marks or the keyboard. Reproduce each
   with real clicks first.
2. **Plain names on every setting** (ruling 5, P1 finding 7): `knobRow` (`web/js/inspector.js:49`), a leg's panel, a
   beat's panel (P3 finding 28: "from frame 27 to 82", a switch "leave this beat out"), the list of unsaved changes
   (it says `aspect` where the form says "shape"). The key shows in the hint and while Option is held. "the whole
   clip" is printed only where a setting acts on less; P3 finding 25 (2.1, not 2.0999).
3. **A setting that cannot act** (ruling 6, P1 finding 6; FX-S builds `acts` and `same`): dimmed with its reason; the
   sentence after a byte-equal preview; the amber "use the marks" held when the server says the marks change nothing.
4. **A new result plays** (P2 finding 8) once by itself; after a change of length the old clip plays, then the new
   one. **The picture stays in its place** (P2 finding 9): the bar keeps one height, the "before, now" line lies over
   the picture, nothing shifts or shrinks while a preview loads (measure the picture's box before, during and after:
   equal to the pixel).
5. **Takes with pictures** (P2 finding 10, ruling 9; FX-S builds the fields): a row of takes under the picture or
   beside the timeline in place of the list of names, each with its thumbnail and its `what`, the kept one starred,
   previews leaving when a newer one comes; "keep this one" also on a preview.
6. **The timeline reads as a timeline** (P2 findings 12 and 23, P3 findings 30 and 31): each bar filled with frames of
   its clip (the frames are served: `…/render/<kind>/<name>/frame/<i>`; load them lazily, a few a bar by its width);
   a bar for the camera's move of a directed clip (FX-S adds the item); more height and more open settings on a large
   window; the end handles visible on the chosen bar and on a transition's end at rest; a card's "frames 11 to 21"
   shades that range.
7. **Marks** (P2 findings 15 and 16, P3 finding 29): `too_much` holds the amber button and offers "near the stroke" in
   that line; the dark strips on a photo say "outside the clip's frame"; a HEIC photo takes marks once FX-S serves it.
8. **Keys and hints** (`_followups.md` row 19, P2 finding 21): a curve's points by the keyboard (Tab to a point, arrows
   move it, Delete removes it); no hint for 2 s after a press or while the control under the pointer changes, and
   never over the tools.
9. **Only if all the above is done and green**: P2 finding 18, the presets of a pair shown as small moving pictures of
   his own two photos (a strip of three frames a preset at 240 px, made once per job by the relation stage or by a
   preview call: say what it costs in seconds, and stop if it needs a change in `transitions.py`).

## You own
`web/js/editor.js`, `timeline.js`, `changes.js`, `inspector.js`, `viewer.js`, `marks.js`, `live.js`, `plan.js`,
`draw.js`, `graph.js`, `sequence.js` (but its bar rows, which are FX-A's), `web/css/editor.css`, `timeline.css`,
`marks.css`, `viewer.css`, `plan.css`, `sequence.css`, `studio.css`, and the text tests of those in
`tests/test_page.py`. Edit-only: `web/index.html`, `web/js/core.js`, `tests/test_server.py` (the pinned lists),
`registry/hints_editor.py` and `registry/hints_marks.py` for a new control's hint (FX-A owns the hints tables: add
rows, change none of its sentences). Not yours: the bar and the flows' own scripts (FX-A's), every Python module
(FX-S's).

## Acceptance
- D1 and D2 no longer happen, shown by the same clicks.
- No script key stands as a label in the settings of a pair, a leg, a beat or a before and after; a text test holds
  it.
- A moved slider: the picture's box is equal to the pixel before, during and after the preview; the new clip plays
  once.
- At 1440×900 and 1280×800 the editor still shows the picture, the takes, the timeline and the step series without a
  scroll; at 2560×1440 the timeline and the settings use the room.
- Every control you added or changed was pressed once in a drive; the list is in the report.
- `make -C studio qa` and `make -C studio test` green; the detector at 0 on the editor of one job per flow, with the
  marking mode on and with the director's tab open, at 2560×1440, 1440×900 and 1280×800.
