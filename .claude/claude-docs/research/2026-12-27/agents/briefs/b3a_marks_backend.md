# Brief B3a: marks, the server side (storage, selection, what the marks set)

You are builder B3a of the Reveal studio. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and follow
it exactly. Then the design note's section 8 and section 2, and these reports in
`.claude/claude-docs/research/2026-12-27/agents/`: `e_select_video.md` parts 1 and 2 IN FULL (the measured selection engines,
the recommendation 1.4, the six traps of part 2; its probe scripts are in `e_select/`), `e_recipes_pairs.md` section G
(where regions enter a pair or a directed clip, the conversion formula, G.3 what a mark with a meaning can set),
`e_recipes_loops.md` section G (the loop's keys, `leg_anchors` rows from marks), `e_seams.md` section 4 (the drawing tool
and the annotations of today, the coordinate spaces, the 2 MB body limit). Your report:
`.claude/claude-docs/research/2026-12-27/agents/e_b3a_marks_backend.md`.

## Why
The owner: "i want to be able to simply highlight relevant parts of the picture A/B (or all frames/ frame 1-2-5 etc)
( dynamic, on preview ,with different colors like magic selection in Photosho + rough raw paintbrush mark mode ( you
will infer targets from it + optional descriptio/frames feedback)) and you will use this info to actually build
transition and direct motion , preset , and other settings for best results, essentially instead of me describing
yoou on mismatches that pic A has people that have to transition in to people on pic B and wall has to become window
pane etc , this can be visually annotated."

## What you build (Python; builder B3b builds the page on your routes after you)
1. `jobs/marks.py`: `<job>/marks/marks.json` and one 8-bit PNG mask per mark at the photo's full size after EXIF.
   A mark: id, `on` (a photo by its index or role, or a frame of a clip: kind, name, frame number), colour (one of a
   fixed palette of eight), label (his words, optional), meaning (one of: becomes, stays in front, must not move, only
   this changes, the subject, do not cut, look here; default becomes), partner (the mark of the same colour on the
   other photo, linked by the server when both exist), bbox, outline (a polygon the page can draw), area share, the
   photo's sha256 and size, `made_by` (engine, seconds, argv), `strokes` as posted, `at`. Marks work in all four flows;
   the align flow's `annotations.json` stays as it is and is not migrated.
2. `scripts/research/select_region.py`, started as a short child of `.venv/bin/python` per stroke (a process per stroke
   costs 0.3 s, measured; a persistent worker is the later upgrade and is not built now). Engines, in the order of
   `e_select_video.md` 1.4: `elements` (the photo has a layer table: the elements under the stroke), `grabcut` (the
   stroke is sure foreground, every other colour's stroke and every "not this" stroke is sure background, on a crop at
   960 px), `exact` (the filled stroke, polygon or box as painted), `flood` (a click with a tolerance). It reads one
   JSON request file and writes the mask PNG through a `.part` file and one JSON answer. A stroke arrives as points
   with a radius, in the photo's full pixels, never as a bitmap (the body limit is 2 MB).
3. Routes (`server/routes_marks.py`), for every flow:
   - `GET /api/jobs/<id>/marks` → `{marks, palette, meanings, photos: [{on, size, crop}]}`. `crop` is the part of that
     photo that the pair's canvas keeps (trap 1 of `e_select_video.md` part 2: the canvas belongs to the pair and is a
     centred cover crop), so the page can dim what a render will not see.
   - `POST /api/jobs/<id>/marks` body `{on, colour, label, meaning, tool, strokes: [{pts, r, not}], mark, engine}` → runs
     the selection, stores, answers the mark. `mark` names an existing mark to refine (a second stroke adds, a "not
     this" stroke cuts).
   - `POST /api/jobs/<id>/marks/<mid>` (label, meaning, colour), `POST /api/jobs/<id>/marks/<mid>/remove`.
   - `GET /api/jobs/<id>/marks/<mid>/mask.png`.
   - `GET /api/jobs/<id>/marks/changes` → `{changes, notes}`: what the present marks would set, as changes in the shape
     of section 2 with `by: "marks"` and `mark`, each with a note in plain words ("the red marks on both photos give 4
     matched points"). Nothing is applied here; the page shows them and he presses "use them", which posts them to
     `work/changes` (builder F1's route).
4. `changes_from_marks(d, job)`, behind that last route, per flow (the tables G.3 of `e_recipes_pairs.md` and G of
   `e_recipes_loops.md`):
   - a pair: an `anchors` row per matched pair of marks, three rows at least per pair (the centroid and the two ends of
     the longer axis), converted to the run's canvas with the cover formula of `e_recipes_pairs.md` G.1 for the
     `max_long` and `canvas` the render will use (an anchor typed for 1920 does not fit a 480 draft: build the string for
     the size of the run that will read it, and say how); "must not move" gives identity rows round the mark;
   - a loop: `leg_anchors` rows for the leg between the two stills that hold a matched pair (`pairs` from the outline's
     left, right, top and contact points when the two marks are the same thing; `soft` rows otherwise; `soft_a`,
     `soft_b` for a mark on one still only), in prep-canvas px, with the fold test that `scripts/research/loop_pin.py`
     runs or a smaller one of your own, measured the same way; "must not move" gives a `lock_window` box of the
     registration; "only this changes" gives a `local` box on the leg;
   - a before and after: "the subject" gives the outline for `--subject` (the mask's contour as a polygon of at most 24
     corners), "do not cut" a `keep` box;
   - a directed clip: nothing here; builder B4 turns marks into a layer table. Leave `layers_from_marks` to B4.
5. `marks_for_request(d, job)`: what the director's request carries (builder B1 calls it): the rows of marks.json
   without the strokes, and one overlay JPEG per marked photo (the photo at 1600 px on the long side at most, each mark's
   outline and a number in its colour, a legend line per mark with label and meaning), written under `<job>/marks/`.
   The overlay is drawn by a script child (cv2 lives in `media/` and in scripts only; see `studio/.importlinter`).

## Rules
- The server never loads a model and never downloads. `select_region.py` imports cv2 and numpy only. (A research probe
  of today started a 2 GB download by constructing kornia's `VisualPrompter()`: do not import kornia here.)
- A photo is found by the job's inputs and its sha256, as `jobs/annotations.py` does; a mark on a photo whose bytes
  changed is refused.
- Full pixels after EXIF are the one stored space; every other space is computed when a change is built, and each
  conversion has a test with a known point.

## You own
`studio/src/reveal_studio/jobs/marks.py`, `server/routes_marks.py`, `scripts/research/select_region.py`, a new
`media/marks.py` if cv2 is needed in the package, and the tests `studio/tests/test_marks.py`, a fake or a real run of the
selection script in the integration layer. Edit-only: `server/routes.py`, `server/handler.py` (serving a mask file, if
the file route does not already), `runner/argv.py` `SCRIPTS`, `config.py`, `studio/.importlinter`, `tests/conftest.py`,
`tests/test_server.py`, `tests/test_registry.py`. Builders F1, F3, F2, S1 and B2a edit the tree now: re-read a shared
file right before each edit.

## Acceptance
- A stroke over the man at the tree of a catalogued photo (use the strokes of `e_select/`, which the research probe
  drew) gives a mask in under 2 s at 960 px, and a "not this" stroke cuts it; the overlap with the probe's own result
  is quoted.
- Two marks of one colour on photo A and photo B of a pair job give anchor rows that land on the same things when drawn
  on the run's canvas (draw them and look: save the picture and name it); a 480 px draft rendered with them through
  the pair flow's own run route holds the string in its record.
- Two marks of one colour on the two angel stills give `leg_anchors` rows that pass the fold test, and a 480 draft
  renders with them (quote the record and `dexp_max` before and after; `e_recipes_loops.md` G did this by hand on the
  talk pair).
- A job made before today answers `GET .../marks` with an empty list and writes nothing.
- `make -C studio qa` and `make -C studio test` green.

Write "Contracts as built" (each route's body and answer, one real example each) into your report within your first 30
minutes: builder B3b draws from it, builder B1 calls `marks_for_request`, builder B4 reads `marks.json` and the masks.
