---
reader: the page fixers FX-A and FX-B while they build, then the main thread and the records round; none saw this session
shape: report
date: 2026-12-27
---
# FX-S: the fix round on the server

**State at 20:20: nothing is built yet.** The tree is closed until the main thread commits it. The section "Contracts as built" says what I will build; a row turns to BUILT, with the time, when its tests are green.

## Contracts as built

Every key below is an addition. Where a key is absent, the server is older: keep the page as it is then.

| # | What | Shape | State |
|---|---|---|---|
| 1 | a paused chain | `chain.state` is `paused`; `chain.left` is `{"looks": 2}` (null in every other state); `chain.stopped` holds the sentence. The steps that wait keep the state `waiting`. `POST /api/jobs/<id>/chain/resume` with `{}` answers 202 with the chain, or 409 when it is not paused. `POST .../chain/cancel` ends a paused chain as `cancelled`. `POST .../chain` may start another one over it | planned |
| 2 | ceilings | `caps.looks` above 5 or `caps.usd` above 5 is a 400 with a sentence; so is a `look` run with `usd` above 5 | planned |
| 3 | a job put away | each row of `GET /api/jobs` gains `hidden` (bool), `drive` (bool), `thumb` (url or null) and `kept` (`{"kind", "name"}` of the clip he kept last, or null). `POST /api/jobs/<id>/hide` with `{"hidden": true}` or `false` answers the row. `GET /api/jobs` leaves hidden rows out; `GET /api/jobs?all=1` holds them. The job view's `job` is unchanged | planned |
| 4 | takes | each row of the job view's `candidates` gains `thumb` (url or null), `kept` (bool), `preview` (bool), `what` (a list of sentences such as "the clip's length 2 → 4.5"; empty for the first take; at most four), `no_still` (bool), and for a preview `same` (row 6). The list holds one preview at most, the newest; a preview he kept is a take. `work.looks` holds the previews and the parts that are on disk | planned |
| 5 | a setting that cannot act | in the timeline's `tables.affects`, each row gains `acts`: `{"ok": true, "why": null}`, or `{"ok": false, "why": "<a sentence>"}`, for the job's effective state | planned |
| 6 | an equal preview | the answer of `POST work/preview` comes before the clip exists, so `same` cannot stand there. It stands on the run's record (`GET .../stages/<record>`) and on the preview's candidate row once the run is `done`: `true` when its md5 equals the clip of the same size made before it, `false` when not, absent when there is none to compare. For a directed clip, `POST director/frames` answers `same` beside `frames`: `true` when every picture equals the one of the question before, `null` when it cannot tell | planned |
| 7 | a recipe's question | each row of `GET .../choice` (`now` and `chips`) gains `measured`, a list of clauses that each hold a number; `why` is the same clauses in one text. `asks` is the recipe's question, or null once a press or his marks answered it. `missing` lists what it still needs (`"marks"`, `"an outline"`, `"a generated still"`): a chip with `"marks"` in `missing` cannot be applied yet, so its press should lead to the marks | planned |
| 8 | a mark that took too much | the mark's row gains `too_much` (bool), and the answer of `POST marks` repeats it at the top. It is true when a brush stroke's region is more than ten times the stroke. A click and a drawn shape never set it | planned |
| 9 | a camera's move | the `clips` track of a directed clip gains one item `{"id": "camera", "kind": "camera", "a", "b", "label": "the camera", "sub", ...}` in a row of its own, over the frames in which the plan moves the camera. It has no handle; `select.keys` names the camera's settings | planned |
| 10 | plain names (FX-B, 1) | `GET /api/registry` gains `called`: `{flow: {key: name}}`. The keys are the ones of ranges and affects: `"render.seconds"`, `"timeline[*].n"`, `"set.tr.window"` | planned |
| 11 | a mark's frame (FX-B, 2) | each item of the timeline's `marks` track gains `frame`, the clip's own frame number. `a` and `b` say where that frame stands on the timeline as drawn, also while a length change waits. Post `frame`; never map `a` back. A generated still has `frame` null | planned |
| 12 | "keep this one" on a preview (FX-B, 3) | `POST .../keep` on a preview is taken. The clip leaves `work.looks`, its `preview` turns false, its `kept` true, and no clearing removes it. The changes that wait stay waiting | planned |
| 13 | a draft that failed | a run that ends `failed`, `refused`, `lost` or `cancelled` puts its changes back among the waiting ones. Such a row of `work.pending` gains `failed`: `{"record", "state", "reason"}` | planned |
| 14 | who wrote a waiting change | a card made by a rule signs its changes `by: "rule"`, no longer `recipe`. A row of `work.pending` that came from a card gains `card`, the card's title | planned |
| 15 | a job with a broken file | the job view always answers and never holds NaN. It gains `broken`: `[{"what": "<file or stage>", "why": "<a sentence>"}]`, empty for a sound job. Say it on the page when it is not empty | planned |
| 16 | a second job only with a plan | `POST work/changes` with a technique of the director flow: when the marks decide no plan and the pair has none, no job is made. A pressed recipe without marks answers `technique` with `job` the present job, `opened: false`, `missing: ["marks"]` and `note`; `GET .../choice` then has it under `now` with its question. Marks that decide nothing answer 409 with `undecided: true` (the page's `mkDirect` reads that already). `{"flow": "director"}` without a recipe, sent by `owner`, still opens the job: Claude's plan needs a place | planned |
| 17 | presses at once | a second press for a run that is under way with the same settings answers 409 with a sentence | planned |

Start a drive's server with `REVEAL_STUDIO_DRIVE=1`: every job it makes is marked `drive` and starts hidden.

## Findings

State is `open`, `fixed`, `not a defect` or `left`. The first letter names the report: R the Fable review, C the critique, D the drive, U the follow-ups.

| Finding | What | State |
|---|---|---|
| R-F1 | a chain of another server runs its looks | open |
| R-F5 | ceilings | open |
| R-F2 | runs started at once share a `.part` folder | open |
| the flaky test | `test_a_second_runner_on_the_same_folder_starts_no_step_twice` | open |
| R-F3 | a failed draft swallows its changes | open |
| R-F4 | no hard bounds | open |
| R-N1 | `/timeline/01/n` | open |
| R-N2 | `director/frames` checks nothing | open |
| R-N3 | previews stay for good, under a real draft's name | open |
| R-N4 | two children without an argv on record | open |
| R-N5 | a pending `name` is dropped | open |
| C-4 | facts nobody measured; an empty second job | open |
| C-6 | settings that change nothing | open |
| C-10 | takes | open |
| C-11, U-9 | putting a job away; drives | open |
| C-12 | the camera's bar | open |
| C-13 | a measured card signed as a recipe | open |
| C-15 | a region that took too much | open |
| C-16 | marks on a HEIC or RAW photo | open |
| C-20 | one fixed temp name | open |
| D9 | NaN shuts a job | open |
| D5 | "not this" cuts the whole region | open |
| D1 | a mark's frame | open |
| D3 | a rule measured on a preview | open |
| D10 | a recipe offered and then refused | open |
| D11 | after "discard" the bar names the discarded recipe | open |
| U-11 | `no_fit` says what was measured | open |
| U-12, U-19 | previews: where the time goes; old ones | open |

## Tests and their mutations

## What I drove

## Not done

## Processes
