---
reader: the main thread, builders B1, B3b, BW and B5, the next session; none saw this session
shape: report
date: 2026-12-27
---
# B2b: the first cut and the start screen

A press on the start screen now makes a first draft with nothing typed, in all four flows, and the bar says which technique it
took, on which numbers, and how you graded it before. Two photos that share no geometry stop with the two ways on, and no
preset is made of them. A directed clip of two photos without a catalogued plan waits for marks. Built and driven with real clicks on 2026-12-27, 16:10 to 17:16.

- A pair no recipe was written on (the two angel stills): 10.3 s from the press to the draft. The same stills as a loop: 8.2 s.
- The relation is read at 1920 px in the time the 480 px read took (1.8 s). Three of the four pairs I measured read as unrelated
  at 480 px, and two of those three read as one scene now.
- A press on another technique opens a job of the same photos beside this one, with its marks.
- No field for a path is left on the page while the file dialog exists.

Asked of the main thread:

| What | Why |
|---|---|
| run `studio/tests/acceptance/test_b_pair_flow.py` | its pins moved with the relation; I did not run it |
| have "let the director plan it" pressed once in builder B1's drive | a press costs money and sends the photos, so I did not |
| give the sentences under "NOT done" to the text round | my change made them untrue, in files of others |

Words used here. A **recipe** is a named technique with its trigger and start values (`registry/recipes.py`). A **sibling** is a
job of another flow on the same photos, opened from this one. A **class B** pair shares no geometry. A **chooser** is a function that
picks the settings of a chain's step. The builders' letters (B1, B3b, BW, F1, S1) are those of the design note's section 10.

## Contracts as built

### A change of technique (in the tree since 16:21; for B1 and B3b)

`POST /api/jobs/<id>/work/changes` with `{"changes": [{"target": "technique", "to": {"flow": "director", "recipe":
"through_the_window"}}]}`. It stands alone in its body. `recipe` may be null for another flow. The answer is this job's
work view with one key more:

```
"technique": {"job": "<the job to open>", "flow": "...", "recipe": "..." | null, "opened": true | false,
              "marks": {"copied": 2, "left": ["The mark m3 was painted on another photo ..."], "kept": false} | null,
              "stored": <start values that wait in that job>, "missing": ["an outline"], "note": "<a sentence>" | null}
```

| Case | What happens |
|---|---|
| another flow, first press | a job of the same photos, under the same `seq`; its job.json holds `sibling_of`. A catalogued pair keeps its fixture, so its plans are found |
| another flow, a later press | the same job again, `opened` false. What you changed there stays, unless the press names another recipe |
| the job's own flow | the recipe's start values become pending changes (`by` recipe); `job` is this job, `marks` null |
| to `director`, no plan yet (two photos by path) | nothing is stored; the marks make the plan, and the bar names the recipe they decide |
| to `director`, the plan makes this kind of clip | the start values wait there. A plan fits by its container (a pane, a round light, none) and by its beats |
| to `director`, the plan makes another kind | nothing is stored, `note` says so, and the recipe's name and grade do not stand over that plan's clip |
| refused | 400 for an unknown flow or recipe or one of another flow, 409 for photos that are not two, for a recipe that needs marks first, and in a director job for a plan of another kind or one that already holds the recipe |
| `refusals(...)` | the same check with nothing stored |

Marks: a mark goes along when its photo's sha256 is the sibling's. `marks.kept` is true when you edited the marks in the
sibling: they stay as they are there.

A recipe pressed on a loop makes a plan named after the recipe (`quick_gesture`), not the next copy of the old one.

### The first cut (`POST /api/jobs/<id>/chain` `{kind: "first_cut"}`)

| Flow | Steps |
|---|---|
| loop | registration, a plan by recipe, a 480 draft |
| pair | Reveal's verdict (a refusal is an answer), the relation at 1920 px, a 480 draft by recipe |
| align | the strict match, the loose one after a refusal, the clip. With an outline drawn the surface fit comes first |
| director | a plan from the marks when the job has none, the scene check, a 480 draft |

`chain.json` gained `ways` and `refusal_ok`. `ways` lists what a stop offers: `marks`, `director`, `transition`, `outline`, `recipe`. It is empty when a run failed. A step may
hold `refusal_ok`, the note it leaves when its run is refused and the chain goes on. In Python a chooser may also return
`Pass(note)` (the step is not needed) and `Stop(reason, done, ways)`. `step` now lives in `runner/first_cut.py`;
`chain.step` still names it.

### New routes (`server/routes_start.py`) and one longer answer

| Route | Answer |
|---|---|
| `GET /api/jobs/<id>/choice` | `{now, note, chips}`. `now`: the recipe the clip was made with, `{recipe, title, flow, status, why, caution, says, here, ...}`; `says` is his grade in words. `note`: what a first cut without a recipe says of its clip. `chips`: the other recipes in the same shape |
| `GET /api/picked/<id>` | `{name, stills: [{name, url}], count, sequences}` for a pick |
| `GET /api/picked/<id>/<n>.jpg` | a small picture of still n; 404 for a format cv2 does not read (HEIC, RAW) |
| `POST /api/pick` | one key more, `ids`, one per path |

The picture routes take an id that this server's own dialog gave out since it started, kept in memory
(`server/pick.py` `PICKED`, the newest 400). A path in such a request is an unknown id, and the answer is 404. The only
route that takes a path is `POST /api/jobs`, as before; it links the photos and shows nothing.

### Files the job folder gained

`choice.json`: `made` (the recipe the last first cut chose, with its numbers), `answer` and `fit` (the one he pressed and
its reason). `marks/copied.json` in a sibling. `sibling_of` in a sibling's job.json.

## What was built

| File under `studio/src/reveal_studio/` | What |
|---|---|
| `runner/first_cut.py` (new) | the steps of each flow, the choosers that read the recipes, the reason for the bar |
| `jobs/siblings.py` (new, in nobody's list) | the check of a change of technique, the job beside this one, the copied marks |
| `server/routes_start.py`, `media/picked.py` (new) | the reason's route; the small pictures of a pick |
| `registry/hints_start.py`, `web/css/start.css` (new) | 44 sentences, among them how he graded each of the 16 recipes; the styles |
| `jobs/work.py` | `switch` applies a change of technique; a recipe's plan gets the recipe's name |
| `runner/chain.py`, `runner/choosers.py` | `ways`, `refusal_ok`, `Pass`; the first cut's own functions moved out |
| `web/js/home.js`, `rail.js`, `pair.js`, `align.js`, `index.html` | the forms, the pictures, the start of the chain; one group per scene in the rail |
| `web/js/next.js` | the start, the recipe's line, its buttons, the ways on, `newestOwn` |
| `web/js/editor.js` | "keep this one" beside the clip's name; off for a preview or a part |

- **The start screen.** The four tasks stay. A form shows the dialog's button, then the file's name and a small picture. "make a
  first cut" is the amber button; "only open it" makes the job with nothing running, so the way step by step is not lost.
- **The bar.** Under its sentence stands the recipe's title, its numbers and his grade, for example: "Flow morph. 580 matched
  points over one plane, certainty 0.56: the same spot. It was your closest clip on five pairs of photos, and you accepted
  none of them as it was." The other recipes follow as small buttons.
- **A stop** says its whole sentence over the full width, with the ways on as buttons, the first that works in amber. The
  open stage's own runs are away until "go on", because one of them is the preset that the stop is there to prevent. A run
  that failed is no question: it keeps the failed colour and "try again".
- **A before and after** gets its clip, and the bar still asks the question that the page asks today before a clip is saved.
  A fit that passed on points in one part of the picture (`wall_2`, 3.5 %) offers "draw the outline…" first. `match_4` (74 %)
  is not asked.
- **How each change is turned off:** `[revert: the commit]`. "only open it" gives the old way per job. The relation goes back by its
  two constants in `registry/pair.py`. A job without `choice.json` shows no recipe line.

### Edits outside my list

Granted by the main thread at 16:15, with the assertion or the line before and after:

| Place | Before | After |
|---|---|---|
| `tests/test_chain.py`, first cut of a loop | plan `starter`, `STARTER[2]`, "The playbook's first plan ..." | plan `two_poses`, 9, 8, 9, 8 frames, "Two poses, gentle: 2 stills, lined up on N matched points or more." The old plan, author and note are now `test_a_plan_without_a_recipe_is_the_playbooks_start` |
| the same, every flow | pair: relation, render, `done`; align: align, render | the pair moved to `test_first_cut.py`; align: align, align (skipped), render |
| what the old pair pin proved | a class B pair ended `done` | `test_two_unrelated_photos_get_no_preset_as_a_result`: it ends `failed`, with no render and both ways on |
| `tests/test_work.py:220` | 501, "not built yet" | 400, "flow_morph is a recipe of the pair flow, not of director" |
| `tests/test_work.py`, the route walk (not in my request; the same cause) | waits for the pair's chain to be `done` | waits for its end and expects `failed` |
| `tests/test_server_pair.py:101` | `--max-long 480 --seconds 1`, 30 frames | `--max-long 1920 --seconds 0.1`, 3 frames |
| `views/pair.py` | the constant for every job; bars always | the size from the report (480 in an old job); no bars for three frames |
| `registry/hints_pair.py` | five rows with 480 px; key `relation.class_at_480` | 1920 px; key `relation.class_read` |
| `server/routes.py` | | the import and one splice line |
| `web/js/director.js` | "start the clip" | "make a first cut" |

**A control dropped on purpose** (granted at 17:15): the plan key `in` has no row in the loop's plan form any more
(`web/js/plan.js` `peFields`, one line). It was the last typed path on the page. The studio sets it on every render, so a typed
value had no effect. The JSON tab keeps the key. The function inventory's next crawl will miss `plan.in` in the editor and in
the strip's plan panel.

`scene` in `job_row` was not needed: the rail groups by `seq`, which a sibling shares, so `views/job.py` is unchanged.

Not asked for beforehand, small, and needed by the granted items: `web/js/pick.js` (keeps the ids), `tests/test_pick.py` (the
answer's new key; `'/api/pick'` matched exactly; three new tests), `web/js/pair.js:34, 38` (the renamed key; no empty quality
table), `registry/hints.py` (the merge line).

### Pins of mine that moved in listed files

`tests/test_pair_flow.py`: the relation's argv, size and frame count; the old size and its bars are now a test of their own.
`tests/test_page.py`: 9 new tests; `return chainRow(...)` is `return cutRow(v,chainRow(...))`, and the runs beside a stop. `tests/test_server.py`:
the sheet `start` and my routes. `tests/test_registry.py`: the hint tables' sum.

## Shapes that differ from the design note, and why

| Point | Built | Why |
|---|---|---|
| a chip of the same flow | the same change, `technique`, sent to the server | one path for the page and for B1's proposals; the server knows the present values |
| class B | the chain ends `failed` with `ways` | F1's rule for a chooser's stop; the bar does not show it in the failed colour |
| the recipe of the bar | `choice.json`, not `chain.json` | the director's rounds replace the chain, and the clip keeps its reason |
| a second press | opens the sibling of the first one | two presses would leave two equal jobs in his rail |
| the relation's strip | the same run gives it, with three tiles | no second run at 480 px is needed for a panel |
| his grade | 16 sentences with counts from the two recipe reports | the recipe table holds no count |

## Tests, with their mutations

`tests/test_first_cut.py` holds 28 test functions, `test_page.py` gained 9, `test_pick.py` 3, `test_pair_flow.py` 1 and
`test_chain.py` 1. I applied 56 mutations one at a time to a copy without links, and each turns a test red now. Three stayed
green at first and showed a missing case: a catalogued pair's sibling under another name, and the two halves of the rule that
says which recipe a plan makes. The list is `scratchpad/b2b/mutate.py`; each test's docstring names its own.

## Measurements

The relation, two runs per cell, seconds of wall time (load 5 to 8):

| Pair | 480 px, 1 s (before) | 1920 px, 0.1 s (now) | 1920 px, 2 frames | 1920 px, 1 s |
|---|---|---|---|---|
| mismatch_3 | 1.83, 2.18: B, 0 points | 1.76, 1.78: B, 6 points | 1.45, 1.54 | 6.08, 6.15 |
| match_4 | 2.00, 1.94: A, 151 | 1.83, 1.83: A, 295, certainty 0.652 | 1.56, 1.68 | 7.16, 7.07 |
| mismatch_7 | 1.75, 1.73: **B**, 10 | 1.83, 1.85: **A**, 70, certainty 0.053 | 1.60, 1.57 | 7.79, 7.98 |
| fabra_23 | 2.78, 2.80: **B**, 17 | 2.94, 2.93: **A**, 658, certainty 0.357 | 2.68, 2.98 | 8.65, 8.10 |

- Class, points, certainty and move are the same in the three 1920 px columns. Two frames would save up to 0.3 s and lose the
  middle frame that the import's tile shows, so I took three.
- A three-frame clip reads a largest step of 0.09 to 0.18 against the bar of 0.12: past it on two of the four pairs, for a
  reason that is not the pair's. The panel therefore shows no quality table for it.

## What I drove and observed

A server on port 8441 with the played dialog (`REVEAL_STUDIO_DIALOG`, `tests/fakes/dialog.py`), and mouse presses in a headless
Chrome. **The system's real dialog was not opened.** A fixture in a list was chosen by script with the field's own event.

| Drive | Observed |
|---|---|
| the two angel stills as a transition, which no recipe row cites | 10.3 s from the press to the draft, nothing typed; the bar's line is quoted above |
| `mismatch_3` from the list | stopped after 15.9 s; the chain file is quoted below; 0 clips; "mark what becomes what…" opened the marking mode |
| a new pair of `mismatch_3`, its button "One light becomes the other" | the job `director_mismatch_3_20261227-171130`, a 480 draft of `mismatch_3_r12` under the plan's own name, and the sentence "This pair has a plan already, and it makes another kind of clip. ..." |
| then "Through a window into the second photo" | the same job; three values wait: `cont_feather` 1 to 14, `front_margin` 0.05 to 0.3, `parallax_push` 2.5 to 1.5. I did not render that draft |
| the same from two picked photos | a directed job by path, stopped for marks; its line holds the reason: "6 matched points, and 30 over one plane are needed; ..." |
| the angel stills as a loop | 8.2 s; "Two poses, gentle 2 stills, lined up on 467 matched points or more. You accepted this on five sets of photos." |
| "A quick gesture", then the amber button | one change waited; the draft has holds of 14 and legs of 3 frames |
| "One view in another season or light" | the bar offered "line them up again and render"; the registration ran with depth maps, then the draft `other_season` |
| `match_4`, two picked photos, before and after | 13.7 s; strict match, 481 points, a wipe of 4.6 s, 4:5 |
| `wall_1` from the list | 36.3 s; strict match on 26 points, below its bar; the clip is made and the bar offers the loose match and the surface fit |
| `wall_2` from the list | strict match passed on 86 points over 3.5 % of the picture; the bar asks for the outline, and its button opened the drawing |
| `mismatch_3`, before and after | strict and loose refused; "make a transition of them" opened the pair, which stopped as class B |
| `fabra_23`, HEIC, "only open it", then "make a first cut" | nothing ran before the press; then a flow morph on 658 points. At 480 px this pair read as unrelated |
| "keep this one" on a draft | "Kept: ... It is saved in picks/..."; `acceptable` true, the three boxes null |
| "used before", a cancel, an older run folder | the two photos came back; the pick stayed; the folder's ten photo sets were listed |
| a server without a dialog program | the fields turned into typed ones, the photo set too |
| the crawl of all five forms | no field for a path; the only text fields are three names |

The chain file of `mismatch_3`, shortened:

```
"state": "failed", "cursor": 2, "ways": ["marks", "director"],
"stopped": "The two photos share no geometry: 6 matched points, and 30 over one plane are needed. Mark what becomes what,
            or let the director plan the clip.",
verdict  done     "Reveal found too little in common to line the two photos up. That is an answer, not a fault."
relation done     "The relation with the settings it starts from."
render   skipped  record null
```

The chain file of the angel pair: `done`, `stopped` null; verdict, relation and render `done`; the render's note "Flow morph: 580
matched points over one plane, certainty 0.56: the same spot."

**Layout.** At 1440x900 and 1280x800 nothing scrolls in the five jobs I measured, and the timeline ends 8 px above the window's
edge. The recipe's line costs the picture height: the bar is 91 px in place of about 47 on the pair at 1440x900, and the
picture 384x509. A stop's bar is 141 px.

**The a2 anchor.** The A1 drive passed alone at 16:52 (235.5 s): c302623f293eacd069218fd7518e0967 for a2 and
2955c25c2611565b3ee57d2d081f8669 for the 480 draft.

**Found by the drive and fixed:**

- The clip of a first cut did not open when it was made.
- A press on "used before" threw an error, and a message followed into the next job.
- A sibling said that nobody had read the relation.
- A recipe's plan was saved as `two_poses_v2`.
- The stop offered a preset's draft.
- A catalogued plan was rendered without the recipe's values under "You accepted this twice", and any other recipe's name
  would have stood over it too. The last review found this one.
- A run that failed read as a calm question, and "the strict match holds" stood over a fit below its bar.

**The detector** found nothing on the start screen at 2560x1440, 1440x900 and 1280x800; a control page gave it five faults. I
also gave it nine saved copies of the page: the filled form, the recipe's line and the stop, at the three sizes. Eight of them
showed 13 findings each and one showed none. All name the strip's tiles and the timeline's lanes, none a part of mine. That
they come from the saving, which keeps hidden parts, is UNVERIFIED: a live scan of the editor was not run.

## The acceptance drives: lines that moved

The six drives press no form: they post to `/api/jobs` over HTTP (a search for playwright, chrome and every form id in
`tests/acceptance` finds nothing). So the new forms moved no line. The relation's size moved
`studio/tests/acceptance/test_b_pair_flow.py`, its header and the block at lines 48 to 170:

| Value | Old | New |
|---|---|---|
| argv | `--max-long 480 --seconds 1` | `--max-long 1920 --seconds 0.1` |
| the relation's mp4, md5 | 25c0f77ce05ce8ed53580bb36da24acb | 57532b1f0d28d7b80373b0d3e6e9c450 |
| its strip, md5 | 8bd77a4dbbd9763ccd1fd95ca9cdddef | dcf3b071e42bb705831ddc335c091287 |
| points, move, canvas, frames | 0, 24.71 px, 480x360, 30 | 6, 121.92 px, 1920x1440, 3 |
| the 480 draft | equal to the relation's | its own old md5s, pinned as `DRAFT_MP4` and `DRAFT_STRIP`; it reads 0 points where the relation reads 6 |

The new md5s are equal in three runs: two from the shell and one through the studio. The old two reproduced today as well. I did
not run this drive with its new pins; the main thread does.

## Gates

| Run, on the tree that every builder shares | Result |
|---|---|
| `make -C studio qa`, 17:31 to 17:38 | green, exit 0: 1,528 unit tests, 77 left out; lint, mypy on 108 files, vulture, deptry, pip-audit, 3 import contracts, radon, prose |
| `make -C studio test`, 17:23 to 17:31 | green, exit 0: 1,597 passed, 1 skipped (`tests/test_fits.py:113`, the preps that were deleted) |
| `make -C studio qa`, 17:16 to 17:23 | red: 2 of 1,527 tests, both in builder B1's `tests/test_proposals.py`. B1 saved that file and `conftest.py` at 17:19, during the run. The file passed alone at 17:31 (29 tests) and in the green run |
| the A1 acceptance drive, 16:48 to 16:52 | passed; my last changes to `jobs/work.py` and `runner/first_cut.py` came after it |

My own files did not change after 17:16.

## NOT done

- **"Line this still up with Reveal"** is not built. It needs a stage that writes the aligned still into the job and a
  registration that reads it, and a new loop stage moves the loop's snapshot, which is never regenerated. For two stills the
  stop offers "make a transition of them"; for more it offers nothing yet.
- **"let the director plan it" was not pressed.** It calls builder B1's `lookPlan()`, which starts a paid Claude run and sends
  the two photos to Anthropic. Its hint says so. The path is UNVERIFIED.
- The real file dialog with these forms, and a person's click in it: UNVERIFIED.
- A loop takes a folder, not a choice of single photos.
- A HEIC or RAW pick shows its name and no picture.
- `match_3` still gets a flow morph he did not pick, and his `lights` photos still get no recipe, as builder B2a reported.
- The surface fit was driven with the fakes only: on `wall_2` I opened the drawing and drew no outline.
- The two sentences for a fit below its bar were changed after the drive of `wall_1`; the tests hold them, no drive does.
- **Text that my change made untrue**, in files of others: `runner/argv_pair.py:3` (480 px, one second); `registry/hints_shell.py:16`
  ("it opens on its first step"); `registry/hints_align.py:43` and `hints_pair.py:20` ("paths"); `registry/align.py:143` ("give two
  paths"); `GUIDE.md:31`. Six hint rows have no control any more: `control.pair_photo_a`, `pair_photo_b`, `pair_create`,
  `align_before`, `align_after`, `align_create`.

Handed to builder BW, not fixed:
- A page error when jobs are switched fast, 28 in 80 switches. `openJob` clears the step before the new job is there.
- The list of changes in the right panel prints a whole plan as JSON.

No reader without the session's context read this report.

## Not resolvable from the design note's text alone

- What "a press on a chip" does after it: the note says a change is stored. I start the first cut in a new sibling, and only
  store the values in the same flow.
- Whether a before and after below its strict bar gets a clip. It does, and the bar then asks him to look.
- Whether a recipe that needs marks may render without them. It may not: the chain stops and asks.

## Processes started and stopped

| Process | State |
|---|---|
| my studio server on port 8441: pids 35355, 36166, 37005, 38516, 43432, 58220, 59716, 62846, 23601, 28342, 32868, one after another | stopped at 17:16; the port is free |
| a second one without a dialog, port 8442: pids 60988, 62057 | stopped |
| my headless Chrome, pid 35357, port 9441 | stopped at 17:16; the port is free |
| the A1 acceptance drive, 16:48 to 16:52 | ended by itself; its job is `loop_angel_20261227-164850` |

My jobs, all under `benchmarks/runs/2026-12-27/studio/`: `pair_pxl_20261104_103732636_portrait_2_pxl_20_20261227-163454`,
`pair_mismatch_3_20261227-163545`, `loop_angel_portrait_20261227-163705` and `-163818`,
`align_match_4_s_match_4_f_20261227-163837`, `align_mismatch_3_s_mismatch_3_f_20261227-163852`,
`pair_mismatch_3_s_mismatch_3_f_20261227-163916`, `pair_fabra_23_s_fabra_23_f_20261227-165135`,
`director_wall_2_f_fabra_34_f_20261227-165248`, `director_mismatch_3_s_mismatch_3_f_20261227-165252`,
`director_mismatch_3_20261227-163640` (made before the rule on plans: its bar names a recipe its clip does not have),
`pair_mismatch_3_20261227-171110`, `director_mismatch_3_20261227-171130`, `align_wall_1_20261227-171202`,
`align_wall_2_20261227-171323`. I removed `benchmarks/runs/studio_pick.json`, which my drives had made. The pictures and the server's log are in
`agents/e_b2b_first_cut/` there; the scripts are in `/private/tmp/claude-501/s/737861590267/scratchpad/b2b/`.
