<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w3c_docsync_tool.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief DS-A: the documents of the tool's slice and of the leftovers (a docs writer; report `../c_docsync_tool.md`)

Two pieces of today's work are committed and their documents lag: the slice of `reveal.py` (commit 8a82c97; report `../c_tool_build.md`, design `../c_design.md` Part 4 and "The owner's answers", research `../c_tool_research.md`) and seventeen leftovers of phase B in the studio package (commit c404ac1; report `../c_leftovers_build.md`, audit `../c_leftovers.md`). You bring the documents in line. You write no code and you change no fact: every number you write is quoted from one of those reports or measured by you from the tree, with the source beside it.

## Rules of this repo for documents (read `AGENTS.md`, the reveal skill's Phase 4, `.claude/rules/prose.md`)
- `HANDOFF.md` is the design of record of Reveal. Its section 6 is the decision log from before 2026-09-13 and gains no row. A shipped change that contradicts or extends it gets a dated amendment row in section 11 the same session. Section 7 holds the harness count and the coverage paragraph, and is the ONE place the count lives: every other document says "the count in `HANDOFF.md` section 7" or "as of 2026-12-26".
- History is never edited: a dated amendment is added beside older text, and `DECISIONS.md` lines are never changed.
- Every text passes the no-slop checker (`python3 -I .claude/skills/no-slop/scripts/slop-check.py <file>`); owner words quoted verbatim are protected. Run it on each document's new text.

## What you sync (each file is yours until you report)
1. `.claude/claude-docs/HANDOFF.md`: the items of "Documents to sync" in `../c_tool_build.md`:
   - section 2a the third mode;
   - section 7 the 102 checks and section R;
   - section 10 the harness time;
   - section 11 dated rows: the mode `surface` with its skipped stages and its score without the local-maximum penalty against decision 21; the held-out floor 0.85 with its two populations. Also in section 11: `--frame after` as an option beside invariant 3; `--emit` and the fine-tune inputs.
2. `.claude/conventions/architecture.md` (the new section and line anchors of `reveal.py`), `testing.md` (the count's pointer, section R), `contracts.md` (the CLI options, the third `MODES` key, `metrics.surface`, the new files, HTTP 400 for the mode without a polygon; its two mentions of `reveal_<aspect>.mp4` are wrong: the tool writes `transition.mp4`). Leave the studio section of `contracts.md` and `conventions/studio.md` alone: another writer syncs the studio later.
3. `fixtures/MANIFEST.md`: the two wrong cells of the wall pairs (wall_1 is not refused by strict: it exits 0 with `passed: false`, 26 inliers, 1.18 px, confidence 40; wall_2's strict method is `learned`), each with the date.
4. `.claude/claude-docs/EXPLORATION_PLAN.md`: rows E1 and E4 marked built on 2026-12-26 with their numbers and their three corrected acceptance statements (`../c_design.md`, "Acceptance of part 4", last line); a dated row in its log table.
5. `.claude/skills/reveal/references/tracked-backlog.md`: close T122, T123 and T125 (state what stays in `wall_pairs.py`), every row the leftovers build fixed (its "The rows" table), T111 as stale. A row fixed in the package only, such as T87 and T93, says which half is left and to whom. Add rows for the defects that report lists as found and not changed, and for what the tool's report leaves. The tool's report leaves: `VERSION` not bumped; photo widths other than 4032 and 2000 px unverified for the new mode; check 89 never shown to fail alone. Recount the header line from the table itself: the range, the row count, each state's count and list. The table has five columns; check every row's shape.
6. `AGENTS.md` (the roster's harness line, the build section's Gate 1 line and wall time, the hard constraints only where the tool's new options touch them), `README.md` (the new options), `.claude/skills/reveal/SKILL.md` and its `references/` (every "82 checks" becomes a pointer to `HANDOFF.md` section 7; the anti-pattern table and the lanes gain the third mode where they list `reshot` and `loose`).
7. `.claude/claude-docs/DECISIONS.md` and `DECISIONS_ARCHIVE.md`, the fold only: the file has under 1 KB of room below its 100 KB read budget, and the session still owes it several lines. Fold the era digests 2026-10-17 and 2026-10-20 → 2026-10-21 by the file's own fold rule, as round 13e did this morning (`../c_compaction.md` describes the method and the proof). Prove each md5 by re-extraction against git HEAD. Do not append any decision line: draft the lines below into your report instead.

## Lines you draft for the main thread (in your report, not in `DECISIONS.md`)
Three lines for the slice, in the form of the file's recent lines, each with numbers, its verification tier, `[tier: Deep]` and `[revert: …]`: (a) the mode `surface` and its score without the local-maximum penalty; (b) the floor of 0.85 on the held-out share with both populations and its limits; (c) `--frame after`, `--emit` and the fine-tune inputs, with the byte-identity proof. One line for the leftovers build (commit c404ac1), `[tier: Standard]`, with the runner's rule change marked UNVERIFIED on a real render until the acceptance drives run.

## Report
Per file: what changed, in one line each, and the checker's result. The backlog's recount. The fold's proof. The four drafted lines. What you could not verify and left as it was. Never commit.
