---
reader: the main thread, the fix round, the records round, the next session; none saw this session
shape: report
date: 2026-12-27
---
# B5c: the sequence flow checked and finished

**The sequence flow does what builder B5b reported (`e_b5b_sequence_flow.md`), once eight defects were fixed.** B5b had named
one of them, a lost press; I found the other seven. A clip, a photo and a clip became a joined draft of 480 px in 21.0 s with nothing
typed. The tree is not committed.

**Gates on the final tree, both green:** `make qa` with 1,601 unit tests; `make test` with 1,673 passed and 1 skipped (20:09).

| Asked of the main thread | Why |
|---|---|
| Add `short` to the states of a joint in `.claude/conventions/contracts.md`, line 105 | the documents were written while I worked; the state is new (section "What I changed") |
| Keep or take back: a length that failed is tried again by every draft | B5b had written the opposite on purpose ("a run that fails is not asked for again by every draft"). I chose the retry, because a joint without any transition is tried again too. To take it back, let `runner/joints.py` `_ended` write `"seconds": asked["seconds"]` beside `short`; the joint then says nothing of the failure |
| Decide who fixes the lost press in the other flows | I saw it in a pair job too (section "NOT done") |
| Give the test that fails now and then to the server fixer | about 1 run in 15 under load, on a337c86 too (section "Gates") |
| Run no second studio server beside `make acceptance` | B5b's run of the loop's acceptance drive failed at 18:59 at its restart check. Its log says the render was "left to the studio server that runs it (pid 78108)", the server of another drive on port 8533, gone now. [INFERRED: that server took the render over between the stop and the start] |

Words used here. An **item** is one photo or clip of a sequence. A **joint** is the place between two items. A **joint's job**
is the pair job that makes the transition there. A **draft** is the clip with a long side of 480 px. The studio's other flows
are the loop, the pair (a transition between two photos), the director (a planned one) and align (before and after).
**a337c86** is the last commit, the tree before B5b's work.

## Gates

| Tree | `make qa` | `make test` |
|---|---|---|
| as B5b left it (19:01 to 19:19) | green, 1,589 unit tests in 457 s | green, 1,661 passed and 1 skipped in 547 s |
| final (19:35 to 20:09) | green, 1,601 unit tests in 575 s | green, 1,673 passed and 1 skipped in 667 s |

After `make qa` I changed one docstring in `tests/test_page.py`. Lint, types, audit and prose ran again after it, green, and so did
`make test`, which holds every unit test.

**One test fails now and then, and did so before B5b:** `test_a_second_runner_on_the_same_folder_starts_no_step_twice` in
`test_chain.py`. It turned my first final `make test` (19:45 to 19:54) red: 1 failed, 1,672 passed. I ran it alone about 160 times
on each tree, eight at a time: 12 failures on a337c86, 10 on the present tree. The test plays two servers inside one process, so
both take the finished record for their own. They write through one `stage.json.tmp` (`fs.py` `write_json`) and rename one
`.part` folder. A temporary name for each thread brought it to 1 failure in 96 runs of a copy. I changed neither file.

The skipped test is `test_fits.py:113`, which needs a folder that was deleted. It was skipped before B5b too.

**The older flows.** I ran the unit tests of commit a337c86, unchanged, against the new code: 1,492 passed and 13 failed.
Another 13 were skipped: 11 integration files need the main venv, and two cases need a report that the copy lacks. All of
`test_first_cut.py` passed; B5b did not change that file. One case of `test_chain.py` failed, on a sentence. So the chains of the loop, the pair, the
director and the align flow behave as before. The 13 are the lists that B5b moved. I read each move, and each is right:

| Test file | What moved |
|---|---|
| `test_chain.py` (1) | the refusal's sentence names the new chain `full` |
| `test_flows.py`, `test_jobs.py`, `test_views.py`, `test_registry.py` (1 each) | the fifth flow in a list, a sentence or a table |
| `test_server.py` (3) | one script, one style sheet, one route; the same sentence |
| `test_ranges.py` (4) | the sequence's own settings and one more range that the registry states |
| `test_page.py` (1) | the amber button of the new form |

`join_clips.py` and its fake are in a337c86 with the subcommand `stills`, so B5b's change needs nothing that git does not hold.

## B5b's claims that did not hold

| Claim | What I saw |
|---|---|
| A run that a restart lost: "Press again to go on from there." | True for a new transition. For another length it was false: the next draft passed over the joint and kept the old length. A stop of the sequence lost the length in the same way |
| "Mutation: the chain's lock left out" (`test_many_reads_at_once_start_a_joint_once`) | The test stayed green without the lock. It is rewritten and turns red now |
| The press beside a typed value is lost "since the panel is drawn again" | Two causes, not one, and it happened in all 9 tries (below) |
| 49 mutations, 48 red | Its log holds 54, 53 of them red |
| The gates | never written; the table above has them |

## The runner's rule: a sequence waits for a joint's job

Each condition of the main thread has a test. I broke the code once for each, in a copy of the tree that holds no link into
the repo:

| Condition | Mutation | Result |
|---|---|---|
| restart, the joint's run goes on | the sequence is not told when it ends | red |
| restart, the run is lost | the loss read as an answer | red |
| restart, the run ended meanwhile | no chain moved at a server's start | red |
| the sequence is stopped | the joint's chain left alone | red |
| he stops the joint's job himself | the sequence goes on waiting | red |

All of these ran the first cut of a joint's job. A joint also starts single runs, for another length or for the full size. Four
mutations there stayed green. I wrote 6 tests (8 cases) and rewrote one; 11 mutations on them all turned red.

**Live, with my server killed by SIGKILL while the sequence waited for another length:**

| The run | Before | After |
|---|---|---|
| goes on | `running`, server 36065 | `done`, server 44665: "morph_1p7s, 1.7 s" |
| killed too | `running`, server 47196 | `failed`, server 47453: "The transition between transition.mp4 and match_4_S.jpg was not finished: the server restarted and the run was lost. Press again to go on from there." The next press made it, 3.3 s |

## The drive

My server on port 8466, the file dialog played by `tests/fakes/dialog.py`, mouse presses and keys in a headless Chrome. Three
acts were no presses: I stopped a joint's run by its route, killed my servers from the shell, and wrote the "used before" rows
into the browser's storage before I pressed them. The clips were `2026-09-13/match_4/morph_3s` (1536×1920, 30 a second, 90 frames) and `2026-09-15/ltx/match_4_kf_run1.mp4`
(384×512, 25 a second, 25 frames, made by a video model in the trial of 2026-09-15); the photo was `fixtures/match_4_S.jpg`.
The loop tool's own clip, `2026-11-04/angel/angel/a2/loop.mp4` (1366×1770, 25 a second), came in later as the fourth item. Pictures: `benchmarks/runs/2026-12-27/studio/agents/pictures/e_b5c_sequence_verify/`.

| Press | Observed |
|---|---|
| the fifth task, the dialog, one arrow, "make a first cut" | 21.0 s to the draft: 296 frames, three items, two joints, both a morph of 2 s |
| the end of clip 1 dragged | 90 to 55 frames; the joint: "Its two frames changed." No new job |
| the photo's end dragged | 2 to 3.1 s; after a reload both changes are there |
| "render a 480 draft" | one new joint's job, the other joint passed over; 294 frames |
| "edit this transition", "← back to the sequence" | the pair job with its two tabs and its marks; back on the same joint |
| "+ photo or clip…", "← earlier", Cmd-Z | a loop clip of another scene stands at the end, then one place earlier, then at the end again |
| "stop" while a transition is made, then the draft again | the joint's job is `cancelled` too; the next press goes on. The clip and the loop show two scenes (12 matched points), so a plain cut stands there and the bar says why |
| "render full" | 33.7 s; 399 frames at 1536×1920, equal to the sum of its parts |

The lines of `drafts/transition_and_2/transition_and_2_v2/join.json` in `sequence_transition_and_2_20261227-192743`:

```
{"kind": "clip", "id": "i1", "frames": 55, "first": 0, "last": 54, "of": 90, "fps": 30.0, "in": 0, "out": 55, …}
{"kind": "photo", "id": "i2", "frames": 93, "first": 113, "last": 205, "dropped": []}
```

In the draft before it clip 1 had `out` 90 with 90 frames and the photo had 60. The new one reads `frames` 294, `counted` 294.

**The other flows**, at 19:52 on the final page. I opened the newest job of each through the rail: a loop, a pair, a directed clip, an align job. The editor,
both tabs, a bar and the strip answered, with no page error. "Used before" fills the forms as before. None of the 22 joints'
jobs stood in the rail, under its filter or on the start screen.

## What I changed

| Defect | Seen | Now |
|---|---|---|
| A length whose run was lost or stopped with the sequence was forgotten | test, live | it waits for the next draft (`runner/joints.py` notes a length once its run is over) |
| A length whose run failed, or that he stopped there, left no word: the step read "morph_2s, 2 s." | test, drive | a new state of the joint, `short`: the clip is joined with the old transition, the joint and the bar say why, the next draft tries again, "keep the old length" takes the wish back |
| A joint whose job's folder he deleted stayed a plain cut for good | test | a new job is made |
| A wait that breaks named the step and not the joint | test | the reason starts with "Between walk.mp4 and door.jpg" |
| A failed draft was never said in the bar while a change waited, and a sequence's changes wait until its last step | live | the bar gives the reason, with the draft button (`web/js/changes.js`, for a sequence alone) |
| A value typed, then a press on another button: the press was lost | drive | kept, for presses of 0 to 300 ms: 10 of 10 on a button of the panel; "render a 480 draft" took the typed value 3 of 3 times (before the change I had not seen that button fail) |
| After a move, the bar of a new joint showed no settings for up to 5 s | drive | the page asks for the job at once |
| In those 5 s "show the whole clip" counted the items of the old order, so it could have named another item | read in the code | it counts the plan's own items |

**Why the press was lost.** The browser tells the field before it tells the button. The field's
change is sent, and its answer draws the panel anew. After a press of 40 ms or more the button under the pointer was
therefore a new one, and the browser reported no click. After a shorter press the field's request was still out, and
`workPost` in `changes.js` drops a second request. In `web/js/sequence.js` the change now waits until the
pointer is up, and the press waits until the change is kept. A refused change stops the press, and its reason stands.

New tests: 6 in `test_sequence_flow.py`, 4 in `test_page.py`. The 9 mutations on the page tests turned red.

**How it is turned off:** with B5b's flow, `enabled: False` in `registry/sequence.py`, or the commit reverted.

## The detector

It found nothing in 12 scans of the open editor: at 2560×1440, 1440×900 and 1280×800, the whole sequence, a clip, a joint and
a photo each. It found a gradient title that I planted. Nothing scrolls, and the timeline ends 8 px above the window's edge.
The commands that `make detector` prints open the page in a fresh browser, which shows the start screen, so I attached the
detector to my own Chrome instead.

## NOT done

- **A pair job loses the press too.** I typed a length and pressed the "director" tab, for 0 and for 90 ms: the length was
  kept, no click reached the page and the tab did not open. [INFERRED] a337c86 does the same, since nothing on that path changed;
  I did not run it. The loop, the director and the align flow were not tried.
- **Three claims of B5b's drive are unverified by me**: the decibels across a joint, the row with the turned HEVC clip, the HEIC
  photo and the uneven clip, and the wipe made in a joint's job.
- **The system's real file dialog was not opened**, and no clip from a phone was read.
- **A draft fails when you trim a clip while one of its joints is being made.** It ends `failed` and names the joint, and the
  next press goes on. A test holds that; I did not change it.
- The limits of B5b's report stand: motion through a joint, sound, HDR and dragging items.
- `make acceptance` was not run.

## Processes started and stopped

Servers on port 8466, one after another: 12794, 28224, 36065, 44665, 45095, 47196, 47453, 71348. Chrome on port 9466: 12817,
71378. All are gone. B5b's nine servers and its Chrome (38993) are gone too.

My jobs, all under `benchmarks/runs/2026-12-27/studio/`: `sequence_transition_and_2_20261227-191528`,
`sequence_transition_and_2_20261227-192743`, and the seven jobs of their joints, `pair_transition_and_2_*`. My drive wrote
`benchmarks/runs/studio_pick.json`, which did not exist before; I removed it.
