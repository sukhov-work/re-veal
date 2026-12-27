---
reader: the main thread, then the next session; none saw this session
shape: report
date: 2026-12-27
---
# DOC-3: the documents after the fix round, and the backlog

**The seven documents say what the fix round changed. The backlog holds 37 new rows, T184 to T220, and dated notes on 17 older ones.**
Written 22:01 to 22:06 on 2026-12-27, after the main thread's `make qa` had ended. I ran no test, no server and no page, and committed nothing.
The prose checker finds as many blocking faults in each file as before my edits.

| Asked of the main thread | Why |
|---|---|
| Write the DECISIONS line of the fix round | `STUDIO.md`, `ARCHITECTURE.md` and the backlog's head point to it. The gates of your run after `make qa` had not ended when I wrote, so I named only the 1,728 unit tests |
| Change a state word in the backlog where that line closes a row | T179 (the file dialog), T164 (clips as inputs) and T165 (marks become layers) are built. I left all three OPEN: a close cites a DECISIONS line, and he has seen none of them |
| Mend two words in `EXPLORATION_PLAN.md` | row UI4 and the log row of 2026-12-27 still call the sequence flow uncommitted. That file is outside my brief |
| Read the correction in row T194 | the fourth DECISIONS line of the day says that `match_3` gets no recipe. Two reports say it gets a flow morph he did not pick |

Words used here. A *look* is one run of the `claude` program. A *preview* is the small draft that a moved setting renders by itself. The
*fix round* is the work of the three builders FX-S, FX-A and FX-B on the evening of 2026-12-27.

## What changed

| Document | Where |
|---|---|
| `tracked-backlog.md` | the count line (220 rows, 165 open, counted by a script), 37 new rows, notes on T74, T154, T155, T158 to T166, T177 to T179, T181 and T182 |
| `.claude/conventions/contracts.md` | 28 places in the rows of routes, records, registry, candidates, job view, job list, command line and "The editor". The row "Planned by the fix round" became the row on a job put away |
| `.claude/conventions/studio.md` | the layout with "(F)", the copied help texts, the two rules on previews and paid runs, four new rules, the order of locks, two session rules, one pinned list |
| `studio/GUIDE.md` | every "(repair)" is gone; takes, dim settings, paused rounds, the price on each button, HEIC marks, the list of jobs, the keys of a pace's points; 147 lines |
| `.claude/claude-docs/STUDIO.md` | section 13, a new last part of 20 lines; dated notes in sections 2 to 5; section 9, row E and slice T164 |
| `DESIGN.md`, `PRODUCT.md` | the takes, the timeline, the right panel, the messages over the picture, the list of jobs; one sentence and one term |
| `studio/ARCHITECTURE.md` | the section "The fix round", rows of two new modules, the counts read at 21:58, two constraints that are no longer contested, the five defects |

The word "uncommitted" at the sequence flow became "commit f6071fc" in all of them.

## What I checked in the tree

- **Counts**, by a script that imports the package: 72 routes, 30 of them shared; 1,024 hint rows; 116 files and 30,472 lines.
- **T154**: the four hint rows still stand, and no script of the page names them. **T155**: two loop stages and the stored override line are left.
- **T177 and T178**: read in the source and still there. Neither was driven.
- **T158**: closed, and three of its four texts hold. The package's description lacks the sequence; that is in row T219.
- **The job list**: 222 jobs on disk, 26 put away, 22 joints' jobs, 174 in his list.
- **The GitHub runs**: a337c86 failed and f6071fc passed, with 13 tests skipped on the runner.

## What I could not verify

- The page. Its words are copied from the scripts and the hint tables.
- Numbers of drives and renders. They are the builders', with their reports named.
- The brief's "twelve tests skip" on GitHub: the log of f6071fc says 12 skipped while collecting and 13 in all.

## Found on the way

- The hint `preview.ready` says that a preview stands "in the list of clips over the picture". The takes stand under it now (row T220).
- `make -C studio acceptance` does not set `REVEAL_STUDIO_DRIVE`, so each run still puts nine jobs into his list (row T215).
- The job `loop_angel_20261227-185750`, which points at his own run folder, is not put away yet (row T216).

## Commands and processes

Only reads, the prose checker, `gh run list` and `gh run view`, and small scripts in
`/private/tmp/claude-501/s/737861590267/scratchpad/doc3/`. No process of mine is left.

No reader without the session's context read this report or the documents.

## For the owner

1. May `transitions.py` gain flags for five timing and edge settings (`warp_curve`, `mix_curve`, `mix_delay`, `portal_feather`, `style`; T197)? A transition's timeline cannot offer them today.
2. May the studio keep a child process alive between presses (T184, T193)? It would save about 2 s on each preview of a directed clip, and a
   better selection needs it.
3. May a click-to-segment model be fetched (SAM 2.1, T184), and may it run on the GPU? `AGENTS.md` rules the GPU out; on the CPU it takes
   about 1 s a photo.
4. Is there a clip from his phone, with sound or HDR, and a RAW photo to try (T185, T209)?
5. Do the managed hooks of his organisation inside a look matter to him (T180)?
