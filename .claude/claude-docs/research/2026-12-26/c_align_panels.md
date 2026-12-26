---
reader: the main thread of the 2026-12-26 session, then the reviewer and the fix round, all cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_align_panels.md (gitignored). Its author is the builder of the align panels and the drawing tool (Opus 5.6). Its brief is briefs/w4a_align_panels.md. The evidence stays beside the original: align_shots/. For the record: the code is in commit 8d7a755. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the builder of brief w4a_align_panels.md (P2), Opus 5.6. Paths without a folder are under studio/src/reveal_studio/. Nothing was committed. The drives ran on a clone of the repo in the session's scratchpad, served by the tree's own package on 127.0.0.1:8451, so no job was made in the real tree. The clone and the drive scripts are in p2/ of that scratchpad. My servers and browsers are stopped. -->

# The align flow's panels and the drawing tool: what was built and what it measures

## Findings: the align panels

**Verdict.** The seven parts of the brief are built, and every acceptance line passes with real clicks and keys: 54 of 54 checks over three jobs. `make -C studio qa` stops at one unit test, whose pinned list lies outside my brief.

Asked of the main thread:

1. Rule on `tests/test_page.py`. `test_one_amber_button_a_screen` pins the scripts that draw an amber button. The new form's button needs the entry `"align": 1` there, and "align" belongs in the groups test above it. My brief allows edits in two other test files only. I asked by message and had no answer when I finished, so the test is red.
2. Decide on a server field for a pair given by path (first row under "What a panel needs and the views do not return").
3. Amend the comment above `FLOW_UI` in `core.js` with the six new keys. That file was not mine to edit.
4. Commit the three new files with the rest: `web/js/align.js`, `web/js/draw.js`, `web/css/align.css`.

Names used below:

- **The match:** how alike the photos are, one choice of three: strict, loose or surface (`reshot`, `loose` and `surface` in the tool).
- **The outline:** the polygon you draw round the subject on the before photo.
- **A box to keep:** a box on the after photo that no crop may cut.
- **The bar:** the line under the strip that names the next step and holds the one amber button.
- **The clone:** the copy of the repo my server ran on. Its `reveal.py` has the tree's md5, f91df397f94e33ebba0460fbcb2c2b08.

### Key facts

| Fact | Evidence |
|---|---|
| 54 of 54 acceptance checks pass: 28 on match_4, 6 on mismatch_3 and 20 on wall_2 | `acc_match4.mjs`, `acc_rest.mjs`, the last run on the final files; shots in `align_shots/` |
| 0 detector findings on 22 align screens at each of the three viewports, after one fix; the positive control fired before and after every run | "The detector" below |
| The keyboard reaches every control of 38 align screens | `keys.mjs`, a real Tab walk at 1440×900 |
| The other three flows read as the page builder left them: 211 controls before, 212 now, the new one being the first tile | his crawl of 213 states, repeated; no control, hint or chip is gone or moved |
| His 52 key presses pass, 52 of 52 | `keys.mjs` of `c_page_drive/`, run alone after the crawl |
| 0 console errors, 0 failed answers, 0 hint misses in the final drives | the same logs |

### The parts

| # | Part | State | What it holds |
|---|---|---|---|
| 1 | `FLOW_UI.align`, the bar, the first tile and its form | BUILT | the groups Prepare, Compare, Save, and Judge once a completed export exists; a job lands on the stage its next step names |
| 2 | The align panel | BUILT | the six numbers in words beside the map of points; the match as three choices with a sentence each; fine-tune by hand; the record |
| 3 | The review | BUILT | the wipe with After on the left, the other four modes, the change mask with its strength, the points and the outline over the pair, the line "N of M inside the subject" |
| 4 | `draw.js` | BUILT for the align flow; not wired to the loop | a polygon and a box, by mouse, by keyboard or as typed corners |
| 5 | The export | BUILT | whose frame, with a sentence each and After first; a download link per clip; the two photos; the part Before does not cover, darkened |
| 6 | The wall stages | BUILT | the surface fit's numbers, the three views, the field's chip, the joint table with the control beside it, the second look |
| 7 | The copy into fixtures | BUILT | the name, the result, the draft row, and the line that a session writes it |

Three choices shape the flow:

- One match runs through all of it. The next run takes it, and the review and the export show its result. Each match keeps its own fine-tune values, which start from its last finished run. A run the tool refused never leaves its values behind.
- The sliders stand beside the wipe too. The after photo moves on screen while you drag, as on Reveal's page, and the bar then offers the run. That run keeps you on the review.
- Two refusals end in a way on. The bar offers a transition with the two photos already filled in, the surface fit, and another pair.

Reveal's own page takes two photos dropped on it. The studio takes paths or a fixture's name, because no route takes an upload. Every other feature of that page is in these panels.

### The acceptance lines

Real mouse events and keys at 1440×900, on the clone. A shot's name starts with its number.

| Line of the brief | Observed | Shots |
|---|---|---|
| From the start screen, a job of match_4, "line them up" | 481 anchor points, 0.79 px, 94 of 100 | 01 to 03 |
| The wipe with After on the left | labels After and Before; the previews at fit, the 1938 px photo at 1:1; a drag moves the line from 50 to 40 % | 04, 05 |
| The loose match from its button | 580, 1.4 px, 82; the strict photo keeps md5 6691c6d40d276019409ce5ecc075e29e | 06 |
| An export `wipe` `9:16` on Before's frame, and its link | md5 7c8c5f5f965a36bff6de9698ae38261a; the file the browser downloaded has the same md5 | 07 |
| A fine-tune `dx` that moves the still | −1 % gives another photo, 220994cf…; the page stays on the review | 08 |
| A reset that restores the md5 | 6691c6d40d276019409ce5ecc075e29e again | 09 |
| mismatch_3: the refusal, the loose match offered, refused again, no dead end | "They share too little detail. Try the loose match?", then "These two photos do not line up." with a transition, the surface fit and another pair | 10 to 12 |
| wall_2: the strict fit and the map | 0 of 86 points inside a polygon drawn by mouse, the chip "no inlier on the subject", and "fit on its surface" in the bar | 13, 14 |
| The surface fit | 169 joints matched, 86 of 93 test windows, 1.41 px | 15, 16 |
| A completed export with the field at 200 and its three views | the three clips at the md5s of the wall acceptance test; full frame 97.4 % real, the other two views 100 % | 18 to 20 |
| The measure | strip 32: 58 and 145 joints, off by −0.25 and −0.07 px; the control reads +2.03 and −1.75 | 21 |
| A polygon survives a reload; a second one replaces it | the same corners after the reload; then one polygon, with the typed corners | 14, 15 |
| A box to keep that a 4:5 crop cuts carries its chip | "cuts a kept box" on the 4:5 view and on the real-pixels view | 17, 20 |
| The keyboard alone; the console; the hints | every control of 38 screens; 0 errors; 0 misses | — |

I also drove seven states no fixture run gives by itself, on the clone. They are a verdict of READY and one of NOT READY, an outline that changed, a surface fit on a hand-drawn outline, an export from an earlier fit, a shape from another photo, and a run cut short. The two verdicts were texts of mine, and I emptied that answer again. Looking for these states and at the contact sheets of the two other window sizes showed two real defects, both fixed and driven again:

- A press on a completed export's row also asked the server for a render that does not exist (404).
- A drawing left by opening another job kept that job's "draw the outline" button disabled.

### The hints

`registry/hints_align.py` went from 96 rows to 115, and the page's table from 692 to 711. The 19 new rows cover the drawing (5), the review (4), chips and measures (4), the ways between stages (3), the rows of saved exports (2) and the sliders' undo (1). Every key `align.js` and `draw.js` name has a row.

### The hooks outside my three files

| File | Hook | Effect on the other flows |
|---|---|---|
| `web/index.html` | one style sheet and two scripts | none |
| `web/js/viewer.js` | a flow may name its axis stages (`axis`), draw its own side column for a still (`side`), lay something over the picture (`over`) and list its clips (`candList`); a source may name its side (`side: 'After'`) | none; each reads as before when the key is absent |
| `web/js/viewer.js` | a render without a verdict, a frame without a tag and a second-look panel without a clip no longer fail | none seen in the crawl |
| `web/js/strip.js` | a flow may leave a stage out until the job has a use for it (`shows`) | none |
| `web/js/inspector.js` | a flow may fill the Numbers part for any stage (`numbers`) | none |

- `align.js` adds its stages' words to two tables of `next.js` when it loads, `RUN_SAY` and `RUN_NOUN`. `draw.js` adds four rows to the list of keys.
- `align.css` holds four rules on shared classes: `.vside .cmpctl`, `.vside .small`, `.vhead h2` and `.inspector .foldbody>p.small`. On a loop, a pair and a director render only the first one finds an element. There it keeps the two source lists inside the side column, which they left at 1280 px. I compared those three renders with the page builder's shots.
- `tests/test_server.py` lists the two scripts and the sheet, with the date.

### What a panel needs and the views do not return

| Missing | What happens now | What would close it |
|---|---|---|
| A picture of a photo given by path, before its first alignment | Only a 192 px thumbnail exists, and none for HEIC. When both matches refuse such a pair, no outline can be drawn, so the surface fit is out of reach. The bar says so and offers a transition | a route that serves a reduced picture of A or B with its full size |
| The after photo, whole, for a pair given by path | A box to keep can be drawn once a clip was saved on After's frame. The button says this until then | the same route |

I computed one thing in the page: where the outline's left and right edges stand on the slider, in per cent, from the outline and the crop of the view. The bar needs it to name the edges. Nothing stores it.

### Not wired: the loop's boxes

The page builder's report names no hook for them, so I left them, as the brief says. They need:

- a "draw" button beside `lock_window` and `windows` in the inspector and beside `#mWin` in the viewer;
- `FLOW_UI.loop.over` set to `drawOver`;
- the rectangle the picture stands for: for `k0.png` its size plus the corner of `prep.crop`, only when the reference is frame 0; for the measure the size of that mp4;
- the box written back as `x0,y0,x1,y1`, with a name before it for `windows`. The drawing's hint keys start with `control.align_`, so they would move to `hints_shell.py`.

### The detector

`impeccable detect --no-advisory`, by DevTools, on 22 screens: the form, the refusals, the three matches, a drawing, the review in three states, the exports, the measure, the second look, the copy into fixtures, the large strip and the graph.

| Viewport | Findings | Positive control, before and after |
|---|---:|---|
| 2560×1440 | 0 | exit 2: `low-contrast`, `line-length` |
| 1440×900 | 0 | the same |
| 1280×800 | 0 | the same |

The first run at 2560×1440 found one skipped heading on the second look. I fixed it and scanned that screen, the review and the completed export again: 0.

### Gates

| Gate | Result |
|---|---|
| `make -C studio fix` | exit 0, no file changed |
| `make -C studio qa`, with `-k` so it goes on past a red | exit 2: 707 unit tests pass and 1 fails |
| The red | `tests/test_page.py::test_one_amber_button_a_screen`; its pinned list lacks the new form (first ask above) |
| The rest of `qa` | ruff, mypy, vulture, deptry, pip-audit, the 3 import contracts and the prose check are clean |

`qa` ran before the last page fix (the drawing left behind). After it I repeated the four test files that read the page: 240 pass, the same one fails. No Python changed in between. I did not run the integration layer or `make acceptance`.

### Relevant artifacts

| path | symbol | purpose |
|---|---|---|
| `web/js/align.js` | `alNextRow`, `alOwnRow`, `alBadRow` | the bar's rows: the main way, the stages beside it, the runs that left nothing |
| `web/js/align.js` | `alMode`, `alKnobs`, `alStart` | the match in use, and what a run is sent |
| `web/js/align.js` | `alSources`, `alOver`, `alPreview` | the pictures, what lies over them, the move while you drag |
| `web/js/align.js` | `alSave`, `alNewSubject` | the shapes, saved from the list as it is on disk |
| `web/js/draw.js` | `drawStart`, `drawOver`, `drawSet` | the drawing tool; its comment holds the call |
| `web/css/align.css` | — | the panels, the overlays and the shapes |
| `align_shots/` | 25 pictures | one or more per acceptance line at 1440×900, and a contact sheet of 12 screens for each of the other two sizes |

### Documents to sync

- `DESIGN.md`: amber is also the shape being drawn, a saved shape is drawn in the text colour over a dark edge, and the mask and the filled-in part are magenta.
- `studio/GUIDE.md`: the align flow, and four more rows in its key table.
- `studio/ARCHITECTURE.md` and `.claude/conventions/studio.md`: 15 scripts, 8 style sheets, the six new `FLOW_UI` keys.

### Constraints discovered

- A completed export reads the automatic fit. With fine-tune values on the surface fit the server refuses it with 409, and its sentence names the values. The page shows that sentence.
- The rail and the start screen say "2 renders" and "no render yet" for an align job. Those words are in `rail.js`.
- After a change of stage the first poll draws the panel once more, in every flow. A drawing survives it.

### Confidence: 90%

High on the numbers and the flows, which were driven. Lower on the words, which nobody outside this session has read.

### Gaps

- **The real tree.** No job was made in it. The clone has the same tool, scripts and photos, and the md5s match the recorded ones.
- **By hand and typed.** The 169 joints and 1.41 px come from the recorded corners, typed into the outline's field. An outline I drew by mouse gave 142 joints, 69 of 70 test windows and 1.41 px.
- **The detector's 22 screens** were scanned before the last edits. After them I scanned nine of the 22 again at the three viewports, with 0 findings; the other 13 were not repeated. The Tab walk also ran before that fix; the 54 checks ran after it.
- **No answer from Claude.** The verdict rows were driven with answers I wrote on the clone.
- **The catalogue copy** ran on the clone, with a HEIC pair given by path. It never touched the real `fixtures/`.
- **An overlapping run.** My first crawl of the other flows broke, because I started the key presses in the same tab. I repeated both, one after the other, and quote only a run on the final shared files.
- **Not run:** `make acceptance`, the integration layer, a Fable review, Safari, a screen reader, a zoomed page.
- **Tool failures.** The Playwright server did not connect, so the drives used the DevTools protocol. `impeccable context` was not run; I read `PRODUCT.md` and `DESIGN.md` directly.
- No reader without context read this report.
