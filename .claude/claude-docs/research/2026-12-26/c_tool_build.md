---
reader: the main thread that commits the slice, then a cold session
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_tool_build.md (gitignored). Its author is the builder of the slice of reveal.py (Opus 5.6). Its brief is briefs/w2b_tool_build.md. The evidence stays beside the original: tool_baseline/ and tool_runs/. For the record: the code is in commit 8a82c97. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the W2-B builder (Opus 5.6). It edited reveal.py, harness.py and scripts/research/wall_pairs.py, and wrote tool_baseline/ and tool_runs/ beside this file. Nothing was committed. -->

## Findings: the slice of `reveal.py`

Verdict: the slice is built, with the two additions of 14:40. All the gates I own are green on the final tree, the old modes give the same bytes, and every acceptance line of part 4 passes. One sentence of the `geometry.json` contract is wrong and one floor needs its own DECISIONS line.

Asked of the main thread:
- Correct one sentence of decision 28. `H` does not map the points within the reported rmse when ECC ran ("What the contract got wrong").
- Confirm that `inliers` in the new mode counts the held-out windows only ("Choices the design left open").
- Record three decisions: the floor of 0.85, the absent local-maximum penalty, and the AFTER frame as an exception to the third invariant.
- Sync the documents listed near the end. I touched none of them.

Reversal, stated before the first edit: the mode is a new `MODES` key, `--frame` defaults to `before`, `--emit` is off and the seven values are unset. A clean revert of the commit removes everything. The three files as they were are in `tool_baseline/src/`.

Terms. The *held-out windows* are the quarter of the matched windows that no fit uses; the *held-out share* is the part of them within 3 px of the fit. *Plane error* is the largest distance from the truth at the subject's corners, in BEFORE px. *Work px* are pixels of Reveal's 1600 px copy; *full px* are pixels of the photo. The *second start* is AFTER centred and scaled into BEFORE, used when the photos give no start.

### Gates on the final tree

| Gate | Before the first edit | Final tree |
|---|---|---|
| Gate 0, `py_compile` of the four files and `wall_pairs.py` | OK | OK |
| `harness.py`, alone | 82 passed, 40 s | 102 passed, 0 failed, 118 s (`tool_runs/harness_final.log`) |
| `reveal.py check` | all OK | all OK, exit 0 |
| `transitions_harness.py` | 54 passed (the session's baseline; I did not run it before the edit) | 54 passed, 0 failed, 13 s |
| `transitions.py check` | same | all OK, exit 0 |

The harness now has 102 checks: 82 plus 20, numbered 83 to 102 in section R. It takes about 78 s longer. The gates ran on `reveal.py` f91df397f94e33ebba0460fbcb2c2b08, `harness.py` 3af3a9652c3234cd40e2302eacfda4c9 and `wall_pairs.py` ff87dc83652d7f0503120c9490274af4, as did the acceptance runs. `scripts/bench_transitions.py --reveal --only match_4` also gives sift, 481, 0.79 px, 94. Without the learned matcher, checks 86 to 90, 92, 96 and 97 are skipped, and the line says SKIPPED.

### Byte identity of the default path (real-pair-VERIFIED)

Nine commands ran before the first edit, after the mode and the export, and again on the final tree (`tool_baseline/compare.sh`).

| Command | Result |
|---|---|
| match_4 in `reshot` and `loose`, each with and without `--video --style wipe --aspect 9:16` | 18 files equal. The stills are 27c57e67… and 6691c6d4…, the strict clip is 7c8c5f5f… |
| match_4 with `--video --style fade --aspect original` | 5 files equal |
| match_5 and wall_2 in `reshot`, wall_1 in `loose` | 12 files equal |
| mismatch_3 | exit 2 with the same message |
| `metrics.json` of the first and third rows' seven runs | equal but for the random `id` |

For the four commands of the first row and for the refusal, the text on stderr is also equal once the time, the id and the folder are masked; so is stdout for the four. I did not compare `metrics.json` of the fade run.

### Acceptance of part 4

| Line | Result | Observed | Tier |
|---|---|---|---|
| The 82 checks pass; section R is added; at least four mutations applied | PASS | 102 of 102; 24 mutations applied | harness-tested |
| match_4 in `reshot`: 481, 0.79 px, 94, the two md5s | PASS | the same | real-pair-VERIFIED |
| match_4 in `loose`: 580, 1.4 px, 82 | PASS | the same | real-pair-VERIFIED |
| wall_1: 423 groove inliers, 1.18 px, `H.npy` 70a3dc5d… | PASS | the same, two runs | real-pair-VERIFIED |
| wall_2: 169 groove inliers, 1.41 px, `H.npy` e71db0a1… | PASS | the same, two runs | real-pair-VERIFIED |
| `--frame after`: the pixels of `after.png` equal the decoded source | PASS | 15ec05fc… and a8b70bf6…; equal on 8 more real pairs | real-pair-VERIFIED |
| BEFORE's real share about 79.0 % and 97.9 % | PASS | 79.14 % and 97.92 % | real-pair-VERIFIED |
| `wall_pairs.py` with the new arguments: 8 file md5s, 4 pixel md5s | PASS | 12 of 12 | real-pair-VERIFIED |
| `render-after --fit` from the tool's own fit gives the same | PASS | 12 of 12 | real-pair-VERIFIED |

Both wall runs repeat byte for byte in every file, the video included, and give the same bytes before and after decisions 28 and 29. The files of `--emit` repeat on match_4 and wall_1. The new mode reports 173 held-out inliers, 0.47 work px and confidence 99 on wall_1; 86, 0.56 and 92 on wall_2. Both pass. I looked at frames of both clips: the joints run straight across the seam, and no empty area shows.

### Acceptance of decisions 28 and 29

| Line | Result | Observed |
|---|---|---|
| A default run writes none of the three files; `--emit` leaves the stills' bytes | PASS | check 98; match_4 keeps its two md5s with `--emit` |
| The number of points equals `metrics.inliers` | PASS | match_4 481 (`loose` 580), wall_1 173, wall_2 strict 86, seven more pairs equal |
| `H` maps `points_b` onto `points_a` within the reported rmse | FAIL as worded | true where ECC gave no result; match_4 reads 1.31 against 0.79 (below) |
| `--dx` moves the still by that amount | PASS | 39.14 px for 0.02 of 1960 px on match_4; check 100 |
| A value outside the page's limits is refused | PASS | exit 2: `FAILED: --dx 0.06 is outside its limits in the reshot mode: -0.05 to 0.05.` |
| No option keeps the bytes | PASS | the table of byte identity |

Check 100 also gives all seven values at once: the stills equal, byte for byte, what the page's own path exports for the same values.

### What the contract got wrong

Decision 28 asks that `H` maps the points within the reported rmse. Stock Reveal takes `rmse_px` from the feature homography, then ECC refines `H` and the stills use the refined one. So the inliers sit further from the `H` that is written.

| Pair | Reported, work px | Under `H`, work px | ECC |
|---|---|---|---|
| match_4 | 0.79 | 1.31 | ran |
| match_1 | 0.74 | 0.95 | ran |
| match_5 | 0.67 | 0.81 | ran |
| match_3, mismatch_7, wall_2 strict | 1.0, 0.89, 1.2 | the same | gave no result |
| wall_1 in the new mode | 0.47 | 0.47 | skipped by the mode |

I kept the contract's shape: `H` is the homography the stills use. Check 98 asserts the clause on a synthetic pair and passes (0.64 against 0.64 px) only because ECC barely moves `H` there; it does not prove the clause. A studio test should compare the count, or the rmse only where `ecc_rho` is null. The alternative is to write the homography from before ECC; the page would then draw a warp the stills do not have.

### The floor on the held-out share (decision 21): 0.85

`tool_runs/calibrate_floor.py` ran the shipped fit on both wall pairs and 16 synthetic repaints; two of the 16, with faint relief, were refused. It then ran 16 scenes with AFTER bent by a known amount, 8 of them on the wall pairs.

| Population | Held-out share |
|---|---|
| Good: 2 wall pairs and 14 synthetic fits with plane error of 0.60 px or less | 0.925 to 1.0; the lowest is wall_2 |
| The same 16 fits moved by 3 px, eight directions | 0.143 to 0.786 |
| Moved by 4 px; by 6 px | up to 0.204; up to 0.022 |
| AFTER bent by 4 to 10 px, so no homography can be right: 6 synthetic fits, 7.6 to 54 px off | 0.290 to 0.696 |

The floor is the midpoint of 0.925 and 0.786, rounded to 0.85. Limits of this number:
- A fit moved by 2 px still reads 0.71 to 1.0. A scene bent by 2 px landed 2.87 px off, read 0.98 and passes. The floor catches errors of 3 px and more.
- wall_2 bent by 2 px and by 4 px reads 0.859 and 0.861 and passes. Its true error is unknown.
- The start alone is not a clean bad population. It reads 0 on both wall pairs and up to 1.0 on easy scenes, where the start already sat on the wall.
- A fit on the wrong plane reads 1.0. Only the polygon guards against that (check 88).

### Mutations applied

`tool_runs/mutate.py` changes one thing in a copy of `reveal.py` and runs a copy of the harness without section Q, which rewrites the model manifest. The unchanged copy is green.

| Check | Mutation | Seen |
|---|---|---|
| 83 | one value of `loose` changed | red |
| 84 | no check of the learned layer | red |
| 85 | no polygon means the whole frame | red |
| 86 | no black-hat; no second start | red; red (90 as well) |
| 87 | the stock fit put in the mode's place | red (88 and 96 as well) |
| 88 | the polygon ignored | red (90 and 92 as well) |
| 89 | the warp uses the inverse homography | 86 and 87 red, and the harness stopped before 89 |
| 90 | the floor of 30 groove inliers at 4 | red |
| 91 | auto-exposure left on; the mask 3 px too wide | red; red |
| 92 | the local-maximum penalty applied | red |
| 93 | exposure switched off through the job's values | red |
| 94 | the video takes the uncropped pair | red (95 as well) |
| 95 | the residual field dropped | red |
| 96 | `rmse_px` left in full px | red |
| 97 | no floor on the held-out share | red |
| 98 | points in work px; every match in place of the inliers | red; red |
| 99 | the mask not cropped, the crop 4 px off | red |
| 100 | the unset values reset; `--dx` read as a share of the slider | red; red |
| 101 | a value outside the limits clamped in silence | red |
| 102 | no guard for a fit without points | red |

No mutation has turned check 89 red by itself. The logs are `tool_runs/mutate_1.log` (checks 83 to 101) and `mutate_2.log` (the rest).

The first round showed two weak checks, now fixed. A refusal inside check 86, and a crash inside check 102, stopped the harness instead of turning the check red.

### Choices the design left open

| Point | What I built | Why |
|---|---|---|
| `inliers` and `rmse_px` in the new mode | the held-out windows that agree, and their rmse in work px | decision 20 scores on them, so the printed numbers give the confidence. The inlier map then shows 173 dots of 681 windows on wall_1; `matches.npz` holds all |
| `held_out.rmse_px` in `geometry.json` | full px (1.18), beside `rmse_px` in work px (0.47) | it goes with `within_3px`, which is in full px, and with the fit's log |
| Gate values of the new mode | `min_inliers` 12, corner shift 0.80 and area ratio 0.2 to 5.0, copied from `loose` | the start is matched under that profile. A floor of 30 would fail check 88's correct fit, which has 14 held-out windows |
| What triggers the second start | the two cases in which the script gave up: no match, or no homography | decision 19 |
| `--frame after` | writes no `before.jpg` or `after_aligned.jpg`; auto-exposure reads 0 in `metrics.json`; `--exposure` is ignored with an INFO line | the photo must stay as it is |
| `--subject` in an old mode | ignored with an INFO line | the rule `transitions.py` follows for an ignored camera |
| `H` with fine-tune values | the automatic fit; `crop` follows the fine-tuned still | the points belong to that fit; the values are in `metrics.json` |
| `crop` and the mask under `--frame after --emit` | those of the `before.jpg` a default run would write | the contract defines both on that file |

### The help lines of the new options

Copied from `reveal.py align --help`, unwrapped. They sit in one group titled "surface fit, frame, outputs and fine-tune", with the line "All off or unset by default."

```
--subject X,Y;X,Y;...  the subject's outline on the BEFORE photo, in its full-resolution pixels; --mode surface needs it
--frame {before,after} the photo that keeps its frame. after: writes after.png (the photo as it is), before_aligned.png and before_coverage.png (white where BEFORE has real pixels), without exposure matching
--emit                 also write geometry.json (the inlier points, the homography, the crop), change_mask.png and before_full.jpg
--dx N                 fine-tune: move AFTER right (negative: left), as a share of BEFORE's width; -0.05 to 0.05 (loose: -0.15 to 0.15)
--dy N                 fine-tune: move AFTER down (negative: up), as a share of BEFORE's height; -0.05 to 0.05 (loose: -0.15 to 0.15)
--rot N                fine-tune: turn AFTER clockwise (negative: the other way), in degrees; -3 to 3 (loose: -15 to 15)
--scale N              fine-tune: resize AFTER about the centre, as a factor (1 leaves it); 0.94 to 1.06 (loose: 0.7 to 1.3)
--kh N                 fine-tune: lean AFTER sideways, as a share of the slider (positive: the right side gets smaller); -1 to 1
--kv N                 fine-tune: lean AFTER back or forward, as a share of the slider (positive: the bottom gets smaller); -1 to 1
--exposure N           match AFTER's light to BEFORE's, strength in percent; unset: the alignment decides; 0 to 100
```

`--mode` now offers `reshot`, `loose` and `surface`. The new mode has the limits of `reshot`. An exposure of 70 that the alignment chose stays unless `--exposure` is given.

### `geometry.json` of the two pairs asked for

The files are `tool_runs/emit_match_4_reshot/geometry.json` and `tool_runs/emit_wall_1/geometry.json`. Two points of each list are shown.

```
match_4, reshot: {"method": "sift", "inliers": 481, "rmse_px": 0.79, "passed": true, "mode": "reshot", "frame": "before",
 "size_a": [1960, 2450], "size_b": [2149, 2686], "crop": [13, 6, 1938, 2428],
 "H": [[0.934593717722342, 0.018290381776180097, -42.174384965449875], [-0.0024865448073506783, 0.942537011912194, -17.187519716533394], [2.6975371770497052e-06, 8.753643231093646e-06, 1.0]],
 "points_a": [[1950.346, 1225.287], [1950.092, 1663.313], … 481], "points_b": [[2143.137, 1348.416], [2141.113, 1825.675], … 481],
 "full_scale": 0.9795918367346939, "held_out": null}
wall_1, surface: {"method": "surface", "inliers": 173, "rmse_px": 0.47, "passed": true, "mode": "surface", "frame": "before",
 "size_a": [4032, 3024], "size_b": [3024, 4032], "crop": [923, 100, 2686, 2916],
 "H": [[0.6560912831579702, -0.10793365064832264, 913.5495124690797], [-0.0940822429742665, 0.7196138118540686, 88.36228721155462], [-6.421581049960418e-05, -4.228543746819709e-05, 1.0]],
 "points_a": [[1208.0, 1128.0], [1528.0, 1128.0], … 173], "points_b": [[508.843, 1370.569], [892.84, 1379.362], … 173],
 "full_scale": 0.5952380952380952, "held_out": {"n": 174, "within_3px": 173, "rmse_px": 1.18}}
```

New files the tool can write, all listed under `exports` in `metrics.json`: `H.npy` and `matches.npz` (the new mode), `after.png`, `before_aligned.png` and `before_coverage.png` (`--frame after`), `geometry.json`, `change_mask.png` and `before_full.jpg` (`--emit`). In the new mode `metrics` gains one key, `surface`.

### `wall_pairs.py`

- New arguments: `--before`, `--after`, `--wall`, `--win45`, `--keep` (repeatable), `--strip`, `--progress`. The pair tag is optional; arguments are laid over a tag's constants. Its own `fit` is unchanged and does not call the port.
- `--fit DIR` was already there, so decision 24 needed no new option in the script.
- `--keep` adds a `keep` row to `render.json` with a yes or no per crop. With no box the keys are the old ones.
- `--progress` prints 10 lines for a fit and 49 for a `render-after` with its three clips.
- The proof (`tool_runs/wall_script.sh`, `.py`): `fit.json` and `verify.json` equal the record too. `render` gives the same clips as the script before my edit.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `reveal.py:185` | `MODES["surface"]` | every number of the mode |
| `reveal.py:1213-1500` | the section "Surface fit" | `parse_subject`, `surface_ready`, `surface_fit`, `surface_confidence`, `surface_metrics` |
| `reveal.py:1581` | the branch in `run_alignment` | outside the ladder; `_h_sane` judges the result |
| `reveal.py:1773-1890` | `export_fit`, `export_geometry`, `export_after_frame`, `covered_pair` | the new files |
| `reveal.py:2053`, `:2177` | `tune_given`; the refusal in `_post_job` | the page's limits; HTTP 400 |
| `reveal.py:3013`, `:3099` | `TUNE_HELP`, the argument group | the options |
| `harness.py:921-1561` | section R | checks 83 to 102; the learned block starts at `:1438` |
| `scripts/research/wall_pairs.py:778`, `:415`, `:82` | `given_pair`, `keep_rows`, `tick` | the arguments, the keep row, the progress line |
| `tool_baseline/compare.sh`, `tool_runs/accept.py`, `wall_script.py`, `mutate.py`, `calibrate_floor.py` | the proofs | each can be run again |

Lines: `reveal.py` +583 −15, `harness.py` +643, `wall_pairs.py` +106 −6. The design's estimate for the mode and the export was 300 to 350; decisions 28 and 29 account for about 150 of the rest.

### First-fire watch

| Line in the log | Healthy value |
|---|---|
| `surface fit: the photos share too little to start from; SECOND START from AFTER centred in BEFORE` | absent on wall_1 and wall_2, which say `start from the photos` with 44 and 112 inliers |
| `surface fit: scale 1.0, window 160: N of M held-out windows within 3 px` | 173 of 174 and 86 of 93 |
| `--exposure recolours the AFTER photo; ignored under --frame after` and `--subject is read by --mode surface only; ignored` | absent unless the caller passes both |

### Documents to sync

- `HANDOFF.md`: section 2a (the third mode), section 6 (a row per decision below), section 7 (102 checks, section R), section 11 (the AFTER frame as an option against invariant 3; the default is unchanged), section 10 (the harness time).
- `conventions/architecture.md`: a new row "Surface fit" and new line anchors. `conventions/testing.md`: the count and the letter R. `conventions/contracts.md`: the CLI options, the third `MODES` key, `metrics.surface`, the files above, HTTP 400 for the mode. Its two mentions of `reveal_<aspect>.mp4` are wrong; the tool writes `transition.mp4`.
- `fixtures/MANIFEST.md`: wall_1 is not refused by strict. It exits 0 with `passed: false`, 26 inliers, 1.18 px and confidence 40 (run again today). wall_2's method in strict is `learned`, not `sift`.
- Plan rows E1 and E4, backlog T122, T123 and T125, `STUDIO.md` section 14, `AGENTS.md` (82 checks, the wall time), the skill's gate table, `README.md` (the options).
- DECISIONS: (a) the mode's score has no local-maximum penalty, since the penalty scored a correct fit 45; (b) the floor of 0.85 with its two populations; (c) `--frame after`. Each with `[revert: a clean revert; off by default]`.

Nothing on the permanently-out list was crossed: no pixel-similarity term, no dense or masked flow, no download, no weights written, no new dependency.

### Constraints discovered

- Window sizes and thresholds are absolute px. They were measured on photos 4032 px and 2000 px wide; other sizes are UNVERIFIED.
- Check 86 rests on one scene. With the same faint joints and another relief (seeds 6 and 7), the mode takes the second start and refuses, with 28 and 21 groove inliers against the floor of 30.
- `export_geometry` runs outside the job's error handling, as the default stills do. An unexpected failure there is a traceback and exit 1.

### Confidence: 92%

High on byte identity, the two fits and the script's proof, which are md5s. Lower on how the floor carries to other surfaces: both real pairs show one wall.

### Gaps

- **The residual field under `--frame after`** is harness-tested only (check 95). None of the eight real pairs I ran in the old modes kept a field.
- **Real surfaces.** Brick, plaster, wood and curved walls are UNVERIFIED, as is an exactly periodic wall that slips by one block.
- **DNG and ARW** did not run. HEIC did (match_1, fabra_17, fabra_45).
- **Not run:** Gate 3 (another builder is editing the package), a server beyond the harness's own, another machine or library version, and a cold read of this report.
- **`VERSION` stays 1.5.0.** The bump touches a file I do not own, and `HANDOFF.md` section 10 asks for one per shipped change.
- **Exit codes of `wall_pairs.py`.** A refusal there still exits 1; `reveal.py` and `loop_seq.py` exit 2. The studio's runner may read that.
- **Tool failures.** One zsh script lacked its execute bit; a mutation round was stopped and rerun after I found the two weak checks. Nothing was deleted.
