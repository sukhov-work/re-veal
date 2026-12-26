---
reader: the main thread that commits these documents, then a cold session
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_docsync_tool.md (gitignored). Its author is the docs subagent of the tool's slice (Opus 5.6). Its brief is briefs/w3c_docsync_tool.md. The evidence stays beside the original: none; the documents themselves. For the record: the documents are in commit 856043d. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the docs subagent of brief DS-A (Opus 5.6). It edited documents only. Nothing was committed. -->

# The documents of the tool's slice and of the leftovers, synced on 2026-12-26

## Findings: DS-A docsync

**Verdict.** The twelve files of the brief are in line with commits 8a82c97 and c404ac1. `DECISIONS.md` is at 89,017 bytes, so the four drafted lines (6,509 bytes) fit under 100,000 with 4,474 bytes left. No code ran except the documents' checker, a radon count and read-only probes.

**Asked of the main thread**
1. Append the four lines of the section "The four drafted lines". `HANDOFF.md` section 11 and the closed backlog rows cite "DECISIONS 2026-12-26" and presuppose them.
2. Name the fold in one of your lines. No dated line records round 14: line "(third)" covers round 13 only, and I was told to add none.
3. Correct the documents of "Left as they were". Five of them still say 82 checks.
4. Give the defect N2 a backlog row if the page builder does not fix it. N2 is the registration panel that breaks on a pinned prep (`c_leftovers.md`, section 2). It is in his brief and has no row.

### Per file

"Checker" is `slop-check.py` on the file's new text. Blocks count sentences over 60 words and similar faults.

| File | What changed | Checker |
|---|---|---|
| `.claude/claude-docs/HANDOFF.md` | Section 2a: the mode `surface`. Section 7: the count is 102 in the heading, and a dated paragraph covers section R. Section 10: the time and one command. Section 11: five rows of 2026-12-26 (the mode and its score, the floor 0.85, `--frame after`, `--emit` with the fine-tune inputs, the harness). Section 6 gained no row | 0 blocks |
| `.claude/conventions/architecture.md` | Every `reveal.py` line range at 8a82c97, a row for the surface fit, the new export functions, two seams, the data flow of the mode and of `--frame after` | 0 blocks |
| `.claude/conventions/contracts.md` | Every `reveal.py` line, the options, the third mode, `metrics.surface`, HTTP 400, two new rows (the files `align` writes; the keys of `geometry.json`). Two names corrected: `transition.mp4`, and the manual parameters | 0 blocks |
| `.claude/conventions/testing.md` | The count points at `HANDOFF.md` section 7; the next letter is S; section R as the example; the pinning checks 83 and 93 | 0 blocks |
| `fixtures/MANIFEST.md` | `wall_1`: "refused" stood in two cells, both corrected with the date. `wall_2`: `learned` in place of `sift`. Both rows gained the new mode's numbers, and the `mode` legend its word | 0 blocks |
| `.claude/claude-docs/EXPLORATION_PLAN.md` | E1 and E4 BUILT with numbers and the three corrected acceptance statements; a dated log row; H1 points at the count; H3 and TR3 move from section R to S | 0 blocks |
| `.claude/skills/reveal/references/tracked-backlog.md` | See "The backlog" | 0 blocks in the new sentences; 6 in items written before today |
| `AGENTS.md` | The roster line, Gate 1 with its time, two code lines, the options, one exception in the B→A constraint. Your import sentence is untouched | 0 blocks |
| `README.md` | Two short sections: a repainted subject, and the other Terminal options | 0 blocks |
| `.claude/skills/reveal/SKILL.md` | Three counts became pointers; the lane names `surface`; the row on repainted subjects names the options; one new anti-pattern row | 0 blocks on the changed step and the two table rows, each run whole. A 55-word sentence in that step is older |
| `.claude/claude-docs/DECISIONS.md`, `DECISIONS_ARCHIVE.md` | The fold | 0 blocks |

`SKILL.md` and its references never listed `reshot` and `loose` by name, so there was no list to extend.

Two numbers have two sources. The harness took 118 s in the builder's final log and 115 s in the commit message; the documents say "about 2 min" or quote 118 s, and `HANDOFF.md` section 11 quotes both. `inliers` in the new mode counts held-out windows (173), not groove inliers (423); each document names which one it prints.

### The backlog

143 rows, T1 to T143, without a gap: 102 open, 3 answered, 1 deferred, 37 closed. A script counted them and checked that every row has five cells. The rule is stated in the header: a row's state is the first word of its last cell.

| Change | Rows |
|---|---|
| Closed by the leftovers build | T78, T79, T84, T85, T86, T88, T89, T92, T115, T116, T119, T133, T134 |
| Closed by the slice | T122, T123, T125 (its row says what stays in `wall_pairs.py`) |
| Closed as stale | T111 |
| Open, the package's half built, the page's half left to the page builder | T87, T93, T106, T118 |
| Added from the leftovers build | T135 to T139 |
| Added from the slice | T140 (`VERSION`), T141 (one wall, two photo widths), T142 (check 89), T143 (`wall_pairs.py` refuses with exit 1) |

- The old header was wrong before today. It said 125 rows and lacked T35, T76, T128 and T131 among the closed ones. T35, T76 and T95 opened with "OPEN" and ended with "CLOSED"; their first word is corrected.
- T88 and T119 are closed with the tier harness-tested, and say UNVERIFIED on a real render until `make acceptance` runs.
- T133 is closed. Its open part, a stage for the anchor readers, moved to T129.
- Counted as open though their text says more: T60 and T65 ("superseded"), T68 ("BUILT") and T130 ("partly addressed").
- Corrected by the audit's section 8: T90 (17 errors, not 1), T96 (the radon grades, measured again at 8a82c97), T104 (the module), T106 (a height).
- T2 and T5 point at today's lines.

### The fold (round 14 of the compactions)

| Round | Digest | Lines at 8a82c97 | Lines / bytes | md5 | In the archive at |
|---|---|---|---|---|---|
| 14a | 2026-10-17 | 106–116 | 11 / 7,767 | ebbe66a073a6c98d20f58b255e2f9b3d | 360–370 |
| 14b | 2026-10-20 → 2026-10-21 | 122–127 | 6 / 7,776 | 26e23235d88cb18e74754b0aa5df1236 | 374–379 |

| File | Before | After |
|---|---|---|
| `DECISIONS.md` | 99,216 bytes with your line "(fourth)" | 89,017 bytes, 181 lines |
| `DECISIONS_ARCHIVE.md` | 617,698 bytes | 633,569 bytes, 379 lines |

Proof, run on the installed files:
- Each block, cut back out of the archive, equals the same lines of `git show 8a82c97:` (HEAD today) byte for byte, and its md5 stands in the archive's heading and in the Compactions table.
- The first 617,698 bytes of the archive are the committed archive.
- `DECISIONS.md` lost 17 lines and gained 17: the two folds (7 lines each), the two table rows and your line "(fourth)".

The folds keep the rulings in force, the open caveats and the pointers in 4,948 bytes. The renders' steps, the timings, the skeptic's frame lists and most md5s are in the archive only. Nobody else has read what the folds keep.

### The four drafted lines

Each is one line of `DECISIONS.md`: 1,778, 1,237, 1,806 and 1,684 bytes. The checker reports 0 blocks. The ordinals fifth to eighth are placeholders: renumber them if another line goes in first.

- **2026-12-26 (fifth) — `reveal.py` gains a third matching mode, `surface`, for a subject repainted whole (commit 8a82c97; plan row E1).** Owner, 2026-11-18: "lets add it". `align --mode surface --subject "x,y;x,y;…"` fits a homography on the subject's relief, inside an outline drawn on BEFORE. It is a branch of `run_alignment`, outside the estimation ladder. It skips arbitration, ECC and the residual field. ECC made the fit worse on both wall pairs: from 173 to 157 of 174 held-out windows within 3 px, and from 86 to 75 of 93. The score is `confidence_score` on the held-out windows times the share that agrees. It leaves out the local-maximum penalty, which departs from decision 21's formula in this mode only. That test reads the periphery, which can be another plane: on a synthetic pair it scored the correct fit 45 and a fit 65.3 px off 95. No pixel-similarity term enters. Without the outline, the learned dependencies or the weights the mode refuses; `POST /api/job` answers 400. Results: `wall_1` 423 groove inliers, held-out rmse 1.18 full px (0.47 work px), confidence 99; `wall_2` 169, 1.41 (0.56), 92. Both `H.npy` equal the research version's md5 (70a3dc5d…, e71db0a1…) on two runs. `harness.py` 102/102 in 118 s: 82 kept, 20 new in section R (83–102). 24 mutations were applied; none turned check 89 red by itself (T142). `HANDOFF.md` sections 2a, 7 and 11. T122 CLOSED; T140–T142 filed. UNVERIFIED: any surface but this block wall, and any photo width but 4032 and 2000 px (T141). Nothing on the permanently-out list was crossed. Verification: harness-tested; real-pair-VERIFIED on `wall_1` and `wall_2`. [tier: Deep] [revert: off unless `--mode surface` is given; `git revert` of 8a82c97 removes the mode, the export and the options together]
- **2026-12-26 (sixth) — a fit of the mode `surface` passes only when 0.85 of its held-out windows agree within 3 px.** The rmse cannot judge such a fit: it counts agreeing windows only and never exceeds their 3 px threshold. Two populations set the floor (`tool_runs/calibrate_floor.py` of the session's run folder). Good: the two wall pairs and 14 synthetic repaints with a plane error of 0.60 px or less read 0.925 to 1.0; the lowest is `wall_2`. Bad: the same 16 fits moved by 3 px in eight directions read 0.143 to 0.786; moved by 4 px they read 0.204 at most. The floor is the midpoint of 0.925 and 0.786, rounded. Its limits. A fit moved by 2 px still reads 0.71 to 1.0. A synthetic scene bent by 2 px landed 2.87 px off, read 0.98 and passed. `wall_2` with AFTER bent by 2 px and by 4 px reads 0.859 and 0.861 and passes; its true error is unknown. A fit on the wrong plane reads 1.0, and only the outline guards against it (harness 88). Harness 97 holds a surface that is not a plane, 7.6 px off, which this floor alone fails (0.588). Verification: harness-tested; the good population holds both real pairs, the bad one is made on purpose. [tier: Deep] [revert: `surface_min_held_share` in `MODES["surface"]`, `reveal.py:159`]
- **2026-12-26 (seventh) — `reveal.py align` gains an export on the AFTER photo's frame, outputs for the studio and seven fine-tune inputs.** All are off by default (commit 8a82c97; plan row E4). Owner: "lets add it" (2026-11-18, the export) and "Outputs and fine-tune (Recommended)" (2026-12-26). `--frame after` keeps AFTER as decoded and warps BEFORE onto it by the inverse of the same H, for every mode. It writes `after.png`, `before_aligned.png` and `before_coverage.png`, with exposure matching off. It is an option beside invariant 3; BEFORE stays the reference frame on the default path. `after.png`'s pixels equal the decoded source on ten real pairs, and BEFORE covers 79.14 % and 97.92 % of the two wall frames. `--emit` writes `geometry.json`, `change_mask.png` and `before_full.jpg`. Its `H` is the one the stills use, after ECC, and `rmse_px` is measured before ECC, so match_4's points read 1.31 work px under `H` against the reported 0.79. `--dx --dy --rot --scale --kh --kv --exposure` give the same bytes as the page's sliders; a value outside their limits is refused. Byte identity: nine default commands on five pairs gave the same 35 files before and after. match_4 strict keeps 481 inliers, 0.79 px, 94 and its stills 27c57e67… and 6691c6d4…; loose keeps 580, 1.4 px, 82. `wall_pairs.py` takes its inputs by arguments; 12 of 12 md5s reproduce, also with `render-after --fit` from the tool's own fit. The smooth field and the completion stay in that script. T123 and T125 CLOSED; T143 filed. UNVERIFIED on a real pair: a kept residual field under `--frame after` (harness 95 only). Verification: harness-tested (91, 93–95, 98–102); real-pair-VERIFIED for the export, `--emit` and `--dx`. [tier: Deep] [revert: each option is off or unset by default; `git revert` of 8a82c97]
- **2026-12-26 (eighth) — seventeen leftovers of phase B are fixed in the studio package (commit c404ac1).** A page's record no longer reads `done` before its round exists (T134). The defect was in the product: a server that stopped in between lost the round for good. A failed stage is no longer recorded as `lost` by a poll in between. The runner's rule changed: a record names the server that started it, another server leaves it alone while that one lives, and takes it over under a lock once it is gone (T88, T119). This replaces the fix T88 proposed, which would have turned two acceptance tests red. Smaller rows. A taken job id gets a suffix (T84). A cancelled record keeps its note (T85). The runs date is checked (T86). A dropped socket prints one line (T89). A render tile shows the newest done render's time (T92). The ease hint names the repaint stall (T115). A saved plan takes an author (T116). The plan schema knows `rife_scale`, `rife_scales` and `leg_anchors`, so `snowman_c3.json` and `snowman_c4.json` lie under `plans/loops/` (T133). `loop_seq.py` changed on two crash paths only (T78, T79): a2 c302623f… and s6 5908af3d… render as before. The package's half of T87, T93, T106 and T118 is built; the page's half goes to the page builder. T111 closed as stale; T135–T139 filed. Gates: `make -C studio qa` green with 586 unit tests, `make -C studio test` 613 passed. UNVERIFIED on a real render: the runner's new rule, until the acceptance drives run (`make -C studio acceptance`); so far two real servers ran it with a fake script. Verification: harness-tested (the package's unit and integration layers). [tier: Standard] [revert: `git revert` of c404ac1]

### Left as they were

These lag behind the two commits, and the brief does not name them.

| File | What is stale |
|---|---|
| `.claude/conventions/verify.md` lines 6, 11, 47, 49 | 82 checks, 63 s, the 62.7 s baseline, "slower than ~90 s", the skipped numbers (now also 86–90, 92, 96, 97) |
| `.claude/conventions/naming.md` lines 11, 15, 17 | the third mode name, `reveal.py:91` (now 93), `reveal_<aspect>.mp4` (the tool writes `transition.mp4`) |
| `.claude/conventions/error-handling.md` line 3 and its HTTP rule | `reveal.py:197` (now 227); a `surface` upload answers 400 and does not fall back |
| `STUDIO.md` line 152, sections 7 and 14 | "harness checks 1–82"; the shares 77.6 and 97.4 %; six file md5s per pair, where two hold for the pixels only |
| `NEXT_SESSION_PROMPT.md`; the memories `suggested_commands` (line 6) and `project/dev_environment` (line 6) | the gate baseline of 82 |

- `SKILL.md` Phase 4 still asks for "a new decision row in §6" of `HANDOFF.md`, while `AGENTS.md` sends new decisions to `DECISIONS.md`. I left the sentence, because the change is a rule and not a sync.
- `HANDOFF.md` sections 1 to 10 keep their founding statements, such as "~2,500 lines" (`reveal.py` has 3,138).
- The studio sections of `contracts.md`, `conventions/studio.md` and `studio/ARCHITECTURE.md` wait for the studio's writer.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `.claude/claude-docs/DECISIONS.md:43-44`, `:108-114`, `:120-126` | the rows 14a and 14b, the two folds | the room for today's lines |
| `.claude/claude-docs/HANDOFF.md` section 11, last five rows | the amendments | the record beside decision 21 and invariant 3 |
| `.claude/skills/reveal/references/tracked-backlog.md:24` | the header | the recount |

### Constraints discovered

- `rmse_px` and `H` of `geometry.json` belong to two stages of the fit: the rmse is taken before ECC, `H` after it. The documents state the measured fact, not the clause of decision 28.
- Pointers to `c_design.md`, `c_tool_build.md` and `c_leftovers_build.md` resolve in the run folder today. The standing rule copies them to `research/2026-12-26/` at the session's close.

### Confidence: 92%

High on the fold (byte comparison), the backlog's count (script) and the line numbers (grep at 8a82c97). Lower on the folds' choice of what to keep, which only I wrote and checked.

### Gaps

- I ran no gate and no harness. Every measured number is quoted from the builders' reports, from their `metrics.json` files or from the commit messages.
- I checked the leftovers' fixes by reading the code at HEAD, not by running a test.
- The advisor read this work before the first edit and once after it. No cold reader read the documents.
- No command was denied. Four shell commands failed and were run again another way: two on zsh patterns, one on a function name that is an alias here, one on `cat -A`, which this system lacks.
