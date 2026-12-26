---
reader: the main thread of the 2026-12-26 session, then the builder of the align panels, both cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_page_build.md (gitignored). Its author is the builder of the page's new structure. Its brief is briefs/w2c_page_build.md. The evidence stays beside the original: c_page_drive/ and page_shots/. For the record: the code is in commit 8d04591; the main thread accepted its five deviations. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the builder of brief w2c_page_build.md. Paths without a folder are under studio/src/reveal_studio/. The servers were two of my own (127.0.0.1:8441 with file clones of the 68 jobs, 8442 starting empty), the browser a headless Chrome 159 on DevTools port 9441. No stage ran on the real tree. The drive scripts are in c_page_drive/, the pictures in page_shots/. -->

# The page's new structure: what was built and what it measures

## Findings: the page build

**Verdict.** Every step of the critique's build order is built, the Judge panel included. Of the inventory's 154 controls 153 are on the page, and the spec itself drops the last one. The keyboard rows pass, and `make -C studio qa` is green. Nothing is committed. `make acceptance` was not run, as ordered.

Asked of the main thread: rule on the five deviations below, amend the documents named in "Rows to amend", and run `make acceptance`.

Names used below:

- **The next bar:** the line under the strip that names the job's next step and holds the amber button.
- **The starter:** the first plan the page writes for a new loop.
- **The Judge panel:** the skeptic, the review page and the grades on one panel, beside the clip.
- **Codes:** a letter and a number (I4, D7) is a row of `c_function_inventory.md`. A T-number is a backlog row, and N2 is the leftovers audit's own (`c_leftovers.md`).

### Key facts

| Fact | Evidence |
|---|---|
| 0 of 105 stage screens hold more than one amber button, and each one is inside the window. The 105 are four jobs' 35 stages at 2560×1440, 1440×900 and 1280×800. | `c_page_drive/final/acc.log` |
| A first loop draft takes 5 clicks and 1 typed field; it took 13 and 8. | `walk2.mjs`, real clicks, real runs |
| The frame meets or beats the prototype's share on every screen measured. | the table under "The steps" |
| 0 detector findings on 63 screens and 3 URL scans; its control fired before and after each group. | `c_page_drive/final/scans_1.log`, `scans_2.log` |
| 52 of 52 key presses pass: the 48 of the inventory and 4 new ones. | `c_page_drive/final/keys.log` |
| The rail is 6 Tab stops with 69 jobs; it was 72. The loop's render has 37 stops from the head on. | `last.mjs` |
| 28 of 28 checks pass on the rows, the three stops before a run or a save, the unmark and cancel. | `checks.mjs`, run after the last edit; its output was not kept |
| 0 console errors, 0 hint misses. | the same logs |

### The steps

| Step | Built | Acceptance line of the critique | Measured |
|---|---|---|---|
| 1. Next bar, landing stage, three checks | yes | a new loop opens on "Line up the 2 stills"; the `lights` job says "Still 1 was not lined up"; at most one amber button a screen, in the window at 1280×800 | both sentences read back from the page; at most one amber button on each of the 105 screens, every one inside its window |
| 2. Start screen, rail | yes | a new job in 2 clicks; the open job's row on screen with 68 jobs | 2 clicks and the path; the row is in view on 105 of 105 screens |
| 3. Starter plan, two render buttons, selects, sliders | yes | a first loop draft in 5 clicks and 1 typed field | 5 and 1 on the angel stills, with a real registration, plan and draft; 6 and 1 on `lights`, where "go on" answers the still that no fit held |
| 4. Grouped strip, folding inspector | yes | the frame's shares of the prototype within 2 points | the table below |
| 5. Judge panel | yes, last; the drawing tool is part 3's | — | the clip stays in the window beside the form at the three sizes |
| 6. Words, keys, leftovers | yes | — | T87, T93, T104, T106, T107, T118, T121 and N2, each with its evidence below |

The frame's share of its source's height, against the prototype:

| Screen | Prototype | Built |
|---|---:|---:|
| loop render, 2560×1440 | 55.4 % | 56.2 % |
| loop render, 1440×900 | 33.8 % | 35.2 % |
| loop render, 1280×800 | 28.1 % | 29.5 % |
| pair render, 2560×1440 | 68.1 % | 69.1 % |
| director render, 2560×1440 | 70.3 % | 71.4 % |
| pair and director render, 1440×900 | 26.6 % | 26.6 % |

The panel starts at y 173 at every size (the prototype: 188 and 199). With the large strip chosen it starts at y 353, and the loop's frame is back at 46.1 % at 2560×1440.

### The flows, driven through the bar alone

Real clicks, real runs, on the clones (`e2e.mjs`, `e2e2.mjs`, `walk2.mjs`, `starter7.mjs`):

- **Loop:** folder, line-up, starter, 480 draft, a cancelled full render, a full render, the page without a second look, a grade with quotes and an ampersand saved as typed, round 2.
- **Two runs at once** (drawn, not started): the bar names the open stage's run, and cancel stops that one.
- **Pair:** two paths, the relation, a draft, a full render, the page, a grade. Then round 2: a request sent, an answer of mine written as NOT READY and then as READY, the page built without an override.
- **Director:** a draft, then a second draft that took the free tag `v2`. A first try failed on a keyframe my clone lacked, and the bar named the missing file.
- **The starter for more than two stills:** the seven boxes gave a draft of 68 frames from one chain of 56 in-betweens, largest step 17.4 grey levels, last frame to first 2.9. Nobody judged its look.

The row function over the views of 69 jobs (the 68 and the adopted snowman): 22 distinct rows and no error. The empty-field check over the 54 library plans: 0 flagged. It flags `amp` in the `lights` job's own plan.

### Parity

The last crawl (213 states) read against `c_function_inventory.json` by `c_page_drive/inventory_check.py`:

| Part of the inventory | Held | Missing |
|---|---:|---|
| Controls | 153 of 154 | I7, the director's read-only copy of its own knobs, which the spec drops |
| Knobs | 56 of 56 | — |
| Chip keys | 31 of 31 | — |
| Read-only keys, 25 stages | 22 whole | on the director's resolve and render, `director.next_knobs` (see below); on the pair's verdict, its six numbers. The crawl of the old page lacks those six too: every verdict in the clones is a refusal, and the code that prints them is unchanged |

Against my own crawl of the old page this morning, 3 of 525 hint keys are gone. `chip.waiting` shows only while a request is open. The other two are named under the table. Three more left a stage: `control.grade` the render's inspector with its sentence about the round, `region.panel` the three Judge stages, `chip.past bar` one job where a newer draft of mine is shown.

| Group | Kept at | Moved to |
|---|---|---|
| R1 | rail, grouped by scene; its chips are one phrase for where the job stands | also the start screen's table |
| R2 to R22 | — | the start screen; "new…" in the rail opens it |
| H1, H2, G1 to G6 | head, graph | — |
| H3 | strip, in groups; an optional stage is a segment of its parent's tile | the 96 px tiles behind "pictures" |
| V1 to V7, X1 to X10 | viewer, side column, axis | V1 to V7 and X1 to X7 also beside the Judge forms |
| I1, I2 | inspector, Settings: the main ones, then "more settings" | — |
| I3, I4, D5 to D7, D11, N5, N6 | — | the next bar, with their ids |
| N7 | side column, under the renders | — |
| I5, I6 | inspector, Record and Numbers | the page stage's record: a fold in the Judge panel |
| I7 | dropped as a copy | the command it showed: a fold in Settings |
| N1 to N4, D10 | — | inspector, Settings |
| W1, L1 to L23, D1 to D4, D8, D9, D12 to D24 | their panels; the `--set` tables under "change anything" | D8 and D9 also in Settings for the resolve and the render |
| K1 to K6, P1 to P21, Q1 to Q16 | the Judge panel's three parts, each with its own plain button | the amber one is in the bar |
| P22, the built page | — | the Judge panel's left side, behind "review page" |

- Two hint rows have no reader now, because their text became false: `region.inspector` (it says the director's knobs are read-only there) and `director.next_knobs`. `region.settings` and `control.director_command` stand in their place. The two old rows can go when their tables are next edited.
- Behaviours without a control: every row of the inventory's list holds, with two changed on purpose. The last job no longer opens by itself in a new tab; a reload of the same tab brings it back on the same stage. The loop's editor keeps one unsaved plan per job.
- Hint rows: 562 before (loop 299, pair 67, director 196), 596 with the 34 of `registry/hints_shell.py`. The align builder's rows come on top (96 when I last counted). The loop's digest did not move.

### Five deviations from the spec

| # | Spec | Built | Why |
|---|---|---|---|
| 1 | an unjudged render asks for a second look before the round's grade | a round that waits for its grade comes first, and a render its page shows is not asked about again | 54 of the 68 jobs hold a page built with an override; they would ask for a second look for ever |
| 2 | "mark it ungraded" beside "save your grade" in the bar | it stays in the round's form | a stray press on any stage would close the round |
| 3 | the amber button and at most two others | a fourth on a render's screen, when the row holds "go on" or "build the page without it" | the render's own two buttons would push it out |
| 4 | a knob's sentence shows in the row on focus or hover | it shows in the hint on focus and hover, never in the row | a row that grows under the pointer moves the rows below it |
| 5 | — | an empty name takes the next free one (`starter_2`, `v2`) | the server refuses a taken name, so the amber button would have been refused |

### The leftovers

| Backlog row | Done | Evidence |
|---|---|---|
| T87, T93 | `alertMsg`, the three dead handlers and their three fields are gone | the source |
| T104 | the gate's line groups the names and says "no second look yet" | text test below |
| T106 | `m` and the button take a mark off; the probe's pairs after the first fold | marked and unmarked for real on the clone |
| T107 | a render is fetched again only when its mp4, verdict, marks or measure runs changed | six redraws of a running render fetched it 0 times |
| T118 | the generated share on the director's rows | "61% generated" on the mismatch_3 rows |
| T121 | wide fields for plans and boxes, the whole value in the title, ids past the eighth folded | text test below |
| N2 | a prep of `loop_pin.py` draws | the snowman's folder adopted through the form; the panel says "18 stills pinned by hand" |

The critique's frictions 1 to 20 are built, except 9 (the drawing tool, part 3's). Of friction 21's twelve unread hints, eight are read now. `plan.timeline`, `plan.effects`, `plan.provenance` and `prep.edge` still have no place of their own.

### Tests

- `tests/test_registry.py`, the merge test: the sum and the union take the shell's table. The reason is dated in the test.
- `tests/test_server.py`, the pinned lists: `next` and `home` after `graph`, `shell` after `studio`, each dated.
- My brief allowed no new test file, so I wrote seven text tests into `c_page_drive/test_page_text.py`. The main thread has them in the tree as `studio/tests/test_page.py`, with a shorter docstring. Each one's mutation was applied to a copy and turned it red. They pin the groups, the one amber button, N2, T104, T107, T121 and the words.
- `tests/test_registry.py`, the chip test: its floor for literal chip texts goes from 12 to 10, dated. The scan finds 11 now, because a state's word is drawn with the state's own key.
- `make -C studio qa`: exit 0, 699 passed, on the final files. Two reds of an earlier run (`unchanged_from` in the relation and the verdict tests) were the align builder's fake in mid-edit; they went green without a change of mine. I did not run `make fix`: it rewrites every file, the align builder's included. `ruff format` ran on `hints_shell.py` alone, and lint is green.

### The detector

`impeccable detect --no-advisory`:

| Scan | Screens | Findings |
|---|---|---:|
| URL, the start screen, at the three viewports | 3 | 0, exit 0 each |
| By DevTools, 21 screens at the three viewports: four of the start screen and the keys, nine loop, three pair, five director | 63 | 0 |
| By DevTools, five screens again after the last edits | 15 | 0 |
| Positive control, a grey 1,800 px paragraph, before and after every group | 24 | `low-contrast` and `line-length`, exit 2 each |

It found one fault on the way, a skipped heading level in the Judge panel, which is fixed.

### Rows to amend

`DESIGN.md`:

| Row | Say instead |
|---|---|
| Layout | the strip is one 44 px row in three groups with a next bar under it; the panel starts at y 173. The inspector's column closes when it has nothing to show |
| The stage strip | two sizes: 34 px thumbnails by default, the 96 px tiles behind "pictures" in the job's head. An empty tile shows its name once; an optional stage is a segment of its parent's tile |
| Buttons, Primary | one amber button a screen, in the next bar; a form keeps a plain button for the same action |
| Navigation | the rail: new, running, waiting for Claude, jobs by scene with a filter, then models and keys at the foot |
| Inputs | a list for a closed set, a slider beside the number for a stated range: built |
| New: the start screen, the next bar, the Judge panel | three components with no row yet |

`STUDIO.md`: section 3 (the inspector in Settings, Numbers and Record; the bar as "the one primary button"; the Judge panel; the start screen), section 5 (the starter is the "suggest" step) and a dated paragraph in section 13.

Three more documents describe the old page:

- `studio/GUIDE.md`: where a job starts, the run buttons, the draft as a number, the override and the ungraded button, in all three flows. Its key table lacks `?`, `m` on a marked frame, and Home and End in the rail.
- `studio/ARCHITECTURE.md`: there are 13 scripts and 7 style sheets now, with a new load order, a longer `FLOW_UI` entry and other hint counts.
- `.claude/conventions/studio.md`: the page rule and the file list.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `web/js/next.js` | `renderNext`, `barRow`, `reviewRow`, `loopNext`, `startRun`, `planReady` | the bar, the runs, the checks, the loop's rows |
| `web/js/home.js` | `showHome`, `openForm`, `makeJob`, `KEYS` | the start screen, the forms, the keys |
| `web/js/strip.js` | `openJob`, `compactStrip`, `tileWord` | the landing stage and the strip's two sizes |
| `web/js/panels.js` | `judgePanel`, `wireReview`, `LOOP_REVIEW`, `detailWords` | the Judge panel and the calls it shares with the bar |
| `web/js/inspector.js` | `renderInspector`, `knobRow` | the three folding parts |
| `web/js/plan.js` | `starterPlan`, `makeStarter`, `peFor`, `openPlanAt` | the starter and the editor per job |
| `web/css/shell.css` | — | the structure's styles; the other sheets lost what it replaced |
| `registry/hints_shell.py` | `HINTS` | the 34 rows |

### What the align panels can count on

- The comment above `FLOW_UI` in `core.js` lists every key of an entry. `start.order` 0 puts a tile first; `start.paths` names the fields the "used before" buttons fill.
- `groups` may hold any labels. A stage whose name is `skeptic`, `page` or `grades` opens the Judge panel; `review` does not.
- `acts(stage)` gives the bar the open stage's own buttons, with ids of your choice; `next(view, page)` gives the row. `runningRow`, `failedRow` and `settingsAct` are shared.
- `settings(stage)` replaces the knob rows, `main` picks the first ones, and `candActs(render)` adds a button under the renders.
- A flow without an entry shows no tile. I made an align job of match_4 through the API on a clone and opened its eight stages: each shows its sentence, and a stage that runs a script shows its knobs and a run button. The console held no error.
- Without an `acts` entry the bar gives that flow's `render` stage "render a 480 draft" and "render full". The export has no draft, so the entry must name its own button.

### Constraints discovered

- A stage's sentences and the override's line come from Python and still say "he" and "his". The page prints them as they are; the snapshot test pins them.
- The browser keeps three new things: `studio_goon` (the rows you answered with "go on") and `studio_recent` (the paths you typed) in `localStorage`, `studio_open` (this tab's job and stage) in `sessionStorage`. `studio_view` gained the value `large`.

### Confidence: 90%

High on the structure, the numbers and the flows, which were driven. Lower on the words, which no reader outside this session has seen.

### Gaps

- Not run: `make acceptance`, a Fable review, a critique by another agent, Safari, a screen reader, a zoomed page.
- The waiting row and the verdict rows were driven with an answer file I wrote on the clone, not by a Claude session.
- At 1280 px and below the inspector still sits under the panel, so the settings are below the fold there. A "settings" button in the stage's head goes to them at that size.
- No reader without context read this report.
- `impeccable context` was not run; `PRODUCT.md` and `DESIGN.md` were read directly.
- The Playwright server did not connect; the drive used the DevTools protocol, as the critique's did. My Chrome exited in mid-run four times for a cause I did not find; every run that broke was repeated whole, and only complete runs are quoted.
- The clones are under `p1/` in the session's scratchpad. My servers and my Chrome are stopped.
