# Compaction round 17 of DECISIONS.md (2026-12-27)

Round 17 moved the era of 2026-12-26 and four old era digests byte-verbatim to `DECISIONS_ARCHIVE.md`, and `DECISIONS.md` went from 103,517 to 72,730 bytes. The three lines of 2026-12-27 are unchanged and last. Nothing is committed.

## Moved blocks

| Round | Block | Lines at 89ac2fc | Lines / bytes | md5 | In the archive at lines | In its place |
|---|---|---|---|---|---|---|
| 17a | era 2026-12-26 | 178–192 | 15 / 23,085 | 1e52bab8c0cc80ff1e160970664aa68d | 419–433 | a digest of 15 lines, 11,693 bytes |
| 17b | era digest 2026-11-05 | 146–157 | 12 / 13,314 | 65d41c42cd498ae11d8948e19575e94a | 437–448 | a fold of 8 lines, 3,627 bytes |
| 17c | era digest 2026-11-17 → 2026-11-18 | 158–162 | 5 / 5,953 | ebbeb294a54e29b025f59af983ce20ee | 452–456 | a fold of 6 lines, 2,675 bytes |
| 17d | era digest 2026-12-13 | 163–165 | 3 / 3,027 | d6d555e66b2ba48b2855281a6fe8518f | 460–462 | a fold of 5 lines, 1,421 bytes |
| 17e | era digest 2026-12-24 | 166–177 | 12 / 8,211 | 91a2fb00db676981e5dfe89f9c1b93d6 | 466–477 | a fold of 7 lines, 2,469 bytes |

The line counts of the digest and the folds include their headings. The brief calls the folds "round 17b"; each has its own letter, as in rounds 13 and 15. The file stood at 92,098 bytes after 17a, then 82,508, 79,269, 77,853 and 72,302 after each fold, so all four were needed to pass under 75,000. One pointer and five caveats restored afterwards added 428 bytes.

| File | Before | After |
|---|---|---|
| `DECISIONS.md` | 195 lines, 103,517 bytes | 194 lines, 72,730 bytes |
| `DECISIONS_ARCHIVE.md` | 415 lines, 651,166 bytes | 477 lines, 705,549 bytes |

Line arithmetic. `DECISIONS.md` lost the 47 moved lines (15 + 12 + 5 + 3 + 12). Against the commit it gained 47: the 5 table rows, the 41 lines of the digest and the folds, and today's third line. The archive gained 62: the 47 moved lines and, for each of the 5 blocks, a heading and two blank lines.

## Purity proof

The script below ran on the installed files. In part 1 the two md5s of each block are equal, and the table row and the archive heading hold the same md5, line count and byte count. The rest of `DECISIONS.md` is byte-identical to commit 89ac2fc, except for the five new table rows, the digest, the folds and today's third line. That line had md5 a932d1f26e4bc2221e50206cb1470c21 before the round and has it now.

```bash
cd /Users/yevhens/Projects/personal/reveal-1.5.0/.claude/claude-docs
H=89ac2fc:.claude/claude-docs
echo '# 1 each block: lines at 89ac2fc | md5 there | md5 cut back out of the archive | lines, bytes | table row holds md5'
for x in 17a:178:192:419 17b:146:157:437 17c:158:162:452 17d:163:165:460 17e:166:177:466; do
  IFS=: read r a b s <<< "$x"; n=$((b-a+1)); e=$((s+n-1))
  m1=$(git show $H/DECISIONS.md | sed -n "${a},${b}p" | md5 -q); m2=$(sed -n "${s},${e}p" DECISIONS_ARCHIVE.md | md5 -q)
  c=$(sed -n "${s},${e}p" DECISIONS_ARCHIVE.md | wc -lc | xargs)
  echo "$r $a-$b $m1 | archive $s-$e $m2 | $c | rows: $(grep -c "^| $r |.*$m2 | ${c/ / / } |" DECISIONS.md) | headings: $(sed -n "$((s-2))p" DECISIONS_ARCHIVE.md | grep -c "round $r;.*$m2; ${c%% *} lines / ${c##* } bytes")"
done
echo '# 2 the old archive is an unchanged prefix'
git show $H/DECISIONS_ARCHIVE.md | cmp - <(head -c 651166 DECISIONS_ARCHIVE.md) && echo identical
echo '# 3 what stays in DECISIONS.md: old lines 1-48, 49-145, 193-194 against new 1-48, 54-150, 192-193'
diff <(git show $H/DECISIONS.md | sed -n '1,48p;49,145p;193,194p') <(sed -n '1,48p;54,150p;192,193p' DECISIONS.md) && echo identical
echo '# 4 the third line of 2026-12-27 (last line)'
tail -n 1 DECISIONS.md | cut -c1-30; tail -n 1 DECISIONS.md | md5 -q
echo '# 5 counts'
wc -lc DECISIONS.md DECISIONS_ARCHIVE.md
git diff --numstat 89ac2fc -- DECISIONS.md DECISIONS_ARCHIVE.md
```

Output:

```
# 1 each block: lines at 89ac2fc | md5 there | md5 cut back out of the archive | lines, bytes | table row holds md5
17a 178-192 1e52bab8c0cc80ff1e160970664aa68d | archive 419-433 1e52bab8c0cc80ff1e160970664aa68d | 15 23085 | rows: 1 | headings: 1
17b 146-157 65d41c42cd498ae11d8948e19575e94a | archive 437-448 65d41c42cd498ae11d8948e19575e94a | 12 13314 | rows: 1 | headings: 1
17c 158-162 ebbeb294a54e29b025f59af983ce20ee | archive 452-456 ebbeb294a54e29b025f59af983ce20ee | 5 5953 | rows: 1 | headings: 1
17d 163-165 d6d555e66b2ba48b2855281a6fe8518f | archive 460-462 d6d555e66b2ba48b2855281a6fe8518f | 3 3027 | rows: 1 | headings: 1
17e 166-177 91a2fb00db676981e5dfe89f9c1b93d6 | archive 466-477 91a2fb00db676981e5dfe89f9c1b93d6 | 12 8211 | rows: 1 | headings: 1
# 2 the old archive is an unchanged prefix
identical
# 3 what stays in DECISIONS.md: old lines 1-48, 49-145, 193-194 against new 1-48, 54-150, 192-193
identical
# 4 the third line of 2026-12-27 (last line)
- **2026-12-27 (third) — the o
a932d1f26e4bc2221e50206cb1470c21
# 5 counts
     194   72730 DECISIONS.md
     477  705549 DECISIONS_ARCHIVE.md
     671  778279 total
47	47	.claude/claude-docs/DECISIONS.md
62	0	.claude/claude-docs/DECISIONS_ARCHIVE.md
```

## Checks on the new text

- A script compared each new text with its source block. Every quoted span is a substring of it, and every md5 stands in the form the source gives it.
- The prose checker of the project's `no-slop` skill: 0 blocks on all five texts. Its advisories are the row numbers of the backlog and some sentences over 25 words; no sentence is over 40.
- A second script listed every caveat and off switch in the moved blocks. Five that the first draft lacked are back in the digests; the per-line tags are named below.
- The state of each backlog row named as open was read from `references/tracked-backlog.md` on 2026-12-27. A row closed later today makes the digest's list of open rows stale; the backlog decides.
- The cold read by a second reader was not run. Only I read the sentences against their sources.

## Not carried into a digest

- From the era of 2026-12-26: 51 of its 164 distinct numbers. They are test counts between two gates, sizes of earlier compactions, times of day and counts of defects. The md5s of rounds 13 to 15 are in the Compactions table only. Rows closed in that era and left out: T84 to T87, T89, T92, T93, T104, T106, T107, T111, T115, T116, T118, T121, T135, T137, T144, T147 to T149 and T158; the backlog has them.
- From the four old digests: 240 numbers, among them build and gate counts, intermediate md5s and measurements of rejected renders. They are in the archive only.
- The `[tier]`, `[revert]` and "Verification:" tags of the lines, as round 13 left them out. The off switches that are not a plain `git revert` of a named commit are kept in words.
- The owner's order of 2026-12-26 is quoted in its ruling clauses; the whole text is in the archive.
- The handover watches `loop_seq.py` at md5 ff384ac5…. No moved line holds that md5, so no digest does.

## Facts in the new text that no moved line holds

Round 13 added none; these were added on purpose.
- The backlog rows T80 to T82, T90, T96, T103, T112, T136, T138, T145, T146, T157 and T162 are named as open, from the backlog. The older digests held some of them as ranges only.
- The location of the twelve delivered wall files, `benchmarks/runs/2026-11-17/wall/final_after/`. Their md5s equal the table at lines 108 to 115 of `wall_method.md`.
- The report names of `research/2026-12-26/`, and the full path of `plans/loops/`.

## For the main thread

- No dated line records round 17, because the three lines of 2026-12-27 had to stay last. The next dated line should name it: five blocks, 47 lines moved and 41 in their place, 103,517 to 72,730 bytes.
- `NEXT_SESSION_PROMPT.md` points at "DECISIONS 2026-12-26 (fifteen lines)" and at its first line. Both now resolve in the archive, with the digest in `DECISIONS.md`.
- `/Users/yevhens/Downloads/wall/` no longer exists. The twelve delivered wall files are in `benchmarks/runs/2026-11-17/wall/final_after/`, and their md5s match `wall_method.md`. The fold of 2026-11-17 says so. The memory leaf `wip-2026-11-17-wall-pairs` still names the old folder.
- The project's `slop-check.py` differs from the global copy (30 lines added, 346 removed), while `AGENTS.md` says the two skills are identical.
