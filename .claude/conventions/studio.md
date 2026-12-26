# Studio conventions — the package under `studio/` (seeded 2026-11-05)

The studio is the third surface of this repo: the Python package `reveal-studio` under `studio/`,
with its own uv-managed venv, tests and gates. It serves the page of `STUDIO.md` on 127.0.0.1:8380
and runs the research scripts and the two tools as subprocesses of the MAIN venv
(`<root>/.venv/bin/python`). The single-file rule of `architecture.md` covers `reveal.py` and
`transitions.py`; the package is modular by owner order (2026-11-05, verbatim in DECISIONS
2026-11-05). `STUDIO.md` is the design of record; `studio/ARCHITECTURE.md` is the as-built map.

## Layout (fixed 2026-11-05; "(B)" marks the 21 modules of phase B, "(C)" the 9 of phase C, 2026-12-26)
```
studio/pyproject.toml · uv.lock (tracked) · Makefile · .importlinter · README.md · ARCHITECTURE.md · GUIDE.md
studio/src/reveal_studio/
  cli.py config.py errors.py fs.py
  registry/  entries.py (K, H; B) · flows.py (every flow, the lookups; B) · common.py (the shared verdict stage; B)
             loop.py (stages, knobs) · pair.py (B) · director.py (the --set table; B) · align.py (C)
             hints.py (the loop's rows; HINTS merges five tables) · hints_pair.py (B) · hints_director.py (B)
             hints_align.py (C) · hints_shell.py (what every flow shares; C)
             schema.py (plan grammar) · rulings.py
  jobs/      store.py · records.py · candidates.py · plans.py · rounds.py (B) · grades.py · annotations.py (C)
  runner/    argv.py (the dispatcher) · argv_common.py (B) · argv_loop.py (B) · argv_pair.py (B)
             argv_director.py (B) · argv_align.py (C) · process.py (the Runner) · lock.py
  views/     base.py (B) · job.py · tiles_loop.py (B) · pair.py (B) · director.py (B) · align.py (C)
             finish.py (the completed exports; C) · look.py (the second look; 2026-12-27) · render.py · models.py
             page.py · fits.py · measures.py (the last two since A2, 2026-11-05)
  media/     pictures.py · pair.py (B) · overlays.py (B) · align.py (C): the only modules that import cv2
  server/    app.py · handler.py · route.py (B) · routes.py · routes_pair.py (B) · routes_director.py (B)
             routes_align.py (C)
  web/       index.html · css/ (8 sheets) · js/ (16 scripts; plain script tags, no build step). `ARCHITECTURE.md`,
             "The page", has the load order and the keys of `FLOW_UI`
studio/tests/  unit (the seven fakes of tests/fakes/ under a tmp root: loop_seq.py, reveal.py, transitions.py,
               director_render.py, director_page.py, wall_pairs.py, claude.py) · integration/ · acceptance/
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
- Subprocesses: every heavy call runs the main venv's python with stdout and stderr in the
  record's `log.txt`; the argv is recorded in `stage.json` and reproduces the stage from the
  shell.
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
    a plain one.
  - A flow adds itself by an entry in `FLOW_UI`. Every stage without a parent stands in exactly one of its `groups`.
    `next` is a pure function of the job view and of what the page holds; it reads no server and stores nothing.
  - What the page computes stays in the page: no key is added to a view for a group, a word or the next step.
  - What the browser keeps is never job state (the review of 2026-12-26): the view, the last job, five typed paths per
    flow and the "go on" answers. The last two are cleared by one button on the start screen. A new key needs a reason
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
  test pins them.
- Names: modules and functions `snake_case`; stage, knob and hint keys as the page shows them;
  record ids `<stamp>_<stage>`; `ui_version` is `reveal-studio <version>`.
- Dependencies: PyPI is the only index (`[[tool.uv.index]]` with `default = true`; the Makefile exports
  `UV_DEFAULT_INDEX`). `uv.lock` is tracked and names `pypi.org` and `files.pythonhosted.org` only;
  `tests/test_lock.py` fails on any other host, because the GitHub runner reaches no private mirror.
- Types: mypy strict. A `# type: ignore[code]` carries a dated reason on the same line.
- Style: ruff with the rule set in `pyproject.toml` (line length 120). A per-file ignore carries
  a dated reason.

## Tests (three layers)
| Layer | Marker | Needs | Command |
|---|---|---|---|
| unit | none | the package venv; the fakes of `tests/fakes/` that `conftest.py` copies into a tmp root (seven since 2026-12-27), and the real `fixture_import.py` and `second_look.py` | `make test-fast` (CI; the counts and times live in `studio/ARCHITECTURE.md`, "Test layers") |
| integration | `integration` | the main venv, the real scripts for their `--help` (`loop_seq.py`; since phase B `transitions.py`, `director_render.py`, `director_page.py`; since phase C `reveal.py`, `wall_pairs.py`; since 2026-12-27 the program `claude`), the jobs under `benchmarks/runs/` | `make test` (this laptop) |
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
