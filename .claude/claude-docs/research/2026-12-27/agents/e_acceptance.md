---
reader: the main thread, then the fix round; none saw this session
shape: report
date: 2026-12-27
---
# The editor build, driven: acceptance checks of the design note's section 11

**Verdict: not ready for the owner's eye. Checks 1 to 8 pass and checks 9 and 10 fail; by line of the brief, 36 PASS, 4 FAIL, none left undriven.** Two defects are critical. A before and after ignores every changed export setting (F8). A loop whose first leg and next hold are deleted, then rendered, cannot be opened in the page again (F9).

I drove commit a337c86 from its frozen worktree, 18:22 to 19:05, with mouse and key events in a headless Chrome at 1440×900. All research scripts, `reveal.py` and `transitions.py` had the commit's md5 at the start and at the end. The real `claude` program was never started. Two other agents and a builder worked on the same tree, so every wall time is an upper bound.

A line passes when what it names happened. A defect I met beside a passed line stands in the table below and does not turn that line into a FAIL. Check 10 left 24 of 182 kinds of control untouched; they are listed there.

**Asked of the main thread**
- F8 and F9 first; both have their steps, cause and fix.
- Tell builder B5b, and whoever restarted a server at 18:59, that my server took part in their jobs (N1). Their restart results of those minutes need a second run.
- Two of my jobs need care. `loop_angel_portrait_20261227-185727` will not open in the owner's page (F9). `loop_angel_20261227-185750` points at his run folder `benchmarks/runs/2026-11-04/angel`, so a run started in it would write there.

| Finding | Severity | In one line | Check |
|---|---|---|---|
| F9 | critical | delete a leg and the hold after it, render: the job never opens again, and the page says nothing | 10 |
| F8 | critical | export settings of a before and after are stored, not shown, and not used by the next clip | 9 |
| F1 | high | with a length change waiting, a mark's note and its removal go to another frame; a noted mark is lost | 2 |
| F5 | high | one "not this" stroke cuts a whole person down to scraps | 7 |
| F4 | medium | "run it again" after a lost step leaves the bar at "The first cut stopped" | 5 |
| F6 | medium | without the `claude` program the editor's "ask for a second look…" leads to disabled buttons | 9 |
| F10 | medium | the recipe button "One person changes places" is offered on two stills, and the press is refused | 10 |
| F11 | medium | after "discard" the bar names the discarded recipe, with its grade, over a clip made by another | 10 |
| F2 | medium | a mark set on a leg's preview is out of sight after a reload | 2 |
| F3, F7, F12 | low | a rule measured on a preview; the bar asks for marks beside a finished plan; tick boxes that untick themselves | 3, 9, 10 |

Words used here. The **bar** is the row at the top with the next step and the amber button. A **waiting** change is stored in the job's `work.json` and in no run yet. A **preview** is the small draft that a moved setting starts by itself. The **strip view** is the older view of a job, one panel per step. "The fake" is the tests' stand-in for a program (`studio/tests/fakes/`). My jobs are named by their id, since the first cuts had to be made with nothing typed. Pictures are under `benchmarks/runs/2026-12-27/studio/agents/pictures/drive/`.

## 1. Old jobs: PASS
| Check | Observed |
|---|---|
| `loop_angel_20261226-231147` | opens in the editor on `a2copy` with 6 items on the timeline; its ten strip panels all draw |
| `pair_mismatch_3_20261226-231626` | on `restart3s`, 3 items; seven panels |
| `director_mismatch_3_20261226-231323` | on `mismatch_3_r12_c1-full`, 3 items; eight panels |
| `align_match_4_20261226-231715` | on `tuned`, 1 item; five panels |
| the same four jobs | no POST, no console error, no `work.json` written |
| a2 through the strip view | md5 `c302623f293eacd069218fd7518e0967` for `drive_a2/angel_a2/loop.mp4`, 71.5 s, record `20261227-182917_render` of `loop_drive_a2_20261227-182703` |
| its 480 draft | md5 `2955c25c2611565b3ee57d2d081f8669`, the value the A1 drive pins |

How a2 was made: "only open it" on the start screen, so no chain ran, then the strip view. I set `ref` 0, `depth_maps` and `lock_window` "422,371,582,441;248,478,318,618;757,458,827,538", and pressed "line them up with 3 changes". It gave 467 inliers and a shift of −4.93, 11.48 px, as recorded. Then I chose the frozen plan `angel_a2` and pressed "render full". The page asked first: "This plan was written for angel. Its holds, boxes and depth values fit that scene, not drive_a2." I pressed "render it anyway". The script on disk was the commit's: `loop_seq.py` md5 `5f9208a96369772d4b2eec57aeb41021`.

## 2. Reload: PASS, two defects with marks beside it
| Edit | Result | Observed |
|---|---|---|
| a drag of a leg's end | PASS | `loop_angel_portrait_20261227-182320`: the bubble read "12 f · 0.48 s +4"; after `Page.reload` the bar reads 12 f and `work.json` holds `/timeline/1/n` 8 → 12 |
| a point of the leg's curve | PASS | dragged to "frame 8 of 12 · 90 %"; `work.json` holds the point [0.63, 0.9045], and after the reload the page draws it at (633, 772), 6 px right and 8 px up from where it stood before the drag |
| a moved slider | PASS | `fabra_12`: `seconds` 2 → 3.1; after the reload the slider reads 3.1 and the bar "Changed since the last clip: 1 change." |
| a mark on the clip | PASS | the marks stand on the timeline after the reload |
| beside the brief: a mark set while a leg's preview is on screen | out of sight | see F2 |

**F1 (high): with a length change waiting, the mark's panel edits another frame, and can delete another mark's note.** The timeline draws the waiting plan, 38 frames. The marks stand at the clip's own numbers, of 34 frames. The panel converts the number once more.

To repeat, on a loop's draft: lengthen the first leg from 8 to 12; press the ruler at frame 24; press "mark"; type a note, Enter. Two marks stand there now: frame 24 without a note, and frame 20 with the note. Then press the mark of frame 24 and "take the mark off": the mark of frame 20 goes, with its note, and frame 24 stays. Pressed again, it makes a new mark on frame 20. Delete on a mark does the same (it made one on frame 16). With nothing waiting, "take the mark off" worked on three marks; I did not repeat the note and Delete that way.

Cause: `views/timeline.py:668` `_owner_marks` leaves the clip's frame unmapped on a stale timeline; `web/js/editor.js` `edWireProps` and `ED_ACT.unmark`, and the Delete key in `timeline.js:221`, call `tlFrameAt(it.a+.5)`, which maps it.

Fix: `_owner_marks` places a mark where its frame stands on the drawn plan, and the three callers use the clip's own frame, which the mark's id holds. Pictures: `2_mark.jpg`, `2_loop_after_reload.jpg`.

**F2 (medium): a mark set on a leg's preview is out of sight after a reload.** After a leg's edit the preview (`two_poses_s1_2`) is on screen by itself. "mark" there saves `owner_frames/draft_two_poses_s1_2_f0002.json`, under the preview's name. After a reload the page opens on `two_poses`, whose timeline shows no mark. The file is kept; the mark shows again only when the preview is chosen in the clip list (`2_part_with_mark.jpg`).

Fix: "mark" is off on a preview, as "keep this one" is already (`editor.js` `edKeep`, `pvLook`), or it marks the whole clip's frame.

## 3. Apply: PASS
All four pass, on `loop_angel_portrait_20261227-182320` (my own job). Its draft is byte-equal to the one builder B1's real run judged (md5 `c49eb6a7bd0baac52c52c4ac20ea5f0d`), so I copied that run's request and answer (`skeptic_20261227-164139`) into it. The third proposal, a length of −3 frames, I wrote by hand into the same answer.

| Press | Observed |
|---|---|
| "apply and render a draft" on "Give the move more time, both ways" | draft `two_poses_v2`, 46 frames; record `20261227-183201_render` names `job:two_poses_v2` and holds `/timeline/1/n` 8 → 14 and `/timeline/3/n` 8 → 14, `by` director, `proposal` `skeptic_20261227-164139.p1`; the saved plan holds 9, 14, 9, 14; the card reads "applied" |
| the out-of-range one | "cannot be applied": "N counts frames, so it is 0 or more, not -3 (/timeline/1/n)."; no apply button |
| "apply only" on "A longer move, with a quicker smile" | four pending changes with the proposal's id; the bar "Changed since the last clip: 4 changes.", amber "render a 480 draft"; the leg's settings read "was 8"; the other card turns "out of date: This is set already." |
| "discard" after it | nothing pending; both cards are open again |
| "dismiss" | the card folds under the earlier ones; `proposals.json` holds `dismissed` |
| "frames 12 to 30" | the playhead goes to frame 12 |

The three jobs with real proposals open with the states B1 reported: `loop_b1angel_20261227-163542` (3 of the director's open, 2 applied), `pair_mismatch_3_20261227-163341` (1 applied, "open that job"), `director_b1_lounge_20261227-164646` (1 applied, 1 by rule). I pressed nothing in them.

**F3 (low): the rules' card speaks of a leg's preview.** Beside the director's cards stood "Start the change at once … measured on two_poses_s1_2 (draft)". That clip is a preview of one leg with a length I had since discarded. The rules read the newest render on disk, previews included (`registry/signals.py:369` `signals_for`). Fix: leave out a record with the key `preview` or `part`. Picture: `3_cards.jpg`.

## 4. First cut: PASS
Every line passes. All four jobs were made with nothing typed (the dialog was played by the fake).

| What | Job | Observed |
|---|---|---|
| a matched pair no recipe row cites: `fabra_12`, two HEIC photos | `pair_fabra_12_s_fabra_12_f_20261227-182244` | 13.5 s from the press to the draft `morph_2s`. The bar: "Flow morph 728 matched points over one plane, certainty 0.70: the same spot. It was your closest clip on five pairs of photos, and you accepted none of them as it was." |
| the angel stills as a loop | `loop_angel_portrait_20261227-182320` | 7.5 s; draft `two_poses`; "Two poses, gentle 2 stills, lined up on 467 matched points or more. You accepted this on five sets of photos." |
| `match_4`, a before and after | `align_match_4_s_match_4_f_20261227-182336` | 12.6 s; the loose step reads `skipped`; clip `strict_wipe_4x5`; "The strict match rests on 481 points. A wipe of 4.6 s, 4:5." |
| `mismatch_3`, two photos that share no geometry | `pair_mismatch_3_s_mismatch_3_f_20261227-182357` | stops after 10.6 s with no clip: "The two photos share no geometry: 6 matched points, and 30 over one plane are needed. Mark what becomes what, or let the director plan the clip." `chain.json`: `failed`, `ways` ["marks", "director"]; the render step `skipped` |
| the stop's buttons | the same | "mark what becomes what…" (amber), "let the director plan it"; beside them "try it again", "go on" and four recipe chips |
| "keep this one" on the `fabra_12` draft | the first | `picks/pair_picks_20261227-182426.json`: `best` {"fabra_12_s_fabra_12_f": "morph_2s"}, `acceptable` true, `draft` true, the three boxes null |

"make a first cut" without photos sends nothing and says "Photo A, the start, is not chosen yet."

## 5. Chain and restart: PASS, one defect beside it
Every stop ended `done` or `failed` with a reason. Driven on a private copy of the commit (its own runs folder, port 8534), so that no other server could finish my run. Pair `fabra_45` from two picked photos; each first cut takes about 13 s.

| Stop | Ended | After the start |
|---|---|---|
| SIGTERM in step 1; the child lived on | `done`, three steps done | 8.3 s |
| SIGTERM in step 1; the child ended while no server ran (14 s down) | `done` | 6.5 s |
| SIGKILL of the server and its child in step 2 | `failed`, "the server restarted and the run was lost"; the render step `skipped` | within the start |
| SIGKILL of both in step 3 | `failed`, the same reason | within the start |

The open page followed each restart without a reload: "The first cut stopped at step 3 of 3." with "run it again" (see F4).

On the real tree (`align_wall_1_20261227-183304`, SIGTERM in step 1) the chain ended `done` after 28.3 s, but another agent's server had taken my run over in between (pid 55532, then mine).

**F4 (medium): "run it again" after a lost step runs that step alone, and the bar goes on saying that the first cut stopped.** I pressed it twice, after a loss in step 3 and in step 2. The run ended `done` each time and `chain.json` stayed `failed`. With the draft on the picture the bar still read "The first cut stopped at step 3 of 3. the server restarted and the run was lost", also after a reload, until "go on". After step 2 the render does not follow by itself.

Fix: "run it again" on a stopped chain starts the chain again at its cursor; at the least, a later `done` record of that stage ends the row (`chainRow`, `web/js/changes.js`). Picture: `5p_after_run_again.jpg`.

**N1 (note, only with several servers on one tree): a server takes over the runs and the chains of a server that has gone.** It is designed so, and it mixed the drives of this evening. By my server's log it took part in three jobs that are not mine:

| Job | When | What my server did |
|---|---|---|
| `pair_restart_alive_i1_i2_20261227-183334` | 18:33 | took over the verdict from pid 55532, then started the relation and the render and ended the chain `done` |
| `pair_restart_lost_i1_i2_20261227-183349` | 18:33 | took over the verdict from pid 60357 |
| `loop_angel_20261227-185736` | 18:59 | took over `20261227-185906_render_3` from pid 92387 and watched it to its end |

## 6. One screen: PASS
24 of 24 states fit, on one of my jobs per flow. `#work` and the document never scroll; the series is drawn in each.

| Window | State | Loop | Pair | Director | Align | Timeline and series end at |
|---|---|---|---|---|---|---|
| 1440×900 | properties, and the director's tab | 393×507 | 408×510 | 738×553 | 424×530 | 892 and 891 |
| 1440×900 | marking (each photo) | 362×475 | 380×475 (one frame) | 418×298 | 380×475 | the same |
| 1280×800 | properties, and the director's tab | 302×389 | 328×410 | 605×454 | 344×430 | 792 and 791 |
| 1280×800 | marking (each photo) | 286×375 | 300×375 (one frame) | 346×247 | 300×375 | the same |

The right panel alone scrolls when cards stand in it (loop 1,285 px of 800, director 1,016 px of 800). The pair is of two HEIC photos, so its marking mode opened on the clip's frame.

## 7. Marks: PASS, one defect beside it
| Line of the brief | Result | Observed |
|---|---|---|
| a brush stroke on a person, under 2 s | PASS | `mismatch_3`, the man in black on A: 335 ms from the button's release; "Red holds the person: 2.6 % of photo A." The man on the right on B: 348 ms, 2.2 % |
| "not this" cuts it | PASS, but see F5 | 472 ms; the region goes from 2.6 % to 0.5 % of the photo |
| one colour on both photos: matched points in the next draft's record | PASS | a new pair of `match_4` (`pair_drive_marks_20261227-184107`): "The red marks on both photos give 5 matched points"; record `20261227-184119_render` holds `anchors` with five rows |
| one colour on two stills of a loop: `leg_anchors` | PASS | the left cookie, 339 and 308 ms; draft `two_poses_v3`, record `20261227-184146_render`; the plan holds `through: []` and `leg_anchors` with 13 pairs on both legs |
| "the subject" feeds the surface fit of `wall_1` | PASS | one stroke, 59 % of Before, 2.2 s; "24 corners"; the argv has `--mode surface --subject 4031,794;…` (24 points); 15.4 s, confidence 99, rmse 0.47 px, 180 of 181 held-out windows |
| "make a directed clip from these marks" on two photos that share no geometry | PASS with the marks the page asks for | photo A marked whole and the window outlined on B: a 480 draft after 10.5 s, `through_the_window_c1`, 90 frames, in `director_mismatch_3_s_mismatch_3_f_20261227-183958` |
| the same button with only one person marked on each photo | refused (known, row 17 of the follow-ups) | 409, no draft: "These marks do not decide a clip yet. Mark photo A whole, then draw its place on photo B in the same colour." |

What the montage of that draft shows (`7b_montage.jpg`, 12 of 90 frames): the yard fills the frame, the camera draws back, and the yard stands in the lounge's window from frame 24. The lounge's people rise from the lower edge and stay whole. From frame 32 to about 57 the yard and the pines lie over each other in the pane, a double exposure: the flag and the wheels show through the trees. From frame 65 it is photo B. The two red men take no part.

**F5 (high): one "not this" stroke throws away most of the thing.** The man was held whole (2.6 %). A small loop over his chest left 0.5 %: his neck, a strip and his hips. His face, his raised arm and his shoulders, which I did not touch, went too (`7a_1.jpg`, `7a_3.jpg`). The stroke painted about 0.7 % of the photo at most, and 2.1 % went. Builder B3b's cut on another man lost less, 2.7 % to 1.9 %. `marks.json` says why: the first region came from the engine `elements` (the photo's table of things), and the cut made it again with `grabcut` from the thin stroke. The page itself says "Not right? Cut with 'not this'".

To repeat: a brush stroke (0.475, 0.66) to (0.47, 0.83) on `mismatch_3_S.jpg`, then "not this" round (0.44 to 0.51, 0.70 to 0.75).
Fix: keep the elements' mask and take the painted "not this" area out of it.

Small things. After "mark what becomes what…" the bar keeps the stop's sentence and the same amber button until the first stroke. "What they set" names the same change "13 matched points" in one line and "5 matched points" in the next (the other 8 are fixed points on the border). After the surface fit the bar says "They line up. 99 of 100" and under it still "The strict match rests on 26 points and is below its bar".

## 8. Live previews: PASS
Wall times are upper bounds: two other agents rendered beside me (load 6). One place does take a preview for the newest clip: the rules' card of F3.

| Drive | Observed |
|---|---|
| a moved slider on the pair `fabra_12` | `seconds` 2 → 2.5: two POSTs (`work/changes`, `work/preview` 202); after 5.4 s the draft `morph_2p5s` stands in the A/B with "seconds 2 → 2.5", before and now, no other press |
| a changed `n` on a loop's leg | 14 → 18 typed, Enter: after 4.7 s that leg alone plays at its place, "still 0 → 1, length 14 → 18", "this part alone / the whole clip" |
| a moved beat on the directed clip | the end dragged 0.92 → 0.87 ("51 f · 1.70 s −4"): after 5.6 s frames 44 and 52 with the change beside the clip's own |
| two moves 150 ms apart | both changes stored (4.1, then 5.1), one `work/preview`, one render: the first preview never started |
| the bar and the previews | after "discard" the bar reads "The draft is ready." on `morph_2s`; a reload opens on the clip asked for, with three previews on disk. The bar names no preview as the draft |
| the review page | built after three previews (`morph_2p5s`, `morph_3p1s`, `morph_5p1s`) and one full render: it holds `morph_2s` alone |

## 9. What the builders left undriven: FAIL (3 of 7 lines)
| Item | Result | Observed |
|---|---|---|
| "ask for a second look" from the editor, with no `claude` program (the variable named a file that does not exist) | FAIL; it works from the strip view | F6. In the strip view "send the request" wrote `requests/skeptic_20261227-184542.json` in `loop_drive_a2_20261227-182703` (24 keys, my words in `brief`); no run started; "Waiting for Claude. In a Claude session, say 'answer the studio's requests'." I closed it with an empty answer |
| the three paid presses, with the tests' fake `claude` | PASS | "direct it": request, `look` run, verdict, one open and one refused card. "let it improve the clip by itself", 2 looks: look, draft `two_poses_v4`, look, "2 looks were the cap. Claude still sees: …"; a run that answers READY ends the rounds at once. "let the director plan it" from the stop of `mismatch_5` (two picked photos) opened `director_mismatch_5_s_mismatch_5_f_20261227-184710` and showed the plan as a card; applied, it rendered a draft. "plan it anew" gave a second card. The real program was never started: `claude_calls.log` counts six calls of the fake |
| the align flow's radio buttons in the editor | FAIL: the three of the match work, the two of the frame do not | "Strict match", "Loose match", "Surface fit" each change the bar and its next step. "Before keeps its frame" is F8 |
| arrows, Shift with an arrow, Space, ↑ ↓ | PASS | two steps right to frame 6, Shift to 16, left to 15; plays 15 → 37 and stops; ↓ goes to the next bar |
| `[` and `]` | PASS | 18 → 20 → 19 frames |
| Cmd-Z, Shift-Cmd-Z | PASS | 19 → 20 → none, and back: 20 → 19 |
| Delete | PASS on a bar; on a mark see F1 | 4 → 3 parts, and Cmd-Z brings it back |
| "go on from this clip" (the button reads "edit this clip") | PASS | on the older `two_poses`: `work/base` 200, the base becomes `job:two_poses`, `]` then makes 9 of 8, and a reload opens on it. While a change waits the button is not offered |
| zoom | PASS | 768 → 1229 → 1966 → 1229 → "fit" 768 px |
| the strip's panels after an edit in the editor | PASS on three flows, FAIL on align (F8) | every panel draws without an error: loop 10, pair 7, director 8, align 5. The change shows there: loop "1 change from two_poses", pair `seconds` 3.1, director "1 change to the plan". The align export shows the old value |

**F8 (critical): a before and after ignores every changed export setting, in the editor and in the strip view.**

- On `match_4`, where a clip exists, pressing "Before keeps its frame", or choosing "Cross-fade", stores the change (`work.json`: `frame` after → before, `style` wipe → fade) and the panel lists "2 unsaved changes". The field shows the old value at once and after a reload. The bar goes on with "Change a setting to save another one beside it." and a disabled "save another". So no second clip with the changed setting can be made; I did not try with a name typed.
- On `wall_1`, which had no surface clip yet, I chose "Cross-fade" and pressed "save the clip": the POST says `"style":"wipe"`, the new clip is `surface_wipe_4x5`, and the waiting change is gone.

Cause: `web/js/align.js:273` `alVal` ends in `knobBase`, and `inspector.js:12` `knobBase` answers the old value (`c.from`) once a change waits. The other flows read `knobNow` (`changes.js:30`), which asks the waiting value first. `alVal` is the same in 89ac2fc and `knobBase` changed, so the fault came with this commit (read in the source; I did not drive 89ac2fc).

Fix: `alVal` reads `workEff(v,s.name,key)` before `knobBase`. The fine-tune fields take another path and were not affected in builder BW's drive; the settings of `finish` and `measure` also go through `alVal` (read, not driven). Pictures: `9i_2.jpg`, `9h_1_surface.jpg`.

**F6 (medium): without the `claude` program the editor's "ask for a second look…" leads nowhere.** The amber button opens the director's tab, where every press is disabled and the words you type cannot be sent. The amber button stays the same. Only the strip view can write the request.

Fix: without a program `lookAct` (`web/js/look.js:64`) opens the strip view's form, or the tab gets "send the request". Picture: `9a_2.jpg`.

**F7 (low): after the director's plan arrived, the bar still asks for marks.** The card "One slow change" waited in the tab. The bar said "Mark what becomes what on the two photos." with a disabled "make a plan from your marks". Fix: with an open proposal of a plan and no clip, the bar points at the card. Picture: `9d_plan.jpg`.

## 10. Every control pressed once: FAIL
591 presses and field edits. A crawl of the start screen and of the editor (four flows; properties, director and marking) found 182 kinds of control:

| Kinds | How |
|---|---|
| 146 | a press or an edit in the log |
| 12 | set by script or by a drag outside the log: the clip list, the model and the two caps, the brush width, a mark's meaning, two pair lists, the ruler, a beat's window, two folds |
| 24 | not touched, listed at the end of this check |

The log of every press with its requests and errors is `presses.jsonl`, and the crawl is `crawl.json`, both in the pictures folder.

| Area | Pressed, with the result |
|---|---|
| start screen and rail | the four tasks, their forms and cancels, "used before", "only open it", the job filter, the groups, the keys list, the models, "forget these", "open an older run folder…" (its photo set was read by itself), a cancelled dialog: each works. A press on the waiting request `plan_20261227-183110.json` did nothing, three times: its job is the other one that F9 shuts |
| picture | fit 393×507, 1:1 372×480, 2× 744×960; single, wipe, A/B, onion, difference; "keep this one"; play and pause |
| timeline | "+ hold", "+ transition", split and duplicate of a hold, a bar moved left or right by its middle, zoom, the ruler, marks, Delete, "render this part", "edit this clip" |
| loop settings | 18 of 28 fields stored and shown (four take lists, two got a number from my script that names no still); "20 % faster" gives 7, 6, 7, 6 frames; "add a local box" is refused until the box is drawn, and the bar says so |
| pair settings | 11 of 14 stored and shown; the name and the draft size belong to the next run and stay in the page |
| directed clip settings | 19 of 54 stored and shown; 24 are the tick boxes of F12 |
| before and after settings | 0 of 4 export settings right (F8); the fine-tune "Sideways" is stored, offered by the bar and taken back; "download the clip" and "save the photos" gave three files |
| marking | eight colours, seven tools, "it takes", width, undo, "show it larger", word, meaning, remove, "this frame" and back, "done": each works |
| the stop of `mismatch_3` | "try it again", "go on", and the button "Through a window into the second photo", which opened the directed job of the same photos |
| four views, the folded rail | each works |

The page threw no exception in any drive. The start screen logs a 404 for each job of the new sequence flow, which this commit does not know; I left those out of the log after the first drive. The server refused six presses, each with a sentence in the page: 409 for marks that decide no plan, and five times 400 (an empty local box and the edits after it, and F10).

**Did nothing or went wrong**

**F9 (critical): two Deletes and a render on a loop's timeline make its job impossible to open again.** To repeat, on a loop of two stills made by a first cut (`loop_angel_portrait_20261227-185727`):

1. Press the first leg, then Delete.
2. Press the hold of still 1, then Delete. The timeline now reads "still 0", "still 0 → 0".
3. Press "render a 480 draft".

The run ends `done`, and the page stays on "Rendering 17 of 17 measure". After a reload the job does not open: the page shows the start screen, says nothing and logs nothing, and a press on the job in the list does the same. Its other clips cannot be reached from the page. Pictures: `10_nan_1.jpg` to `10_nan_3.jpg`.

Cause: `loop_seq.py` writes `"dexp_max": NaN` into the draft's `measure.json`; `server/handler.py:83` sends it on with `json.dumps`, which allows NaN; the browser's `JSON.parse` refuses the whole view; `core.js:53` turns that into `{error: …}` with status 200, and `rail.js:43` `goJob` hides the error that follows. Another agent's job (`loop_review_angel_20261227-182341`, a leg from still 0 to still 0) is shut in the same way. Delete on the timeline is new in this commit. The NaN, `handler.py`, and the catch in `api()` and `goJob` stand in 89ac2fc already.

Fix: the server writes null for a number that is not finite; `api()` throws when an answer cannot be read; `goJob` says why a job did not open. A leg from a still to itself could be refused.

Dragging the hold of still 1 to the left makes a leg from still 1 to itself in one move. I did not render that one.

**F10 (medium): "One person changes places" is offered on a loop of two stills and cannot be used.** The press answers 400: "a slide step has no box_a, and it needs one (/timeline/1) (4 of the changes are refused)". The recipe needs a place drawn first, and the button does not say so. The sentence then stayed on the screen through the next two recipes.

Fix: `get_choice` (`server/routes_start.py:71`) asks `refusals` (`jobs/work.py:482`), which runs the same check and stores nothing, and shows such a recipe with what it still needs.

**F11 (medium): the bar's recipe line survives "discard".** On the loop, press "One view in another season or light", then "discard". The clip on screen is `two_poses`, and the bar says "One view in another season or light 2 stills, lined up on 467 matched points or more. You accepted this on one set of photos.", also after a reload. `choice.json` keeps `answer: "other_season"` beside `made: "two_poses"` (`10_recipe_after_discard.jpg`).

Fix: `discard` (`jobs/work.py:569`) takes `answer` and `fit` out of `choice.json` with the recipe's changes; `jobs/siblings.py:92` writes them.

**F12 (low): a tick box in the directed clip's settings unticks itself.** 24 boxes send a setting of the plan. While the value equals the plan's, a press ticks the box, the tick goes off again, and no word says why. Fix: the box is disabled, with its reason, until the value differs (`web/js/director.js:157`).

Small: "+ hold" with no bar chosen adds a hold of one frame at the end of the loop.

**Not touched, 24 kinds:**
- Not reached in the time: the pair form's list of fixtures, the name of a before and after, the `mp4` link, "clear", "reset" and "remove" in a bar's settings (I used Delete), a directed clip's "render a 480 draft" in the bar, the words for the director on a before and after, "grade round 1…".
- They take a list or a file's name, and I typed none: the loop's `seq`, `curve`, `through`, `rife_scales` and `leg_anchors`; the pair's `anchors`; the directed clip's `a_elements`, `a_group`, `keyframes`, `damp`, `times`, `arrive`, `end_window` and `end_radius_px`. The curve and both kinds of anchors were set through the timeline and the marks.
- It had one choice only: the directed clip's `concept`.

Outside the crawl and not pressed: "stop" of a chain, "cancel" of a run, "draw the outline…" and "mark a box" of a before and after, the cards' "open it only" and "open that job", and the graph's own controls. "copy the pair into fixtures" was left alone because it writes outside my jobs. The system's real file dialog was never opened.

## Steps done by script
- Opening a job (the page's own storage and a reload), and every choice in a list, with the list's own change event.
- In the sweep of the settings: "live" was switched off first, folds were opened, and each change was taken back over HTTP.
- In check 3 the request and the answer were copied into my job as files.
- In check 7 every stroke, outline and click on a photo was a pointer event.
- No reader without the session's context read this report.

## Processes and jobs
All stopped by pid, none left at 19:06: my server on port 8533 (37698, 59228, 77286, 78108), the private one on port 8534 (61976, 62701, 63512, 64259, 65140, 65898), the headless Chrome on port 9533 (37750) and `caffeinate` (40894).

The servers ran with `PYTHONPATH` on the worktree's `studio/src` (`reveal_studio.__file__` names it), the fake `claude` and the fake dialog. I removed `benchmarks/runs/studio_pick.json`, which my drives had written. The private copy of the commit, my scripts and the log of every press (`presses.jsonl`) are in `/private/tmp/claude-501/s/737861590267/scratchpad/drive/`.

My 13 jobs under `benchmarks/runs/2026-12-27/studio/`:

- Loops: `loop_angel_portrait_20261227-182320`, `loop_drive_a2_20261227-182703`, `loop_angel_portrait_20261227-185727` (shut by F9; keep it for the fix), `loop_angel_20261227-185750` (the run folder of 2026-11-04; nothing ran in it).
- Pairs: `pair_fabra_12_s_fabra_12_f_20261227-182244`, `pair_mismatch_3_s_mismatch_3_f_20261227-182357`, `pair_drive_marks_20261227-184107`, `pair_mismatch_5_s_mismatch_5_f_20261227-184702`.
- Directed clips: `director_mismatch_3_20261227-183711` (a first cut from the list, 22.9 s), `director_mismatch_3_s_mismatch_3_f_20261227-183958`, `director_mismatch_5_s_mismatch_5_f_20261227-184710`.
- Before and after: `align_match_4_s_match_4_f_20261227-182336`, `align_wall_1_20261227-183304`.
