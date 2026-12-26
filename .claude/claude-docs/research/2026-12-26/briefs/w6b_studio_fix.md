<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w6b_studio_fix.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief F1: the fix round of the studio (a builder; you own the studio package, its page and its tests; report `../c_studio_fixes.md`)

Type Fix, tier Standard per item. The review round is in: `../c_review_studio.md` (a Fable review against the hard constraints: 0 BLOCKER, 0 MAJOR, 8 MINOR, 9 NIT) and `../c_critique_final.md` (an Opus critique with a cold drive of the four flows: its functional defects, its findings P1 to P3, its hardening pass). Read both whole, then the builders' reports they judge (`../c_page_build.md`, `../c_align_panels.md`, `../c_align_build.md`, `../c_wall_build.md`) where a finding needs context. The worked example of such a round is `.claude/claude-docs/research/2026-11-05/b_fixes.md`.

## What you fix
1. Every functional defect the critique's drive lists, each first reproduced, then fixed, then driven again.
2. Every MINOR of the review, with a test whose docstring names its red-making mutation (apply at least five mutations in all). Its items, in short: two imports of one new name sharing `.part` files; `Runner.procs` keyed by the record id alone (key it by job and record). Also a pair name of 59 characters or more making a job that cannot be opened; the measure's recorded command failing from a shell; `.importlinter` lacking `wall_pairs` and `fixture_import`. Also a cancel after the last link leaving a pair in `fixtures/` with no record; a second import on one job replacing the first `import.json`.
3. Every P1 and P2 of the critique, and each P3 and NIT that is one line. A finding that needs a design choice the reports do not settle is listed with its options, not made.
4. Six rulings of the main thread:
   - A new tab opens the last job again, as the owner ruled on 2026-11-04 ("studio reopens last job is ok"; backlog T77, T159). The start screen shows when no job was ever opened, and from "new…" and the wordmark.
   - The browser may keep the paths typed before and the "go on" answers (the review's contested item); the start screen gains one plain control, "forget these", that clears them.
   - A job that holds a saved plan opens its plan stage on that plan, not on "an empty plan".
   - A pair given by path can be drawn on before its first alignment: say what the server must return for that and build it if it is a small view (a preview made by `media/` for a format cv2 reads; for a HEIC or a RAW photo the panel says that the first alignment makes the picture).
   - The drawing tool serves the loop's `lock_window` and `windows` fields and the measure's boxes, if `../c_align_panels.md`'s list of what they need is page-side only; otherwise list what is missing.
   - The comment above `FLOW_UI` in `core.js` names every key.
5. One flaky unit test in `tests/test_pair_flow.py` that a builder saw once today under load: find the race if you can reproduce it in 20 runs; otherwise say so.

## Rules
- `tests/test_loop_snapshot.py` is not edited. No key is added to `base_tile` or `job_row`. No new dependency. `reveal.py`, `harness.py` and `scripts/` are not yours (another builder is fixing the tool now); `scripts/research/fixture_import.py` is yours.
- The page's rules of `.claude/conventions/studio.md` and `DESIGN.md` hold; read `.claude/skills/impeccable/reference/craft-floor.md` before the first UI edit. Every sentence the page shows passes the 40-word prose test and speaks to "you".
- Verify by driving: serve on a free port with your own lock, on a clone of the job folders (the builders' clones are under the session's scratchpad: `p1/`, `shadow/`, `cold/`); real clicks for every page-side fix; screenshots at 2560x1440, 1440x900 and 1280x800 under `../fix_shots/`. Start no stage on the real tree.
- On the final tree: `make -C studio fix`, `make -C studio qa` and `make -C studio test` green under `caffeinate -i`; the detector at the three viewports on the URL and on at least 16 screens with a positive control: 0 findings; the parity crawl against `../c_function_inventory.json`; the keyboard rows; 0 console errors; 0 hint misses. Do not run `make acceptance`: the main thread runs it after you.

## Report
Every item by its source (R-n for the review, Q-n for the critique, M-n for the rulings): FIXED with `file:line`, the test or the drive that shows it, or NOT FIXED with the reason and the options. Then the gates' counts, the detector's output, the mutations applied, the documents to sync, the gaps. Stop your server and your Chrome when done. Never commit; no git command that changes the working tree.

## Rulings on the critique's open points (the critique scored the page 27 of 40; its findings 1 to 7 come first)
- Finding 3 (a strict fit with no point on the wall reads "They line up. 86 of 100"): accepted as a neutral cue. The server computes, in `views/align.py`, the share of the picture the fit's points span (the area of their convex hull over BEFORE's area, from `geometry.json`), and the align view carries it. The panel always shows it beside the anchor points ("spread over 9 % of the picture"). When it is under 15 %, the bar's sentence stops claiming the whole picture: it says that the fit passed its bar on points that sit in one part of the picture, and its amber button is "check the rest" (the wipe). The sentence never says the fit is wrong. The 15 % is provisional, named once as a constant with a comment that cites the fits it rests on (the critique's table), and your report lists the measured share for match_4, match_5, match_1, wall_1 and wall_2 in each mode so the main thread can record the populations. This extends the chip rule of `STUDIO.md` section 14; the main thread writes the amendment.
- Finding 4 ("Do they match?" with no way to say no): the review's bar offers the ways on (the loose match, the surface fit, fine-tune by hand) beside the saves.
- The chip "no inlier on the subject" (finding 23) reads the count it has: "1 of 481 points on the subject".
