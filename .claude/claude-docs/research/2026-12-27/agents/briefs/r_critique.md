# Brief: the critique of the editor (impeccable's method, a cold start, the detector)

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/r_common.md` and follow it. Your report:
`e_critique.md`. The shape to follow and the score to compare with: `.claude/claude-docs/research/2026-12-26/c_ux_critique.md`
(22 of 40 on the morning of 2026-12-26, from a cold start) and `c_critique_final.md` (27 of 40 before that day's fix
round). Method: the project's `impeccable` skill (`.claude/skills/impeccable/`, its `critique` reference; read
`PRODUCT.md` and `DESIGN.md` first; the detector is the owner's clone, the command is printed by
`make -C studio detector PORT=<port>`).

## The question
The owner said this morning: "this feels not like a studio or any finished tool to conveniently modify and work on
transitions but just very complex metadata viewer and previewer of out older way of work via terninal and claude
code." And: "all UI and UX should be moer coherent and all settings should have some visual indication/relation to
pictures and workflows"; "make sure timeline really gives us control over clip(s)"; "there should be more settings
and they should provide more diret feedback of what they affect". Does the page of this commit answer him? Where
does it still read as a viewer of a terminal workflow?

## What you do
1. Walk in cold, as he does: the start screen with all jobs on disk; make a transition from two photos (a matched pair
   from `fixtures/`, then two photos that share no geometry), a loop from the angel stills
   (`/Users/yevhens/Downloads/Telegram Desktop/angel-portrait`), a before and after. The file dialog cannot be driven:
   start the frozen server with the fake dialog as builder S1's report says (`e_s1_file_dialog.md`, section 6), and say so.
2. In the editor: change a setting and watch the live preview; drag a leg's end; drag a curve point; render a part;
   go on from an older clip; paint marks on both photos and "use the marks"; open the director's tab and read the
   cards of a job that has proposals (jobs of builder B1's drive hold them: `e_b1_director.md` names them); switch a
   technique from a recipe chip. Use the keyboard only for one whole pass.
3. Score the ten heuristics of the method out of 40 and compare with 27 and 22, row by row. Run the detector at
   2560×1440, 1440×900 and 1280×800 on the start screen and on the editor of one job per flow, with the marking mode on
   and with the director's tab open.
4. Findings, each P1, P2 or P3, with the place, what he meets, and a specific change. Look hardest at: what the first
   screen asks of him; whether the editor names its next step; what stands on screen that changes nothing; whether a
   setting says what it acts on before he moves it; whether the timeline reads as a timeline (thumbnails, time,
   selection, what is draggable); the words (every sentence in plain words, "you", no key names shown as labels where a
   word exists); the rail's list of jobs (it holds over a hundred jobs of today's drives: say what he needs there);
   where two controls do the same thing; where a control is dead or its result is silent.
5. One list at the end: the ten changes that would most move his verdict, in order.
