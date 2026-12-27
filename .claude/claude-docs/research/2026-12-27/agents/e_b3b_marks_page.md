---
reader: the main thread, then the review and the fix round; none saw this session
shape: report
date: 2026-12-27
---
# B3b: painting marks on the page

## Result

The editor has a painting mode for all four flows, driven with real pointer events. One acceptance line is not met as written: two men painted alone give no directed clip by rule.

| Acceptance line | State |
|---|---|
| a stroke on the man in yellow gives a region in under 2 s | met: 0.33 s from the button's release to the region, at a load of 12 |
| "not this" cuts it | met: 0 of 26,772 mask pixels left where the stroke went |
| the same colour on photo B, one row for both photos | met: "photo A 1.9 % · photo B 4.2 %" in one row |
| "make a directed clip from these marks" ends in a 480 draft | NOT met as written: the server refuses to plan from two men alone. With photo A marked whole and the window outlined on B, the same button made a draft in 11.3 s |
| loop: one colour on two stills, the draft's plan holds `leg_anchors` | met: 13 matched points on each of the two legs |
| `wall_1`: the subject's mark is the outline the surface fit reads | met: 24 corners in `--subject`, 165 of 165 test windows agree |
| a reload keeps the marks; an older job opens with none | met on 1 reload each of a pair and a loop, and on 5 older jobs |
| the detector at 0 with the mode on, three sizes | met: 0 findings in 15 states; a planted gradient text was found |
| both gates green | met in parts: `make qa` green; `make test` as its two layers, see "Gates" |

**Asked of the main thread**
- Delete my drives' jobs or leave them in the rail; they are named under "Processes and jobs".
- Decide what the button does when the marks decide no plan. Now the bar says so and offers "let the director plan it", which starts a paid Claude run. I did not press it. Should the amber button go there by itself?

**Reversible:** the mode is off until "paint marks" is pressed. To take it out, remove the four tags in `index.html`, the five calls in `editor.js` and the one in `viewer.js`. The key `drop_last` and the painted frames on the timeline change nothing for a job without marks.

## What was built

| File | Holds |
|---|---|
| `web/js/marks.js`, `web/css/marks.css` | the tools, the pictures, the list of marks, the bar's row, the keys |
| `registry/hints_marks.py` | the page's 26 controls and regions, 2 chips and 36 sentences; `marks.js` reads each sentence by its key |
| `web/js/draw.js` | an option `stack`, so the outline tool can lie over another picture than the viewer's |
| `web/js/editor.js`, `web/js/viewer.js`, `web/index.html` | the mounts: five calls, one call, four tags |
| `jobs/marks.py`, and the header of `server/routes_marks.py` | `drop_last: true` takes a mark's last stroke back and keeps its id (your message of 16:18) |
| `views/timeline.py` | `_owner_marks` also reads the marks painted on a frame, as items of the kind `painted` (the same message) |

How it works, for whoever changes it:

- **Mount.** `mkOpen()` opens the mode, `mkOpen('frame')` opens it on the shown frame. Builder B2b's button "mark what becomes what…" in `next.js` calls the first.
- **The pictures** are the whole photos, not the viewer's canvases, since a mark is counted in the photo's pixels. The viewer stays loaded and hidden under them.
- **Requests** go one after the other. A second stroke of a colour waits for the first, dimmed, and then finds its mark.
- **"It takes"** is the engine: "the thing" (`auto`), "near the stroke" (`grabcut`), "only the paint" (`exact`). A press also makes the last mark again, so a wrong region is one press away from the next try.
- **The answer line** over the pictures says what was taken and its share of the photo, then the next step.
- **The bar** holds the one amber button, through `S.ask` as a drawing does.
- **A painted frame** is stored once, in `marks.json`. The timeline shows it as a hollow mark. Delete, or "remove" in its properties, takes it off.
- **A directed clip** comes from builder B2b's change of technique, which copies the marks. My own re-post of the strokes was removed when that landed.

## Shapes that differ from the design note

- The tools stand in a line over the pictures, not beside them. Two landscape photos side by side need the width: at 1280×800 each is 346×247 px.
- The brief asked for one amber button in the panel. It stands in the next bar, where `DESIGN.md` puts it.
- In a before and after each mark has its own row. Its two photos are not linked by colour.
- A mark in a before and after starts as "the subject" on Before and "do not cut" on After. The server's own start, "becomes", means nothing there.
- With Option held, the brush cuts as "not this" does.
- `marks.css` brings no new token. The eight colours come from the server in `--c`. The dimming of what no render shows is the ground colour at 66 %.

## Tests and their mutations

| File | New tests | Mutations, all red on a private copy |
|---|---|---|
| `tests/test_page.py` | 8 | 19 |
| `tests/test_marks.py` | 1, and the test of unread sentences now reads `marks.js` | 3 |
| `tests/test_timeline.py` | 1 | 3 |

Two mutations stayed green at first; I tightened both tests, and all 25 turned red on the final files at 17:01. `tests/test_server.py` lists the new script and sheet. The mutation script is `scratchpad/b3b/mutate.py` under `/private/tmp/claude-501/s/737861590267/`.

## Gates

| Run, on my final files | Result |
|---|---|
| `make qa`, 17:04 to 17:11 | green: 1,513 unit tests; lint, mypy, audit and prose pass |
| the integration layer alone, 17:12 to 17:13 | green: 69 passed, 1 skipped |
| `make test` in one run, 16:51 to 17:00 | 1 failed, 1,573 passed, 1 skipped |

`make test` was not run again in one piece. The two green runs above cover the same tests. Reds that were not mine, all gone by 17:11:
- `tests/test_pick.py::test_a_typed_field_shows_only_after_the_server_said_there_is_no_dialog`, 16:51 and 17:00: it lists `home.js`, builder B2b's file.
- Two cases of `tests/test_chain.py::test_an_unknown_kind_and_a_bad_cap_are_refused`, 16:51: builder B1's improve chain had landed before its test.
- The layout of `registry/common.py:57`, 16:41 to 16:51: it stopped `make qa` at lint.

The last `make qa` printed one warning: a rename of a `.part` folder failed inside `tests/test_two_servers.py`, which passed. I did not look into it.

My layout edits after the detector's 15 states were scanned on one more job at the three sizes: 0 findings.

## What was driven and what was observed

Every press, drag and key was sent to a headless Chrome as an input event. The exceptions: the meaning's list was set by script with its own change event, and one playhead move was made by script.

**A new pair job from `fixtures/mismatch_3_S.jpg` and `_F.jpg` by path** (`pair_b3b_final_20261227-163910`):

| Step | Observed |
|---|---|
| a stroke down the man in yellow | 330 ms; "Red holds the person: 2.7 % of photo A" (element table) |
| "not this" over his trousers | 635 ms; 1.9 %; the region now grows from the stroke |
| the same colour on the man in front, photo B | 265 ms; "the person and the bag: 4.2 %" |
| "make a directed clip" | no plan. The bar: "These marks do not decide a clip yet. … a window needs a mark over half of it or more. One way: mark photo A with 'whole photo' …" |
| photo A whole in blue, the window on B outlined in blue, the button again | the directed job opened and its 480 draft was done after 11.3 s |
| in that job, the man on B in green as "stays in front", the button again | a second plan and draft after 16.0 s; the list says "The plan uses it." |

**What the first draft looks like** (`2_draft_from_the_marks.jpg`): the crowd stands behind the lounge's glass, the camera pulls back into the room, and the pane becomes the pines. What looks wrong:
- Frames 32 to 62 show two pictures over each other in the pane.
- Photo A is stretched to 1.87 times its own width in the pane; the plan's note says so.
- A blurred strip runs along photo A's lower edge at frame 24.
- The two red men take no part. The list says "Not in the plan. This pair needs the director: the rule holds one idea at a time."

In the second draft I see no difference at this size. The owner has seen neither.

**A new loop job of the angel stills** (`loop_b3b_angel_20261227-162754`): one cookie in green on both stills, 354 and 347 ms. The panel listed four changes. After "use the marks" the 480 draft took 5.2 s, and the plan in its record holds `through: []` and 13 `pairs` on both legs.

**The pair `match_4`** (`pair_b3b_match_4_20261227-163206`): the cabinet in red on both photos, "use the marks", then the bar's draft in 4.3 s. The record's `anchors` holds the five matched points.

**A new align job of `wall_1`** (`align_b3b_wall_20261227-162850`): one stroke across the wall, and a box over the signature on After. "Use the marks" stored one outline and one box and set the match to surface. The fit took 23.5 s: confidence 100, rmse 0.46 px, 165 of 165 held-out windows.

**A frame of a clip:** a stroke on frame 12 of the loop's draft, 215 ms. The mark stood on the timeline at frame 12 with my word. One frame on, the picture showed none. A press on the mark came back to it, and Delete took it off.

**The click tool.** On `mismatch_3` a click on the flag took the flag, 3.4 %, in 378 ms. On an angel still, which has no table, a click on the sweater took 4.9 % of like-coloured pixels.

**A refusal.** A wide "not this" over the whole man answered beside the picture: "Nothing is left of the stroke: every painted pixel is also painted as not this." The stroke went, and the mark stayed as it was.

**Hovering.** A list row lit its outline and its fill; an outline lit its row.

**Undo.** Cmd-Z after a second stroke gave the first region back under the same id. An erased mark comes back from its strokes under a new id, because the server gave the old one up.

**Keys.** Every key of the list was pressed. `]` changed the brush and trimmed no bar. A Cyrillic layout works by the key's place. A box was drawn and saved by the keyboard alone.

**Older jobs:** five jobs of 2026-11-04 to 2026-12-26, all four flows, opened with no mark and no POST. The adopted one's photos have left their folder: it opens on the clip's frame and says why. A HEIC photo says that it takes no mark.

**Sizes.** At 2560×1440, 1440×900 and 1280×800 the pictures, the timeline and the step series show without a scroll, on five jobs.

## Where the selection was wrong

| Photo, thing | Taken | Way out that I drove |
|---|---|---|
| `match_4` A, the cabinet | the whole building, 80 % | "near the stroke": 20 %, the cabinet without its grey top (1.7 s) |
| `match_4` B, the same cabinet repainted | the middle only, 10 % | none tried; the outline tool is the sure one |
| `mismatch_3` A, the man in yellow | right, but in four pieces, cut by the fence and the table | "not this" |
| `mismatch_3` B, the man in front | the man and the towel, as "person and bag" | not needed |
| `wall_1` Before, the wall | both upper corners and a strip at the left are missing, 46 %; 4.2 s at a load of 9, over the 2 s | the fit held all the same |

The cabinet's 20 % against 10 % goes into the matched points as a change of size.

## Not done

- **A pair without a plan still leaves a director job** with "no render yet" in the rail, because the server needs that job to read the marks. The next press uses it again.
- "Let the director plan it" shows in the bar when the marks decide nothing (builder B2b's `WAYS.director`). It was seen and not pressed.
- After a reload, a press on "it takes" makes the newest mark of the chosen colour again, also one whose points are in the settings already. The tools open on a free colour, so it needs a colour chosen first; Cmd-Z takes it back.
- Outside the mode, the list of unsaved changes and the bar print a pair's matched points raw ("A=1960x2450@e9c5e9a4 B=…"). The mode says "5 matched points". The function is `workWords` in `web/js/changes.js`, builder BW's file; `mkWords` in `marks.js` has the words.
- No zoom in the mode. "Show it larger" gives one photo the whole width.
- Photos after an adopted run: the page asks for them once and logs a 404 for each.
- A mark's colour cannot be changed on the page; the route can.
- The outline of a region has no holes; its fill does, in a browser that knows `mask-mode`. Safari and Firefox were not tried.
- The owner's docs (`STUDIO.md`, `ARCHITECTURE.md`, `contracts.md`) do not mention the mode, `drop_last` or the kind `painted`.
- No reader without this session's context read this report.

## What the text alone did not settle

- Which marks decide a directed clip. The brief's acceptance reads as if two men would do; `jobs/marks_plan.py` needs a window or two lights.
- Where a mark on a frame is stored for the timeline. Ruled by you at 16:18.

## Processes and jobs

- My studio server ran on port 8463, restarted after each change: pids 18870, 19858, 20369, 21025, 21664, 29113, 29483, 31274, 31835, 32374, 39512, 41469, 55169, 57309, 69167, 89917.
- My headless Chrome ran on port 9463: pids 18893 and 69485.
- All are stopped; nothing listens on either port at 17:05. The owner's server on 8380 was not touched.

Jobs of my drives, all under `benchmarks/runs/2026-12-27/studio/`: every id that holds `b3b`, (14 jobs), and `pair_mismatch_3_s_mismatch_3_f_20261227-162515`, `director_mismatch_3_s_mismatch_3_f_directed_20261227-162632`, `director_mismatch_3_s_mismatch_3_f_20261227-162713`. One of them, `align_b3b_heic_20261227-163127`, links to the owner's `~/Downloads/IMG_8162.HEIC`, which was read and not changed.
