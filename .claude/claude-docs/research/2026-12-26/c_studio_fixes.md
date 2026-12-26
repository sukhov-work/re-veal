---
reader: the main thread of the 2026-12-26 session, then whoever syncs the documents, both cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_studio_fixes.md (gitignored). Its author is the builder of the studio's fix round (Opus 5.6). Its brief is briefs/w6b_studio_fix.md. The evidence stays beside the original: fix_shots/. For the record: the builder stopped early, in its last verification; the verifier finished it (c_studio_fixes_verify.md). This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the builder of brief w6b_studio_fix.md, Opus 5.6. Paths without a folder are under studio/src/reveal_studio/. My server ran on 127.0.0.1:8471 over a clone of the repo in the session's scratchpad (f1/warm), my headless Chrome on port 9471. No stage ran on the real tree. Nothing was committed. Drive scripts are in fix_shots/drive/, pictures in fix_shots/. -->

# The fix round of the studio: 57 of 59 items fixed, 2 in part

## Findings: the fix round

**Verdict.** The review's 17 findings, 32 of the critique's 34, the six rulings, the late ruling on `REFUSALS` and the flaky test are fixed. Two critique findings are fixed in part (17 and 32). `make -C studio fix`, `qa` and `test` are green on the final tree. `make acceptance` was not run, as ordered.

Asked of the main thread:

1. **Look at the 15 % again.** The floor held on all 20 fits I measured, but it sits close to right ones: `match_1` loose spans 16.5 % and `match_3` strict 19.8 %. The widest fit on the wrong part spans 11.2 %. The table is below.
2. **Decide the two halves I left:** the loop's three stage sentences that say "he" (finding 17), and the tile names "clip" and "whole frame" (finding 32).
3. **Run `make acceptance`.** An export without a name is now `strict_wipe_4x5`, no longer `reshot_wipe_4x5`. I read the six drives for that name and for every text I changed, and found no pin.
4. **Sync the documents** listed near the end.

| Name | Meaning |
|---|---|
| the bar | the line under the strip that names the next step and holds the one amber button |
| strict match, loose match, surface fit | the page's one name for each mode of the tool: `reshot`, `loose`, `surface` |
| spread | the share of the before photo inside the convex hull of a fit's points |
| R, N, Q, M | a row of the review (its F1 to F8 and N1 to N9), of the critique, of the brief's six rulings |
| the clone | the copy of the repo my server ran on |

| Source | Fixed | In part | Not fixed |
|---|---:|---:|---:|
| Review, MINOR (R-1 to R-8) and NIT (N-1 to N-9) | 17 | 0 | 0 |
| Critique (Q-1 to Q-34; seven are functional defects) | 32 | 2 | 0 |
| Rulings (M-1 to M-6) | 6 | 0 | 0 |
| The late ruling on `REFUSALS`; the flaky test | 2 | 0 | 0 |

### The measured spreads

`reveal.py` at md5 f91df397 (commit 8d7a755), on the clone. `spread()` in `views/align.py:167` gives the critique's seven numbers again.

| Pair | Strict | Loose | Surface |
|---|---|---|---|
| `match_4` | 73.7 %, 94 of 100 | 74.3 %, 82 | 30.2 %, 45, below its bar |
| `match_5` | 37.2 %, 97 | 37.9 %, 96 | 24.9 %, 78 |
| `match_1` | 39.8 %, 95 | 16.5 %, 73 | 18.9 %, 37, below its bar |
| `wall_1` | 7.8 %, 40, below its bar | 11.2 %, 31 | 33.3 %, 99 |
| `wall_2` | 3.5 %, 86 | 4.0 %, 60 | 22.1 %, 92 |

- **Five more strict fits:** `match_2` 64.8 %, `match_3` 19.8 %, `fabra_12` 53.4 %, `fabra_34` 60.5 %, `mismatch_7` 3.7 % (92 of 100).
- **What the floor catches among fits that passed:** the walls' loose fits, `wall_2` strict, and `mismatch_7`. In `mismatch_7` all points sit on the far buildings, and the near roofs do not line up. No fit I looked at and found right falls under it.
- **The surface column:** the walls ran with their recorded outlines. The three `match` pairs have none, so I gave them the middle 80 % of the photo. Those three numbers describe my outline as much as the fit.
- **The rule covers surface fits too.** Their points lie inside the outline by design, so a small outline alone can fall under 15 %. The sentence stays true there.

## The review

| # | State | Where | Shown by |
|---|---|---|---|
| R-1, parts shared by two imports | FIXED: a part carries its run's own name and a plain file's mode | `scripts/research/fixture_import.py:79` | `test_two_imports_of_one_name_never_share_a_file` |
| R-2, `procs` keyed by the record | FIXED: job folder and record, for `procs`, `watching` and `left` | `runner/process.py:148` | `test_two_jobs_that_start_one_stage_in_one_second_keep_their_own_child` |
| R-3, a name of 59 characters or more | FIXED: an id may hold 90 characters | `registry/schema.py:31` | `test_a_name_of_sixty_characters_makes_a_job_that_opens`, four flows |
| R-4, the measure's command | FIXED: the shown command makes the three links first | `jobs/records.py:69` | `test_the_measures_command_runs_from_the_shell` runs it with `/bin/sh` |
| R-5, what the browser keeps | FIXED as ruled (M-2) | `web/js/home.js:12` | `test_what_the_browser_keeps_and_how_it_is_forgotten` |
| R-6, the import contract | FIXED: both scripts are on the list | `studio/.importlinter:28` | `test_every_script_the_studio_runs_is_one_it_may_not_import` |
| R-7, a cancel after the last link | FIXED: `import.json` is written inside the clean-up; a cut record says that both photos are in place | `fixture_import.py:119`, `runner/process.py:114` | two tests, one of them for cancelled and lost |
| R-8, a second import | FIXED: 409 with the name of the first | `runner/argv_align.py:218` | `test_a_job_copies_its_pair_once` |

- **R-4 had a second cause.** `command_line` left semicolons bare, so the shell cut every command that carries an outline. That also broke the surface alignment's and the completed export's commands. Any argument a shell would read otherwise is quoted now (`jobs/records.py:60`), and the director's preview quotes the same way.
- **R-1:** I did not add the second sha256 the review proposes. With a part of its own per run, no test could turn it red.
- **The NITs, all FIXED:** N-1 `\Z` in the three patterns; N-2 `argv_align.py:212`; N-3 `argv.py:118`; N-4 `annotations.py:126`; N-5 `media/align.py:51`; N-6 `argv_align.py:122`; N-7 `plan.js`, the three keys pass `esc`; N-8 `server/handler.py:218`, 405 as JSON; N-9, the four pins carry a date.

## The critique

Each of the seven functional defects was reproduced with real clicks first, then driven again after the fix. Six are in `fix_shots/drive/` by script; defect 23 was reproduced by a test.

### The four P1 findings

| # | State | Where | Seen in the drive |
|---|---|---|---|
| Q-1, a grade you did not give | FIXED: the form shows the picks with "Filled in from round 1", and an untouched form saves nothing | `web/js/panels.js:6`, `director.js:234, 285` | `director_mismatch_3`: the amber press sent the old picks before; now it sends nothing and says why. The three boxes of a clip no longer share a key |
| Q-2, the photos on the wrong frame | FIXED: the files come from a saved clip of the chosen frame; without one the button says "save the photos on Before's frame" | `align.js:335` | `match_4`: `after.png` and `before_aligned.png` |
| Q-3, a narrow fit says "They line up" | FIXED as ruled: "It passed its bar on points in one part of the picture.", amber "check the rest"; the spread stands under the anchor points | `views/align.py:51, 167`, `align.js:412` | `wall_2` strict, 3.5 % |
| Q-4, no "no" | FIXED as ruled: "they do not match…" beside the saves opens the loose match, the surface fit, fine-tune by hand and "back" | `align.js:368` | four buttons whole at 1440, 1280 and 1100 px |

For Q-4 the ways stand one press behind the saves. All at once would have made five buttons and cut the bar's sentence at 1440 px.

### The P2 findings

| # | State | Where and what |
|---|---|---|
| Q-5, defect | FIXED | `align.js:390`: the row "1 change waits for a run" shows on the export too |
| Q-6, defect | FIXED | `align.js:252`: the page compares the boxes marked now with each view |
| Q-7, defect | FIXED | `align.js:481`: After alone until an export exists, then the wipe |
| Q-8 | FIXED | `align.js:428`: "No level joints found on finish_field200.", amber "measure with a strip of 32 px" |
| Q-9 | FIXED | `next.js:164`: the bar names the seam and its bar, with "edit the plan" first |
| Q-10 | FIXED | `align.js:399`: "the edges hold" turns amber only after you moved the line |
| Q-11 | FIXED | `align.js:228`: captions and pictures follow the frame setting |
| Q-12 | FIXED | `align.js:14`, `registry/align.py:31`: strict match, loose match, surface fit; a new clip's name begins with it |
| Q-13 | FIXED | `panels.js:59`: the stage's text opens from "?"; the photos show at up to 1,400 px |
| Q-14 | FIXED | `plan.js:137, 142, 168`: words and stills in the bars; the plan's own keys are folded |
| Q-15 | FIXED | `inspector.js:20`: Numbers is folded in the align flow; bars stand beside points, drift and test windows |
| Q-16 | FIXED | `core.js:78`: a hint is titled with the control's words; its key and source show on a press of "?" or with Option |
| Q-17 | IN PART | see below |
| Q-18 | FIXED | `rail.js:15`: the words come from the job's own view; no key was added to `job_row` |
| Q-19 | FIXED | `home.js:35`, `jobs/store.py:278`: the sentence stands under its field, in the failed colour, with the focus |
| Q-20 | FIXED | `panels.js:166`: the bar asks once, in all three flows |
| Q-21 | FIXED | `next.js:65`: "In a Claude session, say "answer the studio's requests"." |
| Q-22 | FIXED | `css/shell.css:78`: two lines under 1,200 px; the frame and the shape stand on the "settings" button |

**Q-17, what stays.** 20 hints, 4 stage sentences of the pair and the director, and 2 error texts say "you" now. The loop's stages `plan`, `skeptic` and `grades` still say "he", and so does the stored override line. `tests/test_loop_snapshot.py` pins all four. On the page these three sentences now open from "?" alone, and the override line is shown in other words (`panels.js:146`). To finish, either repin the snapshot once by your word (backlog T155) or leave them.

### The P3 findings

- **Defects:** Q-23, the chip reads "1 of 481 points on the subject", and "no inlier on the subject" at 0 (`views/align.py:191`). Q-24, a message goes once its cause is gone, and a round left ungraded says "No words were saved."
- **Forms:** Q-25, "try another pair" opens an empty form. Q-26, "save another" is off until a setting or a name changes. Q-27, a text file is refused in the form; the same photo twice gets a red row with "go on" (`align.js:381`).
- **Pictures:** Q-28, the magenta lies on Before's side alone (`align.js:120`). Q-29, the "Before" tag takes the text colour. Q-30, a "?" is 12 px with a 26 px target, and a stage's head has one.
- **Lists and words:** Q-33, plans of other scenes open behind one line. Q-34, "the settings".
- **Q-31, FIXED with one difference.** Enter uses the typed corners and the fold stays open. The focus does not jump at the third corner, since that would stop a longer outline. Tab from a shape that is ready goes to its save button.
- **Q-32, IN PART.** The rail says "2 clips". The tiles still read "export" and "completed export". Renaming them touches about 30 strings on the page, the stage texts, `STUDIO.md` section 14 and the guide. The options: "clip" and "whole frame" everywhere; "clip" for the first tile alone; or leave them.

## The rulings

| # | State | Where and what |
|---|---|---|
| M-1, a new tab | FIXED | `boot.js:16`: the last job, on its next step. A tab you left on the start screen stays there on a reload |
| M-2, "forget these" | FIXED | `home.js:12`: a plain button on the start screen, shown only when there is something to forget |
| M-3, a saved plan | FIXED | `plan.js:98`: the plan stage opens on it |
| M-4, a pair given by path | FIXED | `media/pictures.py:41`, `server/routes.py:111`: `GET /api/jobs/<id>/photo/<i>.jpg`, and `photos` in the align view with the whole photo's size, its EXIF turn applied. For HEIC and RAW the panel says that the first alignment makes the picture |
| M-5, the loop's boxes | FIXED, page-side only | `viewer.js:100-118`: `lock_window`, `windows` and the measure's boxes |
| M-6, the comment above `FLOW_UI` | FIXED | `core.js:7`: all 33 keys, compared with the entries by a test |

**M-5 has a limit.** The registration's boxes can be drawn when still 0 is the frame the others were fitted to, and the size has not changed since. Otherwise the button is off and says why. The prep's view does not carry the homography that another reference frame would need.

**The late ruling.** "The subject is too small for the surface mode" is in `REFUSALS` (`registry/align.py:52`), so such a pair reads `refused`. An outline without area and a matcher that fails its self-test read `failed`. Tests hold both sides, on the fake and against the tool's source.

**The flaky test.** It did not fail in 20 runs. The cause is the one backlog T144 names: 2 of 60 runs of the fake `transitions.py` wrote the same clock values. The fake adds its process id in the last digits now, and a test holds the clock still.

## Gates

| Gate, on the final tree | Result |
|---|---|
| `make -C studio fix` | exit 0, 118 files unchanged |
| `make -C studio qa` | exit 0, 752 unit tests (709 before), 3 import contracts kept, no known vulnerability |
| `make -C studio test` | exit 0, 789 tests (744 before) |
| `test_loop_snapshot.py` | not edited, md5 52ddc22a…, green |
| `match_4` on the clone with the tool of commit 29ffc56 | 481 points, 0.79 px, 94; the default clip at the recorded md5 63300d17… |
| After this table's runs: six cut texts fixed at 22:38 to 22:49 by the verifying subagent (`c_studio_fixes_verify.md`) | its own `fix`, `qa` and `test` at 22:57: exit 0 each, the same counts, 752 and 789 |
| Keyboard rows | 51 of 52 in my script at 22:07. The row "rail ↓" was wrong and is corrected; the verifier's run at 22:59: 52 of 52 |
| Parity crawl against `c_function_inventory.json`, 213 states | the verifier's run at 22:31, before its edits: 153 of 154 controls (the spec dropped I7), 56 of 56 knobs, 31 of 31 chip keys, 0 console errors, 0 hint keys without a row |
| The same crawl in my script, ended at 22:20 | 6 controls read as missing: I7, and the five fields of the director's grade form, which are on the page under a name with `data-own` |
| Detector on the page's address at 2560, 1440 and 1280 px | the verifier's run at 22:26, before its edits: 0 findings, with a broken page as the control |
| Detector on screens | my script, 33 screens at three sizes: 0 findings. The verifier's run at 22:56, 17 touched screens at 2560, 1440, 1280 and 1100 px: 0 findings, the control fired 8 times of 8 |
| Every stage of the 20 jobs made on 2026-12-26, 161 screens at 1440 px | the verifier's run at 22:58: 0 console errors, 0 failed requests, 0 hint keys without a row |
| `make acceptance` | run by the main thread, ended at 22:37 with exit 0, before the verifier's edits |

### Mutations

35 mutations on a copy of the package, each against the test that names it: 35 red. The list is in `fix_shots/drive/mutate.py`, the output in `mutate.log`. One mutation of mine first locked itself and hung; I stopped that test, repaired the mutation and ran it again.

| Area | Count |
|---|---:|
| the review's findings | 15 |
| the spread, the chip, the photos, the form's fields | 7 |
| the late ruling; the fake's clock | 3 |
| the page's text tests | 10 |

## Documents to sync

- **`studio/ARCHITECTURE.md`:** 28 shared routes; the align view's `bars`, `photos`, and `spread` and `narrow` under `inliers`; the test counts; 714 hints (loop 297, pair 67, director 195, align 118, shell 37).
- **`studio/GUIDE.md`:** the names of the three matches, a new tab, "forget these", the photo before a run, the boxes drawn in the loop, Option and "?" for a hint's source, the question before a round is left ungraded.
- **`.claude/conventions/studio.md`:** a dated row for the import contract; the page's rule on what the browser keeps. **`contracts.md`:** the photo route, `field` on a refused form, 405.
- **`STUDIO.md` section 14:** the spread rule and the chip's text. **`DESIGN.md`:** the bar's two lines under 1,200 px, a hint's title, the "?" at 12 px, a changed setting in the text colour.
- **Backlog rows this round closes:** the name of 60 characters (T137), the flaky relation test (T144), the photo given by path (T147), the loop's typed boxes (T148), the rail's words for an align job (T149), the four lagging texts (T158).
- **Closed in part:** the copy into `fixtures/` (T150), the hint rows without a reader (T154), the sentences that say "he" (T155), the start screen in a new tab (T159).

## Constraints discovered

- At 1280 px and below the inspector sits under the panel, and the bar leaves the window once you scroll down to it. That is older than this round.
- The review's row for a subject without points offers the edges and the surface fit, not "they do not match…". It keeps four buttons that way.
- The first job view of a pair decodes both photos once for their pictures; after that the view of an align job answered in 5 to 14 ms.

## Confidence: 90 %

Tiers: real-pair-VERIFIED for `match_4` and for `wall_2` from the start screen to the measure; harness-tested (the fakes and a tmp root) for the review's findings; the rest was driven on the clone. Lower on the words, which nobody outside this session has read, and on the 15 %.

## Gaps

- **Not run:** `make acceptance`, Safari, a screen reader, a zoomed page, a DNG or an ARW photo.
- **No answer from Claude:** the verdict rows were read, not driven. A page build and a full loop render were not driven either.
- **Not reproduced:** the import cut between its last link and its record. The test raises the signal at that line.
- **The HEIC pair** given by path was opened, not aligned.
- **Left on disk:** `f1/` in the session's scratchpad, a clone made without extra space; `match_88` is in the clone's `fixtures/`, never in the real folder. My server (port 8471) and my Chrome (port 9471) still ran when I stopped at 22:15. The verifying subagent stopped both at about 23:00.
- **No cold reader** read this report.
