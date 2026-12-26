<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w1f_compaction.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief W1-F: DECISIONS compaction round 13 (a mechanical docs task; you own `.claude/claude-docs/DECISIONS.md` and `.claude/claude-docs/DECISIONS_ARCHIVE.md` until you report, and your report `../c_compaction.md`)

`DECISIONS.md` is about 153.5 KB and 185 lines (committed at b9ba734), over the 100 KB read budget. Four eras are closed by the owner's word and move to the archive, each as its own sub-round. The main thread writes nothing to either file until you report.

| Sub-round | Era | Lines today | Why closed |
|---|---|---|---|
| 13a | 2026-11-05 (the studio package, phases A2 and B; eleven lines) | 156–166 | phase B built and pushed; today's order moves to phase C |
| 13b | 2026-11-17 → 2026-11-18 (the wall pairs; four lines) | 167–170 | accepted on 2026-11-18; his three answers are also in `STUDIO.md` section 14 |
| 13c | 2026-12-13 (the fir loop; two lines) | 171–172 | accepted on 2026-12-24 |
| 13d | 2026-12-24 (the snowman loop; eleven lines) | 173–183 | accepted on 2026-12-26 (line 184) |

Lines 184 and 185 (2026-12-26) stay where they are. Verify the line numbers yourself before moving anything (`awk 'NR==156' … | cut -c1-80`); the lines are several KB each, so never read the file naively.

Method: the contract is in `.serena/memories/decisions/session_workflow.md` (the compaction section) and in the worked examples of rounds 11 and 12. Those examples: the `## Compactions` table at the top of `DECISIONS.md`, the era digests under `### Era digest …` headings, the `## Moved <date> (compaction round …)` sections of the archive, and the two DECISIONS lines that recorded those rounds. Find those two lines with `/usr/bin/grep -n "Compaction round 1[12]"`; they are among the lines you move, so read them first.
1. For each sub-round: write the lines to a temporary file byte-verbatim, record its md5, line count and byte count; append them to the archive under a `## Moved 2026-12-26 (compaction round 13x; era …; lines … at b9ba734; md5 …; N lines / B bytes)` heading; replace them in `DECISIONS.md` by an `### Era digest …` heading and one digest entry per moved line.
2. A digest entry keeps what a later session needs to act: the date and ordinal, the decision, every md5 in full, every count, every caveat and open item, the files and backlog rows it names, and the owner's words (verbatim when short; "verbatim in the archive" when long). It drops the narrative. It never changes a fact.
3. Add one row per sub-round to the `## Compactions` table.
4. Append one DECISIONS line after line 185 that records round 13 in the form of the round-12 line: what moved, the md5s, the sizes before and after, `[tier: Quick] [revert: git revert; the archive holds the lines byte-verbatim]`.
5. Prove it: for each sub-round, extract the moved block back out of the archive and compare its md5 with the one you recorded; state both files' sizes before and after; confirm that no line outside 156–183 changed (a `git diff --stat` and a diff of the untouched ranges).
6. Run `python3 -I .claude/skills/no-slop/scripts/slop-check.py` on a file holding only your digests and your new line. Known trap: the checker counts a dash line with semicolons as one sentence, so a digest entry needs periods between its facts, and no sentence over 40 words. The owner's verbatim words are protected and may stay as they are.

Target: `DECISIONS.md` under 100,000 bytes. If the digests would leave it above that, say so in the report; do not cut a fact to reach the number.

Edit no other file. Never commit.
