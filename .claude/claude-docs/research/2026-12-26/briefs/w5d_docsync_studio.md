<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w5d_docsync_studio.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief DS-B: the studio's documents after phase C and the page's restructure (a docs writer; report `../c_docsync_studio.md`)

Today the studio gained a fourth flow (align), two wall stages, a restructured page and seventeen leftovers of phase B. The code is in commits c404ac1 and 8d04591 and in the working tree (the align panels). A review round and one fix round still follow, so numbers that count tests, hints or routes are written from the tree as it is and dated; the main thread asks you for a short refresh after the fix round. You write documents only, and you change no fact: every number is quoted from a builder's report or measured by you from the tree, with its source.

Sources, all under `benchmarks/runs/2026-12-26/studio/agents/`: `c_design.md` (the design note: 50 decisions, the owner's answers, the ownership table), `c_align_research.md`, `c_align_build.md`, `c_wall_build.md`, `c_page_build.md` (its "Rows to amend" and "Five deviations", all five accepted by the main thread), `c_align_panels.md`, `c_ux_critique.md`, `c_function_inventory.md`, `c_leftovers_build.md`, `c_docsync_tool.md` (its list "Left as they were" is yours now), `d_research.md` (phase D's design, built in the next session).

The owner's words of today that the documents must carry, verbatim where quoted:
- his order (DECISIONS 2026-12-26, first line) and his four answers on the design (fourth line);
- his four answers on phase D, given at 19:50 in the session's question dialog:
  - how much of phase D tonight: "whole first sclice but can schedule for immediate next session if too big" (it is scheduled for the immediate next session: at 19:52 phase C's review and fix rounds were still ahead);
  - the default model: "FLUX.3 distilled (Recommended)";
  - may the studio reach the box on his press: "Yes, on my press (Recommended)";
  - the quiet time around the box's reloads: "30 minutes".

## What you sync (each file is yours until you report; history is never edited, an amendment is dated)
1. `.claude/claude-docs/STUDIO.md`:
   - section 9 row C marked built with its acceptance results and row D with his answers and the next session's first slice;
   - section 13 gains the dated paragraphs "What phase C built" (the leftovers, the align flow, the wall stages, the page's restructure; who built, the gates, the acceptance, the counts) in the form of the phase B paragraphs;
   - section 14 gains a dated amendment (the chip rule that fired on match_4 and its replacement; the acceptance statements corrected by `c_design.md` Part 4; the stages as built against its table; decision 13a's import);
   - sections 3, 5 and 7 gain dated notes where the page's structure, the routes and the align row changed (`c_page_build.md`, "Rows to amend");
   - the stale lines `c_docsync_tool.md` names.
2. `DESIGN.md`: the rows `c_page_build.md` lists, amended with the date (Layout, the stage strip in its two sizes, Buttons, Navigation, Inputs) and three new component rows (the start screen, the next bar, the Judge panel) and the drawing tool. Keep its named rules and its frontmatter tokens unless a built value contradicts one; then say which.
3. `PRODUCT.md`: the product purpose and terminology where the align flow and the fourth task change them; nothing invented.
4. `studio/ARCHITECTURE.md`, `studio/GUIDE.md`, `studio/README.md`: the as-built map (modules, the 13-plus scripts and their load order, `FLOW_UI`'s keys, the routes, the test layers with today's counts and wall times, the known defects table). The owner's guide rewritten for the new structure, short, as he ordered it on 2026-11-05 ("very concise no-slop start and usage guid"). The guide holds: start, the four tasks from the start screen, one walk of each in numbered steps, the keys, where the files live. These three pass `make -C studio prose` at 0 blocks.
5. `.claude/conventions/studio.md` (the layout, the page's rules, the restart rule, the tests), `contracts.md`'s studio section (routes, shapes: the align view, `annotations.json`, `geometry.json` as read by the studio, the record's new keys), and the stale lines of `verify.md`, `naming.md` and `error-handling.md`.
6. `.claude/skills/reveal/references/studio.md`: a section "What phase C taught the routine (2026-12-26)", at most eight lines, from what the reports show worked and failed. For example: a function inventory as the contract of a restructure; parallel builders by file ownership with a design note first. Other examples: a builder's question to the main thread about a file outside its list; text tests for a page no test can run; two reviewers and a critique in one wave. And `references/tracked-backlog.md`: close the page-side halves the page builder fixed (T87, T93, T104, T106, T107, T118, T121), add rows for what the five builders' reports list as left or found (each with its pointer), add the rows of phase D's slices, recount the header from the table.
7. `.claude/claude-docs/EXPLORATION_PLAN.md`: row UI5 and its log (phase C built; phase D designed, its first slice next).
8. The research copies: every report named under "Sources", plus `c_tool_research.md`, `c_tool_build.md`, `c_loops_lessons.md`, `c_compaction.md`, `c_leftovers.md` and `c_docsync_tool.md`, copied to `.claude/claude-docs/research/2026-12-26/` with a provenance header (who wrote it, when, for which brief, where the evidence folders are) and a `README.md` there that lists them in reading order, as `research/2026-11-05/README.md` does. The briefs under `briefs/` are copied too. The review round's reports come later; leave their rows as pending.
9. `.claude/claude-docs/DECISIONS.md` and its archive, a fold only: the file holds about 96 KB against its 100 KB budget and still owes several lines. Fold the era digests 2026-10-30, 2026-11-01 and 2026-11-04 by the file's own fold rule (`c_compaction.md` and `c_docsync_tool.md` show the method and the proof). Append nothing.

## Lines you draft for the main thread (in your report, not in `DECISIONS.md`)
In the form of today's fifth to eighth lines, each with numbers, a verification tier, `[tier: …]` and `[revert: …]`. (a) The align flow and the wall stages (built by C1 and C2; the acceptance values; what waits). (b) The page's restructure (the measured before and after; the parity; the five deviations ruled; the detector). (c) His four answers on phase D and the schedule. (d) The fold you made. The review and fix rounds get their own line later.

Run the no-slop checker on each document's new text. Never commit. No git command that changes the working tree.
