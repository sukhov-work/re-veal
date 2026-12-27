# Brief B4: a directed clip for any pair, from painted marks

You are builder B4 of the Reveal studio. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and follow it
exactly. Then the design note's sections 5, 6 and 8, and these reports in `.claude/claude-docs/research/2026-12-27/agents/`:
`e_select_video.md` part 2 IN FULL (a painted mask stands in for a layer element; the files the renderer reads; the six
traps; its working drafts `e_select/painted_table.py`, `make_painted.py`, `followup.py`), `e_recipes_pairs.md` sections
C, D.0, D.3, F and G (the decision procedure for unrelated photos, the one-frame preview, the director plan's keys, the
recipes 5 to 8, what a mark with a meaning can set), `e_seams.md` 1.4 (why a directed clip cannot be made for a new pair
today), `scripts/research/plans/SCHEMA.md` and the planner prompts `scripts/research/plans/PLANNER_PROMPT_*`. When it
exists, builder B3a's report `e_b3a_marks_backend.md` ("Contracts as built": `marks.json` and the mask files).
Your report: `.claude/claude-docs/research/2026-12-27/agents/e_b4_directed_any_pair.md`.

## Why
The owner accepted two transitions between unrelated photos, both by the director's renderer (`mismatch_3`, "through the
window"; `mismatch_4`, "light onto light"). The studio can render a directed clip only for the six catalogued pairs
that a plan under `scripts/research/plans/` names, and only with layer tables made by a model whose weights are gone
from this laptop (backlog T166). He wants to paint "these people become those people, this wall becomes that window"
on any two photos and get that kind of clip.

## What you build
1. **Flags on research scripts, default-off, byte-identical without them** (prove it: the md5 of a draft of
   `mismatch_3_r12` concept c1 before and after, the argv of the studio's acceptance anchor, `STUDIO.md` section 9
   row B: 01b3cf3c769ee45e44a73f1ade36a3b6 for the two-knob argv):
   - `director_render.py`: two photo paths in place of the lookup by pair name under `fixtures/` (trap 6; the lookup
     lives in `layered_probe.py:152`, which the renderer calls: add the flag on the renderer and pass the paths down
     without changing the probe's default path); `--frames "45"` or `"1,20,45"`, which writes those frames as pictures
     and no clip (`e_recipes_pairs.md` D.0: a single frame equals the full clip's frame, measured on four plans);
   - `matte_source.py`: `--layers-dir` (it hard-codes the folder, `e_select_video.md` part 2).
2. **`scripts/research/marks_to_layers.py`**: from a job's `marks/marks.json` and its mask PNGs to the two layer tables
   the renderer reads (`layers.json`, `layers.npz` with one unsigned 16-bit `element` array) on the PAIR's canvas (trap
   1: `transitions.common_canvas`, then the centred cover crop, nearest-neighbour), one id per pixel with the later
   mark winning (trap 2), a `group` per element from the mark's label or meaning (trap 4), written under the job's own
   folder. When a photo already has a table (the 24 catalogued photos), the painted ids are added above its highest
   id. A painted region that must be a container becomes four corners or a circle (trap 3): fit a quad (the convex
   hull simplified to four corners) and a disc (the minimum enclosing circle), report the overlap of each with the
   mask, and take the better; write the fit beside the table so the plan's `container.spec` can name it.
3. **The studio's director flow for two photos by path** (`jobs/store.py`, `runner/argv_director.py`): a director job
   made from two picked photos (not only a catalogued pair's name); the job's own `layers_dir` and `mattes_dir` read by
   the argv builder (`argv_director.py:99-104` passes the server's setting today, trap 5); a plan saved in the job
   (`POST /plans`, author `director` or `owner`) accepted by the resolve and render stages (`argv_director.py:80-95`
   refuses a plan without a frozen stem today); a stage or a step that runs `marks_to_layers.py` before the resolve when
   marks are newer than the tables.
4. **One-frame previews in the studio**: a route that renders named frames of the effective plan at 480 px through
   `--frames` (0.33 to 1.81 s each, measured) and serves the pictures, so a changed setting shows its frame without a
   whole draft. Builder F2's editor calls it when a director setting changes (leave a clear function name in your
   report; F2 or the fix round wires the page).
5. **A first plan from marks, by rule, without the director**: for the meanings and shapes that decide it alone
   (`e_recipes_pairs.md` G.3 and recipes 5 and 6): a mark on B with the meaning "becomes" whose partner on A is the
   whole photo or most of it gives "through the window" (the container from the fitted quad or rect, the recipe's start
   values); two bright discs marked as partners give "light onto light" (both discs measured inside the marks:
   radius, luma cut). Write the plan in the grammar of `SCHEMA.md` with the recipe's start values from
   `registry/recipes.py` (builder B2a) when that module exists, else from `e_recipes_pairs.md` F. Anything else is left
   to the director's `plan` run (builder B1), which gets the tables' element list and the marks. State plainly in the
   plan's provenance that no generated still is used: recipe 5 was accepted WITH one generated still at 0.4 of the
   chain; without it the pane's content changes by the chain's own blend, and his eye has not seen that.

## You own
`scripts/research/marks_to_layers.py`, `scripts/research/director_render.py` and `scripts/research/matte_source.py` (the
flags only), `studio/src/reveal_studio/runner/argv_director.py`, `jobs/store.py`, `registry/director.py`,
`server/routes_director.py`, `views/director.py`, and the tests `studio/tests/test_director_flow.py`,
`test_server_director.py`, a new `test_marks_to_layers.py`. Edit-only: `runner/argv.py` `SCRIPTS`, `config.py`,
`studio/.importlinter`, `tests/conftest.py`, `web/js/director.js` (a few lines where the page must offer the new
job kind or the preview), `tests/test_server.py`. `layered_probe.py` is edited only if the photo-path flag cannot be
passed otherwise, and then default-off with its own md5 proof.

## Acceptance
- Byte-identical defaults: the md5 above reproduces after your flags are in.
- From painted masks only (use the research probe's masks for `mismatch_3`, `e_select/painted/`), a director job made
  from the two photos BY PATH (copy the two fixture photos to a scratch folder first, so nothing reads `fixtures/` by
  name) renders a 480 draft of a "through the window" plan written by your rule; quote the argv, `info.json`'s
  `unplaced` and `matte_fallbacks`, and look at the montage: say what you see, including what looks wrong.
- The same on a pair that has no catalogued table at all (two photos of your choice from `fixtures/` outside
  `mismatch_1` to `mismatch_6`, painted by you with rough rectangles through builder B3a's route when it exists, else
  through its file format written by hand).
- A single frame through `--frames` equals the same frame of the full draft (largest difference 0 levels) on two
  plans.
- `make -C studio qa` and `make -C studio test` green.
