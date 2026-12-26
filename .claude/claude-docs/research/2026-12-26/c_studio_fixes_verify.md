---
reader: the main thread of the 2026-12-26 session, then whoever syncs the documents, both cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_studio_fixes_verify.md (gitignored). Its author is the verifier of the studio's fix round. Its brief is briefs/w6c_fix_verify.md. The evidence stays beside the original: fix_shots/verify/. For the record: it says what it saw itself on the tree of the fix round. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the subagent of brief w6c_fix_verify.md, Opus 5.6, 22:21 to 23:05. Every number here is my own run unless the line says otherwise. Paths without a folder are under studio/src/reveal_studio/web/. Pictures, logs and scripts are in fix_shots/verify/. -->

# The studio's fix round, verified: every check passes, six cut texts fixed

## Findings

**Verdict.** The keyboard rows pass 52 of 52, the parity crawl finds every control but the one the spec dropped, and the detector reports 0 findings. The failing keyboard row was wrong and the page was right. I found six texts that the window cut and fixed them in `align.js`, `pair.js`, `plan.css` and `shell.css`. `fix`, `qa` and `test` are green after the last edit.

Asked of the main thread:

1. **Decide whether `make acceptance` runs again.** Your run ended at 22:37 with exit 0. My first edit came at 22:38. No test pins a sentence I changed.
2. **Copy the two reports again.** Your copies under `.claude/claude-docs/research/2026-12-26/` are older than the final text of `c_studio_fixes.md` and of this file.

| Check | Result | When |
|---|---|---|
| Keyboard rows | 52 of 52 | 22:59, final tree |
| Parity crawl, 213 states | 153 of 154 controls, 56 of 56 knobs, 31 of 31 chip keys, 0 console errors, 0 hint keys without a row | 22:31, before my edits |
| Detector on the page's address, 2560, 1440 and 1280 px | 0 findings; 4, 5 and 5 on a broken page of mine | 22:26, before my edits |
| Detector on 17 touched screens at 2560, 1440, 1280 and 1100 px | 0 findings on 68 scans; the control fired 8 times of 8 | 22:56, final tree |
| Every stage of the 20 jobs made on 2026-12-26, 161 screens at 1440 px | 0 console errors, 0 failed requests, 0 hint keys without a row | 22:58, final tree |
| The same walk at 1280 px | the same zeros, no cut text | 22:50, before the last three sentences |
| `make -C studio fix`, `qa`, `test` | exit 0 each: 118 files unchanged; 752 unit tests and 3 import contracts; 789 tests | 22:57, final tree |

My edits after the crawl change five sentences and three style rules. They add or remove no control, hint key or chip.

### The keyboard row that failed

The row "rail ↓" presses the down arrow on the first job and expects the second row of the rail. It counted jobs alone. The rail also steps onto the fold "2 earlier jobs", as its code always did (`js/rail.js`, `wireJobs`). The clone's newest scene holds three `match_4` jobs now, so the fold stands second. The row passed on the two earlier clones; most likely their newest scene held one job [INFERRED]. The corrected row counts jobs and folds, as the row "rail End" already does.

### The crawl's missing controls

- **The director's read-only copy of its own knobs** (I7) is the one control missing. `c_page_build.md` names it as dropped by the spec.
- **The five fields of the director's grade form** (Q11 to Q15) read as missing in the builder's own check. They are on the page. The fix for the grade nobody gave added the attribute `data-own` to those fields, and the crawl builds a control's name from its attributes. My copy of the check drops `own` from the name.
- **Read-only hint keys** lack `director.next_knobs` on two stages and the six numbers of the pair's verdict. `c_page_build.md` explains both, and neither is new.
- **The align flow** is not in the inventory, so the crawl never opens it. The walk of 161 screens covers it.

### What I fixed

| Text that was cut | Where it was cut | Fix |
|---|---|---|
| "The points span 3.5 % of it: look at the edges elsewhere." | the bar of a narrow fit's review, 1440 px | "The points span 3.5 % of it: check other edges." (`js/align.js:410`) |
| "Its edges stand at 36 % and 67 % of the slider. Do they jump at the line?" | the bar of a subject without points, 1440 px | "of the slider" is gone; the sentence for one edge now ends "Does it jump at the line?" (`js/align.js:156`) |
| "The measure reads the joints the field was made from, so the field still wants a second look." | the bar of the joint measure, 1440 px | "It read the joints the field was made from: ask for a second look." (`js/align.js:429`) |
| "About 2 s. It says whether the clip will morph one scene or pan between two." | the bar of the pair's render, 1440 px | "About 2 s. It says if the clip will morph or pan." (`js/pair.js:150`) |
| "8 in-betweens (rife, sine)" in a plan's bar; the words "what you see at this frame" in the judge's field | 1280 px; 1440 and 1280 px | the bar's words take two lines and start at the top of every bar (`css/plan.css`, two rules); the field is 244 px wide, was 200 (`css/shell.css`) |

To turn these off, revert the four lines and three rules; nothing else depends on them.

### What I saw on the screens

I looked at the start screen with "forget these", the narrow fit, its review, the director's grade form, the plan stage on a saved plan, the drawn boxes and the export. The start screen I saw at 1280 px only, the other six at 1440 and 1280 px. I also looked at the four ways of "they do not match" at 1100 px. Nothing overlaps.

My overlap check named one pair on two exports with three clips: a saved clip's row and the button "mark this frame as a fault". The picture `shots/align_export_three_1440.png` shows no overlap. The column of clips scrolls and ends above the button, and a press at the button's middle reaches it.

- **The state of each scanned screen was checked first**, for example that a plan of the job is loaded, or that two boxes more are drawn after two drags.
- **The bar takes two lines** on all 15 job screens at 1100 px. The other two screens are the start screen and its form, which have no bar.
- **One amber button** stands on 157 of 161 walked screens. The other four have none: two wait for Claude, and two are finished copies into `fixtures/`. The start screen has none until a form is open, as `DESIGN.md` says.

## Relevant artifacts

| Path in `fix_shots/verify/` | What it is |
|---|---|
| `vscan.log`, `vscan_*.json` | the 17 screens on the final tree; `vscan_before_edits.log` and `vscan_second.log` are the runs before |
| `awalk_1440x900.out`, `awalk_1280x800.out` | the walk of the 161 screens |
| `crawl_checks.txt`, `crawl_v.log`, `url_detector.log`, `keys_v.log` | the crawl, the page's address, the keyboard rows |
| `shots/` | one picture a screen and size |
| `drive/keys_v.mjs`, `drive/inventory_check_v.py` | the corrected row and the corrected check, with their reasons |
| `drive/vscan.mjs`, `awalk.mjs`, `hint_check.py` | the new scripts; they import `lib.mjs` of `fix_shots/drive/` |

## Constraints discovered

- The clone `f1/warm` holds no `studio/` folder. The server runs the real tree's package, so the `diff -rq` of the brief had nothing to compare. All 23 script and style files and the page came back byte-equal to the tree over HTTP, and no Python file was newer than the server's start.
- The bar's second line is cut by design between 1201 px and a wide window, and its whole text shows on hover. A new sentence there has room for about 48 characters beside three long buttons at 1440 px.

## Confidence: 93 %

These are drives on a clone with real photographs and finished jobs. No stage ran, so nothing here is a new real-pair result.

## Gaps

- **Still cut at 1440 px:** the tool's own error "Unsupported file type .md. Accepted: …" in the bar. The whole text shows on hover and behind "read the log". The plan's list "start from" also cuts long plan names, as a browser's list does.
- **One console error in each scan** is the 400 I provoked for the form with a wrong path.
- **Not run by me:** `make acceptance`, the 35 mutations, `match_4` through the tool. Those numbers in `c_studio_fixes.md` are the builder's or yours.
- **Not repeated after my edits:** the crawl and the detector on the page's address.
- **Faults of my own scripts, each corrected and run again.** The first hint check named 42 keys that the page does resolve. The first overlap check counted controls inside closed folds. The first scan missed the drawn boxes, because their button sat in a closed fold. It also opened a `match_4` job in another state.
- **Read by nobody else:** the five sentences I rewrote. "It read the joints the field was made from" is the weakest, since "it" stands for the measure. They passed the 40-word checker with the page's other sentences.
- **No cold reader** read this report.
- **Stopped:** the studio server on port 8471 (process 44084 with its `caffeinate` 44086), the headless Chrome on port 9471, and my page server on port 8499. Port 8380 was not touched. One waiting shell of the main thread still runs, and I left it.
