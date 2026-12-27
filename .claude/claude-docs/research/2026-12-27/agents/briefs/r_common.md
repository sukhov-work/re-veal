# Common part of the three review briefs of 2026-12-27 (the Fable review, the critique, the cold drive)

Repo: /Users/yevhens/Projects/personal/reveal-1.5.0. Read `AGENTS.md`, `.claude/skills/reveal/SKILL.md` (your type is
Review; findings only, each with severity, anchor, impact, evidence, a specific fix, and how you verified it),
`.claude/skills/reveal/references/studio.md` (the routine you are a step of), `.claude/conventions/studio.md`, then the
design note `.claude/claude-docs/research/2026-12-27/e_design.md` and the builders' reports in
`.claude/claude-docs/research/2026-12-27/agents/` (`e_*.md`; ignore `*.replayed.md`). The owner's order of the day is
quoted in `_shared_context.md` there: he called the studio of this morning a "very complex metadata viewer and
previewer" and asked for a tool. What was built in answer: an editor view (picture, timeline, properties), pending
changes kept in the job folder, chains (a first cut from one press), recipes with their reasons, the director's
proposals with apply and rounds, marks painted on photos, a directed clip for any two photos, live previews, a speed
curve inside a loop's leg, a file dialog, a script that reads and joins clips.

## What you review
The commit named in your brief (`git log -1`), against 89ac2fc (`git diff 89ac2fc..<commit> --stat`). A frozen copy of
that commit is checked out at `/private/tmp/claude-501/s/737861590267/scratchpad/wt_review` (a detached worktree; read
it, never edit it). The live tree is being edited by one more builder (the sequence flow), so serve the FROZEN page:

```
cd /Users/yevhens/Projects/personal/reveal-1.5.0 && REVEAL_STUDIO_ROOT=$PWD \
  PYTHONPATH=/private/tmp/claude-501/s/737861590267/scratchpad/wt_review/studio/src \
  studio/.venv/bin/python -m reveal_studio serve --port <free, 8500-8599> --lock <a file in your own scratch folder> --no-browser
```

Check first that this serves the worktree's page (for example `curl -s http://127.0.0.1:<port>/static/js/editor.js | md5`
against the worktree's file); if the module cannot be started that way, read `studio/src/reveal_studio/cli.py` and
`__main__.py` in the worktree for the right call and say what you used. The research scripts and the data come from the
real root. Never use port 8380 or its lock (the owner's own server), never run `scripts/session_sweep.sh --stop`.

## Rules
- Read-only on the repo. You write your report, and files in your own scratch folder
  `/private/tmp/claude-501/s/737861590267/scratchpad/<your name>/` (no link into the repo). Jobs your drive makes land
  under `benchmarks/runs/2026-12-27/studio/`; name each in the report, with a prefix of your own in the job's name.
- A headless Chrome of your own (`--remote-debugging-port` in 9500-9599, its own `--user-data-dir` in your scratch
  folder), stopped by pid at the end with your server; name the pids.
- A press that starts a paid Claude run ("direct it", "let the director plan it", "let it improve the clip by itself")
  is NOT pressed, unless your brief allows a number of them.
- No picture of the owner's photos goes into a tracked folder: proof pictures under
  `benchmarks/runs/2026-12-27/studio/agents/pictures/<your name>/`, named in the report with a sentence each.
- Do not run `make -C studio qa`, `test` or `acceptance` (the main thread ran them on this commit; the counts are in
  your brief).
- Your report: `.claude/claude-docs/research/2026-12-27/agents/<name in your brief>.md`, written first with its
  headings and filled as you go. The first sentence is the verdict. Plain sentences, numbers, `file:line`. Load the
  `no-slop` skill with the Skill tool and run its pass on the report. Final message to the main thread: at most 250
  words, the verdict first, then the findings by severity as one line each.
