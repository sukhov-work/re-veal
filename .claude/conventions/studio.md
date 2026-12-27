# Studio conventions — the package under `studio/` (seeded 2026-11-05)

The studio is the third surface of this repo: the Python package `reveal-studio` under `studio/`,
with its own uv-managed venv, tests and gates. It serves the page of `STUDIO.md` on 127.0.0.1:8380
and runs the research scripts and the two tools as subprocesses of the MAIN venv
(`<root>/.venv/bin/python`). The single-file rule of `architecture.md` covers `reveal.py` and
`transitions.py`; the package is modular by owner order (2026-11-05, verbatim in DECISIONS
2026-11-05). `STUDIO.md` is the design of record; `studio/ARCHITECTURE.md` is the as-built map.

## Layout (fixed 2026-11-05; "(B)" marks the 21 modules of phase B, "(C)" the 9 of phase C, 2026-12-26; "(E)" the editor's of 2026-12-27, commit a337c86; "(S)" the sequence flow's, commit f6071fc; "(F)" the fix round's of the same evening)
```
studio/pyproject.toml · uv.lock (tracked) · Makefile · .importlinter · README.md · ARCHITECTURE.md · GUIDE.md
studio/src/reveal_studio/
  cli.py config.py errors.py fs.py
  registry/  entries.py (K, H; B) · flows.py (every flow, the lookups; B) · common.py (the shared verdict stage; B)
             loop.py (stages, knobs) · pair.py (B) · director.py (the --set table; B) · align.py (C)
             hints.py (the loop's rows; HINTS merges five tables) · hints_pair.py (B) · hints_director.py (B)
             hints_align.py (C) · hints_shell.py (what every flow shares; C)
             schema.py (plan grammar) · rulings.py
             the knowledge (E): recipes.py · faults.py · fault_rules.py · signals.py · knowledge.py · concepts.py
             the settings (E): ranges.py (sliders) · affects.py (what one acts on) · called.py (names in words) · marks.py
             hints of the editor (E): hints_editor.py · hints_look.py · hints_marks.py · hints_pick.py · hints_start.py
             sequence.py (S) · hints_sequence.py (S)
  jobs/      store.py · records.py · candidates.py · plans.py · rounds.py (B) · grades.py · annotations.py (C)
             changes.py (one change, its check; E) · work.py (work.json; E) · proposals.py (E) · targets.py (E)
             siblings.py (a change of technique; E) · marks.py · marks_changes.py · marks_plan.py · marks_space.py (E)
             sequence.py (S) · takes.py (which clips are takes, which previews; F)
  runner/    argv.py (the dispatcher) · argv_common.py (B) · argv_loop.py (B) · argv_pair.py (B)
             argv_director.py (B) · argv_align.py (C) · process.py (the Runner) · lock.py
             chain.py · choosers.py · first_cut.py · improve.py (several runs from one press; E)
             preview.py (frames of a directed clip; E) · tables.py (its layer tables; E) · joints.py (S) · argv_sequence.py (S)
  views/     base.py (B) · job.py · tiles_loop.py (B) · pair.py (B) · director.py (B) · align.py (C)
             finish.py (the completed exports; C) · look.py (the second look; 2026-12-27) · render.py · models.py
             page.py · fits.py · measures.py (the last two since A2, 2026-11-05)
             timeline.py (E) · proposals.py (E) · marks.py (E) · sequence.py (S) · takes.py (what a take changed; F)
  media/     pictures.py · pair.py (B) · overlays.py (B) · align.py (C) · marks.py (E) · picked.py (E): the only modules
             that import cv2
  server/    app.py · handler.py · route.py (B) · routes.py · routes_pair.py (B) · routes_director.py (B)
             routes_align.py (C) · pick.py (the file dialog; E)
             the editor's lists (E): routes_edit.py · routes_timeline.py · routes_marks.py · routes_preview.py
             routes_proposals.py · routes_start.py · routes_sequence.py (S)
  web/       index.html · css/ · js/ (plain script tags, no build step). `ARCHITECTURE.md`, "The page", has the counts, the
             load order and the keys of `FLOW_UI`
studio/tests/  unit (the ten fakes of tests/fakes/: loop_seq.py, reveal.py, transitions.py, director_render.py,
               director_page.py, wall_pairs.py, claude.py; marks_to_layers.py, join_clips.py, dialog.py since 2026-12-27)
               · integration/ · acceptance/
```

## Rules
- Dependencies: the runtime needs numpy and opencv-python-headless at the pins of
  `requirements.txt` and nothing else. A new runtime dependency is a decision (a DECISIONS line),
  as `AGENTS.md` rules for the tools. Dev tools live in the `dev` dependency group. `uv` never
  touches the main venv; the main venv never installs the package.
- The configuration object: every path and port comes from `reveal_studio.config.Settings`
  (explicit arguments, then the `REVEAL_STUDIO_*` environment, then discovery of a folder that
  holds `reveal.py` and `AGENTS.md`). No module reads a repo path from `__file__` except that
  last-resort discovery.
- Import contracts (`.importlinter`, run by `make audit`): the package never imports `reveal`,
  `transitions`, a research script, torch, transformers or kornia; cv2 only inside `media`;
  the layers are server > views > runner | media > jobs > registry > config | errors | fs. A
  contract change is a design decision recorded as a dated row here.
  - 2026-11-05, phase B's slice: the forbidden names gain `director_render`, `director_page`,
    `director_ui`, `chain_luma`, `layer_merge`, `matte_source`, `layered_probe` and `nest_probe`. The
    cv2 rule and the layers are unchanged. An `import director_render` added to `views/director.py`
    turned the first contract red; its removal turned it green.
  - 2026-12-26, the fix round of phase C: the forbidden names gain `wall_pairs` and `fixture_import`, the align flow's
    two scripts. A test in `test_registry.py` compares that list with every script a stage names.
  - 2026-12-27: the forbidden names gain `second_look`.
  - 2026-12-27, the editor (commit a337c86): the forbidden names gain `select_region`, `marks_to_layers` and `join_clips`.
    The cv2 rule and the layers are unchanged. `runner` and `media` stay siblings, so a run that reads a clip is a stage.
- Subprocesses: every heavy call runs the main venv's python with stdout and stderr in the
  record's `log.txt`; the argv is recorded in `stage.json` and reproduces the stage from the
  shell. Since 2026-12-27 short children run outside a record, each with a time limit: the selection of a stroke (its argv
  in `marks.json`), the single frames of a directed clip (`cache/frames/<key>/run.json`) and the layer tables
  (`tables/<key>.run.json`). `select_region.py fold` and `overlay` keep no argv, nor does `develop`, which makes a JPEG of a HEIC photo once per job
  (since the fix round of that evening). The file dialog is `osascript`, no python.
- State: the job folder is the only state (`STUDIO.md §4`). A stage writes into a `.part` folder
  and renames it on success; a finished render is never overwritten; a `running` record whose
  process is gone is reconciled from its files at start and on read. Since phase B's fix round
  (2026-11-06): an in-place record (its script writes its output where it stands) is done after
  a restart when its file is newer than the record's start, else lost. A record that another
  server finalizes (its done marker, or its terminal file renamed into `out_final` after it
  started) is left to that server. A refused stage's `.part` folder is removed.
  Since 2026-12-26 (commit c404ac1) a record names the server that runs it by pid and start time. Another server
  leaves it alone while that one lives; once it is gone, one server claims it under a lock and finishes it from its
  files. The rule of 2026-11-06 stays for older records. What a finished stage adds to the job (a page's round, a
  copied pair's request) is written before the record reads `done`.
- Stage keys the Runner reads: `keep` (the output is never overwritten, as a render's is), `links` (the run's inputs
  linked into the work folder, for a script that reads where it writes) and `scratch` (what the script leaves behind);
  the last two are taken out when the run ends. Added 2026-12-26 for the wall stages.
- A new script the studio starts goes into five places in one change: `runner/argv.py` `SCRIPTS`, `config.py`,
  `studio/.importlinter`, a fake in `tests/conftest.py` `FAKE_TABLE`, and a row of `cli.py`'s `check`. A missing
  `.importlinter` row failed the GitHub workflow on 2026-12-26 (`research/2026-12-27/e_design.md`, section 10).
- The server opens no connection. One stage's child does, on his press only (his order of 2026-12-27; the sentence is in
  `AGENTS.md`): `look` runs `scripts/research/second_look.py`, whose child is the `claude` program. Its argv is as narrow
  as the trial proved, and a test pins every flag; a wider permission is a decision. No test starts a real run: the
  fake `claude.py` plays the child, and the plain test settings have no program.
- A shared stage may stand in no flow's list (`OFF_STRIP` in `registry/common.py`). Every flow's jobs run it, no strip
  holds a tile for it, and the pinned loop snapshot does not move.
- One stage writes outside the job folder: `import_fixture` copies a pair into `fixtures/` through
  `scripts/research/fixture_import.py`, on his press (his answer of 2026-12-26; the sentence is in `AGENTS.md`).
  `fixtures/MANIFEST.md` is a session's to write. A job copies its pair once; a run cut after the copy says so in its
  reason.
- The Runner names a run by its job's folder and its record: two jobs that start one stage in one second share the
  record id (since the fix round of 2026-12-26).
- A recorded command runs from a shell as it is printed: `jobs/records.py` quotes every argument a shell would read
  otherwise, and puts the links a run needs before it.
- Errors: one exception class, `StudioError(msg, code, extra)`. The handler answers it as
  `{"error": msg}` with its HTTP code. Any other exception is logged with its type and answered
  as a 500 whose body names the type; no stack trace reaches the page.
- The page's structure (since 2026-12-26; `STUDIO.md §3`'s amendment, `DESIGN.md`): a start screen, the strip in
  groups, the next bar, one panel, a folding inspector.
  - One amber button a screen. It stands in the next bar, or in the open form of the start screen. A panel's button is
    a plain one. Since 2026-12-27 the open director's tab takes it from the bar: it stands on the first open proposal's
    "apply and render a draft", else on "direct it", and `look.css` draws the bar's as a plain one meanwhile.
  - A flow adds itself by an entry in `FLOW_UI`. Every stage without a parent stands in exactly one of its `groups`.
    `next` is a pure function of the job view and of what the page holds; it reads no server and stores nothing.
  - What the page computes stays in the page: no key is added to a view for a group, a word or the next step. Since
    2026-12-27 this covers the bar, the groups and the words only; a rule of the editor stands in Python (next section).
  - What the browser keeps is never job state (the review of 2026-12-26): the view, the last job, five used paths per
    flow and the "go on" answers. The last two are cleared by one button on the start screen. Since 2026-12-27 the key
    `studio_screen` holds the view, the folded rail and the switch "live". A new key needs a reason
    beside it and a place in that button when it holds something he typed.
  - A form that shows an earlier round's picks says so and saves nothing until it is touched.
  - A refusal names its field (`field` in the error's body), and the page marks that field.
  - The page says "you" to its reader. A state is a word he can read; the key stays in the hint and in the record.
  - `tests/test_page.py` pins these as text tests, since no test runs JavaScript. A restructure is checked by a crawl
    against a function inventory (`research/2026-12-26/c_function_inventory.md` is the worked example).
- The page: vanilla JavaScript, no framework, no build step; plain `<script src>` tags in a
  fixed order; one global state object `S`. The strip, the rail, the panel, the inspector, the
  viewer and the graph rebuild only when their data changed and restore the keyboard focus by
  data attribute; a restored focus opens no hint. A "?" button and a chip are no Tab stops (the
  fix round of 2026-11-05): a control's own keyboard focus opens its hint, and hover opens it
  after 600 ms. A form that holds typed text is never re-rendered by the poll. Every control, knob, chip, measure and region carries a hint key from
  the hints table. A button is inert while its request runs (since 2026-11-06: `core.js`
  `busy(btn, fn)` shows "working…", ignores a second press and keeps the button's focus).
- Sentences: the registry copies a knob's sentence from the script's `--help` or `SCHEMA.md` and
  never invents a range (null unless the script states one). Every hint and stage sentence passes
  the no-slop checker: `tests/test_prose.py` runs `slop-check.py` over them. Since 2026-11-06 it
  checks every registry sentence at 60 words and holds the hints and the phase B flows' sentences
  to 40 words; the loop's stage and knob sentences keep the 60-word bar, since the loop's snapshot
  test pins them. Since the fix round of 2026-12-27 evening a pair's settings are the exception to the copy.
  `registry/pair.py` says them in plain words, because the page shows them (ruling 5 of that round). The tool's own words
  stand as a table in `tests/integration/test_transitions_help.py`, so a change of the help still turns a test red.
- Names: modules and functions `snake_case`; stage, knob and hint keys as the page shows them;
  record ids `<stamp>_<stage>`; `ui_version` is `reveal-studio <version>`.
- Dependencies: PyPI is the only index (`[[tool.uv.index]]` with `default = true`; the Makefile exports
  `UV_DEFAULT_INDEX`). `uv.lock` is tracked and names `pypi.org` and `files.pythonhosted.org` only;
  `tests/test_lock.py` fails on any other host, because the GitHub runner reaches no private mirror.
- Types: mypy strict. A `# type: ignore[code]` carries a dated reason on the same line.
- Style: ruff with the rule set in `pyproject.toml` (line length 120). A per-file ignore carries
  a dated reason.

## Rules of the editor (since 2026-12-27; commit a337c86; design note `research/2026-12-27/e_design.md`)
- **One change object, one apply path.** Every edit of a value is a change (`jobs/changes.py`), whoever writes it: his hand,
  the director, a recipe or the marks. `POST work/changes` checks it strictly and stores it. A second way to set a value is
  a bug. The strip's own run route still takes knobs as before; it removes the stage's pending changes when it runs.
- **Pending changes live in the job folder** (`work.json`), never in the tab. A run takes them into its record; a reload, a
  second tab and a restart find them again.
- **Logic in Python; the page draws and posts.** The timeline's model, the checks, the recipes, the starter plan, the ranges
  and what a setting acts on stand on the server, because no test runs the page's JavaScript.
- **A preview is not a take.** A run with `preview: true` or `part` in its record takes no pending change, no setting starts
  from it, and the review page never lists it. Since the fix round of that evening (`jobs/takes.py`) it leaves the
  row of takes when a newer one comes, and the five newest of a job stay on disk. "keep this one" makes it a take:
  since that night its record is no preview's any more, so every reader counts it as a draft he asked for.
- **No typed path on the page.** A photo, a clip or a folder is picked through the system's dialog (`server/pick.py`,
  `web/js/pick.js`). A typed field shows only where the server finds no dialog program.
- **A paid run starts on his press only**, under the caps on the button. Commits a337c86 and f6071fc break this in one
  case: a chain that holds a look goes on after a restart, also on another server of the same tree (the Fable review's
  finding F1). The fix round of that evening closed it: such a chain ends `paused` and goes on by a press, and the server
  refuses more than 5 looks a chain or 5 dollars a look. So no server of an older commit runs beside one of this code.
- **A recipe or a rule fires on a measured value or on his mark**, never on a fixture's name. A threshold without graded
  clips behind it is named PROVISIONAL beside its number.
- **The rulings of the fix round** (2026-12-27 evening; the ten stand in `STUDIO.md`, section 13). These bind every later
  change. The bar speaks of the clip on the picture. A setting is shown by its name in `registry/called.py`, with its key in
  the hint. A setting that cannot act is dim and says why. A press that starts Claude carries its price.
- **One order of locks**: the chain's (`<job>/stages`), the start's (`<job>/cache`), a record's (its folder), the working
  state's (`<job>`). A thread that holds a later one never asks for an earlier one.
- **A mark is known by the clip's own frame**, never by its place on the timeline: a waiting change of length moves the place.
- **A press that leaves a changed field waits for that change** (`sqPost` in `web/js/sequence.js`); without it the panel is drawn
  anew under the pointer and the browser reports no click.

How a session works on the package (the same day):
- A builder's report and brief live in the tracked folder `.claude/claude-docs/research/<date>/agents/`: he may delete a run
  folder at any time.
- A server for a drive starts with `REVEAL_STUDIO_DRIVE=1`, so its jobs stay out of his list. An agent stops its own processes
  by pid: a `pkill -f` ended two other agents' test runs that evening.
- No picture of his photos stands in a tracked folder. A report names a picture by its path under `benchmarks/runs/`.
- A copy of the tree for mutations holds real files, no link into the repo, in a scratch folder of the agent's own name.

### The pinned lists an addition moves (read in the tests on 2026-12-27, 19:12; it replaces `e_seams.md` section A.1)
| Added | Test that turns red |
|---|---|
| a script or a style sheet of the page, or their order | `test_server.py::test_the_page_and_its_assets` |
| a shared route (`CORE`), or a new list of routes | `test_server.py::test_every_route_in_the_table_is_hit` |
| a route of one list | the `len(…ROUTES)` in `test_work.py`, `test_timeline.py`, `test_marks.py`, `test_proposals.py`, `test_server_pair.py`, `test_server_director.py`, `test_server_align.py`; the rows of `routes_preview`, `routes_start` and `routes_sequence` are walked without a count |
| a key in a flow's `FLOW_UI` entry | `test_page.py::test_the_comment_above_flow_ui_names_every_key_of_an_entry` |
| a flow or a stage | `test_flows.py` (the flows, the union of names, the shared stages); `test_page.py::test_every_stage_stands_in_one_group_or_rides_its_parent`; `test_look.py` for a stage off the strip |
| a loop stage, hint or schema row, or a ruling | `test_registry.py` `LOOP_REGISTRY_2026_11_05`; `test_rulings.py` holds the first seven rulings to the letter; `test_loop_snapshot.py`, never regenerated |
| a hint table | `test_registry.py::test_the_hint_tables_are_disjoint_and_merged_into_one` |
| a sentence or a button of the next bar, a card or the list of jobs (since the fix round) | `test_page_bar.py` |
| a hint key or a chip text of the page | `test_registry.py`, the two tests on literal keys and chip texts; `test_page.py`, the two on the editor's and the marks' hints, which also fail for a hint without a control |
| a sentence | `test_prose.py`: 40 words and the no-slop checker (60 for the loop's stage and knob sentences) |
| a number setting or a slider's range | `test_ranges.py`: its default inside the range, and a row that says what it acts on |
| a key of the job view or of the registry view | the two exact sets in `test_views.py` |
| a script the Runner starts | `test_registry.py::test_every_script_the_studio_runs_is_one_it_may_not_import` |
| a second amber button | `test_page.py::test_one_amber_button_a_screen` and `test_the_directors_tab_takes_the_amber_button_from_the_bar` |
| a key the browser keeps | `test_page.py::test_what_the_browser_keeps_and_how_it_is_forgotten` |
| a flag of the `claude` child | `test_look.py::test_the_child_is_as_narrow_as_the_trial_proved` |
| a key of the editor or of the marks | `test_page.py`, the two tests on the keys list |
| a byte of `director_render.py` or `transitions.py` | no test: `tests/acceptance/test_b_director_flow.py` SKIPS the drive on another md5, so move its pin and read the run for skips |

## Tests (three layers)
| Layer | Marker | Needs | Command |
|---|---|---|---|
| unit | none | the package venv; the fakes of `tests/fakes/` that `conftest.py` copies into a tmp root (ten since 2026-12-27), and the real `fixture_import.py`, `second_look.py` with its briefs and `select_region.py` | `make test-fast` (CI; the counts and times live in `studio/ARCHITECTURE.md`, "Test layers") |
| integration | `integration` | the main venv, the real scripts for their `--help` (`loop_seq.py`; since phase B `transitions.py`, `director_render.py`, `director_page.py`; since phase C `reveal.py`, `wall_pairs.py`; since 2026-12-27 the program `claude`, `select_region.py`, `join_clips.py` and a loop leg's `curve`), the jobs under `benchmarks/runs/` | `make test` (this laptop) |
| acceptance | `acceptance` | the owner's stills, RIFE, the fixture pairs mismatch_3, match_4, wall_1 and wall_2; six drives in 10 to 15 minutes (2026-12-26) | `make acceptance` (before his eye) |

Every assertion names the mutation that turns it red (`testing.md`). A new route gets a test
that hits it; `test_server.py` enumerates the route table and asserts every route is covered. A
new hint key is checked by the existing prose test with no new code.

## Gates
`make -C studio qa` is Gate 3 of the repo (`AGENTS.md`): lint (ruff check and format check),
typecheck (mypy strict), test-fast, audit (vulture, deptry, pip-audit, lint-imports, radon),
prose (slop-check over `README.md`, `ARCHITECTURE.md` and, since 2026-11-05, `GUIDE.md`). `make test` runs before a commit that
touches the runner or the routes; `make acceptance` runs before the owner's eye on a UI change.
`.github/workflows/studio.yml` runs `make qa` on ubuntu with the unit layer only (no fixtures, no
weights on CI).

## The UI build routine (owner rulings of 2026-10-21 and 2026-11-04; detail in the reveal skill's `references/studio.md`)
A UI change passes four checks before his eye. A Fable subagent reviews the served surface against
the hard constraints without editing. An Opus subagent drives the acceptance checks through the
served page. A critique by impeccable's method runs the detector at 2560×1440, 1440×900 and
1280×800 and expects 0 anti-patterns. The no-slop pass covers every sentence the page shows. A
finding is fixed the same session or recorded in the backlog with its reason.
