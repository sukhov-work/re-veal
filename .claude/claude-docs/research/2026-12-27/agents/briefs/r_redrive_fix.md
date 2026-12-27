# Brief: the second drive, after the fix round (an agent that built none of it checks the fixes by its own clicks)

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/r_common.md` and follow it, with these differences:
the commit is 7deae1e (the fix round), its frozen worktree is `/private/tmp/claude-501/s/737861590267/scratchpad/wt_fix`
(serve the page from it as that file says, with that path in `PYTHONPATH`), and start your server with the environment
variable `REVEAL_STUDIO_DRIVE=1`, so every job you make is put away from the owner's list. Your name for scratch and
pictures folders: `redrive`. Your report: `.claude/claude-docs/research/2026-12-27/agents/e_redrive_fix.md`, in the
shape of `.claude/claude-docs/research/2026-12-26/c_redrive.md`: each check PASS or FAIL with the observed value, and
"not driven" with its reason where you could not.

## Why
Three fixers closed the findings of three reviews and drove their own fixes. All session, an author's own drive has
missed defects that a second agent found. Nothing of the fix round counts until you have seen it. Read the findings in
their sources: `e_acceptance.md` (the first drive: its F1 to F12, called D1 to D12 in the fix briefs), `e_review_studio.md`
(F1 to F5, N1 to N5), `e_critique.md` (P1 findings 1 to 7), and the fixers' reports for what each says it did
(`e_fx_s_server.md`, `e_fx_a_bar_flows.md`, `e_fx_b_editor.md`). Budget: about 35 minutes; keep the order below and
write each result into the report as soon as it is driven.

## The checks, with real clicks on NEW jobs unless said
1. D8 / critique P1-1: a before and after of `match_4` (photos from `fixtures/`): change the frame ("Before keeps its
   frame"), the length by a drag and the shape; the field, the bar and the timeline show the new values; "save the
   clip"; the record's argv holds them. Then "save another" after a second change.
2. D9: a loop of the angel stills (`/Users/yevhens/Downloads/Telegram Desktop/angel-portrait`, read-only): delete a leg
   and the hold after it on the timeline, render; the job still opens after a reload, or the delete was refused in
   words.
3. D1 and D2: with a length change waiting, set a note on a marked frame and remove another mark: each lands on its
   own frame; a mark set on a leg's preview shows after a reload.
4. D5: on a pair of `mismatch_3`, a brush stroke on one person, then one "not this" stroke on his chest: the person
   keeps most of his region (quote the two shares).
5. The Fable review's F1, with the tests' FAKE `claude` program (builder B1's report says how a drive names it; never
   the real one): "let it improve the clip by itself" with 3 looks; stop your server after the first look; start it
   again; NO look starts by itself; the bar shows the paused rounds with what is left; a press goes on. Then the same
   with a second server on another port that only lists the jobs: it starts nothing.
6. F2: six presses on "render a 480 draft" within a second (script the clicks): one run starts, the others are refused
   in words; one folder, one process.
7. The bar in all five flows after a finished clip: "download the clip" gives the file of the clip on screen; "keep
   this one"; the director's button carries its price; on an older clip the bar says so and offers "go on from this
   clip". In the strip view the review page, the grade form and the request for a second look are still reachable by
   their own buttons (press each up to the point before a paid run).
8. Never-delete, by reading the code of the worktree and one probe: the clearing of old previews
   (`jobs/takes.py` or where FX-S put it) never removes a kept clip, a part he asked for, a draft that holds a verdict,
   a round's clip or a full render. Make seven previews on one pair job, keep the second, and list what is on disk.
9. Plain names: no script key stands as a label in the settings of a pair, a loop's leg, a directed clip's beat and a
   before and after (crawl the labels and list any key you find).
10. Two unrelated photos (`mismatch_5` from `fixtures/`): from the start screen to a clip or to one question; count the
    stops and quote each sentence he meets. No paid press.
11. A job made before today (one of `benchmarks/runs/2026-12-26/studio/`, opened read-only: press nothing that writes)
    opens in the editor and in the strip view with no console error. Never open `pair_mismatch_3_20261226-235929`
    for more than a look, and never the job `loop_angel_20261227-185750`.
12. The console after each drive: quote every error.

Count PASS, FAIL and not driven. Every FAIL has its steps. Final message: at most 200 words, the verdict first.
