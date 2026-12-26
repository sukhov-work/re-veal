---
reader: the main thread that commits the fix round, then a cold session
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_tool_fixes.md (gitignored). Its author is the builder of the tool's fix round (Opus 5.6). Its brief is briefs/w6a_tool_fix.md. The evidence stays beside the original: tool_fix/. For the record: the code is in commit 29ffc56, and the main thread checked match_4 and the harness itself. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the fix-round builder (Opus 5.6). It edited reveal.py and harness.py, and wrote tool_fix/ beside this file and the folder after3 in tool_baseline/. Nothing was committed. -->

## Findings: the fix round of the slice of `reveal.py`

Verdict: `align` now refuses, before it writes anything, a run whose output would replace one of its two photos. The three refusals that named the wrong cause are fixed, and so are the false clause of check 98 and the four refusals without a check. The default path gives the same bytes. The harness has 108 checks, all green in 118 s.

Asked of the main thread:
- Decide how the studio shows the new sentence "The subject is too small for the surface mode". Today it reads `failed`, because `REFUSALS` in `registry/align.py` does not list it. The other new sentences are not the pair's fault, so `failed` is right for them.
- Record the review's numbers on the floor of 0.85 and on the floor of 12 (section "The two floors").
- Sync the documents listed near the end. I touched none of them.
- File what I found and did not fix (section "Found, not fixed").

Reversal: a clean revert of the commit. Nothing here adds an option, a mode or a default. The two files as they were are in `tool_fix/src/`.

Terms. The *guard* is the new test that compares a run's output files with its two photos. A *match window* is one square of the grid the surface mode compares between the photos. The *second start* is AFTER centred and scaled into BEFORE, used when the photos share nothing to start from. The *self-test pair* is the synthetic pair `reveal.py warmup` proves the matcher on. The *held-out share* is the part of the windows kept out of the fit that lie within 3 px of it.

### What was fixed

Finding numbers are those of `c_review_tool.md`.

| Finding | State | Where | Check |
|---|---|---|---|
| 1 MAJOR, a source photo overwritten | FIXED | `keep_originals` and `align_files`, `reveal.py:3077-3107` | 103, 104 |
| 2, a failing matcher blamed on the pair | FIXED | `_surface_match`, `reveal.py:1327` | 108 |
| 3, a small subject or photo blamed on its relief | FIXED | `_subject_size`, `reveal.py:1274` | 107 |
| 4, how the floor of 0.85 was found | NOT CHANGED, by the brief | numbers below | — |
| 5, the floor of 12 has no source | NOT CHANGED, by the brief | numbers below | — |
| 6, the false clause of check 98 | FIXED | `harness.py:1304`, `:1330` | 98 |
| 7, four refusals without a check | FIXED | `harness.py:1572`, `:1607`, `:1639` | 105, 106, 107 |
| 8, a failing run stops the harness | FIXED for check 87's run; NOT for the runs of 91, 98 and 100, whose files later checks read (about 60 lines each to guard) | `harness.py:1711` | 96 |
| 9, an outline on one line accepted | FIXED | `_subject_mask`, `reveal.py:1257` | 107 |
| 10, check 89 never red by itself | FIXED as a note at the check | `harness.py:1776` | 89 |
| 11, two weak clauses in check 92 | FIXED | `harness.py:1760` | 92 |
| 12, the summary hides skipped checks | FIXED | `harness.py:818`, `:1683`, `:1815` | — |
| 13, one key name with two units | NOT FIXED | the studio reads `held_out.rmse_px` (`views/align.py`, two acceptance tests); a rename is a contract change | — |
| 14, `--exposure 150 --frame after` accepted | FIXED | `cmd_align`, `reveal.py:3115` | 101 |
| 15, the HTTP 400 names an option | FIXED | `_post_job`, `reveal.py:2228` | 85 |
| 16, a sentence missing in `HANDOFF.md` | NOT FIXED | not my file; listed under the documents | — |

**The guard.** It runs first in `cmd_align`, before the output folder is made.
- It compares only the names this run's options will write. A photo named `after.png` in the output folder still runs without `--frame after`.
- It uses `samefile`, so it also sees a link in either direction and `BEFORE.JPG` typed for `before.jpg`.
- Check 103 tries every name in all 24 sets of mode, frame, `--emit` and `--video`, as either photo: 392 runs, all refused with the file untouched. Check 104 pins the list of names to the files that five runs really wrote.
- On copies of `match_4` and `mismatch_7` the source hashes stay equal after the refusal (`tool_fix/real_refusals.log`).

**The page's job folders cannot collide.** Each upload gets a new folder with a random 16-digit name. The photos are written there as `input_before.<ext>` and `input_after.<ext>`, copies of the uploaded bytes. No output name starts with `input_`, and check 104 pins that. The guard therefore sits in the command line only.

**The failing matcher.** The review proposed that any error in the matcher become a refusal. That would be wrong: the detector also raises an error on a picture without a single keypoint, such as a blank one (`tool_fix/blank_pictures.py`: 4 of 6 pairs of blank, noisy or tiny pictures). So when the matcher finds nothing, the surface mode now runs it on the self-test pair. If that fails too, the matcher is the cause. `_match_learned` is unchanged, so the strict and the loose mode still go on without it.

**The size test.** Each of the three window levels must hold 12 windows, in two rows and two columns or more. The later stage already refused fewer than 12 windows, and a single row cannot fix a homography. So the test refuses nothing that could pass. A square outline of 720 px was accepted at 40 of 40 random positions, one of 640 px at 17 to 24 of 40, one of 600 px at none.

### The new sentences

No help line and no option changed: `align --help` before and after is the same 46 lines. The four openings the studio matches are unchanged.

| Sentence begins | Before | In the studio today |
|---|---|---|
| "This run would write over the BEFORE photo: <file>. Choose another --out folder." (or AFTER) | the run went on | `failed`, right |
| "The learned matcher failed its self-test, so the surface mode cannot run; the photos are not the cause. Run ./setup.sh --learned to repair it. If that fails, delete the folder models/hub and run it again." | "Could not find enough common relief" | `failed`, right |
| "The subject is too small for the surface mode: its outline spans 700 x 500 px of a 4032 x 3024 px BEFORE photo. It holds 6 match windows of 320 px (3 across, 2 down); the fit needs 12, …" | "too faint or too regular", or "gave no consistent fit" for a low band | `failed`; it read `refused` before |
| "The subject polygon has no area: its points lie on one line. Give the corners in order around the subject." | "Could not find enough common relief" | `failed`, right |
| HTTP 400: "The surface mode runs from the command line only: reveal.py align --mode surface" | the text about `--subject` | not read |

### Gates on the final tree

`reveal.py` 72869ec02b0cf5ceb9f730205c70293e, `harness.py` 1181d10aef8886d95493e25668f61154. The baseline is the builder's final log: 102 of 102 on the same md5s I started from.

| Gate | Result |
|---|---|
| Gate 0, `py_compile` of the four tool files | OK |
| `harness.py`, whole and alone under `caffeinate -i` | 108 passed, 0 failed, 118 s (`tool_fix/harness_final.log`) |
| `reveal.py check` | all OK, exit 0 |
| `transitions_harness.py` | 54 passed, 0 failed (`tool_fix/transitions_final.log`) |
| `transitions.py check` | all OK, exit 0 |

### Roster and byte identity (real-pair-VERIFIED)

| Command | Result |
|---|---|
| `match_4` in `reshot` | 481 inliers, 0.79 px, confidence 94; stills 27c57e67… and 6691c6d4…, clip 7c8c5f5f… |
| `match_4` in `reshot` and `loose`, with and without a video (`compare.sh after3`) | 18 files equal; `metrics.json` equal but for the id; the log text equal |
| `match_5`, `wall_2` in `reshot`, `wall_1` in `loose`; the fade clip of `match_4` | 12 and 5 files equal |
| `mismatch_3` | refused with the same text |
| `wall_1` in `surface`, `--frame after`, video | `H.npy` 70a3dc5d3da0e7f7769f9a97bf471a4a; 173 inliers, 0.47 px, 99 |
| `wall_2`, the same | `H.npy` e71db0a1ae5dd1feb9cb7c893486812a; 86 inliers, 0.56 px, 92 |
| Every other file of both wall runs against the builder's last run | equal: 6 files each, `matches.npz` by content, `metrics.json` but for the id |
| `bench_transitions.py --reveal --only match_4` | sift, 481, 0.79 px, 94 (`tool_fix/roster/sheet.md`) |

The review's eight scenarios for the paths the nine commands do not take also ran again, against the tool before commit 8a82c97: 8 of 8 equal (`tool_fix/default_path.log`; harness-tested, since those pairs are synthetic). They cover the page's functions, a kept residual field, tuned exports and refusals.

### Mutations applied

`tool_fix/mutate.py` changes one thing in a copy of `reveal.py` and runs a copy of the harness without section Q, which rewrites the model manifest. The unchanged copy is green.

| Check | Mutation | Seen |
|---|---|---|
| 103 (MAJOR) | no guard | red |
| 103 | paths compared as text; BEFORE compared only; every name refused under every option; a folder made before the refusal | red, four times |
| 104 | one written name missing from the list | red |
| 105 | no sanity gate on the surface fit | red |
| 106 | the floor of 12 windows off; a missing homography let through | red, twice |
| 107 | no size test; the size test without its rows; an outline without area accepted; one outside the photo accepted | red, four times |
| 108 | a failing matcher read as "no match"; "no match" read as a failing matcher | red, twice |
| 85, 101 | the 400 names an option; an ignored `--exposure` past its limits | red, twice |
| 98 | `rmse_px` 10 % too large; points in work px | red, twice |
| 96 | the run of check 87 refused | red (87, 97 and 104 as well) |
| 92 | a further argument in the score | red |
| 89 | the fit keeps only what differs between the photos | red (90 and 92 as well) |

The first round showed two weak checks, now fixed: a crash inside 106 or 108 stopped the harness instead of turning the check red. `mutate_1.log` and `mutate_2.log` hold those rows as LOOK or green, and `mutate_3.log` holds the reruns. The first two batches ran on a `harness.py` older than the final one; the edits since then only turn those two crashes red and reword one comment. In `mutate_2.log` the row "98 rmse_px of every match" is the mutation called "10 % too large" here.

### The two floors (unchanged; the review's numbers for the record)

I checked these against `tool_runs/calibrate_floor.jsonl`.

**The floor of 0.85 on the held-out share.** The "bad" population behind it cannot come out of the tool: it is a finished fit shifted by 3 px afterwards (0.143 to 0.786). The 0.786 is 11 of 14 windows of the smallest scene; the next highest is 0.744. With AFTER bent and the whole fit rerun, the tool itself gives:

| AFTER bent by | Runs | Held-out share | Outcome |
|---|---|---|---|
| 2 px | 4 | 0.859 to 0.980 | all pass |
| 4 px | 4 | 0.478 to 0.861 | `wall_2` passes at 0.861, three fail |
| 6 or 10 px | 8 | 0.290 to 0.698 | all fail |

With 79 to 93 held-out windows, one standard error of a share near 0.9 is 0.03. The sentence "the floor catches errors of 3 px and more" in `c_tool_build.md` should not be copied. The comment at `reveal.py:201` still names the shifted fits only; I left it for the dated line that will hold these ranges.

**The floor of 12 agreeing held-out windows.** It was copied from `loose`, where it counts feature inliers. Every good fit has 49 to 173 of them except the scene of check 88, which has 14. At 14 windows the share moves in steps of 0.07.

### Found, not fixed

- **A damaged model file can pass, and `warmup` then certifies it.** I damaged 200,000 bytes in the middle of the detector's file in a copy of the project. The size test passes, the file loads, and `wall_1` fits with 36 start inliers instead of 44. `reveal.py check` prints CHECKSUM MISMATCH and exits 0. `warmup` then writes the damaged file's hash into the manifest as verified (`tool_fix/damaged.py`).
- **`./setup.sh --learned` does not repair a damaged file.** It reuses any file that exists. `check` says "re-run setup", which does not help; the new sentence names the folder to delete. That a run after the deletion downloads the files again is read in torch's source, not run.
- **An unrelated photo in the output folder is still replaced.** The guard covers the two photos of the run. A third photo named `before.jpg` in that folder is overwritten, as before.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `reveal.py:3077`, `:3088`, `:3099` | `align_files`, `keep_originals`, `cmd_align` | the guard |
| `reveal.py:1250`, `:1264`, `:1274` | `_subject_mask`, `_subject_windows`, `_subject_size` | the outline's refusals; the grid shared with the fit |
| `reveal.py:1327` | `_surface_match` | the matcher against its self-test |
| `harness.py:1456-1677` | section R, checks 103 to 108 | none needs the learned matcher |
| `tool_fix/mutate.py`, `walls.sh`, `damaged.py`, `damaged2.py`, `minsize.py` | the proofs | each can be run again |

Most of the changed lines in `_window_matches` are indentation: its two loops became one over `_subject_windows`. `git diff -w` shows the change.

### First-fire watch

| Text in the log | Healthy value |
|---|---|
| `The learned matcher failed its self-test` | absent on `wall_1` and `wall_2` |
| `The subject is too small for the surface mode` | absent on `wall_1` and `wall_2`, whose outlines hold 348 and 320 windows at the coarsest level |

### Documents to sync

- `HANDOFF.md` section 11: a row for the guard, under invariant 2 (originals are never modified).
- `HANDOFF.md` sections 2a and 7: the size the surface mode needs and the matcher's self-test; 108 checks in 118 s.
- `HANDOFF.md`, the row of the mode (finding 16): the mode matches by correlation on the changed subject. Decision 1 (pixel metrics on the periphery only) and decision 17 (photometric stages never see the changed subject) therefore hold for the strict and the loose mode only.
- `conventions/contracts.md`: exit 2 covers the guard; the body of the HTTP 400. `conventions/testing.md` and `error-handling.md`: the count, checks 103 to 108.
- `conventions/architecture.md`, `AGENTS.md`, the skill's gate table: line anchors, the count and the time.
- Backlog: T142 closes with the note at check 89; T141 gains the sizes above; new rows for "Found, not fixed" and for findings 8 (the runs of 91, 98 and 100) and 13.
- DECISIONS: one line for this round, `[revert: a clean revert]`.

### Constraints discovered

- A copy of the harness takes up to 14 GB of memory for some seconds. Two at once worked on this laptop.
- `_match_learned` returns `None` both for "no match" and for any error. A caller that must tell them apart needs the self-test.

### Confidence: 94%

High on the guard and on byte identity, which are exhaustive or md5s. Lower on the sizes: the grid's rule is exact, but how much relief a real small surface needs is UNVERIFIED.

### Gaps

- **An error on the pair's own pictures with a sound matcher**, such as too little memory, still reads as "no match". The log names it in a WARNING line.
- **An AFTER photo that covers only part of the outline** still ends in "too faint or too regular". The review did not name it, and I did not change it.
- **The failing matcher on real files** ran on a copy with damaged weights and blocked sockets, not on a broken installation.
- **Not run:** Gate 3 and the studio's tests (another builder is editing the package), a second machine, a disk that tells letter case apart, DNG and ARW.
- **Left behind.** Copies of the tool, one with damaged weights (52 MB), stay in this session's scratch folder: the project's deny rule for `rm -rf` stopped the cleanup.
- **Tool failures.** My wall script resolved its own folder wrongly once and wrote nothing. One timing run of the harness printed a false red at 103, because my clock wrapper changed `print`. No cold read of this report by a second reader was made.
