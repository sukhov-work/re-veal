# Brief: the Fable review of the editor build (hard constraints and correctness)

First read `.claude/claude-docs/research/2026-12-27/agents/briefs/r_common.md` and follow it. Your report:
`e_review_studio.md`. The shape to follow: `.claude/claude-docs/research/2026-12-26/c_review_studio.md` (a verdict per
constraint with evidence, then findings).

## The constraints, each PASS, FAIL or CONTESTED with evidence from the code of the commit and one probe where a probe can decide
1. The server binds 127.0.0.1 only and opens no connection. New since the morning: the file dialog's child
   (`server/pick.py`: `osascript`), the thumbnails of picked paths (`server/routes_start.py`: only ids the dialog
   returned, never a path a request names), the previews (`server/routes_preview.py`, `runner/preview.py`), the marks'
   selection child, the tables' child. Does any new route read or serve a file by a path that a request names? Try it.
2. Only the `look` stage's child reaches the network, on his press: `scripts/research/second_look.py` with its sandbox
   and flags (`tests/test_look.py` pins them). New: the request now holds reduced copies of the photos, the marks'
   pictures, the settings and the plan; the `plan` kind; the `improve` chain (several runs after one press, a cap of
   looks and `--max-budget-usd`). Can a chain start a paid run without a press? Can it run past its caps (a restart in
   the middle, two chains, a cancel)? What does the child read and write (the sandbox profile)? Read builder B1's report
   and its tests; do not start a paid run.
3. Originals are never modified: marks, tables, stills of clips, the file dialog, the sibling job of a `technique`
   change (it copies `marks/`), `scripts/research/join_clips.py`, `marks_to_layers.py`, `select_region.py`.
4. Every heavy call is a subprocess of the main venv's python with its argv in a record. Exceptions that exist now and
   must be named and judged: the selection per stroke, the one-frame previews (`runner/preview.py` runs the renderer
   outside the Runner), `osascript`.
5. The job folder is the only state: `work.json`, `chain.json`, `proposals.json`, `marks/`, the previews' cache. A job
   made before today opens unchanged. What does a reload, a second tab, a server restart in the middle of a chain or of
   a round do? Probe the restart on the frozen server with a loop job of the angel stills
   (`/Users/yevhens/Downloads/Telegram Desktop/angel-portrait`, read-only).
6. Never-overwrite: a render, a saved plan, a completed export, a joint's stills. New paths that write: `work/render`
   (free names), the previews (do they pile up, can one replace a real draft?), `marks_to_layers.py`, the tables,
   `POST /keep`.
7. Decision 5 of the design note removed the refusal of a full render while a round has no grade. Is the review page's
   own gate intact? Is any other gate gone by accident?
8. The change object's strict check (`jobs/changes.py`): find a change that passes the check and breaks a render, or
   that the check refuses though it is valid; a proposal's change with a stale `from`; a whole-plan replacement; a
   `curve`; the `technique` change. Use the API on the frozen server.
9. The default paths of the research scripts are byte-identical: builders proved a2 `c302623f…` and s6 `5908af3d…` with
   the changed `loop_seq.py`, and four director clips with the changed `director_render.py`. Read the proofs; rerun
   one of them yourself (a2, under `caffeinate -i`, the argv is in
   `.claude/claude-docs/research/2026-11-05/loopseq_a2.md`).
10. Recipes and rulings trigger on measured values, never on a fixture's or a job's name
    (`registry/recipes.py`, `registry/faults.py`, `registry/fault_rules.py`, `registry/rulings.py`, `registry/signals.py`).

Then correctness: read the diff for defects that the tests do not hold (races between a chain and a hand press; two
pending changes on one key from two tabs; the preview's `NEWEST` counters; the marks' photo spaces; `work/base`).
A finding needs a failure scenario that you ran or that the code makes certain.

Gates on this commit by the main thread: in your launch message.
