# Brief B2b: the first cut and the start screen

You are builder B2b of the Reveal studio. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and follow
it exactly. Then the design note's sections 4 and 6 and decisions 10 to 12, and these reports in
`.claude/claude-docs/research/2026-12-27/agents/`: `e_f1_changes_chain.md` (the chain and the choosers as built),
`e_b2a_knowledge.md` (`registry/recipes.py`: `signals_for`, `choose`), `e_s1_file_dialog.md` (`pickPath` and the picked
path's drawing in `web/js/pick.js`), `e_f2_editor_view.md` (the editor view; how it shows a chain), `e_seams.md`
section 2 (every press and typed value from a new job to the first clip today, per flow). Your report:
`.claude/claude-docs/research/2026-12-27/agents/e_b2b_first_cut.md`.

## Why
The owner: "main idea of studio was to try and automate most of it". Today a pair's first clip costs four presses and
two typed paths, a loop's five presses and a typed folder, and nothing proposes a technique (`e_seams.md` 2.2, 2.3).
His order of 2026-12-27 (backlog T179): "all file and folder picking should be done via files dialog modals , not by
inserting raw paths in browser".

## What you build
1. **The start screen** (`web/js/home.js`, the forms of `web/index.html`, `web/js/pair.js:113`, `web/js/align.js:458`):
   it asks what to make in his words (a transition from one photo to another, a loop from several photos, a before
   and after), takes the files through the system dialog (`pickPath`), shows the picked photos as thumbnails, and has
   one amber button, "make a first cut". No typed path field stands anywhere on the page while the dialog exists: the
   new-job forms, the import of a pair, the adoption of a run folder and the fixture form all use the dialog (a
   catalogued fixture is still chosen from its list). A press creates the job and starts the `first_cut` chain.
2. **The chains per flow** (`runner/first_cut.py`, choosers in `runner/choosers.py`), following the table of the design
   note's section 6:
   - a transition: Reveal's verdict and the relation, then `choose` (`registry/recipes.py`). The class, the matched
     points and the certainty that a recipe reads come from a run at 1920 px (`e_recipes_pairs.md` section C: at 480 px
     three of 21 pairs read as unrelated; the match step costs under 0.5 s at 1920 px). Find the cheapest argv of
     `transitions.py pair` that gives them, measure it, and keep the 480 px strip only if a panel still shows it. A
     recipe that fits starts a 480 draft with its start values. Two photos that share no geometry (class B) get NO
     preset as a result: the chain stops with a sentence that names the two ways on ("mark what becomes what", "let the
     director plan it"), and the bar offers both as buttons (builders B3 and B1 build what they open; link to their
     mount points if they are in the tree, else leave the buttons off with the reason in their hint).
   - a loop: registration, then the starter plan by recipe, then a 480 draft. A still that fell back to `identity` with
     `trusted: false` stops the chain with the reason (F1 built the stop). Then, only when everything else of this
     brief is done: offer "line this still up with Reveal" there (`reveal.py align` registers his `lights` pair, which
     the loop's own line-up lost; `e_recipes_loops.md` "Found today"), as a stage that writes the aligned still into the
     job and feeds it to the registration. If you do not build it, say so.
   - a before and after: the strict match, then the loose one after a refusal (the page offers it by a button today,
     `web/js/align.js:439`), then the default clip. A fit whose points miss the subject asks for the outline, as today.
   - a directed clip of a catalogued pair: the newest plan, its first concept, a 480 draft (today's defaults).
3. **The reason on the bar** (`web/js/next.js`): the chosen recipe's title, its sentence with the numbers, its status
   word (ACCEPTED, PICK, LIKED, UNGRADED: say it in plain words, for example "you accepted this on two pairs"), and the
   other recipes that fit as chips. A press on a chip of the same flow stores that recipe's start values as pending
   changes; a chip of another flow is a `technique` change: implement its apply in `jobs/changes.py` (F1 left it at
   501): it creates a sibling job of that flow with the same inputs, as `alToTransition` (`web/js/align.js:455`) does
   by hand, and the rail shows the two under one scene.
4. **"Keep this one"** on the shown clip (F1's route `POST /api/jobs/<id>/keep`), in the editor.

## You own
`studio/src/reveal_studio/runner/first_cut.py`, `runner/choosers.py`, `web/js/home.js`, `web/js/next.js`,
`registry/pair.py`, `registry/hints_start.py` for new hint rows (joined like `registry/hints_align.py`), and the tests
`studio/tests/test_first_cut.py`. Edit-only: `web/index.html` (the start forms), `web/js/pair.js` and `web/js/align.js`
(the forms and the import), `web/js/rail.js`, `jobs/changes.py` (the `technique` apply), `jobs/store.py` (a sibling
job), `runner/chain.py`, `tests/test_page.py`, `tests/test_server.py`, `tests/test_registry.py`,
`tests/test_pair_flow.py` where the relation's size is pinned.

## Acceptance
- With the fakes: each flow's chain goes from a new job to a draft with no press between; the class B stop; the
  identity stop; a `technique` change makes a sibling job with the same inputs.
- REAL, through the page with real clicks in your headless Chrome (the dialog itself cannot be driven: call the
  route's fake, or post the paths the way `pickPath` resolves them, and say which): a pair that no recipe row cites
  (pick two photos of one scene from `fixtures/` that `e_b2a_knowledge.md` names as held out, or make the pair job from
  two of the angel stills under `/Users/yevhens/Downloads/Telegram Desktop/angel-portrait`) goes from the start screen
  to a draft with no typed value, and the bar names the recipe with its numbers. A new loop job from the angel stills
  does the same. `mismatch_3` stops with the class B sentence. Quote the chain files.
- No typed path field is left on the page (a text test over the page's sources, and a crawl of the start screen).
- a2 still renders to c302623f293eacd069218fd7518e0967 through the strip view's own buttons (the acceptance drive
  `studio/tests/acceptance/` pins it; do not run the whole acceptance, run the one A1 drive under `caffeinate -i` if
  your change touches what it presses, else say why it cannot have moved).
- `make -C studio qa` and `make -C studio test` green.

## Added 15:40, after wave 1 (read the builders' reports for the exact calls)
- Wave 1 is in the tree and an integrator made it green (`e_wave1_integration.md`). Builders working beside you in this
  wave: B1 (the director: `scripts/research/second_look.py`, `jobs/proposals.py`, `web/js/look.js`), B3b (the marks'
  page: `web/js/marks.js`), BW (the editor's wiring: `web/js/editor.js`, `web/js/timeline.js`, `web/js/changes.js`,
  `web/js/inspector.js`, `web/js/viewer.js`, `web/js/panels.js`), BC (a speed curve inside a loop leg).
- `jobs/work.py` is edit-only for you: builder F1 says the sibling job of a `technique` change must be opened in
  `add_changes` there.
- `registry/recipes.py` as built: `choose(flow, signals)` returns only recipes that fit, the best first;
  `open_recipes(flow, signals)` returns those whose question nobody has answered; `no_fit(flow, signals)` is the
  sentence for an empty choice; `start_of(recipe_id, signals, state)` returns `{changes, plan, missing, left_out}`.
  Known misses, to show honestly and not to tune away: no recipe on `match_3`, and none on his `lights` pair although
  both photos show one scene (`e_b2a_knowledge.md`).
- Never post a recipe's `start_of` over a plan that was made from marks (`POST .../director/plan_from_marks`, builder
  B4): it brings a smear back (`e_b4_directed_any_pair.md`).
- For two photos that share no geometry the two ways on exist now: marks (builder B3a's routes; B3b builds their page
  in this wave) and a director job from the same two photos by path (builder B4), which is what the `technique` change
  to the director flow opens for ANY pair, not only a catalogued one.
- The file dialog as built (`e_s1_file_dialog.md`): `pickPath(kind, opts)` and `drawPicked(host, paths, opts)` with
  `host.picked`; the acceptance drives can play the dialog through `REVEAL_STUDIO_DIALOG` and `FAKE_DIALOG`. The six
  acceptance drives under `studio/tests/acceptance/` type paths into the forms you remove: move them to the played
  dialog in the same change, or keep a non-visible way for a test to give paths, and say which.
- "Keep this one": the route `POST /api/jobs/<id>/keep` exists and no button calls it (`e_f2_editor_view.md`). The
  button stands in the editor's bar beside the shown clip; `web/js/editor.js` is edit-only for you at that place.
- The reports and briefs live in `.claude/claude-docs/research/2026-12-27/agents/`; write your report there.
