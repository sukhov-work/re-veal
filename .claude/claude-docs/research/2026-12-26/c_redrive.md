---
reader: the main thread of the 2026-12-26 session, then a cold reader checking whether the seven defects are closed
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_redrive.md (gitignored). Its author is a verifier, an Opus 5.6 subagent. It drove the fix round's seven functional defects again with real clicks at commit dd91d1d. The evidence stays beside the original: fix_shots/redrive/. -->
<!-- Written by a verification subagent, Opus 5.6, from 23:28 on. The studio of commit dd91d1d ran on 127.0.0.1:8491 over a clone of the job folders and fixtures; a headless Chrome was driven over the DevTools protocol at 1440x900. Pictures are in fix_shots/redrive/. -->

# The seven functional defects, driven again: all seven pass, Q-5 with a gap in the graph view

**Verdict.** The studio's final critique (`c_critique_final.md`) found seven functional defects by driving the page. I repeated the critique's steps for each on commit dd91d1d, and none of the seven came back. Two smaller faults showed up, both described below the table.

**Asked of the main thread:** decide for each whether it is fixed now or goes to the backlog.

1. The graph view saves a clip without the waiting fine-tune, and its question does not say so.
2. At 1440 px the bar cuts its own sentence about a box to keep.

| Name | What it is |
|---|---|
| Q-1 to Q-24 | the critique's own finding numbers |
| `match_4`, `wall_2`, `angel` | photo sets: the first two are in `fixtures/`, `angel` in its job folder |
| the bar | the strip under the stage tiles that names the next step and holds the amber button |
| the strip view, the graph view | two ways to show a job's stages, chosen at the top right |
| fine-tune | the hand corrections on the review: "Sideways", "Rotate", "Size" and four more |
| round, picks | one review page of clips to grade; the boxes, notes and best clip you save for it |

| Check | Result | What I saw | Pictures |
|---|---|---|---|
| Q-1, a grade you did not give | PASS | The form of round 2 shows round 1's picks and "Filled in from round 1". Pressing save on the untouched form, in the bar and in the form, sent 0 requests. The page said "These are your picks of round 1. Change one or type your words, then save." I ticked "nothing invented", moved to the page part and back, and saved: 1 request, 1 new picks file. In that file "nothing invented" is the only pick that differs from round 1's. The new file also leaves out round 1's marked frame, 47 (see "What I did not drive"). | `Q1a` to `Q1d` |
| Q-2, the photos on the wrong frame | PASS | `match_4`, After's frame. Without a clip the button reads "save the photos on Before's frame" and gives `before.jpg` and `after_aligned.jpg`. With a saved clip on After's frame it reads "save the photos" and gives `before_aligned.png` and `after.png`, both 2149x2686. `after.png` holds the original After converted from Display P3 to sRGB, with no other change (difference 0). | `Q2a`, `Q2b` |
| Q-5, a waiting fine-tune | PASS in the strip view, gap in the graph view | I typed −4 in "Sideways" on the review. The export says "1 change waits for a run." and offers "line them up again with 1 change" and "undo". No visible button there saves a clip, and Enter, also with Cmd or Ctrl, starts none. After the run, the clip's command carried `--dx=-0.04`. | `Q5a` to `Q5c` |
| Q-6, a box marked after the export | PASS | `wall_2`, three boxes drawn one at a time, each read in three views: 9 of 9 readings match the views' rectangles. A box inside every view shows no chip. One over y 3678 shows "cuts a kept box" on "Real pixels only" and "4:5". One over x 2936 shows it on "4:5" only. The chip goes when the box is removed. | `Q6_*` |
| Q-7, After against After | PASS | `wall_2`. Before an export the screen shows After alone. After "fill in the frame" (22.7 s) the halves read After and Before, and their two files differ. A new load shows the same. | `Q7a`, `Q7b` |
| Q-23, the chip on the subject | PASS | `match_4`, four outlines drawn by clicks; I counted the points from `geometry.json`. 1 inside: "1 of 481 points on the subject". 0 inside: "no inlier on the subject". 10 inside: "10 of 481 points on the subject". 327 inside: no chip. | `Q23_*` |
| Q-24, the error that stayed | PASS | `angel` loop. An empty save shows "Type your words first, or leave the round ungraded." and sends nothing. After "leave it ungraded" and its question, the round is closed on disk and the error is gone. The page says "Round 1 was left ungraded. No words were saved." | `Q24a` to `Q24c` |

Tier: real-pair-VERIFIED for the page's behaviour on `match_4` and `wall_2`, whose stages ran on the clone. Q-1 and Q-24 used finished jobs with real photos and ran no stage.

## Q-5's gap: the graph view saves a clip without the change

The export's node in the graph view keeps its button "rerun from here" while a change waits. It asks "Rerun export with the inspector's knobs? A new clip under the next free name." With −3 waiting over a run at −4, "yes, rerun" saved `strict_wipe_4x5_3` with `--dx=-0.04`.

The page does give a warning, in the bar on the same screen: "A clip repeats the last run; your change is not in it yet." The question beside the button does not mention the change. The call is `graphRerun` in `web/js/graph.js:88`, which starts the export without the bar's check.

To reproduce, on a `match_4` job with one saved clip:

1. On the review, type a new value in "Sideways" and press Tab.
2. Press "graph" and scroll the graph to the export node.
3. Press "rerun from here", then "yes, rerun" (`Q5f_graph_asks_1440.png`, `Q5g_graph_saved_1440.png`).

## The bar cuts its sentence about the box

On the completed export at 1440 px, the bar shows "This view cuts a box you marked to keep: another view, or a 4:5 wi…". The sentence needs 547 px and has 386 px. The whole text is in its tooltip, and it fits at 2560 px. To reproduce: open `wall_2`'s completed export, mark a box over the lower edge, press "4:5" (`Q6_over_the_lower_edge_4x5_1440.png`).

## What I did not drive

- **The old error text of Q-24.** The page now stops an empty grade itself, so I never saw the server's "the grade text is empty". I drove the loop flow only, not the pair's or the director's form.
- **A grade form with several clips.** The director job has one clip per round. Its one marked frame, 47, belongs to a draft, and the form of round 2 shows none. I did not trace why round 1's file holds it.
- **The browser's own download.** I recorded the two links that "save the photos" presses and fetched the After-frame files over HTTP. No file was written to a downloads folder.
- **Other widths and fields.** Apart from the cut sentence, every check ran at 1440 px. Q-5 used "Sideways" on the strict match only.
- **Steps done by script.** A call in the page opened the jobs, chose the fixture, unfolded the fine-tune fields and forced one redraw in Q-1. Every press named in the table was a mouse click.

The page logged 0 console errors and 0 failed requests in the drives behind the seven rows.

## State left behind

- I wrote only this report and `fix_shots/redrive/` in the repository. The 23 script and style files served were byte-equal to the tree.
- 17 files under `.claude/claude-docs/research/2026-12-26/` changed while I worked. None of my commands wrote there, and I do not know what did.
- The clone is removed; my server and my Chrome are stopped, and `scripts/session_sweep.sh` lists 0 processes.
- My drive scripts are in `/private/tmp/claude-501/s/276417728309/scratchpad/v1_drive/`.
