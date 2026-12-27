---
reader: the main thread of 2026-12-27, then a cold reader checking whether the fix round holds
shape: report
date: 2026-12-27
---
<!-- Written by a verification subagent, Opus 5.6, that built none of the fix round. The page of commit 7deae1e was served from its frozen worktree on 127.0.0.1:8511 over the real job folders, and a headless Chrome was driven over the DevTools protocol at 1440x900, 22:35 to 23:04. -->

# The fix round, driven again: 10 of 12 checks pass, the bar and the console fail

**Verdict.** The defects that the first drive and the Fable review found did not come back in my drives. Two checks fail, both on faults not listed before.

- **The bar (check 7).** In a before and after, "download the clip" gives the newest clip, whichever one is on the picture (A1). It is worth fixing before the owner uses the page.
- **The console (check 12).** The small pictures of 9 new clips, all of pairs and before and afters, answered with a server error (A4).

Count: 10 PASS, 2 FAIL, 0 checks not driven. Parts of checks 7 and 8 that I only read or did not press are listed under "Not driven".

**Asked of the main thread**
1. Fix the wrong download (A1). Decide for the five other new faults (A2 to A6) whether they are fixed now or go to the backlog.
2. Rule on check 3. The brief expects a fault noted on a leg's preview to show after a reload. The page now refuses to take one, in words.
3. Read "Beside the drive": another agent was at work, and a test clip of a fixer lies in the owner's Downloads folder.

| Word | Meaning |
|---|---|
| the bar | the line over the picture with the next step and the amber button |
| a take | a clip of the job, as the row under the picture shows it |
| a preview | the small draft that a changed setting renders by itself |
| the rounds | "let it improve the clip by itself": Claude looks, a draft follows, Claude looks again |
| the stand-in | the tests' fake `claude` program; the real one was never started |
| D1 to D12 | the findings of the first drive (`e_acceptance.md`, F1 to F12 there) |
| A1 to A6 | the new faults of this drive, below |

## The checks

| Check | Result | What I saw |
|---|---|---|
| 1. The settings of a before and after (D8) | PASS | `match_4`. I clicked "Before keeps its frame", dragged the clip's end from 137 to 105 frames and chose 1:1. The fields, the bar ("Sliding reveal, 1:1, 3.5 s, on Before's frame.") and the timeline (105 f, 3.50 s) agreed after each change, and after a reload with the first two waiting. The recipe's line in the bar still named the first clip, "A wipe of 4.6 s, 4:5." The record `20261227-223857_render` holds `--style wipe --aspect 1:1 --seconds 3.5 --frame before`. After a second change the record `20261227-223909_render` holds `--style fade --aspect 1:1 --seconds 3.5 --frame after`. The button for that second save read "save the clip"; "save another" was only seen switched off |
| 2. A leg and the hold after it (D9) | PASS | The angel stills. The first Delete took the leg away. The second was refused: "That would leave a leg from a still to the same still, and it would show nothing. Remove that leg first." The draft rendered, and the job opened on it after a reload |
| 3. Faults on frames (D1, D2) | PASS for D1; D2 is closed by a refusal | With a hold changed from 9 to 13 frames and waiting, the note went to frame 20 and "take it off" removed frame 12 only, on disk too. On a leg's preview, "note a fault" and the key M sent nothing and said: "This is a preview, and it leaves when a newer one comes. Keep it first, or note the fault on a clip you asked for." |
| 4. One "not this" stroke (D5) | PASS | `mismatch_3`, the man in black: 2.64 % of photo A before the stroke, 2.04 % after it. He keeps 77 %, with his head, raised arm and legs (`4_held.jpg`, `4_cut.jpg`) |
| 5. The rounds after a restart (review F1) | PASS, both parts | See "Check 5" |
| 6. Six presses at once (review F2) | PASS | Six mouse clicks in 694 ms sent 1 request: from the second click on the bar read "Rendering 0 s" and the button was gone, so those five clicks got no words. Six requests of one instant, sent from the page by script: one 202 and five 409, "this run goes on already (20261227-224908_render)". Each time one record, one folder, one process |
| 7. The bar in five flows | FAIL in the before and after | See "Check 7" |
| 8. Never-delete | PASS | Seven previews on one pair job, the second kept while it was on the picture. On disk afterwards: the kept one, previews 3 to 7, and the three drafts I had asked for. Only preview 1 was cleared. The code is under "Check 8" |
| 9. Plain names | PASS | No name is written the way a script writes it, in the 14 settings of a pair, the 10 of a loop's leg, the 19 of a directed clip's beat, its end and camera, and the 5 of a before and after. Three plain words are also script keys: "plan" and "concept" of a directed clip, "name" of a before and after. Script words stand in one list of choices (A6). I crawled the editor only. In the strip view the table of a directed clip's settings still prints the script's key per row (read, `web/js/director.js:158`) |
| 10. Two unrelated photos (`mismatch_5`) | PASS | A clip after 10 acts, one stop and no paid press. See "Check 10" |
| 11. Jobs of yesterday | PASS | One job of each of four flows opened in the editor, and all 33 tiles of their strip views drew a panel. 0 POSTs, 0 console errors. No file of the owner's job `pair_mismatch_3_20261226-235929` changed either; I did not open it. Opening the four added six small pictures to `cache/thumbs/` of two jobs, and nothing else changed |
| 12. The console | FAIL | 9 server errors that no press explains (A4). The other entries were refusals that I provoked: the second Delete (400), the five requests of check 6 (409), and a review page over a clip nobody had judged (409). The page threw no exception |

Tier: real-pair-VERIFIED for the page's behaviour on the photos named. Rows that rest on reading the code say so.

## New faults

**A1 (high): a before and after downloads another clip than the one on screen.** Three clips stood in the job. I pressed the take `strict_wipe_1x1`. The picture and the timeline showed it, and the bar said "The clip is ready. strict_fade_1x1". "download the clip" gave `redrive_ba_strict_fade_1x1.mp4` (md5 `ba986a28…`; the clip on screen is `0c7f6610…`).

- The bar does not say that the clip is older and does not offer "go on from this clip". Only a chip on the picture reads "made with other settings" (`7_c1_older.jpg`).
- To repeat: save two clips of a before and after, press the older take, press "download the clip".
- It is older than the fix round: the same line stands in f6071fc (read, not driven there).
- Cause (read): `web/js/align.js:408-410` takes the export that matches the settings and never asks which clip is on the picture. The other flows ask `barClip` (`next.js:63`).

**A2 (medium): once a preview is kept, the bar names the wrong clip and renders another one than it names.** The take `morph_2p6s` was on the picture. The bar said "The settings on the right belong to preview_morph_1p4s." The length on the right was 3.2 s, the setting of `morph_3p2s` (`7_c6_older.jpg`). The button "render preview_morph_1p4s full" rendered `morph_3p2s` at 3.2 s, not the kept 1.4 s (record `20261227-225206_render`).

- To repeat, on a pair: make two drafts, change the length, press "keep this one" on the preview, press "discard", press an older take.
- Cause (read): `next.js:65` `baseClip` falls back to the newest take, and a kept preview counts as one. The server starts from the last run that was no preview (`jobs/work.py:161`).
- The same mix-up without a kept clip, on a fresh job: with nothing waiting and `preview_morph_3s` on the picture, the bar said "You look at morph_2s."

**A3 (medium): a kept preview cannot be judged.** The page counts it as a take. A request for a second look at it answers 404: "no full render preview_morph_1p4s, and no draft of that name". I sent that request to the server and pressed no button for it. By the code (`jobs/grades.py:56`) "ask the director" on such a clip would fail the same way, and so would rounds that start from it.

**A4 (medium): the small picture of a new clip answers 500.** It happened for 9 new clips in my pair and before-and-after jobs, which hold 18. The server's log holds 8 lines of `libpng error`. The pictures were there each time I looked at the row of takes.

- In 18 requests for one such picture, sent six at a time, one never ended; I stopped it after three minutes.
- [INFERRED] Requests for one picture run at once with no lock around `thumb_path` in `media/pictures.py`. One request can read the first frame's PNG, or a decoded frame, while another still writes it. The finished picture is also written in place while it may be served, which would explain the request that never ended.
- The function that writes the PNG, `_first_frame`, came with the fix round (read in the diff; the old commit was not driven).
- A closer probe was refused by the permission system, because it cleared cache files. I left it there.

**A5 (low): a draft whose full render exists still offers "render full" in amber.** I saw it on a pair, a directed clip and a sequence. The row "This draft is rendered full already." cannot appear for a full render made after its draft. `next.js:77` asks for a clip with no change listed, and `views/takes.py:64` lists "the full size" as one. The fixer's report `e_fx_a_bar_flows.md` says that this row works.

**A6 (low): script words in a list of choices.** The end of a directed clip offers `luma_reveal`, `edge_reveal`, `b_luma_reveal` and `radial_reveal`.

## Check 5: the rounds and a restart

Job `loop_redrive_rounds_20261227-224534`, 3 looks, the stand-in. Its log counts every start, and the job folder holds the same number: 4 looks for the 4 lines of both parts. The other agent's server (see "Beside the drive") stood on the tree meanwhile and started none.

| Step | Looks started | What stood there |
|---|---:|---|
| server stopped (SIGTERM) after look 1, while the draft of round 1 ran | 1 | rounds `running` |
| 9 s with no server, then 28 s after the new start | 1 | rounds `paused`, 2 looks left |
| the page left open, and after a reload | 1 | "The rounds are paused, with 2 looks left.", with "go on, $1.00 a look at most" and "end them here" |
| the press "go on" | 3 | rounds `done`: "3 looks were the cap." |

Then the same with a second server on port 8512 that stood on its start screen. I killed the first server (SIGKILL) after look 1. The second one took over the draft that was under way, which costs nothing, and paused the rounds. In 30 s it started no look. Back on the first server, "end them here" ended the rounds as `cancelled`.

## Check 7: the bar after a finished clip

I compared the md5 of each downloaded file with the clip on screen.

| Flow | "download the clip" | "keep this one" | The director's price | An older clip on screen |
|---|---|---|---|---|
| pair | the clip on screen | in the bar | "$1.00 at most" | the bar says so and offers "go on from this clip"; A2 after a kept preview |
| loop | the clip on screen | in the bar | "$1.00 at most" | the same; pressed, and the full render was that clip's |
| directed clip | the clip on screen | in the bar | "$1.00 at most" | not driven: one set of settings only |
| sequence | the clip on screen | in the bar | no such button | not driven, the same reason |
| before and after | **the newest clip (A1)** | beside the takes only | no such button | **not said, not offered (A1)** |

The strip view of the pair, the loop and the directed clip has the tiles "skeptic", "page" and "grades". The first holds "ask for a second look, $1.00 at most", which I did not press. On the pair, "build the page" was refused first, since nobody had judged the clip. With "build it without a second look" ticked it built round 1, and "open the review page" answered. The grade form then stood there with "save your grade" and "leave it ungraded". My before and after and my sequence have none of these tiles.

## Check 8: the code

- `clear_previews` (`jobs/takes.py:67`) has one caller, `runner/process.py:526`, after a preview ends. It takes only records with the key `preview`, leaves out the clips he kept and the one he went on from, and keeps the newest five.
- Only `POST work/preview` writes that key, always for a small draft. So a full render, a part he asked for and a draft of the rounds are never cleared.
- A request for a verdict refuses a preview, so no draft with a verdict can be one.

## Check 10: two unrelated photos

| He does | He reads |
|---|---|
| the form, two photos, "make a first cut" (4 acts) | "The first cut needs a word from you. The two photos share no geometry: 36 matched points, on a plane that would bend the photo out of shape. Reveal refused to line them up. Mark what becomes what, or let the director plan the clip." |
| the button "Through a window into the second photo" | "Mark photo A whole. Then draw the window, the screen or the frame it goes into on photo B, in the same colour." |
| "whole photo", a click on photo A, "box", a drag on photo B | "These two photos share no geometry, so a morph has nothing to follow. A directed clip reads your marks as its layers." |
| "make a directed clip from these marks" | a draft (its render took 8.0 s): "For a while two pictures lie over each other in the pane, because this clip has no generated still between them. The studio cannot make one yet." |

The recipe that fits these photos better, "A big light falls away into a small one", ends at a paid press. After one stroke on the sun and one on the galaxy's core the bar says "Your marks are for the director. Claude reads them with your words and plans the clip. You see the plan before anything is rendered." I stopped there. No second job was opened for it.

## Not driven

- The three presses that start Claude were driven only as the rounds of check 5. "ask the director", "ask for a second look" and "let the director plan it" were read, not pressed.
- "build the page" and the grade form of a loop and of a directed clip: the tiles were opened, no page was built.
- A part he asked for and a clip of the rounds against the clearing (check 8): by reading the code only.
- Lists were set by script, and jobs were opened by script. Every press named here was a mouse click or a key, but for the requests that the text says I sent. Only 1440x900 was used.
- No reader without this session's context read this report.

## Beside the drive

- **Another agent was at work.** The launch said that nobody else runs a server. From 22:37 a fixer named FX-C had one on port 8493 and later changed files under `studio/` in the live tree. My page came from the frozen worktree, which was still 7deae1e and unchanged at the end. The eight tool and research scripts I compared were equal to the commit's. That agent's server listed the same jobs, so wall times are upper bounds.
- **The owner's Downloads folder.** My clip `redrive_pair_morph_3p2s.mp4` landed there, because two of my scripts shared one browser setting. I moved it out about a minute later, after its md5 matched. A file `fxa_pair_morph_2s.mp4` still lies there. By its name it is the fixer FX-A's; I did not touch it.

## Processes and jobs

- Stopped by pid, none left at 23:04: the server on port 8511 (73613, 88404, 89582), the second one on port 8512 (88734), and the headless Chrome on port 9511 (73669).
- I removed `benchmarks/runs/studio_pick.json`, which was not there when I started. The worktree stays.
- Eleven jobs, all marked as a drive's, under `benchmarks/runs/2026-12-27/studio/`: `align_redrive_ba_20261227-223817`, `loop_redrive_loop_20261227-223939`, `pair_redrive_people_20261227-224449`, `loop_redrive_rounds_20261227-224534`, `pair_redrive_pair_20261227-224829`, `pair_redrive_sun_20261227-225250`, `pair_redrive_sun_window_20261227-225357`, `director_redrive_sun_window_20261227-225414`, `sequence_redrive_seq_20261227-225649`, `pair_redrive_seq_i1_i2_20261227-225652`, `pair_redrive_keep_20261227-230330`. None has a run or rounds waiting.
- Pictures (not tracked): `benchmarks/runs/2026-12-27/studio/agents/pictures/redrive/`. Scripts and logs: `/private/tmp/claude-501/s/737861590267/scratchpad/redrive/`.
