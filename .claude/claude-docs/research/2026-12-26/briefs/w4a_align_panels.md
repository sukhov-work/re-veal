<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w4a_align_panels.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief P2: the align flow's panels and the drawing tool (a builder; you own `web/js/align.js`, `web/css/align.css`, `web/js/draw.js`; report `../c_align_panels.md`)

Type Implement, tier Deep (a new flow's page). The align flow's backend exists (builders C1 and C2, today) and the page has a new structure (builder P1, today). You give the flow its panels on that structure, so the owner can line up a before and an after, compare them, fine-tune, draw the subject, fit on its surface, export, and import the pair as a fixture, all from the page.

## Read first, in this order
1. `../c_design.md`: Part 3 (rulings 38 to 44), Part 5 (the wall stages), "The owner's answers", the ownership table.
2. `../c_page_build.md` whole: the structure you build on (`FLOW_UI[flow].groups`, `.next`, the start screen's tiles, the inspector's three parts, the strip, the words, the hint table `registry/hints_shell.py`) and what P1 left.
3. `../c_align_build.md` and `../c_wall_build.md`, the sections for the panels' builder: every key of the align view, every route, the 71 hint keys and more, the knob groups, the file names under each export.
4. `../c_ux_critique.md`: "Viewer" (the drawing tool's three pixel spaces), "How the align flow sits", and the tone of Reveal's own page ("Line them up", "Same scene, re-shot", "That pair didn't line up").
5. `DESIGN.md`, `.claude/conventions/studio.md` (the page's rules), and the impeccable skill at `.claude/skills/impeccable/`: `SKILL.md`, `reference/operate.md`, `reference/onboard.md`, `reference/clarify.md`, and `reference/craft-floor.md` immediately before your first UI edit.
6. Reveal's own page inside `reveal.py` (`INDEX_HTML`): what its slider, its numbers, its fine-tune and its export offer. Every one of those features is reachable in your panels.

## What you build
1. `FLOW_UI.align`: the groups, the `next` rows (rulings 38), the start screen's first tile and its form (ruling 39), the job's landing stage. The `next` rows: a refusal offers the loose match; a strict fit below the bar says so and offers the loose match and the surface fit. Also a `next` row: an alignment with a subject and no inlier on it names the slider's edges to check and the surface fit.
2. The align panel: the numbers Reveal's page shows in words (the method, the inliers, the error, the confidence, the changed share, the light match), the mode's choice with a sentence each, fine-tune by hand as a folded part with reset (ruling 43), the record.
3. The review: the wipe with After on the left (ruling 40), the comparator's other modes, the change mask as an overlay with an opacity, the inlier map as a source with its line "N of M inliers inside the subject" (ruling 42).
4. `web/js/draw.js` (ruling 41): one drawing tool on the viewer's picture, a polygon and a box, keyboard reachable, with undo of the last point, saved through the annotations route in full-resolution pixels. In an align job: the subject on `before_full.jpg`, the keep boxes on After. Wire it to the loop's `lock_window` and `windows` fields and to the measure's boxes only if P1's report says the hooks are ready; otherwise report what they need.
5. The export panel (ruling 44): the frame of record with a sentence each (After by default), the clips saved with a download link each, "save the photos", the coverage mask as an overlay under the frame After.
6. The wall stages' panels: the surface fit's numbers (the groove inliers, the held-out share and error), the completed export with its three views (full frame, real pixels only, 4:5) as one more switch of the viewer, the field's chip, the measure's table with the control shift beside it, the request for a second look.
7. The fixture import: a form that names the pair, the stage's result, and the line that says a session writes the catalogue row.

## Rules
- Vanilla JavaScript and CSS, no dependency, no build step, standard controls, `DESIGN.md`'s named rules. One amber button per screen, in the next bar. Every control carries a hint key; add rows to `registry/hints_align.py` (each under 40 words). The page speaks to its reader as "you".
- You may make small hooks in `web/index.html`, `web/js/viewer.js`, `web/js/strip.js` and `web/js/inspector.js` where the two backend reports name them; nothing else outside your three files. No Python except hint rows and the pinned lists of `tests/test_registry.py` and `tests/test_server.py`.
- If a panel needs a field the views do not return, stop and report it; do not compute a fact in the page that the server should own.
- Look at the rendered result at 2560x1440, 1440x900 and 1280x800 before you call a part done; batch the looks. Serve on a free port with your own lock. You may create align jobs of the fixtures match_4, mismatch_3, wall_1 and wall_2 and run their stages through the page (each takes seconds); start no loop, pair or director render.
- The detector at the three viewports on the align screens: 0 findings. The parity crawl of the other three flows must read as P1 left it.
- `make -C studio fix`, `make -C studio qa` green. Never commit. No git command that changes the working tree.

## Acceptance you drive through the page (real clicks; report each with its observed value and a screenshot under `../align_shots/`)
- From the start screen: a job of match_4, "Line them up": 481 inliers, 0.79 px, confidence 94 on the panel; the wipe with After on the left. The loose match from its button: 580, 1.4 px, 82. An export `wipe` `9:16` on the frame Before with md5 7c8c5f5f965a36bff6de9698ae38261a and its download link. A fine-tune `dx` that moves the still and a reset that restores the md5.
- A job of mismatch_3: the refusal in words, the loose match offered, refused again, no dead end.
- A job of wall_2: the strict fit, the inlier map with 0 of 86 inliers inside a drawn polygon and the chip that names the surface fit; the surface fit: 169 groove inliers, 1.41 px held out; a completed export with the field at 200 and its three views; the measure.
- A drawn polygon survives a reload; a second polygon replaces the first; a keep box that a 4:5 crop would cut carries its chip.
- The keyboard alone reaches every control of the align screens; 0 console errors; 0 hint misses.

## Report
Each part built or not with the reason, the acceptance lines, the hint count before and after, the hooks you made outside your files, the detector's output, what you left, the gaps. Stop your server and your Chrome when done.
