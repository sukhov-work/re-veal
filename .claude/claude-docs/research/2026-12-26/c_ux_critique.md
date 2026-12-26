<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_ux_critique.md (gitignored). Its author is the UX research subagent. Its brief is briefs/w1c_ux.md. The evidence stays beside the original: c_ux_drive/ (scripts, raw data) and ux_shots/. For the record: it scores the page of commit b9ba734, before the restructure. This is a research artifact, so its claims carry their author's own confidence and gaps. -->

Score 22/40 (phase B 26, A2 28, A1 26). Detector: 0 findings in 7 URL scans and 48 screen scans; its positive control fired. DEGRADED: single-context (one subagent ran the design review and the detector; the scores were saved before the first scan).

<!-- reader: the main thread of the 2026-12-26 session, then the builder of the page's new structure, both cold. shape: report. date: 2026-12-26. Written by the UX research subagent. Source: two servers of my own (reveal-studio 0.2.0 on 127.0.0.1:8431 and 8432) over file clones of the repo's jobs, my own headless Chrome 159 on DevTools port 9431, and the page's source. Screenshots: ux_shots/. Scripts and raw data: c_ux_drive/. The controls' ids (R1, I3, …) are those of c_function_inventory.md. -->

# The studio's page: critique and a new structure

## Findings: UX

**Verdict.** The parts work and the order is missing. Every control I pressed answers, every control has its hint, and the detector is clean. But the page shows ten equal tiles and never says which one is next, and it hides the button that starts a new job. I recommend structure 2 below: a start screen, the same strip in three groups, and one bar that names the next step.

- **Starting is off screen.** With the 68 jobs on disk, the "new … job" buttons sit at y 7127 in a 1440 px window.
- **The action is off screen too.** On a pair's render the run button sits at y 1644 on the 27-inch display, below 14 knobs.
- **The only session that no test made failed on this.** It ran 6 min 15 s on 2026-11-08 and ended with another scene's plan rendered on the new photos. That it was the owner is `[INFERRED]`.
- **The new structure is measured.** An in-page prototype puts the next step at y 149 and makes the loop's frame 1.2 times as tall at 2560×1440 and 1.4 times at 1440×900.

Asked of the main thread: take structure 2 and its build order, or name the part to drop. One question needs the owner; it is in the last section.

## Names used below

| Name | Meaning |
|---|---|
| rail, strip, panel, inspector | The left column, the row of stage tiles, the area under it, the right column. |
| side column | The column beside the frame on a render. |
| knob, hint | One input of a stage's script; the popover that explains a control. |
| primary | The amber button. `DESIGN.md` allows one per panel. |
| structure 2 | The recommendation; "The three structures" defines all three. |
| the cold reader | A second subagent that saw nine screenshots and no source. The project's instructions were in its context, so it was not fully cold. |
| P1, P2, P3 | impeccable's severities: major, minor, polish. |
| A1, A2, phase B | The studio's three builds of 2026-11-04 to 06, each with its own critique. |
| R1, I3, D17 and the like | Rows of `c_function_inventory.md`: a letter for the region, then a number. |

## Key facts

| Fact | Evidence |
|---|---|
| The rail is 7,655 px tall with 68 jobs. The open job's own row is at y 7034, the new-job buttons at y 7127, "Running" and "Requests" below them. | `c_ux_drive/shot_boot.mjs`; `ux_shots/boot_populated_2560.png` |
| The 68 jobs are 6 scenes. "angel angel-portrait" is the name of 35 rows. | the same run |
| A new job opens on `render`, the sixth stage. The loop's amber button there is refused: "registration first: no prep.json". | `strip.js:6`; the API's 409 |
| The shortest correct path to a first loop draft of two photos takes 13 clicks and 8 typed fields. | `c_ux_drive/walk_min.mjs`, real clicks |
| The strip takes 263 px at 2560 and 293 px at 1440. The panel starts at 22 % and 39 % of the window's height. `DESIGN.md` says 168 px. | `c_ux_drive/shots.json` |
| 11 of 25 stage screens leave the 320 px inspector empty. | `c_ux_drive/home.mjs` |
| The registry holds the choices of four knobs (`preset`, `canvas`, `force_class`, `camera`); the page draws them as text fields. | `registry/pair.py`; `inspector.js:14` never reads `choices` |
| All 48 key presses did what the page or the guide says. | `c_ux_drive/keys.json` |

## The one session that no test made

The job `loop_lights_20261108-020034` was made 78 s after the server on port 8380 started. The test drives use other ports and other photos, and no document or memory of the repo names this job. That it was the owner is `[INFERRED]`. His saved plan says "owner", but every saved plan does (backlog T116).

| Time | What was done | What the page showed | What it could have said |
|---|---|---|---|
| 02:00:34 | A loop from `~/Downloads/lights`: one street, dark and lit. | The render stage. | "Line up the 2 stills." |
| 02:01:14 | The registration at its defaults. | A green "done". The log said "ECC rejected … IDENTITY used": the second photo was not lined up. | "Still 1 was not lined up." |
| 02:02:14 | The same with two more boxes ticked. | The same result, the same green "done". | The same sentence, and what to try. |
| 02:02:34, 02:03:06 | The probe, then the readers. | Two tables of numbers. | — |
| 02:04:41 | Loaded another scene's plan (`group1`), added a parallax and a glow, left their fields empty, saved. | "saved". The form said "required · the render fails without it" beside the empty field. | The save should have stopped on that field. |
| 02:04:51 | A full render. | 19.2 s later: "KeyError: 'amp'". The amber button then offered to rerun it with the same knobs. | "The parallax needs an amp", with a way to the field. |
| 02:05:54 | A full render of `angel_a1`, the plan of another scene, a portrait of two people. | A finished clip whose text reads "Two friends with Halloween cookies" under a night street. | "This plan was written for angel." |

The session holds no draft, no page and no grade, and no later job exists. The two loops since then, the fir and the snowman, ran from the command line.

`ux_shots/lights_registration_2560.png`, `lights_failed_render_2560.png` (the failed state put back on a clone) and `boot_populated_2560.png` show the three moments. The cold reader found the first and the last alone: "the step ran but did not align photo 2 … No warning says so".

## Scores

The rubric is impeccable's guide as phase B's critique used it; the criteria lines did not change. Phase B's 26 came before its fix round, which closed 49 of 50 items. The page is not worse since then. I walked it from a cold start and from the full rail, which the earlier critiques did not: they opened their jobs by script.

| # | Heuristic | B | Now | Why |
|---|---|---:|---:|---|
| 1 | Visibility of system status | 3 | 2 | A failed line-up reads "done". At 68 jobs neither the open job, the running tasks nor the requests are on screen. Nothing names the next step. |
| 2 | Match with the real world | 2 | 2 | "pair", "best", "acceptable" are his. "identity", "frozen:", "dexp", "prep canvas" are the scripts'. The page calls its only user "him". |
| 3 | User control and freedom | 3 | 3 | Undo, cancel, reset, questions before a clear or a graph rerun. No way back to a start, no way to remove a mark or a job. |
| 4 | Consistency and standards | 2 | 2 | The run button is in the inspector, in the panel, or in both. A draft is a number in two flows and a button in the third. |
| 5 | Error prevention | 2 | 1 | A plan with a missing required field saves and renders. Another scene's plan renders without a word. A loop renders in full by default. |
| 6 | Recognition over recall | 3 | 2 | 35 equal rows, 54 plans of other scenes in one list, boxes typed as pixel strings. |
| 7 | Flexibility and efficiency | 3 | 3 | 31 keyboard rows, all working. 72 Tab stops of rail before the work; 13 clicks to a draft. |
| 8 | Minimalist design | 2 | 2 | The frame leads at 2560. A render screen shows 49 to 70 "?" marks and up to 398 words of knob text. |
| 9 | Recovery from errors | 3 | 2 | Refused forms name the fix. A failed render shows Python's words and offers the same run again. |
| 10 | Help and documentation | 3 | 3 | Hints explain keys, not tasks. Only the render lists its shortcuts, four of them. |
| | **Total** | **26** | **22** | "20 to 27, Acceptable: significant improvements needed" |

Row 5 is the score I would argue about. The review gate, the name checks and the ruled-value chips are real safeguards; at 2 the total is 23.

Cognitive load fails 5 of 8 items: single focus, chunking, visual hierarchy, minimal choices, working memory. Phase B failed 4.

**Technical audit: 14 of 20** (phase B 13).

| Part | Score | Why |
|---|---:|---|
| Accessibility | 3 | Contrast and focus rings hold. No live region exists, so a message or a progress number is never announced. |
| Performance | 3 | The open job's poll takes 0.02 s and the job list 0.08 s for 68 jobs; 18 requests in 30 s of idle. |
| Theming | 3 | Tokens throughout; plot colours are constants in the script. |
| Responsive | 2 | At 1440 the amber button is outside the window on 9 of the 20 screens that have one. |
| Integrity | 3 | A product of its own; the frame axis and the violet mark could belong to nothing else. |

## The detector

`impeccable detect --no-advisory` at 2560×1440, 1440×900 and 1280×800, from 13:15 to 13:19.

| Scan | Screens | Findings |
|---|---|---:|
| URL, text and JSON, the three viewports | the newest job, `loop_lights_20261108-020034` | 0, exit 0 |
| URL, first run | the start screen with no job | 0, exit 0 |
| By DevTools, 16 screens at three viewports | eight loop screens, three pair, five director; the list is in `c_ux_drive/detector_cdp.json` | 0 of 48 |
| Positive control | a grey 1,800 px paragraph put into the page | `low-contrast` and `line-length`, exit 2 |

The detector reads colours, sizes and copy. The frictions below are outside what it reads.

## The walks

Clicks and typed fields were counted on real mouse events at 2560×1440. A stage run was held in the page, so no script started. Rows marked "read" come from the source and the populated screens.

### Make a loop from a folder

| Step | Clicks | Fields | Is the next action obvious? |
|---|---:|---:|---|
| New job: button, folder path, create | 2 | 1 | With no job, yes. With 68, no: the button is 5 screens down. The path is typed; nothing lists recent folders. |
| Find the first stage and run it | 2 | 0 | No. The page opens on `render` with an amber button that is refused (`walk_loop_1_after_create_2560.png`). |
| Write a plan | 7 | 6 | No. The empty plan's first transition goes from k0 to k0 with 0 frames (`walk_loop_5_plan_transition_2560.png`). |
| Render a draft | 2 | 1 | Partly. The default is the full render; a draft is a number typed into `draft`. |
| **To the first draft** | **13** | **8** | |
| Full render, page with the override, grade (read) | 6 | 2 | No. The full render needs `draft` set back to 0. |
| **To a grade** | **19** | **10** | plus the skeptic's answer when he wants one |

### Make a transition from two photos

| Step | Clicks | Fields | Is the next action obvious? |
|---|---:|---:|---|
| New job: button, two paths, create | 2 | 2 | As above. The hint of the pressed button covers the form's first field (`cold_form_pair_2560.png`). |
| Draft | 1 | 1 | No. The run button is at y 1644 at 2560, y 1942 at 1280. The cold reader looked for it and found none. |
| **To the first draft** | **3** | **3** | The relation is skipped without a word. |
| Full render, page with the override, grade (read) | 7 | 2 | The grade form shows no clip. |
| **To a grade** | **10** | **5** | |

### Run a director plan on a fixture pair

| Step | Clicks | Fields | Is the next action obvious? |
|---|---:|---:|---|
| New job: button, pair, create | 2 | 1 pick | Yes; the form lists plans, layers and mattes. |
| Draft | 1 | 0 | Yes. The page opens on a valid amber "render a 480 draft". |
| **To the first draft** | **3** | **1** | The best of the three. What the plan does is folded away on another stage. |
| Full render, page with the override, grade (read) | 6 | 1 | The plan stage has no amber button and 141 controls. |
| **To a grade** | **9** | **2** | |

The director's render is the pattern to copy: it opens on a runnable step, with a draft button and a full button side by side.

## The frictions, ranked

### P1

| # | Friction | Evidence | Fix |
|---|---|---|---|
| 1 | **Nothing says what is next.** Ten equal tiles, a `none` chip on most, an amber button that belongs to the open tile and not to the job. `STUDIO.md` section 3 asks for "the next sensible action is the one primary button". | the walks; the cold reader's "low" on four of nine screens | the next bar |
| 2 | **Starting a job is out of reach.** The buttons sit under 68 rows, oldest first. | `boot_populated_2560.png`; `strip.js`, `rail.js:4` | the start screen; the rail's new order |
| 3 | **The run button hides below its knobs.** Off screen at every size for a pair's render and for a rerun of the registration or of the loop's render. The registration has 9 knobs and 355 words above it. | `walk_pair_3_render_2560.png`, `walk_loop_2_registration_1440.png` | the next bar; settings folded |
| 4 | **The loop has no first plan.** The list offers an empty plan or 54 plans of other scenes. `STUDIO.md` section 5 names a "suggest" step from the playbook's recipes; the package has none. | `lights_plan_2560.png`; `grep -ri suggest studio/src` finds nothing | a starter plan |
| 5 | **A result that failed reads as done, and a plan that cannot render can be saved.** Three cases in one session: the still left as it was, the missing `amp`, the other scene's plan. | the session table | three page-side checks |

### P2

| # | Friction | Evidence | Fix |
|---|---|---|---|
| 6 | Four closed lists are free text (`preset`, `canvas`, `force_class`, `camera`). A knob with a range has no slider, which `DESIGN.md` asks for. | `inspector.js:14` | draw `choices` as a select, a range as a slider beside the number |
| 7 | "Draft" is a number: 0 means full. The panel says 960, the guide 480. | `panels.js` `panelRender`; `GUIDE.md` step 5 | two buttons, as the director has |
| 8 | The strip repeats an empty tile's name twice and spends 96 px on it. Optional stages take a second row. | `walk_loop_1_after_create_2560.png` | the grouped strip |
| 9 | Boxes are typed as `x0,y0,x1,y1;…` in three places, though the picture is on screen. | the knobs `lock_window`, `windows`; field X8 | one drawing tool in the viewer |
| 10 | The grade form shows no clip, and the page before it shows the clip and no form. | `director_grades_2560.png` | the Judge group on one panel |
| 11 | The relation and the verdict carry two run buttons each. | `walk_pair_2_relation_2560.png` | one, in the next bar |
| 12 | The page speaks of its reader as "he": "his words, verbatim", "on his word", "mark ungraded by his word" (17 lines of page source). | `panels.js`, `pair.js`, `director.js` | "your words", "leave it ungraded" |
| 13 | A pressed button's hint opens 0.6 s later over the form it opened. | `cold_form_pair_2560.png`; `core.js:62` | clear the hover timer on `pointerdown` |
| 14 | The rail is 72 Tab stops. | the Tab walk | one stop, arrows inside, as the plan's bars |
| 15 | The director cannot mark a round ungraded; the loop's page has no footer field. | the inventory, "What is missing today" | add both |
| 16 | An unsaved loop plan is dropped without a word when another job's plan panel opens. | `plan.js` `panelPlan` | keep the editor's state per job, as the director does |

### P3

| # | Friction | Fix |
|---|---|---|
| 17 | "range none stated" on 27 of the 32 knob rows. | show a range only when there is one |
| 18 | A long pair name runs past the rail's edge (`walk_pair_3_render_2560.png`). | wrap the id anywhere |
| 19 | "Every full render in name order (1), no flag." | "All full renders." |
| 20 | No screen lists the shortcuts. | a "keys" button in the rail's foot, over the 31 rows |
| 21 | For 12 hint rows no reference was found in the page. | draw them where their value shows, or note why not |

## What a first look cannot parse

The cold reader's words, with a plain form for each. The key or the file name stays in the hint and in the record.

| On the page | Where | Say |
|---|---|---|
| `k1 identity` | registration | "still 1 not lined up" |
| `frozen:angel_a2` | every plan list | "angel_a2, from the plan library" |
| `none` (chip) | tiles | "not yet" |
| `stale after registration` | tiles | "out of date: the stills were lined up again" |
| `Lab>14 73.8%` | readers | "74 % of the picture changed" |
| `rife dexp 0.034 / 0.184` | probe | "ghosting up to 18 % (RIFE)" |
| skeptic | the strip | keep the name; say once "a second look by Claude" |
| `no skeptic verdict for this candidate` | page | "no second look yet" |
| override the gate (on his word) | page | "build it without a second look; the page will say so" |
| relation, class A, class B | pair | "class A: one scene, it morphs"; "class B: two scenes, it pans" |
| `c1 · rank 1` | director | "c1, the planner's first choice" |
| the set dict, `--set` | director | "changes to the plan" |
| `motion_median_px`, `b_inside_first` | director measures | words, with the key in the hint (a question to him, open since phase B) |

Reveal's own page is the tone to match. It says "Line them up", "Same scene, re-shot", "Match the light", "That pair didn't line up".

## First run and empty states

| State | Today | Wanted |
|---|---|---|
| No job at all | "no job open", an empty 1,952 px work area, an empty inspector, two buttons of a strip that does not exist. The sentence names a folder of stills only (`cold_firstrun_2560.png`). | the start screen |
| A new job | the render stage | the first stage that has something to do, with its amber button |
| Plan, nothing loaded | "Load a plan to edit it as bars and forms" | "Make a first plan for these 2 stills" and, second, "start from another plan" |
| Skeptic, page, grades before a render | a disabled amber button, or "No round yet: build the page first" | the next bar names the render |
| A failed run | the exception, a log, the same run again | the cause in words, a way to the field, then "try again" |
| Models | six rows with chips on every screen | one line, "6 of 6 ready", that opens |

## Keep

1. The frame axis: the scrubber, the step plot and the marks on one x.
2. The comparator: five modes and three zooms, the same on eight stages.
3. The command under every record, equal to what ran.
4. The violet mark, from tile to scrubber.
5. The director's render panel, for the reason above.

# The proposal

## The three structures

All three keep the light table, the hints, the routes and the JSON. All three add the start screen and the three checks of friction 5.

| | 1: the shell as it is, in a better order | 2: three steps over the same strip (recommended) | 3: the picture first |
|---|---|---|---|
| Idea | The rail is reordered. The run button moves to the panel's head. Knobs fold. | Structure 1, and the strip becomes three groups, Prepare, Make, Judge, in one 44 px row. A bar under it names the next step. | Jobs live on the start screen only. The stages become a list in the rail. The strip is gone and the viewer is always there. |
| Frame height, loop at 2560 / 1440 | 46 % / 23 % of the source, as today | 55 % / 34 %, measured on the prototype | about 62 % / 37 %, computed; at 1440 the width limits it |
| Clicks to a first loop draft | 7 (computed) | 5 (computed) | 5 (computed) |
| Holds a fourth flow | yes, as a fourth set of tiles | yes, as a fourth row of data | yes, with a new layout per stage that has no picture |
| `DESIGN.md` | one row amended (Navigation) | three rows amended | the signature strip is dropped, so it needs his word |
| Risk | the ten equal tiles stay | the strip's thumbnails shrink to 34 px | plan and grade screens have no picture to put first; the largest rewrite |
| Size `[INFERRED]` | about 250 lines | about 450 lines | about 900 lines |

**Recommendation: structure 2.** It answers friction 1, which structure 1 only softens, and it keeps the strip that `DESIGN.md` calls the signature. Structure 3 gains about 7 more points of frame height at 2560 and drops the signature of the design he approved ("design as written").

The strongest case against it: an expert who knows the stages does not need a bar that tells him the next one. The grouped strip and the bar together still give back 133 px at 2560 and 152 px at 1440, and every tile opens with one click. The one session on disk also shows that knowing the stages did not help.

## What the prototype measured

`c_ux_drive/proto_inject.js` draws the grouped strip and the bar inside my own browser tab; `proto.mjs` measures. Shots: `proto_loop_render_2560.png`, `proto_loop_render_1440.png`, `proto_loop_render_1280.png`, `proto_home_2560.png`. Every stage as it is today is in `ux_shots/<flow>_<stage>_<width>.png` at the three widths, for example `loop_render_1280.png`.

| Screen | Panel top (px) | Frame, share of the source's height | First amber button (y, px) |
|---|---|---|---|
| loop render, 2560×1440 | 321 → 188 | 46.2 % → 55.4 % | 1864, off screen → 149 |
| loop render, 1440×900 | 351 → 199 | 23.4 % → 33.8 % | 1864, off screen → 155 |
| loop render, 1280×800 | 351 → 199 | 17.8 % → 28.1 % | 2225, off screen → 155 |
| pair render, 2560×1440 | 321 → 188 | 56.7 % → 68.1 % | 3181, off screen → 149 |
| director render, 2560×1440 | 321 → 188 | 59.0 % → 70.3 % | 1127 → 149 |
| pair and director render, 1440×900 | 335 → 199, 188 | 26.6 % → 26.6 % | 3181 and 1141, off screen → 155, 149 |

A landscape frame at 1440 does not grow: the width limits it, and the inspector takes 320 px of that width.

## The structure, region by region

### Start screen (new; `web/js/home.js`)

- Shown when no job is open, when the wordmark is pressed, and on a fresh visit. A reload in the same tab returns to the open job: keep its id in `sessionStorage`, and keep `localStorage` for the highlighted row.
- One row of four tiles in the strip's own style, each with a frame of the last clip of its kind: "Line up a before and an after", "Make a loop", "Turn one photo into another", "Direct a planned clip". Under each, what it takes ("2 to 10 photos of one scene, from a folder").
- A tile opens its form under the row, across the work area. The forms are today's (R6 to R21) with their ids and hints. "adopt a run folder…" becomes the ghost button "open an older run folder…" in the loop's form.
- Recent folders come from the paths typed before, kept in `localStorage`. A folder's picture count needs a server route, so it is left out.
- Below, "Pick up where you left off": one row per scene and flow, newest first, with a thumbnail, the date, where it stands, and "35 earlier jobs" as a button that opens the group. The 68 jobs become 6 rows. `GET /api/jobs` holds every field.

### Rail

- The order: "new…" (opens the start screen), Running, Waiting for Claude, Jobs, then the foot with "6 of 6 models ready" and "keys".
- Running and Waiting shrink to nothing when empty, and stay above the jobs when not.
- Jobs are grouped as on the start screen, newest first, with a filter field. The open job's row is scrolled into view.
- One Tab stop for the list; the arrows move, Enter opens. `plan.js:273-283` has the pattern.

### Strip

- One row, three labelled groups, tiles 44 px high: a 34 px thumbnail, the name, the state in a word. The full detail and the wall time go to the tile's title and the panel's head.
- An optional stage is a small button inside its parent's tile ("probe · done"), with its own hint, Tab place and selection.
- The groups are data per flow, so the views' JSON stays:

```
FLOW_UI.loop.groups     = [['Prepare',['import','registration']],['Make',['plan','render']],['Judge',['skeptic','page','grades']]]
FLOW_UI.pair.groups     = [['Prepare',['import','relation']],['Make',['render']],['Judge',['skeptic','page','grades']]]
FLOW_UI.director.groups = [['Prepare',['import','resolve']],['Make',['plan','render']],['Judge',['skeptic','page','grades']]]
FLOW_UI.align.groups    = [['Prepare',['import','align']],['Compare',['review']],['Save',['render']]]
```

- A stage that `parent` names rides its parent. A text test checks that every other stage of a flow is in exactly one group.
- The strip and graph switch stays in the job's head.

### The next bar (new; one function per flow)

One line under the strip, on every stage: what is next, why, one amber button, at most two others. It replaces the panel's own amber buttons, so each screen has one.

```
FLOW_UI[flow].next = view => ({stage, say, why, act: {label, hint, run}, also: [{label, hint, run}]})
```

It reads the job view the page already has. The first row that matches wins. For the loop:

| When | It says | Amber | Beside it |
|---|---|---|---|
| a stage runs | "Rendering, 12 of 50, 38 s." | — | cancel |
| the last run failed | the cause in words | open the field or the setting | try again |
| no registration | "Line up the 2 stills." | line them up | settings |
| a still has the method `identity` | "Still 1 was not lined up; it is used as it is." | compare them (wipe) | change the settings · go on |
| the editor holds unsaved changes | "3 changes are not saved." | save as a new plan | undo |
| no plan in the job | "Make a first plan for these 2 stills." | make a first plan | start from another plan |
| no render of the newest plan | "Look at a quick draft." | render a draft | render full |
| drafts only | "The draft is ready." | render full | edit the plan |
| a full render without a verdict | "Ask for a second look." | ask the skeptic | build the page without it |
| a request is open | "Waiting for Claude, 12 min." | — | build the page without it |
| verdicts in, no page or an old one | "Build the review page." | build the page | render another |
| a round without a grade | "Grade round 1." | save your grade | mark it ungraded |
| the last round graded | "Round 1 is graded." | start round 2 | open the page |

- The pair: "Read how the two photos relate" is amber first, with "render a draft" beside it. The plan rows drop out.
- The director: "render a draft" comes first, as today; "check the scene" (the resolve) sits beside it.
- Align: "Line them up", then for a refusal "They share too little detail. Try the loose match?", then "Compare them", then "Save the clip" and "Save the photos".
- A stage opened out of order keeps the bar. Its own run button is then the bar's second button, so a rerun is always one press away.
- A new job opens on the stage that `next` names, in place of `strip.js:6`'s fixed `render`.
- "Save as a new plan" (L23) stays beside its name field as a plain button; the bar holds the amber one.
- The bar carries `role="status"`, which is the missing live region.

### Panel

- The head's empty `#acts` slot (`panels.js:8`) goes; the bar took its work.
- The stage's sentence folds after the first run: it opens from the "?" beside the name, which holds the same text.
- **Plan, loop:** the list has three groups: this job's plans, a starter, the library of other scenes with each scene's name. A starter for two stills takes the playbook's first recipe: holds of 12, RIFE with 8 frames each way, a sine ease (`loops.md` section 4 gives 8 to 14 and 6 to 10). The recipe for three to six stills is a `through` chain. The amber button saves it as a plan of the job, with "starter" in its words, and opens it in the editor.
- **Plan, director:** the planner's idea opens first in one line. The 112 keys sit under "change anything", closed; the knobs the planner named stay open.
- **Judge:** the three stages share one panel: the viewer on the left; on the right the verdict, the page's fields folded, and the grade form of the open round. The strip's three tiles scroll to their part. Every field keeps its id.
- **The three checks**, all in the page:
  - `identity` in `prep.frames[].method` turns the tile's word into "not lined up" in the failed colour.
  - A save or a render of a plan with an empty required field stops and focuses it. `peRow` already knows (`e.required`).
  - A plan whose `seq` is not the job's, or whose steps name a still the job lacks, carries a chip and asks once before it runs.

### Inspector

- Three parts that fold: Settings, Numbers, Record. "Record" holds the latest record, the log, the command, the history and the provenance; it opens by itself after a failure.
- Settings shows the main knobs, then "6 more settings". A knob's sentence shows while its row has the focus or the pointer, and always in the hint.
- Main knobs, from 406 recorded runs (most were test drives of two scenes, so his use may differ):

| Stage | Main | More |
|---|---|---|
| registration | `ref`, `lock_window` (drawn), `depth_maps` | `long`, `cut`, `bg_depth`, `min_inliers`, `ecc_refine`, `windows` |
| probe | `pairs` | `long` |
| render, loop | `plan` | `name`, `draft`, `fps` |
| measure | `render`, `windows` (drawn) | `ref` |
| render, pair | `preset` (a select), `seconds` | the other 12; 10 of the 14 were never changed in 49 runs |

- A changed knob in "more" shows its count on the fold ("6 more settings, 1 changed").
- With nothing to show, the column closes and the panel takes its 320 px: 11 of 25 screens.
- The run button leaves; its label logic moves to the bar.
- The director's tag, seconds, fps and size (N1 to N4) move here. That reverses the place phase B's fix round chose, not its reason: its P1 was two stores of knobs with two amber buttons. One store stays (`dSt()`), the read-only copy (I7) goes, and the bar holds the only amber button.

### Viewer

- Nothing leaves it. It gains one drawing tool on the picture, box and polygon. It writes into the field that holds the numbers today, and the field stays editable. Each use has its own pixel space:

| Use | The picture it draws on | The numbers it writes |
|---|---|---|
| `lock_window`, `windows` | `k0.png`, once a registration exists | pixels of frame 0 before the crop: the drawn pixel plus the crop's corner (29, 0 on the angel job), only when the reference is frame 0 |
| the measure's boxes | the render's frame | pixels of that mp4, so a draft's boxes are smaller than the full render's |
| the subject polygon, the keep boxes | `before_full.jpg` for the subject; AFTER for the boxes | full-resolution pixels of the source photo, converted by `full_scale` (`c_design.md`, decisions 10 and 11) |

- Before a first registration no picture exists in the first space. The raw still is at its native size and the script scales it to `long` first. So the tool starts after the first run, which is when a lock is needed.
- In an align job it opens in the wipe mode with After on the left, as Reveal's slider does. The three views of `STUDIO.md` section 14 (full frame, real pixels only, 4:5) are one more switch beside fit, 1:1 and 2×. The masks are overlays with an opacity, as D1 and D3 are for the director.

### Graph

It stays behind its switch, unchanged. "Rerun from here" and "add after" keep working on the same stages.

## Nothing is lost: each group of the inventory

| Group | Today | After |
|---|---|---|
| R1 | rail | rail and start screen, grouped |
| R2 to R21 | rail | start screen; "new…" in the rail opens it |
| H1, H2 | head | head |
| H3 | strip | grouped strip; optional stages inside their parent |
| G1 to G5 | graph | graph |
| V1 to V7, X1 to X10 | viewer, side column, axis | the same, plus the drawing tool |
| I1, I2 | inspector | Settings, main or more |
| I3, I4 | inspector | the next bar |
| I5, I6, I7 | inspector | Record, Numbers, Settings |
| W1 | panel | panel |
| L1 to L23 | plan panel | plan panel; the "start from" list in three groups |
| D1 to D4, D8 to D24 | director panels | the same panels; the `--set` tables closed at first |
| D5, D6, D7, D11 | panel and inspector | the next bar |
| N1 to N4 | director's side column | the director's Settings part of the inspector, editable there and nowhere else |
| N5 to N7 | director's side column | the next bar; the re-render on the render's row |
| K1 to K6, P1 to P22, Q1 to Q16 | three panels | the Judge panel; their amber buttons in the bar |
| 31 keyboard rows, 559 hint rows, 35 routes | — | unchanged; the bar and the start screen add hint rows |

## Off first sight, and where it goes

| Cut from first sight | Rows | Where it goes |
|---|---|---|
| 62 of 68 job rows | R1 | "35 earlier jobs" in the group |
| The four new-job forms in 240 px | R6 to R21 | the start screen |
| Six model rows | rail | one line that opens |
| The second row of the strip | H3 | inside the parent's tile |
| Knob sentences, defaults, last values | I1 | on focus, on hover, in the hint |
| 6, 1, 3, 1 and 12 knobs of five stages | I1 | "more settings" |
| Log, command, md5s, history | I5, I6 | "Record", open after a failure |
| 112 `--set` rows | D17, D18 | "change anything" |
| The page's title, intro, footer, notes, key and head | P3 to P5, P8 to P11, P14 to P19 | folded in the Judge panel, filled in |

## `DESIGN.md` and `STUDIO.md` rows to amend

| Row | Today | Change | Why |
|---|---|---|---|
| `DESIGN.md` Layout | "the stage strip across the top at 168 px" | one 44 px row in three groups, and a next bar | it measures 263 to 293 px today and takes the frame's height |
| `DESIGN.md` The stage strip | thumbnail 96 px, name, wall time, chip; an empty tile shows its name | thumbnail 34 px; an empty tile shows its name once | the name shows twice; the picture under judgement is below |
| `DESIGN.md` Navigation | "The rail lists jobs …, then the running tasks …, then the models" | new, running, waiting, jobs, models | the running task is below 68 jobs |
| `STUDIO.md` section 3, Inspector | "one row per knob: … the one-line sentence" | the sentence on focus and in the hint | 355 and 398 words on two stages |

The named rules hold: neutral ground, one amber, generated violet, data mono, units, flat by default. The start screen's tiles are the strip's component, not cards.

## Build order

Each step leaves a page that works. The first three carry most of the gain.

1. The next bar, the landing stage and the three checks. Acceptance: a new loop job opens on "Line up the 2 stills"; the `lights` job says "Still 1 was not lined up"; at most one amber button on each of the 25 screens, and inside the window at 1280×800.
2. The start screen and the rail's order. Acceptance: with 68 jobs, a new job starts in 2 clicks from the start screen, and the open job's row is on screen.
3. The starter plan, the two render buttons, selects for `choices`. Acceptance: a first loop draft in 5 clicks and 1 typed field.
4. The grouped strip and the folded inspector. Acceptance: the frame's shares of the prototype, within 2 points.
5. The Judge panel, then the drawing tool, which the align panels need.
6. The words.

After each step, run the crawl again and compare the ids, the chips and the read-only keys with `c_function_inventory.json`. The inventory also lists 16 behaviours that no control shows; the rewrite of the shell touches most of them.

## How the align flow sits

The main thread's design note gives its core stages: import, align with the branch `inliers`, review, and a render titled "export". They fill the three groups above with no new region. Section 14's later stages fit as well: the subject drawing uses the viewer's tool, the surface fit is a second branch of `align`, the field is a setting of the render, and the measure is a branch of the render. When that flow gains a skeptic, its third group is Judge, as elsewhere.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `studio/src/reveal_studio/web/js/strip.js:6` | `openJob` | the fixed landing on `render` |
| `studio/src/reveal_studio/web/js/panels.js:8` | `renderPanel` | the panel's head, the unused `#acts` |
| `studio/src/reveal_studio/web/js/inspector.js:8-21` | `renderInspector` | knob rows, the run button, the record |
| `studio/src/reveal_studio/web/js/rail.js:4-17` | `loadJobs`, `drawNewJobs` | the job list and the buttons |
| `studio/src/reveal_studio/web/js/core.js:13-16` | `FLOW_UI` | where `groups` and `next` go |
| `studio/src/reveal_studio/web/js/plan.js:219` | `peAddTr` | the transition from k0 to k0 |
| `studio/src/reveal_studio/web/js/core.js:62` | the hover timer | the hint over the form |

### Constraints discovered

- `tests/test_server.py` pins the list of scripts and styles, so `home.js` changes it on purpose.
- `tests/test_registry.py` reads the page's source: `FLOW_UI`, `CHIP_WORDS`, `stateClass`, `stageHint` and the knob's hint attribute. Keep those texts or change the test with its reason.
- The same file asks for one `panel…` function per loop stage in `flowEntry('loop').panels`, and for the texts `newJob:openLoopForm`, `wire:wireLoop`, `candRow:candRow`, `sources:loopSources` and `plots:drawPlots`. The Judge panel keeps three entries that draw one panel; the start screen keeps `openLoopForm`.
- Every new chip word and hint key needs a row, under 40 words a sentence. A new loop row changes the pinned count and digest.
- The tiles' and the job rows' keys are pinned by `tests/test_loop_snapshot.py`, so groups, words and the next step are computed in the page.
- No test runs JavaScript. `next` should be a pure function of the job view, so a later test can feed it a saved view.

### Confidence: 85%

High on the measurements and on the five P1 rows. The cold reader found rows 2, 3 and 5 without me, and rows 1, 4 and 5 show in that one session. Lower on the effort figures, on the main-knob split, and on how he will take 34 px thumbnails.

### Gaps

- No reader without context read this report; the cold reader saw the screenshots only.
- One context ran the design review and the detector. The scores were saved at 13:15:12 and the first scan began at 13:15:23. One number in that note was wrong (14 empty inspectors; the count is 11) and is corrected here.
- No stage ran. The walks held each run in the page, so waiting times and live progress were not felt.
- The servers read clones of the 68 jobs, made so that no cache or record of the real tree changed. My trial jobs are in the clones only. The clones hold copies of the fixture photos and of the job folders with their stills and renders, and are still on disk under `shadow/` and `cold/` in the session's scratchpad. The command that would have removed them was refused.
- Other builders changed `runner/process.py` and `views/pair.py` while I worked. My servers had loaded the code before that, and no file under `web/` changed.
- "To a grade" counts past the first draft were read, not clicked. The session of 2026-11-08 is known from its records only, and that it was the owner's is inferred.
- The structure 3 numbers and every click count of a new structure are computed. Only structure 2's strip and bar were drawn; the folded inspector was drawn in part, the Judge panel not at all.
- Not tested: a screen reader, a touch screen, a zoomed page, Safari. The in-page overlay of impeccable was not run, and no snapshot was written under `.impeccable/`.
- The crawl met three failed requests (404) and the screenshot run four console errors. Their URLs were not kept, so they are unclassified.
- `c_design.md` held its parts 1 and 4 when this was written; its part on the page was not there yet.
- Tool failures: the Playwright server timed out at start; the drive used the DevTools protocol. A newer impeccable (4.13.21) exists; 4.8.0 was used.

## Asked of the main thread and of the owner

1. Main thread: build structure 2 in the order above, or stop after step 3 if the session is short?
2. Main thread: should the page make a grade possible in one press, "grade without a second look"? It would send the page's override and then open the form. The page would still print the override.
3. Owner, one question for the handover: the strip shrinks from 96 px pictures to 34 px so that the frame he judges grows by a fifth. Does he want that trade everywhere, or only on the stages that show a frame?
