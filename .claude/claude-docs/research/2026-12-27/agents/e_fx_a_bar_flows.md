---
reader: the main thread, then the records round and the next session; none saw this work
shape: report
date: 2026-12-27
---
# FX-A: the fix round on the bar, the flows' pages, the start screen and the sentences

**State at 20:20: no edit in the tree yet.** The tree is closed until the main thread commits it. The table names each
finding, the place of its fix and its state.

Short forms: D1 to D12 are the drive's findings (`e_acceptance.md`, F1 to F12 there). C1 to C31 are the critique's
(`e_critique.md`). U is a row of `_followups.md`. Paths are under `studio/src/reveal_studio/`; a script without a folder is
in `web/js/`.

## Findings, in the brief's order

State is `open`, `fixed` (with the test or the drive), `not a defect` or `left` (with the reason).

| # | What | Place of the fix | State |
|---|---|---|---|
| C1, D8 | a before and after stores a changed frame, length or shape, shows the old value and saves with it | `align.js` `alVal`: the waiting change before the last run's value; `alMode` the same for the match | open |
| C1, the other forms | the same read in `finish`, `measure`, the pair's and the director's forms | `alVal` serves the first two; `pair` reads `knobNow`; `director.js` `dSt` is filled by `changes.js` | open |
| B5c | a press on a button is lost when it leaves a changed field | `align.js` `alWireSettings`, `director.js` `dWireSettings`, `dWireSet`: through `sqPost`; the pair's and the loop's rows are `inspector.js` (FX-B) | open |
| C2 | "render full" renders another clip than the one on screen | `next.js` `clipRow`, used by the loop, the pair and the directed clip | open |
| C3 | a finished clip leads into second look, page and grade; his own job opens on "Grade round 1." | `next.js` `reviewRow` leaves the bar; `clipRow` offers the file, "keep this one", "ask the director" | open |
| C5, D4 | a stop of the first cut goes on asking when a newer clip stands there, or a later run of that step succeeded | `next.js` `nextRow` | open |
| C13 | after a card's "apply" the bar names a recipe | `next.js` `cutRow`: the card's title (the server's `card`) | open |
| C22 | settings and a timeline beside "share no geometry" | `editor.js`, `timeline.js`: FX-B has taken it | FX-B |
| ruling 1 | a paused chain and its press | `next.js` `pausedRow`, `POST …/chain/resume` | open |
| ruling 10 | no price on "ask for a second look", "start it now", "let the director plan it" | `look.js`, `next.js`, `align.js` | open |
| D6 | without the `claude` program the editor's "ask for a second look…" leads to disabled buttons | `look.js` `drawDirect`: the tab sends the request | open |
| two controls | "change the settings" in the bar beside the open settings | `pair.js`, `director.js`: gone from the bar | open |
| C4, ruling 7 | three stops for two unrelated photos; facts nobody measured; another recipe's advice after a refusal | `next.js` `takeTechnique`, `drawRecipe`, `markRow`; `registry/hints_start.py` `need.*` | open |
| U-17 | marks that decide no plan leave the way on as a second button | `next.js` `markRow`: "let the director plan it from these marks" in amber | open |
| U-16 | a directed clip without a generated still is a double exposure for a while, and nothing says so | `next.js` `clipRow` with the server's `no_still` | open |
| D10 | "One person changes places" is offered on two stills, then refused | `next.js`: a chip that needs marks opens the marks | open |
| D11 | after "discard" the bar names the discarded recipe | FX-S (`choice.json`); the page reads the choice again | open |
| D7 (F7) | the bar asks for marks beside a finished plan of the director | `director.js` `dNoPlan` | open |
| D12 | a tick box in the directed clip's settings unticks itself | `director.js` `dRows` | open |
| D9, the page's part | a job that cannot be read shows the start screen without a word | `core.js` `api`, `rail.js` `goJob`; the server's `broken` in the bar | open |
| C18 | a chip press renders nothing; "you accepted none of them as it was" | `next.js` `takeTechnique`; `registry/hints_start.py` | open |
| C9, the page's part | the recipe's line comes and goes and moves the picture | `next.js`: the line leaves the bar for the right panel, but for a stop | open |
| C7, the sentences | hints that quote the command line | `registry/pair.py`, `registry/hints*.py` | open |
| C17, the strip's plot | a red bar with nothing past it | `pair.js` `pairPlots` | open |
| C19 | "mark" names two things | `registry/hints*.py` (the buttons are FX-B's) | open |
| C24 | the form keeps the last job's name | `home.js` `makeJob` | open |
| C26 | every loop suggests "the couch texture under the breath" | `panels.js`, `pair.js` | open |
| C27 | "You edit another plan" on a transition | `editor.js`: FX-B | FX-B |
| U-1 | sentences that say a full render waits for a grade | `registry/hints.py`, `hints_pair.py`, `hints_director.py`, `hints_shell.py`, `loop.py` and its snapshot; `next.js` `postRun` | open |
| B2b | sentences its change made untrue, and six rows without a control | `registry/hints_shell.py`, `hints_align.py`, `hints_pair.py`, `align.py`; `runner/argv_pair.py:3` is FX-S's | open |
| C11, ruling 8 | 86 rows without a picture, twice; nothing puts a job away | `rail.js`, `home.js`, `web/css/shell.css`, `index.html` | open |
| C14 | the director's tab holds the cards of every clip, amber on a clip that is not on screen | `look.js` `propCards` | open |
| small (drive, 7) | the surface fit holds and the line under the bar still speaks of the strict match | `next.js` `drawRecipe` | open |
| README | "four flows"; no row for `REVEAL_STUDIO_DIALOG` | `studio/README.md` | open |
| unpressed (drive, 10) | the pair form's list, the name of a before and after, "render a 480 draft" of a directed clip, the words on a before and after, "stop", "cancel", "draw the outline…", "mark a box", "open it only", "open that job" | pressed once in my drive | open |

## Contracts I give (for FX-B; planned at 20:22, each turns to BUILT)

| # | What | Shape | State |
|---|---|---|---|
| 1 | whether a stop asks | `cutAsks(v)` in `next.js`: true while a first cut's stop asks something and the job has no clip. C22 (the settings and the timeline beside a stop) is FX-B's; call it as `typeof cutAsks==='function'&&cutAsks(v)` | planned |
| 2 | the bar's height (C9) | the recipe's line stays in the bar and no longer comes and goes: while there is a clip, `drawRecipe` keeps the line through a preview, a run and a new reading of the choice. So the bar has one height for a job with a recipe and one for a job without. FX-B needs no change for it; a fixed height in CSS would cut a stop's sentences (`.next.asks`) | planned |
| 3 | marks that decide no plan (U-17) | nothing to change in `marks.js`: `markRow` in `next.js` reads the row with `mk:true` and `MK.bar.undecided`, puts "let the director plan it from these marks" in amber and says what the pressed recipe still needs. Please keep those two names. `pressNext` calls `mkAsk()` at its end, so the stop's sentence goes as soon as the tools open | planned |
| 4 | the lost press (B5c) | `sqPost(fn)` of `sequence.js` is general. `align.js` and `director.js` use it as `sqPost(()=>{…;return workSync();})`. The pair's and the loop's rows (`inspector.js` `wireKnobs` `set`, the plan editor's fields) are FX-B's the same way | planned |
| 5 | keeping a clip | `keepClip(c)` in `next.js` posts and says "Kept"; `edKeep` can call it, so both presses say one text | planned |
| 6 | for FX-B to do | the "mp4" link over the picture ("download the clip" stands in the bar in every flow); C27, `edOther`: "other settings" where the flow has no plan | FX-B |

## Tests and their mutations
None yet.

## Driven
Nothing yet.

## Not done
All rows above.

## Processes and jobs
None started.
