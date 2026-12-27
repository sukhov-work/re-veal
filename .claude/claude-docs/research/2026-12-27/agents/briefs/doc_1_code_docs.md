# Brief DOC-1: the documents that sit beside the code

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/doc_common.md` and follow it. Your report:
`e_doc_1.md`.

## Documents, each amended for the editor build
1. `studio/ARCHITECTURE.md` (the as-built map): the new modules and what each owns (`jobs/changes.py`, `work.py`,
   `proposals.py`, `targets.py`, `marks.py` and its helpers, `siblings.py`, `sequence.py`; `runner/chain.py`,
   `choosers.py`, `first_cut.py`, `improve.py`, `preview.py`, `tables.py`, `joints.py`, `argv_sequence.py`;
   `registry/recipes.py`, `faults.py`, `fault_rules.py`, `rulings.py`, `signals.py`, `knowledge.py`, `ranges.py`,
   `affects.py`, `called.py`, `sequence.py`, the hints tables; `server/pick.py` and the route modules added;
   `views/timeline.py`, `proposals.py`, `sequence.py`, `marks.py`; the page's new scripts and sheets), the files a job
   folder may hold now (`work.json`, `chain.json`, `proposals.json`, `marks/`, `tables/`, `cache/frames/`, the
   sequence's files), the scripts the studio starts (`select_region.py`, `marks_to_layers.py`, `join_clips.py`; the
   changed `second_look.py`, `director_render.py`, `loop_seq.py`, `matte_source.py`), the layer contract's new rows
   (`studio/.importlinter`), and the counts of tests as of commit a337c86 (1,528 unit tests in `make qa`; `make test`
   1,597 passed and 1 skipped; six acceptance drives). Read the tree for the truth; `git status` and `ls` are your
   inventory.
2. `.claude/conventions/contracts.md`, its studio section: every route added (the builders' "Contracts as built"; read
   `server/routes*.py` for the final list and count them), the shapes (a change, a proposal, `work.json`,
   `chain.json`, the timeline's model, a mark, `marks/changes`, the sequence's plan and `join.json`, the pick route
   with its ids), and the keys added to the job view and the job row.
3. `.claude/conventions/studio.md`: the rules that are new (one change object and one apply path; pending changes in
   the job folder; logic in Python and the page draws; a preview is not a take; a builder's report lives in the
   tracked research folder; no picture of his photos in a tracked folder; a mutation copy holds no link into the repo;
   the amber button's rule with the director's tab; no typed path on the page) and the pinned lists a builder moves
   now (`e_seams.md` section A.1 as it stood, updated by reading the tests).
4. `studio/GUIDE.md` (his start and usage guide): rewritten for what he meets now: the start screen (what to make,
   the file dialog, "make a first cut"), the editor (the picture, the takes, the timeline and its keys, the settings
   with "live", unsaved changes), the director's tab (his words, "direct it", the cards, the rounds and their two
   caps, what a look sends to Anthropic), the marking mode (tools, colours, meanings, "use the marks", "make a
   directed clip from these marks"), a sequence of photos and clips, and where the earlier screens went (the strip
   view). Each limit he would run into is said where it applies (a directed clip from marks has no generated still;
   two people marked alone need the director; no sound, no HDR, no motion through a joint; the selection's known
   misses). At most 140 lines; a procedure is numbered steps of one instruction each.
5. `scripts/research/plans/SCHEMA.md` and `scripts/research/plans/loops/SCHEMA.md`: one dated entry each, in the
   manner of their earlier dated sections: the director plan's key `params.direct` (`e_b4_directed_any_pair.md`) and
   the loop plan's key `curve` (`e_bc_leg_curve.md`, its section 7 proposes the line).
6. `.claude/skills/reveal/references/studio.md`: a section "What the editor session taught the routine (2026-12-27)"
   of at most eight lines, from the facts of the day: builders' reports in a tracked folder after the owner deleted a
   run folder mid-session; a shared scratch folder and links from a mutation copy; a builder that ran out of room at
   its last step and a second agent that verified it; an intermediate acceptance skipped because the next wave was
   already editing, and what that cost; reviewers on a frozen worktree of the commit while a builder edits the live
   tree; the clock read from `date`, never guessed.
