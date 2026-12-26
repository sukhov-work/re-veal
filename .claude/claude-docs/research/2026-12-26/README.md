# Research reports of 2026-12-26 (the slice of `reveal.py`, the studio's phase C, the page's restructure, phase D's design; DECISIONS 2026-12-26)

Sixteen reports and nineteen briefs, copied verbatim from `benchmarks/runs/2026-12-26/studio/agents/` (gitignored), each with a provenance header. The owner's standing order of 2026-10-17 asks for it ("record useful researches … as persistent documents"). They are research artifacts: a claim carries its author's own confidence and gaps. The evidence folders, the screenshots and `c_function_inventory.json` stay in the run folder on the laptop.

Read them in this order. Names like "builder C1" are the briefs' own: C1 built the align flow's backend, C2 the wall stages, P1 the page, P2 the align panels, T1 the slice of the tool.

| # | File | Author | What it holds |
|---|---|---|---|
| 1 | `c_design.md` | the main thread | the design note: 50 decisions in five parts, the contracts (`geometry.json`, `annotations.json`, the align view, the argv), the owner's four answers, the ownership table |
| 2 | `c_align_research.md` | the align research subagent | `reveal.py align` as a backend: its files, exit codes, timings; the inliers of match_4 (0 of 481 on the painted box); the core's stages and acceptance values |
| 3 | `c_tool_research.md` | the tool research subagent | the wall pairs' method as a mode of the tool: the map, three shapes compared, the harness checks proposed, the md5 anchors that hold for pixels only |
| 4 | `c_ux_critique.md` | the UX research subagent | the old page scored 22 of 40 from a cold start with 68 jobs; 21 frictions; three structures, one prototyped and measured; the build order |
| 5 | `c_function_inventory.md` | the same subagent | the contract of the restructure: 154 kinds of control over 25 stages, 31 keyboard rows, 35 routes, 559 hint rows |
| 6 | `c_leftovers.md` | the leftovers audit | backlog rows T74 to T134 checked against the code; three new defects (N1 to N3); the set to fix now |
| 7 | `c_leftovers_build.md` | builder W2-A | seventeen rows fixed in the package; the record names its server; `loop_seq.py` byte-identical on two plans |
| 8 | `c_tool_build.md` | builder T1 | the mode `surface`, `--frame after`, `--emit`, seven fine-tune inputs; 102 harness checks; the floor of 0.85 and its two populations |
| 9 | `c_align_build.md` | builder C1 | the align flow's backend: stages, routes, the align view with a real example, 71 hint rows, the acceptance on the real tool |
| 10 | `c_wall_build.md` | builder C2 | the completed export, the joint measure and the skeptic's request; what differs from the design's sketch; the md5s reproduced |
| 11 | `c_page_build.md` | builder P1 | the start screen, the next bar, the grouped strip, the folding inspector, the Judge panel; the measurements, the parity table, five deviations |
| 12 | `c_align_panels.md` | builder P2 | the align panels and the drawing tool; 54 of 54 checks with real clicks; what the views do not return |
| 13 | `d_research.md` | the phase D research subagent | the box, the models, "improve on the box" designed to its contracts and tests, six slices, five questions for the owner |
| 14 | `c_loops_lessons.md` | the loops docs subagent | 38 additions to the loops playbook and what was left out; candidates for the skill and the hooks |
| 15 | `c_compaction.md` | the compaction subagent | DECISIONS round 13 with its proof |
| 16 | `c_docsync_tool.md` | the docs subagent of the slice | twelve documents synced to the slice and the leftovers; the backlog's recount; DECISIONS round 14 |

Pending: these reports were not finished when this folder was written (2026-12-26, evening). The main thread copies them and fills the rows.

| File | Author | What it will hold |
|---|---|---|
| `c_review_tool.md` | the review of the slice (brief `briefs/w5a_review_tool.md`) | pending |
| `c_review_studio.md` | the review of the studio against the hard constraints (`briefs/w5b_review_studio.md`) | pending |
| `c_critique_final.md` | the critique of the rebuilt page with a cold drive of the align flow (`briefs/w5c_critique.md`) | pending |
| the fix round's report | the builder of the fix round | pending |
| `c_docsync_studio.md` | the docs subagent of the studio (`briefs/w5d_docsync_studio.md`) | pending; it is written, and refreshed once after the fix round |

`briefs/` holds the main thread's briefs, `shared_context.md` first. The first letter pair of a name is its wave: `w1` research, `w2` and `w3` builds, `w4` the panels, `w5` the reviews and this folder's sync.
