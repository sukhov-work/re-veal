---
reader: the main thread, then the records round and the next session; none saw this work
shape: report
date: 2026-12-27
---
# FX-A: the fix round on the bar, the flows' pages, the start screen and the sentences

**The findings that the brief `briefs/fx_a_bar_flows.md` gives me are fixed in the tree, on commit f6071fc plus the other two
fixers' work. The change is not committed.** `make -C studio qa` and `make -C studio test` are green, with the limits named in
"Tests and their mutations".

- The clip of a before and after now holds the frame, the length and the shape he set.
- After a full render the amber button gives the file.
- Two unrelated photos lead to a clip with one question on the way.
- Each row of "Findings" names the drive with real clicks, or the test, that shows it. One row of the bar was only played inside the
  page: the one for a file that cannot be read.

| Asked of the main thread | Why |
|---|---|
| Restart every studio on this tree once the change is committed, his too | mine of the old code stood beside the new one until 21:09, for the comparison. It took over my own cut rounds and ran two looks (with the stand-in for Claude) |
| Tell him that the setting `warp` never set how far a picture bends | the page, its card names and the tool's help all said so; section "What `warp` does" |
| In the records round, change the sentence in `conventions/studio.md` on copied help texts | a pair's settings are said in plain words now; the tool's own words stand in a test |
| Take the two backlog rows of "Not done" | they need the server, or a wider round of text |

**How it is turned off:** by reverting the commit. No flag guards the bar, and no file of a job changed its shape for the page.

## Words used here

| Word | Meaning |
|---|---|
| he | the owner, the only user of the studio |
| the bar | the line over the picture that names the next step and holds the amber button |
| first cut | the runs after one press that lead a new job to a small draft |
| stop | a first cut that ends without a clip and asks him something |
| recipe | a named way to make a clip, with its start values |
| chip | a small button that names another recipe for the same photos |
| director | the Claude run that judges a clip and says what to change. One such run is a look; several in a row are rounds |
| card | a proposal of the director or of a measure, with its own buttons |
| strip view | the older view of a job, one tile per step, behind a button |
| rail | the column on the left with the list of jobs |
| ruling N | a ruling of the main thread for this round, numbered in `briefs/fx_common.md` |
| the stand-in | the tests' fake `claude` program; no paid run was started |
| FX-S, FX-B | the fixers of the server and of the editor in this round |
| C1 to C31, D1 to D12 | the findings of the critique (`e_critique.md`) and of the acceptance drive (`e_acceptance.md`, F1 to F12 there). The numbers missing here belong to FX-S or FX-B |
| U-1, U-16, U-17 | rows of `_followups.md` |

Paths are under `studio/src/reveal_studio/`; a script without a folder is in `web/js/`. Tests without a file are in
`studio/tests/test_page_bar.py`, which is new.

## Findings

| # | What he met | What changed | Shown by |
|---|---|---|---|
| C1, D8 | a before and after stored a changed setting, showed the old one and saved with it | `align.js` `alVal` reads the waiting change first; `alMode` too. The settings of the completed export and of the joint measure read the same function | drive 1, 12; `test_a_setting_of_a_before_and_after_is_the_waiting_one` |
| the lost press (`e_b5c_sequence_verify.md`) | a press on a button was lost when it left a changed field | `align.js` `alKeep`, `director.js`: through `sqPost` of `sequence.js`. The pair's and the loop's rows are FX-B's | drive 5; `test_a_press_that_leaves_a_field_waits_for_it_in_every_flow` |
| C2 | "render full" rendered another clip than the one on screen | `next.js` `clipRow`: "go on from this clip" comes first | drive 3; `test_the_bar_speaks_of_the_clip_on_screen` |
| C3 | a finished clip led into second look, page and grade | `clipRow` offers the file, "keep this one", "ask the director" | drives 2 and 4; `test_a_finished_clip_offers_its_file` |
| C5, D4 | a stop went on asking beside a newer clip | `next.js` `chainOver` | drive 6; `test_a_stop_is_silent_once_something_newer_stands_there` |
| C13 | an applied card was called a recipe | the card's title stands in the bar | "Join the beats into one motion is applied."; `test_a_card_that_was_applied_is_named_in_the_bar` |
| C4, ruling 7, U-17 | three stops for two unrelated photos, facts nobody measured, advice for another recipe | a chip opens the marks in the same job and says what this recipe needs; marks no rule can plan go to the director, with the price | drives 14 and 15; two tests, `…needs_marks_opens_them_here` and `…no_rule_can_plan_go_to_the_director_at_once` |
| U-16 | a directed clip without a generated still is a double exposure for a while, and nothing said so | the bar says it on the clip | drive 14 |
| D10 | "One person changes places" was offered on two stills and refused | the chip opens the marks, then "make it that way" | drive 18 |
| D11 | after "discard" the bar named the discarded recipe | FX-S takes it out of `choice.json`; the page reads it again at once, and "discard" stays in the bar | drive 19 |
| D7 | the bar asked for marks beside a finished plan | "The director has planned the clip." comes first | drive 10; `test_a_plan_of_the_director_comes_before_the_marks` |
| D12 | a tick box unticked itself | the box is off, with its reason, while the value is the plan's | 63 of 63 boxes in drive 10; `test_a_box_that_sends_nothing_cannot_be_ticked` |
| D6 | without a `claude` program the director's tab was a dead end | the tab sends the request with his words | drive 7; `test_without_a_program_the_words_still_go_out` |
| D9, the page's part | a job that cannot be read showed the start screen without a word | the start screen names the job and the reason | drive 11; `test_a_job_that_does_not_open_says_why` |
| ruling 1 | rounds went on after a restart | "The rounds are paused, with 3 looks left." and a press with its price | drive 13; `test_paused_rounds_go_on_by_a_press_alone` |
| ruling 10 | presses that start Claude without a price | "$1.00 at most", the present cap, on each | `test_money_stands_on_every_press_that_starts_claude` |
| C11, ruling 8 | 86 rows without a picture, twice | one list in the rail: kept, the newest five scenes, the older ones behind one line; "put away" on each row | drive 16; `test_one_list_of_jobs_with_pictures_and_put_away` |
| C14 | the director's tab held the cards of every clip | the cards of the clip on screen; the others fold under their clip's name | drive 9; `test_the_cards_are_those_of_the_clip_on_screen` |
| C18 | a chip press rendered nothing; "you accepted none of them as it was" | the press makes a draft while "live" is on; "This is your usual start for two photos of one spot." | drive 8 |
| C9, my part | the recipe's line came and went and moved the picture | it stays through a preview and a run. FX-B has since moved it to the right panel once there is a clip | `test_the_recipe_line_prints_what_was_measured_and_asks_the_rest` |
| C7, my part | hints that quoted the command line | the 14 settings of a pair, 37 new names in `registry/called.py`, and hints in nine tables | `test_the_settings_of_a_pair_are_said_in_plain_words` |
| U-1 | sentences that say a render waits for a grade | eight sentences of the registry and two of the page | `test_no_sentence_says_that_a_render_waits_for_a_grade` |
| C17, C19, C24, C26 | a red bar that nothing crossed; "mark" for two things; the last job's name in the form; "the couch texture" on every loop | `pair.js`, the hints, `home.js`, `panels.js` | the text tests; the name field in drive 10 |
| `e_b2b_first_cut.md` | sentences its change made untrue, six rows without a control | rewritten or gone | the prose test |
| README | "four flows" | five; the rows for `REVEAL_STUDIO_DIALOG` and `REVEAL_STUDIO_DRIVE` | read |

C22 (settings beside a stop) and C27 ("You edit another plan") are FX-B's and stand in its report.

## What left the bar, and where it stands now

| Control | Now |
|---|---|
| "grade round N…", "save your grade" | strip view, tile "grades": the form with "save your grade" and "leave it ungraded" |
| "build the page…", "build the page without it", "build the page anyway" | strip view, tile "page": "build the page", with the box "build it without a second look" |
| "open the page" | strip view, tile "page": the link "open the review page" |
| "ask for a second look", "ask again" | the bar's "ask the director, $1.00 at most", the director's tab, and the strip view's tile "skeptic" for several clips at once |
| "say what to look at…" | the field of the director's tab, and the form of the tile "skeptic" |
| "start round N", "render another" | gone; a changed setting offers its own draft |
| "change the settings", "change the plan", "edit the plan" | the settings beside the picture, and the timeline. In the strip view "edit the plan" stays for a loop that jumps |

"download the clip" gives the clip on the screen. With a draft on screen it stands there only when the same settings were rendered
full since, and it gives that full render. Its hint names the clip, for example "morph_2s, the full render, 1920 px".

## Driven

Real mouse events in a headless Chrome at 1440×900. The old page of commit f6071fc ran on port 8461, the tree on port 8460. Lists
were set by script, since a headless Chrome opens none. Pictures:
`benchmarks/runs/2026-12-27/studio/agents/pictures/fx_a/` (not tracked).

1. **The lost settings**, on `align_match_4_s_match_4_f_20261227-182336`, a job of the acceptance drive that holds a clip. A click on
   "Before keeps its frame", a drag of the length, the shape 1:1.

   | | Old page | New page |
   |---|---|---|
   | waiting in the job's folder | before, 9.7 s, 1:1 | the same |
   | the fields | after, 4.6 s, 4:5 | before, 9.7 s, 1:1 |
   | the bar | "The clip is ready." | "Save this one too. Sliding reveal, 1:1, 9.7 s, on Before's frame." |
   | the timeline | 9.70 s | 9.70 s |
   | the save | off | on |

   A reload and the strip view show the same. The record `20261227-204114_render` holds `aspect 1:1, seconds 9.7, frame before`.
2. **A pair to its file**, `pair_fxa_pair_20261227-204206` (`match_5`): a draft after 13.0 s, "render full", then "download the clip"
   gave `fxa_pair_morph_2s.mp4`.
3. **An older clip on the picture**: "You look at morph_2s. The settings on the right belong to luma_2s_2.", amber "go on from this
   clip". After the press the settings are that clip's.
4. **His own job** `pair_mismatch_3_20261226-235929`, read only: "Claude found faults in this clip.", amber "ask what to change, $1.00
   at most". The old page said "Grade round 1." The grade form opens by its tile in the strip view. No file of the job is newer than
   my start (0 files, checked again at 21:28).
5. **A value typed, then a press elsewhere**, held 0, 90 and 250 ms, in a before and after and in a directed clip: 6 of 6 presses
   landed and 6 of 6 values were kept. On the old page the directed clip lost the presses of 90 and 250 ms.
6. **A stop beside newer clips**: `chain.json` of my own job set to `failed`, then put back. The old page: "The first cut stopped at
   step 3 of 3." The new one: "The clip is ready."
7. **No `claude` program**, on port 8462: "ask the director…", the words typed, "send the request" wrote the request with them. With
   the stand-in back, "start it now, $1.00 at most" ran it, and "see what to change" led to its card.
8. **A chip on a finished pair**: one press made the draft `luma_3s`; the clips before it stayed.
9. **The director's tab** of `loop_b1angel_20261227-163542`: with `two_poses` on the picture its four cards fold as "4 proposals for
   two_poses_v3 (draft)", and the tab is 1,293 px tall in place of 2,156.
10. **Controls the acceptance drive had not pressed.** In a directed clip: "let the director plan it", "look at the plan", a card's
    "apply and render a draft", "render a 480 draft". In a pair: "cancel" of a render, "stop" of a chain, the form's list with "only
    open it". On a card: "open that job". The name field was empty after each new job.
11. **A job that cannot be read**, `loop_angel_portrait_20261227-185727`, before FX-S's fix: "The job … did not open: the studio's
    answer could not be read."
12. **A repainted wall**, `align_fxa_wall_20261227-205704`: the list and the typed name of the form, an outline by five clicks, the
    surface fit at 100 of 100, a box to keep. 120 for the field and `600,300,1600,2000` for the 4:5 window stood in the fields and in
    the request. The words typed for the director went out with "direct it".
13. **Rounds cut short by a restart**: four looks asked for, my server killed by SIGKILL after the first. After the next start no look
    ran in 9 s, and the press made the three that were left.
14. **Two unrelated photos to a clip** (`mismatch_3`): one stop.

    | He presses | He reads |
    |---|---|
    | a form and two photos, "make a first cut" (4 presses) | "The first cut needs a word from you. The two photos share no geometry: 6 matched points, and 30 over one plane are needed. Reveal refused to line them up. Mark what becomes what, or let the director plan the clip." |
    | the chip "Through a window into the second photo" | "Mark photo A whole. Then draw the window, the screen or the frame it goes into on photo B, in the same colour." |
    | "whole photo", photo A, "box", a drag on photo B | "These two photos share no geometry, so a morph has nothing to follow. A directed clip reads your marks as its layers." |
    | "make a directed clip from these marks" | a draft after 16.3 s: "For a while two pictures lie over each other in the pane, because this clip has no generated still between them. The studio cannot make one yet." |

15. **The sun and the galaxy** (`mismatch_5`), by two chips. The core of the galaxy is less than half the sun's size, and no rule plans
    that.
    - "A big light falls away into a small one", the recipe that fits: one stop and two strokes. Then amber "let the director plan it
      from these marks, $1.00 at most" shows the plan on a card, and "apply and render a draft" makes the clip. That is 9 acts from
      the start screen, two of them strokes.
    - "One light becomes the other": one stop, and then a refusal, "These marks do not decide a clip yet.", with the same amber press.
16. **The rail**: a row leaves on "put away" with "bring it back" beside it; "show the jobs put away" lists them, a drive's jobs among
    them; "bring back" returns one. By keyboard: Tab to the row, Tab to its button, the arrows to the next row.
17. **"see what to change"** on a clip judged NOT READY with open cards: no second look is paid for.
18. **"One person changes places"**, `loop_fxa_loop_20261227-211637`: the chip asks for the person on both stills; with a box on each,
    "make it that way" made the draft `changes_place`.
19. **The discarded recipe**, `loop_fxa_loop_b_20261227-212726`, with "live" off: "One view in another season or light" pressed, then
    "discard". The line names "Two poses, gentle" again at once, and after a reload.

Played inside the page only, by a changed answer of the server: the row for a file that cannot be read (`broken`).

## What `warp` does

`transitions.py:236` blends the preset's own pace with an even pace by this number. The shift itself is always whole. Measured on
`match_5`, preset morph, 1 s at 480 px, `--warp 1` against `--warp 0`, mean difference in grey levels: 3.6 at the middle frame,
12.9 at frame 6 and 15.3 at frame 22 of 30. The middle frames of both stand 21.5 and 21.7 away from a plain mix of the two
photos, so both bend. The page now calls it "how gently the movement starts and stops", also in the director's request, which
reads the same table. The tool's help still says "geometric warp amount 0..1"; I did not touch the tool.

## The sentence of the loop's snapshot

Old, `registry/loop.py:257`: "His grade text for a round, saved verbatim with the page md5 it was given on. A new round's first
render waits for the previous round's text, or for the round to be marked ungraded by his word."
New: "Your words for a round, saved as you typed them with the page md5 they were given on. The next render does not wait for
them, and a round can be left ungraded."

`tests/test_loop_snapshot.py` holds a digest per stage. One string moved, by hand, at lines 647, 927 and 1253:

```
-            "54324428ce4e16c3",
+            "41b49f016a042c61",
```

No other string of that file moved, so no other stage's text changed. In `tests/test_registry.py` the digest `stages` went from
`83b7f497d40f9380` to `83a0443a68dd99e7` for the same sentence. The digest `hints` there went from `2f020005f0fd2439` to
`5801be4abfa155cf` for 14 reworded rows of `registry/hints.py`; the brief names three of them, the others quoted the command line
or, for `warp`, were wrong. The count held at 296.

## Tests and their mutations

| Gate | When | Result |
|---|---|---|
| `make qa` | 21:12 to 21:22 | green, 1,727 unit tests in 567 s |
| `make test` | 21:31 to 21:42 | green, 1,802 passed and 1 skipped in 660 s. The skipped one is `test_fits.py:113`, whose folder was deleted before this round |
| lint, format, types, audit, prose and eight test files (417 tests) | 21:42 to 21:44 | green |

All three fixers edited the tree during these runs, so none of them is a run of one fixed state: the main thread's own run is.
After `make test` I changed one line, the amber button of a completed export judged NOT READY (`align.js`), and drove it. A run of
`make test` before that one was ended at 81 % by FX-B's `pkill` (Error 143), with no failure until then.

`tests/test_page_bar.py` has 20 tests. At 21:31 I applied 23 mutations to a copy, one to three a test: 23 of 23 turned red. I also
broke the code once for `test_pair_flow.py`, `test_registry.py` and three moved tests of `test_page.py`: all red. The snapshot
test could not run in a copy (it needs the real tree), so its mutation is unproved; the digest it holds is computed from the
sentence.

Pins that moved: 13 assertions of `tests/test_page.py` on the scripts above; two sentences of `tests/test_pair_flow.py`. In
`tests/integration/test_transitions_help.py` the page's sentences no longer start with the tool's help. The tool's words stand
there as a table, so a change of the help still turns the test red.

The detector at 21:32 found nothing in 24 scans: the start screen, its form, one job of each of the five flows and a stop, each at
2560×1440, 1440×900 and 1280×800. The director's tab had 0 at 1280×800. A paragraph I planted was found.

Files I changed outside my list: `web/css/start.css` (one line, a stop's sentence is 66 characters wide in place of 100),
`tests/test_pair_flow.py`, `tests/integration/test_transitions_help.py`.

## Not done

- **The recipe's line names the recipe of the last first cut.** In a job with two of them it can name another one than the clip on
  screen was made with. The server would have to say it per clip. For the backlog.
- **About 40 hints of the strip view** on records, md5s, probes and readers keep the scripts' terms. The critique named hints of the
  editor only. For the backlog.
- **"open it only", the second button of a card that proposes another kind of clip,** was not pressed: no job at hand held a card that opens another flow.
- **The real `claude` program** was not started, and the real file dialog was not opened.

## Contracts I gave to FX-B, all in the tree

`cutAsks(v)`: whether a stop asks while the job has no clip. `keepClip(c)`: keeps a clip and says so. `sqPost(fn)` of
`sequence.js` for a press that leaves a field. `next.js` `markRow` reads `MK.bar.undecided` and the key `mk:true` of `marks.js`.
FX-B moves the node `#nextRecipe` into the right panel; `next.js` finds it by its id.

## Processes and jobs

All stopped by pid, none left at 21:44. Servers on port 8460, one after another: 49493, 74330, 79246, 84920, 86739, 89454, 92902,
93396, 93744. Port 8461 (the old page): 49026, stopped at 21:09. Port 8462: 53799. Chrome on port 9610: 49045, gone by 21:26 without
a word in its log, then 16303. I removed `benchmarks/runs/studio_pick.json`, which held my picks only.

My servers touched no job of another agent (their logs name mine only). Thirteen jobs of mine stand under
`benchmarks/runs/2026-12-27/studio/`, all put away:

- `pair_fxa_pair_20261227-204206`, `pair_fxa_open_20261227-210006`, `align_fxa_wall_20261227-205704`,
  `loop_fxa_loop_20261227-211637`, `loop_fxa_loop_b_20261227-212726`. The two loops link copies of `match_5` in my scratch folder, so
  they break when it is cleared.
- `pair_mismatch_5_s_mismatch_5_f_20261227-204419`, `…-210321`, `…-212638`; `director_mismatch_5_s_mismatch_5_f_20261227-204431`,
  `…-210502`, `…-212658`; `pair_mismatch_3_s_mismatch_3_f_20261227-210555`; `director_mismatch_3_s_mismatch_3_f_20261227-210626`.

Two jobs of the acceptance drive served as well. `align_match_4_s_match_4_f_20261227-182336` holds one clip more. In
`director_mismatch_5_s_mismatch_5_f_20261227-184710` I changed the length and took the change back.
