# The records round of 2026-12-27: common part for the two documentation agents

Repo: /Users/yevhens/Projects/personal/reveal-1.5.0. Read `AGENTS.md`, `.claude/rules/prose.md`, then load the
`no-slop` skill with the Skill tool: every text you write passes its pass before it is saved (the first sentence is the
result; numbers and sources; plain words; no coined names; a referent introduced by its full name; lists of at most
five unranked items; nothing cut that is a risk, a failure or a skipped step). Then the design note
`.claude/claude-docs/research/2026-12-27/e_design.md`, DECISIONS 2026-12-27 (the third and fourth lines, at the end of
`.claude/claude-docs/DECISIONS.md`; read the file paged, its lines are long) and the builders' reports in
`.claude/claude-docs/research/2026-12-27/agents/` (`e_*.md`): each has "Contracts as built", "what is not done" and the
documents it says need a line. The worked examples of this round are yesterday's:
`.claude/claude-docs/research/2026-12-26/c_docsync_studio.md` and `c_docsync_tool.md`.

## State you document
Commit a337c86 on `main` (waves 1 and 2 of the editor; `git diff 89ac2fc..a337c86 --stat`), plus the sequence flow
that stands uncommitted in the tree (`e_b5b_sequence_flow.md`; a second agent verifies it now, `e_b5c_sequence_verify.md`
when it exists). A fix round starts after you (three fixers; their briefs are `briefs/fx_*.md` in the agents folder):
write what IS, mark with the date and the commit what you describe, and say "the fix round of 2026-12-27 evening
changes this" where a brief of that round names the thing; the main thread adds the amendment after it.

## Rules
- You edit ONLY the documents your brief names. No code, no test, no hint table. No `git stash`, `checkout`, `reset`,
  `commit`. Other agents edit code in the same tree: do not run `make -C studio qa` or any test suite (the prose check
  of that gate runs later by the main thread); run the no-slop checker on each file yourself:
  `python3 -I .claude/skills/no-slop/scripts/slop-check.py --profile file <file>`.
- A document is amended in place with a dated paragraph or row; history is never rewritten ("supersede, don't
  accrete": no parallel second file). A count lives once and carries its date or its commit.
- Every fact is read from the code of the tree or from a report, with the place named; a fact you could not check is
  marked UNVERIFIED. The owner's words are copied character for character with their date.
- The owner has seen none of the build: no sentence says he accepted, liked or asked for a thing he did not.
- Your report: `.claude/claude-docs/research/2026-12-27/agents/<name in your brief>.md`: per document what you changed
  (sections, lines), what you left for the amendment after the fix round, what you could not verify. Final message to
  the main thread: at most 150 words.
