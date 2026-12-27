---
reader: the main thread, then the next session; neither saw this work
shape: report
date: 2026-12-27
---
# FX-B: the fix round on the editor (in work)

**State at 20:15: no edit made yet.** The three reviews, the page's scripts and the timeline's model are read. The tree is
locked until the file `.git/wip-snapshots/verify_seq_done` exists. The table names each finding, the place of its fix and
its state.

Short forms: D1 to D12 are the drive's findings (`e_acceptance.md`, F1 to F12 there). C1 to C31 are the critique's
(`e_critique.md`). R17, R19 are rows of `_followups.md`. Paths are under `studio/src/reveal_studio/web/`.

## Findings
| # | What | Place of the fix | State |
|---|---|---|---|
| D1 | with a length change waiting, a mark's note or removal lands on another frame | `js/editor.js` `edWireProps`, `ED_ACT.unmark`; `js/timeline.js` the Delete key, `tlDown`; `js/marks.js` `mkFrame` button: the mark's own frame in place of the mapped one | open |
| D2 | a mark set on a preview is out of sight after a reload | `js/timeline.js` `tlBar`, `tlHead`, `tlMark` (also the key M): off on a preview or a part | open |
| D9 | a leg and the hold after it deleted, then a render: the job never opens | `js/timeline.js` the Delete key and the button "remove"; what the timeline lets him delete is measured first | open |
| C6 | a setting that cannot act is reported as a change | `js/inspector.js` `knobRow`, `js/editor.js` `edActsOn`, `js/live.js` `pvLookAt`, `js/marks.js` `mkBarRow` | open |
| C7 | script keys as labels | `js/inspector.js` `knobRow`, `js/plan.js` `peRow`, `js/editor.js` `edTidySet`, `js/changes.js` `workWords` | open |
| C8 | a new clip opens paused on frame 0 | `js/live.js` `pvShow`, `js/viewer.js` `loadRender` | open |
| C9 | the picture moves by 42 px and shrinks while a preview loads | `css/editor.css` (the bar's height, the line over the picture), `js/viewer.js` `renderViewer` | open |
| C10 | takes are a list of names | `js/editor.js` `edClips`, `edKeep`, a new row of takes | open |
| C12, C23 | the timeline has no frames in its bars, no camera bar, no visible handles | `js/timeline.js` `tlBarOf`, `tlRows`; `css/timeline.css` | open |
| C15 | a region ten times its stroke keeps the amber button | `js/marks.js` `mkSay`, `mkBarRow` | open |
| C16 | a HEIC photo takes no mark | `js/marks.js` `mkPhotos`, `mkNone` (FX-S serves the picture) | open |
| C17 | red numbers with nothing wrong; "step", "dexp", "blend t" | `js/timeline.js` `tlSeries`; `js/viewer.js` `showFrame` | open |
| C19 | two things are called "mark" | `js/timeline.js` `tlBar`, `tlHead`, `tlRows`; `js/editor.js` `edMark` | open |
| C20 | a raw file error in red | `js/viewer.js` `loadRender` | open |
| C21 | a hint covers the tools after a press | `js/core.js`, the hover listener | open |
| C22 | settings and a bar beside "share no geometry" | `js/editor.js` `edProps`, `js/timeline.js` `tlDraw` | open |
| C25 | "2 → 2.0999" | `js/timeline.js` `tlTrim` | open |
| C27 | "You edit another plan" on a transition | `js/editor.js` `edOther` | open |
| C28 | a beat's settings read `window [0.3,0.92]`, `skip: false` | `js/editor.js` `edBeat` | open |
| C29 | the dark strips on a photo have no word | `js/marks.js` `mkShapes` | open |
| C30 | "frames 11 to 21" marks no range | `js/timeline.js` | open |
| C31 | settings folded while the window has room | `js/editor.js` `edTidy`, `js/inspector.js` `knobRows` | open |
| two controls | "discard" twice; "render a 480 draft" after a preview that is that clip; "keep this one" off on it | `js/changes.js` `workBox`, `workRow`; `js/editor.js` `edKeep` | open |
| R17 | matched points print raw outside the mode; marks that decide nothing leave the amber button on the refused press | `js/changes.js` `workWords`; `js/marks.js` `mkBarRow` | open |
| R19 | a curve's points have no keys | `js/timeline.js` | open |
| small (drive, 7 and 10) | after "mark what becomes what…" the bar keeps the stop's button until a stroke; "13 matched points" beside "5"; "+ hold" adds one frame | `js/marks.js` `mkAsk`, `mkPairs`; `js/timeline.js` `tlAdds` | open |
| unpressed (drive, 10) | clear, reset and remove in a bar's settings; `seq`, `curve`, `through`, `rife_scales`, `leg_anchors`; the graph's controls | pressed once in my drive | open |
| C18 | presets as small moving pictures | only when all else is green | open |

## What the server must give
Waiting for "Contracts as built" in `e_fx_s_server.md`.

## Tests and their mutations
None yet.

## Driven
Nothing yet.

## Not done
All rows above.

## Processes and jobs
None started.
