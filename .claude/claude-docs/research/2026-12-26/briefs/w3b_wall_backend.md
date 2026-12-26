<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/briefs/w3b_wall_backend.md (gitignored). The main thread of that session wrote it for a subagent. Its relative paths (../) read from the original folder. Sentences the prose checker blocked were split on 2026-12-26; no fact changed. -->

# Brief C2: the wall stages of the align flow (a builder; report `../c_wall_build.md`)

Type Implement, tier Standard (two stages and a runner flag on a flow that exists). You follow builder C1, who built the align flow's backend today: read `../c_align_build.md` first (its files, its view, its tests, what it tells the panels' builder), then `../c_design.md` Part 5 (decisions 45 to 50 and its acceptance), `../c_tool_build.md` (the sections on `wall_pairs.py` and the mode `surface`) and `.claude/claude-docs/research/2026-11-17/wall_method.md`. You own the same Python files C1 owned; C1 has finished. You write no file under `studio/src/reveal_studio/web/`, and you do not edit `reveal.py`, `harness.py` or `scripts/research/wall_pairs.py` (if the script lacks something a stage needs, report it).

## What you build
1. The stages `finish` and `measure` in `registry/align.py` with their hints, argv, tiles and views; the `skeptic` request stage for an align job that holds a completed export (decision 50).
2. The Runner's never-overwrite rule by a stage flag (decision 46), with a test whose mutation is the flag ignored. The loop's, the pair's and the director's `render` keep their behaviour; `tests/test_loop_snapshot.py` is not edited.
3. The chip "field ungraded" (decision 48).
4. A fake `wall_pairs.py` under `tests/fakes/` for the unit layer; unit tests; an integration test that pins the stage's options against the real `wall_pairs.py --help`.
5. The acceptance test `tests/acceptance/test_c_wall_flow.py` with the lines of Part 5's acceptance. Run it alone under `caffeinate -i`; a fit takes about 14 s and a completed export about 21 s per pair. Never the whole `make acceptance`.

## Gates and report
`make -C studio fix`, `make -C studio qa`, `make -C studio test` green under `caffeinate -i`. Another builder is restructuring the page, so a red page test may be its own: classify before you react. The report: each decision BUILT with `file:line` or NOT BUILT with the reason; the acceptance lines with their observed values; the view's JSON for a `wall_1` job after `finish` and `measure` (trimmed). Also in the report: what the panels' builder must know (every key, route, hint key and file name the page reads, and which three pictures feed the views "full frame", "real pixels only" and "4:5"). The mutations applied; the documents to sync; the gaps. Never commit.

## Three rulings on C1's open points (yours to apply, since you own its files now)
- A refusal of the `surface` mode reads `refused`, not `failed`. The tile's rule of decision 8 takes a list of refusal sentences as data in `registry/align.py`: the stock "Could not find enough" and each sentence with which `reveal.py`'s surface fit declines a pair it cannot fit (read them in the tool's section "Surface fit": too faint a relief, too few groove inliers, too low a held-out share). A missing polygon, a missing learned layer, a missing photo and an out-of-limit fine-tune value stay `failed` with the reason, because the pair is not the cause. Test both sides.
- `media/align.py` is accepted (cv2 stays inside `media/`).
- `Settings.fixture_import` needs no environment name.
