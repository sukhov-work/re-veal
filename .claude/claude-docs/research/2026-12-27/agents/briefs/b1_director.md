# Brief B1: the director (proposals, apply, rounds)

You are builder B1 of the Reveal studio. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and follow it
exactly. Then the design note's sections 2, 3, 4 and 5, builder F1's report `e_f1_changes_chain.md` (heading "Contracts
as built": the routes you call), `e_seams.md` section 1 (the second look today, seam by seam, S1 to S7), and
`.claude/claude-docs/research/2026-12-26/c_second_look.md` (how the second look was built and tested, its sandbox, its
fake child). Your report: `.claude/claude-docs/research/2026-12-27/agents/e_b1_director.md`.

## Why
The owner: "Skeptic works but i see that it is read only, so its output is notreally useful. I expected it to avtually
suggest better params ( and i can apply them immediately ... and rended ( any kinds of params , all knobs , transitions
to any intermediate or e2e frame or the whole shift in technique". On his own job he wrote as the brief "people in the
middle of frame a go to people in lounge in frame B", got NOT READY, and no button could act on it (`e_seams.md` 1.4).

## What you build
1. **The request carries what can change** (`jobs/grades.py` `write_request`; builder F1 already added each clip's knobs
   and plan ref): add `targets`, the settings the director may change for this job's flow, each with key, type, range,
   choices, default, present value and its hint text. Sources: the stage knobs of the registry, `PLAN_SCHEMA` with
   `registry/ranges.py`, the director's `--set` rows (`registry/director.py`), the align fine-tune knobs. Add `rulings`
   (`registry/rulings.py`), `knowledge` (call `registry/knowledge.py` `knowledge_for(flow)` when that module exists;
   builder B2a writes it at the same time and it returns `{"recipes": [...], "faults": [...], "never": [...]}`; without
   it send empty lists), `marks` (call `jobs/marks.py` when it exists; builder B3 writes it; without it an empty list),
   and `caps`. Keep the request readable: one JSON file, the plan inline.
2. **Kinds.** `look` (today's, plus proposals) and `plan` (no clip yet: the director reads the photos or stills, the
   signals on disk and the marks, and answers with ONE proposal whose changes build the first plan or set the first
   knobs). `second_look.py:90` and `runner/argv_common.py:23` accept `skeptic` only today. A `plan` run gets its own
   brief file beside `second_look_brief.md`; both briefs state the shape of a change and of a proposal (design note
   section 2) with one worked example per target, the never-propose table, and this rule: propose only keys that the
   request lists under `targets`, with values inside their ranges, and say in `why` which frames show the fault.
3. **The answer and its check.** A top-level list `proposals` (at most five, the most useful first) beside the per-clip
   verdicts. The script checks the shape (`second_look.py:354-380` refuses a list today, measured in `e_seams.md` S3).
   The server checks every change again through `jobs/changes.py` and marks a proposal `refused` with the reason per
   change. Nothing is dropped silently.
4. **Proposals on the server**: `jobs/proposals.py`, `views/proposals.py`, `server/routes_proposals.py`.
   `GET /api/jobs/<id>/proposals` lists, newest first, the director's proposals (from the answers) and the proposals by
   rule (call `registry/faults.py` `rule_proposals(flow, signals)` when it exists; builder B2a writes it), each with
   `source` (`director` or `rule`), its state (`open`, `applied`, `dismissed`, `refused`, `stale` when a `from` no longer
   matches) and the clip it was written for. The state lives in `<job>/proposals.json`.
   `POST /api/jobs/<id>/proposals/<pid>/apply` body `{render: true|false}`: stores the changes as pending through F1's
   path with `by` and `proposal`, and with `render` starts `work/render` as the proposal asks (a draft, or the named
   loop steps alone). `POST .../dismiss`.
5. **Rounds.** The `improve` chain kind (F1 left the hook in `runner/chain.py`): apply the first open proposal, render a
   draft, write a new `look` request on that draft and run it; stop at READY, at the round cap, at the cost cap, or when
   no proposal is open. Every round's clip stays as a candidate. The chain's steps carry notes in plain words ("round 2:
   applied 'slow the first leg', rendered draft r2").
6. **Cost.** Read `claude --help` on this laptop for a budget or turn flag and use it (`tests/test_look.py:196` pins
   every flag of the child: move it). The cap (dollars per run, default 1.00; rounds, default 2) is in the request, in
   the record and on the button. Backlog T181 closes or narrows; say which.
7. **The page.** In `web/js/look.js` and the editor's "director" tab (builder F2 built the tab; read `e_f2_editor_view.md`
   for its mount point): his words field (keep), "direct it" (the one amber button of the tab: a `plan` run when the job
   has no clip, else a `look` run on the shown clip, draft or full), and each proposal as a card: the title, the why, each
   change as "what it is called on the page: from → to" (the hint's words, never a bare key), the frames as a link that
   moves the playhead, the source, the state. Buttons per card: "apply and render a draft", "apply only", "dismiss". A
   refused proposal shows its reason. A control "let it improve the clip by itself", with the two caps shown in its
   text, starts the `improve` chain. The transcript stays, folded. The Judge panel of the strip view shows the same
   cards.
8. **Texts.** `AGENTS.md`'s sentence on the second look, proposed in your report (do not edit `AGENTS.md`): one press
   may now start several runs under the caps, and the request holds the job's settings and the marks' overlays.

## You own
`scripts/research/second_look.py`, `scripts/research/second_look_brief.md`, a new `scripts/research/director_plan_brief.md`,
`studio/src/reveal_studio/jobs/proposals.py`, `views/proposals.py`, `views/look.py`, `server/routes_proposals.py`,
`web/js/look.js`, `registry/hints_look.py` if you need new hint rows (joined like `registry/hints_align.py`), and the
tests `studio/tests/test_look.py`, `test_proposals.py`. Edit-only: `jobs/grades.py` (the request), `runner/chain.py`
(the `improve` steps at F1's hook), `runner/argv_common.py`, `server/routes.py`, `web/js/panels.js` (the Judge panel's
mount), `web/js/editor.js` (the director tab's mount; F2 owns it), `tests/test_server.py`, `tests/test_views.py`,
`tests/test_page.py`, `tests/test_registry.py`.

## Acceptance
- With the fake child (`tests/fakes/`): a `look` answer with two proposals, one of them out of range, lists one open
  and one refused with its reason; apply with `render` ends in a draft whose record holds the new value and the
  proposal reads `applied`; an `improve` chain stops at READY in round 2 and at the round cap otherwise; a `plan` run
  on a job without a clip ends in one proposal that builds a plan the strict check accepts.
- One REAL run each (about one dollar in all; say what each cost): a `look` on a pair job's 480 draft with his own
  brief of `e_seams.md` 1.4, and a `look` on a loop job's draft (a new loop job from the angel stills,
  `/Users/yevhens/Downloads/Telegram Desktop/angel-portrait`, read-only). Quote the proposals the director wrote, say
  which passed the check, apply one and quote the new record. If the director proposes nothing useful on either, say so
  plainly and show the request it had.
- The managed hooks and the sandbox of the child are as before (`c_second_look.md`); the server opens no connection.
- `make -C studio qa` and `make -C studio test` green.

## Added 14:48, from builder F1
- `jobs/candidates.py` `verdicts` merges answers by a clip's name alone, for drafts and full renders alike. Now that a
  draft may be judged, a verdict on the draft `starter` would replace the one on the full render `starter`. Key the
  verdicts by the clip's md5 as well (`judged_md5` is in every answer) and by its kind; `jobs/candidates.py` is
  edit-only for you, that function. F1's `write_request` refuses a draft that shares its name with a full render until
  you do; lift that refusal with your change and say so.
- A run's `warnings` list may hold rows of the form `{"text", "key", "round"}` beside the ruled-value rows.

## Added 15:40, after wave 1 (read the builders' reports for the exact calls)
- Wave 1 is in the tree and an integrator made it green (`e_wave1_integration.md`). Builders working beside you in this
  wave: B2b (the first cut, the start screen: `runner/first_cut.py`, `runner/choosers.py`, `web/js/home.js`,
  `web/js/next.js`), B3b (the marks' page: `web/js/marks.js`), BW (the editor's wiring: `web/js/editor.js`,
  `web/js/timeline.js`, `web/js/changes.js`, `web/js/inspector.js`, `web/js/viewer.js`, `web/js/panels.js`), BC (a
  speed curve inside a loop leg: `scripts/research/loop_seq.py`, `registry/schema.py`, `views/timeline.py`).
  `web/js/editor.js` and `web/js/panels.js` are edit-only for you, at the director tab's and the Judge panel's mount.
- As built: `registry/knowledge.py` `knowledge_for(flow)`, `registry/faults.py` `rule_proposals(flow, signals)` and
  `registry/recipes.py` `signals_for(d, job, clip=None)` (builder B2a, `e_b2a_knowledge.md`); `jobs/marks.py`
  `marks_for_request(settings, d, job)` (builder B3a, `e_b3a_marks_backend.md`); the chain's `improve` kind and the
  change target `technique` answer 501 (builder F1, `e_f1_changes_chain.md`): `improve` is yours, `technique` is B2b's.
- A director job can now be made from two photos by path, a plan saved in the job is rendered, and
  `POST /api/jobs/<id>/director/plan_from_marks` writes a first plan by rule (builder B4, `e_b4_directed_any_pair.md`).
  For a director job your `plan` run writes a whole plan (the empty pointer) in the grammar of
  `scripts/research/plans/SCHEMA.md`, with the job's layer table's elements and the marks in the request; the planner
  prompts `scripts/research/plans/PLANNER_PROMPT_*` are the source for that brief. Check the plan with the resolve stage
  before it is shown as a proposal, and show the resolve's refusal as the proposal's refusal.
- The reports and briefs live in `.claude/claude-docs/research/2026-12-27/agents/`; write your report there.
