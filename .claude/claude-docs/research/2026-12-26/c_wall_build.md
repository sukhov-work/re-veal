---
reader: the main thread that commits phase C, then the builder of the align panels, cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_wall_build.md (gitignored). Its author is the builder of the wall stages (Opus 5.6). Its brief is briefs/w3b_wall_backend.md. The evidence stays beside the original: the align jobs of wall_1 and wall_2 under benchmarks/runs/2026-12-26/studio/. For the record: the code is in commit 8d04591. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the builder of brief C2 (w3b_wall_backend.md), Opus 5.6. Nothing was committed or pushed. No server ran on 8380. No file under web/, no tool and no research script was edited. -->

## Findings: the wall stages of the align flow

Verdict: the completed export, its joint measure and the skeptic's request work end to end on `wall_1` and `wall_2`. The six decisions of Part 5 are built, and the three rulings are applied. `make -C studio qa` is green with 699 unit tests, `make -C studio test` passes 735, and the new acceptance test passed three times.

Asked of the main thread:
1. Accept one addition to the Runner that no decision names: a stage may ask it to link input files into its work folder. The measure needs it ("What differs from the sketch", row 1).
2. Accept two refusals the design does not name: a surface fit with fine-tune values, and a measure after the fit changed (section "Choices").
3. Correct one sentence for the record. The control shift "reads" (2.07, −1.54) as the control's median less the measure's own. The raw medians in `verify.json` are 1.18 and −1.37.
4. Sync the documents listed near the end. I touched none of them.

Terms. The *script* is `scripts/research/wall_pairs.py`; the *tool* is `reveal.py`. A *completed export* is what the stage `finish` writes: BEFORE warped onto AFTER's whole frame, with the part it never showed filled in. A *plain export* is what the stage `render` writes. The *field* is a smooth correction of a few px on top of the fit. The *control* is the same measure after AFTER is moved on purpose by (2.0, −1.5) px. Paths without a folder are under `studio/src/reveal_studio/` or `studio/tests/`.

### Key facts

#### 1. The decisions

| Decision | State | Where |
|---|---|---|
| 45. `finish` reads the surface fit and is refused (409) without one | BUILT | `registry/align.py:246`, `runner/argv_align.py:211`, `:262` |
| 46. never overwritten, by the stage flag `keep` | BUILT; the loop's, pair's and director's `render` keep their rule, and `test_loop_snapshot.py` is untouched | `runner/process.py:165` |
| 47. knobs `name`, `field` (0 by default), `win45`; the outline and the keep boxes come from the job | BUILT, with one reading: the outline is the one the fit ran with, not one drawn since | `runner/argv_align.py:262` |
| 48. the chip "field ungraded" until a skeptic's answer names the export | BUILT; the joint measure does not lift it, nor does an answer on another md5 | `views/finish.py:173` |
| 49. `measure`, a branch under `finish`, with the control beside the joints | BUILT, with a second knob, `strip` | `registry/align.py:282`, `views/finish.py:129` |
| 50. the skeptic's request, once a completed export exists | BUILT; 409 before that | `registry/align.py:308`, `jobs/grades.py:38` |

The rulings:
- **`refused` against `failed`.** `REFUSALS` (`registry/align.py:41`) holds the beginnings of four sentences:
  1. "Could not find enough";
  2. "The relief on the subject is too faint or too regular";
  3. "The relief on the subject gave no consistent fit";
  4. "The fit on the subject bends the AFTER photo out of shape". The tool raises this one in `run_alignment`, outside its surface section. I took it because the fit declines the pair there too.
- **A low held-out share is no refusal.** The tool ends well with `passed: false`, so the tile already reads "below the bar". The brief lists it among the refusals; no sentence exists for it.
- `media/align.py` and the missing environment name stay as they were.

#### 2. The gates

| Gate | At the start | At the end |
|---|---|---|
| `make -C studio fix` | not run | exit 0, no file left to change |
| `make -C studio qa` | 655 unit tests passed at 15:03 (`make test-fast` only) | exit 0, 699 unit tests in 204 s; mypy clean over 64 files; 3 import contracts kept; vulture, deptry, pip-audit and prose clean |
| `make -C studio test` | 687, by the align builder | exit 0, 735 passed in 204 s |
| the wall acceptance, alone | — | passed at 15:17 (159 s), 15:30 (176 s) and on the final tree (15:47, 238 s) |
| the align acceptance, alone | passed earlier today | passed at 15:31 (72 s) and on the final tree (15:57, 167 s) |

One full round before the last was red twice, and neither test is mine:
- `test_pair_flow.py::test_the_relation_runs_and_a_rerun_says_unchanged` is flaky. It needs two runs of the fake `transitions.py` to write different clock values, and once they were equal. It passed 6 of 6 reruns. The backlog has no row for it (searched today).
- `test_registry.py::test_every_chip_text_of_the_page_resolves_to_a_hint_row` read the page's files at 15:38, while the page's builder was writing them. It passed a few minutes later, and in the last round.

#### 3. The acceptance of Part 5 (real-pair-VERIFIED)

| Line | Result | Observed on wall_1 | Observed on wall_2 |
|---|---|---|---|
| `align` in `surface`: groove inliers, held-out RMSE | PASS | 423, 1.18 px, 173 of 174 windows | 169, 1.41 px, 86 of 93 |
| the tile reads `done` | PASS | done | done |
| `finish` with `field` 200: three clips and the mask at the recorded md5s | PASS | 4 of 4, 23.6 s | 4 of 4, 21.9 s |
| `after.png` and `before_aligned.png` at the recorded pixel md5s | PASS | 2 of 2 | 2 of 2 |
| `measure` reads the control within 0.2 px | PASS on wall_1, as asked | (2.07, −1.54) | (2.03, −1.75): 0.25 px off in y, printed and not bounded |
| `finish` without a surface alignment | PASS | 409 | 409 |

- The refusal says: "a completed export and its measure read the fit of a surface alignment, and this job has none: run the stage `align` in the mode surface first".
- Each clip was decoded: 150 frames, the ends 1.5 to 2.2 levels off the stills, the seam running from left to right, the darkest frame at 100 or more of 255.
- The same name again answers 409. The originals and the listing of `fixtures/` are unchanged.
- I looked at the pictures the route serves for the three views of wall_1. The magenta covers only the filled ground and canopy, and the joints run across the seam without a step that I could see at 520 px.

**What the control reads.** The control moves AFTER on top of the offset the export already has (−0.89, 0.17). So the reading is 1.18 − (−0.89) = 2.07 and −1.37 − 0.17 = −1.54. The same subtraction on the recorded files of 2026-11-17 gives the (1.95, −1.52) that `wall_method.md` quotes. A test on the raw medians would fail by 0.82 px.

#### 4. The mutations

`mutate.py` and `mutate2.py` in the session's scratchpad applied 47 mutations to a copy of the package, and each turned its named test red; the unchanged copy passed. Among them: `keep` ignored by the Runner; the control's raw median shown; a median over no joint; the joint measure taken for a grade; the kind of an export read off its name; each side of the refusal ruling.

### What differs from the sketch

| # | The sketch of Part 5 | What the script does | What I built |
|---|---|---|---|
| 1 | `verify-after --out <export>/measures/<stamp>.part` | it reads the three stills from its own `--out` folder, and leaves a 39 MB `_verify/` there | the folder stands. The Runner links the stills into it from the run's inputs (the stage's `links`), then removes the links and `_verify/` (its `scratch`), after a failed run too. `verify.json` alone stays |
| 2 | `--field` on the measure | `verify-after` ignores it | left out |
| 3 | no strip length | 96 by default; the record of wall_2 used 32, because its joints slope | the knob `strip` |
| 4 | `--wall` on `finish` | `render-after` ignores it; the bytes are the same with and without | passed, so the record holds the outline and the measure reads it there |

### Choices the design left open

| Point | What I built | Why |
|---|---|---|
| fine-tune values on the surface fit | `finish` answers 409 and names them; `exposure` does not count | the script reads the automatic fit, so the export would silently drop what he set |
| the fit changed after the export | `measure` answers 409; the row says `fit_changed` | the script reads `H.npy` as it is now. A rerun with the same outline gives the same bytes and passes |
| a running surface alignment | `finish` and `measure` answer 409 | its end replaces the folder the script reads |
| `win45` | checked before the start: whole px, inside the photo, 4:5 within 2 px | the script cuts or stretches a wrong window without a message; the 2 px are its own rounding |
| the clip that stands for a completed export | `reveal_4x5.mp4` | the viewer decodes it frame by frame in 1 s; the full frame takes 5 s |
| a view under 90 % real; a view that cuts a keep box | the chips "filled in" and "cuts a kept box" | `STUDIO.md` section 14 asks for both |

### What the panels' builder needs

#### Routes

| Route | Answers |
|---|---|
| `POST /api/jobs/<id>/stages/finish/run` with `{"knobs": {"name", "field", "win45"}}` | the shared run route; 409 or 400 with the sentence to show |
| `POST /api/jobs/<id>/stages/measure/run` with `{"knobs": {"name": "finish_f200", "strip": 96}}` | the same; `name` is the folder's name as the row gives it |
| `POST /api/jobs/<id>/requests/skeptic` with `{"brief", "candidates": [names]}` | 201; without names it takes every completed export; 400 for a plain one; 409 when the job holds none |
| `GET /api/jobs/<id>/align/cut/<export>/<full, real or 4x5>/<fit or large>/<after.jpg, before.jpg or filled.png>` | one picture of one view; made on the first request, then kept |
| `GET /api/jobs/<id>/render/full/<export>` | the 4:5 clip's frames as for any export, plus `completed` (the row) and `clips` (the decode of all three) |

#### Which three pictures feed the three views

Each row of `align.completed` has `views`, three entries in this order. Every entry has three `sources` in the shape of the align view's own: `path` at 1400 px or less, and `full` for 1:1 and 2×.

| View | `key` | Picture left of the seam | Picture right of it | Overlay |
|---|---|---|---|---|
| Full frame | `full` | `…/full/fit/after.jpg` | `…/full/fit/before.jpg` | `…/full/fit/filled.png` |
| Real pixels only | `real` | `…/real/fit/after.jpg` | `…/real/fit/before.jpg` | `…/real/fit/filled.png`, always empty |
| 4:5 | `4x5` | `…/4x5/fit/after.jpg` | `…/4x5/fit/before.jpg` | `…/4x5/fit/filled.png` |

Take the URLs from the view: they carry `?m=`. The files on disk are `after.png` and `before_aligned.png`, cut to the view's `rect`, and `before_coverage.png`, turned into magenta on transparent.

#### The align view of the wall_1 job after `finish` and `measure` (trimmed; `…` stands for `/api/jobs/align_wall_1_20261226-151444`)

```
{"modes": {…}, "inliers": {…}, "annotations": […], "sources": […], "exports": [], "fixture": null, "judge": true,
 "completed": [{"name": "finish_f200", "path": "benchmarks/…/wall_1/finish_f200", "record": "20261226-151502_finish", "mtime": "2026-12-26T15:15:23",
   "mp4": "reveal_4x5.mp4", "md5_mp4": "500352734fb3adae3321e8e0c1188e2c", "size": [3024, 4032],
   "field": 200.0, "field_max_px": 2.04, "ungraded": true, "verdict": null, "fit_changed": false,
   "chips": [{"key": "align.field_ungraded", "text": "field ungraded"}], "real_share": 0.7759, "keep": [],
   "views": [
     {"key": "full", "label": "Full frame", "rect": [0, 0, 3024, 4032], "real_share": 0.7759,
      "chips": [{"key": "align.filled_in", "text": "filled in"}],
      "clip": {"name": "reveal_native.mp4", "url": "…/file/wall_1/finish_f200/reveal_native.mp4", "md5": "c7c1e0a9…", "size": [2606, 3474], "frames": 150},
      "sources": [{"key": "full.after", "view": "full", "label": "After", "path": "…/align/cut/finish_f200/full/fit/after.jpg?m=480d4a8d", "w": 1050, "h": 1400,
                   "full": {"path": "…/align/cut/finish_f200/full/large/after.jpg?m=480d4a8d", "w": 3024, "h": 4032}},
                  {"key": "full.before", "label": "Before", …}, {"key": "full.filled", "label": "Filled in", …}]},
     {"key": "real", "label": "Real pixels only", "rect": [8, 319, 3008, 2748], "real_share": 1.0, "chips": [], …},
     {"key": "4x5", "label": "4:5", "rect": [0, 0, 3024, 3780], "real_share": 0.8276, "chips": [filled in], …}],
   "measures": [{"record": "20261226-151546_measure", "at": "2026-12-26T15:15:46.913", "strip_px": 96, "joints": [25, 111],
      "dx": -0.89, "dy": 0.17, "dx_abs": 1.18, "dy_abs": 0.32, "control": {"shift": [2.0, -1.5], "dx": 2.07, "dy": -1.54},
      "zones": [{"zone": "r0c0", "n_v": 0, "dx": null, "n_h": 11, "dy": -0.21, "control_dx": null, "control_dy": -1.52},
                {"zone": "r0c1", "n_v": 9, "dx": -0.52, "n_h": 15, "dy": -0.08, "control_dx": 1.6, "control_dy": -1.51}, … 9]}],
   "files": [{"name": "reveal_native.mp4", "kind": "clip", "url", "bytes"}, … 8]}]}
```

The view answers in 4 ms on this job.

#### How to read it

- **The Judge group.** Show it when `align.judge` is true. The tile `skeptic` is always in the stage list, and reads "waits for a completed export" before that.
- **`candidates` holds both kinds of export now.** Each has `stage`, `render` or `finish`. `unjudged` is false and `verdict` is null on all of them. `panelSkeptic` (`web/js/panels.js:113`) reads `c.verdict.verdict` when `unjudged` is false, so it fails on an align job. Build the list from `align.completed`, where `ungraded` and `verdict` are.
- **The stage names `measure` and `skeptic` exist in other flows.** `web/js/viewer.js:11` and `panels.js:9` treat both as hosts of the render viewer, whatever the flow.
- **The first `render/full/<completed export>` takes 13 s**, 11 of them for the decode of the three clips. Draw the views from the align view and fill the decode in later. `frames: 0` with null fields means a clip that does not open.
- **Show the row's `verdict`.** Any verdict on the export's own md5 takes the chip "field ungraded" away, NOT READY too, so the chip's absence does not mean a good grade.
- **Nulls in a measure** mean that no joint was found. The script writes 0.0 there, which reads as a perfect fit.
- **Keep boxes come before the export.** They are read when it starts. `keep` lists each box with `inside_real_rectangle` and `inside_window_4x5`.
- **`win45` of wall_1** is `0,0,3024,3780`; empty takes the largest window of real pixels.

#### Hints

`registry/hints_align.py` grew from 71 to 96 rows.
- Knobs: `control.align_finish_` with `name`, `field`, `win45`; `control.align_measure_` with `name`, `strip`.
- Controls: `control.align_` with `finish_run`, `measure_run`, `skeptic`, `view_full`, `view_real`, `view_4x5`, `filled`. For the downloads use `control.align_save_clip` and `control.align_save_photos`.
- Chips: `align.` with `field_ungraded`, `fit_changed`, `filled_in`, `cuts_keep_box`.
- Measures: `align.` with `field`, `field_max`, `real_share`, `keep`, `joints`, `joint_dx`, `joint_dy`, `joint_control`, `zones`.
- `align.refused` now names the faint relief too.

The view gives a chip for the first, third and fourth chip key. `fit_changed` is a boolean on the row; the words for its chip are yours.

### Relevant artifacts

| path | symbol | purpose |
|---|---|---|
| `views/finish.py` | `completed_exports`, `measures`, `clip_decodes`, `view_rects` | new; the row and its parts |
| `registry/align.py` | `finish`, `measure`, `skeptic`, `REFUSALS`, `FLOW["candidates"]["also"]` | the stages and the second reader |
| `runner/argv_align.py` | `surface_fit`, `argv_finish`, `argv_measure`, `fit_changed` | the argv and every refusal |
| `runner/process.py` | `keep`, `link_inputs`, `drop_work` | the flag and the linked inputs, about 25 lines of code |
| `media/align.py`, `server/routes_align.py` | `cut_picture`, `cut_size`; `get_cut` | the cut pictures; the flow has 5 routes |
| `test_wall_flow.py`, `integration/test_wall_pairs_help.py`, `acceptance/test_c_wall_flow.py` | 34, 4 and 1 tests | new |
| `fakes/wall_pairs.py` | the whole file | new, with wall_1's numbers |

Small hunks elsewhere: `jobs/candidates.py` (`also`, `stage`, `clip`), `jobs/grades.py`, `runner/argv.py`, `config.py`, `cli.py`, `views/align.py`, `fakes/reveal.py` (it writes the two fit files and the four refusals), `conftest.py`, `test_align_flow.py`, `test_server_align.py`, `test_config.py`, `test_cli.py`. I did not touch the three files shared with the page's builder.

### Documents to sync

- `studio/ARCHITECTURE.md`: `views/finish.py`, the two scripts of the flow, the fifth route, the stage keys `keep`, `links` and `scratch`, the test counts, the fakes' table.
- `.claude/conventions/studio.md`: the never-overwrite rule by a stage flag. `contracts.md`: `completed`, `judge`, the cut route, and `mp4` and `field` on a skeptic's request of an align job.
- `STUDIO.md` section 14: what "reads within 0.2 px" means; row 1 of the sketch's table above.
- `studio/.importlinter`: `wall_pairs` and `fixture_import` are not on its list. `studio/Makefile`: the acceptance line (six drives). `studio/GUIDE.md`.

### Constraints discovered

- The script stops with exit 1, where the tool uses 2. So its `FAILED:` line shows as `failed` with the reason, never `refused`. A failed `finish` keeps its `.part` folder until the next run of that name; a failed `measure` leaves nothing.
- The script fails with a Python error when BEFORE covers so little that no 4:5 window of real pixels above 400 px exists: `real_window_4x5` returns nothing and `render_after` unpacks it. Read in the code (`wall_pairs.py:667`, `:705`), not run. A `win45` given by hand avoids it.
- A completed export takes 58 MB, its cut pictures up to 23 MB in the job's cache.

### Confidence: 93%

Tiers: real-pair-VERIFIED for the table of section 3; harness-tested (the fakes and a tmp root) for every refusal but the first, the chips on keep boxes, a wall without joints, the restart and the cancel. Lower on how the row fits the panels, since no page has read it.

### Gaps

- **No browser** opened a wall job, and the page has no panel for the three stages yet.
- **No skeptic answered.** The acceptance test writes an answer of its own, checks the chip, and empties the answer again. I emptied the two that earlier runs had left, so no job on disk claims a grade.
- **Keep boxes** ran through the real script by hand once, outside the studio; in the studio only on the fake.
- **Another machine or library version** may move the md5s. The test then fails; it does not skip.
- **Two pairs of one wall** are all the real evidence there is.
- **Six wall jobs** of the three acceptance runs, about 240 MB per run, stay under `benchmarks/runs/2026-12-26/studio/`, with six jobs of two align acceptance runs (gitignored). I deleted nothing.
- No cold reader without session context read this report.
