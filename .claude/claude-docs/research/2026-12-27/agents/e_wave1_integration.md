---
reader: the main thread, then the wave 2 builders; none saw this session
shape: report
date: 2026-12-27
---
# The integrator of wave 1: the combined tree

**Both gates are green on the combined tree:** `make qa` with 1,341 unit tests, `make test` with 1,393 passed and 1 skipped (2026-12-27, 15:54 to 16:07).

- Nothing is left red, and no choice between two builders' behaviours was needed.
- One defect was found by the drive and fixed in the page: a director job made by a chain opened with a change nobody had made.
- The renderer's md5 pin is moved, and both anchor clips reproduce with the present file.

| Asked of | What |
|---|---|
| the main thread | run `make -C studio acceptance` and check that the director drive ran: its md5 pin no longer makes it skip. Decide what replaces the skipped test under "Gates" |
| builder BC | its studio part can land: the counts below are the ones it waits for |
| builders BW, B2b and B3b | the rows under "For wave 2" |

Words used here. An **effective** state is a job's last run with the changes that wait applied. A **part** is a render of some steps of a loop alone. The builders' letters are those of the design note's section 10; the briefs of BW (the editor's wiring) and BC (the leg's speed curve) are in `briefs/`.

## Gates

| Run | Result |
|---|---|
| ruff, the format check and mypy strict, 15:33, before any edit of mine | green on 165 files; mypy on 94 |
| the unit layer, 15:33 to 15:39, before any edit of mine | 1,339 passed, 1 failed |
| `make qa`, final tree, 15:54 to 16:00 | green: 1,341 passed; lint, mypy, vulture, deptry, pip-audit, 3 import contracts, radon, prose |
| `make test`, final tree, 16:00 to 16:07 | green: 1,393 passed, 1 skipped, 7 acceptance tests left out |

The 11 reds of 15:21 were down to 1 before I edited anything. No file under `studio/src`, `studio/tests` or `scripts/research` changed while the final gates ran.

- **The skipped test is lost coverage.** `studio/tests/test_fits.py:114` compares the fits table with two real preps under `benchmarks/runs/2026-11-05/loopseq/windows/`. The owner deleted that folder, so the test skips. It needs new preps with their recorded values, or its removal.
- **What the tree held.** Builder BC's default-off key `curve` stood in `scripts/research/loop_seq.py` from 15:47 (md5 5f9208a96369772d4b2eec57aeb41021). My unit run of 15:33 and the first loop drive ran before it, the final gates with it. BC's studio files were not in the tree.

## Edits, with file, line and reason

I compared the tree with a copy taken before the first edit: these four files are all that I changed.

| File | Edit | Reason |
|---|---|---|
| `studio/tests/test_server_pair.py:189-191, 201` | the expected warnings of a render hold the ruling on the preset `morph` beside the row about the ungraded round | F1's test pinned the whole list. B2a's new ruling warns on a pair without shared geometry, which the fake pair is. Both rows are meant; no answer of a route changed |
| `studio/src/reveal_studio/web/js/changes.js:112-113` | `workDirKnobs` takes an empty concept as the plan's first one | the mismatch below |
| `studio/tests/test_page.py:286-291` | `test_opening_a_director_job_changes_nothing` | holds that fix. Mutation: the new condition taken out of a copy turned it red (1 failed, 33 passed) |
| `studio/tests/acceptance/test_b_director_flow.py:17, 49` | the renderer's md5 | next section |

The lists of scripts agree and needed no edit: `runner/argv.py` `SCRIPTS` (10 names), `config.py`, `studio/.importlinter` and `tests/conftest.py`. `test_loop_snapshot.py` is green and unchanged.

## The renderer's md5 pin

`scripts/research/director_render.py` is at 0318a86ef1965775dc63871089cfdf52, the value B4 reported. The commit 89ac2fc holds 05cd6e1d95adbb3c83313b98b3f43815. I rendered the two anchor drafts of `mismatch_3_r12` c1 with the present file into my scratch folder:

| Settings | md5 of the clip | Pinned |
|---|---|---|
| two knobs | 01b3cf3c769ee45e44a73f1ade36a3b6 | the same |
| four knobs | 5b3ee379776ae4e8ce2dec4fa3293740 | the same |

`transitions.py` is still at its pin 7ef5dcae070c223e360c9c2e533df6c1. No acceptance test pins the md5 of `loop_seq.py`.

## The page against the contracts as built

I read `changes.js`, `timeline.js` and `editor.js` against the reports of F1 and F3 and the code of the routes. The bodies and the keys agree, with one exception, which is fixed.

**The exception.** The registry's default concept is an empty text, which means the plan's first one. F1's chain records it so; the page always holds the concept's id. On opening such a job the page posted `render.concept` from "" to "c1", and the bar read "Changed since the last clip: 1 change."

| Check of the fix | Observed |
|---|---|
| a new first-cut director job, before the fix | one POST to `work/changes` on opening |
| the same job, after | no POST; "The draft is ready."; nothing pending |
| `seconds` changed to 2.5, then another plan chosen and its concept c2 | each posted one change |
| all 66 jobs on disk opened in the editor with POST blocked in the tab, before the fix | no POST, no console error, a timeline in each. The six older director jobs name `c1` in every render record; the first job of my drive had stored its stray change already |

What I also drove, since F2's report lists it as not driven:

| Contract | Observed |
|---|---|
| an older clip of another plan | chip "made from another plan", `base_differs` true, `go_on` filled |
| "edit this clip" | one POST `work/base` `{kind, name}`; the base became `job:starter`, and its bars could be dragged |
| `]` twice, Cmd-Z, Shift-Cmd-Z | 8 to 10 frames, back to 8, again 10 |
| "render this part" | POST `work/render` `{"stage": "render", "draft": 480, "steps": [1]}`; an 11-frame clip in 2.6 s; `source.part` `{"steps": [1], "offset": 11}`; clip frame 0 stood at timeline frame 11 and frame 10 at 21; the change stayed pending |
| a structure edit (`split` of a hold at frame 5) | one POST `timeline/op`, and nothing after it |

## For wave 2

| # | What | Where | For |
|---|---|---|---|
| 1 | No page code starts a chain. The page draws and stops one | `POST /chain` | B2b |
| 2 | No button calls "keep this one" | `POST /keep` | B2b |
| 3 | `pickPath` is used by the director's new-job form only; the other start forms take typed paths | `web/js/pick.js`, `web/js/director.js:380` | B2b |
| 4 | No page code calls a route of the marks | `/marks` | B3b |
| 5 | `dPreviewFrames` has no caller | `web/js/director.js:301` | BW |
| 6 | A draft of changed settings takes its name from the last run's plan: the draft of the plan `starter_v2` was named `starter_2`. An empty `name` in the body lets the server take the plan's own name | `web/js/changes.js` `workStart` | BW |
| 7 | A concept switched to c2 and back to c1 leaves one change, "" to "c1". The bar counts it, and the clip would be the same | `web/js/changes.js` `workDirKnobs` | BW |
| 8 | A chain that ends well with a reason (READY, a cap) shows no reason: `chainRow` returns the flow's own row for `done` | `web/js/changes.js` `chainRow` | B1 |
| 9 | The default selection took the whole building for a stroke on the cabinet of `match_4` (see the drive). The way out, `engine: "grabcut"`, needs a visible control | `POST /marks` | B3b |
| 10 | `reveal-studio check` lists neither `select_region.py`, `marks_to_layers.py` nor the dialog's program | `cli.py:142` | the records round |

The model's whole-clip `length` handle and an item's `edit.moves` are served and not read by the page. The settings and the server's refusal cover both today.

## The drive

All on my server on port 8451 and a headless Chrome at 1440×900, in new jobs. Presses, drags and keys were mouse and key events sent to the browser. The choices in a select field and the typed `seconds` were set by script with the field's own change event.

**The loop, `loop_integ_angel_20261227-154120`,** from the angel stills:

| Step | Observed |
|---|---|
| `POST /chain` `first_cut` | `done` after 6.8 s: registration, plan, render; a 40-frame draft `starter` |
| a press on the job in the start screen | the editor view; bars of 12, 8, 12 and 8 frames; "The draft is ready." |
| the end of leg 1 dragged | the bubble read "13 f · 0.52 s +5"; one POST, `/timeline/1/n` from 8 to 13 |
| reload | leg 1 has 13 frames, the clip 45; "Changed since the last clip: 1 change."; chip "changed since this render" |
| "render a 480 draft" | `done` after 4.3 s, 45 frames; the record names `job:starter_v2` and carries the change; that plan holds `"n": 13`; nothing pending |

**The marks, `pair_match_4_20261227-154201`,** by `curl`:

| Step | Observed |
|---|---|
| a brush stroke down the cabinet on photo A | 201 in 0.20 s, engine `elements`: the element "building", 80 % of the photo |
| `marks/changes` after it | no change, and "This colour stands on one photo only, and a pair's morph needs both. ..." |
| the same colour on photo B | `partner` `m1`; `marks/changes` gives one change of `render.anchors`: "5 matched points (place and size). They fold the picture nowhere." |
| those changes to `work/changes`, then `work/render` at 480 px | 200; the draft is `done`, its argv holds the five points on the 480 px canvas |
| both marks again with `engine: "grabcut"` | 1.30 s and 1.15 s at a load of 4; 20 % and 21 % of the photos. This is the time B3a asked for: under its 2 s |
| points counted in another size | 400 with `field: "size"` |

## Console errors on the editor view, per flow

None. On one job per flow I pressed every bar, opened both tabs and went to the strip view and back.

| Flow | Job | Errors and warnings |
|---|---|---|
| loop | `loop_integ_angel_20261227-154120` | none |
| pair | `pair_match_4_20261227-154201` | none |
| director | `director_mismatch_3_20261227-154253` | none; the stray POST above was found here |
| align | `align_match_4_20261227-154253` | none |

## Processes

| Process | State |
|---|---|
| my studio server, pid 62048, with `caffeinate` 62051, port 8451 | stopped by pid at 15:54 |
| my headless Chrome, pid 62073, port 9451 | stopped by pid at 15:54 |

A fifth job is `director_mismatch_3_20261227-155159`. The drive scripts and logs are in `/private/tmp/claude-501/s/737861590267/scratchpad/integ/`, with one mutation copy that holds no link.

## Not done

- `make -C studio acceptance`, as ordered.
- The older jobs were opened and read only; I changed and rendered nothing in them.
- The chain's stop button, the zoom and a box drawn on the picture were not driven; builder BW's brief has them.
- No reader without the session's context read this report.
