# Brief FX-A: the fix round on the bar, the flows' pages, the start screen and every sentence

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/fx_common.md` and follow it. Your report:
`e_fx_a_bar_flows.md`.

## Yours, in this order
1. **The defect that loses his settings** (critique P1 finding 1, the drive's D8): `alVal` (`web/js/align.js:273`)
   reads the tab's state and the last run, never the pending value. Reproduce it with real clicks first (frame,
   length, shape of a before and after; "save the clip"; "save another" after a first clip; the same from the strip
   view), fix, and show that the field, the bar, the timeline and the request name one value. Check the same read in
   every other flow's settings (`finish`, `measure`, the pair's and the director's forms).
2. **The bar tells the truth** (rulings 3, 4, 10): P1 findings 2, 3 and 5; P2 findings 13 and 22; the paused chain's
   row and its press (ruling 1; FX-S builds `paused` and `resume`); the drive's D6 ("ask for a second look" from the
   editor with no `claude` program); "two controls that do one thing" (keep the ones the critique names).
3. **Two unrelated photos** (P1 finding 4, ruling 7): one stop at most before a clip or a plain question; the chip and
   the bar print `measured` and `asks` from the server (FX-S); after a refusal the bar says what the CHOSEN technique
   still needs, not another recipe's advice (`registry/hints_marks.py:128`); when the marks decide no plan, the one
   amber button is "let the director plan it from these marks, $1.00 at most" (a press, never a start by itself;
   `_followups.md` row 17); a directed draft whose take has `no_still` says on the clip, in his words, that two
   pictures lie over each other in the pane for a while because this clip has no generated still, and that making one
   is not built yet (`_followups.md` row 16).
4. **The names** (ruling 5, P1 finding 7) are FX-B's in the settings panel; yours are the sentences: rewrite the hints
   the critique quotes (`registry/pair.py:89-147` hints that quote the command line; "default 0 · loop_seq.py",
   "SCHEMA.md", "required" where a word exists), P2 finding 19 ("note a fault", the track "faults"), P3 findings 24,
   26, 27, and every sentence that decision 5 made false (`_followups.md` row 1: `registry/hints.py:317, 385, 412`,
   `hints_pair.py:103, 107`, `hints_director.py:83`, `hints_shell.py:111`, and `registry/loop.py:257`; the guide
   `studio/GUIDE.md` is rewritten by the records agent, not by you), plus the list of untrue sentences in `e_b2b_first_cut.md`. `registry/loop.py:257` is
   pinned by `tests/test_loop_snapshot.py`, which no builder ever regenerated: for this one sentence the main thread
   allows the snapshot to move ONCE. Change the sentence, update the snapshot by the smallest edit that makes it green
   (the one string, by hand, never a regeneration of the file), and quote the diff of the snapshot in your report.
5. **The rail and the start screen** (P2 finding 11, ruling 8; FX-S builds the rows): the kept jobs and the five
   newest first, a thumbnail a row, "put away" on each row, "show the jobs put away", one list in place of two.
6. **The director's tab** (P2 finding 14): the cards of the clip on screen; the others folded under their clip's name.

## You own
`web/js/next.js`, `home.js`, `rail.js`, `align.js`, `pair.js`, `director.js`, `look.js`, `panels.js`, `strip.js`,
`pick.js`, `boot.js`, `sequence.js` (its bar rows only), `web/css/shell.css`, `align.css`, `pair.css`, `director.css`,
`look.css`, the hints tables (`registry/hints*.py`), `registry/called.py`, `registry/loop.py`, `registry/pair.py`,
`registry/align.py`, `registry/director.py` (their sentences), and the text tests of those in
`tests/test_page.py`, `tests/test_prose.py`, `tests/test_registry.py`. Edit-only: `web/index.html`,
`tests/test_loop_snapshot.py` (item 4, one string), `web/js/core.js`. Not yours: `web/js/editor.js`, `timeline.js`,
`changes.js`, `inspector.js`, `viewer.js`, `marks.js`, `live.js`, `plan.js` (FX-B's), every Python module but the
registry's sentence tables (FX-S's).

## Acceptance
- A before and after's changed frame, length and shape are in the saved clip's record; the drive that showed the loss
  now shows the values.
- After a full render of a pair the amber button gives the file; the grade form is one press away in the strip view
  and nowhere in the bar.
- His own job `pair_mismatch_3_20261226-235929` (read-only: open it, press nothing that writes) no longer opens on
  "Grade round 1." as its one next step.
- Two unrelated photos (`mismatch_5`, the sun and the galaxy): the walk from the start screen to a clip or to the one
  question, with the count of stops and the sentences he met.
- No sentence on the page says a full render waits for a grade; the snapshot's diff is one string.
- `make -C studio qa` and `make -C studio test` green; the detector at 0 on the start screen and on one job per flow
  at 2560×1440, 1440×900 and 1280×800.
