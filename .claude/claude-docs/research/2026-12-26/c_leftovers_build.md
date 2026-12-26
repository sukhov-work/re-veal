<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_leftovers_build.md (gitignored). Its author is the leftovers builder. Its brief is briefs/w2a_leftovers_build.md. The evidence stays beside the original: c_build_bytes/. For the record: the code is in commit c404ac1. This is a research artifact, so its claims carry their author's own confidence and gaps. -->

# Phase B's leftovers, built in the studio package on 2026-12-26

Written by the builder of brief W2-A for the main thread. A T-number is a row of
`.claude/skills/reveal/references/tracked-backlog.md`; N1 and N3 are the audit's own numbers (`c_leftovers.md`, section 2).
Nothing is committed. No backlog row is closed here. Paths without a folder are under `studio/src/reveal_studio/` or `studio/tests/`.

## Findings: W2-A leftovers build

**Verdict.** Every row of the brief is fixed: 17 backlog rows, two of them (T87, T93) on the package's side only, with N1 and
N3. T88 with T119 is built too: it needed no change to the snapshot test, its pinned keys or an acceptance test's meaning.
`make acceptance` was not run, as ordered, and T88 with T119 asks for it.

### Key facts

#### 1. The rows

"Applied" means I put the mutation into a scratch copy of `studio/` and saw the named test fail.

| Row | State | Where | Test | Mutation |
|---|---|---|---|---|
| T134 | FIXED | `runner/process.py:321-329`, `views/pair.py:651` | `test_runner.py:451`, `:482`; `test_pair_flow.py:508` | the record written `done` before the round; the exception let out; the pair's old order. All applied |
| N1 | FIXED | `runner/process.py:195, 201-206` | `test_runner.py:505` | the child dropped before `finalize`: `lost` in place of `failed`. Applied |
| T84 | FIXED | `jobs/store.py:107` `_job_dir`, used by all four creators | `test_jobs.py:70` | the suffix loop removed. Applied |
| T85 | FIXED | `runner/process.py:248, 253-258` | `test_runner.py:195`, `:371` | the note's line removed; the free name's loop removed. Both applied |
| T86 | FIXED | `config.py:111` `_runs_date` | `test_config.py:111` | other spellings of a date let through. Applied |
| T87 | FIXED in the package | `jobs/store.py:221` | `test_jobs.py`, the test of a new job's links | `rel()` put back. Applied |
| T89 | FIXED | `server/app.py:49` `handle_error` | `test_server.py:214` | the override removed. Applied |
| T92 | FIXED | `views/base.py:151` `done_wall`; the three `tile_render` | `test_views.py:209`, one case per flow | each flow's line removed. Applied, three times |
| T116 | FIXED | `jobs/plans.py:64, 172`; the route passes `author` | `test_plans.py:115`; `test_server_plan.py`, last test | the constant put back. Applied |
| T118 | FIXED, server side | `views/director.py:764` `generated_of`; `views/job.py:31, 120` | `test_director_flow.py:559` | the keys not put on the candidate. Applied |
| N3 | FIXED | `views/tiles_loop.py:250` | `test_views.py:227` | the old line put back. Applied |
| T93 | FIXED in the package | `registry/hints.py`: four defaults, the ease hint | `test_registry.py`, the schema entry test; `:288` | `plan.crop`'s default dropped. Applied |
| T115 | FIXED | the same ease hint | `test_registry.py:288` | the sentence removed. Applied |
| T133 | FIXED, the plan keys | `registry/schema.py:53, 177-179`; three hint rows; two plans moved | `test_registry.py:360` (integration) | `rife_scales` dropped, `leg_anchors` dropped, `leg_anchors` typed `list`. All applied |
| T106 | FIXED, server side | `jobs/grades.py:173` `unmark_frame`; `server/routes.py:234` | `test_server.py:190` and the route table's test | the file left in place; the route dropped. Both applied |
| T78 | FIXED | `scripts/research/loop_seq.py:1989` | `integration/test_loopseq_crash_paths.py` | the old script on the same input: exit 1, no `measure.json`. Applied |
| T79 | FIXED | `loop_seq.py:2307-2320, 2344` | the same file, two tests | the old script: exit 1 on `in/drafts/prep.json`. Applied |
| T88, T119 | FIXED, acceptance not run | `runner/process.py:45, 216-235, 322, 432-480` | `test_runner.py:987` to the end; `test_two_servers.py` | section 3 |

T133's row also names a stage for the anchor readers. That part stays open: the audit puts it with T129.

#### 2. Choices the audit left to me

- T134: when the round cannot be written (a full disk), the page record becomes `failed` with the reason, and its done marker is
  removed. A `done` record with a note would break the row's own rule. A rerun opens the round.
- T86: only `YYYY-MM-DD` passes. Python's `date.fromisoformat` also takes `20261105` and week dates.
- T79: the skip applies to the default listing only, with one log line. A folder named by `--order` still stops the page. A root
  where nothing is left is refused (`FAILED:`, exit 2) and gets no empty page.
- T106: the render is not looked up, so a mark can be removed after its render is gone.

#### 3. T88 with T119: who finishes a record

| Case | Before | Now |
|---|---|---|
| Another live server runs the record | re-attached or finished by whoever polled | left alone, one log line |
| The record's server is gone, its script runs | re-attached by every server | one server writes its name first, then re-attaches |
| The record's server is gone, its output is renamed | `running` for good | `done`, with the note "finished after a restart" |
| The same for a page | no round, or a second one | one round |
| A record without the new keys (made before today) | the rules of 2026-11-06 | the same rules |

- `stage.json` gains `server_pid` and `server_started`. The pair names one process: the start time comes from `ps`, so a reused
  pid is another process. This differs from the audit's proposal, which named the pid alone and looked for a studio process.
- Taking a record over is one step between servers: an flock on the record's folder covers the check and the write.
- The fix round's two restart tests pass unedited.
- At runtime: `test_two_servers.py` starts two real `reveal-studio serve` processes on a tmp tree with the fake script. The first
  finishes its own render with exit code 0. After the first is stopped, the second takes over its next one.
- Six mutations were applied; each turned a test red: the keys dropped, the owner never seen as live, the takeover without its
  write, the renamed output ignored, the marker still deferring, the round check removed.

#### 4. The gates

| Gate | Before | After groups 1 to 5 | Final tree |
|---|---|---|---|
| `make -C studio qa` | not run by me; the main thread's word: green | exit 0, 579 unit tests | exit 0, 586 unit tests in 138.9 s (14:01) |
| `make -C studio test` | not run by me; the main thread's word: 579 | exit 0, 606 passed | exit 0, 613 passed in 151.4 s (14:04) |
| Unit layer alone | 555 passed (108.6 s) | three runs after T134 and N1: 559 each | in `qa` |
| Unit layer, the round delayed by 0.5 s (`slow_round.py`) | 551 passed, 4 failed (the audit's run) | 559 passed after T134 and N1 | 585 passed, 1 failed: not mine, see below |

**The tree is red now, from the page's side.** The last run, which ended at 14:06, had one failure:
`test_registry.py::test_every_literal_hint_key_of_the_page_is_in_the_table`. The page's builder saved `web/js/strip.js`
at 14:03:43 with the hint key `chip.not_lined_up`, and no hint table has that row. The test fails without the delay too. My `qa`
run ended at 14:01, and my `test` run passed that test before the save. I added no row: its sentence belongs to whoever
defines the chip, and I am no longer writing `registry/hints.py`.

#### 5. Byte identity of `loop_seq.py`

The script's md5 went from `89e4d5296c3d3fae12b4c28c476ff2c8` to `ff384ac597704987d024c0b32e5cdfa1`; `py_compile` passes.
The outputs are under `c_build_bytes/before` and `c_build_bytes/after`.

| File | Before | After | Equal |
|---|---|---|---|
| a2 `loop.mp4` | `c302623f293eacd069218fd7518e0967` | the same | yes, and the expected md5 |
| s6 `loop.mp4` | `5908af3d5300046579548848679b0cbb` | the same | yes, and the expected md5 |
| `loop.gif`, `sheet.jpg`, `plan.json` of both | | | yes, all six |
| `measure.json` of both, without `render_s`, `rife_seconds_per_frame`, `script_md5` | | | yes |
| `frames.json` of both, without `seconds` | | | yes |
| A page without `--order` on a synthetic root that worked before | `d82abdc2ea89cce10492af74b6b7d678` | the same | yes, and the same printed `sequences` |

The mp4 is encoded before the measures run and a render never calls `page`, so the last three lines carry the proof for the two edits.

#### 6. What a later builder must know

- **Record**: `server_pid`, `server_started` on every script stage's record. The pair's builtin page record has neither.
- **Candidate**: a director candidate in the job view carries `generated_frames` and `generated_share` (three decimals, the
  loop's keys); the director's render view carries them too. The 12 recorded mismatch_3 renders I read give 55 of 90 frames, 0.611.
- **Route**: `POST /api/jobs/<id>/frames/unmark` with `{kind, name, frame}` answers 200 with the removed mark, 404 when that frame has
  none, 400 for a bad name or frame. `kind` defaults to `full`. `CORE` holds 27 rows.
- **Plan save**: `POST /api/jobs/<id>/plans` takes `author`: `owner` (the default), `session` or `generator`; anything else is a 400.
- **Schema**: the type `json`; 158 entries, 299 loop hints (562 in all). New digests: schema `ee1a36d257a03964`, hints `3cbf68a5d3e4fb0f`.

### Requests to the web builder

| Row | The page's half | What the server gives |
|---|---|---|
| T87 | delete `alertMsg` (`rail.js:27`), never called | nothing needed |
| T93 | delete the dead handlers (`panels.js:96-98`) and `planText`, `planFrom`, `editorDirty` (`core.js:6`) | nothing needed |
| T104 | `gateMessage` (`panels.js:82`) drops " for this candidate" for a reason that covers two or more names | the reason string is unchanged; the snapshot pins it |
| T106 | the `m` key on a marked frame removes the mark (`boot.js:11`, `viewer.js:182`); the probe's pairs after the first fold | the unmark route above; marked frames are in `owner_frames` |
| T107 | fetch the render only when its md5 or its measure runs changed | the job view's `candidates[].md5_mp4` |
| T118 | print the share in `dCandRow` (`director.js:316`) as the loop's row does (`panels.js:64`) | `generated_share`, 0.0 without a chain |
| T121 | a `title` with the whole value; ids past the eighth folded | nothing needed |
| N2 | guard `reference_size` and `crop` in the registration panel (`panels.js:17-20`) | both are null for a pinned prep |

One more, from T133: the plan editor draws a `json` entry in one line. The audit's probe read the same value back; no browser has shown it here.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `runner/process.py:208-372` | `Runner.finalize` | the order of writes, the renamed output, the round before `done` |
| `runner/process.py:426-480` | `_owner`, `_owned_elsewhere`, `_claim`, `reconcile` | who finishes a record |
| `test_two_servers.py` | the end-to-end test | two real servers, about 15 s |
| `integration/test_loopseq_crash_paths.py` | three tests | T78 and T79 on the real script |
| `scripts/research/plans/loops/snowman_c3.json`, `snowman_c4.json` | the moved plans | staged by `git mv`, md5s 3f0c7fbc… and 17cc9d7f… |

### Constraints discovered

- `snowman_page.json`'s footer names c4's new path, as ordered. A rebuild of the snowman page therefore gives another md5 than the
  recorded one. The page on disk is untouched.
- Documents I did not edit now lag behind the code. The main thread owns them:
  - `studio/ARCHITECTURE.md`: the whole table of the script's known defects (all four are fixed), the row counts, the restart rule, the test counts.
  - `.claude/conventions/contracts.md` (26 rows, the record's keys) and `.claude/conventions/studio.md` (the restart rule).
  - The research copies `2026-12-24/snowman_anchors_a.md` and `_b.md`, and DECISIONS, still name `plans/pins/`.
- The loop's skeptic tile now reads "answered (0 verdicts)" after the A1 acceptance drive, which answers with no verdict. No acceptance test reads that state.

### Confidence: 90%

Tiers: harness-tested for every row (the unit and integration layers); `loop_seq.py`'s default path is checked on the two real
plans; T88 with T119 is UNVERIFIED on a real render until `make acceptance` runs.

### Gaps

- **One command was denied by the permission system.** It mirrored three recorded run folders by symlinks, deleted the scratch
  mirrors with `rm -rf`, and compared the old and the new page on them. I did not run it another way. The page's identity rests on
  the synthetic root above, not on a recorded one.
- The advisor call on the T88 design timed out, so that design had no second reader.
- Found and not changed:
  - `Runner.procs` is keyed by the record id alone. Two jobs that start the same stage in the same second share an id, so the first to
    end drops the other's child, and that record would end "finished after a restart" without its exit code. Read, not reproduced.
  - T92's defect also sits in three other tiles: the pair's relation, the director's resolve and the loop's measure keep the unfinished
    attempt's wall time beside `done`.
  - A sequence name of 60 characters gives a loop job id of 81, above the 80 that `find_job` accepts. Computed, not run.
  - A server that stops between a record's `done` and its outputs' md5s leaves the outputs empty.
- A record stays `running` while its server lives, even if that server failed to write its end and nobody polls it.
- No browser was opened, and no server ran on the real tree.
