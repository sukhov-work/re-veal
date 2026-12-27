---
reader: the main thread, then the wave 2 builders and the drive; none saw this session
shape: report
date: 2026-12-27
---
# F2: the editor view, its timeline and the pending changes on the page

## Summary

The editor view is built and a job opens in it. A drag of a loop leg from 8 to 13 frames survived a reload, and "render a 480 draft" made a draft whose plan holds 13. My part is not accepted yet: the gates and two checks are open.

The folder `benchmarks/runs/2026-12-27` was removed between about 15:20:43 and 15:21:20. My first report, my screenshots and my four test jobs were in it. The cause is unknown. The numbers below are from this session's output; the pictures behind them are gone.

| Asked of the main thread | Why |
|---|---|
| Find the cause of the removal before anybody runs a suite or a server | "The lost folder" below |
| Say when I may run `make -C studio qa`, `make -C studio test` and my drives | "Not done" |
| Move one branch into the first line of `renderPanel` in `web/js/panels.js` | the file is outside my list, so `editor.js` wraps the function |

Glossary. The **effective** state is the job's base with the changes that no run holds yet. A **bar** is one item on the timeline. A **part** is a clip of one step of the plan alone.

## The lost folder

| Time | What I saw |
|---|---|
| 15:14 | the job `loop_angel_20261227-014433` opened on my server |
| 15:20:43 | most job folders and every `.md` under `studio/agents/` gone; some newer folders still there |
| 15:21:37 | the whole day folder gone; `2026-12-26` (50 jobs), `fixtures/` and `models/` present |

- At 15:20:43 I had one page crawl running, with its POST requests blocked in the tab, and one `sleep`. No command of mine removes a file in the tree. My server ran the package as it stood at 14:58, so I cannot rule it out.
- Three test runs with the integration layer overlapped that minute: pytest pids 19346, 31748 and 35727. That is a coincidence in time, not a proof.
- I read every `rmtree` in `studio/src`, `studio/tests` and `scripts`, and the two mutation scripts in the scratchpad. None names the day folder.
- The one local snapshot is of 15:22:40, after the loss. The backup disk did not mount.
- I hold the full text of `_builders.md` and `e_seams.md` in this session and can write them again.

## The layout, measured first

Picture size in px, width × height. "Today" is the strip view of commit 89ac2fc. In the prototype and in the built editor nothing scrolled, and the timeline ended 8 px above the window's edge.

| Window, job | Today | Prototype | Built |
|---|---|---|---|
| 1440×900, loop, two effects | 481×623 | 394×511 | 400×518 |
| 1440×900, pair | 510×383 | 739×554 | 746×560 |
| 1440×900, director | 510×383 | 768×576 | 746×560 |
| 1280×800, loop, two effects | 404×523 | 317×411 | 323×419 |
| 1280×800, pair | 672×504 | 559×419 | 613×460 |
| 1280×800, director | 672×504 | 588×441 | 613×460 |

- Today the step series starts at 892 px of 900 on the loop and the pair, and at 1280×800 the settings lie below the window. The editor shows both, so its loop picture is smaller.
- The timeline took 226 px with two effects and 185 px without. I raised the marks row by 3 px after that measure.
- Folding the rail changed no picture on these jobs: the height limits them.

## What was built

| File | Holds |
|---|---|
| `web/js/editor.js`, `web/css/editor.css` | the view, its right panel, sliders, the place of a setting on the picture |
| `web/js/timeline.js`, `web/css/timeline.css` | the tracks, the playhead, drags, keys, structure buttons, marks |
| `web/js/changes.js` | the changes no run holds yet, undo and redo, the run that takes them, the chain's row |
| `registry/hints_editor.py` | the hints of the new controls |
| `web/js/strip.js`, `viewer.js`, `inspector.js`, `web/index.html` | the fourth view, the folded rail, one shared viewer |

Hooks of a few lines: `plan.js`, `director.js`, `align.js`, `next.js`, `core.js`.

Choices that differ from the note or add to it:
- **One viewer.** The picture stays in `#panel` and the right panel is `#inspector`. The forms are the strip view's own.
- **Undo** puts back the whole list of changes as it stood one step before, so no two changes cancel each other. Shift-Cmd-Z goes forward.
- **Buttons.** "+ hold" and "+ transition" stand over the timeline. Split, duplicate, remove and "render this part" stand under the bar's name in the properties, so a choice never moves the picture.
- **The chip** "changed since this render" lies on the picture. The amber button is the next bar's.
- **Browser storage.** `studio_screen` replaces `studio_view` and holds the view and the folded rail. An old choice of "strip" is dropped, so the editor opens first.
- **A refused value** stays in its field with the reason and goes out again with the next edit.
- **An older server** without the new routes: the tab keeps the changes and says so.
- **The next bar** shows three buttons at most in the editor.

### The warnings of a run (asked by F1 through the main thread, 14:47)

`runWarnings` in `web/js/plan.js` prints the ruled-value sentence for rows with `path` only. A row with `text` becomes a chip with its own hint key (`runChips`). `setMsg` in `core.js` takes the chips, and `postRun` in `next.js` passes them. The message line is shared, so the strip view and the editor both show it. Not driven.

## Tests and their mutations

`tests/test_page.py` gained 11 tests and one changed assertion. I applied 15 mutations to copies, and each turned its test red. `tests/test_server.py` has the three scripts and two sheets in its lists; `tests/test_registry.py` counts the new hint table. The loop's pinned digests did not move. The page, registry and prose tests pass: 246 at 15:23.

A layout change that is not mine: at 15:18:14 builder B4 ran `ruff format` over the package by mistake. In my files it wrapped four statements of `tests/test_page.py`, no logic; I compared it with my copy of 15:17. I then split three asserts and shortened three long docstring lines for ruff. The mutations ran before that.

## Driven and observed

Real clicks and keys in a headless Chrome, on new jobs, all before the loss.

| Job | Observed |
|---|---|
| loop, angel stills, from the start screen | line-up, first plan and draft by the bar's amber button |
| the same, leg 1 | the bubble read "13 f · 0.52 s +5"; after a reload 13; `]` twice gave 15; Cmd-Z gave 13 |
| the same, draft | record: plan `job:starter_v2`, draft 480; the clip has 45 frames and `n` 13 |
| the same, structure | add, Delete, duplicate, reorder by drag, change of method, each taken back by Cmd-Z |
| the same, a box | an empty local box was refused with its reason; the box drawn on the picture was kept |
| the same, strip view | an edit in the plan panel was kept and undone; a plan loaded there stayed separate |
| pair, mismatch_3 | 1 s to 0.7333 s by drag and `]`, kept over a reload, in the draft's record |
| director, mismatch_3 | a beat's start and body dragged, then undone; the length changed and discarded |
| align, match_4 | a fine-tune value kept over a reload; the bar offered the run |

The detector found nothing in 21 states: six of the editor and one of the strip view, at each of 2560×1440, 1440×900 and 1280×800. The size was held during the scan. Later edits, mainly the placing of a part, were not scanned.

## Facts moved out of the first screen

They stay in the strip view: the measures table, stability, provenance, the record with its log and command, the review page, the grades, every request with its answer, and the import tables. The plan settings that a bar does not set are folded under "more settings, not set".

## Not done

- **Gates:** `make -C studio qa` and `make -C studio test` have not run on this work.
- **Function inventory:** the comparison of the old page, the strip view and the editor stopped when the jobs vanished. It gave no result.
- **Not driven:** "render this part" and the placing of a part, "edit this clip", redo, the zoom, a point pressed on the picture, asking from the director tab, the warning chips, and Space, the arrows and Esc on the timeline.
- **The chain's row** was drawn from a chain I wrote by hand, not from a real one.
- **Align:** the fine-tune of another match than the last run's stays in the tab.
- **"Keep this one"** (decision 6) has a route and no button; it is not in my brief.

- **This report** had no cold read by a second reader.

## Processes

My studio server on port 8422 (pids 72945, 90859, 95178 and one more between them) and my headless Chrome on 9422 (pid 73086) are stopped. A copy of my work is in the scratchpad folder `f2_safety_1523`.
