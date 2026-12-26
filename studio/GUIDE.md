# Reveal studio: start and use it

The studio is one local page for four tasks: line up a before and an after, make a loop, turn one photo into another,
direct a planned clip. This page is as of 2026-12-26. `README.md` holds the developer side.

## Start

1. After an update, stop the old server with Ctrl-C in its terminal. It keeps the old code until you start it again.
2. Run `make -C studio install` once. It builds `studio/.venv`.
3. Run `make -C studio run`. The page opens at 127.0.0.1:8380.
4. Stop the server with Ctrl-C. A stage that runs keeps running, and the next start picks it up.

Never run a bare `uv sync` or `uv run` here: your shell points uv at a work mirror. Use the make targets.

## How the page works

- **A new tab** opens your last job on its next step. "new…" in the rail and the name "Reveal studio" open the start
  screen, with the four tasks and every scene you worked on. "forget these" there clears the paths this browser keeps.
- **The strip** shows the job's stages in groups. Press a tile to open its stage. "pictures" makes the tiles large, and
  "graph" draws the job as a graph.
- **The bar under the strip** names the next step and why. Its amber button does it. The buttons beside it run the
  stage you have open.
- **The column on the right** folds: settings, numbers, record. The record holds the log and the command that repeats
  the run from a shell.
- **The rail** shows what runs, what waits for Claude, and your jobs by scene.

Your photos are read where they are and never changed.

## Line up a before and an after

1. Press "Line up a before and an after". Pick a fixture pair, or give the paths of the two photos.
2. Press "line them up". The panel shows the match score, the points, and how much of the picture they span.
3. If the photos share too little, press "try the loose match". If that fails too, the bar offers a transition.
4. Press "compare them", or "check the rest" when the points sit in one part of the picture. Drag the line over the
   edges that should not move. The change mask and the points can lie on top.
5. If something is off, press "they do not match…". It offers the loose match, the surface fit and "fine-tune by hand".
   After you move a slider, run it again from the bar.
6. Press "save the clip" or "save the photos". You choose the shape, the length and whose frame stays; After's is the
   default.

There are three matches: strict for the same scene photographed again, loose for photos that only resemble each other,
and the surface fit for a subject painted over. For that one, draw the subject's outline on the before photo, press "fit
on its surface", then "fill in the frame…". The part Before never showed is made up, and the page marks it.
A HEIC or a RAW photo can be drawn on only after a first alignment. "add to fixtures" copies the pair into the catalogue
folder; a Claude session writes its row.

## Make a loop

1. Press "Make a loop". Give a folder of 2 to 10 developed JPGs and press "start the loop".
2. Press "line them up". A still that no fit held is named in red; compare it before you go on. What must stay put can
   be drawn as a box on still 0, from the settings.
3. Press "make a first plan". It is a start to change: hold lengths, in-betweens, eases and effects are bars and forms.
   Save your changes as a new plan, with your words.
4. Press "render a 480 draft". When it looks right, press "render full".
5. Judge it (below).

## Turn one photo into another

1. Press "Turn one photo into another". Pick a fixture pair, or give photo A (the start) and photo B (the end).
2. Press "read the relation". Class A is one scene, and it morphs. Class B is two scenes, and it pans.
3. Press "render a 480 draft", change the preset or the seconds in the settings, then press "render full".
4. Judge it.

## Direct a planned clip

1. Press "Direct a planned clip". Pick a pair that a written plan names.
2. Press "render a 480 draft". "check the scene" shows the faces, the lines and the layers without a render.
3. On the plan, drag a beat or use the keys below. Every other value sits under "change anything".
4. Press "render full", then judge it.

## Judge a loop, a transition or a directed clip

1. The second look, the review page and your grade share one panel, beside the clip.
2. Press "ask for a second look". Claude looks at the clip at once, on this laptop, and the panel shows what it says and
   does. "cancel" stops it, and "try again" follows a run that failed. The verdict and its note then stand beside the
   clip. The clip's frames go to Anthropic through your Claude account. Each run uses that account, and only a stop after
   30 minutes limits it.
   If the studio finds no `claude` program, it says so and writes a request. Then say "answer the studio's requests" in a
   Claude session.
3. Press "build the page…". "build the page without it" skips the second look, and the page says so.
4. Write your grade and save it. Your words are kept as you type them.
5. The next round's full render waits for that grade. "leave it ungraded" in the form ends the round without one,
   after it asks you once.

## Keys

`?` shows this list on the page.

| Key | Does |
|---|---|
| Space | plays and pauses the clip |
| Left, Right, or `,` `.` | one frame back or on; with Shift, ten |
| `m` | marks the frame as a fault, with your note; on a marked frame, takes the mark off |
| `a` | shows the other side, in A/B |
| Left, Right on the wipe | moves the split by 1 %; with Shift, by 10 % |
| Arrows on the jobs or the strip | move; Enter opens |
| Cmd-Z, Shift-Cmd-Z | undo and redo in a plan |
| Left, Right on a beat | moves it by 0.01 of the clip; with Shift its end, with Alt its start; Page Up and Page Down move it by 0.1 |
| Arrows while you draw | move the crosshair by 1 %; with Shift 10 %, with Alt one pixel; Enter sets a corner, Backspace takes it back, Esc gives up |

Hover a control for its hint: what it does, its default, its range. Press its "?" or hold Option for the key behind it.

## Where the files are

A job lives in `benchmarks/runs/<date>/studio/<job>/`. Every run has a record in `stages/` with its log and its command.

| Task | The results |
|---|---|
| line up | `align/<mode>/` holds the fit, `<pair>/<name>/` each saved clip with its photos, `<pair>/finish_<name>/` a completed export |
| loop | `<name>/<render>/` the full renders, `drafts/` the drafts, `plans/` your plans |
| transition | `<pair>/<render>/`, `drafts/`, `relation/` |
| directed clip | `run/<plan>_<concept>/`, `drafts/`, `resolve/` |

The page of each round is in `rounds/`, your grades in `picks/` or in the round's own file. The studio writes nothing
under `models/` or into the frozen plans, and under `fixtures/` only when you press "copy into fixtures".
