---
reader: the main thread that commits these documents, then a cold session
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-27, of benchmarks/runs/2026-12-26/studio/agents/c_docsync_studio.md (gitignored). Its author is the docs subagent of the studio (Opus 5.6). Its brief is briefs/w5d_docsync_studio.md. The evidence stays beside the original: c_docsync_probe/. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the docs subagent of brief DS-B (briefs/w5d_docsync_studio.md), Opus 5.6. It edited documents only. Nothing was committed. Every count was read at commit 8d7a755. -->

# The studio's documents after phase C, synced on 2026-12-26

## Findings: DS-B docsync

**Verdict.** The sixteen documents of the brief are in line with commits c404ac1, 8d04591 and 8d7a755. `DECISIONS.md` is at 88,985 bytes after a fold of three digests. The four drafted lines take 5,616 bytes, which leaves 5,399 for the line on the reviews and the fix round. `make -C studio prose` reports 0 blocks. I ran no test, no gate and no server.

The paragraph above is the first pass (commit 6fbf5f6), and so are the sections from "Per file" to "Left as they were". The next section is the refresh after the fix rounds. Where the two differ, the refresh holds.

## The last sync (2026-12-27, 01:34 to 02:00)

**Verdict.** The documents follow the second look that runs at once, uncommitted in the tree when I read it. `DECISIONS.md` holds 95,636 bytes after one more fold; the drafted line takes 2,150, which leaves 2,214.

**Asked of the main thread**
1. Append the line below and put your own numbers for `make qa`, `make test` and the drives where it says GATES.
2. Tell the owner about the managed hooks in the child (T180), or say that you decided not to.

| What | Result |
|---|---|
| The fold, round 16 | the digest of 2026-10-18, the oldest unfolded one: lines 118 to 122 at 1105cad, 5 lines, 5,662 bytes, md5 e1a6cb921a432e434366e06994502abf. Cut back out of the archive (lines 411 to 415) it equals HEAD's lines. The archive's first 645,349 bytes are unchanged, and your uncommitted line of 2026-12-27 is kept as it was. The 2026-11-05 digest you named is the next one |
| `STUDIO.md` | section 13, the dated paragraph; notes in sections 2 and 5; his two answers under section 9's table |
| `studio/ARCHITECTURE.md`, `GUIDE.md`, `README.md`, `conventions/studio.md`, `contracts.md` | the stage, the argv, the view keys, the environment name, the fake, the constraint on connections, the counts |
| The backlog | 183 rows, 128 open, 3 answered, 1 deferred, 51 closed. New: T180 to T183. T74 answered in part. T161 and T162 carry his answers of 2026-12-27 |
| The research folder | `c_second_look.md` and the brief `w7a_second_look.md` added; three long sentences of that brief are split in its copy |

Counts at 1105cad with the uncommitted tree: 783 unit, 39 integration and 7 acceptance tests collected; 721 hint rows (44 of the shell); 42 routes; 18 stage names; 65 Python files, 15,012 lines; 16 scripts; 93 files and 559 dependencies checked, 19 forbidden names.

**Gaps.** Every result of the second look is its builder's; I read the code and ran no gate but `make -C studio prose`. No cold reader read the changes.

### The drafted line of 2026-12-27

- **2026-12-27 (second) — a second look runs at once: one press starts Claude on the clip, and the page shows what it does.** Owner order, in the line above: "why i dont get immediate claude run and result ( transparent with output in browser? Fix it, also model should be claude 5.6 now". A shared stage `look`, in no flow's list, runs `scripts/research/second_look.py`. The script starts `claude -p` with the brief `scripts/research/second_look_brief.md`, prints its transcript in plain lines and puts a checked verdict in place. The argv: `second_look.py --request … --out <job>/answers/<request>.json --claude <program> --model claude-opus-5-6` (Sonnet 5.6 is the second choice). The child runs in safe mode without the project's settings, hooks or MCP servers. It has four tools, writes in one folder, and its python runs in a sandbox without a network. The server still opens no connection; the child does, on his press only, and `AGENTS.md` has the sentence. The request file stays the second way: a session can answer it, and it is the only way where no `claude` program is found. One real run on a clone of his job (`snap-morph_1p5s`, 45 frames): NOT READY with a report and five crops in 57.3 s, $0.41 at list price. A second one was re-attached after a restart and cancelled. Gates: the builder's runs passed `make qa` with 783 unit tests and `make test` with 822; ten mutations red; the detector 0 in 15 scans. GATES. Open: the managed hooks that also run in the child (T180), no cap on the cost (T181), the loop, align and director flows never run for real (T182), python that can read outside the home folder (T183). T74 answered in part. The file dialogs he ordered are T179, not built. Compaction round 16 the same night: the digest of 2026-10-18 (5 lines, 5,662 bytes, md5 e1a6cb921a432e434366e06994502abf) moved byte-verbatim to `DECISIONS_ARCHIVE.md`, and a fold of a heading and 5 lines stands in its place. `DECISIONS.md` went from 99,390 to 95,636 bytes. Verification: harness-tested; real-pair-VERIFIED for the pair flow, one clip. [tier: Deep] [revert: `git revert` of the commit; the request file still works without it]

## The refresh after the fix rounds (2026-12-26, 22:28 to 23:10)

**Verdict.** The documents follow the tool's fix round (commit 29ffc56) and the studio's (uncommitted when I read it). `make -C studio prose` and every report of `research/2026-12-26/` read 0 blocks. The fifth drafted line takes 2,176 bytes; `DECISIONS.md` holds 94,601, so 3,223 stay free.

**Asked of the main thread**
1. Append the line "(fourteenth)" of the section "The fifth drafted line", and put the studio's commit hash where it says "the studio fix commit".
2. Copy a report again if you change it: `python3 c_docsync_probe/copies.py` makes all the copies again. The ones of `c_studio_fixes.md` and `c_studio_fixes_verify.md` are the final texts of 23:05.

### What the refresh changed

| File | What changed |
|---|---|
| `HANDOFF.md` | Section 7: 108 checks, a paragraph on checks 103 to 108. Section 2a: the size the mode `surface` needs and the matcher's self-test. Section 11: four rows (the guard on the two photos, the refusals with the two decisions that hold for the old modes only, what the two floors rest on, the count) |
| `AGENTS.md` | the harness count; the acceptance line (six drives, 10 to 15 min: 15 at 16:18, 10 at 22:27); one line anchor |
| `STUDIO.md` | Section 13: "The review round and the fix rounds". Section 14: the spread rule with its 20 fits, the chip's two texts, the refusals. Five sentences of the first pass that the fix round overtook |
| `DESIGN.md` | Hints and the loop's plan as new components; the bar in two lines, refused fields, a changed setting, the "?" |
| `studio/ARCHITECTURE.md`, `GUIDE.md`, `README.md` | the counts, the photo route, the Runner's key, the browser's keys, two defects closed; the three matches, a new tab, "they do not match…" |
| `conventions/` | `architecture.md` and `contracts.md` at the lines of 29ffc56; the guard; `field` on a refused form; 405; the photo route; `testing.md` and `error-handling.md` with checks 103 to 108; `studio.md` with the import contract's dated row and the rule on what the browser keeps |
| `EXPLORATION_PLAN.md` | row UI5, one sentence |
| `tracked-backlog.md` | the recount below |
| `research/2026-12-26/` | seven reports and three briefs added, 46 files in all with the README; every provenance header rewritten in sentences of 40 words or fewer |

**The backlog:** 176 rows, 121 open, 3 answered, 1 deferred, 51 closed.
- Closed: T135, T137, T144, T147, T148, T149, T158. T135 is not in the builder's list; its row and the review's finding F2 are the same defect.
- Closed in part: T150, T154, T155, T159. Amended: T96, T105, T141, T142.
- Added: T168 (the two contested floors), T169 (`warmup` and a damaged file), T170 (three runs that stop the harness), T171 (a third photo in the output folder), T172 (the 15 %), T173 (the tile names), T174 (boxes on another reference still), T175 (one key with two units), T176 (two refusals that still miss their cause).
- Two items you named have a row already, so I amended it and added none: check 89 is T142, and the loop's three sentences that say "he" are T155.

**The counts**, read by `c_docsync_probe/measure.sh` on 29ffc56 with the uncommitted studio fix round, after the verifier's last edit:

| Count | First pass | Now |
|---|---|---|
| unit, integration, acceptance tests collected | 709, 36, 7 | 752, 37, 7 |
| passed, by the main thread's runs | `make qa` 709; `make test` 744 at 8d04591 | `make qa` 752; `make test` 789; both again by the verifier at 22:57, after its last edit |
| the acceptance drives | 6 of 6 at 8d04591 | 6 passed in 593 s, before the verifier's fixes of six cut texts (`accept2.log` in the session's scratchpad) |
| hint rows | 711 | 714: loop 297, pair 67, director 195, align 118, shell 37 |
| routes (shared) | 41 (27) | 42 (28) |
| Python lines; imports checked | 14,535; 538 | 14,793; 544 |
| the harness | 102 | 108 |
| the page's score | none | 27 of 40 before its fix round; none after it |

**The checker on the research folder:** 0 blocks on the README and on each of the 23 reports. The copies of the briefs under `briefs/` keep blocks in the main thread's own verbatim sentences; none is on a header.

**Gaps of the refresh**
- The spreads are the builder's measurements. Of the seven the critique had measured, six agree and `wall_2` in the surface mode differs by 0.1 point. His 35 mutations and his drives are quoted as his.
- I read the change behind each of the seven closed rows in the working tree's diff. I ran no test of theirs; the gates are the main thread's and the verifier's.
- The studio's fix round was uncommitted, so the closed rows name "the studio's fix round" and no hash.
- The drives did not run again after the verifier's fixes of six cut texts. By its report no test pins a sentence it changed.
- `HANDOFF.md`'s sentences on checks 98 and 106 were checked against `harness.py`; those on 103 to 105, 107 and 108 follow the builder's report.
- No reader without context read the changed documents.

### Per file

"Blocks" is what `slop-check.py` reports on the file's new text.

| File | What changed | Blocks |
|---|---|---|
| `.claude/claude-docs/STUDIO.md` | Section 9: row C BUILT with its results and what it lacks, row D with the six slices, and his four answers on phase D in a table. Section 13: "What phase C built", with the before and after of the restructure. Section 14: a dated amendment (the chip rule replaced, the stages against the table, five acceptance statements corrected, the import). Dated notes in sections 2, 3, 4, 5, 7 and 8 | 1, an older sentence of section 4 that my addition follows |
| `DESIGN.md` | Layout, the strip in two sizes, Buttons, Navigation, Inputs and the viewer amended. New: the start screen, the next bar, the Judge panel, the drawing tool, the overlay colour | 2, both older texts I added to |
| `PRODUCT.md` | The four tasks in the purpose; four terms; the default image model of phase D | 1, the older list of terms, 8 words longer |
| `studio/ARCHITECTURE.md` | A phase C section, nine new modules and seventeen amended rows, a section on the page with the scripts' load order and the keys of `FLOW_UI`, the argv, the tests, the fakes, the constraints, the known defects | 0 |
| `studio/GUIDE.md` | Rewritten: start, how the page works, the four tasks in numbered steps, judging, the keys, the files; about 1,100 words | 0 |
| `studio/README.md` | Four flows, the align job's folders, the copy into `fixtures/`, the six drives | 0 |
| `.claude/conventions/studio.md` | The layout, the page's rules, the ownership of a record, three stage keys, the tests | 1, the layout tree in its code fence |
| `.claude/conventions/contracts.md` | Six new studio rows (the routes, the align view, `annotations.json`, `geometry.json` as the studio reads it, the job folder, the skeptic's request) and seven amended ones | 0 |
| `verify.md`, `naming.md`, `error-handling.md` | The stale lines of `c_docsync_tool.md`; the harness count is a pointer to `HANDOFF.md` section 7; two recipes for the new options | 0 |
| `references/studio.md` of the reveal skill | "What phase C taught the routine", seven lines | 0 |
| `references/tracked-backlog.md` of the reveal skill | See "The backlog" | 1, the header's list of row ids; 0 in the new rows |
| `.claude/claude-docs/EXPLORATION_PLAN.md` | UI5 and its log row; notes on UI2, UI3 and UI4 | 0 |
| `.claude/claude-docs/DECISIONS.md`, `DECISIONS_ARCHIVE.md` | The fold; no dated line | 0 |

No token of `DESIGN.md`'s frontmatter was changed. One named rule gained a clause: the One Amber Rule now says that amber also marks the shape being drawn on a photo, as the page builds it. The mask colour, magenta #ff00ff, is in no token; it exists since phase B and is now written down. One sentence of the layout was never built and says so now: the rail does not collapse to icons below 1100 px.

### The backlog

167 rows, T1 to T167, without a gap: 119 open, 3 answered, 1 deferred, 44 closed. A script counted them and checked that every row has five cells.

| Change | Rows |
|---|---|
| Closed, the page's half built | T87, T93, T104, T106, T107, T118, T121 |
| Amended | T88 and T119 (exercised on real renders by the drives), T96 (the grades), T105 (the frame's new shares), T143 (how the studio shows that exit code) |
| Added from the builders of phase C | T144 to T159 |
| Added from the design of phase D | T160 to T165, one per slice, and T166 (the layer weights are gone from this laptop) |
| Added from my check of section 14 against the page | T167: the groove maps are not drawn, and a clip's ends and seam are checked by the acceptance test only |

Eight pointers of T135 to T143 now name the copies in `research/2026-12-26/`; one names a log that exists on this laptop only.

### The fold (round 15 of the compactions)

| Round | Digest | Lines at 8d7a755 | Lines / bytes | md5 | In the archive at |
|---|---|---|---|---|---|
| 15a | 2026-10-30 | 127–132 | 6 / 6,046 | edb6a4317cec6e5a1e45c43bd27f4141 | 383–388 |
| 15b | 2026-11-01 | 133–137 | 5 / 1,826 | 733ab666468f753707f9f7b7abd913fa | 392–396 |
| 15c | 2026-11-04 | 138–145 | 8 / 3,440 | 8c38620bd56c18f0d67c7f215a58f7ce | 400–407 |

| File | Before | After |
|---|---|---|
| `DECISIONS.md` | 186 lines, 96,122 bytes | 184 lines, 88,985 bytes |
| `DECISIONS_ARCHIVE.md` | 379 lines, 633,569 bytes | 407 lines, 645,349 bytes |

Proof, run on the installed files:
- Each block, cut back out of the archive, equals the same lines of `git show HEAD:` byte for byte. Its md5 stands in the archive's heading and in the Compactions table.
- The first 633,569 bytes of the archive are the committed archive.
- `DECISIONS.md` lost 19 lines and gained 17: three headings, eleven fold lines and three table rows.
- Every quotation and every md5 of the folds is a substring of the digest it came from.

The folds take 3,605 bytes with their headings. They keep what he accepted and refused, the taste rules, the open rows and the pointers. The renders' steps, the skeptic's counts and most md5s are in the archive only. Nobody else has read what the folds keep.

### The four drafted lines (appended by the main thread in 6fbf5f6)

The checker reports 0 blocks. The ordinals tenth to thirteenth are placeholders: renumber them if another line goes in first.

- **2026-12-26 (tenth) — phase C of the studio is built: the align flow, and the wall pairs' stages in it (commits 8d04591 and 8d7a755; `STUDIO.md` sections 9, 13 and 14).** A fourth flow runs Reveal's own features on the studio's shell: import, align into one folder per mode, review, export. The subject's outline and the boxes to keep are drawn on the photos and saved in `annotations.json`. A stage copies a pair into `fixtures/` on his press and leaves the catalogue row to a session. Two stages run `wall_pairs.py`: the completed export and its joint measure. A field on an export reads "field ungraded" until a skeptic's answer names it. Section 14's chip rule is replaced: it would have fired on match_4, a correct pair with 0 of 481 inliers on its painted box. The six acceptance drives passed at 8d04591. match_4 gives 481 inliers, 0.79 px and 94 twice, its export 7c8c5f5f965a36bff6de9698ae38261a; mismatch_3 is refused; `wall_1` and `wall_2` give 423 and 169 groove inliers, 1.18 and 1.41 px, and their clips and masks at the recorded md5s. The control shift reads (2.07, −1.54) on `wall_1` for (2.0, −1.5), and 0.25 px off in y on `wall_2`. The panels passed 54 of 54 checks with real clicks on a clone. `make qa` passed with 709 unit tests at 8d7a755, `make test` 744 at 8d04591. Waits: two reviews, a critique and a fix round; the readers in this flow (T151); a first copy into the real `fixtures/` (T150); a picture of a photo given by path (T147). UNVERIFIED: his eye. Verification: harness-tested; real-pair-VERIFIED on match_4, mismatch_3, `wall_1`, `wall_2`. [tier: Deep] [revert: `git revert` of both commits, the page's restructure with them]
- **2026-12-26 (eleventh) — the studio's page is restructured inside the light table (commit 8d04591).** His order: "revamp UX and UI design, make it intuitive and straightforward ( without loosing functions)". A cold critique scored the old page 22 of 40: nothing named the next step, and starting a job was below 68 rows. The page now has a start screen with the four tasks, a strip in groups, a bar that names the next step and holds the screen's one amber button, a folding inspector, and one panel for the second look, the page and the grades. A first loop draft takes 5 clicks and 1 typed field (13 and 8 before). The loop's frame shows at 56.2, 35.2 and 29.5 % of its source at the three window sizes (46.2, 23.4 and 17.8 %). The rail is 6 Tab stops (72). Against the function inventory 153 of 154 kinds of control, all 56 knobs and all 31 chip keys are there; the one dropped is a read-only copy. The main thread accepted five deviations from the plan (`c_page_build.md`). The detector found 0 on 63 screens and 3 URL scans; 52 of 52 key presses pass. T87, T93, T104, T106, T107, T118 and T121 CLOSED; T144 to T159 and T167 filed for phase C. Two things wait for his eye (T159): the strip's small pictures, and a new tab that opens on the start screen, where he had said "studio reopens last job is ok" (T77). The rebuilt page has no score yet. Verification: harness-tested (`tests/test_page.py`, text only); driven in a browser on clones of his jobs. [tier: Deep] [revert: `git revert` of 8d04591, which also holds the align flow's backend; the large strip is one press away]
- **2026-12-26 (twelfth) — the owner answered four questions on phase D; its first slice goes to the immediate next session.** Asked at 19:50 in the session's question dialog, after the design (`research/2026-12-26/d_research.md`). How much of phase D tonight? "whole first sclice but can schedule for immediate next session if too big". The main thread scheduled it: at 19:52 phase C's reviews and its fix round were still ahead. The default model that improves a picture? "FLUX.3 distilled (Recommended)". It replaces the klein 9B of `STUDIO.md` sections 2 and 5, which cited no ruling; klein 9B stays as the quick try. May the studio reach the box on his press? "Yes, on my press (Recommended)". `AGENTS.md` gains its sentence when the slice is built. The quiet time around the box's 06:00 and 18:00 reloads? "30 minutes", on each side, on the box's clock, which is two hours behind the laptop's. Phase D has six slices (T160 to T165). The first is "improve on the box": one stage in every flow that sends a picture and a prompt over ssh and brings the result back beside its input. Found on the way: the weights of the layer source are gone from this laptop, so no new photo can get element layers (T166). Nothing of phase D is built. Verification: his answers in the dialog; the design rests on one read-only probe of the box. [tier: Deep] [revert: none; a record]
- **2026-12-26 (thirteenth) — Compaction round 15: three era digests folded, and the studio's documents synced to phase C.** The digests of 2026-10-30 (md5 edb6a4317cec6e5a1e45c43bd27f4141), 2026-11-01 (md5 733ab666468f753707f9f7b7abd913fa) and 2026-11-04 (md5 8c38620bd56c18f0d67c7f215a58f7ce) moved byte-verbatim to `DECISIONS_ARCHIVE.md`: 19 lines, 11,312 bytes. A fold of a heading and two to five lines stands in each one's place. The Compactions table has the rows 15a to 15c. Each block was cut back out of the archive and equals its lines at commit 8d7a755. `DECISIONS.md` went from 96,122 to 88,985 bytes before the tenth line. The same track wrote phase C into `STUDIO.md`, `DESIGN.md`, `PRODUCT.md`, the package's three documents, five conventions, the skill's studio reference and the plan. It copied 16 reports and 19 briefs to `research/2026-12-26/`. The backlog holds 167 rows, 119 of them open. [tier: Quick] [revert: `git revert`; the archive holds the three blocks]

### The fifth drafted line (after the fix rounds)

- **2026-12-26 (fourteenth) — the review round of phase C and its two fix rounds (commit 29ffc56 for the tool; the studio's fix commit of the same evening).** A Fable review of the slice of `reveal.py`: it holds, with 1 MAJOR, 6 MINOR and 9 NIT. The MAJOR: `align` replaced a source photo when `--out` was the photos' own folder. The hole is older than the slice, which added `after.png` to it. `align` now refuses such a run before it writes anything, and three refusals of the mode `surface` name their real cause. Of the 16 findings 11 are fixed and one in part; the two floors stay. `harness.py` 108 of 108 in 118 s; match_4 keeps 481 inliers, 0.79 px, 94 and both stills' md5s. A Fable review of the studio: 9 of 10 constraints PASS, 0 BLOCKER, 0 MAJOR, 8 MINOR, 9 NIT. One clause was CONTESTED: the browser keeps typed paths and "go on" answers outside the job folder. The main thread accepted it, with a button that clears both. A cold critique scored the rebuilt page 27 of 40 (22 that morning, 26 for phase B), with 4 P1 and seven functional defects among 34 findings, and 0 detector findings on 72 screens. The studio's fix round closed 57 of 59 items, the P1s and the defects among them; two are fixed in part (T155, T173). Its builder stopped early and a verifier finished: 52 of 52 key presses, 153 of 154 kinds of control, 0 detector findings, and six cut texts fixed after the drives. A new tab opens the last job again (T77). A fit whose points span under 15 % of the photo now asks for a look at the rest; the floor is PROVISIONAL, on 20 fits (T172). Gates on that tree: `make qa` with 752 unit tests, `make test` with 789, the six acceptance drives in 593 s with every recorded md5 back. T135, T137, T144, T147, T148, T149 and T158 CLOSED; T168 to T176 filed. Open: the two contested floors of `surface`, 0.85 and 12, both kept (T168); check 89 (T142); `warmup`, which certifies a damaged model file (T169). No score exists after the fix round. UNVERIFIED: his eye. Verification: harness-tested; real-pair-VERIFIED on match_4, mismatch_3, `wall_1`, `wall_2` and the angel stills. [tier: Deep] [revert: `git revert` of 29ffc56 and of the studio fix commit]

### The research copies

16 reports and 19 briefs are in `.claude/claude-docs/research/2026-12-26/`, each with a provenance comment, below the frontmatter where a file has one. The script `copies.py` took the comment out again and compared the rest with its source: 35 of 35 are equal. `README.md` lists the reports in reading order, with five rows marked pending. `c_function_inventory.json` (103,644 bytes), the evidence folders and the screenshots stay in the run folder.

### For the refresh (as of the first pass)

`c_docsync_probe/measure.sh` prints every count below. It reads the tree and writes nothing.

| Count | Value at 8d7a755 | Where it is written |
|---|---|---|
| unit, integration, acceptance tests collected | 709, 36, 7 (752; 745 without acceptance) | `studio/ARCHITECTURE.md:241-257` |
| tests passed | `make qa` 709 at 8d7a755; `make test` 744 at 8d04591 | the same; `STUDIO.md` section 13, "The gates"; plan row UI5; the drafted tenth line |
| the drives | six, passed at 8d04591 | the same places; section 9 row C |
| hint rows | 711: loop 299, pair 67, director 196, align 115, shell 34 | `ARCHITECTURE.md:63-66`; `contracts.md:65`; section 13 |
| schema entries, stage names, routes | 158, 17, 41 (27 shared) | `ARCHITECTURE.md`, the rows of `registry.*` and `server.routes`; `contracts.md:53, 65-66`; section 13 |
| Python files, lines | 64, 14,535 | `ARCHITECTURE.md`, "Phase C" |
| files and dependencies of the import check | 92, 538 | `ARCHITECTURE.md:207-208` |
| scripts and style sheets | 15, 8 | `ARCHITECTURE.md:108` and "The page"; `conventions/studio.md:29` |
| the rebuilt page's score | none yet | `STUDIO.md` section 13; the drafted eleventh line |
| the backlog | 167 rows, 119 open, 44 closed | its header; the drafted thirteenth line |

`make test` has not run on the tree of 8d7a755: 745 is what pytest collects, not a pass count. The documents say so.

### Left as they were

| Where | What lags |
|---|---|
| `studio/Makefile`, `studio/pyproject.toml`, `studio/.importlinter`, the comment above `FLOW_UI` in `core.js` | code files, so not mine; backlog T158 has the four texts |
| `AGENTS.md`, "Build / test / run" | the acceptance is "about 5 min"; it took 15 on 2026-12-26. The sentence on the box waits for phase D's first slice |
| `NEXT_SESSION_PROMPT.md`; the memories | the main thread's; the owner's server on 8380 needs a restart after the commit, or it answers 404 for an align job |
| backlog T130 (the thaw's last leg) | it may close on his "snowman was ok"; `c_loops_lessons.md` asks the same. I left it open |
| two sentences on the page that still say "he" | they come from Python and a snapshot pins the loop's; T155 |

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `.claude/claude-docs/STUDIO.md` sections 9, 13, 14 | row C, "What phase C built", "Amendment of 2026-12-26" | the record of phase C |
| `.claude/claude-docs/DECISIONS.md:45-47`, `:130-143` | the rows 15a to 15c, the folds | the room for the next lines |
| `studio/ARCHITECTURE.md` | "Phase C", "The page", "Test layers", "Known defects" | the as-built map and the one home of the counts |
| `c_docsync_probe/` | `measure.sh`, `fold.py`, `backlog.py`, `copies.py` | the scripts of this track, beside this report; row T167 and the last recount came after `backlog.py` |

### Constraints discovered

- A completed export reads two shares of real pixels, and both are right. The tool's mask gives 79.14 and 97.92 %; `render.json` gives 77.59 and 97.42 % with the field, because it leaves out the completion's soft band. Each document names which one it prints.
- "Phase C is built" holds with one part of row C missing, the readers as background tasks (T151), and two items of section 14 (T167). Section 13 lists them under "Not built".
- The order of the flows in `registry/flows.py` is loop, pair, director, align. The start screen puts align first through `start.order`.

### Confidence: 90 %

High on the counts (read from the imported package), the fold (byte comparison), the backlog (script) and the words of the guide (every quoted label was found in the page's or the registry's source). Lower on whether the owner finds the guide short enough.

### Gaps

- I ran no gate but `make -C studio prose`, no server and no browser. Every measured result is quoted from a builder's report, a commit message or the records of the acceptance jobs of 16:18 to 16:33, which I read.
- The time of `make acceptance`, about 15 minutes, comes from those jobs' stamps, not from the command's own output.
- The model of three subagents (the page builder, the leftovers builder, the UX research) is not in their reports, so the provenance comments leave it out.
- No reader without context read the guide or any other document. The checker and the script above are the only second look.
- Three reviewers were reading the tree while I wrote. I edited no file under `studio/src/` or `studio/tests/`.
- No tool failed for good. One `radon` listing broke on a closed pipe and ran again.
