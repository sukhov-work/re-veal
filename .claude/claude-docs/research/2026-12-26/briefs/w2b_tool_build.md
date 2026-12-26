<!-- provenance: copied verbatim on 2026-12-26 from benchmarks/runs/2026-12-26/studio/agents/briefs/w2b_tool_build.md (gitignored); a brief the main thread of the 2026-12-26 session wrote for a subagent; its relative paths (../) read from the original folder -->

# Brief T1: the slice of `reveal.py` (a builder; you own `reveal.py`, `harness.py` and `scripts/research/wall_pairs.py`; report `../c_tool_build.md`)

Type Implement, tier Deep. The owner ruled the slice in on 2026-11-18 ("lets add it"): a third matching mode that fits on a subject's relief, and an export on the AFTER photo's frame. The design is `../c_design.md`, Part 4 (decisions 15 to 27 and its acceptance); the research with the map, the measured numbers and the harness checks is `../c_tool_research.md`; the method's record is `.claude/claude-docs/research/2026-11-17/wall_method.md`. Read all three whole before the first edit, then `.claude/conventions/architecture.md`, `testing.md` and `contracts.md`, and `HANDOFF.md` sections 2, 3, 6 (decisions 8, 9, 16, 18, 20, 21, 23), 7, 9.8 and 11. A contract of the design note that you find wrong is reported, not replaced.

## Order of work
1. **Baseline before the first edit.** Gate 0 (`.venv/bin/python -m py_compile reveal.py harness.py transitions.py transitions_harness.py`), `harness.py` (82 of 82, alone, about a minute), `reveal.py check`. Record the md5 of `reveal.py` (d859dfb4dc1198babe05d372404b7236 expected) and of `wall_pairs.py`. Run `reveal.py align` on `fixtures/match_4` in `reshot` and `loose`, and with `--video --style wipe --aspect 9:16`, into `benchmarks/runs/2026-12-26/studio/agents/tool_baseline/`, and keep every output's md5: after your change the same commands give the same bytes (`metrics.json` aside, whose `id` is random).
2. **The mode** (decisions 15 to 21, 24, 26), ported from `wall_pairs.py` (`groove_map`, `groove_matches`, `seed_h`, `window_matches`, `fit`). One module, helpers in a new section mapped in the file's own comment style; 79 columns; no new dependency; no network; torch and kornia only behind the existing learned-matcher gate.
3. **The export** (decisions 22, 23): `--frame before|after`.
4. **The harness**, alongside each step and never after: a new section R with the checks of `c_tool_research.md` part 6, numbered from 83. Each check names the mutation that turns it red; apply at least four of them and report what you saw. Three shapes are refused: an absolute the current value already satisfies, a capture that cannot disagree with itself, a no-op that reads as success. The learned checks sit in a skip block like section Q and say loudly when they skip.
5. **The floor on the held-out share** (decision 21): calibrate it and report both populations.
6. **`wall_pairs.py`** (decisions 24, 27): the arguments, `--fit DIR` on `render-after`, the proof on the fixtures. The script stays a research script.
7. **The real pairs**: the acceptance list of Part 4, run twice where a number is claimed (the second run must reproduce). Outputs under `benchmarks/runs/2026-12-26/studio/agents/tool_runs/`.
8. **Gates on the final tree**: Gate 0, `harness.py` (all checks, alone), `reveal.py check`, `transitions_harness.py`, `transitions.py check`. A red check halts the work until it is classified: my change, pre-existing, flaky (run twice more) or infra.

## Rules that bind this slice
- `reshot` and `loose` are byte-identical before and after; `CFG` defaults are untouched; the strict profile is never widened. A degrade path that engages (the second start) prints a visible INFO line; name its expected healthy value for the handover.
- Nothing listed under "Permanently out" in `AGENTS.md` is crossed: no pixel-similarity term in the score, no dense or masked flow applied to pixels, no download at runtime. The smooth field and the completion stay in `wall_pairs.py`.
- Never write under `models/`. Never edit anything under `studio/` or `.claude/`. Another builder is editing the studio package and `scripts/research/loop_seq.py` now; leave both alone.
- Run one harness at a time, under `caffeinate -i`. Never commit.
- The owner has two questions open that may add to this slice later (the smooth field behind an option; output files and fine-tune inputs for the studio). Build neither now; keep the new options in one argument group so they can be extended.

## Report
The gates' numbers on the final tree (the harness count is now 82 plus yours); the byte-identity table of step 1; each acceptance line of Part 4 as PASS or FAIL with the observed value and its verification tier (harness-tested, real-pair-VERIFIED, UNVERIFIED); the calibration of decision 21; the mutations applied; lines added per file; the first-fire watch; the documents the main thread must sync (`HANDOFF.md` sections 6, 7 and 11, `conventions/architecture.md` and `contracts.md`, `fixtures/MANIFEST.md`'s two wrong cells for the wall pairs, plan rows E1 and E4, backlog T122, T123, T125); the reversibility line; the gaps.
