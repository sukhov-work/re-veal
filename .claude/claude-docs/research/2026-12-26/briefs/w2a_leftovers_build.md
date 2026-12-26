<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w2a_leftovers_build.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief W2-A: phase B's leftovers in the package (a builder; report `../c_leftovers_build.md`)

Type Fix, tier Standard for each row; the runner's rule change at the end is Deep. The audit is `../c_leftovers.md` (read it whole first: it holds, per row, the evidence, the fix, the test and the mutation that turns it red). You implement its fix-now set for the classes `package` and `script`, in the order below. A fix is minimal: no refactor rides along. Each new test names its red-making mutation in its docstring, and for at least one test per group you apply the mutation and see it fail.

## What you fix, in this order
1. T134 with N1 (`runner/process.py` `finalize`, `_wait`, `start_stage`; `views/pair.py` `build_pair_page`): a page record never reads `done` before its round exists; a failed stage is never recorded as `lost` by a poll in the window. Run the unit layer three times after it, since the defect was a race.
2. The small package rows: T84 (job id collision), T85 (cancel note; a free `_prev_` name), T86 (`--runs-date` validated). Also T87 (the loop's `inputs[].link` relative; leave `alertMsg` to the web builder), T89 (one line per dropped socket), T92 (the wall time of the newest done render). Also T116 (`save_plan` takes `author`), T118 (the generated share on a director candidate; the server side only), N3 (the loop's skeptic tile uses `skeptic_state`).
3. The registry rows as one unit, because they repin the same digests in `tests/test_registry.py`: T93 with T115, and T133. T93 with T115: the four hint defaults, the ease hint's sentence; leave the dead editor handlers in `panels.js` to the web builder. T133: the `json` type and the three `rife` entries with their hints; the frozen-plan test that does not walk into a `json` key. Also in T133: `snowman_c3.json` and `snowman_c4.json` moved back to `scripts/research/plans/loops/` with `git mv`. The path corrected in `.claude/skills/reveal/references/loops.md`, `.claude/claude-docs/benchmarks/2026-12-24-snowman.md` and `scripts/research/plans/pins/snowman_page.json`; never in `DECISIONS.md` or its archive.
4. T106, the server side only: a route that removes a marked frame, with its test and the route table's coverage test.
5. The script rows T78 and T79 in `scripts/research/loop_seq.py`. The rule: only the crash path may change. Prove the default path byte-identical: render `angel_a2.json` and `seasons_s6.json` before and after (the argvs are in `.claude/claude-docs/research/2026-11-05/loopseq_a2.md`; the expected md5s are a2 c302623f293eacd069218fd7518e0967 and s6 5908af3d5300046579548848679b0cbb), under `caffeinate -i`, into a folder under `benchmarks/runs/2026-12-26/studio/agents/`. Record the script's md5 before and after. Run `.venv/bin/python -m py_compile scripts/research/loop_seq.py`.
6. Last, and only if 1 to 5 are green: T88 with T119 by the audit's proposal (the server's pid on the record; a server leaves a running record alone while another live studio process owns it; a dead owner's terminal file means `done`). This changes the runner's rules. If it needs a change to `tests/test_loop_snapshot.py`, to an acceptance test's meaning, or to the keys that snapshot pins, stop and report the design instead of forcing it.

## What you do not touch
- `tests/test_loop_snapshot.py` is not edited or regenerated this session (the main thread's ruling of today): T100 and T120 stay open. A fix that would move a loop tile, a rail row or a loop sentence is reported, not made.
- Nothing under `studio/src/reveal_studio/web/` (another builder owns the page). List the page-side halves you leave (T87's `alertMsg`, T93's dead handlers, T104, T106's key, T107, T118's row text, T121, N2) in your report under "Requests to the web builder", each with the server shape it can rely on.
- `reveal.py`, `transitions.py`, both harnesses, `models/`. T90 (mypy over the tests) is not yours.
- `pyproject.toml` and `uv.lock`: no new dependency.

## Gates before you report
`make -C studio fix` (ruff's fixes), then `make -C studio qa` green and `make -C studio test` green, each under `caffeinate -i`. State the counts (555 unit and 579 with integration before you). Do not run `make acceptance`: the main thread runs it after you. Never commit.

## Report
Per row: FIXED with `file:line`, the test and its mutation (applied or stated), or NOT FIXED with the reason. Then the gates' numbers, the byte-identity table, the requests to the web builder, what a later builder must know about a changed shape (a record key, a route, a candidate key), and the gaps. Close backlog rows nowhere: the main thread edits `tracked-backlog.md`.
