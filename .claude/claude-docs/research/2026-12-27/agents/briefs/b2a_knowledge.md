# Brief B2a: recipes, the fault table and the rulings (the knowledge, as data)

You are builder B2a of the Reveal studio. First read `benchmarks/runs/2026-12-27/studio/agents/_builders.md` and follow
it exactly. Then the design note's sections 2 and 6, and IN FULL the two research reports your tables come from:
`e_recipes_pairs.md` (sections B, C, D, E, F) and `e_recipes_loops.md` (sections B, C, D, E, F). Your report:
`benchmarks/runs/2026-12-27/studio/agents/e_b2a_knowledge.md`.

## Why
The owner: "go through all our transition techniques that worked and which i picked for different sequences ,and make
sure we utilising all we can but in more ready to use and transparent (for end user ) form". What the sessions learned
sits in sheets and reports. You turn it into three tables that code reads, each row with its source, so that a first
cut, a proposal by rule and the director's brief all draw from one place.

## What you build (pure Python under `studio/src/reveal_studio/registry/`, with tests)
1. `recipes.py`: the 8 pair recipes and the 8 loop recipes of the two reports' section F, in the shape of the design
   note's section 6: id, title in plain words, flow, `when` (one sentence he reads), `trigger` (a predicate over a
   `signals` dict), `start` (a list of changes in the shape of section 2, or for a loop a plan skeleton as a function of
   the count of stills), `show_first` (at most four setting keys), `evidence` (his words with the date, copied character
   for character from the report), `status` (ACCEPTED, PICK, LIKED or UNGRADED, the reports' status words),
   `provisional` (the thresholds that rest on few pairs, as text), `needs` (marks, a generated still, an outline, or
   nothing). A function `signals_for(d, job)` reads the values from the files the stages already write (the keys are
   listed in `e_recipes_loops.md` section C "Keys by file" and `e_recipes_pairs.md` section C), and never the job's or
   a fixture's name. A function `choose(flow, signals)` returns the recipes that fit, the best first, each with the
   numbers that made it fit, as a sentence: "481 matched points over one plane, certainty 0.65: the same spot".
   A recipe whose trigger needs a judgement that no signal gives (the kind of change of a loop's leg,
   `e_recipes_loops.md` C step 9) says so in a field, so the first cut can ask the director or him.
2. `faults.py`: the fault and fix tables of the two reports' section E as rows: id, flow, the fault in the words he or a
   skeptic used, `sign` (the measure and bar that shows it, when one exists), `fix` (a list of change templates, or a
   technique to switch to), `who` (he, a skeptic, a measure), `source`. A function `rule_proposals(flow, signals)`
   returns proposals in the shape of section 2 for the rows whose `sign` is a number on disk and fires
   (`e_recipes_pairs.md` says about 20 of its 55 rows have one; `e_recipes_loops.md` section C warns that the stall and
   jump rule does not predict his grade: such a proposal is advice, its `confidence` is `low`, and its `why` gives the
   number). Each `rule_proposals` row is tested on a positive and a negative case.
3. `rulings.py` (it holds 7 loop rows today): add the 8 pair and director rows of `e_recipes_pairs.md` section B "Fit
   today", and a `when` field (a predicate over signals, with its sentence) so that the 9 rows that "need a condition
   field" and the scoped refusals of `e_recipes_loops.md` section F ("Never propose", with its scope column) can be
   stated. The three code defaults that are looks he refused (`e_recipes_loops.md` finding 4: `slide.mode` fly,
   `teleport.mode` squeeze, `sheets[].carry` 1.0) become rulings that warn when the key is absent. Counts and digests
   pinned in `tests/test_registry.py` and `tests/test_rulings.py` move: say which.
4. `knowledge.py`: `knowledge_for(flow)` returns `{"recipes": [...], "faults": [...], "never": [...]}` as plain JSON for
   the director's request (builder B1 calls it): the recipes without their predicates, the fault rows, and the
   never-propose rows with their scope. Keep it under 30 KB per flow; say the size.

## Rules
- Every row has a source that a reader can open (a file and a section, or his words with the date). A number with no
  source gets no row.
- A threshold from fewer than five pairs is marked provisional in the row.
- No fixture name, job name or file name appears in a predicate (`AGENTS.md`: "never overfit on specific pictures or
  flows"). A test greps the three modules for the fixture names.
- His words are copied, never paraphrased.

## You own
`studio/src/reveal_studio/registry/recipes.py`, `registry/faults.py`, `registry/knowledge.py`, `registry/rulings.py`, and
the tests `studio/tests/test_recipes.py`, `test_faults.py`, `test_rulings.py`. Edit-only: `tests/test_registry.py`,
`jobs/plans.py` and `runner/argv.py` only where the rulings' new field changes a call (name each line).

## Acceptance
- `choose` on the signals of every catalogued pair (compute them once from the relation at 1920 px; the numbers are in
  `e_recipes_pairs.md` section A) names the technique he picked or accepted for 2 of the 2 accepted mismatches when
  their marks are given, the flow morph for the matches he picked a morph on, and "no recipe fits" for the pair with
  nothing shared. Then the held-out test: run `choose` on signals of at least two pairs or sequences that no recipe row
  cites (for example his `lights` pair of `e_recipes_loops.md` "Found today") and report what it chose and why; a wrong
  choice there is reported, not tuned away.
- Every recipe's `start` passes the strict check of `jobs/changes.py` (builder F1) on a matching job of the tests.
- `make -C studio qa` and `make -C studio test` green.
