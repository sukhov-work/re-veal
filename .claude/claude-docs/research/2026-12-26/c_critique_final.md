---
reader: the main thread of the 2026-12-26 session, then the builder of the fix round, both cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_critique_final.md (gitignored). Its author is the critique subagent (Opus 5.6). Its brief is briefs/w5c_critique.md. The evidence stays beside the original: critique_shots/. For the record: it scores the page of commit 8d7a755, before the fix round. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
Score 27/40 (this morning 22, phase B 26). Detector: 0 findings on 72 screen scans and 3 URL scans; its control fired 6 of 6 times. DEGRADED: single-context (one subagent ran the design review and the detector; the scores were saved at 20:26:05, before the first scan).

<!-- Written by the critique subagent of brief w5c_critique.md, Opus 5.6. The page was the tree's at commit 8d7a755; its files had the same md5 at the start and at the end. It ran on 127.0.0.1:8461 (a clone with the 68 jobs) and 8462 (a clone with none), in my own headless Chrome on port 9461. Screenshots are in critique_shots/, scripts and logs in critique_shots/drive/. Paths without a folder are under studio/src/reveal_studio/. -->

# The rebuilt page: critique, cold walks and acceptance drive

## Findings: the final critique

**Verdict.** The new structure works. Every job opens on its next step, the one amber button is in the window at every size, and a first loop draft takes 5 clicks and 1 typed field instead of 13 and 8. The align flow gives the recorded numbers, and its clips have the recorded md5s where one exists. I would not show it to the owner before four fixes.

1. **A grade you did not give is saved.** The director's form shows empty boxes and saves the last round's picks.
2. **"Save the photos" gives the wrong frame.** With "After keeps its frame" chosen, you get After warped and cropped.
3. **A wrong fit reads as success.** On `wall_2` the page says "They line up. 86 of 100" for a fit with no point on the wall.
4. **"Do they match?" has no "no".** The only answers are two save buttons.

Below these four P1 findings stand 18 P2 and 12 P3. Seven of the 34 are functional defects. Of this morning's 21 frictions, 17 are fixed, 4 partly, 0 open.

Asked of the main thread: fix findings 1 to 4 and the three P2 faults (5 to 7) before his eye. The rest can go to the backlog.

## Names used below

| Name | Meaning |
|---|---|
| the bar | The line under the strip that names the next step and holds the amber button. |
| strict, loose, surface | The three matches of the align flow (`reshot`, `loose`, `surface` in the tool). |
| the outline | The polygon drawn round the subject on the before photo. |
| the cold reader | A second subagent that saw twelve screenshots, with no source and no report. The project's instructions were in its context, so it was not fully cold. |
| pick | One choice in a list, counted apart from clicks, as this morning. |
| P1, P2, P3 | impeccable's severities: major, minor, polish. |

## The score

| # | Heuristic | Phase B | Morning | Now | Evidence |
|---|---|---:|---:|---:|---|
| 1 | Visibility of system status | 3 | 2 | 3 | The bar names the step, the seconds and "40 of 453 frames". The rail calls a refused job "no render yet". |
| 2 | Match with the real world | 2 | 2 | 2 | The align flow speaks plainly. The other three still open with script text: "SIFT + MAGSAC on a 1200 px proxy". |
| 3 | User control and freedom | 3 | 3 | 3 | Cancel, undo, a reload in a run and unsaved changes all hold. "Do they match?" takes no "no". |
| 4 | Consistency and standards | 2 | 2 | 2 | The four flows now share one frame. One match has three names, and "save the photos" ignores the frame setting. |
| 5 | Error prevention | 2 | 1 | 2 | Names are filled in and overwriting is refused. An untouched grade form saves a grade. |
| 6 | Recognition over recall | 3 | 2 | 3 | Four picture tiles, jobs by scene, lists for closed sets. Photos are still typed as paths. |
| 7 | Flexibility and efficiency | 3 | 3 | 3 | The keyboard alone goes from the start screen to a saved outline in 69 presses. |
| 8 | Minimalist design | 2 | 2 | 3 | The picture and one bar lead. The loop's plan and the director's plan (233 controls) are still dense. |
| 9 | Recovery from errors | 3 | 2 | 3 | Both refusals end in ways on. "annotation 0" and `<group>_<n>` leak through. |
| 10 | Help and documentation | 3 | 3 | 3 | The keys have a list. The hint of "cancel" reads "SIGTERM to the stage's process group". |
| | **Total** | **26** | **22** | **27** | "20 to 27, Acceptable: significant improvements needed" |

**Where the score is uncertain.** Rows 4, 5 and 8 could each move by one. Row 4 is 3 if the shared frame weighs more than the names. Row 5 is 1 if the grade fault weighs more than the new checks. Row 8 is 2 if the plan screens weigh as much as the picture screens. The fair range is 25 to 28.

- **Cognitive load:** 3 of 8 items fail (chunking, minimal choices, working memory). This morning 5 failed.
- **Technical audit:** 15 of 20, this morning 14. Each part scores 3: accessibility, performance, theming, responsive, integrity.
- **Contrast:** the lowest ratio of any visible text on 11 screens is 4.92:1, tags over a photograph apart (finding 29).
- **Polling:** 18 requests in 30 s of idle; the job list takes 0.11 s for 74 jobs.

## Functional defects

Each was reproduced with real clicks on a clone. The hints of 2 and 5 describe the behaviour ("before.jpg and after_aligned.jpg from an alignment", "the values you reviewed"). The fault there is that the label and the bar say otherwise.

| # | Defect | Steps | Seen |
|---|---|---|---|
| 1 | The director's grade form saves the last round's picks while its boxes are empty. | Open `director_mismatch_3_20261106-003106`; press the amber "save your grade" without touching the form. | Round 2 closes with best `c1-full`, two boxes ticked and the note "the drive's note", all from round 1. The page says "with your words as you typed them". With words typed, the old picks still go along. |
| 2 | "Save the photos" on the export ignores the frame setting. | `match_4`, export, "After keeps its frame", "save the photos". | `match_4_after.jpg` is 1938×2428 (md5 6691c6d4…), After warped onto Before. The export's own `after.png` is 2149×2686. |
| 5 | A fine-tune that waits for a run is dropped at the export. | On the review, type −4 in "Sideways"; open "export"; save the clip. | The bar says "Save the clip." The command carried `--dx=0.015`, the value of the earlier run. |
| 6 | A box to keep that is marked after a completed export is not checked against it. | `wall_2`, completed export, "mark a box" at the lower edge, then "4:5". | The view ends at y 3678 and the box at y 3986, with no chip. The next export, made with the same box in place, shows "cuts a kept box" on both crops. |
| 7 | The completed export's first screen wipes After against After. | `wall_2`, surface fit, "fill in the frame…". | Both halves carry the label After (`41_wall2_finish_1440.png`). |
| 23 | The chip "no inlier on the subject" shows when some points are on it. | An outline that holds 1 of the 481 points. | "1 of 481 points inside the subject", then the chip. |
| 24 | An error stays after its cause is gone. | Save an empty loop grade, then "leave it ungraded". | The red "the grade text is empty" stays over a round that has closed. |

**Cause of defect 1.** The old picks arrive after the first draw and fill the form's state (`web/js/director.js:217-224`). The redraw then puts the empty boxes back over them (`snapForms`, `web/js/panels.js:3-5`). The same code also loses a tick. The three boxes of a clip share one key, so a tick on "one picture" vanished after "review page" and "clips". The state kept it.

## The cold walks

Every walk began on the start screen at 1440×900, with real mouse events. A list was set by script and counts as one pick.

| Walk | Clicks | Picks | Typed | Ends in |
|---|---:|---:|---:|---|
| `match_4` to a saved clip | 6 | 1 | 0 | the clip, md5 63300d17…, the same after the download |
| … and the clip and the photos in Downloads | 8 | 1 | 0 | three files; the photos on the wrong frame (defect 2) |
| `mismatch_3` to its second refusal | 4 | 1 | 0 | a way on in one more click |
| `wall_2` to the measure, with an outline of 6 corners | 20 | 1 | 0 | a completed export and a measure |
| a loop of two stills to a draft | 5 | 0 | 1 | a 40-frame draft; this morning 13 clicks and 8 fields |
| a transition to a draft (run held in the page) | 3 | 1 | 0 | the right request |
| a directed clip to a draft (run held) | 3 | 1 | 0 | the right request |

### Line up a before and an after: `match_4`

- **Works:** 481 points, 0.79 px, 94 of 100, equal to the roster. The bar led all the way.
- **Also driven:** the loose match (580, 1.4 px, 82), a 9:16 clip on Before's frame (md5 7c8c5f5f…, as recorded), and a fine-tune of −1 % whose reset gave the photo back at md5 6691c6d4….
- **Not obvious:** the first field is "a pair from fixtures/". The photos must be typed as paths; no button browses for them.
- **Not parsed:** "last polish 0.946", "its drop at 3 px 0.254", "light apart 0.115", "reshot_wipe_4x5", "where Before is real".
- **Failure as success:** defect 2.

### A refusal: `mismatch_3`

- **Works:** no dead end. "Make a transition…" opens the form with the pair filled in, and the drawing opens from "fit on its surface…". The cold reader called it "an honest refusal the photos confirm".
- **Not obvious:** "try another pair" comes back with the refused pair still chosen.
- **Not parsed:** "fit on its surface…" (whose?), and the open log with "Loaded LightGlue model".
- **Failure as success:** the rail says "no render yet".

### A repainted wall: `wall_2`

- **Works:** an outline drawn by mouse gave 165 joints, 78 of 84 test windows and 1.36 px. The export made its three views in 20.8 s; a second one with the field at 200 ran too, and its bar asks for a second look first.
- **Not obvious:** the first step to the outline. After the strict fit the bar offers "compare them", then only the two saves. The way on is a plain button on the stage before.
- **Not parsed:** "field, px", "the two wall pairs took 200", "4:5 window", "joint measure".
- **Failure as success:** findings 3, 4 and 8. The cold reader answered "a cautious yes" to the wrong fit.

### Make a loop

- **Works:** each amber button was the right one, from the folder to the draft.
- **Not obvious:** whether the starter plan needs a look. It opens beside 12 raw keys.
- **Not parsed:** the whole first paragraph of `registration`; "ref −1", "depth_maps", "lock_window"; "gag", "crf", "gif_long"; "dexp max".
- **Failure as success:** `boxes7` holds a draft whose seam step is 15.478 against a bar of 3. The bar over it says "The draft is ready" and offers "render full".

### Turn one photo into another, and direct a planned clip

- **Works:** both reach the draft request in 3 clicks and a pick.
- **Not obvious:** in the directed clip `resolve` stands before the plan and is "not yet", while the bar offers the draft.
- **Not parsed:** "a sane homography with 30 or more SIFT inliers"; "The plan names a container in B"; "Reveal's verdict".
- **Failure as success:** defect 1.

## New findings, ranked

### P1

| # | Finding | Evidence | Fix |
|---|---|---|---|
| 1 | **The director's grade form saves what it does not show.** | `52_land_d_1440.png` before, `98_director_empty_grade_1440.png` after | Add `dataset.prop` to the key in `snapForms` and `restoreForms`. Set `S.panelStage=null` before the redraw in `dLoadPicks` when the form is untouched. Print "filled in from round 1". Refuse a save while `touched` is false. |
| 2 | **"Save the photos" gives another frame than the one chosen.** | `21_align_photos_done_1440.png`; `web/js/align.js:310` | On the export stage, take After and "Before, lined up" from the open export's files. With no export yet, name the frame: "save the photos on Before's frame". |
| 3 | **A fit on the wrong part of the photo says "They line up".** | `32_wall2_strict_1440.png`; `web/js/align.js:366`; the table below | With no outline, measure the area the points span. Under a floor (I propose 15 % of the photo), the bar says: "All 86 points sit in one strip of the photo." Beside "compare them" stands "draw the outline". The floor extends the chip rule of `STUDIO.md` section 14, so the main thread rules on it. |
| 4 | **The review asks a question and takes only one answer.** | `33_wall2_review_1440.png`; `web/js/align.js:365`; the cold reader: "No button says no" | Add "they do not match". It offers the loose match, the outline and the sliders. Move "save the photos" to the export stage, so the bar keeps three buttons. |

The span of the points, as the share of the photo inside their hull (`critique_shots/drive/spread.py`):

| Fit | Share | Right? |
|---|---:|---|
| `wall_2`, strict | 3.5 % | no |
| `wall_1`, strict (below its bar already) | 7.8 % | no |
| `match_5`, `match_1`, `match_2`, `match_4`, strict | 37.2, 39.8, 64.8, 73.7 % | yes |
| `wall_2`, surface | 22.0 % | yes |

`match_3`, `mismatch_7` and the `fabra` pairs were not measured, so check the 15 % on them first.

### P2

| # | Screen | Finding and evidence | Fix |
|---|---|---|---|
| 5 | export | The waiting fine-tune (defect). `A7_pending_review_1440.png`, `A8_pending_export_1440.png`. | Drop `&&here` for the `render` stage at `align.js:347`, so the row "1 change waits for a run" shows there too. |
| 6 | completed export | The late box (defect). `A9b_keep_box_cut_1440.png`. | Compare the boxes with each view's `rect` in the page; the job view holds both. |
| 7 | completed export | After against After (defect). `align.js:87`. | Draw it in single mode until an export exists. |
| 8 | joint measure | The default strip of 96 px found 14 upright and 0 level joints, and the bar says "The joints of finish_field0 are measured." The cells read "no joint px". With 32 px: 57 and 136. `47_wall2_measured_1440.png`, `48_wall2_measured32_1440.png`. | With an empty column, say "No level joints found." Amber: "measure with a strip of 32 px". Leave out the unit. |
| 9 | loop render | A draft past its bar is offered for a full render without a word. `52_land_b_1440.png`. | Name the measure in the bar; put "edit the plan" first. |
| 10 | review | With no point on the subject, the amber button is "the edges hold", the riskier answer. `37_wall2_check_edges_1440.png`. | `STUDIO.md` section 14 puts the surface fit second, so leave it plain. Turn "the edges hold" amber only after the line was dragged. |
| 11 | export | With "After keeps its frame" chosen, the captions say "Before, the frame it is lined up to" and "After, lined up". `17_align_export_1440.png`; `align.js:213`. The cold reader: "the reverse". | Let captions and pictures follow the setting. |
| 12 | align | One match has three names: "Same scene, re-shot", "strict fit", `reshot_…`; and "Just similar", "loose match", "match them loosely again". `A4_tuned_1440.png`. | One name each, in the settings, the bar, the switch and the clip's row. |
| 13 | first screens of the loop, the transition and the director | A paragraph for a programmer, and no large photo. `61_loop_new_1440.png`, `73_pair_render_1440.png`, `75_director_new_1440.png`. | Move the text into the stage's "?". Show the photos, as `align` does. |
| 14 | loop plan | A first plan opens 12 raw keys, and its bars show `k0` and "rife · sine · 8 f". `64_loop_plan_1440.png`, the cold reader's worst screen. | Fold "the plan" under "more keys". Put each still's thumbnail in its bar. |
| 15 | align, review | Nine numbers stand open, four with no unit and no bar. | Fold "Numbers". Print each number's bar beside it where the tool has one. |
| 16 | every hint | The title is a code key, and 466 of 719 hints name a source: "control.align_pair … from jobs/store.py fixture_photos". `11_align_form_match4_1440.png`, `42_wall2_finish_running_1440.png`. | Title the hint with the control's label. Fold the key and the source away. |
| 17 | Judge, the plans | "Override: built on his word", "the grade text is empty: his words, verbatim", 7 stage sentences and about 20 hints say "he", "his" or "the owner". | Backlog row T155 holds the Python texts; add the hints and the loop's empty-grade error to it. The loop's snapshot test pins its stage sentences. |
| 18 | rail, start screen | The words disagree with the bar: a refused pair is "no render yet"; `lights` is "1 render, no second look yet" while its bar is red. `web/js/rail.js:14`. | Backlog row T149 holds the align words. Add: "refused", "lined up", "2 clips", and a red state first in every flow. |
| 19 | forms | An error names "photo A" for the field "before", or "annotation 0". The field is not marked and gets no focus. `80_missing_photo_1440.png`, `91_corners_outside_1440.png`. | Use the field's label, a failed-colour border, and move the focus there. |
| 20 | Judge | "Leave it ungraded" closes a round in one press, with no way back. `97b_ungraded_1440.png`. | Ask once, or offer "undo" until the next round starts. |
| 21 | second look | The page does not say that you must start a Claude session yourself. `49_wall2_skeptic_1440.png`. | "Nothing runs by itself. In a Claude session, say: answer the studio's requests." |
| 22 | 1280 and 1100 px | The settings start below the window; a small "settings" link leads there. At 1100 px four buttons cut the sentence to "Ask for a second look a…". `95_align_match_4_render_1280.png`, `95_pair_mismatch_3_render_1100.png`. | Under 1200 px let the bar wrap to two lines. Print the chosen frame and shape beside "settings". |

### P3

| # | Finding | Fix |
|---|---|---|
| 23 | The chip of defect 23 (`views/align.py:174`). `STUDIO.md` section 14 fixed its words and its tenth. | keep the rule; print "1 of 481 on the subject" when the count is not 0 |
| 24 | The error of defect 24; a round left ungraded says "starts from your words". | clear the message on success; "No words were saved." |
| 25 | "Try another pair" keeps the refused pair. | empty the form |
| 26 | "Save another" with nothing changed writes a byte-identical clip in 6 s. | disable it until a setting changes |
| 27 | A text file is accepted as a photo until the run; one photo given twice scores 100 of 100. | check the type in the form; warn on equal sha256 |
| 28 | The magenta of the filled-in part also lies on the After half, which is all real. | clip it to the Before side |
| 29 | The "Before" tag reaches 3.44:1 over white. | use the text colour, as "After" does |
| 30 | A "?" is 14×14 px with a 10 px glyph, and two stand side by side. | 24 px target; merge the two |
| 31 | Enter does nothing in the typed corners, and the fold closes after each use. After a drawing by keyboard, "save the outline" is 26 Tabs on. | save on Enter; keep the fold open; move the focus to the bar when a third corner is set |
| 32 | Two tiles are called export, and the rail calls a clip a "render". | "clip" and "whole frame"; one word in the rail |
| 33 | A new loop's plan list shows the library's 56 plans, each made for another sequence. | group them under "other scenes", closed |
| 34 | The transition says "the knobs below"; they are on the right. | "the settings" |

## This morning's 21 frictions

| # | Friction | Now | Screenshot |
|---|---|---|---|
| 1 | Nothing says what is next | fixed | `14_align_strict_1440.png` |
| 2 | Starting a job is out of reach | fixed | `02_home68_1440.png` |
| 3 | The run button hides below its knobs | fixed; y 134 at every size | `95_pair_mismatch_3_render_1280.png` |
| 4 | The loop has no first plan | fixed | `64_loop_plan_1440.png` |
| 5 | A failed result reads as done | partly: `lights` is red now; findings 3, 8 and 9 are new cases of it | `04_lights_open_1440.png` |
| 6 | Closed lists are free text | fixed | `F06_pair_settings_1440.png` |
| 7 | "Draft" is a number | fixed; the number stays under "more settings" | `66_loop_draft_1440.png` |
| 8 | The strip repeats empty names | fixed | `61_loop_new_1440.png` |
| 9 | Boxes are typed | partly: drawn in the align flow, typed in the loop (T148) | `04_lights_open_1440.png` |
| 10 | The grade form shows no clip | fixed | `52_land_d_1440.png` |
| 11 | Two run buttons on relation and verdict | fixed | `A1_pair_mismatch_3_relation_1440.png` |
| 12 | The page says "he" | partly: finding 17 | `97_empty_grade_1440.png` |
| 13 | A hint covers the form it opened | fixed | `10_align_form_1440.png` |
| 14 | The rail is 72 Tab stops | fixed: 6 | `02_home68_1440.png` |
| 15 | No ungraded round for the director, no footer for the loop | fixed | `52_land_d_1440.png`, `F15_loop_page_1440.png` |
| 16 | An unsaved loop plan is dropped | fixed | `F16_plan_kept_1440.png` |
| 17 | "range none stated" | fixed | `F06_pair_settings_1440.png` |
| 18 | A long pair name runs past the rail | fixed: the rail no longer prints the id | `02_home68_1440.png` |
| 19 | "Every full render in name order (1), no flag" | fixed | `F15_loop_page_1440.png` |
| 20 | No screen lists the shortcuts | fixed | `03_keys_1440.png` |
| 21 | Twelve hints with no reader | partly: four have no place yet (T154; from the backlog, not checked key by key) | — |

## The hardening pass

| Case | What the page did | Verdict |
|---|---|---|
| An outline of three points | It saved at three corners; two left the button off. | holds |
| An outline outside the photo | A press outside is ignored without a word. Typed corners: "annotation 0: the point [-500, -500] is outside the photo (1960×2450 px)". The old outline stayed. | holds; wording |
| A fixture name with a slash or a space | The script refused both, and nothing was copied. The bar cuts the reason: "is not <group>_<n>: lowercase letters and digits, one underscore, a numb…". | holds; wording |
| A second export under a taken name | 409: "benchmarks/runs/…/reshot_wipe_4x5 exists: choose another name". Nothing was overwritten; an empty name took `_2`. | holds; the path is noise |
| A photo path that does not exist | "photo A: /Users/nobody/before.jpg is not a file". The fields kept their text; no job was made. | holds; finding 19 |
| A pair's name of 104 characters with spaces | "the pair's name is letters, digits, dash and underscore". The text stayed in the field. | holds |
| A window 1100 px wide | No sideways scroll, the amber button in the window, the bar's sentence cut. | holds; finding 22 |

Four more: a cancel, a reload in the middle of a run, a server that stops ("server unreachable, retrying") and an empty job filter all behaved. While a stage runs, the bar shows the seconds, the frames when the script reports them, and "cancel"; the rail and the tile agree.

## `DESIGN.md` against the page

`DESIGN.md` was amended at 20:18 (commit 6fbf5f6), so this reads the new text. Its values for the strip, the bar, the rail, the panel's y 173 and the one amber button hold at 1100, 1280, 1440 and 2560 px.

| Row | It says | The page |
|---|---|---|
| The next bar | the page speaks to its reader as "you" | finding 17 |
| Inputs, Error | a failed-colour border and a message beneath | the field keeps its border; the message stands beside the button |
| Typography, Heading | 1rem, 600 | the stage's name in the side column is 14 px, on `align`, review, export and render |
| Typography, Label | 12 px is the floor | the "?" is 10 px |
| The One Amber Rule | the action, the selection, the running task | a changed setting's name and "1 changed" are amber text |
| The Units Rule | every number shows its unit | four of the nine align numbers have none; "no joint px" |
| Navigation | a row says where the job stands | finding 18 |

## The detector

`impeccable detect --no-advisory`, engine 0.1.18, on 24 screens at 2560×1440, 1440×900 and 1280×800: 12 of the align flow and its form, and 12 of the start screen, the keys and the other flows. 0 findings on all 72, and 0 on the URL at each size (exit 0). A grey 1,800 px paragraph raised `low-contrast` and `line-length` before and after each group. The log is `critique_shots/drive/scan.log`. None of the findings above is of a kind it reads.

## What to keep

1. The bar. The cold reader named it first: "one plain sentence and one orange button".
2. The wipe with labelled halves, the outline over it and the map of the points.
3. The refusals, with a way on filled in.
4. The keyboard. The focus moves to the bar's sentence after each run. Every one of the 62 Tab stops walked on two screens showed a ring or an amber border.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `web/js/director.js:217-224` | `dLoadPicks`, `dGr` | defect 1, the late picks |
| `web/js/panels.js:3-5` | `snapForms`, `restoreForms` | defect 1, the shared key |
| `web/js/align.js:310` | `alPhotosAct` | defect 2 |
| `web/js/align.js:347`, `:365`, `:366` | the bar's rows | findings 5, 4 and 3 |
| `views/finish.py:89` | the chip for a cut box | finding 6; it reads the run's boxes only |

### Constraints discovered

- `points_a` in `geometry.json` is in pixels of the full before photo, so the span needs no new route.
- The loop's stage sentences are pinned by its snapshot test. Finding 13 moves them; it does not reword them.
- `DESIGN.md` asks for one amber button a screen. The fix of finding 4 keeps it.

### Confidence: 88%

High on the defects, which I reproduced and read in the source. Lower on the score's rows 4, 5 and 8, and on the 15 % of finding 3, which rests on seven fits.

### Gaps

- **Held runs.** The brief allows the align stages and one loop draft. The transition's and the director's drafts were held in the page, so their results were not seen.
- **Not driven:** a full loop render, a review page, a round's start, a verdict from Claude, and two of the three checks of friction 5 (the missing `amp`, another scene's plan), which I read in `next.js:115-119`.
- **The first field export** ran with my box and my outline, so its md5s were not compared with the recorded ones.
- **Defect 1's age.** The same code stands in phase B's version. I did not drive that version, so whether it is new is UNVERIFIED.
- **Spans.** The `wall_1`, `match_1` and `match_2` spans come from the builders' job folders, which I only read.
- **Not fully cold.** I had read both builders' reports before the first click. The cold reader saw 12 pictures and never the live page.
- **Not tested:** Safari, a screen reader, a touch screen, a zoomed page, a HEIC pair, a pair given by path whose first alignment fails (T147), a valid name of 60 characters (T137).
- **The size of the rail.** The 68 jobs are this morning's; today's 29 jobs in the real tree were not in my clone.
- **This report** was not given to a reader without context.
- **Tool notes.** The Playwright server did not connect, so the drive used the DevTools protocol. My first text probe read nothing; I fixed and proved it before the walks. impeccable's in-page overlay was not run, and no snapshot was written to the repo.
- **The tool moved on.** My clones hold `reveal.py` at md5 f91df397…. Another session was editing `reveal.py` and `harness.py` in the tree when I finished; that version was not driven.
- **Left on disk:** two clones under `q1/` in the session's scratchpad. My servers and my Chrome are stopped, their ports are free, and nothing of mine changed in the real tree outside this report and `critique_shots/`.
