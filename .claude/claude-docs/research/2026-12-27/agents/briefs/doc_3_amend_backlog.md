# Brief DOC-3: the amendments after the fix round, and the backlog

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/doc_common.md` and follow it (the rules of the
records round; load the `no-slop` skill). Your report: `e_doc_3.md`.

## State
Commits a337c86 (the editor, waves 1 and 2) and f6071fc (the sequence flow, the three reviews, the documents of the
records round) are pushed. The fix round's changes stand uncommitted in the tree (three fixers; their reports:
`e_fx_s_server.md`, `e_fx_a_bar_flows.md`, `e_fx_b_editor.md`), and the main thread verifies and commits them now.
Make NO edit before the file `/Users/yevhens/Projects/personal/reveal-1.5.0/.git/wip-snapshots/verify_fix_qa_done`
exists (the gate's prose check must read the documents as they are); read until then.

## Part 1: amend the documents for what the fix round changed
The two reports of the records round list the places: `e_doc_1.md` and `e_doc_2.md` ("what to amend after the fix
round"). The fixers' reports say what changed: `e_fx_s_server.md` ("Contracts as built", "Changed behaviour", "For the
documents"), `e_fx_a_bar_flows.md` (where each control that left the bar stands now; its note that a pair's settings no
longer copy the script's help, against `conventions/studio.md`; that `warp` sets the pace of the movement, measured),
`e_fx_b_editor.md` (the takes, the timeline's frames, the keys of a curve's points; `#nextRecipe` in the right panel),
`e_b5c_sequence_verify.md` (a joint's state `short`; a failed length is retried by every draft). Amend, each with a
dated sentence or row at its place:
`studio/ARCHITECTURE.md` (new modules such as `jobs/takes.py`; the counts as of the fix round: read them from
`.git/wip-snapshots/verify_fix/summary.txt` when that file ends with VERIFY_DONE, else say "see DECISIONS"),
`.claude/conventions/contracts.md` (the routes and keys added: a paused chain and its resume, a job put away, the
takes' fields, `called` in the registry view, `acts` and `same`, `too_much`, the `camera` item, a mark's `frame`),
`.claude/conventions/studio.md`, `studio/GUIDE.md` (what he meets now: a finished clip offers the file; rounds cut by a
restart wait for his press; jobs can be put away; takes with pictures; a setting that cannot act is dimmed; keep it
under 150 lines), `.claude/claude-docs/STUDIO.md` (section 13: a dated part "The fix round (2026-12-27 evening)" of at
most 25 lines with the rulings 1 to 10 of `briefs/fx_common.md`, what was fixed by finding, what was left; section 9
row E's status), `DESIGN.md` and `PRODUCT.md` only where a sentence became false.

## Part 2: the backlog, `.claude/skills/reveal/references/tracked-backlog.md`
Read its head for the form of a row and its last rows (T177 to T183 are of 2026-12-26 and 2026-12-27). Rows are never
deleted: a row's status cell gains a dated note. New rows continue the numbering from T184.
1. Status notes on existing rows, each from a source you name: T179 (the file dialog: built; the real dialog was never
   clicked by a hand), T181 (the cost of a look: a cap in dollars and in looks, with server ceilings; what stays), T182
   (real looks: which flows ran for real on 2026-12-27, from `e_b1_director.md`), T164 (clips as inputs: the sequence
   flow; its limits), T165 (a drawn shape becomes layers: built from marks), T166 (the layer weights: no longer in the
   way of a directed clip from marks; still needed for layers nobody painted), T160 to T163 (the box stage: not
   started; T160 is next, and it is what a directed clip from marks needs most, a generated still in the pane), T177,
   T178, T154, T155, T158, T159 (check each against the tree and the fixers' reports; say "not checked" where you could
   not), T74.
2. New rows, one each, from: `_followups.md` (rows 2 is closed by the `curve` key: no row; rows 3, 4, 9 if anything of
   it is left after ruling 8, 11, 12, 15's colour note, 16, 18, 19's child kept alive, 22); the fixers' "left" and "not
   done" lists (FX-S's four left rows; FX-A's: the recipe line after two first cuts, about 40 hints of the strip view
   with script terms, "open it only" never pressed; FX-B's: the presets as small moving pictures with its numbers, the
   three things not driven); `e_b5c_sequence_verify.md` and `e_b5b_sequence_flow.md` ("not done": motion through a
   joint, sound, HDR, a directed transition that does not survive a trim, items moved by a drag, old joints' jobs that
   pile up, no real phone clip); `e_b1_director.md` ("not done"); `e_review_studio.md` (whatever FX-S left of F1 to F5
   and N1 to N5); `e_critique.md` (P2 and P3 findings no fixer closed: read the three fixers' tables for the state of
   each); `e_acceptance.md` (the 24 kinds of control never pressed; any FAIL not closed); `e_b2a_knowledge.md` (no
   recipe on `match_3` and on his `lights` pair; thresholds that rest on few pairs); `e_b3a_marks_backend.md` and
   `e_select_video.md` (a click-to-segment model as the better selection; RAW photos never marked); `e_b4_directed_any_pair.md`
   and `e_b3b_marks_page.md` (a directed clip without a generated still shows two pictures over each other; two people
   marked alone give no plan by rule); the GitHub workflow (it runs without the main venv, so twelve tests skip there,
   and one order-dependent test failed on it on 2026-12-27).
   A row holds: the date, the fact with its number, the place (file and line, or the report), and its state. Merge
   findings that are one fact; do not copy a report's paragraph.
3. Questions that only the owner can answer are NOT rows: list them at the end of your report under "For the owner"
   (for example: may `transitions.py` gain flags for its timing fields; may a preview or the selection keep a child
   process alive; a click-to-segment model and the GPU).

## You edit
The documents named in part 1, `tracked-backlog.md`, your report. Nothing else: not `DECISIONS.md`, not the handover,
not memory, not code, not tests, not hints.
