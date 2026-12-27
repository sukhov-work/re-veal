# Brief BC: a speed curve inside one loop leg (a default-off plan key, the schema, the timeline's model)

You are builder BC of the Reveal studio. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and
follow it exactly. Then `.claude/skills/reveal/references/loops.md` (the playbook: the pipeline and the rule that a
research script gains default-off keys only, proved byte-identical), `scripts/research/plans/loops/SCHEMA.md`, and in
`.claude/claude-docs/research/2026-12-27/agents/`: `e_f3_timeline_model.md` ("Contracts as built"; its note on `split`:
the grammar has no key for a part of a leg), `e_f1_changes_chain.md` (the strict check of a plan change),
`e_recipes_loops.md` section D (the knob catalogue: the eases and what each looks like). Your report:
`.claude/claude-docs/research/2026-12-27/agents/e_bc_leg_curve.md`.

## Why
The owner wants to retime inside a clip ("think e.g final cut"). A loop's leg has one `ease` out of seven names and a
count of in-betweens; nothing lets him say "slow here, fast there" inside one leg. Splitting a leg does not do it: the
script renders the whole change in the first half (measured by builder F3).

## What you build
1. **`scripts/research/loop_seq.py`**: a plan key `curve` on a transition step, default absent. A list of points
   `[u, t]` with `u` (the share of the leg's frames, 0 to 1) strictly rising and `t` (how far the change has come, 0 to
   1) never falling; the ends `[0, 0]` and `[1, 1]` are implied when absent. When present it gives each in-between's
   `t` by straight lines between the points and replaces the step's `ease`. It applies wherever the step's frames are
   placed by an ease today: find every such place (plain `rife`, `dissolve` and `morph` legs; a chain with `through`:
   say whether a curve per leg or one over the whole chain fits the code, build the one that does, and refuse the
   other with a plain sentence). A step whose method takes no ease refuses the key. Print the curve in the render's
   record (`frames.json` already holds each frame's `t`).
   - Proof of the default path: a2 renders to c302623f293eacd069218fd7518e0967 and s6 to
     5908af3d5300046579548848679b0cbb with your script (the argvs are in
     `.claude/claude-docs/research/2026-11-05/loopseq_a2.md`; run them under `caffeinate -i`, one at a time). Record the
     script's md5 before and after.
   - Proof of the key: a curve equal to an ease's own points gives that ease's frames (largest difference 0 levels at
     `crf` 0 on a 480 px draft, for `linear` and for `sine`); a curve that holds `t` at 0.5 from `u` 0.4 to 0.6 gives
     frames that do not change there (step under 0.3 grey levels) and frames that change faster outside.
2. **The schema** (`registry/schema.py`): an entry for `curve` (type `json`, with its hint in the hints table). The
   counts and digests pinned in `tests/test_registry.py` move (158 entries, 295 hints): move them and say which. If
   `tests/test_loop_snapshot.py` turns red, STOP on it and tell the main thread what moved it; it is never regenerated
   by a builder.
3. **The strict check** (`jobs/changes.py`, edit-only): a `curve` that breaks the rules above is refused with a
   sentence that names the point.
4. **The timeline's model** (`views/timeline.py`, edit-only): per leg item `curve: {points, change, ease_points}`:
   `points` the plan's curve or null, `change` the change template for the whole list (`/timeline/<i>/curve`), and
   `ease_points` the present ease sampled as points (so the page draws the present speed before he edits; take the
   eases' formulas from `loop_seq.py` by reading, and test each of the seven against the script's own output through
   the main venv in an integration test). Builder BW draws it on the page in this wave: write "Contracts as built"
   within your first 30 minutes.
5. **A line for `scripts/research/plans/loops/SCHEMA.md`**, proposed in your report (do not edit files under
   `scripts/research/plans/`).

## You own
`scripts/research/loop_seq.py` (the key only), `studio/tests/test_curve.py`, an integration test file. Edit-only:
`registry/schema.py`, `registry/hints.py` (one row), `jobs/changes.py`, `views/timeline.py`, `registry/ranges.py`,
`registry/affects.py`, `studio/tests/fakes/` (the fake loop script, if the key must pass through it),
`tests/test_registry.py`, `tests/test_timeline.py`, `tests/test_changes.py`. Builders beside you: B1, B2b (edit-only on
`jobs/changes.py` for the `technique` apply), B3b, BW (the page).

## Acceptance
- The two md5s reproduce; the two proofs of the key hold, with their numbers.
- A plan with a `curve` on a leg of the angel loop renders a 480 draft through the studio's own run route, and the
  timeline's model of that draft shows the points.
- `make -C studio qa` and `make -C studio test` green; Gate 0 (`.venv/bin/python -m py_compile scripts/research/loop_seq.py`).
