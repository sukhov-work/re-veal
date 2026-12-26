<!-- provenance: copied verbatim on 2026-12-26 from benchmarks/runs/2026-12-26/studio/agents/briefs/w2c_page_build.md (gitignored); a brief the main thread of the 2026-12-26 session wrote for a subagent; its relative paths (../) read from the original folder -->

# Brief P1: the page's new structure (a builder; you own the page under `studio/src/reveal_studio/web/` and `registry/hints_shell.py`; report `../c_page_build.md`)

Type Implement, tier Deep (a restructure of the shell every flow uses). The owner's words of today: "this is a chance to revamp UX and UI design, make it intuitive and straightforward ( without loosing functions) /impeccable skill to help here". He then chose "Restructure inside the light table": `DESIGN.md`'s look stays; the structure changes.

## Read first, in this order
1. `../c_design.md`: the section "The owner's answers", Part 2 (rulings 30 to 37) and the ownership table.
2. `../c_ux_critique.md` whole: the frictions, then "The proposal" to "How the align flow sits". Structure 2 is the spec; its "Build order" is your order of work; its "Constraints discovered" names the tests that read the page's source.
3. `../c_function_inventory.md` and its `.json`: the contract that nothing is lost.
4. `DESIGN.md` and `PRODUCT.md` at the repo root; `studio/ARCHITECTURE.md`'s section on the page; `.claude/conventions/studio.md` (the page's rules: vanilla JavaScript, no framework, no build step, one state object `S`, a poll never re-renders a form with typed text, every control carries a hint key, a button is inert while its request runs).
5. The impeccable skill, vendored at `.claude/skills/impeccable/`: `SKILL.md`, then `reference/operate.md`, `reference/distill.md`, `reference/onboard.md`, `reference/clarify.md`, `reference/layout.md`, and `reference/craft-floor.md` immediately before your first UI edit. The surface is in Operate mode: precision and restraint, patterns the user already knows.

## What you build
Structure 2 of the critique, steps 1 to 6, under the rulings of Part 2:
1. The next bar, the landing stage, the three page-side checks (a still left not lined up; a plan with an empty required field; another scene's plan).
2. The start screen and the rail's new order and grouping.
3. The starter plan, the two render buttons (draft, full), selects for knobs with `choices`, a slider beside a number for a knob with a range.
4. The grouped strip (compact by default, with the switch back to today's large tiles: ruling 31) and the inspector in three folding parts.
5. The words (ruling 34), the keys list, and the page-side halves of the leftovers (ruling 37; `../c_leftovers.md` sections 2 and 5; `../c_leftovers_build.md`, "Requests to the web builder", when that report exists).
6. Last, and only if 1 to 5 pass the parity crawl: the Judge panel (the skeptic, the page and the grades on one panel).

Leave room for a fourth flow: `FLOW_UI.align` will be registered by another builder in `web/js/align.js`, with its start-screen tile first in the row. Do not create `align.js`, `align.css` or `draw.js`.

## Rules
- The JSON the views return does not change: no Python under `views/`, `jobs/`, `runner/`, `server/` is yours. If a step needs a new field from the server, stop and report it.
- Every control keeps its id and its hint key. A new control gets a hint row in `registry/hints_shell.py` (a new table in the shape of `registry/hints_pair.py`, merged by one line in `registry/hints.py`); every sentence passes the 40-word prose test.
- The acceptance tests under `studio/tests/acceptance/` drive the served page and the API: before you move or rename anything, list the selectors and routes they use (`/usr/bin/grep -n` over those files) and keep each one working. You do not run `make acceptance`; the main thread runs it after you.
- The tests that pin the page's source (`tests/test_server.py`: the script and style lists; `tests/test_registry.py`: `FLOW_UI`, `CHIP_WORDS`, `stateClass`, `stageHint`, the hint count) change only with a dated reason in the test. Another builder edits the same count lines today: re-read before you edit, and set the count your merged table gives.
- No dependency, no build step, no network, no font or icon file fetched. Standard web controls. `DESIGN.md`'s named rules hold (neutral ground, one amber, generated violet, data mono, units, flat by default); list each `DESIGN.md` and `STUDIO.md` row your build amends, for the main thread to write.
- Motion as state feedback only, 150 to 200 ms; `prefers-reduced-motion` honoured; visible focus on every control; the rail's list is one Tab stop with arrow keys.

## How you verify (look at the rendered result; batch the looks)
- Serve the studio on a free port with your own lock path, on clones of the job folders as the critique did (its scripts are under `../c_ux_drive/`; its clones may still exist under the session's scratchpad). Start no render on the real tree.
- After each step: the parity crawl against `../c_function_inventory.json` (ids, chips, read-only keys), 0 hint misses, the keyboard rows, 0 console errors, and screenshots at 2560x1440, 1440x900 and 1280x800 under `../page_shots/`.
- Each step's acceptance line is in the critique's "Build order". Measure them: the amber buttons per screen (at most one, inside the window at 1280x800), the clicks to a first loop draft (5 and 1 typed field), the frame's share of its source height (the prototype's numbers within 2 points), the open job's row on screen with 68 jobs.
- The detector at the three viewports on the URL and on at least 12 chosen screens: `IMPECCABLE_BIN=/Users/yevhens/Projects/ai/impeccable/skill/scripts/bin/darwin-arm64/impeccable DO_NOT_TRACK=1 impeccable detect --no-advisory --viewport 2560x1440 http://127.0.0.1:<port>/`. The bar is 0 findings.
- `make -C studio fix`, then `make -C studio qa` green. Other builders are changing the package's Python while you work, so a red test outside the page's tests may be theirs: classify it (mine, theirs, flaky) before you react, and say so in the report.

## Report
Per step: built or not, the acceptance line's measured value, the screenshots. Then: the parity table (every group of the inventory: kept at, moved to), the hint count before and after, the tests you changed with each reason, the detector's output, the `DESIGN.md` and `STUDIO.md` rows to amend, what you left with its reason, and the gaps. Stop your server and your Chrome when done. Never commit.
