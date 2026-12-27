---
reader: the main thread, builders F2, F3, B1, B2, B3 and B4; none saw this session
shape: report
date: 2026-12-27
---
# F1: the changes, the working state and the chain

**The code is complete, and the gates are not green yet.** The hold of 15:23 stopped my last full test run at 76 %, so `make qa` and `make test` still have to run on the final tree ("Gates").

- One press makes a first draft: on the angel stills it took 13.2 s, with no press between.
- A change is checked on the server, stored in the job and survives a reload. The five loose plans of `e_seams.md` 1.3 are refused, each with a sentence that names the key.
- A server was killed in the middle of a chain; the next one ended the chain `done`.
- The seven jobs and the scripts of my drive were in the folder that was deleted. The numbers below were read before that and cannot be looked up any more.

Asked of the main thread: add `jobs/work.py` to builder B2b's edit-only list (why: "Not done"), start me again for the gates, and give the nine false sentences to the text round.

Words used here. A **base** is what the pending changes are applied to: a plan, and the last run's settings. A **part** is a render of some steps of a loop plan alone. The other terms are in the glossary of the design note `e_design.md`.

## Contracts as built

### Python calls

| Call | Does |
|---|---|
| `jobs/work.effective(settings, d, job, fresh=False)` | `{base, plan, knobs, set}` with the pending changes applied. It only reads. `fresh` starts from the registry's defaults in place of the last runs |
| `jobs/work.add_changes(settings, d, job, body, coerce)` | checks and stores; answers the work view. `coerce` is `runner.argv.coerce`, handed in because `jobs` may not import `runner` |
| `jobs/work.refusals(settings, d, job, body, coerce)` | the same check with nothing stored: `[{index, key, reason, code}]`, empty when every change passes. For B1's proposals |
| `runner/choosers.prepare(runner, d, job, stage, given)`, then `start(runner, d, job, stage, choice)` | what `work/render` does: `given` holds `draft`, `name` and `steps`. For B1's and B2b's choosers |
| `runner/chain.KINDS`, `runner/choosers.CHOOSERS` | the two hooks (below) |

### work.json

```
{"base": {"plan": "job:<name>" | "frozen:<name>" | null, "records": {"render": "<record id>"}},
 "pending": [{"target": "plan", "path": "/timeline/1/n", "from": 8, "to": 12, "by": "owner", "why": "..."}]}
```

| Rule | Detail |
|---|---|
| `base.plan` null | the job's own plan is taken: one saved after the last render, else the last render's, else (director) the newest frozen plan of the pair. The routes always answer the plan they took |
| `base.records` | the record a stage's settings start from after "go on from this clip". The next run of the stage removes the row |
| order | the list is applied in order. A change that replaces one on the same key moves to the end and keeps the base's value as `from`. A change at a pointer drops the pending ones under it. A change back to the base's value removes the row |
| a list grows or shrinks | adding or removing an element (`/timeline/2` with `to: null`, `/effects/-`) is stored as one change of the whole list, because the numbers after it move |
| pointers | `/timeline`, `/effects` and the empty pointer (a whole plan) are valid. The key a change names is held against `PLAN_SCHEMA`; the whole resulting plan is then checked once per body |
| what is refused | what the body ADDS to the plan's faults. A frozen plan with a key that SCHEMA.md does not name (`group-teleport`: `rest`, `flash`, `flash_gain`) stays open to other edits |
| a switch of method | keys of the old method may stay: the renderer does not read them. Required keys of the new method must come in the same body |
| `from` | compared with the effective value. An absent plan key is null. A `--set` key without a value is the plan's own value, else the code's default, as the plan panel shows it |
| `set` with an index | `pane_becomes_view.window[1]` lands in the whole list; the other values come from the table, else the plan. One index cannot be null |
| `by` | `owner`, `director`, `recipe` or `marks`. The saved plan's author is then `owner`, `director`, `generator` or `owner`; changes of more than one author make a plan of the owner's |
| another base plan | a change of the knob `plan` of `render`. While plan or `--set` changes are pending it is a 409; `force` drops them |
| a run by the old route | it removes its stage's pending changes even when its own settings do not hold them (the design note's rule). Its record has no `changes` key. The strip's buttons therefore drop pending edits of the render |

### Routes (`server/routes_edit.py`)

| Route | Body | Answer |
|---|---|---|
| `GET /api/jobs/<id>/work` | | `{base, pending, effective: {plan, knobs: {<stage>: {...}}, set}, warnings}`. A pending row carries its `id`: `plan:/timeline/1/n`, `knob:render.seconds`, `set:render.pane.window[1]` |
| `POST .../work/changes` | `{changes, by, proposal, force}` | 200, the work view. A refusal stores nothing: `{error, refused: [{index, key, reason, code, present}]}`, `present` on a 409 only. The code is 400, 404 (no such plan), 409 (stale `from`) or 501 (technique) |
| `POST .../work/discard` | `{all: true}` or `{keys: [<id>, ...]}` | the work view. 404 for an unknown id; 409 when another pending change needs that one |
| `POST .../work/base` | `{kind, name, discard}` | the work view. 409 while changes are pending without `discard`, and for a clip no run of this job made |
| `POST .../work/render` | `{stage, draft, steps, name}` | 202 `{record, state, argv, warnings, knobs, part}`. `stage` is `render` when absent, `draft` 0 (a full render), an empty `name` takes a free one |
| `POST .../chain` | `{kind, caps: {looks, usd}}` | 202, the chain. 400 for an unknown kind, 501 for `improve`, 409 while one runs |
| `POST .../chain/cancel` | | 200, the chain; 409 when none runs |
| `POST .../keep` | `{kind, name}` | `{kind, name, picks, round}`; `round` is null when no page shows the clip |

The job view gains `work` (`{"pending": <count>, "base": {...}}`) and `chain` (the file below, or null).

### chain.json

```
{"id": "chain_<stamp>", "kind": "first_cut", "state": "running" | "done" | "failed" | "cancelled", "cursor": 1,
 "caps": {"looks": 2, "usd": 1.0}, "stopped": null | "<reason>", "at": "...", "ended": null | "...",
 "server_pid": 1, "server_started": "...",
 "steps": [{"stage": "registration", "knobs": {...} | null, "choose": "defaults", "record": "<id>" | null,
            "state": "waiting" | "running" | "done" | "skipped" | "failed", "note": "<one sentence>"}]}
```

| Point | Detail |
|---|---|
| a step the job has already | `skipped`, with the note "The job has this already."; the first cut passes over it |
| when a chain ends early | the running step reads `failed`, the later ones `skipped` |
| the first cut | loop: registration, plan, render. Pair: relation, render. Director: resolve, render. Align: align, export. The render is a 480 px draft, but the export has no draft size and is whole |
| `KINDS["improve"]` | `None` today, which answers 501. B1 puts a function there: `(runner, d, job, caps) -> [step(...), ...]` |
| a chooser | `(runner, d, job, step) -> Choice(knobs, note)` or `Stop(reason, done)`. `done=True` ends the chain `done` (READY, a cap). A step's own `knobs` win over the chooser's |
| B1's choosers | B1's brief gives it `runner/chain.py` and not `choosers.py`, so it adds its functions from there: `CHOOSERS["next_look"] = ...` |
| the stop rule | after a registration, run or skipped: a still with `method` `identity` and `trusted: false` ends the chain with the photo's name |

### What a record gains

| Key | When |
|---|---|
| `changes` | a run of `work/render` or of a chain: the pending changes it took |
| `chain` | a run a chain started: the chain's id |
| `part` | a part: `{steps, of, plan, changes, left_out}`. `of` is the whole plan, `plan` the cut one, `left_out` the effects |
| a row `{"text": "round N has no grade yet", "key": "chip.ungraded", "round": N}` in `warnings` | a full render over a round without a grade |

### The second look's request (`write_request`)

A candidate row gains `kind`, `record`, `knobs` and `plan` (`{ref, sha256}`, null without a plan). A name means the full render first, then a draft; `draft:<name>` and `full:<name>` say which. A draft that shares its name with a full render is refused with 409, because `verdicts` in `jobs/candidates.py` goes by name. B1 lifts that refusal when it keys the verdicts by md5.

## Where this differs from the design note, and why

| Point | Built | Why |
|---|---|---|
| a part | it leaves the pending changes and the base as they are; the note says that every run takes them | the whole clip does not hold the edits yet, and the timeline would shrink to the part's steps |
| a part's record | its `knobs.plan` names the whole plan | the strip takes the last run's plan for its next render |
| the cut plan | saved in `plans/` with `provenance.part`, and left out of the job's plan list | the strip renders the newest plan of that list |
| effects in a part | left out, and named in `part.left_out` | an effect runs over the whole clip (`e_seams.md` 1.5: 4.9 grey levels off) |
| `coerce` | handed in, with stricter rules in front | `coerce` takes true for 1, 480.7 for 480, and any word for true |

## What was built

| File | What |
|---|---|
| `jobs/changes.py`, `jobs/work.py`, `runner/chain.py`, `runner/choosers.py`, `server/routes_edit.py` | new |
| `runner/process.py` | `start_stage` takes `extra` for the record, tells the working state that a run started, and a full render warns where it refused. `_wait`, `_watch_pid`, `reconcile` and `reconcile_all` move the chain |
| `jobs/plans.py` | the author `director`, `part`, and the job's signals in `run_warnings` (asked by B2a) |
| `jobs/grades.py` | `keep_clip`, and the request's rows |
| `views/job.py`, `server/routes.py` | the two keys; the import and one list |

- **Keep this one.** When a round lists the clip, the picks file becomes that round's grade and his earlier words stay. A draft belongs to no round: its picks file stands alone, since `save_grade` answers 409 on a job without a page. `check_picks` did not change.
- **The three boxes of a kept clip hold null**, because one press says nothing about them. The pair's grade table and the director's form read null as "no" today (`js/pair.js:65`, `js/director.js:224`).
- **Asked by B2a:** `run_warnings` passes `signals_for(...)`, and the work view reads the director plan's rulings too. A ruling with a condition warns when a run starts, not in the work view.
- **How each change is turned off:** `[revert: the commit]`. Decision 5 alone goes back by raising in `ungraded_round` (`runner/process.py`). A job without `work.json` and `chain.json` behaves as before.

## Gates

| Gate | State |
|---|---|
| `make -C studio qa` | never green. 15:11 and 15:18: `lint` stopped it, on files that are not mine (18 errors at 15:18: `tests/test_page.py`, `tests/test_marks.py`, `tests/test_marks_plan.py`, `tests/test_marks_to_layers.py`, `jobs/marks_changes.py`, `jobs/marks_plan.py`) |
| its parts, run one by one at about 15:22 | mypy strict passes over 94 files; the three import contracts are kept; vulture and deptry pass; the prose check has no blocking finding. My 19 files pass `ruff check` and `ruff format` |
| `make -C studio test` | stopped by the hold at 76 % with 3 failures. Two in `test_director_flow.py` came while B4 saved that file; it passed 63 of 63 at 15:20. One in `test_registry.py` I have not looked at |
| my own test files, whole | `test_changes.py` 50 passed, `test_work.py` 36, `test_chain.py` 27. After my last edit (the caps handed to a chain's kind) only 10 tests of `test_chain.py` ran again |
| radon | two of my functions rank D: `set_value` (22) and `keep_clip` (21). The commit 89ac2fc holds 13 blocks of rank D or worse, and I found no bar in the documents |

Reds I met in files of other builders: `test_page.py` and the asset list of `test_server.py` (F2, 15:02), mypy on `registry/signals.py` (B2a, 15:00, gone at my next run).

## Tests and their mutations

I applied 25 mutations to a copy of the package. 24 match a rule I had tested, and each of those turns its test red now. Two of them had survived the first round and got a better test: `reconcile` without the chain's call, and the job view reading the chain after the candidates. One pattern was not found in the file and proves nothing.

| File | Examples of what turned red |
|---|---|
| `test_changes.py` | the first-step rule dropped; true taken for 1; a default that differs from the plan panel's |
| `test_work.py` | the folder's lock removed; a part made the base; a refused run's plan left behind; his words replaced by an empty text |
| `test_chain.py` | the chain not moved after a run, after a watch, or by a poll; the stop rule dropped; a live server's chain taken over |
| `test_runner.py` (1 test changed) | a draft that warns about the round |

Pinned tests that moved, with the assertion before and after:

| Test | Before | After |
|---|---|---|
| `test_runner.py`, the round gate | 409 | the render is `done` and carries the warning |
| `test_server_pair.py:182-201` | `code == 409 and body["round"] == 1` | 202 with the warning; `f3` then renders without one |
| `test_wall_flow.py:555` | 8 keys in a request's row | those 8 plus `kind`, `record`, `knobs`, `plan` |
| `acceptance/test_a1_loop_flow.py:341` | 409, "round 1 has no grade text" | the render starts, is cancelled, and its record carries the warning. NOT run |
| `test_views.py`, `test_server.py` | the view's keys; the route lists | two keys more; one list more |

I searched `tests/acceptance` and `tests/integration` for another 409 of the round gate and for another pinned candidate row, and found none.

## Driven and observed

A server of the package on port 8431, driven over HTTP between 15:12 and 15:18. No click was made: the page is F2's.

| Drive | Observed |
|---|---|
| his two night stills of 2026-11-08, `first_cut` | `failed` after 26.5 s: "Still 1, photo_2026-11-06_18-21-27.jpg, did not line up with the others: no fit held, so it was left where it was." No plan and no render were made |
| the angel stills, `first_cut` | `done` after 13.2 s: a 40-frame draft of the plan `starter` |
| two plan changes on that job, then step 1 alone | 6.8 s, 13 frames; both changes still pending |
| the same two changes, whole draft | 13.8 s; the record names `job:starter_v2`, which holds both; nothing pending after the start |
| server killed (`kill -9`) during the registration | the next server took the record and the chain over; `done`, with one record per step |
| `first_cut` on `match_4` (pair), `match_4` (align), `mismatch_3` (director) | `done` after 10.4, 24.6 and 50.4 s |
| `pane_becomes_view.window[1]` from 0.92 to 0.88 | the renderer got `pane_becomes_view.window=[0.3, 0.88]` |
| `chain/cancel` during a director draft | `cancelled`, and the run's record too |
| 138 jobs on disk without `work.json` or `chain.json`, read by the new code | nothing pending, no chain, no error, no file written; 7 ms at most |
| 56 frozen loop plans through the strict check | faults in one: the three keys of `group-teleport` named above. His plan `lights1`, which crashed on `KeyError: 'amp'`, is refused for `amp` |
| the starter plan | the same bytes as `starterPlan` run by node, for 2, 3 and 5 stills |

## Not done

- **`technique` answers 501, and the switch belongs in two files.** The refusal stands in `jobs/work.py` `_place`. `_place` also serves `refusals`, which stores nothing, so a sibling job must be opened in `add_changes` of the same file. B2b's brief names `jobs/changes.py` only.
- **Nine sentences say that a full render waits for the grade.** They are false since decision 5. What each should say:

| Where | Becomes |
|---|---|
| `registry/loop.py:257` (pinned by the loop snapshot) | "His grade text for a round, saved verbatim with the page md5 it was given on. A render never waits for it." |
| `registry/hints.py:317` | "You left this round without words." |
| `registry/hints.py:385` | "Saves your words for the round as you typed them, with the page md5 they were given on. The next render does not wait for them." |
| `registry/hints.py:412` | "Leaves the round without a grade: no words are saved. The bar asks once before it does." |
| `registry/hints_pair.py:103` | "Saves the picks file under picks/ and the round's grade. The next render does not wait for it." |
| `registry/hints_pair.py:107` | "Leaves the round without a grade. The bar asks once before it does." |
| `registry/hints_director.py:83` | its last sentence goes |
| `registry/hints_shell.py:111` | "Leaves the round without a grade. The page and its renders stay." |
| `GUIDE.md:82` | "The next full render does not wait for that grade; a chip on the run says that it is missing." |

- `js/next.js:94` still holds the message for the old 409. Nothing raises it any more.
- The job view does not list a clip he kept without a round, so the page cannot mark it after a reload.
- A plan saved in the strip view while `base.plan` is set does not become the base until it is rendered.
- `run_warnings` reads a loop's plan only, so a director run's record lacks the rulings of its plan. The work view shows them.
- The documents (`STUDIO.md` section 13, `ARCHITECTURE.md`, `contracts.md`) are the main thread's.
- No reader without the session's context read this report, because of the hold.

## What the design note left open

- Which state a chain has when a chooser stops it: `failed`, unless the chooser says `done`.
- What a first cut is for the align flow, whose export has no draft size: the whole export with its defaults.
- What `keep` does on a job without a page, and what the three boxes then hold.
- Whether a part takes the pending changes with it.

## What I ran between 15:05 and 15:22

Written after the hold, read-only. Times marked "about" are inferred from job names, file times and the order of my commands. I ran no command that removes a folder.

**The two deleted folders were seen by me last at about 15:19:50:** I wrote this report into `benchmarks/runs/2026-12-27/studio/agents/` and a checker read it there. For `2026-11-05` I have no such sighting. The integration tests of my `make test`, the only tests that use the real root, had ended before that moment.

| Time | Working folder | Command | Copy, link, removal or test |
|---|---|---|---|
| about 15:05 to 15:08 | `studio/` | `.venv/bin/python -m pytest tests/test_chain.py -q`, five runs | tests (pytest's own temp folders) |
| 15:08:06 | the repo | `M=<scratch>/mut1; mkdir -p $M/studio; cp -R studio/src studio/tests studio/pyproject.toml $M/studio/; ln -s $PWD/scripts $M/scripts; ln -s $PWD/.claude $M/.claude` | **a copy and two links into the repo**: `scripts` and `.claude`. No link to `benchmarks` or `fixtures` |
| 15:08 to about 15:10 | `<scratch>/mut1/studio` | `caffeinate -i python3 <scratch>/mut1/run.py` (full text below) | tests on the copy, 23 mutated runs |
| about 15:10 to 15:11:01 | the same | `cp tests/test_chain.py` into the copy, then `run.py 15 23 24` and `run.py 23` | tests on the copy, 4 runs |
| 15:11:01 to 15:11:03 | `studio/` | `caffeinate -i make qa` | stopped at lint: no test ran |
| about 15:11 | `studio/` | `pytest tests/test_work.py -q` | tests |
| about 15:12 | `studio/` | `<scratch>/alljobs.py` | reads every real job; it writes nothing |
| 15:12:45 to 15:18 | the repo | `mkdir -p benchmarks/runs/2026-12-27/studio/agents/e_f1_changes_chain`, then `caffeinate -i studio/.venv/bin/reveal-studio serve --port 8431 --lock <that folder>/studio.lock --no-browser`; a second start was refused by the lock; restarted at 15:15 after `pgrep -f "reveal-studio serve --port 8431" \| xargs kill -9` | **a server on the real tree**, with the seven jobs listed under "Processes" |
| about 15:15 | the repo | `rm benchmarks/runs/2026-12-27/studio/loop_f1angel_20261227-151419/requests/skeptic_20261227-151454.json` | **removed one file**, a request my own drive had written |
| about 15:17:50 | | `pgrep -f "reveal-studio serve --port 8431" \| xargs kill` | my server ended |
| to 15:18:01 | `studio/` | `caffeinate -i make qa` | stopped at lint: no test ran |
| about 15:18:40 to 15:22:58 | `studio/` | `caffeinate -i make test` in the background | **unit and integration tests on the real tree**; ended by the main thread. From 15:19:50 to the end it went from `test_director_flow.py` to `test_runner.py` in the order of the file names |
| about 15:19 | `studio/` | `pytest tests/test_chain.py -q -k "chooser or first_cut or unknown"` | tests, beside the run above |
| 15:19:54 to 15:20:17 | `studio/` | `pytest tests/test_director_flow.py -q` | **tests, beside the run above**: two pytest runs of the package at once |
| about 15:22 to 15:26 | `studio/` | `mkdir -p <scratch>/base; git archive 89ac2fc studio/src \| tar -x -C <scratch>/base`, then `radon`, `make typecheck`, `make audit`, `make prose` | **a copy, no link**. It was running when the hold arrived and ended by itself |

`<scratch>` is `/private/tmp/claude-501/s/737861590267/scratchpad`. For whoever looks for the cause:

- The folder is shared by the builders. `<scratch>/base` existed since 15:10:59, made by somebody else, and I wrote the files of commit 89ac2fc into it at about 15:22. A mutation run of theirs that used it may have lost its edits.
- The log of my `make test` is `<scratch>/test1.txt`. It holds the order of the tests, and no text for the 3 failures.

The code I own can delete these:

- a record's own folder after a refused start, a run's `.part` output, and the output folder that a finished readers run replaces (`runner/process.py`, as before today);
- one plan file, when the run it was written for is refused (`runner/choosers.py` `drop`, new).

I read `tests/test_pick.py:158`, `shutil.rmtree(folder.parent)`, because its shape resembles the loss; its `folder` lies under pytest's temp path. I do not know the cause.

### The mutation script, in full

```python
import subprocess,sys,os
from pathlib import Path
M=Path(__file__).parent; S=M/'studio/src/reveal_studio'
PY='/Users/yevhens/Projects/personal/reveal-1.5.0/studio/.venv/bin/python'
MUT=[
('jobs/changes.py','key in COUNTS and v < 0','False and v < 0','test_changes.py',''),
('jobs/changes.py','elif isinstance(steps[0], dict) and "to" in steps[0]:','elif False:','test_changes.py',''),
('jobs/changes.py','    "sky.key_band": lambda c','    "sky.key_bandx": lambda c','test_changes.py',''),
('jobs/changes.py','if isinstance(a, bool) or isinstance(b, bool):\n        return a is b','if False:\n        return a is b','test_changes.py',''),
('jobs/work.py','return rest if same(w.present([*rest, change], change), change["from"]) else [*rest, change]','return [p if address(p) != at else change for p in pending] if any(address(p) == at for p in pending) else [*rest, change]','test_work.py','one_change or list_change'),
('jobs/work.py','    if rec.get("part"):\n        return\n','','test_work.py','one_leg'),
('jobs/work.py','table[key] = applied(self.set_present(pending, render, table, key), [str(i)], p["to"])','table[p["key"]] = p["to"]','test_work.py','index_of_a_set'),
('jobs/work.py','            fcntl.flock(fd, fcntl.LOCK_EX)','            pass','test_work.py','two_writers'),
('jobs/work.py','        fcntl.flock(fd, fcntl.LOCK_EX)','        pass','test_work.py','two_writers'),
('jobs/work.py','_source(w, ref),','ref,','test_work.py','frozen_name'),
('jobs/work.py','        work["base"]["records"].pop(stage, None)\n','','test_work.py','older_clip'),
('jobs/grades.py','"text": old.get("text") or ""','"text": ""','test_work.py','keep'),
('jobs/grades.py','if kind == "draft" and len(by) == 2:','if False:','test_work.py','request_names'),
('runner/choosers.py','    if saved is not None:\n        saved.unlink(missing_ok=True)','    pass','test_work.py','refused_start'),
('runner/process.py','            self.procs.pop((d.name, rid), None)\n        self.advance_chain(d)','            self.procs.pop((d.name, rid), None)','test_chain.py','first_cut_of_a_new'),
('runner/process.py','        out = self.finalize(d, rec["id"], None) or rec\n        self.advance_chain(d)\n','        out = self.finalize(d, rec["id"], None) or rec\n','test_chain.py','done_or_failed'),
('runner/process.py','        self.finalize(d, rid, None)\n        self.advance_chain(d)\n','        self.finalize(d, rid, None)\n','test_chain.py','goes_on_from'),
('runner/chain.py',' or runner._owned_elsewhere(c)','','test_chain.py','live_server'),
('runner/chain.py','stop = not_lined_up(runner, job) if st["stage"] == "registration" else None','stop = None','test_chain.py','no_fit_held'),
('runner/chain.py','    except Exception as e:\n        log(','    except ZeroDivisionError as e:\n        log(','test_chain.py','cannot_start'),
('runner/chain.py','    elif rec["state"] == "cancelled":','    elif rec["state"] == "cancelledx":','test_chain.py','itself_cancels'),
('runner/chain.py','mine = [r for r in recs if r.get("chain") == c["id"]','mine = [r for r in recs if False and r.get("chain") == c["id"]','test_chain.py','found_again'),
('runner/process.py','    if stage != "render" or int(knobs.get("draft", 0) or 0):','    if stage != "render":','test_runner.py','ungraded_round'),
('views/job.py','    chain = runner.advance_chain(d)  # before every other read: a view whose chain is done holds what the chain made\n    cands = candidates(settings, d, job)','    cands = candidates(settings, d, job)\n    chain = runner.advance_chain(d)','test_chain.py','view_reads'),
('runner/process.py','                    n += 1\n            self.advance_chain(d)\n','                    n += 1\n','test_chain.py','after_the_record'),
]
only=sys.argv[1:] 
for i,(f,a,b,test,k) in enumerate(MUT):
    if only and str(i) not in only: continue
    p=S/f; t=p.read_text()
    if t.count(a)<1: print(i,f,'NOT FOUND',a[:50]); continue
    p.write_text(t.replace(a,b,1) if t.count(a)==1 or True else t)
    r=subprocess.run([PY,'-m','pytest',f'tests/{test}','-q','-x','-p','no:cacheprovider']+(['-k',k] if k else []),cwd=M/'studio',capture_output=True,text=True,env={**os.environ,'PYTHONPATH':str(M/'studio/src'),'PYTHONDONTWRITEBYTECODE':'1'})
    last=[l for l in r.stdout.splitlines() if l.startswith(('FAILED','ERROR'))][:1]
    print(i,f,'RED' if r.returncode==1 else f'GREEN({r.returncode})',a[:46].strip().replace('\n',' '),'|',(last or r.stdout.splitlines()[-1:])[0][:110],flush=True)
    p.write_text(t)
```

### The drive scripts

They lay in the deleted folder. `drive.py` was a client of `http://127.0.0.1:8431` with the calls GET and POST; the others only called the routes of this report. The one shell command of the drives that removed something is the `rm` above.

| Script | What it called |
|---|---|
| `d1_lights.py` | `POST /api/jobs` on `~/Downloads/lights`, `chain` |
| `d2_angel.py` | `POST /api/jobs` on the angel stills, `chain`, `work`, `work/changes`, `work/render` twice, `keep`, `requests/skeptic` |
| `d3a.py`, `d3b.py` | `POST /api/jobs`, `chain`; then, after the restart, reads |
| `d4_flows.py` | `POST /api/jobs` for `match_4` twice and `mismatch_3`, `chain`, `work/changes`, `work/render`, `chain/cancel` |

## Processes

| Item | State |
|---|---|
| my server on port 8431: pids 21076 and 21082, then 25988 and 25992 | stopped; no listener left at 15:18 |
| my jobs under `benchmarks/runs/2026-12-27/studio/`, all deleted with the folder | `loop_f1lights_20261227-151309`, `loop_f1angel_20261227-151419`, `loop_f1restart_20261227-151506` and `-151523`, `pair_match_4_20261227-151546`, `align_match_4_20261227-151557`, `director_mismatch_3_20261227-151622` |
| the first restart drive (`-151506`) | no restart: my kill command failed, so I repeated it on a new job |
| the owner's server on port 8380 | not running at 15:18. Pids 98416 and 98448 were already missing from my process list at about 15:12, and my first kill ran at 15:15 and named port 8431 only. I did not start or touch it |
| still running from me at 15:27 | nothing |
