# FX-B: the fix round on the editor

**Eight of my brief's nine rows are built, and I drove them on the server as FX-S finished it.** The ninth row, the presets as
moving pictures, goes to the backlog on the main thread's word.

- With a length change waiting, a fault's note and its removal stay on their own frame (D1).
- A preview takes no mark, so none is lost with it (D2).
- A loop cannot be left with a leg from a still to itself, and its job opens after the render (D9).
- No script key stands as a label of a setting.
- The picture keeps its box to the pixel while a preview renders, and the new clip then plays once.

Gates, from 21:30 to 21:51 on my final page: `make -C studio qa` green with 1,727 unit tests; `make -C studio test` green, 1,802 passed, 1 skipped. FX-A
saved `js/next.js` and `tests/test_page_bar.py` while they ran.

Asked of the main thread: nothing. What the next builder must know:
- A mark on the timeline is known by its own frame (`tlFrameOf`), never by its place.
- `renderViewer` no longer builds the picture's box again in the editor.
- The recipe's line `#nextRecipe` moves between the bar and the right panel.

Short forms: D1 to D12 are the drive's findings (`e_acceptance.md`, F1 to F12 there). C6 to C31 are the critique's findings by
their numbers (`e_critique.md`). R17 and R19 are rows of `_followups.md`. FX-A built the bar and the flows' pages in this round,
FX-S the server. A take is a clip of a job as the row under the picture shows it. A preview is the small draft that a moved
setting starts by itself. The marking mode is the tools behind "paint marks". Paths are under
`studio/src/reveal_studio/web/`, and jobs under `benchmarks/runs/2026-12-27/studio/`.

## Findings
| # | What | Place of the fix | State |
|---|---|---|---|
| D1 | with a length change waiting, a mark's note or removal lands on another frame | `js/editor.js` `edWireProps`, `ED_ACT.unmark`; `js/timeline.js` the Delete key, `tlDown`; `js/marks.js` `mkFrame` button: the mark's own frame in place of the mapped one | fixed. Before (20:40, job `loop_fxb_d1_20261227-204039`): the note went to frame 16, and "take the mark off" made a mark on 14. After (21:04, `loop_fxb_d1_20261227-210429`): one mark, frame 20 with its note, drawn at place 24 of the waiting plan, and it goes. Test `test_a_mark_is_known_by_the_clips_own_frame` |
| D2 | a mark set on a preview is out of sight after a reload | `js/timeline.js` `tlBar`, `tlHead`, `tlMark` (also the key M): off on a preview or a part | fixed. Before: a mark set on `two_poses_s1` was gone after a reload. After: the press says that a preview leaves, and sets nothing. The painting tools take no frame of a preview. Test `test_a_preview_takes_no_mark` |
| D9 | a leg and the hold after it deleted, then a render: the job never opens | `js/timeline.js` the Delete key and the button "remove"; what the timeline lets him delete is measured first | fixed on both sides, driven. Before (20:41, `loop_fxb_d9_20261227-204120`): two Deletes left "still 0, still 0 → 0", and the page stood still after the render. After (21:04, `loop_fxb_d9_20261227-210406`): the second Delete is refused ("That would leave a leg from a still to the same still, and it would show nothing. Remove that leg first."), the draft renders, the job opens after a reload. The rule is FX-S's; the page posts Delete and "remove" for every step of a loop and shows the answer. What he can take away: any leg or hold but the first hold, unless a leg from a still to itself would stay |
| C6 | a setting that cannot act is reported as a change | `js/inspector.js` `knobRow`, `js/editor.js` `edActsOn`, `js/live.js` `pvLookAt`, `js/marks.js` `mkBarRow` | fixed and driven on `pair_fxb_box_20261227-204317`: three settings are dim with the server's reason; a zoom of 0.23 on one scene gives "This changed nothing in the picture." in the bar, amber "take it back"; with the preset luma "use the marks" is held with the reason |
| C7 | script keys as labels | `js/inspector.js` `knobRow`, `js/plan.js` `peRow`, `js/editor.js` `edTidySet`, `js/changes.js` `workWords` | fixed. A crawl of 189 labels on the finished server (a transition, a loop, a directed clip, a before and after, a sequence; nothing chosen and each bar chosen) found no script key; "plan", "concept", "shape" and "name" stand as words. The key stands in the hint and behind Option. Test `test_no_setting_is_labelled_by_the_scripts_key` |
| C8 | a new clip opens paused on frame 0 | `js/live.js` `pvShow`, `js/viewer.js` `loadRender` | fixed: a new clip plays once, then rests (a transition in its middle). A preview 5.3 s long after one of 2 s: the old clip played 0 to 164 on "before", then the new one on "now". A leg shown alone goes on playing, as the critique asks to keep it; two frames of a directed clip do not play |
| C9 | the picture moves by 42 px and shrinks while a preview loads | `css/editor.css` (the bar's height, the line over the picture), `js/viewer.js` `renderViewer` | fixed. Before: the picture went from 382×509 to 0×0 to 357×476 and moved by 33 px. After, sampled on every animation frame from the slider's release to the end of the play: one box, 374×498.7, in three new previews. An earlier run had one frame at 360×480 while the new picture loaded; that is fixed and those three runs came after it. Test `test_a_new_clip_plays_once_and_the_picture_stays` |
| C10 | takes are a list of names | `js/editor.js` `edClips`, `edKeep`, a new row of takes | fixed and driven: a row of takes with pictures, each named by its changes ("The clip's length 5.5 → 1.4"), a star on the kept one, one preview at most, "keep this one" on a preview. Test `test_the_takes_are_pictures_and_the_kept_one_has_its_star` |
| C12, C23 | the timeline has no frames in its bars, no camera bar, no visible handles | `js/timeline.js` `tlBarOf`, `tlRows`; `css/timeline.css` | fixed and driven: up to 14 frames a bar, fetched when they come into view; a bar for the camera's move; rows 1.3 times as high from 1000 px and 1.75 times from 1300 px (188 → 268 px at 2560×1440); a grip on a transition's end at rest and stronger grips on the chosen bar |
| C15 | a region ten times its stroke keeps the amber button | `js/marks.js` `mkSay`, `mkBarRow` | fixed and driven: "That is far more than you painted." with "near the stroke" and "it is right" in the line; the amber button is off until one is pressed |
| C16 | a HEIC photo takes no mark | `js/marks.js` `mkPhotos`, `mkNone` (FX-S serves the picture) | fixed and driven on `pair_fxb_heic_20261227-210637`: both HEIC photos stand in the tools about 4 s after the press, and a stroke takes the person |
| C17 | red numbers with nothing wrong; "step", "dexp", "blend t" | `js/timeline.js` `tlSeries`; `js/viewer.js` `showFrame` | fixed: a bar is red only when crossed; the track is "movement"; the picture's corner says the frame and "generated", the rest stands in the strip view |
| C19 | two things are called "mark" | `js/timeline.js` `tlBar`, `tlHead`, `tlRows`; `js/editor.js` `edMark` | fixed: the timeline's press reads "note a fault", the track "faults" |
| C20 | a raw file error in red | `js/viewer.js` `loadRender` | fixed on the page: "The clip could not be read. Open it again." (read in the source, the fault itself was seen once by the critique) |
| C21 | a hint covers the tools after a press | `js/core.js`, the hover listener | fixed: none for 2 s after a press; none for a control drawn under a pointer that stands still. Measured on 11 controls: the hint covers no button or field of the page (before the last change it covered "note a fault" and the zoom). Test `test_no_hint_opens_right_after_a_press_or_over_the_tools` |
| C22 | settings and a bar beside "share no geometry" | `js/editor.js` `edProps`, `js/timeline.js` `tlDraw` | fixed with FX-A's `cutAsks`: beside the stop of two unrelated photos (`pair_fxb_stop_20261227-204853`) no setting and no bar stands |
| C25 | "2 → 2.0999" | `js/timeline.js` `tlTrim` | fixed: six presses of ] on 5.3 s gave 5.5 s; the length is counted in frames |
| C27 | "You edit another plan" on a transition | `js/editor.js` `edOther` | fixed: "You edit other settings" on a transition and a before and after |
| C28 | a beat's settings read `window [0.3,0.92]`, `skip: false` | `js/editor.js` `edBeat` | fixed: "from frame 27 to 82" and the switch "leave this beat out"; both driven, each posts what the timeline's handle posts |
| C29 | the dark strips on a photo have no word | `js/marks.js` `mkShapes` | fixed: the widest dark strip says "outside the clip's frame" |
| C30 | "frames 11 to 21" marks no range | `js/timeline.js` | fixed and driven: "frames 1 to 3" of a card shades frames 1 to 3 over all rows; a press on the timeline takes it away |
| C31 | settings folded while the window has room | `js/editor.js` `edTidy`, `js/inspector.js` `knobRows` | fixed: folds open where the panel has room (all 14 settings of a transition at 2560×1440), and a fold you closed stays closed |
| two controls | "discard" twice; "render a 480 draft" after a preview that is that clip; "keep this one" off on it | `js/changes.js` `workBox`, `workRow`; `js/editor.js` `edKeep` | fixed: "discard" and "keep this one" show in the panel and the takes only while the bar has none; after a preview the bar offers no second 480 draft; the "mp4" link left the editor |
| R17 | matched points print raw outside the mode; marks that decide nothing leave the amber button on the refused press | `js/changes.js` `workWords`; `js/marks.js` `mkBarRow` | fixed: matched points are counted in the list of changes; the amber button of undecided marks is FX-A's row in `next.js` |
| R19 | a curve's points have no keys | `js/timeline.js` | fixed: Tab goes from the chosen leg to its points, the arrows move one, Delete takes it away; driven on `loop_fxb_d2_20261227-204517` |
| small (drive, 7 and 10) | after "mark what becomes what…" the bar keeps the stop's button until a stroke; "13 matched points" beside "5"; "+ hold" adds one frame | `js/marks.js` `mkAsk`, `mkPairs`; `js/timeline.js` `tlAdds` | fixed: both places count 5 matched points, the border's are left out; "+ hold" adds 12 frames; the stop's button after "mark what becomes what…" is FX-A's `pressNext` |
| unpressed (drive, 10) | clear, reset and remove in a bar's settings; `seq`, `curve`, `through`, `rife_scales`, `leg_anchors`; the graph's controls | pressed once in my drive | fixed: pressed once, each stored in words: `curve`, `through`, `rife_scales`, `leg_anchors`, `margin`, `seq` of a loop; `anchors` of a pair; `damp`, `arrive`, `times`, `a_group` of a directed clip; clear, reset, remove, + hold, + transition; the graph's own buttons |
| C18 | presets as small moving pictures | a stage or a route on the server | left for the backlog, see "Not done" |
| D5 | one "not this" stroke cuts a whole person away | `scripts/research/select_region.py` | FX-S's, by the common part's table |
| D3, D4, D6, D7, D8, D10, D11, D12 | the rules' card, the bar, the before and after's settings, the recipe chip, the tick boxes | other files | FX-A's and FX-S's; in the editor a tick box of D12 shows only once its value is changed |

## How the editor reads now
| Place | Before | Now |
|---|---|---|
| under the picture | a list of names at the picture's head | a row of takes, 48 px high: picture, what changed, kind and length, a star on the kept one |
| the bar | 48 to 110 px, with the recipe's line in it | 48 px once a job has a clip; the recipe's line stands in the right panel with nothing chosen |
| the picture of a loop at 1280×800 | 302×389 (the drive's measure) | 309×399, with the takes under it |
| the timeline | stills in the bars, 188 px at every size | frames of the clip in the bars; 188 px at 900 px of height, 268 px at 1440 |
| a setting | its key, and "the whole clip" beside it | its name over its control; a place only where it is less than the whole clip; dim with a reason where it cannot act |
| a message | a line that pushed the picture down | over the picture's foot |

New hint rows: `control.ed_take` (in place of `control.ed_clip`, which left FX-A's table with its control), `control.mark_off`, `editor.stopped`, `chip.ed_broken`,
`chip.ed_failed`, `preview.same` in `registry/hints_editor.py`; `control.mk_near`, `control.mk_right`,
`marks.page_too_much`, `marks.page_big`, `marks.page_big_why`, `marks.page_dead` in `registry/hints_marks.py`. No new colour,
font or shadow, and no new key kept by the browser.

Beyond the list I read two more keys of the server. A job with a file that cannot be read says which one at the top of the
panel (`broken`). A waiting change whose render failed says so in the list of changes (`failed`); driven
with a render that I stopped. The first one I did not drive, since no job of mine had such a file.

A value typed and followed at once by a press on another button is no longer lost on a transition and a loop (`sqPost`). Driven
on both: 1.4 s typed on a transition, then "render full", gave a full clip of 42 frames; 13 frames typed on a leg, then the same
press, sent the change first and the render second.

## Tests and their mutations
Eleven tests in `tests/test_page.py` are new, under "the fix round of the editor", and seven older ones changed. I applied 13
mutations one by one to a copy (`scratchpad/fx_b/mut.py`). Twelve turned their test red at once. The one that takes the star
off stayed green, so I sharpened that test, and it is red now.

Four pinned assertions moved on purpose:
- "keep this one" is no longer shut on a preview;
- the two groups of the old list of clips are gone;
- fewer kinds of bar are named beside a setting;
- a changed value is sent through `sqPost`.

## Driven
On my own server, port 8477, with real mouse and key events at 1440×900. Scripts in `scratchpad/fx_b/`, pictures in
`benchmarks/runs/2026-12-27/studio/agents/pictures/fx_b/`.

Each control I added or changed was pressed at least once:
- the takes: a take, the photos, "keep this one" on a preview, the photos of a before and after, the arrows and Enter;
- the timeline's bars: Delete, "remove", "split", "duplicate", `]` six times, a drag of a leg's end, "+ hold", "+ transition";
- a drag of the hold of still 1 to the left, which is refused with the same sentence as a Delete;
- the faults: "note a fault", its note, "take it off", Delete on one while a length change waits, the frames link of a card;
- the pace: Tab to a point, the arrows, Shift with an arrow, Esc, Delete, Cmd-Z, "back to the ease";
- the settings: a beat's two frames, "leave this beat out", a fold, "live", clear and reset, "take it back", Option held;
- the preview's line: "before", "close", "the whole clip", the two frames of a directed clip;
- the marks: a stroke, "near the stroke", "it is right", "use the marks", the same button held.

By script, not by a press: opening a job, choosing "luma", and opening every fold before a label was read. I
opened three jobs of other agents to look at them, and changed nothing in them: `loop_angel_portrait_20261227-182320`,
`sequence_window_20261227-184824` and `sequence_transition_and_2_20261227-192743`. The page threw no exception in any drive.

## The detector
`impeccable detect --no-advisory` through the DevTools port, 21:30 to 21:34 on the final page, with nothing else on that Chrome: 54 scans, 0
findings. The scans are a loop, a transition, a directed clip, a before and after and a sequence. Each was scanned with
nothing chosen, with a bar chosen, in the marking mode and with the director's tab open (a sequence has neither of the last
two), at 2560×1440, 1440×900 and 1280×800. A gradient title that I planted as a control was found. No state scrolls the
window, and the timeline ends 8 px above its foot in each. FX-A's scans had found a label without padding
and a count half covered on a short bar; both were fixed before this run.

## Not done
- **The presets as small moving pictures** (C18, row 9 of the brief). `transitions.py` needs no change: its command line makes
  three frames of one preset at 240 px in 1.2 s (`--seconds 1 --fps 3 --max-long 240`, measured twice on `match_5`), so seven
  presets take about 8.5 s a job. It needs a stage or a route on the server that makes them once per job.
- The sentence for a clip that could not be read (C20) was read in the source and not seen in a drive: nobody could repeat the
  fault.
- The pressed keys were not tried in Safari, and no screen reader read the takes or the points of the pace.

## A mistake of mine
At 21:30 I stopped my own test run with `pkill -f "make -C studio test"`. The command also ended the runs of FX-A and FX-S, both at
81 % (their logs close with "Error 143"). I told both at once that no test of theirs had failed and that the run has to start
again. The rule was to stop by pid.

## Processes and jobs
All stopped by pid, and both ports are free since 21:34. The server on port 8477 ran as 49085, 51955, 75256, 78926 and 18295.
The headless Chrome on port 9477 ran as 49105, which ended by itself about 21:27, and as 18328.

My jobs, all put away from his list: `loop_fxb_d1_*` (3), `loop_fxb_d2_*` (2),
`loop_fxb_d9_*` (2), `pair_fxb_box_20261227-204317`, `pair_fxb_stop_20261227-204853`, `pair_fxb_heic_20261227-210637`,
`director_mismatch_3_20261227-204615`, `align_fxb_ba_20261227-205451`. The server knew no such mark when I made the first ones, so I put those away by hand at 21:23. `loop_fxb_d9_20261227-204120` holds the broken plan of D9, made on the old page. I never opened
`loop_angel_20261227-185750`. My stand-in for `claude` only fails, and nothing started it.

No reader without the session's context read this report.
