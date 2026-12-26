<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_compaction.md (gitignored). Its author is the compaction subagent. Its brief is briefs/w1f_compaction.md. The evidence stays beside the original: none; the proof is in git. For the record: the round is in commit 596912e. This is a research artifact, so its claims carry their author's own confidence and gaps. -->

# Compaction round 13 of DECISIONS.md (brief W1-F, 2026-12-26)

Four closed eras (28 lines, 69,041 bytes) and one old digest (22 lines, 23,025 bytes) moved byte-verbatim from `DECISIONS.md` to `DECISIONS_ARCHIVE.md`. `DECISIONS.md` is now 97,415 bytes, under the 100,000-byte target by 2,585. Round 13e, the fold of the old digest, was added on the main thread's order after rounds 13a to 13d had left the file at 116,750 bytes.

## Findings

| Round | Era | Lines at b9ba734 | Lines / bytes | md5 | Now in the archive at lines |
|---|---|---|---|---|---|
| 13a | 2026-11-05 | 156–166 | 11 / 29,875 | 5ed71facdd5e90b273f72557e134d9fe | 295–305 |
| 13b | 2026-11-17 → 2026-11-18 | 167–170 | 4 / 11,124 | 863e4c8dc1e64cfc681afe2956153fa9 | 309–312 |
| 13c | 2026-12-13 | 171–172 | 2 / 6,629 | 437b41aa53b8be4b0787d6d7002b5292 | 316–317 |
| 13d | 2026-12-24 | 173–183 | 11 / 21,413 | 0037d742be73cf9aaec6cf774449830f | 321–331 |
| 13e | era digest 2026-09-29 → 2026-10-09 | 93–114 | 22 / 23,025 | a8f64aeef29034c13070d73eced3c7d3 | 335–356 |

| File | Before | After |
|---|---|---|
| `DECISIONS.md` | 185 lines, 153,247 bytes | 181 lines, 97,415 bytes |
| `DECISIONS_ARCHIVE.md` | 291 lines, 524,798 bytes | 356 lines, 617,698 bytes |

Proof, run on the installed files:
- Each block, cut back out of the archive, has the md5 of the same lines in `git show b9ba734:.claude/claude-docs/DECISIONS.md`. The archive heading, the Compactions row and the new line carry the same md5, and so do the digest headings of 13a to 13d.
- The first 524,798 bytes of the archive are identical to the committed archive. The rest is the five blocks with their headings and nothing else.
- The untouched ranges are identical: old lines 1–37 are new 1–37, old 38–92 are new 43–97, old 115–155 are new 106–146, old 184–185 are new 179–180.
- `git diff --numstat`: `DECISIONS.md` 46 added and 50 removed; the archive 65 added and 0 removed.
- Digest check by script: every md5 of a moved block is in its digest, in the form the line had; every quoted span is a substring of its source line. The file names were compared line by line too; the reports, tests, memory leaves and plan rows that the first draft lacked were added.

The prose checker: 0 blocks on the four digests (5 advisories) and 0 blocks on the fold with the amended line (2 advisories). No sentence is over 40 words.

## Relevant artifacts

| Path and lines | Content |
|---|---|
| `.claude/claude-docs/DECISIONS.md:38–42` | the five Compactions rows |
| `.claude/claude-docs/DECISIONS.md:98–105` | the fold of the digest 2026-09-29 → 2026-10-09 (a heading and 7 lines, 3,282 bytes) |
| `.claude/claude-docs/DECISIONS.md:147–178` | the four digests |
| `.claude/claude-docs/DECISIONS.md:181` | the new line, "2026-12-26 (third)", amended to name 13e and the final sizes |
| `.claude/claude-docs/DECISIONS_ARCHIVE.md:293–356` | the five moved blocks with their headings |

## Constraints discovered

- The digests are 30,505 bytes with their headings, 44 % of the moved bytes. The text that had to stay is 84,206 bytes, so the target left 15,794 bytes for everything new. Earlier digests were 28 % (round 10), 40 % (11), 12 % (12a) and 15 % (12b) of their eras. Round 12a's dropped some counts and md5s, which this brief forbids.
- The room left is 2,585 bytes, about one or two dated lines. The next candidates for a fold are the digests of 2026-10-17 (7,767 bytes) and 2026-10-20 → 2026-10-21 (7,776 bytes).
- `DECISIONS.md` line numbers after 37 have shifted. The next dated line is "2026-12-26 (fourth)".

## Confidence

High on the move (byte comparison against git). Medium on the digests' wording: a script checked md5s, backlog rows and quotes, and only I read the sentences against their sources.

## Gaps

- The moved lines hold 745 distinct numbers, counted per line. 237 of them are absent from their own entry, and 136 of those are absent from the whole digest of their era. The second figure is a lower bound, because a short number can match by coincidence. The dropped ones are process detail (ports, wall times, subagent model versions) and intermediate measurements. Examples are the fir loop's tone levels before the match and the size of the lights' clusters. They are in the archive only. This departs from "every count" in the brief.
- The fold keeps the rulings in force, the open caveats and the pointers of a 23,025-byte digest. Its number tables, the md5s of the `auto_r7` and box clips, the scripts' md5s and the box's run figures are in the archive only. Nobody else has reviewed what the fold keeps.
- Many md5s in the moved lines are truncated (`a452d5c2…`). The digests keep them truncated, because completing one from disk would add a fact the line does not hold.
- File names left out on purpose: outputs of the scripts (`prep.json`, `windows.jpg`, `measure.json`, `info.json`), `uv.lock`, `PRODUCT.md`, `SKILL.md`, and `ui1_review.md`.
- The digests leave out most `[tier]` and `[revert]` tags, as round 12 did. Phase B's off switch is kept.
- `git diff` also shows `.claude/skills/reveal/references/loops.md` changed. That edit is not from this task.
- No tool failed. Nothing was committed.
