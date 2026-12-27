---
reader: the main thread, then the wave 3 builders and the critique; none saw this session
shape: report
date: 2026-12-27
---
# BW: the editor's wiring

**A setting that changes a pair, one leg of a loop or a directed clip now shows its effect without a press.** Any other one says in a sentence why it waits. A leg's speed curve is a line in its bar, with points to drag. `make -C studio qa` and `make -C studio test` are green.

| Let go of | Shown by itself | After | Load average | Picture |
|---|---|---|---|---|
| the length of a pair | the new draft beside the old one | 4.9 s | 3 | `pair_live_ab.jpg` |
| the length of a loop's leg | that leg alone, playing at its place | 5.0 s | 11 | `loop_leg_curve.jpg` (the bar with its points) |
| the end of a beat of a directed clip | two new frames beside the old ones | 5.9 s | 8 | `director_two_frames.jpg` |

| Asked of the main thread | Why |
|---|---|
| Decide whether the pictures in `e_bw_editor_wiring/` may be committed | they show people from his photos, and the folder is tracked |
| Decide whether a preview may keep a child process alive | "Where the time of `director/frames` goes": about 2.2 s of each directed preview is loading |

Words used here. A **preview** is a small draft that a changed setting started. A **part** is a render of one leg alone. A **look** is either of them. **Pending** changes wait for a render. The **pace** of a leg is what the page calls its speed curve, the plan key `curve`. A **chain** is a list of runs the server starts after one press. The **strip view** is the older view of a job, one panel per step.

BW is me. The other builders (B1 the director, B2b the first cut, B3b the marks, B4 the directed clips, BC the plan key `curve`, F2 the first editor) stand in the design note `e_design.md`, section 10, and in `briefs/`. The integrator joined the first wave: `e_wave1_integration.md`.

## Contracts as built

### A preview draft leaves the pending changes and the base as they are

- Its record is a normal draft's with one key more: `preview: true`. The run goes through `runner/choosers.py` `prepare` and `start`.
- When a preview starts, the pending changes stay where they are (`jobs/work.py` `run_started`).
- The next run does not start from a preview's settings (`Working.recs`), unless he chose "edit this clip" on it (`Working.record_of`).
- So Cmd-Z, "discard" and the list of unsaved changes work after a preview, and the next draft or full render takes the changes.
- Code that lists the runs he asked for leaves out every record with the key `preview` or `part`.
- The job view's `work.looks` lists the previews and the parts as `draft:<name>`, and `work.on` names the clip he went on from. Each key is absent without one. The page reads these and never guesses from a name.
- The review page needs no check: it lists full renders, and a preview always has the draft size 480.

### `POST /api/jobs/<id>/work/preview` (`server/routes_preview.py`)

Body `{keys, at}`: the ids of the changes just stored, the newest last (empty after one was taken back), and the playhead's share of the clip, 0 to 1.

| `what` | When | Also in the answer |
|---|---|---|
| `have` | a clip of the job holds these settings, made by the script as it is now | `clip: {kind, name}` |
| `draft` | a pair | `record`, `clip` |
| `part` | one leg of a loop changed | `record`, `clip`, `steps`, `left_out` |
| `frames` | a directed clip | `n`, `frames: [{frame, of}]`; the page asks `director/frames` for them |
| `wait` | only a press can show it | `why`, whose sentence is the hint `preview.<why>` |

A run it started answers 202, everything else 200. `why` is `whole`, `length`, `parts`, `several`, `alone`, `step` or `busy`.

### On the page

- `web/js/live.js` is new: `pvAsk(changes)` after a stored change, `pvLook(clip)`, `pvDone()`. One look at a time; a change waits 400 ms, and a newer one takes its place.
- `workPost(changes, {quiet: true})` stores without a preview. `insBusy()` says whether a redraw of the right panel would take something from under his hand.
- The switch is `live` in the browser's `studio_screen`. `[revert: the switch "live", or the commit]`.

## What was built

| Item of the brief | Where |
|---|---|
| 1, what F2 left | the branch of `renderPanel` stands in `panels.js`; what was driven is listed below, with what was not; no control had to be removed |
| 2, live previews | `live.js`, `routes_preview.py`, `viewer.js` (`sources`, the line over the picture) |
| 3, a leg's speed curve | `timeline.js`, from `tlThin` to `tlPace` |
| 4, what a setting acts on | `editor.js` `edActsOn`: "this leg", "the whole clip", "the box on the picture" |

From the integrator's list. I drove each one; for the third I put a finished chain into the page by hand, since no real one had a reason yet:
- a draft of a changed plan takes the plan's own name (`starter_v2`);
- a concept changed there and back leaves nothing;
- a chain that ended well shows its reason (`chainRow`; the integrator gave this row to B1, the main thread to me);
- `dPreviewFrames` has its caller.

From builder B2b's drive, both fixed:
- the page exception on fast job switches: 21 in 80 switches before, 0 in 80 after, twice (`edSide`);
- a recipe's change reads "the whole plan, as it was → from the recipe A quick gesture".

Found by the sweep of the settings and fixed:
- The list `plan` of a loop moved nothing in the editor. Another plan is now a change like any other, and the timeline draws it.
- After an answer in a list, the right panel stood still, and Cmd-Z did nothing while the list held the focus.
- With source A left on a still, a preview showed that still.
- Another plan chosen while changes wait was refused with a wrong reason; the server's own reason stands there now.

### Choices that differ from the brief or add to it

| Point | Built | Why |
|---|---|---|
| "the same frame" of two drafts | the same place in the clip: frame 15 of 30 beside frame 40 of 78 | `seconds` changes the number of frames |
| the playhead on the first or last frame | the look is taken in the middle | those two frames are the photos, which no setting moves |
| a leg in a plan with effects | it plays, and the line says "without the breath and the parallax" | the change is the leg's, and the server leaves effects out of a part |
| a hold's length, "20 % faster", a new bar | a sentence, no render | the timeline shows them already |
| a job opens on | the clip he went on from, else the newest one he asked for | a part alone hid the clip |
| the first edit of a pace | posts evenly spaced points that keep within 0.025 of the ease | BC's eleven points crowd a bar of 150 px |

## The drive: every press and its result

Real mouse and key events in my headless Chrome. Values in lists were set by script with the list's own `change` event.

| Press | Job | Observed |
|---|---|---|
| `seconds` dragged from 1 to 2.6 | pair | two POSTs (the change, the preview); after 4.9 s the new draft `morph_2p6s` in the A/B, "seconds 1 → 2.6" over it |
| two moves 120 ms apart | pair | two changes stored, one preview, one render: the first never started |
| 1.7 typed, Enter | pair | the same as a slider |
| -4 typed | pair | refused: "seconds is 0.1 to 10, not -4"; "take it back" clears it |
| before, now, the A key, wipe, onion, difference, close | pair | each acts on the two clips; "close" leaves one picture |
| Cmd-Z, Shift-Cmd-Z, "discard", "reset" | pair | the clip that holds the value comes back, with no render |
| "live" off, a slider, a reload | pair | the change is stored, nothing renders, the switch stays off |
| "render full" | pair | the record's `changes` holds 2 → 1.7; nothing is pending |
| `n` of leg 1 from 8 to 12 | loop | after 5.0 s the leg plays at its place: its 12 frames and the still before them, from frame 11 on |
| a point of the pace dragged | loop | "frame 6 of 12 · 10 % it rests here"; one POST of the whole list; the leg plays after 4.4 s; the points survive a reload |
| a double press on the line | loop | one more point; it renders only when the leg ran on its ease before |
| Delete with a point chosen | loop | that point goes and the leg stays |
| Esc, twice | loop | first the point, then the leg is let go |
| "back to the ease" | loop | the key goes, the leg plays |
| "render a 480 draft" | loop | the record and the plan `starter_v2` hold `curve` with five points |
| "render this part" | loop | POST `steps: [1]`; the part opens at its place |
| + hold, + transition, duplicate, remove, split, a bar dragged by its middle, a method | loop | each changes the timeline; four Cmd-Z bring it back; the method's leg plays |
| `[` `]`, arrows, Space, ↑ ↓ | loop | trims by one frame, moves the playhead, plays, goes from bar to bar |
| zoom +, +, −, fit | loop | 768, 1966, 1229, 768 px wide; the playhead stays in view |
| the breath's centre pressed on the picture | loop, plan `angel_a2` | `cx` 0.25, `cy` 0.6 in one POST; a cross stands there; "This acts on the whole clip" |
| the box of a leg drawn on the picture | the same | `[0.2, 0.3, 0.35, 0.42]`; the leg plays after 5.8 s (`loop_box_drawn.jpg`) |
| mark, a note, "take the mark off", Delete | loop | each stored; the mark goes |
| "20 % faster", one change taken back, "discard" in the panel | loop | as named; the first says "Several parts changed at once" |
| the end of a beat from 0.92 to 0.84 | director | after 5.9 s frames 45 and 50 with the change, each beside the clip's own |
| a plan with two concepts, c2 and back to c1 | director | one change stays, the plan |
| "edit this clip" on the older draft, then its beat's start dragged | director | `work/base`; the change is pending on `frozen:mismatch_3_r12`, the older draft's plan |
| "stop" of a chain | director | `cancelled`; "You stopped it at step 1 of 2." with both steps |
| the fine-tune `dx` | align | the picture moves at once; no switch "live" there |
| the rail, 1:1, 2×, fit, play, the ruler, the clip list, the tabs, the folds, `mp4`, both ways out of a plan loaded in the plan panel | loop | each works |
| "every request and its answer" | an older pair job, only opened | the strip view opens on the requests |
| the mask, its strength and the map over the picture | align | each redraws the picture |

**Every setting once.** A script changed each field of the right panel, read what the job's folder held, and pressed Cmd-Z. It used `change` events, not the mouse.

| Job | Fields | Stored with one POST and taken back |
|---|---|---|
| pair | 14 | 12 |
| loop: the whole clip, a hold, a leg, the line-up | 38 | 30 |
| director: the whole clip, a beat, the end | 54 | 22 |
| align: the fit, the review, the export | 18 | 17 |

Of the 43 fields that were not, 21 are boxes that send the plan's own value, which is no change. Seven hold a name, a tag, a draft size or a concept without a second choice. Seven took no nonsense text, five are JSON lists I did not type, and three were refused with a reason. The radio buttons of the align flow were not swept.

**Not pressed by me:** what asks Claude (it costs money; B1 drives it), "paint marks" (B3b), "keep this one" (B2b).

## Layout and detector

Measured on the final tree at 17:09, with builder B2b's recipe line in the bar. Nothing scrolls at either size, and the step series ends 9 px above the window's edge. Picture in px, with the A/B line in brackets:

| Window | Pair | Loop | Director |
|---|---|---|---|
| 1440×900 | 424×530 (397×496) | 410×529 | 738×554 |
| 1280×800 | 344×430 (317×396) | 333×430 | 605×454 |

The detector found nothing at 2560×1440, 1440×900 and 1280×800, at 16:40 and again at 17:10. The states were the A/B line, a leg with its points, a waiting sentence and two directed frames, 12 scans in all. A gradient title that I put in as a control was found at all three sizes.

## Where the time of `director/frames` goes

Two frames of `mismatch_3` at 480 px, at a load of 8. The renderer's child took 5.0 s for two frames (`run.json`). One frame through the route took 4.9 s, and the same question again 0.003 s.

| Phase, timed twice in one process | Seconds |
|---|---|
| python, numpy, cv2, the renderer's imports | 0.15 |
| `import torch` and `transformers` | 1.0 |
| the depth model: loading and the first of two estimates | 1.1 to 1.3 |
| the rest: the photos, the mattes, the front layer, the chain, the two frames | 2.1 |
| the same render again in that process | 2.15 |

The first four add up to about 4.5 s. I did not break down the other 0.5 s. About 2.2 s repeats what the last preview loaded, and about 2 s builds the scene. B4's 0.3 to 1.8 s was measured inside one process.

## Tests and their mutations

`tests/test_routes_preview.py` holds 13 tests in 20 cases; `tests/test_page.py` gained 16. I applied 41 mutations to three private copies without links. Each turned its own test red, and the unchanged copies were green. My first run of the 16 Python ones proved nothing: the copy lacked a file and failed by itself. I repaired it and ran them again.

`tests/test_server.py` has the new script and the new route in its lists.

## Gates

| Run | Result |
|---|---|
| `make -k qa`, 16:44 to about 16:52, while I still edited | 1,497 passed, 3 failed, one lint error; none in my files (`test_chain.py` twice, `test_pick.py`, `runner/improve.py:73`). All were gone at 16:55 |
| `make qa`, 17:02 to 17:10 | exit 0: 1,513 passed; lint, mypy on 108 files, the 3 import contracts and the prose check are clean |
| `make test`, 17:10 to 17:18 | exit 0: 1,585 passed, 1 skipped, 7 acceptance tests left out |

My own files stood still from 17:01 on. Other builders saved while the gates ran, among them `jobs/work.py`, `next.js` and `test_page.py` at 17:09. So `make qa` did not see one single state of the tree.

## What is NOT done

- **His eye.** He has seen none of this.
- **Keyboard for the pace.** A point is moved with the mouse only; the bar's `curve` field takes the numbers.
- **The strip view** shows previews in its list of renders without a mark of their own.
- **A preview beside other work.** It waits only for a render of the same job. It can start while a line-up or a chain's other step runs.
- **Drafts pile up.** Each preview of a pair or a leg is a folder under `drafts/`, and each part a plan file. Nothing clears them.
- **Documents.** `ARCHITECTURE.md`, `conventions/studio.md` and `contracts.md` do not name `live.js`, the route or the key `preview`.
- `make -C studio acceptance` was not run, as ordered.

## What the design note did not settle

- Whether a preview takes the pending changes. The main thread confirmed my reading.
- What "the same frame" means when the length changed.
- What a setting shows when the playhead stands on a photo.

## Processes and jobs

| What | Pids | State |
|---|---|---|
| my studio server on port 8471, five starts, each with its `caffeinate` | 15471 and 15474, 35294 and 35296, 46605 and 46610, 64480 and 64482, 15067 and 15071 | stopped by pid; 35294 by a `pkill` on its port number |
| my headless Chrome on port 9471, two starts | 15484, 15068 | stopped by pid |

Nothing listens on either port. I did not touch port 8380.

My jobs under `benchmarks/runs/2026-12-27/studio/`: `pair_bw_match_4_20261227-162248` and `-162255`, `pair_bw_typed_20261227-164422`, `loop_bw_angel_20261227-162425`, `loop_bw_recipe_20261227-164727`, `director_mismatch_3_20261227-162637` and `-163306`, `align_match_4_20261227-163548`. The drive scripts are in `/private/tmp/claude-501/s/737861590267/scratchpad/bw/`.
