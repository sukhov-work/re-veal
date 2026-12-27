---
reader: the main thread, the fix round, the next session; none saw this session
shape: report
date: 2026-12-27
---
# DOC-1: the documents beside the code

**The seven documents of the brief describe commit a337c86 and, marked as uncommitted, the sequence flow as it stood at 19:21.** I ran no
gate, no test and no server. The no-slop checker reports 0 blocks on the five prose files. It reports old blocks in the two `SCHEMA.md`
files, none of them in the lines I added.

| Asked of the main thread | Why |
|---|---|
| Decide whether Claude shall read the new section of `scripts/research/plans/SCHEMA.md` | `second_look.py:175` puts the whole file into the brief of a paid first plan. The section says that a chain with `params.direct` shows two pictures over each other, which his rule calls a crossfade, while `director_plan_brief.md:69-70` tells Claude to use that key. No test with the fake shows the effect |
| Hand the drive's findings D9 to D12 to a fixer by name | they were reported after `fx_common.md` was written, which names D1 to D8. D9 is critical: a loop's leg from a still to itself shuts the job |
| Run `make -C studio prose` before the commit | my brief left it to you; `ARCHITECTURE.md` and `GUIDE.md` pass the checker alone |
| Read the two warnings I added to `GUIDE.md` beyond the brief's limits | the director's rounds go on after Ctrl-C and cost money; a before and after loses changed export settings. A third warns of the leg of D9 |
| Have `studio/README.md` amended | it still says "four flows" (line 4) and lacks `REVEAL_STUDIO_DIALOG` (the table after line 83). It is in no brief of this round that I read |

## Per document

| Document | What changed |
|---|---|
| `studio/ARCHITECTURE.md` | A dated head and the section "The editor", with the growth from 65 files to 108. Dated clauses in 25 rows of the module map, and two tables of new modules: 42 of the commit, 7 of the sequence flow. A section on the files of a job. The page's 22 scripts in load order. Four new steps of the data flow, 5 argv rows, the children outside the Runner. The test counts of the commit, three fakes, three new constraints, five defects of the reviews |
| `.claude/conventions/contracts.md` | Dated clauses in 10 older rows, 1 new row there, and the section "The editor" with 22 rows: the change, `work.json`, `chain.json`, the timeline, the preview, the dialog, the recipe, the proposal, the request, the marks, the directed clip, `join_clips.py`, the sequence. The last row lists what the fix round plans and the code does not hold |
| `.claude/conventions/studio.md` | The layout with "(E)" and "(S)", the import contract's dated row, the section "Rules of the editor" with its session rules, and the pinned lists as 17 rows by test name. Two older sentences got their scope: what the page may compute, and the amber button |
| `studio/GUIDE.md` | Rewritten, 140 lines. The sentence that a full render waits for the grade is gone |
| `scripts/research/plans/SCHEMA.md` | One section at the end: `params.direct` and the three flags. Tests and hints cite lines 15 to 227 of this file, so nothing above moved |
| `scripts/research/plans/loops/SCHEMA.md` | One section at the end: `curve`. Builder BC proposed the line after the eases; the file's own manner is a dated section |
| `.claude/skills/reveal/references/studio.md` | "What the editor session taught the routine (2026-12-27)", 7 lines |

How the counts were read: `git archive a337c86` into my scratch folder, then one script over that copy and over the live tree (19:21).

| Count | a337c86 | tree at 19:21 |
|---|---:|---:|
| shared routes, all routes | 29, 69 | 29, 70 |
| flows, stage names | 4, 18 | 5, 21 |
| hint rows | 953 | 1,002 |
| Python files, lines | 108, 27,418 | 114, 29,356 |
| scripts and sheets of the page | 22, 13 | 23, 14 |

## Left for the amendment after the fix round

- `GUIDE.md`: the six lines marked "(repair)", and the head's sentence that explains the mark.
- `contracts.md`: the last row ("Planned by the fix round") goes; its shapes move into the rows above it. The rows on `chain.json` and the
  preview change.
- `conventions/studio.md`: the rules "A preview is not a take" and "A paid run starts on his press only".
- `ARCHITECTURE.md`: two constraints marked CONTESTED, the five defects, the counts.
- All of them: the word "uncommitted" at the sequence flow, once it is committed, with the test counts of that commit.

## What I could not verify

- The sequence flow: the verifying agent's gates were green on the tree as builder B5b left it (1,589 unit tests; 1,661 passed and 1 skipped).
  Its other sections were empty at 19:21, and the tree moved after my first count. The flow's shapes come from the tree and from B5b's report.
- The gate results of a337c86 are the main thread's, from `DECISIONS.md` (fourth line of 2026-12-27). I split 1,598 tests into 1,528 and
  70 by subtraction; builder B3b's run of the integration layer alone (69 passed, 1 skipped) agrees.
- The count of files and dependencies that `lint-imports` reads was not taken again; the document keeps the morning's 93 and 559.
- The page: I read its source and drove nothing. The guide's labels are copied from the scripts and the hint tables.

## Found on the way

- `studio/src/reveal_studio/jobs/marks_space.py` names a test `tests/integration/test_marks_space.py` in its head. No such file exists in
  the commit or the tree.
- `registry/faults.py` says "97 faults" in its head and holds 98 rows.
- The keys list and the hints say "mark" for a fault at a frame and for a painted region; the guide says "notes a fault" for the first, as
  the fix round plans.

## Commands and processes

I ran the checker, `git archive` and `git show` into `/private/tmp/claude-501/s/737861590267/scratchpad/doc1/`, and small scripts that
import the registry or read the source. No process of mine is left. `studio/` and the scripts hold no edit of mine but `ARCHITECTURE.md`,
`GUIDE.md` and the two `SCHEMA.md` files.
