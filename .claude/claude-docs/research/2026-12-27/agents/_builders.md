# Rules for every builder of 2026-12-27 (the studio's editor session)

Repo: /Users/yevhens/Projects/personal/reveal-1.5.0. Read, in this order: `AGENTS.md`, `.claude/skills/reveal/SKILL.md`
(the work skill; your type is Implement, tier Deep), `.claude/conventions/studio.md`,
`.claude/skills/reveal/references/studio.md`, then the design note `.claude/claude-docs/research/2026-12-27/e_design.md`
(sections 1 to 3, your own section, section 10 the ownership table, section 11 the acceptance). The research behind it
is in `.claude/claude-docs/research/2026-12-27/agents/`: `e_seams.md` (the studio as built, every seam with file:line, the
pinned test lists in its section A.1, the rules in its section E), `e_recipes_pairs.md`, `e_recipes_loops.md`,
`e_select_video.md`. The owner's order of the day is quoted in `_shared_context.md` there.

## The tree is shared
- Other builders edit this tree at the same time. Edit ONLY the files your brief says you own. A file marked edit-only
  takes small edits at the named places, never a rewrite and never a reformat.
- Never run `git stash`, `git checkout`, `git reset`, `git commit`, `git clean`, `git restore`. The main thread commits.
- A red test in a file you do not own: name it in your report with the time, do not fix it. Ask the main thread by a
  message when you need a change in a file outside your list, and go on with the rest meanwhile.
- A compound shell command that holds `rm -rf` is refused: write into a new folder name.
- `models/`, `fixtures/` (but `MANIFEST.md`), `scripts/research/plans/`, `reveal.py`, `transitions.py`, `harness.py`,
  `transitions_harness.py` are not touched. `tests/test_loop_snapshot.py` is never regenerated.

## Servers and processes
- The owner's own studio server runs on port 8380 (pids 98416 and 98448 at 14:00). Never touch it or its lock.
- A server for your drive: `studio/.venv/bin/reveal-studio serve --port <free, 8400-8499> --lock <a path in your probe
  folder> --no-browser`. A headless Chrome for clicks: its own `--remote-debugging-port` (never 9222) and its own
  `--user-data-dir`. Stop both by pid when done and name the pids in your report. Never run
  `scripts/session_sweep.sh --stop`.
- Run every chain longer than a minute under `caffeinate -i`.
- The session's scratch folder `/private/tmp/claude-501/s/737861590267/scratchpad/` is shared by every builder. Use a
  subfolder with your own name (`scratchpad/<your name>/`), never a generic one such as `mut`. A copy of the tree for
  mutations holds real copies only, NO link into the repo: on 2026-12-27 a mutation written through a linked `scripts/`
  landed in the real file for a second, and one builder's copy was overwritten by another's.
- Name every file in a formatter's or a linter's fix command (`ruff format <file>`); never run one over the package.
- The owner may delete a run folder under `benchmarks/runs/` at any time (he did at 15:20 on 2026-12-27, with every
  report in it). Reports, briefs and anything the next builder reads live in the tracked folder
  `.claude/claude-docs/research/2026-12-27/agents/`. Probe scripts, logs and jobs of a drive may live under
  `benchmarks/runs/2026-12-27/studio/agents/<your name>/`; a result that matters is quoted in the report.
- New jobs of a drive go under `benchmarks/runs/2026-12-27/studio/` (the server's default) and are named in the report.

## How to build
- Fix the baseline first: the main thread ran the gates at 14:10 to 14:50 on commit 89ac2fc, all green
  (`make -C studio qa` with 783 unit tests, `make -C studio test` 822 passed, `make -C studio acceptance` 6 passed).
- Tests alongside the change, in `studio/tests/`. For every assertion you add, name the mutation that turns it red; apply
  one mutation per test file to a copy and say that it turned red.
- No test runs the page's JavaScript. Put logic in Python. For page work: text tests in `tests/test_page.py` for what a
  later edit could drop, and a drive with real clicks through your headless Chrome; quote what you observed.
- Every sentence the page shows is a hint or a stage text in the registry tables and passes the prose test (at most
  40 words, plain statements, "you" for the reader, no coined names). One amber button per screen (`test_page.py:37`).
- Visual world: `DESIGN.md` (the dark light table, amber for the one next action, the tokens of its front matter). No new
  colour, font or shadow without a line in your report that says why.
- A script the studio starts is a subprocess of `.venv/bin/python` with its argv in the record. A new one goes into
  `runner/argv.py` `SCRIPTS`, `config.py`, `studio/.importlinter` and `tests/conftest.py` in the same change.
- Gates before you report: `make -C studio qa` and `make -C studio test`. If a red comes from another builder's
  half-saved file, rerun once after 5 minutes, then name it. Do not run `make -C studio acceptance` (the main thread
  runs it alone at the end of a wave).

## Your report
Write `.claude/claude-docs/research/2026-12-27/agents/<your report name>.md` FIRST with its headings, then fill it as you go: a
stopped builder's file must still say what is done and what is not. Shape: the result in the first sentence; what was
built (files, routes, shapes that differ from the design note and why); the tests with their mutations; what you drove
and observed; what is NOT done; anything in the design note you could not resolve from the text alone (terms, shapes);
the pids you started and stopped. Plain sentences, numbers, `file:line`. Final message to the main thread: at most 300
words, the result first, then what is not done and what the next builder must know.
