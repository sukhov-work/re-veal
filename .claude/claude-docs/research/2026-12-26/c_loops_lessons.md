---
reader: the main thread of the 2026-12-26 session, then a later loop session, cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_loops_lessons.md (gitignored). Its author is the loops docs subagent. Its brief is briefs/w1e_loops.md. The evidence stays beside the original: the run folders of the fir and snowman loops. For the record: its additions are in commit 9ab9de4. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
# The lessons of the fir and snowman loops, moved into the loops playbook

## Findings: track W1-E (docs)

The playbook `.claude/skills/reveal/references/loops.md` has 38 additions dated 2026-12-26: 15 amendments under older
text and 23 new entries. One old line was extended (the snowman's recipe row) and no old wording was removed. The
section numbers are unchanged, because the studio's registry cites them.

Asked of the main thread:
1. Decide the five candidates for the skill and the hooks (below).
2. Decide the items owed in the studio (below); the playbook's section 10 asks for them in the same session.
3. Correct the four records listed below under "Records that disagree with their data".

## Glossary
- Still, leg: a still is one photo of the sequence, counted from 0; a leg is the stretch between two neighbours.
- Pin: placing every still so that the object's contact with the floor sits on one canvas point at one scale.
- Reader, skeptic: an Opus subagent that marks points on stills; an Opus subagent that judges a render on its frames.
- Exact rows, soft rows, slides: matched points the warp hits exactly; points it follows on average; points that push a
  thing out of the frame, or into it.
- Shield: points inside the snowman that keep the soft rows from bending it.
- c1 to c4: the candidates of a loop. For the snowman, c1 and c2 are round 1, c3 is round 2, c4 is round 3.

### Key facts, with evidence
- The skeptic's verdict and his grade disagree on two of four clips. The snowman's c1 was READY and he called it
  "garbage in terms of transitions". c3 was NOT READY four times and he called it "almost perfect"
  (`snowman_skeptic_pass3.md`, `snowman_c3_skeptic_pass1.md` to `_pass4.md`; DECISIONS 2026-12-24 fifth and ninth lines).
- Part of the cause is on record. The first pass proposed shorter dissolves to hide doubled props, the main thread took
  the advice, and he refused the dissolves (`snowman_skeptic_pass1.md`, the "Fix to try" column).
- The double-exposure share ranks the clips the wrong way round. It is absent on dissolve frames. The refused c1 has a
  largest share of 0.16 and a mean of 0.036, on 96 of 238 frames. The accepted c4 has 0.25 and 0.050, on 224 of 225.
  Both were computed today from `frames.json` and `measure.json`.
- The jump bar misses a kick and a brake. Steps of 4.2, 16.9, 13.6 and of 20.4, 25.6, 5.6 pass it (computed today from
  `round12/c4` and `round13/c4`; the test is `stalls_and_jumps` in `studio/src/reveal_studio/views/measures.py:68`).
- The playbook held one false sentence. It said that a fit on the snowman's texture removed a 45 px slide. The next pass
  measured 64 px left and 84 px up (`snowman_skeptic_pass2.md`), and the accepted pin has no such fit
  (`plans/pins/snowman.json`, `refine`).

### Relevant artifacts: the additions
"A" marks an amendment under older text, "N" a new entry. Lines are those of the playbook as saved.

| Line | Kind | What it adds | Source |
|---|---|---|---|
| 12 | A | both loops closed and accepted; how to read the date marks and a still's index | DECISIONS 2026-12-24 first line, 2026-12-26 first line |
| 25 | N | he names stills by file or by place; the page uses his file names | DECISIONS 2026-12-24 fifth and ninth lines |
| 45 | A | the 960 px probe hides a see-through body | fir sheet, "Probe"; `fir_skeptic.md`, finding 1 |
| 53 | A | read the plan against his rules before the first full render | fir sheet, round 1; DECISIONS 2026-12-24 fourth line |
| 61 | A | the skeptic's verdict does not predict his grade; ask of each leg whether it is a morph | `snowman_c3_skeptic_pass1.md`; the table at line 241 |
| 67 | A | a NOT READY candidate may go on the page with its faults listed, after its knobs are measured as spent | DECISIONS 2026-12-24 sixth to ninth lines |
| 76 | A | one exception to "never a hold on an inner still", by his order | DECISIONS 2026-12-24 ninth line |
| 89 | A | a breath of 8 % on a clip whose subject is the change; no grade names it | the `effects` of the four snowman plans |
| 111 | A | the ban on dissolves holds against clean frames too | DECISIONS 2026-12-24 fifth and ninth lines; `snowman_skeptic_pass1.md`; `snowman_c3_skeptic_pass4.md` |
| 123 | N | his four grades, whole, copied by script and checked back | `DECISIONS_ARCHIVE.md`; DECISIONS 2026-12-26 first line |
| 148 | A | the snowman's recipe row: grades, the accepted plan, 8 to 14 in-betweens per leg | `snowman_c4.json`, `frames.json` of c4 |
| 149 | N | recipe: a chain of morphs by matched points between unlike stills | `loop_pin.py` `cmd_anchors`; `snowman_c4.json`; DECISIONS 2026-12-24 seventh line |
| 150 | N | recipe: a hold that keeps moving, and the leg after it | DECISIONS 2026-12-24 tenth and eleventh lines |
| 151 | N | recipe: a body that sinks (the thaw) | `snowman_c4.json`; `snowman_skeptic_pass3.md`; `snowman_c3_skeptic_pass2.md` |
| 152 | N | recipe: stills of two framings, a gesture between two poses | fir sheet; `fir.json`, `fir_c2.json`, `fir_c3.json` |
| 166, 169, 172 | N, N, N | what failed: landmarks as a cure for two faces; the gun among the exact rows; `repaint` on the closing pair | DECISIONS 2026-12-24 eleventh line; the snowman memory leaf |
| 184 | A | the double-exposure share does not rank candidates | `frames.json`, `measure.json` of c1 and c4 |
| 188 | A | a face count does not prove an intact face | `fir_skeptic_round2.md`, gaps; the fir sheet |
| 191 | N | the jump bar misses a kick and a brake; the bar is unchanged | `measure.json` of `round12/c4`, `round13/c4`, c4 |
| 196 | N | the pixels a thing moves while it fades tell a morph from a dissolve | `snowman_c3_skeptic_pass1.md` |
| 200 | N | five claims that a crop or a second reading disproved | the sources stand in the table's own column |
| 221 | N | minutes and tool calls per role | the provenance headers of the 17 reports |
| 233 | N | a budget in every brief; the file first, corrections after | `fir_skeptic.md`; `snowman_anchors_b.md` |
| 238 | N | the readers' inputs stay frozen | the snowman memory leaf |
| 241 | N | the verdicts beside his grades | the skeptic reports; his grades |
| 251 | N | the skeptic's order of faults was not his: the chair against the snowman's own face; one grade | `snowman_c3_skeptic_pass4.md`; DECISIONS 2026-12-24 ninth line |
| 254 | N | the time of the three rounds and of a render | file times, commits, `measure.json` |
| 296 | A | the false sentence on the texture fit, corrected | `snowman_skeptic_pass2.md`, `_pass3.md` |
| 313 | A | the fold caps the accepted plan was built with: 1.5 % and 8 % | `plans/pins/snowman.json` |
| 322 | A | the repaired shield did not remove the two faces | DECISIONS 2026-12-24 eleventh line |
| 326, 328 | N, N | sample the built warp before describing it; how two things are judged the same | DECISIONS 2026-12-24 seventh line; the snowman memory leaf |
| 332 | N | `anchors.json` describes the builder's last run, not the accepted plan | the file's `plan` key |
| 335, 337 | N, N | a filled strip that read as a kerb; the outline's centre checked after the pin | `snowman_skeptic_pass2.md`; DECISIONS 2026-12-24 fourth line |
| 348 | A | what of the December loops the studio does not hold | backlog T126, T129, T133; a search of the package |

## Not added, and why
- Rules the playbook already held from the sessions themselves: his words on dissolves, the glimpse, the change of only
  what he names, the breath's still points, the flow scale, the tone anchor. No second copy was written.
- Traps that the code now handles or that belong to any session: the float cast before `cv2.remap`, zsh's word splitting,
  a `cd` that persists, a refused `rm -rf`. They stay in the two memory leaves.
- The light mask's bars and gains of the fir. `plans/loops/SCHEMA.md` holds them with their measurements.
- A new bar for kicks, for the double exposure or for the pixels a thing moves. The accepted c4 drops from 8.5 to 2.6
  into its hold, so a bar of 3× on one side would flag it. The entries state observations.
- A rule against `dissolve` as a method, or a preferred fir candidate. The fir's c2 joins a still to its lit copy by
  `dissolve` on an accepted page, and he named no candidate.

## Candidates for the reveal skill and the hooks (the main thread decides)
1. Falsification gate of `SKILL.md`, one more line: "a number read where the fix was made cannot contradict the fix; crop
   native-size frames beside the render before, or read it another way". Five claims of these two loops failed so.
2. A plan check before a full render, as a script or a hook on `plans/**/*.json`. It would print three warnings: a held
   inner still; 4 or more in-betweens on a leg with a big move; a `dissolve` between two different photos in a long chain.
   It must fire on the fir's round 1 and on the snowman's c1 and c2. It must stay silent on the fir's lit copies and on
   c4's moving hold. Neither case was run.
3. A template for the skeptic's brief: his rules quoted, minutes and a call cap, a "reads as morph or dissolve" column
   with the pixels moved, and the sentence that the verdict is not his grade.
4. The agent output contract, one more line: write the file first, correct it after, and name what the budget cut.
5. Phase 4, one more line: a grade given inside another order gets its own DECISIONS line and closes the loop's open
   backlog rows. Today's main thread wrote the line; one backlog row still reads as open (below).

## Owed in the studio (section 10 of the playbook; the main thread's files)
- The hints on the jump and on the double-exposure share (`registry/hints.py`, the entries that cite the playbook's
  section 6): the first misses a kick and a brake, the second is absent on dissolve frames.
- The rulings table (`registry/rulings.py`) has no row for a held inner still or for a dissolve in a long chain. A row on
  the method alone would warn on the accepted fir c2.
- The playbook says the recipes of its section 4 are the studio's data. A search of the package for "recipe", "situation"
  and "first candidate" found none. The same search matched "big move" in one hint sentence (`hints.py:624`).
- The plan keys, the pin and the develop step (backlog T133, T129, T126).

## Records that disagree with their data
- "29 landmarks per still" (the snowman sheet, line 215; the page; DECISIONS 2026-12-24 tenth line): stills 10 and 11 hold
  29 each. Still 9 holds 21, because the vest and the gun are not in that photo (`plans/pins/snowman_outline.json`).
- `benchmarks/runs/2026-12-24/snowman/in/snowman/anchors.json` names a scratch plan, `c4_gun.json`. Its 2.15 % of folds on
  9.png to 10.JPG belongs to that trial and not to the accepted clip.
- `AGENTS.md` says the project's copy of the `no-slop` skill and the global one are kept identical. They differ today in
  six files, `SKILL.md` and `slop-check.py` among them (`diff -rq`). Both checkers were run on the texts of this track.
- Backlog T130 (the thaw's leg from 13.JPG to 14.JPG) still reads as open; it may close on "snowman was ok".

## Constraints discovered
- The studio's registry and its tests cite the playbook's sections 2, 3, 5 and 6 by number, so the numbers are fixed.
- `DECISIONS.md` was compacted while this track ran. The playbook cites dates and ordinals, which hold in the archive and
  in the digest; line numbers would not.

## Confidence: 90%
The figures were read from the reports or computed from the run folders. Which page or candidate two of his grades
cover is the main thread's reading, and the playbook says so.

## Gaps
- No clip was watched at speed, in December or today. Every fault on record comes from still frames.
- The cause of the disagreement between verdict and grade is known in part only. Four clips are too few for a rule.
- The probe's look at 960 px, the blotchy `repaint` draft and the refused soft pairs rest on the memory leaves alone.
- The cold read of the prose pass was not run on the playbook or on this report. The checker reports no block on the added
  text. Three blocks remain in older text of the playbook, which this track did not touch.
- No studio test was run after the edit; no code changed. Whether a probe at the canvas size shows the see-through body
  was not tested, and the playbook marks it UNVERIFIED.
- Tool failures, each repeated with success. The script that writes the additions stopped twice: once on a wrong pattern
  for his quotes, once because the compaction had moved the December lines into the archive. One command that read the
  step series exited with code 1, because it looked for brief files that do not exist.
