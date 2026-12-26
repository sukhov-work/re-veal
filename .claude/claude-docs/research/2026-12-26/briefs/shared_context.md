<!-- provenance: copied verbatim on 2026-12-26 from benchmarks/runs/2026-12-26/studio/agents/briefs/shared_context.md (gitignored); a brief the main thread of the 2026-12-26 session wrote for a subagent; its relative paths (../) read from the original folder -->

# Shared context for every subagent of the 2026-12-26 session (read this first, whole)

You work in `/Users/yevhens/Projects/personal/reveal-1.5.0` for the main thread of a Claude Code session. Before your task, read, in this order:
1. `AGENTS.md` (hard constraints, the no-regression roster, the permanently-out list).
2. `.claude/skills/reveal/SKILL.md` (the work skill: evidence discipline, the three discipline lines, the agent output contract, verification tiers). You follow it as a subagent: cite `file:line`, a doc section or command output for every claim, or mark it UNVERIFIED.
3. `.claude/conventions/studio.md` and `.claude/skills/reveal/references/studio.md` when your task touches the studio package under `studio/`.
4. `.claude/rules/prose.md`. Your report is dev-facing prose: before you finish, run the checker `python3 .claude/skills/no-slop/scripts/slop-check.py <your report>` (if the path differs, find `slop-check.py` under `.claude/skills/no-slop/`) and fix what it blocks. Plain statements, numbers instead of adjectives, the result first, lists of at most five items where prose allows.

## The session
- Owner order of 2026-12-26: build phase C of the studio (`.claude/claude-docs/STUDIO.md` section 9 row C and section 14), fix the leftovers of phase B, revamp the studio's UX and UI so it is intuitive and straightforward without losing a function, record the lessons of the last loop interludes, phase D only if it fits.
- Type and tier: Implement, Deep (a new studio flow; a slice of `reveal.py`).
- Design of record: `.claude/claude-docs/STUDIO.md`; as-built map `studio/ARCHITECTURE.md`; the wall pairs' method `.claude/claude-docs/research/2026-11-17/wall_method.md`; the handover `.claude/claude-docs/NEXT_SESSION_PROMPT.md`; the backlog `.claude/skills/reveal/references/tracked-backlog.md`.
- Gate baseline: `harness.py` 82/82, `transitions_harness.py` 54/54, both `check`s OK, `make -C studio test` 579 passed. Known red: `make -C studio qa` at `audit` (pip-audit against filelock 4.2.4, backlog T128; the main thread fixes it).
- Roster pair: `match_4` through `reveal.py align` gives 481 inliers, 0.79 px, confidence 94.

## Rules that bind you
- Never start a server on port 8380 (the owner's). A drive serves on a free port with its own lock: `studio/.venv/bin/reveal-studio serve --port <free> --lock <tmp path> --no-browser`. Stop what you started; kill nothing else.
- Never edit `reveal.py`, `transitions.py`, `harness.py`, `transitions_harness.py`, `models/`, `.claude/**` or any file your brief does not name as yours. A read-only track edits nothing but its own report.
- Never run `uv` bare in `studio/` (this laptop's shell exports a work mirror); use the `make -C studio <target>` targets.
- Every long command runs under `caffeinate -i` (the laptop sleeps on battery).
- `grep` in this shell is a function that skips gitignored files; use `/usr/bin/grep` to see them.
- No network calls except those your brief names. Never commit, never push.
- The owner's photographs under `fixtures/` and his folders are read, never written.
- Write your report to the path your brief names, in the agent output contract of the skill (`## Findings`, key facts with evidence, relevant artifacts as a table of `path:line | symbol | purpose`, constraints discovered, confidence, and a mandatory `Gaps` section naming what you could not determine and every tool failure). Your final message to the main thread is at most 25 lines: the verdict, the five facts that matter most, the gaps, the report path. The report holds the detail.
