# The fix round of 2026-12-27 evening: common part for the three fixers (FX-S the server, FX-A the bar and the flows, FX-B the editor)

Read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` first and follow it (the rules for every builder of
today). Then the three reviews of commit a337c86, in `.claude/claude-docs/research/2026-12-27/agents/`:
`e_critique.md` (27 of 40; seven P1 findings, sixteen P2, eight P3, "two controls that do one thing", the ten changes
that would most move his verdict), `e_review_studio.md` (the Fable review: F1 major, F2 to F5 minor, N1 to N5),
`e_acceptance.md` (the drive with real clicks: its findings, named F1 to F12 there; to keep the two apart this brief
calls them D1 to D12; the table added at the end of this file lists them), and the main thread's follow-up list `_followups.md`. The design note is
`.claude/claude-docs/research/2026-12-27/e_design.md`; the builders' reports (`e_*.md`) hold the contracts as built.
Since a337c86 one more flow landed (the sequence flow, `e_b5b_sequence_flow.md`, verified in `e_b5c_sequence_verify.md`).

Every finding of those three reports that falls into your files is yours, whether this brief names it or not. Each ends
in one of three states in your report: fixed (with the test or the drive that shows it), not a defect (with the
evidence), or left (with the reason and a row for the backlog). Nothing is dropped silently.

## Rulings of the main thread for this round
1. A restart never resumes a paid step. A chain that was interrupted before a look ends as `paused`, with what is left
   ("2 looks left"), and goes on only by a press (`POST /api/jobs/<id>/chain/resume`). A server advances only a chain it
   started itself, or one whose owner process is gone and whose next step costs nothing. (`AGENTS.md`: a look runs "on
   the owner's press only".)
2. The server holds ceilings whatever a request says: 5 looks a chain, 5.00 dollars a run.
3. After a full render the bar offers the file: amber "download the clip", then "keep this one" and "ask the director,
   $1.00 at most". The review page and the grade form stay in the strip view and leave the bar. His words: "i have to
   tediouslty rank each round this is super tiresome".
4. The bar speaks of the clip on the screen. A stop of a first cut asks only while the job has no clip newer than it.
5. A setting is shown by its plain name (`registry/called.py`); its key stands in the hint.
6. A setting that cannot act on the present clip is dimmed with its reason; a preview that came out byte-equal says
   "This changed nothing in the picture."
7. A recipe's reason holds only what was measured; what nobody measured is asked as the recipe's own question.
8. A job can be put away and brought back. A job made by a drive of a session is marked as such when it is made and is
   put away from the start.
9. A preview draft is not a take: it leaves the list of clips when a newer one comes, unless he kept it, and the server
   keeps the five newest of a job on disk.
10. Money on every button that starts Claude: the words "$1.00 at most" (the present cap) stand on it.

## Contracts between the three fixers (FX-S builds the server side first and writes each as built into its report within 30 minutes)
| What | Server (FX-S) | Page |
|---|---|---|
| a paused chain | `chain.state` `paused`, `chain.left` `{looks: n}`, `POST .../chain/resume` | FX-A: the bar's row with its press |
| a job put away | a job row's keys `hidden`, `drive`, `thumb` (a picture's url or null), `kept` (the kept clip or null); `POST /api/jobs/<id>/hide` body `{hidden}`; `GET /api/jobs` leaves hidden rows out and `?all=1` holds them; a server started with the environment variable `REVEAL_STUDIO_DRIVE=1` marks every job it makes `drive` and hidden | FX-A: the rail and the start screen (kept and the five newest first, a thumbnail a row, "put away", "show the jobs put away") |
| takes | each candidate of the job view gains `thumb`, `kept`, `preview`, `what` (the changes of its record against the take before, in the words of `registry/called.py`: "the length 2 s → 4.5 s"), `no_still` (a directed clip whose plan holds `params.direct`) | FX-B: a row of takes with pictures in place of the list of names, the kept one starred; FX-A: the sentence on a `no_still` clip |
| a setting that cannot act | `registry/affects.py` rows gain a condition; the timeline route's `affects` table answers, per setting, `acts: {ok, why}` for the job's effective state | FX-B: dimmed, with the reason in place of "the whole clip" |
| an equal preview | the preview's answer holds `same: true` when the new clip's md5 equals the clip before | FX-B: the sentence |
| a recipe's question | each row of `GET .../choice` holds `measured` (clauses with numbers), `asks` (the question, or null), no clause without a measure | FX-A: the chip and the bar |
| a mark that took too much | the mark's answer holds `too_much: true` when the region is more than ten times its stroke | FX-B: the amber button held, "near the stroke" in that line |
| a camera's move | the timeline's model of a directed clip gains an item of kind `camera` over the frames where the plan moves the camera | FX-B: its bar |

## Rules for this round
- Three fixers work at once, each on its own files; a shared file is edit-only at a named place. A red in another
  fixer's file is named with the time, not fixed.
- No new feature beyond what a finding or a ruling asks. A fix that grows past about 60 lines of one file is described
  to the main thread by a message first.
- Every fix has a test that fails without it (a unit test for Python, a text test with its mutation for the page) or a
  drive with real clicks that shows the fault before and after; say which.
- Sentences on the page live in the hints tables and pass the prose test: "you", plain words, at most 40 words.
- No picture of the owner's photos in a tracked folder (`benchmarks/runs/2026-12-27/studio/agents/pictures/<your name>/`).
- Start your drive's server with `REVEAL_STUDIO_DRIVE=1` once FX-S has built it, so your jobs stay out of his list.
- Gates before you report: `make -C studio qa` and `make -C studio test`; a red from another fixer's half-saved file is
  rerun once after 5 minutes, then named. Do not run `make -C studio acceptance`.
- Your report: `.claude/claude-docs/research/2026-12-27/agents/<name in your brief>.md`, written first with one row per
  finding you own (its source, its state), filled as you go. Final message to the main thread: at most 250 words.

## Added 19:20: the drive's final list (`e_acceptance.md`: 36 lines PASS, 4 FAIL; twelve findings, F1 to F12 there, D1 to D12 here)
| # | Severity | What | Whose |
|---|---|---|---|
| D9 | critical | On a loop's timeline, a leg and the hold after it are deleted and a render follows: the job never opens again, with no message (NaN in the job's JSON) | FX-S: the strict check refuses a plan that cannot be rendered, and no view ever writes or serves NaN; a job with a broken record still opens and says which record is broken. FX-B: the timeline's delete of a leg takes its hold along or refuses in words |
| D8 | critical | A before and after stores a changed export setting, shows the old value and saves the next clip with it (`web/js/align.js:273`) | FX-A, its first item |
| D1 | high | With a length change waiting, a mark's note or removal lands on another frame, and a noted mark can be lost | FX-B with FX-S (which side is wrong) |
| D5 | high | One "not this" stroke cut a whole person from 2.6 % to 0.5 % of the photo | FX-S (`scripts/research/select_region.py`: a "not this" stroke cuts near the stroke, not the whole region), with a test on a synthetic picture |
| D4 | medium | After "run it again" succeeds, the bar still says the first cut stopped | FX-A (ruling 4) |
| D6 | medium | Without a `claude` program the editor's "ask for a second look…" is a dead end | FX-A |
| D10 | medium | "One person changes places" is offered on two stills, then refused | FX-S (the recipe's trigger) with FX-A (the chip) |
| D11 | medium | After "discard" the bar names the discarded recipe | FX-A |
| D2 | medium | A mark set on a preview is out of sight after a reload | FX-B |
| D3, D7, D12 | low | as the report states them | the owner of the file each names |

Two more facts from the drive, for all three fixers:
- Its server took over runs of three jobs it had not started (two `pair_restart_*` and `loop_angel_20261227-185736`).
  That is the Fable review's F1 seen in the wild: ruling 1 covers it, and FX-S's tests must hold the case of two live
  servers on one tree.
- Start NOTHING in the job `loop_angel_20261227-185750` under `benchmarks/runs/2026-12-27/studio/`: it adopted the
  owner's own run folder `benchmarks/runs/2026-11-04/.../angel`, and a run there writes into his folder. Do not open
  it in a drive, do not delete it, and make no new job by adopting one of his run folders: make new jobs from photos.
- 24 of 182 kinds of control stayed unpressed in the drive; its report lists them. The owner of each presses it once.
