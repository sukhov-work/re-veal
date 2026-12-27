---
reader: the main thread, the page fixers FX-A and FX-B, then the records round; none saw this session
shape: report
date: 2026-12-27
---
# FX-S: the fix round on the server

**Every finding of the brief is closed on the server, but for the four rows under "Left, with the reason".** Both gates are green on the tree that FX-A and FX-B share: `make -C studio qa` with 1,727 unit tests (21:21), `make -C studio test` with 1,802 passed and 1 skipped (21:42; the skipped one needs a folder that was deleted). Nothing is committed, and the Linux workflow has not run on this code.

What changed for the owner:
- No look by Claude starts without his press. Rounds that a stopped server left wait as `paused` and say how many looks are left.
- A draft that fails gives his changes back, each named with the run that failed.
- A press on "not this" cuts near the stroke. On the drive's own photo and strokes the man keeps 2.15 % of 2.64 %; before he kept 0.35 %.
- HEIC photos take marks.
- A job always opens, whatever a script wrote into its files.

Asked of the main thread:
1. Read "Left, with the reason" and put its four rows into the backlog.
2. Give the records round the list under "For the documents".
3. Start no server of an older commit beside one of this code. A server of commit f6071fc took over rounds that were cut short and ran two looks that nobody pressed (`e_fx_a_bar_flows.md`, Driven, 13; the `claude` program was a stand-in). At 21:35 no server listened on the owner's port 8380.

[revert: the fix round's commit reverted. Switches of their own: `REVEAL_STUDIO_DRIVE` unset, `KEEP_PREVIEWS` in `jobs/takes.py`, `KNOB_BOUNDS` and `PLAN_BOUNDS` in `registry/ranges.py` emptied.]

Words used here. A *look* is one run of the `claude` program. A *chain* is several runs that one press starts. A *preview* is the small draft that a moved setting renders by itself. The letters before a finding name its report: R the Fable review, C the critique, D the drive, U the follow-ups. Paths without a folder are under `studio/src/reveal_studio/`.

## Contracts as built

Every key below is an addition. Where a key is absent, the server is older: keep the page as it is then.

| # | What | Shape | State |
|---|---|---|---|
| 1 | a paused chain | `chain.state` is `paused`; `chain.left` is `{"looks": 2}` (null in every other state); `chain.stopped` holds the sentence. The steps that wait keep the state `waiting`. `POST /api/jobs/<id>/chain/resume` with `{}` answers 202 with the chain, or 409 when it is not paused. `POST .../chain/cancel` ends a paused chain as `cancelled`. `POST .../chain` may start another one over it | BUILT 21:02 |
| 2 | ceilings | `caps.looks` above 5 or `caps.usd` above 5 is a 400 with a sentence; so is a `look` run with `usd` above 5 | BUILT 21:02 |
| 3 | a job put away | each row of `GET /api/jobs` gains `hidden` (bool), `drive` (bool), `thumb` (url or null) and `kept` (`{"kind", "name"}` of the clip he kept last, or null). `POST /api/jobs/<id>/hide` with `{"hidden": true}` or `false` answers the row. `GET /api/jobs` leaves hidden rows out; `GET /api/jobs?all=1` holds them. The job view's `job` is unchanged | BUILT 21:02 |
| 4 | takes | each row of the job view's `candidates` gains `thumb` (url or null), `kept` (bool), `preview` (bool), `what` (a list of sentences such as "the clip's length 2 → 4.5"; empty for the first take; at most four), `no_still` (bool), and for a preview `same` (row 6). The list holds one preview at most, the newest; a preview he kept is a take. `work.looks` holds the previews and the parts that are on disk | BUILT 21:02 |
| 5 | a setting that cannot act | a pair's settings only: the conditions are the ones that were measured. In the timeline's `tables.affects`, each row gains `acts`: `{"ok": true, "why": null}`, or `{"ok": false, "why": "<a sentence>"}`, for the job's effective state | BUILT 21:02 |
| 6 | an equal preview | the answer of `POST work/preview` comes before the clip exists, so `same` cannot stand there. It stands on the run's record (`GET .../stages/<record>`) and on the preview's candidate row once the run is `done`: `true` when its md5 equals the clip of the same size made before it, `false` when not, absent when there is none to compare. For a directed clip, `POST director/frames` answers `same` beside `frames`: `true` when every picture equals the one of the question before, `null` when it cannot tell | BUILT 21:02 |
| 7 | a recipe's question | each row of `GET .../choice` (`now` and `chips`) gains `measured`, a list of clauses that each hold a number; `why` is the same clauses in one text. `asks` is the recipe's question, or null once it is answered: by his press, or, for a recipe that needs marks, by his marks. `missing` lists what it still needs (`"marks"`, `"an outline"`, `"a generated still"`): a chip with `"marks"` in `missing` cannot be applied yet, so its press should lead to the marks | BUILT 21:02 |
| 8 | a mark that took too much | the mark's row gains `too_much` (bool), and the answer of `POST marks` repeats it at the top. It is true when a brush stroke's region is more than ten times the stroke. A click and a drawn shape never set it | BUILT 21:02 |
| 9 | a camera's move | the `clips` track of a directed clip gains one item `{"id": "camera", "kind": "camera", "a", "b", "label": "the camera", "sub", ...}` in a row of its own, over the frames in which the plan moves the camera. It has no handle; `select.keys` names the camera's settings | BUILT 21:02 |
| 10 | plain names (FX-B, 1) | `GET /api/registry` gains `called`: `{flow: {key: name}}`. The keys are the ones of ranges and affects: `"render.seconds"`, `"timeline[*].n"`, `"set.tr.window"` | BUILT 21:02 |
| 11 | a mark's frame (FX-B, 2) | each item of the timeline's `marks` track gains `frame`, the clip's own frame number. `a` and `b` say where that frame stands on the timeline as drawn, also while a length change waits. Post `frame`; never map `a` back. A generated still has `frame` null | BUILT 21:02 |
| 12 | "keep this one" on a preview (FX-B, 3) | `POST .../keep` on a preview is taken. The clip leaves `work.looks`, its `preview` turns false, its `kept` true, and no clearing removes it. The changes that wait stay waiting | BUILT 21:02 |
| 13 | a draft that failed | a run that ends `failed`, `refused`, `lost` or `cancelled` puts its changes back among the waiting ones. Such a row of `work.pending` gains `failed`: `{"record", "state", "reason"}` | BUILT 21:02 |
| 14 | who wrote a waiting change | a card made by a rule signs its changes `by: "rule"`, no longer `recipe`. A row of `work.pending` that came from a card gains `card`, the card's title | BUILT 21:02 |
| 15 | a job with a broken file | the job view always answers and never holds NaN. It gains `broken`: `[{"what": "<file or stage>", "why": "<a sentence>"}]`, empty for a sound job. Say it on the page when it is not empty | BUILT 21:02 |
| 16 | a second job only with a plan | `POST work/changes` with a technique of the director flow: when the marks decide no plan and the pair has none, no job is made. A pressed recipe without marks answers `technique` with `job` the present job, `opened: false`, `missing: ["marks"]` and `note`; `GET .../choice` then has it under `now` with its question. Marks that decide nothing answer 409 with `undecided: true` (the page's `mkDirect` reads that already). A recipe he pressed before goes along with `by: marks`, and the reason speaks of what that recipe needs. `{"flow": "director"}` without a recipe, sent by `owner`, still opens the job: Claude's plan needs a place | BUILT 21:02 |
| 17 | presses at once | a second press for a run that is under way with the same settings answers 409 with a sentence | BUILT 21:02 |

Start a drive's server with `REVEAL_STUDIO_DRIVE=1`: every job it makes is marked `drive` and starts hidden.

## Findings

| Finding | State | What was done | Shown by |
|---|---|---|---|
| R-F1, a second server runs another's looks | fixed | `runner/chain.py`: a chain names the server he pressed in. Before a look any other server pauses it; the steps that cost nothing go on | `test_paid_steps.py`, 12 tests. The review's two scenarios, played with real servers, are red on a337c86 (three looks) and green now (one look) |
| R-F1 for a sequence | not a defect | the chain of a sequence starts drafts and renders in the jobs of its joints, never a look. A live server's chain is only read | the restart tests of `test_sequence_flow.py`; `test_a_live_servers_rounds_are_only_read` |
| R-F5, no ceiling | fixed | 5 looks a chain, 5 dollars a look, on every way in: the chain, a resumed chain from disk, a request, the look's own run | `test_the_server_holds_the_ceilings`, `test_one_look_holds_the_ceiling_too` |
| R-F2, runs share a `.part` folder | fixed | a start lock per job, held from the free name to the record's first write; the record's folder is claimed with `mkdir` | `test_starts.py`: six presses give one 202 and five 409; twelve runs of a chain and of hand presses have twelve folders |
| The test that failed now and then | fixed | two runners finished one record under two separate locks and one temp name. The end of a run now holds the record's folder, and every write has its own temp name | 160 runs, eight at a time: 0 failures now, 2 on a337c86 (B5c counted 12 of about 160) |
| R-F3, a failed draft keeps its value | fixed | `jobs/work.py` `run_ended`: the changes wait again, and the plan is the one before | one test for each of the ends failed, refused, lost and cancelled, and one that a good run gives nothing back |
| R-F4, no hard bounds | fixed | `registry/ranges.py`: 8 settings and 11 plan keys | `test_changes.py`; on the real server `fps` 0 answers "fps is 1 to 120, not 0" |
| R-N1, two names for one place | fixed | `/timeline/01/n` names nothing | `test_one_place_has_one_name` |
| R-N2, `director/frames` checks nothing | fixed | the body goes through the checks of a stored change | `test_a_question_for_frames_is_checked_like_a_change` |
| R-N3, previews for good | fixed | names begin with `preview_`; the five newest stay; a kept one is a take. The single frames of a directed clip follow the same rule | `test_takes.py`, `test_equal_frames_are_named_and_old_ones_cleared` |
| R-N4, two children without a recorded command | not a defect | `conventions/studio.md` names both since the records round | read |
| R-N5, a typed name dropped | fixed | the next run takes it; "a/b" is refused at the change | `test_a_name_that_no_folder_can_have_is_refused_at_the_change` |
| C-4, facts nobody measured | fixed | a recipe's reason holds measured clauses only, and its question stands until his marks answer it. A directed job opens only when his marks decide a plan or the pair has one | `test_a_reason_holds_only_what_was_measured`, `test_a_recipe_without_marks_opens_no_empty_job`, `test_marks_that_decide_no_plan_leave_no_job` |
| C-6, settings that change nothing | fixed for a pair | three conditions, and `same` on a preview | `test_a_setting_that_cannot_act_says_why`; on two HEIC photos of one scene `zoom` 0.1 to 0.3 answered `same: true` |
| C-10, takes | fixed on the server | `views/takes.py` | `test_a_take_says_what_it_changed`, `test_a_loops_take_names_the_step` |
| C-11 and U-9, the job list | fixed on the server | put away, drives' jobs, a picture a row. A row's picture reads one frame, not the whole clip | `test_takes.py`; 212 jobs answer in 0.24 s on the real tree |
| The Linux workflow, `test_server.py:470` | fixed | the list is in the order of `created`, now written to the microsecond, then of the id | `test_jobs_of_one_instant_stand_in_one_order` and the test beside it. The workflow itself has not run on this code |
| C-12, the camera's bar | fixed on the server | one bar over the whole clip: the plan gives the camera no window of its own | `test_the_camera_of_a_directed_clip_has_a_bar` |
| C-13, a card signed as a recipe | fixed | `by: "rule"`, and the card's title on its changes | `test_proposals.py` |
| C-15, a region that took too much | fixed on the server | `too_much` | `test_a_region_far_larger_than_its_stroke_is_named` |
| C-16, marks on HEIC and RAW | fixed for HEIC | `select_region.py develop` writes a JPEG of all pixels with the tools' own readers. The selection runs on that JPEG, and its pixels are the photo's | integration test on `match_1_S.HEIC` and `fabra_12_F.heic`; the drive below. RAW is UNVERIFIED: `fixtures/` holds none |
| C-20, one temp name | fixed | with the finding on the test above | `test_two_writers_of_one_record_both_land_whole` |
| D9, NaN shuts a job | fixed | NaN is read and written as null; a leg from a still to itself is refused; a broken file is named under `broken` | `test_views.py`; the drive's job `loop_angel_portrait_20261227-185727` opens again |
| D5, "not this" cuts the whole thing | fixed | `select_region.py` `cut_near` | two tests in `test_marks.py`; the numbers at the top |
| D1, a mark on another frame | fixed on the server | the model was wrong: each mark now carries `frame` | `test_a_mark_stands_where_its_frame_is_drawn` |
| D3, a rule measured on a preview | fixed | `registry/signals.py` leaves previews and parts out | `test_no_rule_speaks_of_a_preview` |
| D10, offered and then refused | fixed on the server | the recipe asks for two places that lie apart, and says `missing: ["marks"]` until then | `test_a_person_changes_places_once_two_places_are_marked` |
| D11, the discarded recipe | fixed | the pressed recipe leaves `choice.json` with its last change | `test_a_discarded_recipe_is_named_no_more` |
| U-11, `no_fit` | fixed | it gives Reveal's answer and the measured numbers | `test_no_fit_says_what_reveal_found` |
| U-12 and U-19, previews | fixed in part | old ones are cleared. The 2.2 s to load torch and the depth model stay, as the brief rules | above |

## Left, with the reason

| What | Why |
|---|---|
| Conditions for a loop, a directed clip and a before and after | nobody measured which of their settings can lie idle. The md5 check `same` covers a loop's leg and a directed clip's frames |
| A sun that becomes a galaxy's small core | the rule that writes a plan from marks stops at half the size. The recipe for a far light has no such rule; the director can plan it |
| Finding the lights and the people before the first stop | the critique calls it the larger fix, and it is a new feature |
| Marks on a RAW photo | no file to run it on |

## Tests and their mutations

About 95 new test cases, in three new files (`test_paid_steps.py`, `test_starts.py`, `test_takes.py`) and nine old ones. I broke the code 30 times in a copy without links, once per rule. 27 turned red at once. Three stayed green, so I sharpened their tests, and the same three turned red then. The list with each change is `mutate.py` in the scratch folder below.

Pins that moved, each for a contract above:
- the shared routes, 29 to 30, and the editor's, 8 to 9;
- four keys of a job's row, `broken` on the job view, `called` on the registry view;
- the sentences on the two caps;
- the moves that a loop of two stills offers.

`test_loop_snapshot.py` compares the four new keys of a row apart; its data did not change.

## What I drove

I started a server as a drive on the real tree, port 8480, and made one pair job from two HEIC photos (`match_1`).

| Step | Observed |
|---|---|
| the job | marked `drive`, out of the list, in `?all=1` |
| `GET marks` | 1.65 s the first time, then 0.00 s; both photos 6048×8064 px |
| a stroke | 0.65 s; 47 % of the photo, `too_much: true` |
| the first cut | done after 18.6 s; a flow morph on 492 matched points |
| `zoom`, which `acts` calls idle | a preview after 6.3 s, `same: true` |
| "keep" on that preview | a take: `kept` true, `preview` false, out of `work.looks` |
| rounds of 100,000 looks | refused, 400 |

I drove no page, and no real `claude` program ran. FX-A and FX-B drove their pages on this code: a paused chain with its press, marks on HEIC photos, and D9's two presses are in their reports.

## Locks

A thread takes them in this order: the chain's (`<job>/stages`), the start's (`<job>/cache`), a record's (its folder), the working state's (`<job>`). The start's lock may be entered twice by one thread; the others may not.

## For the documents

- `conventions/contracts.md`: the 17 rows above; the joint's state `short` from report `e_b5c_sequence_verify.md`.
- `conventions/studio.md`: `jobs/takes.py` and `views/takes.py`; the lock order; `REVEAL_STUDIO_DRIVE`; `select_region.py develop` as a fifth short child without a record.
- `studio/ARCHITECTURE.md`: the counts of routes, modules and tests. `studio/GUIDE.md`: `paused`, "put away", marks on HEIC.

## Limits of this report

No reader without this session's context read it. A new leg on a loop of two stills is refused where the next leg leads to that still already; the page offered it before.

## Processes and jobs

My server on port 8480 (pid 75567) is stopped. The test servers of `test_paid_steps.py` end with their tests. My one job is `pair_fxs_heic_20261227-210441` under `benchmarks/runs/2026-12-27/studio/`, marked as a drive's and put away. Scratch: `/private/tmp/claude-501/s/737861590267/scratchpad/fx_s/`, which a reboot may clear.
