---
reader: the main thread of the 2026-12-26 session, then a cold reader who maintains the second look
shape: report
date: 2026-12-27
---
<!-- provenance: a verbatim copy, made on 2026-12-27, of benchmarks/runs/2026-12-26/studio/agents/c_second_look.md (gitignored). Its author is the builder of the second look (Opus 5.6). Its brief is briefs/w7a_second_look.md. The evidence stays beside the original: look_probe/ and look_shots/. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the builder subagent S1 (Opus 5.6), 00:15 to 01:30, on the tree of commit 1105cad. Nothing is committed. -->

## Findings: the second look runs at once

**Verdict.** One press on "ask for a second look" now writes the request and starts a headless Claude Code run on this laptop. The page shows what Claude says and does as it happens, with a cancel. The verdict and its note then stand in the Judge panel. A real run on the owner's own clip took 57.3 s and gave NOT READY with a report and five crop sheets.

**Asked of the main thread:**
1. Write the sentence for `AGENTS.md` (below) and sync the documents listed further down.
2. Tell the owner to start his studio again. At 01:16 no server ran on 8380: his process 24353 had ended. The terminal it ran in (ttys002) holds a new login shell from 00:46:09, and my first `kill` came at 00:48, so I did not end it. `studio.lock` still names that process. The next start loads this uncommitted code.
3. Decide whether he should know that his organisation's managed hooks also run inside this child (see "The settings trial").

| Name | What it is |
|---|---|
| the script | `scripts/research/second_look.py`, the process the studio starts |
| the child | the `claude -p` program the script starts; the only process that opens a connection |
| the brief | `scripts/research/second_look_brief.md`, the text the child gets on stdin |
| the work folder | `answers/<request>/` in the job, the one place the child may write |
| the fake | `studio/tests/fakes/claude.py`, which plays the child in the tests |

### Key facts

- **The stage.** `look`, "a second look by Claude", is a shared stage in no flow's list. Its knobs are `request` and `model` (`claude-opus-5-6`, or `claude-sonnet-5-6`). Any other model is a 400. The loop's snapshot test is unedited and green.
- **The answer counts only when it is sound.** Claude writes a draft into the work folder. The script checks it against the request: every clip, one of the three verdicts, the md5 that was asked about, and every key the request's shape names. Then it hard-links the draft to `answers/<request>.json`. A cut, wrong or half-written answer therefore never reads as answered, also after a restart.
- **The request file stays the second way.** A session can still answer it. If one does so during a run, its answer stands and the run fails with that reason.
- **The page works under a server started before this change.** I served the new page from the Python of commit 1105cad. It keeps "send the request" and the old sentence, and names the reason: "This page is newer than the studio that serves it: start the studio again."
- **His job as it stands now.** Its round 1 waits for a grade and his request of 00:02 is open. The bar says "Grade round 1." first, so the start stands on the request's own row in the Judge panel: "start it now", or "try again" after a run that stopped. I drove that state: started, failed, tried again, cancelled, answered.

### The exact command

The studio runs this, recorded in `stage.json` (paths under the repo root):

```
.venv/bin/python scripts/research/second_look.py --request <job>/requests/skeptic_<stamp>.json
  --out <job>/answers/skeptic_<stamp>.json --claude /Users/yevhens/.local/bin/claude --model claude-opus-5-6
```

The script starts the child in the work folder with the brief on stdin. `--print-command` added to the line above prints this argv and starts nothing.

```
claude -p --model claude-opus-5-6 --output-format stream-json --verbose --safe-mode --setting-sources ""
  --strict-mcp-config --no-session-persistence --permission-mode dontAsk --tools Read,Write,Edit,Bash
  --settings '<JSON>' --allowedTools 'Read(//<request>)' 'Read(//<clip folder>/**)' 'Edit(//<work folder>/**)'
  'Bash(<root>/.venv/bin/python *)'
```

| Flag | Why |
|---|---|
| `--output-format stream-json --verbose` | one event a line as it happens; the script turns each into a plain line |
| `--safe-mode` | no `CLAUDE.md`, project or user hook, skill, plugin, MCP server or memory; his account sign-in still works, which `--bare` would not allow |
| `--setting-sources ""` | his own and the project's settings allow `git`, `make` and edits under `scripts/` and `studio/`; those rules would widen the child's |
| `--strict-mcp-config` | no MCP server from any file |
| `--no-session-persistence` | no session file with his frames, no entry in his resume list |
| `--permission-mode dontAsk` | what no rule allows is refused, so no question can block the run |
| `--tools`, `--allowedTools` | four tools; reads of the request and the clips' folders; writes in the work folder; the main venv's python |
| `--settings` | hooks, memory and the git snapshot off; the sandbox on, with no network, writes in the work folder and reads of his home folder closed except the paths above |

The sandbox does the real narrowing, because python can write and connect anywhere. The run stops at the start if the sandbox is unavailable. The script also drops the variables of a surrounding Claude Code session and stops a run after 30 minutes (my choice).

### The settings trial, and the proof that the ritual did not run

One run at 00:32 with a synthetic 10-frame clip: 26 s, $0.20 at list price. Record: `look_probe/` beside this report (`stream.jsonl`, `debug.log`, `probe.py`).

| Attempt | Outcome |
|---|---|
| Write tool and python in the work folder; read the clip, the request, a crop | worked |
| python writes a file outside the work folder | refused by the sandbox; no file exists |
| python reads `AGENTS.md` | refused by the sandbox |
| python opens `https://example.com` | refused by the sandbox's proxy (403) |
| `git status`; Read on `AGENTS.md`; Write outside the folder | refused by the permission mode |

I ran the trial with `--include-hook-events` and a debug log. The stream holds 24 finished hooks, so the probe can see hooks. The one SessionStart hook is `/Library/Application Support/BayCollector/bay-enforcer`, with empty output. `.claude/hooks/session-start.sh` appears in neither file. The init event lists 0 MCP servers and the tools Bash, Edit, Read, Write. The child had seen a git status snapshot, so I added `includeGitInstructions: false` after the trial; its effect is a gap below.

The organisation's managed hooks run in this child as in every session of his: BayCollector on each tool call, Pitwall on the prompt. The documentation of `--safe-mode` says managed hooks stay on. I did not look into what they collect.

### The real runs (two of the three allowed)

| | Run 1, 00:57 | Run 2, 01:05 |
|---|---|---|
| Purpose | the whole way, through the served page | a restart of the studio in the middle, then a cancel |
| Clip | `snap-morph_1p5s`, 45 frames, 1920x1440, his job of 23:59 on a clone | the same |
| Result | NOT READY, exit 0, 57.3 s, 15 turns, $0.41 at list price | re-attached after the restart, cancelled at 19 s, no process left |

Run 1's note: "Your middle group doesn't go to the lounge: from about 0.7 to 1.3 seconds both groups show through each other, with faces lying over bare chests and cushions." I opened its crop sheet `people_mid.jpg`: both groups are see-through at frames 26, 30 and 34. The answer, the report, the crops and the log are in `look_probe/real_run_1/`.

The transcript of run 1, whole (23 lines; the brief asked for the first 30):

```
Claude gets the request and the frames of snap-morph_1p5s. It writes in answers/skeptic_20261227-005711/ only.
Claude Code 2.1.358 starts with claude-opus-5-6, signed in with your account.
I'll read your request first.
> reads requests/skeptic_20261227-005711.json
> writes look.py
You want the people in the middle of the first photo to become the people in the lounge. I'm counting the frames and laying the whole clip out on one sheet.
> runs: Measure the clip and build an overview sheet
The first half barely moves, then every frame from 16 on changes a lot. I'm opening the sheet to see why.
> looks at sheet.jpg
> reads snap-morph_1p5s/report.json
You can already see both photos at once through the middle. I'm cutting the people out at full size across the change.
> writes crops.py
> runs: Cut full-size crops and measure motion between frames
The picture stands still for the first half second, then starts at once and runs at an even speed to the end. Now the people up close.
> looks at people_mid.jpg
> looks at faces_mid.jpg
> looks at full_22_30.jpg
> looks at ends.jpg
> looks at sides.jpg
What I've seen is enough: the people fade into the lounge and don't travel there. I'm writing the report first, then the answer.
> writes report.md
> writes answer.json
NOT READY: the clip starts and ends clean, but your middle group fades into the lounge people instead of going to them, and for about half a second both groups show through each other.
```

Two more lines follow in the log: the time with the cost, and the verdict with its note.

While run 1 worked, the bar read "Claude is looking at snap-morph_1p5s. 9 s" with the newest line under it. The panel's transcript grew beside the form, and the only button was "cancel". Pictures in `../look_shots/`: `real_1_running_1440`, `real_2_running_1440`, `real_9_done_1440`, `real2_after_restart_1440`, `real2_cancelled_1440`.

### The page, driven with real clicks on the clone (the fake as the child)

- One press from the render stage sent the request and the run, in that order, and opened the Judge panel. The align, loop and director flows did the same from their forms.
- A brief typed while the transcript grew kept its field, its text and its focus. The verdict that came meanwhile was drawn once the field was left. Before this change such a redraw was dropped (`strip.js:24-27`).
- A failed run shows its cause in the bar and in the transcript, with "try again". A cancelled one offers "look again".
- Without a `claude` program the old sentence stays, with the reason.
- The detector found three faults of mine first: the transcript as a framed box inside a framed part, a clip's name three times in one part, and "failed" three times in one part. On the final page it reports 0 findings in 15 scans: a run in progress, failed, cancelled, finished, and finished with the transcript open, each at 2560x1440, 1440x900 and 1280x800. The other three flows gave 0 at 1440x900 before the last edit.

### Gates and tests

On the final tree, under `caffeinate -i`: `make -C studio qa` exit 0 with 783 unit tests (752 before), 3 import contracts kept; `make -C studio test` exit 0 with 822 tests (789 before). `make acceptance` was not run, as the brief says.


- New: `test_look.py` (27 tests), `integration/test_claude_help.py` (2: the real `claude --help` names every flag and value of the argv) and four tests in `test_page.py`. No test starts a real run.
- Pins moved on purpose: `test_flows.py` (the stage names and the shared table), `test_views.py` (the keys `look` and `shared`), `test_server.py` (the script list), and the loop's hint digest in `test_registry.py` for two reworded rows.
- Ten mutations, applied on a copy of the package, each turned its test red, and each test was green again after the restore:

| Mutation | Red test |
|---|---|
| the check of the verdict's word dropped | `test_a_run_without_a_sound_answer_fails_and_says_why` |
| the child not ended before the script | `test_a_cancel_ends_the_script_and_its_child` |
| an answer that a session wrote replaced | `test_a_session_that_answers_meanwhile_keeps_its_answer` |
| `--safe-mode` dropped | `test_the_child_is_as_narrow_as_the_trial_proved` |
| an earlier attempt's draft kept | `test_an_earlier_attempts_draft_never_answers_for_a_later_one` |
| the draft written beside the final answers | `test_a_run_answers_the_request` |
| `stage_def` without the shared stages | `test_the_look_is_a_shared_stage_that_no_flow_lists` |
| `superseded` always false | `test_a_request_that_a_later_answer_covers_waits_for_nothing` |
| the request written and the run not started | `test_every_way_to_ask_for_a_second_look_starts_it_at_once` |
| a change that came while typing marked as drawn | `test_the_transcript_grows_beside_the_form_without_drawing_it_again` |

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `scripts/research/second_look.py:128` | `claude_command` | the argv of the child, a reason at each flag |
| `scripts/research/second_look.py:193` | `run_claude` | the child, its time limit, its end before the script's |
| `scripts/research/second_look.py:354` | `check`, `place` (383) | the draft against the request, then the answer in one step |
| `scripts/research/second_look_brief.md` | | what the child is told: the checks, the verdicts, the shape |
| `studio/src/reveal_studio/registry/common.py:34` | `LOOK_STAGE`, `OFF_STRIP` (60) | the stage, and the table of shared stages no flow lists |
| `studio/src/reveal_studio/runner/argv_common.py:58` | `argv_look`, `no_claude` (48) | the script's argv, the refusals, why no run can start |
| `studio/src/reveal_studio/config.py:152` | `_claude` | the program from `REVEAL_STUDIO_CLAUDE` or the PATH |
| `studio/src/reveal_studio/views/look.py` | `look_view` | the job view's key `look` |
| `studio/src/reveal_studio/jobs/candidates.py:262` | `superseded` | an open request that a later answer covers waits for nothing |
| `studio/src/reveal_studio/web/js/look.js` | `askLook`, `lookRow`, `drawLook` | the press, the bar's rows, the transcript |

### The sentence for AGENTS.md

To follow "The studio's server binds 127.0.0.1 only, opens no connection":

> One stage's child does open one, on the owner's press only (his order of 2026-12-27): `look` runs `scripts/research/second_look.py`, which starts the `claude` program, and the frames of the clips its request names go to Anthropic through the account that program is signed in with.

### Documents to sync

- `.claude/claude-docs/STUDIO.md`: sections 2 and 5 say a session answers the skeptic; section 13 gains a dated paragraph.
- `studio/ARCHITECTURE.md`: `views/look`, `look.js` (16 scripts now), the fake (seven now), the script list, the argv table, `Settings`, the constraint "opens no outbound connection", the counts.
- `studio/README.md` (line 97's table): `REVEAL_STUDIO_CLAUDE`. `studio/GUIDE.md` line 74: one press, and what the page shows.
- `.claude/conventions/contracts.md` lines 65 to 74: the stage `look`, the view keys `look` and `shared`, the request rows' `superseded` and `looking`, the environment name. `.claude/conventions/studio.md`: the layout, the forbidden import `second_look`.
- `.claude/skills/reveal/references/loops.md` section 10: the brief holds the checks of its section 2 step 4 and the bars of its section 6, so a change there is a change in the brief.

### Constraints discovered

- The loop's skeptic sentence ("an Opus 5.5 subagent") is pinned by the snapshot test, so it stands in the registry. Where a run can start, the page shows the stage `look`'s sentence in that tile's hint instead. The pair's sentence is reworded.
- **What the sandbox closes, and what it leaves open.** Reads are closed under his home folder, except the request, the clips' folders, the work folder and the main venv. The repo and his photographs lie there. Outside the home folder the child's python can still read, for example `/Volumes` and `/private/tmp`, and what it prints reaches Anthropic. It can also write in Claude Code's temporary folder (`/tmp/claude-<uid>`) and a few folders its documentation names. The brief tells it to read only the request and the clips' folders.
- After a restart, a run that failed reads "refused" with its `FAILED:` line, by the Runner's existing rule. The bar treats both alike.
- **Revert:** the commit. Without a `claude` program, or with `REVEAL_STUDIO_CLAUDE` set to a path that does not exist, the page behaves as before.

### Confidence: 90%

Tier: real-pair-VERIFIED for the pair flow, one clip. The other three flows ran with the fake as the child.

### Gaps

- Whether `includeGitInstructions: false` keeps the branch, the changed files and the last commit messages out of the child is UNVERIFIED: I kept no raw stream of the real runs. The key is documented and a test pins it.
- No real run on a loop, an align comparison or a director clip, and none with several clips or with `claude-sonnet-5-6`.
- How long and how costly a run on a long full-size clip gets is UNVERIFIED. The brief asks for about 10 minutes and 30 tool calls; only the 30-minute stop is enforced, and nothing caps the cost.
- The real behaviour when his plan's limit is reached or he is signed out is UNVERIFIED; the fake plays the signed-out case.
- The report opens as plain text in a new tab. The crops it names lie beside it in the job folder and the page does not show them.
- `scripts/session_sweep.sh` does not list a running second look (not my file).
- I ran a bare `uv run` in `studio/` once, against the session's rule. It failed on the network. `uv.lock` is unchanged: last written Dec 26 12:53, no mirror host in it, no diff.
- State left behind: my server (8493), my Chrome (9493) and the clone with its copies of his photographs are gone. `look_probe/real_run_1/` and `../look_shots/` keep crops and pictures of his clip; both are gitignored. The sweep still lists a Chrome on port 9222, started 00:52 from the owner's terminal, not by me.
- Tool failures: the first drive failed on Node 20's missing WebSocket; it ran with `--experimental-websocket`.
