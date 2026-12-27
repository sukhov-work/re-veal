# Brief: the acceptance drive of the editor build (section 11 of the design note, real clicks, nothing assumed)

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/r_common.md` and follow it. Your report:
`e_acceptance.md`. The shape to follow: `.claude/claude-docs/research/2026-12-26/c_redrive.md` (each check PASS or FAIL
with the observed value).

## The checks (design note section 11, plus what the builders left undriven)
Drive each with real pointer and key events in your headless Chrome against the frozen server, on NEW jobs, and quote
what you observed (a value from the page, a record's line, a file's md5). A check you cannot drive is "not driven", with
the reason, never PASS.
1. Old jobs: a job made before 2026-12-27 (one per flow, under `benchmarks/runs/2026-12-26/studio/`) opens in the editor
   and in the strip view; a2 renders to c302623f293eacd069218fd7518e0967 through the page (the strip view's own
   buttons, on a new loop job of the angel stills with the recorded lock windows of `STUDIO.md` section 9, row A1).
2. Reload: a drag on the timeline, a moved slider, a curve point and a mark each survive a reload of the tab.
3. Apply: on a job that holds proposals (builder B1's drive jobs, `e_b1_director.md`; or post an answer file by hand in
   the answer's own format on a job of yours and say so), "apply and render a draft" ends in a new draft whose record
   holds the new value; a proposal with a value out of range is shown as refused with its reason; "apply only" leaves a
   pending change that the bar offers to render; "dismiss".
4. First cut: from the start screen (the dialog played by the fake, `e_s1_file_dialog.md` section 6) a matched pair
   that no recipe row cites, the angel stills as a loop, and a before and after each reach their first result with no
   typed value, and the bar names the recipe with its numbers; two photos that share no geometry stop with the
   sentence and its two buttons; "keep this one" writes a picks file.
5. Chain and restart: stop your server in the middle of a first cut and start it again: the chain ends `done` or
   `failed` with a reason, never `running`.
6. One screen: at 1440×900 and 1280×800 the picture, the timeline and the step series show without a scroll, in the
   editor of one job per flow, with the marking mode on and with the director's tab open (measure with
   `getBoundingClientRect`).
7. Marks: a brush stroke on a person gives a region in under 2 s; "not this" cuts it; one colour on both photos of a
   pair gives matched points in the next draft's record; one colour on two stills of a loop gives `leg_anchors`; "the
   subject" on a before-and-after feeds the surface fit of `wall_1`; "make a directed clip from these marks" on two
   photos that share no geometry ends in a draft (look at its montage and say what you see).
8. Live previews: a moved slider on a pair, a changed `n` on a loop's leg, a moved beat on a directed clip each show
   their effect with no other press; a second move before the first preview started cancels it; a preview never
   becomes the bar's "newest draft" and never shows on the review page.
9. Undriven by the builders (their reports' "not done"): "ask for a second look" from the editor with the request file
   as the result and NO run started (the fake `claude` or none: say which); the align flow's radio buttons in the
   editor; the keyboard on the timeline (arrows, space, `[`, `]`, Delete, Cmd-Z); "go on from this clip"; redo; zoom;
   the strip view's panels of one job per flow after an edit made in the editor.
10. Every control of the editor and of the start screen pressed once: the list of presses with their results, and each
    control that did nothing or threw (read the console after each drive).

Count: PASS, FAIL, not driven. Every FAIL has its steps to repeat it.
