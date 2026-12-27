---
reader: the main thread, then the records round and the next session; none saw this work
shape: report
date: 2026-12-27
---
# FX-C: the second drive's faults and the leftovers of phase C

**The six faults that the second drive found (its A1 to A6) are fixed. Of the six backlog rows three are closed, two are narrowed, and
one held nothing open. All of it stands in the tree on commit 7deae1e and is not committed.** The gates are in "Tests and their mutations".

- "download the clip" gave the file of the clip on the picture in 20 of 20 presses, in all five flows and both views.
- A preview that he keeps is a take: a full render of it uses its own settings, and a second look at it is accepted.
- The small pictures answered 500 because several requests wrote one file at once. Of 480 requests the old code failed 195, the new one 0.
- A rerun from the graph no longer drops a fine-tune value in silence, and the bar's sentence is read without a hover.

| Asked of the main thread | Why |
|---|---|
| Say whether the reasons of the ruled-out values may be reworded | 13 of the 15 in `registry/rulings.py` say "he" or "his", and the page prints them in a chip. `tests/test_rulings.py` holds the first seven to the letter. That is what is left of the backlog row T155 |
| Tell him that a tab or an extension of his Chrome may have crashed at 00:05 | I stopped one of its helpers by mistake; see "A mistake of mine" |
| Restart his studio once this is committed | the server's part of the first three points is Python |
| Read the acceptance run of the loop (`tests/acceptance/test_a1_loop_flow.py:330`) | its pinned sentence moved by hand, and neither of my gates runs it |

**How it is turned off:** by reverting the commit. No flag guards it. The record of a kept preview loses its key `preview` and gains
`kept_preview`; older code reads such a record as a draft.

Paths are under `studio/`; a script without a folder is in `src/reveal_studio/web/js/`. My jobs stand in
`benchmarks/runs/2026-12-27/studio/`, my pictures in its `agents/pictures/fx_c/` (not tracked).

## Words used here

| Word | Meaning |
|---|---|
| the bar | the line over the picture that names the next step and holds the amber button |
| fine-tune value | a hand correction on the review of a before and after: "Sideways", "Rotate" and five more |
| the graph | the view of a job that draws its steps as boxes; each box has "rerun from here" |
| strip view | the view with one tile per step |
| take, preview | a take is a clip of the job as the row under the picture shows it; a preview is the small draft that a changed setting renders by itself |
| completed export | Before warped onto the whole frame of After, its missing part filled in |

## The faults of the second drive (`e_redrive_fix.md`, its A1 to A6)

| # | What he met | What changed | Shown by |
|---|---|---|---|
| A1 | in a before and after "download the clip" gave the newest clip, not the one on the picture | `align.js` `alOtherRow`: the bar names the clip on the picture, gives its file and offers "go on from this clip". The strip view's bar follows the picture in every flow too (`next.js` `onPicture`, `otherBase`; `viewer.js` `loadRender`); before, it spoke of the newest clip there | 20 of 20 presses gave the clip on the picture: every full clip of new jobs of all five flows, in the editor and in the strip view, by md5; `test_the_bar_speaks_of_the_clip_on_the_picture_in_a_before_and_after_too` |
| A2 | after "keep this one" on a preview the bar named one clip and rendered another | a kept preview becomes the draft he would have asked for (`jobs/work.py` `made_take`): the next render starts from it, and the changes it holds wait no more. The server says from which clip the settings start (`work.from`), and the page no longer guesses. A preview that he did not keep is called "a preview" | drive on `pair_fxc_a2_20261227-232854`: length 1.4 kept, "render full" made `morph_1p4s` at 1.4 s; `test_a_kept_preview_is_what_the_next_render_starts_from` |
| A3 | a second look at a kept preview was refused with 404 | the same change: its record is no preview's any more, for the request, the rules and a sequence | the request answered 201 there; the same test |
| A4 | the small pictures of 9 new clips answered 500 | the cause is below | 90 requests on my server, 18 at once for each of 5 new clips, gave 90 pictures; `tests/test_pictures.py`, three tests |
| A5 | a draft that was rendered full still offered "render full" | the server names a draft's full render by its settings (`views/takes.py` `full`), not by its name | "This draft is rendered full already.", the same drive; `test_a_draft_names_the_full_render_of_its_settings` |
| A6 | the end of a directed clip offered `luma_reveal` | six values have words (`registry/called.py` `CHOICES`), in the list, in the row of changes and on a card; the script's name is the option's tooltip | `test_a_value_with_a_scripts_name_is_said_in_words` |

**The cause of A4.** The row of takes, the tile and the list of jobs ask for one clip's picture at the same time. Each request wrote the first
frame as a PNG under one name, then the picture under another, both in their place. One request read the PNG while the next one wrote
it: libpng failed, and the answer was 500. I asked for one clip's picture from 12 threads at once, 40 times. With the code of 7deae1e 195 of
480 requests failed, with the libpng messages of the second drive's log; with the new code none. The clips were finished ones; no part, no
cleared preview and no running render was behind it. A picture is now made by one request at a
time, written beside its place and renamed, and no PNG is written. A decode that is under way is not read. What cannot be shown answers
404 with a reason, a HEIC original among them. The answer reads a file's size after it opened the file, so a replaced file cannot leave a
request open.

Three limits:
- A preview that was kept before this change keeps its old record, so A2 and A3 stay true for it. "go on from this clip" helps with A2.
- On a draft that is rendered full already, "download the clip" gives the full render, and the bar names that file.
- In a sequence such a draft still offers "render full" while the full clip holds a transition at draft size.

## Items

| Row | State | What changed |
|---|---|---|
| T177, a fine-tune value lost by a rerun from the graph | closed | `graph.js` `gConfirmHTML`, `graphRerun`; `align.js` `alGraphWaits`, `AL_RUN` |
| T178, the bar cuts a long sentence | closed | `next.js` `fitNext`; `web/css/shell.css`; `web/index.html`; the hint `control.next_more` |
| T155, sentences that say "he" | narrowed | `registry/loop.py` (`plan`, `skeptic`), `views/page.py` `_override` |
| T154, four hints without a place | closed | `registry/hints.py`; `timeline.js` `tlRows` |
| T219, the package's description | narrowed | `pyproject.toml`. The acceptance drive of the editor and of the sequence is still missing |
| T158, what was left unchecked | closed before | the evening's note names one gap, the description, which is T219's |

### T177
**Where the value was.** It waits on the server: `work.json` held `align.dx`, from nothing to 0.03. An export reads the last finished
fit (`runner/argv_align.py` `argv_render`), so the rerun left the value out by design, and the question did not say so.

**Before**, on `align_fxc_before_20261227-223753`: 3 typed in "Sideways", then "rerun from here" and "yes, rerun". The clip
`strict_wipe_4x5_2` was saved without `--dx`.

**Now**, on `align_fxc_after_20261227-224823`, the question reads: "1 fine-tune change waits for a run, and a clip repeats the last
run. Rerun export all the same? A new clip under the next free name."

| He presses | What happened |
|---|---|
| no | nothing ran |
| line them up again with 1 change | the fit ran with `--dx=0.03`, nothing waits any more, and the next clip carries `--dx=0.03` |
| rerun without it | the clip was saved without it, and the value goes on waiting |
| "undo" in the bar, then the "yes" of the old question | nothing ran; the question was asked again without the value |

After a reload the question names the value too. I chose to ask and not to use the value, because using it would save a clip from
a fit that nobody has looked at.

**Four faults beside it, each driven before and after, and fixed:**
- The graph saved the match of the last clip. With the loose match in the settings it saved a strict clip.
- The graph's rerun of a completed export was refused: "finish_field0 exists: choose another name". It takes the next free name now.
- "try again" after an export that was cut short saved without the waiting value. The bar offers to line the photos up first now. Before,
  I read this button in the page and could not press it, since that same clip existed already.
- "undo" in the bar cleared the value in the tab alone. The server kept it (seen in the drive), so a reload would have brought it back.

### T178
Two lines of text fill the bar's 48 px, so a third line does not fit. Where the reason is wider than its line, the sentence and the
reason now run on over both lines. Where those are too short, the clip's name gives its place to a "…". Where that is not enough,
"… more" ends the second line. Both open the whole under the bar, as a layer over the page.

| The sentence about a box the view cuts (`align_fxc_wall_20261227-224256`, `finish_field0`, view 4:5) | Before | Now |
|---|---|---|
| editor, 1440×900 | cut by 165 px | whole, the view's name behind "…" |
| editor, 1280×800 | cut by 305 px | "… more" shows the rest |
| strip view, 1440×900, with the longer name `finish_field0_2` | cut by 161 px | "… more" shows the rest |
| strip view, 1280×800, the same | cut by 1 px | whole |

"Play it. When it is right, render the full size." was cut too, by 13 to 16 px, and is whole now.

The picture's box and the bar's box are the same to 0.1 px before and after: four jobs in the editor and in the strip view at 1280×800,
1440×900 and 2560×1440, 24 of 24. The last form of the button came after that. With it I measured the wall job and a transition at the two smaller
sizes, and the wall's four boxes are still the ones from before. With the layer open the picture stays as well, in 5 of 5 states. The
layer closes by Escape, by a second press and by a press beside it, and the keyboard's focus stays on the button.

### T155
Old and new, with the digest each one moved in `tests/test_loop_snapshot.py`, by hand:

| Sentence | Old | New | Digest, at its lines |
|---|---|---|---|
| stage `plan` | "(what it came from, which keys changed, his words)" | "(what it came from, which keys changed, your words)" | `b70c3606e13d3ab8` → `2524c2fbd8cb066b`, lines 645, 925, 1251 |
| stage `skeptic` | "an Opus 5.5 subagent crops every candidate"; "unless he overrides" | "a subagent crops every candidate"; "unless you override" | `82fde4229a120ddc` → `67bfdeff48890988`, lines 648, 928, 1254 |
| the override line | "Override: built on his word with" | "Override: built on your word with" | the text itself, lines 959 and 1285, and in six other test files |

- I computed the ten stage digests from both versions: these two differ, and the other eight are the same. The test was red before
  I moved them.
- In `tests/test_registry.py` the digest `stages` went from `83a0443a68dd99e7` to `90a0a3a5f0e92731`.
- The sentence of `skeptic` shows only where no `claude` program can start, so it still speaks of a session. It names no model now.
- On `pair_fxc_pair_20261227-224347` I built a page without a second look: the round and the built page say "your word". Older rounds
  keep their text, and the strip view shows both in other words, as before.

### T154
| Row | Now |
|---|---|
| `plan.timeline` | the hint of the row "clips" on a loop's timeline: the last part ends on the first still, so the loop starts over without a jump |
| `plan.effects` | the hint of the row "effects" there: each effect leaves the first frame as it is |
| `plan.provenance` | gone. The hint of "save as a new plan" says what the block holds, and the page has no field for it |
| `prep.edge` | gone. The chip "edge" had its own hint, which now also says to move the window or make it larger |

I read both hints with the mouse on `loop_fxc_loop_20261227-224406`. The loop's table went from 298 to 296 rows, the pinned count from 296
to 294, and its digest from `5801be4abfa155cf` to `ec89e4ca81edc847`.

### T219 and T158
The description now ends "the director plan, a sequence of photos and clips". `uv.lock` did not change. For T158 I read the Makefile's
help line against `tests/acceptance/` (six drives) and `.importlinter` against its test: both are right.

## Tests and their mutations

| Gate | When | Result |
|---|---|---|
| `make qa` | 23:43 to 23:53 | green, 1,743 unit tests in 563 s (1,728 before) |
| `make test` | 23:53 to 00:04 | green, 1,817 passed and 1 skipped in 676 s (1,802 before). The skipped one is `test_fits.py:113`, as before |

Both ran on one state of the package: the md5 over its sources, tests and documents was the same before the first and after the second.
I did not run `make acceptance`.

Fifteen new tests: six in `tests/test_page_bar.py`, three in `tests/test_takes.py`, three in the new `tests/test_pictures.py`, and one each in
`tests/test_registry.py`, `tests/test_flows.py` and `tests/test_proposals.py`. I applied 46 mutations to a copy, one at a time, and all 46 turned
their test red. Three passed at first: the test for hints without a place, the one for an older kept preview, and the one for a
decode under way. I sharpened those three.

Pins that moved beside the ones of the backlog rows: the working state gained `from` (`tests/test_work.py`), and three assertions of
`tests/test_page.py` and `tests/test_page_bar.py` name the new functions of the bar.

The detector (`impeccable detect`) read the final page at 1280×800, 1440×900 and 2560×1440: the cut sentence, the open layer, a transition in
the strip view, and an older clip of a before and after. It found nothing. The graph's question was read before the last change of the
bar, with nothing found, and a gradient title that I planted was found. One finding stands and is older than this work: the outline round
the bar's sentence while it holds the keyboard's focus, seen again by putting the focus there.

## Not done
- **A completed export and a waiting value.** From the strip view it still starts without a word about a fine-tune value that waits. It
  reads the automatic fit alone and the tool takes no value set by hand, so nothing is lost: the value goes on waiting. The graph says it.
- **The steps of a running first cut** are still cut to a line each at 1280 px. T178 speaks of the sentence.
- **Script names without an underscore** stay in some lists of choices, such as `telea`, `pullpush` and `antidiag`. The second drive named one list.
- **A second look at a kept preview** was asked for by a request, which writes the file. No `claude` program was started.
- The texts of `registry/faults.py` with "he" go to Claude's request and not to the page, so I left them.
- No reader without the session's context read this report.

## A mistake of mine
At 00:05 on 2026-12-28 I stopped process 15635, a helper of the owner's own Chrome (its parent is 15593, started at 21:25). I looked for leftovers of
mine by the text "8493", "9493" or "fx_c" in the command line, one of its arguments matched, and I ended it before I read its parent. His
browser runs on. One tab or one extension of it may have crashed, and I cannot tell which: a tab would say so and come back on a
reload. The rule for the next one: read the parent and the start time before a stop.

## Processes and jobs
All stopped by pid at 23:44. Server on port 8493, one after another: 76026, 88606, 90949, 91345, 94865, 6582, 11321. Chrome on port 9493: 76048.
Two of the servers I killed while an export ran, to cut it short.

Seventeen jobs, all put away from his list. For the backlog rows: `align_fxc_before_20261227-223753`, `align_fxc_after_20261227-224823`,
`align_fxc_wall_20261227-224256`, `pair_fxc_pair_20261227-224347`, `loop_fxc_loop_20261227-224406`. For the second drive's faults:
`align_fxc_a1_20261227-232501`, `…-232614`; `pair_fxc_a2_20261227-232717`, `…-232748`, `…-232854`; `pair_fxc_a4_20261227-233037`;
`pair_fxc5_pair_20261227-233117`, `align_fxc5_align_20261227-233203`, `loop_fxc5_loop_20261227-233238`, `director_mismatch_5_20261227-233353`,
`sequence_fxc5_seq_20261227-233536` with its transition `pair_fxc5_seq_i1_i2_20261227-233539`. The two loops read his angel stills and wrote
nothing beside them. I changed no job of another agent.
