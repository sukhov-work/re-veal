---
reader: the main thread of the 2026-12-26 session, then a cold session
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_review_tool.md (gitignored). Its author is the review subagent of the slice (Fable 5.2, read-only). Its brief is briefs/w5a_review_tool.md. The evidence stays beside the original: review_tool/. For the record: it judges commit 8a82c97; the fix round answered it in commit 29ffc56. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the review subagent R1 (Fable 5.2), read-only on the repository. It judged commit 8a82c97 (reveal.py, harness.py, scripts/research/wall_pairs.py) against c_design.md part 4, HANDOFF.md and conventions/testing.md. Its scripts and logs are in review_tool/ beside this file. -->

## Findings: review of the slice of `reveal.py` (commit 8a82c97)

Verdict: the slice holds. The default path gives the same bytes as before the commit on every path I drove, and nothing on the permanently-out list was crossed. Of 16 findings one is MAJOR, six are MINOR and nine are NIT.

Asked of the main thread:
- Decide on the MAJOR finding: `align` can overwrite a source photo when `--out` is the photos' folder. The hole predates the commit; the commit adds the name `after.png` to it.
- Fix or file the three refusals that name the wrong cause (findings 2, 3 and 9).
- Append one dated line about what the floor of 0.85 separates end to end (finding 4). The floor itself stays.

Open question: where the floor of 12 held-out windows comes from (finding 5). The main thread answers it from a source or asks the owner.

Terms. The *held-out windows* are the quarter of the matched windows that no fit uses. The *held-out share* is the part of them within 3 px of the fit. *Plane error* is the largest miss at the subject's corners, in BEFORE px. The *second start* is AFTER centred and scaled into BEFORE. *Work px* are pixels of the 1600 px copy; *full px* are pixels of the photo.

### Findings, ranked

1. `[MAJOR] reveal.py:3033, 1869 — a run into the photos' folder replaces a source photo`
   - Impact: invariant 2 (originals are never modified) fails for `--out` equal to the folder of a photo named like an output. Under `--frame after` that name is `after.png`.
   - Evidence: `align before.png after.png --out <their folder> --frame after` exits 0 and the source `after.png` has new bytes (sha256 356edca1… to c7946641…). Its pixels stayed equal for this 8-bit sRGB file. `cmd_align` compares no output path with its inputs. The same run on the tool before the commit replaces `before.jpg` with the cropped still (1200×900 to 1186×882), so the mechanism is older than the commit. The studio's argv writes into `<job>/align/<mode>.part` (`studio/src/reveal_studio/runner/argv_align.py:120`), a folder that holds no source photo.
   - Fix: before the first write, refuse with exit 2 when a file this run can write resolves to either input. One guard covers the old and the new names.
   - verifiedBy: computed (`review_tool/surface_probes.log` part 4; the old tool in `surface_probes_out/same_folder_old`).

2. `[MINOR] reveal.py:460-464, 1300-1305, 1409 — a learned matcher that fails at run time is blamed on the pair`
   - Impact: `_match_learned` turns every exception into `None`. The mode reads `None` as "the photos share too little", takes the second start, and refuses for want of common relief. A damaged weights file of the right size would end the same way [INFERRED]: the manifest test compares sizes only (`:400-412`). Decision 18 of the design wants the installation and the pair kept apart.
   - Evidence: with `_learned_models` raising, `surface_fit` logs `learned matcher unavailable`, then `SECOND START`, then refuses with "Could not find enough common relief … Check that the outline holds the same surface in both" (0.1 s).
   - Fix: in the mode, let a matcher exception become an `AlignError` that names the matcher and `./setup.sh --learned`. Keep "no match" as the only trigger of the second start. Add a harness check that monkeypatches `_learned_models`.
   - verifiedBy: computed (`surface_probes.log` part 3).

3. `[MINOR] reveal.py:1348-1349, 1429-1433 — a small subject or a small photo is always refused, and the message blames the relief`
   - Impact: the window grid is in absolute px. A subject of 700×500 px in a 2000×1500 photo is refused as "too faint or too regular to place the photo exactly (8 usable windows)". So is the whole pair at 1000×750 (4 usable windows). The relief is the one that fits at full size with 0.37 px plane error. Neither `--help` nor `HANDOFF.md` section 2a states a size.
   - Evidence: five runs on the scene of harness check 87. The 860×740 px subject of check 88 fits with 14 held-out windows, so the limit lies between those sizes on this relief. Backlog row T141 already says the sizes are absolute px and other widths are unverified. These runs add the refusal and its wrong reason.
   - Fix: count the grid positions inside the subject first; with fewer than `surface_min_windows`, refuse with a message that names the size. State the limit in the help line of `--subject`. Add a check with a 400×300 px outline, and the two sizes to T141.
   - verifiedBy: computed (`surface_probes.log` parts 1 and 2).

4. `[MINOR] reveal.py:201-203 — the "bad" population behind the floor of 0.85 cannot come out of the tool`
   - Impact: the records say the floor sits between good fits (0.925 to 1.0) and "the same fits moved by 3 px" (0.786 at most). A moved fit is the tool's own homography shifted after the fit and judged at the 3 px threshold. The tool never reports such a homography. A shift equal to the threshold leaves about half of the windows inside it: the 16 good fits read 0.143 to 0.786. The 0.786 is 11 of 14 windows of the smallest scene; the next highest reading is 0.744.
   - Evidence: `tool_runs/calibrate_floor.py:18-21, 32-33` and `calibrate_floor.jsonl`. The end-to-end population in the same file (AFTER bent, the whole fit rerun) reads as follows. Bent by 6 or 10 px: 0.290 to 0.698 in 8 runs, all fail. Bent by 4 px: 0.478 to 0.861 in 4 runs, and `wall_2` at 0.861 passes. Bent by 2 px: 0.859 to 0.980 in 4 runs, all pass. With 79 to 93 held-out windows one standard error of a share near 0.9 is 0.03.
   - Fix: keep 0.85. The sixth DECISIONS line of 2026-12-26 already says the bad population "is made on purpose" and gives the two `wall_2` readings. It lacks the ranges for bends of 4, 6 and 10 px. Append a dated line with them, and correct the comment at `reveal.py:201`. The builder's sentence "the floor catches errors of 3 px and more" (`c_tool_build.md:103`) should not be copied further.
   - verifiedBy: source and computed from the builder's file.

5. `[MINOR] reveal.py:186 — the floor of 12 agreeing held-out windows has no derivation`
   - Impact: `min_inliers` 12 was copied from `loose`, where it counts feature inliers. The builder kept it because 30 "would fail check 88's correct fit, which has 14" (`c_tool_build.md:145`). A threshold set so that a test scene passes is the case `AGENTS.md` asks to derive or ask. At 14 windows the share moves in steps of 0.07.
   - Evidence: `calibrate_floor.jsonl`: every good fit has 49 to 173 agreeing held-out windows except `two_walls` with 14. `HANDOFF.md` section 2a states the 12 as a fact; no DECISIONS line gives its source.
   - Fix: a dated line with the source, or the owner's answer. If 12 stays, say that it is the smallest count seen on a correct fit, less two.
   - verifiedBy: source.

6. `[MINOR] harness.py:1324 — check 98 asserts a clause that is false on real pairs`
   - Impact: `rms_h <= rep98 + 0.05` says the points sit within the reported rmse under `H`. It holds on the synthetic pair (0.64 against 0.64) because ECC barely moves `H` there. On `match_4` my run reads 1.31 work px under `H` against 0.79 reported. The shape is "an absolute the current value already satisfies".
   - Evidence: `review_tool/m4_emit/geometry.json`; `HANDOFF.md` section 11 already records the 1.31.
   - Fix: drop the clause, or assert it only when `ecc_rho` is null. The 5 px bound against the true homography in the same check stays.
   - verifiedBy: observed (real pair) and source.

7. `[MINOR] harness.py section R — four refusals of the new mode have no check`
   - Impact: "The subject polygon lies outside the BEFORE photo", "too faint or too regular", "gave no consistent fit" and the sanity gate of the branch ("bends the AFTER photo out of shape", `reveal.py:1584`) are never asserted. `AGENTS.md` lists unexercised optional code as a recurring cost.
   - Evidence: searching `harness.py` for "lies outside", "too faint" and "bends the AFTER" gives 0 hits; each phrase gives 1 hit in `reveal.py`, so the search can match. My probes reached the first two.
   - Fix: one check with an outline outside the photo and a 400×300 px outline; one with `_h_sane` monkeypatched to refuse.
   - verifiedBy: source.

8. `[NIT] harness.py:1469-1471, 1195, 1301 — a failing run stops the harness instead of turning its check red`. When the run of check 87 exits 2, `metrics.json` is absent and the next line raises. Checks 96, 88, 92, 89, 90 and 97 then never report. `tool_runs/mutate_2.log` line 6 shows it: a `FileNotFoundError` on `r87/metrics.json` after 90 checks. Fix: read the files only when `rc_ == 0`. verifiedBy: source and the builder's log.

9. `[NIT] reveal.py:1250-1256 — a collinear outline passes the mask test`. `fillPoly` draws its edge: an outline on one line sets 1,601 px. The run then refuses 4.7 s later for "common relief". Fix: refuse an outline whose `cv2.contourArea` is 0 with the polygon message. verifiedBy: computed.

10. `[NIT] harness.py:1529 — check 87 covers check 89 for every defect but one kind`. The scene of 89 is the scene of 87 made easier. Only a defect that depends on shared appearance can turn 89 red first. I tried one: the fit keeps only the part of the subject where the photos differ (blurred difference above 16 levels). The scene of 89 is then refused. The scenes of 86, 87 and 88 still fit (0.63, 0.33 and 0.27 px), and the scene of 97 still fails on the share alone. One scene of check 90 changes too: it is no longer refused. So this mutation turns 89 and 90 red, and no mutation that only 89 sees is known. Backlog row T142 stays open; its second option (say in the check that 86 and 87 cover it) fits these numbers. Fix: take that option. I ran the mutation on the harness's scene makers, outside the harness. Part 5 of `surface_probes.log` used a wrong threshold; `mutation_89.log` replaces it. verifiedBy: computed (`review_tool/mutation_89.log`).

11. `[NIT] harness.py:1521-1524 — two weak clauses in check 92`. The equality with `confidence_score` holds only while every held-out window of that scene agrees. The name list sees four fragments (`ssim`, `peri`, `local_max`, `sharp`) and no other pixel measure. The three-argument signature of `surface_confidence` is the stronger proof. Fix: compare with `confidence_score` times the share, and assert the signature. verifiedBy: source.

12. `[NIT] harness.py:1440 — the skip line is loud, the summary is silent`. Without the learned matcher the line prints "86-90, 92, 96-97 SKIPPED: the surface mode was NOT exercised". The last line and the exit code then show no skip, as in section Q. `tool_runs/mutate_1.log` lines 17 and 18 show the cost: two mutations of the fit read green in runs of 88 checks, where that block did not run. Fix: add the skipped count to the last line. verifiedBy: source and the builder's log.

13. `[NIT] reveal.py:1812 — one key name, two units, in geometry.json`. `rmse_px` is in work px and `held_out.rmse_px` in full px (0.47 and 1.18 on `wall_1`). `conventions/contracts.md` says so; `metrics.json` already uses the name `held_rmse_full_px`. Fix: give the inner key that name, or keep the sentence in `contracts.md` as the only guard. verifiedBy: observed.

14. `[NIT] reveal.py:3040-3044 — --exposure under --frame after skips the limits`. The value is dropped before `tune_given` runs, so `--exposure 150 --frame after` is ignored with an INFO line where `--exposure 150` alone is refused. Fix: check the limits before dropping the value. verifiedBy: source.

15. `[NIT] reveal.py:2177-2183 — the HTTP 400 names a command-line option`. The body says `--subject "x,y;…"`, which an upload cannot send. Fix: say that the mode runs from the command line only. verifiedBy: source.

16. `[NIT] HANDOFF.md section 11, the row of the mode — one departure is recorded, two more are silent`. The mode matches by correlation on the changed subject. Decision 17 (photometric stages never see the changed subject) and decision 1 (pixel metrics on the periphery only) therefore hold for the stock ladder only. The owner ruled the mode in knowing this. Fix: add one sentence to the row. verifiedBy: source.

### Verdict per numbered item of the brief

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | The default path | PASS | Every shared hunk read: `_estimate_h`, `_estimate_similarity` and `estimate_alignment` only collect the inlier mask (`reveal.py:507-537, 673-685, 766`); `run_alignment` adds one condition that is true unless `--frame after` (`:1657-1658`); `_render_pair` stores the crop (`:1728-1729`); `export_video` takes the stills when `pair` is `None` (`:1911`); `_post_job` changes only for the mode name `surface` (`:2177`); the page's HTML has no hunk. Then 8 of 8 scenarios gave equal files, metrics and messages on the tool before and after the commit (below). `match_4` with `--emit`: sift, 481, 0.79 px, 94, stills 27c57e67… and 6691c6d4… |
| 2 | The permanently-out list and the invariants | PASS, except invariant 2: FAIL for one invocation (finding 1) | No term of pixel similarity: `surface_confidence(held_inliers, held_windows, rmse)` at `:1469-1477`. No flow applied to pixels in the mode (`residual_mode: off`, `:189`); `--frame after` carries the existing low-order field only (`:1842-1848`). Every matcher call goes through `_learned_models`, which refuses without the manifest (`:436-443`); the added lines name no network or model API (0 hits for `torch`, `kornia`, `urllib`, `socket`, `requests`, `download`, `from_pretrained` or an import; the same search hits 66 lines of the whole file). The refusal is loud: exit 2, `./setup.sh --learned`, harness 84. `serve` is unchanged. One file, no new import |
| 3 | The mode | PASS on the port and the refusals' loudness; CONTESTED on the floor's derivation and on three messages (findings 2 to 5 and 9) | Against `wall_pairs.py:156-270` the port differs in four places: no `skip` polygons, `AlignError` for `SystemExit`, the second start, the sanity gate. A subject that fills the frame: harness 86 fits at 0.60 px from the second start; the builder's two other reliefs of that scene are refused (`calibrate_floor.jsonl`, `full_35 relief 6` and `7`). Photos of two shapes: `wall_1` is 4032×3024 against 3024×4032 and fits. `AFTER` at half size fits at 0.75 px. A file turned by 90 degrees without EXIF is refused. An outline 65,536 px outside is refused, so `fillPoly` does not wrap. An outline with 42 corners does not carry two different walls past the groove floor (14 inliers against 30) |
| 4 | `--frame after`, `--emit`, the fine-tune inputs | PASS, with findings 13 and 14 | The mask is set where BEFORE's sample lies inside its pixel grid (`:1851`), under 1 px conservative; harness 91 reads a stray band of 0.02 px. Fine-tune values reach the AFTER frame through `manual_matrix @ H_full` (`:1835`). `geometry.json` of `match_4`: 481 points inside both photos' sizes, crop equal to `before.jpg`'s size (1938×2428), `before_full.jpg` 1920×2400 at the stated 0.9796. The video's rectangle is `covered_pair` (`:1877-1885`), which refuses when BEFORE leaves a hole inside it (harness 94 and 95). Limits per mode: `MODES["surface"]` sets no `tune_` key, so the mode takes `reshot`'s limits. All 42 limits, typed back as `--help` prints them, are accepted |
| 5 | Harness section R | PASS: 19 of the 20 checks were shown red; 89 was not. Weak spots: findings 6, 7, 8, 10, 11, 12 | `tool_runs/mutate_1.log` and `mutate_2.log` hold 24 rows "RED as named" (23 distinct mutations) over 19 of the 20 checks; the row for 89 stopped the harness. I read each check and reran none of those mutations. 83 pins constants and key sets; 93 compares two runs of one tree. Neither compares with bytes from before the commit, which the harness cannot hold |
| 6 | The builder's open choices | 7 PASS, 1 CONTESTED (table below) | |
| 7 | Refutation of my own verdict | Two attempts, neither refuted it | Below |

### The paths the builder's nine commands did not take

`review_tool/default_path.py` loads `reveal.py` from `git show 8a82c97^` and the current file, with the same weights, and compares files by md5, metrics and messages.

| Scenario | Result |
|---|---|
| The page's functions, a kept residual field, seven tune values, five exports (every aspect, both styles) | equal; 5 distinct videos |
| The page's functions in `loose`, tuned, two exports | equal |
| A refusal on two noise photos; an unknown mode name | equal |
| The command line with a kept residual field and `16:9 fade`; in `loose` with `4:5 wipe`; a refusal; a missing photo | equal |

The kept residual field is the path the builder named as never taken on a real pair. Here it is synthetic (the harness's lens-distortion pair, `residual: true`), so the tier is harness-tested.

### The builder's open choices

| Choice | Verdict | Reason |
|---|---|---|
| `inliers` and `rmse_px` count the agreeing held-out windows | PASS | the score reads exactly them (`:1458-1477`); `contracts.md` states it. The inlier map then shows a quarter of the windows |
| `held_out.rmse_px` in full px | PASS | it goes with `within_3px`; finding 13 on the name |
| Corner shift 0.80 and area ratio 0.2 to 5.0, from `loose` | PASS | a close-up AFTER can need them [INFERRED]. `wall_1` does not: its fit reads 0.18 and 0.98 and passes the strict gates (computed) |
| `min_inliers` 12, from `loose` | CONTESTED | finding 5 |
| The second start runs on no match or no homography | PASS, harness-tested only | five synthetic fits from that start land 0.60 px off or less; starts of 7 to 20 inliers still converge (`calibrate_floor.jsonl`). No real pair took it, and harness 86 holds one scene of three tried |
| `--frame after` writes no default stills, no auto-exposure | PASS | the photo stays as it is; harness 91 pins that auto-exposure would have fired |
| `--subject` ignored with an INFO line in an old mode | PASS | the studio passes one argv shape for every mode |
| `H` is the automatic fit; `crop` follows the fine-tuned still; under `--frame after` both describe the default `before.jpg` | PASS | correct and documented in `contracts.md`. A reader that warps by `H` gets the still without the fine-tune, and under `--frame after` the crop names a file that run did not write; a key `tuned` in `geometry.json` would say so |

### The permanently-out list

Nothing crossed. LoFTR, MPS, a settings file and `xfade` are untouched. No dense or masked flow reaches pixels. No pixel-similarity term enters a score. No download at run time. The smooth field stays in `wall_pairs.py`, as the owner answered.

### The refutation attempts

- "A default path the builder did not run moved." Tried with the eight scenarios above. Not refuted.
- "The mode scores on pixel similarity, since its windows are matched by correlation." The correlation picks correspondences, as the ratio test does for SIFT. `passed` and `confidence` read counts and reprojection error only; the correlation score is saved in `matches.npz` and enters no metric. Not refuted. The unrecorded departure from decisions 1 and 17 is finding 16.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `reveal.py:3031-3081` | `cmd_align` | the new options; no guard between `--out` and the inputs |
| `reveal.py:1291-1309` | `_surface_seed` | the start and the second start |
| `reveal.py:1380-1455` | `surface_fit` | the port; the refusals |
| `reveal.py:1469-1498` | `surface_confidence`, `surface_metrics` | the score and `passed` |
| `reveal.py:1826-1885` | `_before_on_after`, `export_after_frame`, `covered_pair` | the AFTER frame |
| `harness.py:921-1561` | section R | checks 83 to 102 |
| `review_tool/default_path.py`, `.log` | — | the tool before and after the commit, 8 scenarios |
| `review_tool/surface_probes.py`, `.log` | — | outlines, sizes, a failing matcher, the photos' folder |
| `review_tool/mutation_89.py`, `.log` | — | the mutation for check 89 |
| `review_tool/outline_probe.py`, `.log` | — | a 42-corner outline on the scenes of checks 87 and 90 |
| `review_tool/m4_emit/` | — | `match_4` with `--emit` on the current tree |

### Constraints discovered

- The mode needs a subject between 700×500 and 860×740 px at the least, on the harness's relief. Real surfaces are UNVERIFIED.
- The held-out share cannot see a wrong plane or a slip by one block: both read 1.0. The builder says so; only the outline guards the plane.
- `scripts/research/chain_luma.py:101` and `wall_pairs.py:119` call the changed functions with the old arguments; both still fit the new signatures.

### Confidence: 88%

High on the default path (source, 8 comparisons, the roster pair). Lower on the mode's behaviour off the two wall pairs: my probes are synthetic.

### Gaps

- **`harness.py` was not run by me.** No finding needed it. The count of 102 comes from the builder's log and the main thread's two runs. `reveal.py check` and the transitions gates were not run either.
- **The mutation for check 89 ran outside the harness**, on the scenes of checks 86 to 90 and 97. Checks 92 and 96 under it are [INFERRED] unchanged.
- **Real pairs.** I ran `match_4` only. The `wall_1` and `wall_2` fits and their md5s are the builder's; I checked `wall_1`'s `geometry.json` from his file. No real pair has taken the second start or kept a residual field under `--frame after`.
- **Not exercised:** a real HTTP round trip (I called the functions the routes call and read the routes), DNG and ARW, photos other than 2000 px and 4032 px wide, `wall_pairs.py` (its diff was read, not run).
- **Tool failures.** The advisor tool timed out on its first call, so no second opinion preceded the probes. Its second call, after this report was written, led to corrections in findings 10 and 12 and in the table of verdicts. Two shell globs failed and were rerun. No cold read of this report by a second reader was made.
