# Brief FX-S: the fix round on the server (Python under `studio/src/reveal_studio/` but the hints tables, and the scripts)

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/fx_common.md` and follow it. Your report:
`e_fx_s_server.md`. Write its section "Contracts as built" for the eight rows of the common part's table within your
first 30 minutes: the two page fixers build on it.

## Yours, in this order
1. **The Fable review, F1 (major)** and ruling 1: read its failure scenarios and rebuild both as tests first (a second
   Runner on the same folder; a restart): no look starts without a press, a chain of another live server is never
   advanced, `paused` with what is left, `resume`. Then ruling 2 (F5): the ceilings. Check the same for the sequence
   flow's parent chain that waits for a joint's job (`runner/joints.py`, `e_b5c_sequence_verify.md`).
2. **F2**: a run's start holds a lock, so six presses at once start one process and five get a plain 409; a chain's
   render step and a hand press cannot both write one `.part` folder. **F3, F4**: a value that makes a draft fail is
   refused before the run (hard lower bounds for the numbers the registry states no range for: at least `fps`,
   `gif_long`, `seconds`, `n`, `hold`; read which keys a zero or a negative breaks in each script), and a draft that
   failed leaves the offending change pending and named, not gone. **N1 to N5** as the review states them (N3 with
   ruling 9: the five newest previews of a job stay on disk; a kept clip is never removed; a real draft is never a
   preview).
3. **The critique's server parts**: P1 finding 4 and ruling 7 (`registry/recipes.py:274` and `:284-297`: no clause
   without a measure; the recipe's `asks`; the second job is opened only when a plan exists, which also closes
   `_followups.md` row 17's empty director job); P1 finding 6 and ruling 6 (conditions in `registry/affects.py`, `acts`
   per setting, `same` on a preview); P2 finding 13 (`jobs/proposals.py:208` signs a director's card as `recipe`); P2
   finding 16 (a HEIC or RAW photo takes marks on the JPEG the studio already makes for showing it, with the points
   brought back to the photo's full pixels; say what the selection then runs on); P2 finding 20 (`fs.py:58`, one fixed
   temp name: a unique name per write, with a test that two writers at once both land whole); P2 findings 10 and 11
   and rulings 8 and 9 (the rows `hidden`, `drive`, `thumb`, `kept` of a job; `what`, `thumb`, `kept`, `preview`,
   `no_still` of a take; `REVEAL_STUDIO_DRIVE`); P2 finding 12's server part (the `camera` item); P2 finding 15's
   server part (`too_much`).
4. **The drive's server parts** (`e_acceptance.md`): read every FAIL row; D1 and D2 (a mark's frame when a length
   change is pending or a preview is on screen: which side is wrong, the model or the page; fix yours and tell FX-B
   the rest by a message), and any other that names a route, a record or a view.
5. **Follow-ups**: `_followups.md` rows 9 (drive jobs out of his list: ruling 8), 11 (say in `no_fit` what was measured
   on a pair that no recipe fits), 12 and 19 (previews: where the 2.2 s go is known; no child kept alive in this
   round).

## You own
Everything under `studio/src/reveal_studio/jobs/`, `runner/`, `server/`, `views/`, `media/`, `fs.py`, `config.py`,
`cli.py`, and in `registry/` every module but the hints tables (`hints*.py`, `called.py` are FX-A's), plus
`scripts/research/select_region.py` and the tests of those modules. Edit-only: `tests/test_page.py`,
`tests/test_views.py`, `tests/test_server.py`, `tests/test_registry.py` (pinned sets), `studio/.importlinter`.
Not yours: `web/` (the page), the hints tables, `scripts/research/loop_seq.py`, `director_render.py`, `second_look.py`
(no script change in this round but `select_region.py`).

## Acceptance
- The review's two F1 scenarios, rebuilt as tests, are red on a337c86's code and green on yours.
- Each of F2 to F5 and N1 to N5 has its test.
- `GET /api/jobs` on a root with a drive's job leaves it out; `?all=1` holds it; a job put away comes back.
- A job made before today still opens; a2's default path is untouched (no change in `loop_seq.py`).
- `make -C studio qa` and `make -C studio test` green.
