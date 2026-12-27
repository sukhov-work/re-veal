# Shared context for every sub-agent of 2026-12-27 (the studio's editor session)

Repo: /Users/yevhens/Projects/personal/reveal-1.5.0. Read `AGENTS.md` and `.claude/skills/reveal/SKILL.md` first
(the work skill: evidence discipline, the agent output contract, the three discipline lines). For studio work also
`.claude/conventions/studio.md` and `.claude/skills/reveal/references/studio.md`.

## The owner's order of today (verbatim excerpts; "he" is the owner, the only user of the studio)
"I have tested latest changes in studio, to be honest for now this feels not like a studio or any finished tool to
conveniently modify and work on transitions but just very complex metadata viewer and previewer of out older way of
work via terninal and claude code. Skeptic works but i see that it is read only, so its output is notreally useful. I
expected it to avtually suggest better params ( and i can apply them immediately ot relation and rended ( any kinds of
params , all knobs , transitions to any intermediate or e2e frame or the whole shift in technique to achieve better
results. See all previous sequences ( both matches , semi-matches and total mismatches) and what you did
programatically to achieve results that satisfied me, main idea of studio was to try and automate most of it and the
most abmigous/ unpredictable parts can still be handled with ai skeptic/director no just useless static reports. So go
through all our transition techniques that worked and which i picked for different sequences ,and make sure we
utilising all we can but in more ready to use and transparent (for end user ) form. Do not just rebuild same manual
flow that i could do via terminal claude code and page with results where i have to tediouslty rank each round this is
super tiresome and timeconsuming, this studio was intended to optimize and stremline that process , generalize any
useful techinques you developed and make a cool UX tool our of it ( keeping full ability to tweak results in
transparent way so i understand and see which tweak affects what and in general all UI and UX should be moer coherent
and all settings should have some visual indication/relation to pictures and workflows( where applicable) . Also the
timeline itself should be more interactive with ability to add/change properties and stuff for the frames, retime ,
etc ( think e.g final cut ) - make sure timeline really gives us control over clip(s) . Also there should be more
settings and they should provide more diret feedback of what they affect. Final separate feature- for transitions and
sequences - i want to be able to simply highlight relevant parts of the picture A/B (or all frames/ frame 1-2-5 etc)
( dynamic, on preview ,with different colors like magic selection in Photosho + rough raw paintbrush mark mode ( you
will infer targets from it + optional descriptio/frames feedback)) and you will use this info to actually build
transition and direct motion , preset , and other settings for best results, essentially instead of me describing yoou
on mismatches that pic A has people that have to transition in to people on pic B and wall has to become window pane
etc , this can be visually annotated. ... Also i should be able to join two vide clips there in the same manner ( to
have transition ) and have global timeline like in final cut/ after effects to work on sequence of images + videos"

## Rules for you
- Type: Research (read-only on the tree). Write ONLY your report file and probe files under
  `.claude/claude-docs/research/2026-12-27/agents/<your name>/`. No `git stash`, `checkout`, `reset`, `commit`.
- Never touch port 8380 or the process that serves it (the owner's own studio server). A server you start for a look
  runs on a free port with its own lock: `studio/.venv/bin/reveal-studio serve --port <free> --lock <tmp path> --no-browser`,
  and you stop it before you finish.
- Do NOT run `harness.py`, `transitions_harness.py`, `make -C studio qa|test|acceptance`: a watch chain runs them now.
- A compound shell command that holds `rm -rf` is refused: write into a new folder name instead.
- Evidence: cite `file:line`, a doc section, or command output for every load-bearing fact, or mark it UNVERIFIED.
  An owner's grade is quoted verbatim with its date and source. "Could work" is not a finding.
- Write the report file FIRST with its headings, then fill it as you go: a stopped agent's file must still be useful.
- Prose: the first sentence is the result; numbers, not adjectives; short plain sentences; lists and tables over
  paragraphs; no coined names for things that have a standard name.
- Final message to the main thread: at most 400 words. The five findings that most change the design, then the gaps.
  The detail lives in the report file.
