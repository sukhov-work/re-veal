# Brief DOC-2: the design records

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/doc_common.md` and follow it. Your report:
`e_doc_2.md`.

## Documents, each amended for the editor build
1. `.claude/claude-docs/STUDIO.md` (the studio's design of record; 100 KB: read it paged, by its headings):
   - section 9, the phased plan: row D re-ranked by the owner's order of 2026-12-27 (marks on pictures, plan row UI3
     and backlog T165, and clips as inputs, UI4 and T164, came before the box stage, T160), with the status of each
     slice as of the commit; a new row E for the editor itself (what it builds, its acceptance of the design note's
     section 11, the status).
   - section 13, the package: a dated part "What the editor session built (2026-12-27)", at most 60 lines: the view,
     the change and the working state, chains, recipes and the fault table, the director, marks, the directed clip
     for any pair, live previews, the leg's curve, the file dialog, the sequence flow; the numbers that were measured
     (each with its report); the main thread's rulings that he has not seen (decision 5 on the grade gate; the rounds'
     caps; `params.direct`; what a look sends); the three reviews' verdicts (`e_review_studio.md`: 8 of 10 constraints
     pass, 2 contested, 1 major finding; `e_critique.md`: 27 of 40, seven P1; `e_acceptance.md`: its counts) and that a
     fix round follows.
   - sections 2 to 5 where a sentence became false (the flows and the stage registry now hold five flows and chains;
     the information architecture has the editor view; the data model has the new files; the backend contract has the
     new routes): amend by a dated sentence at the place, pointing to section 13's new part, never by rewriting the
     old text.
2. `PRODUCT.md` (impeccable's product record): what the product is now, for its one user (the editor, the first cut,
   the director that proposes, marks, sequences with clips), the terms that are new (a change, a take, a first cut, a
   recipe, a proposal, a mark, a joint), and what stays true (every pixel from his photographs; reproducible from a
   plan and a renderer's md5; offline but for the director's look on his press). Keep its schema header.
3. `DESIGN.md` (the visual record): the components that are new, each in the manner of the existing component
   entries: the editor's layout, the timeline (tracks, bars with stills, the playhead, the curve's points), the takes,
   the right panel's two tabs, a proposal's card, the marking bar and its palette of eight colours (name each colour's
   value from `web/css/marks.css` and say why eight new colours stand beside the tokens: one colour is one thing he
   marks, and they must be told apart on a photo), the live switch, the chain's steps in the bar. Add to "Do" and
   "Don't" what the critique of today found (`e_critique.md`: the picture must not jump; one name per thing; a setting
   that cannot act is dimmed with its reason). The front matter's tokens change only where the sheets changed them:
   read the sheets.
4. `.claude/claude-docs/EXPLORATION_PLAN.md`: the rows UI3 (snapped annotations) and UI4 (the stitch and clips as
   inputs) marked with what was built on 2026-12-27 and what was not, each in one dated sentence in the row's own
   manner; the box stage's row untouched but for a pointer that it is next.
5. `.claude/skills/reveal/references/loops.md` (the playbook): a dated note of at most ten lines where the pipeline
   is described: what of the playbook is now data in the studio (`registry/recipes.py`: eight loop recipes;
   `registry/faults.py`; the scoped refusals in `registry/rulings.py`), what a session still does by hand (the pins
   of a subject over many photos, the readers' marks, a wide still's crop and tone match), and the key `curve`.
6. `.claude/skills/reveal/SKILL.md`: the domain mapping table and the tier table gain what is new (an artifact: a
   recipe row, a fault row, a chain; a gate: unchanged; a studio change's tiers: a recipe or a fault row is Quick with
   its source and its test; a new change target or chain kind is Deep), in at most six changed lines; the anti-patterns
   table gains at most three rows from today (a report kept only in a run folder; a mutation copy with links into the
   repo; a picture of his photos in a tracked folder).
