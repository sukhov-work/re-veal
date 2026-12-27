---
reader: the main thread, then whoever writes the amendment after the fix round; none saw this session
shape: report
date: 2026-12-27
---
# DOC-2: the design records after the editor build

**The six documents describe the editor as it stands in commit a337c86, and the sequence flow as uncommitted.** Every sentence
that became false has a dated amendment beside it; no old sentence was rewritten. Written 19:05 to 19:20 on 2026-12-27.
I edited documents only, committed nothing and ran no test. The prose checker finds as many blocks in each file as before.

**Asked of the main thread**
1. Read "Where the brief and the sources differ" and object if a choice there is wrong.
2. After the fix round, amend the places in "Left for the amendment".
3. When the sequence flow is committed, take out "uncommitted" at the places in the last table.

## What changed

| Document | Where | What |
|---|---|---|
| `.claude/claude-docs/STUDIO.md` | section 13, the last part, "What the editor session built (2026-12-27)", 51 lines | what was built, eight measured results with their reports, the default paths, the gates, four rulings he has not judged, the three reviews, the fix round, the known faults, what the part before it says and no longer holds, what is not built |
| the same | section 9 | row D re-ranked, a new row E, a table with the status of the six slices of phase D |
| the same | the header, sections 2, 3, 4 and 5 | one dated note each, which points to section 13. Section 4 names six new files of a job folder and the rule on grades that no longer refuses a render |
| `PRODUCT.md` | purpose, positioning, terms, first principle | the editor for its one user; what stays true, with the look as the exception to "offline"; seven terms in a table; the two uses of the word "sequence"; the first principle holds for a review page only |
| `DESIGN.md` | colours, the amber rule, layout, start screen, eight new components, two Do and one Don't | the frontmatter did not change, since no sheet changed a token |
| `.claude/claude-docs/EXPLORATION_PLAN.md` | rows UI3, UI4 and UI5, and one row in the log | one dated sentence a row |
| `.claude/skills/reveal/references/loops.md` | the end of section 10 | nine lines |
| `.claude/skills/reveal/SKILL.md` | the domain table, the tier table, the anti-patterns | three changed lines, three new rows |

## Where the brief and the sources differ

| The brief | Written | Source |
|---|---|---|
| row D was re-ranked by the owner's order | by the main thread, from his order | DECISIONS 2026-12-27, third line: his words name the features, not their order against the box stage |
| the mark colours' values are in `marks.css` | they are in `registry/marks.py`; the sheet receives them as `--c` | `registry/marks.py:12-19` |
| two paid looks ran with no press | two looks started in a probe, with a stand-in for the paid program | `e_review_studio.md`, finding F1 and "What was not checked" |
| a proposal's card | a flat block under a line, which the reports call a card | `web/css/look.css`; `DESIGN.md` forbids cards |
| scoped refusals in `rulings.py` | rulings under a condition, which warn and never refuse | the docstring of `registry/rulings.py` |
| the box stage's row of the plan | the pointer stands at the end of row UI5 | the plan has no row for that stage |

The word "take" is not on the page of a337c86. `PRODUCT.md` and `DESIGN.md` say that the brief of the fix round asks for it.

## Left for the amendment after the fix round

| Place | What will change |
|---|---|
| `STUDIO.md` section 13 | the result of the round; a chain that waits after a restart (`paused`); the ceilings on looks and dollars; the counts of the gates |
| `STUDIO.md` section 9, row E | "not ready for his eye" |
| `STUDIO.md` section 4 | the new state of `chain.json`, and jobs that can be put away |
| `DESIGN.md` | "The takes", "The timeline" (frames in the bars, a bar for the camera), "The right panel" (plain names, dimmed settings), the paragraph under the Don't list |
| `PRODUCT.md` | the sentence on what does not work as a tool yet; the term "a take" |

The sequence flow was uncommitted at the time of writing. Correct these with its commit: `STUDIO.md` sections 2, 9 (row E and
slice T164) and 13; `DESIGN.md` "The timeline"; `PRODUCT.md` the purpose; `EXPLORATION_PLAN.md` row UI4 and the log row.

## What I could not verify

- **The gates of the sequence flow.** `e_b5c_sequence_verify.md` was empty at 19:13, and `e_b5b_sequence_flow.md` has a placeholder
  where its gates belong. The documents say UNVERIFIED.
- **Measured numbers** are quoted from the reports. I read the code behind the shapes, the names, the colours and the table counts,
  and ran nothing.
- **The first-cut and preview times differ between reports** by a few seconds. I took the builders' own (`e_b2b_first_cut.md`,
  `e_bw_editor_wiring.md`), which DECISIONS quotes. The drive measured 7.5 s for the loop's first cut and 5.4 s for a pair's preview.
- **No reader without context** read the changed documents.

## Found on the way

- `e_acceptance.md` changed its verdict while I wrote: checks 1 to 8 pass, 9 and 10 fail. The documents hold the version of 19:13.
- `STUDIO.md` section 7, the table of what each script needs, does not name the flags of 2026-12-27. The brief leaves that section
  out; section 13 names the scripts.
- `AGENTS.md` counts six acceptance drives, and `studio/tests/acceptance/` holds six files: the sequence flow and the editor have none.
