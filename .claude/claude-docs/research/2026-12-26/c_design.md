---
reader: the builders of phase C (cold), then the reviewer and the next session through the research copy
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_design.md (gitignored). Its author is the main thread of the session, from the five reports of the first wave. It had no brief. The evidence stays beside the original: none of its own; the probes of the first wave. For the record: the owner answered its four questions the same day (DECISIONS 2026-12-26, fourth line). This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the main thread of the 2026-12-26 session from the wave-1 reports beside this file: c_align_research.md, c_tool_research.md, c_ux_critique.md, c_function_inventory.md, c_leftovers.md. It fixes the shared shapes before any builder starts. A builder that finds a contract here wrong stops and reports; it does not pick another shape. -->

# Phase C design: the align flow, the revamp of the page, the slice of the tool

## Summary

Verdict: phase C is built in four parts with disjoint files. Part 1 is the align flow's backend in the package. Part 2 is the page's new structure on the three flows that exist. Part 3 is the align panels on that structure. Part 4 is the slice of `reveal.py`. Parts 1, 2 and 4 run in parallel; part 3 follows 1 and 2.

Asked of each builder: read the part that names you, the contracts it cites, and the ownership table at the end. A file outside your column is not yours.

Open questions are listed in the last section; none blocks parts 1 and 2.

## Glossary

- The core: the align flow without the wall pairs' stages. It runs `reveal.py align` as it is today.
- The wall stages: the stages `STUDIO.md` section 14 added (the subject polygon, the surface fit, the field, the frame of record, the joint measure).
- The slice: the change to `reveal.py` the owner ruled in on 2026-11-18 (a third mode that fits on a surface's relief, and an export on the AFTER photo's frame).
- The tool: `reveal.py`. The package: `studio/src/reveal_studio/`. The page: `studio/src/reveal_studio/web/`.
- A record: one run of a stage, `stages/<stamp>_<name>/stage.json`. The Runner: `runner/process.py`.
- BEFORE and AFTER: the earlier and the later photo. In a job they are sources A and B.
- The roster numbers: match_4 through `reveal.py align` in the strict mode gives 481 inliers, 0.79 px and confidence 94.

## Part 1: the align flow's backend (builder C1)

### Decisions

| # | Decision | Why (source) |
|---|---|---|
| 1 | The flow's key is `align`; its title is "align a pair". A job is made from a fixture pair's name or from two photo paths, as a pair job is. | `STUDIO.md` section 2; the pair flow's creator (`jobs/store.py`) is generalized by flow, not copied |
| 2 | The core's stages, in order: `import` (builtin), `align` (script), `review` (builtin), `render` titled "export" (script). | `c_align_research.md` part 7 |
| 3 | `align` writes into `<job>/align/<mode>/`. A rerun of one mode replaces that mode's folder and never the other's. | A stage not named `render` replaces its folder on a rerun (`runner/process.py:231`); a loose run must not erase the strict result |
| 4 | `align`'s terminal file is `metrics.json`; its identity files are `before.jpg` and `after_aligned.jpg`. | `metrics.json` holds a random `id`; the two stills repeat byte for byte |
| 5 | The shared verdict stage takes the same identity (`registry/common.py`). The fake `tests/fakes/reveal.py` writes a random `id`, so the old identity turns its test red. | The "unchanged" chip never fired for Reveal (`c_align_research.md` part 1) |
| 6 | The export is the stage `render`: never overwritten, one folder per name under `<job>/<pair>/<name>/`. Its knobs: `name`, `mode`, `style` (`wipe`, `fade`), `aspect` (`4:5`, `9:16`, `16:9`, `1:1`, `original`), `seconds` (default 4.6, range 2.5 to 12 from the clamp at `reveal.py:1451`). | The Runner's overwrite rule follows the name `render` |
| 7 | An align job's renders carry no review state: no `unjudged` chip, no gate. The flow has no page and no round in the core. | Section 2 gives this flow no page and no grades; the round rule must never block an export |
| 8 | The tile of `align` reads the record and `metrics.json`. Exit 2 with a reason that starts "Could not find enough" is `refused`. Exit 2 with another `FAILED:` reason shows the chip `failed` with the reason. Exit 0 with `passed: false` shows the chip "below the bar". | A missing photo and a refusal both exit 2; a fit below the bar exits 0 |
| 9 | The change mask is computed by the package: `media/changed.py` holds a copy of Reveal's algorithm (`changed_region_mask`, `_norm_gray`, `_fill_holes`, `reveal.py:879-913`) and runs it on the two written stills reduced to 1600 px on the long edge. The panel labels it "computed from the aligned stills" and prints `changed_pct` as Reveal's number beside it. | The copy overlaps Reveal's own mask at 0.95 to 0.98; the Lab difference of section 7 reaches 0.45 to 0.78. This amends `STUDIO.md` section 7's align row |
| 10 | The inlier map is a branch stage `inliers` under `align`. Its output contract is `inliers.json` plus two pictures (below). Its first backend is a new research script, `scripts/research/align_inliers.py`, which wraps the tool's functions in one process as `wall_pairs.py` does. When the slice gives the tool an output flag, the argv changes and the contract stays. | `align` writes no point (`reveal.py:481-486`); the probe `align_probe/inlier_probe.py` gave the CLI's 481 inliers and the CLI's stills |
| 11 | The subject polygon and the keep boxes are annotations of the job: `annotations.json`, read and written by one route pair. They are data in part 1; the drawing control is part 3. | `STUDIO.md` section 4 defines the file; no code holds it today |
| 12 | Section 14's chip rule changes. The chip reads "no inlier on the subject" when a polygon exists and under a tenth of the inliers sit inside it. It names the slider's edges to check and the surface fit as the second way. It never says the fit is wrong. | match_4 has 0 of 481 inliers on its painted box and is a correct alignment (`c_align_research.md` part 2) |
| 13 | The photo import into `fixtures/` is built as a request in part 1: the job writes `requests/import_<stamp>.json` with the two paths, the proposed name and a draft row for `fixtures/MANIFEST.md`. The package writes nothing under `fixtures/`. | The hard constraint of `AGENTS.md` ("writes only under `benchmarks/runs/` and the job folders") stands until the owner amends it; open question 4 |
| 14 | The seven fine-tune sliders of Reveal's page are not in part 1. They need new flags in the tool (open question 3). | `align` has no option for any of the seven |

### Contracts

**The registry** (`registry/align.py`, `registry/hints_align.py`). Stage dicts in the shape of `registry/pair.py`. Hint keys start with `control.align_` or `align.`. A knob's sentence comes from `HANDOFF.md` sections 2a and 3.7, since `reveal.py align --help` has none. No range except `seconds`. Every sentence passes the 40-word prose test.

**The argv** (`runner/argv_align.py`), one function per script stage:

```
align    .venv/bin/python reveal.py align <A> <B> --out <job>/align/<mode>.part --mode <mode>
render   .venv/bin/python reveal.py align <A> <B> --out <job>/<pair>/<name>.part --mode <mode> --video --style <style> --aspect <aspect> --seconds <seconds>
inliers  .venv/bin/python scripts/research/align_inliers.py <A> <B> --out <job>/inliers/<mode>.part --mode <mode> [--subject "x,y;x,y;…"]
```

**`inliers.json`** (written last by `align_inliers.py`; coordinates in full-resolution pixels of each source photo):

```
{"mode", "method", "inliers": N, "rmse_px", "passed",
 "size_a": [w, h], "size_b": [w, h], "crop": [x, y, w, h],          # the crop of before.jpg inside A
 "H": [[…3×3…]],                                                    # B → A, full resolution
 "points_a": [[x, y]…], "points_b": [[x, y]…],                      # the inliers only, paired by index
 "subject": {"polygon": [[x, y]…] | null, "inside": n | null, "share": f | null},
 "pictures": {"before_full": "before_full.jpg", "map": "inliers.jpg"},
 "tool_md5": "<md5 of reveal.py>", "script_md5": "<md5 of align_inliers.py>"}
```

`before_full.jpg` is BEFORE uncropped as a JPEG with its long edge at 2400 px or less; `inliers.json` records its scale as `"full_scale"`. It is the picture the page draws a polygon on, for a HEIC and a RAW photo too. `inliers.jpg` is that picture with every inlier drawn. The script must give the CLI's inlier count for the same pair and mode; its own check compares `metrics.json`-style numbers with the CLI's on match_4 (481, 0.79 px).

**`annotations.json`** at the job's root:

```
[{"id", "still": "A" | "B", "kind": "polygon" | "box", "role": "subject" | "keep",
  "pts": [[x, y]…],                       # full-resolution pixels of the source photo
  "image": {"sha256", "w", "h"}, "label", "at"}]
```

One `subject` polygon on A at most; any number of `keep` boxes on B. A save replaces the file atomically. An annotation whose `image.sha256` differs from the job's input is returned with `"stale": true`.

**The routes** (`server/routes_align.py`; each with a test that hits it):

| Route | Answers |
|---|---|
| `GET /api/jobs/<id>/align` | the align view (below) |
| `GET /api/jobs/<id>/align/mask/<mode>.png` | the change mask as a transparent PNG at the preview's size; cached under `align/<mode>/overlays/` |
| `GET /api/jobs/<id>/annotations`, `POST /api/jobs/<id>/annotations` | the list; `{"ok": true}` after a shape check (400 with the reason) |
| `POST /api/jobs/<id>/requests/import` | writes the import request of decision 13; answers its id |

**The align view** (`views/align.py`), the JSON the page reads for an align job, beside the generic job view:

```
{"modes": {"reshot": <run> | null, "loose": <run> | null},
 "inliers": {"reshot": <inliers summary> | null, "loose": …},
 "annotations": [...], "sources": [...], "exports": [...]}
<run> = {"state", "reason", "chip": "done" | "refused" | "failed" | "below the bar" | "running",
         "metrics": {…the 13 keys of Reveal's metrics…}, "mode", "auto_exposure", "note",
         "stills": {"before", "after", "preview_before", "preview_after"},   # paths the file route serves
         "mask": "<route path>", "wall_s", "unchanged": bool}
```

`sources` lists what the viewer can show, each with a side label: `{"key", "label": "Before" | "After" | "Change mask" | "Inlier map", "path", "w", "h"}`. In an align job the wipe shows After on the left and Before on the right, as Reveal's slider and its exported video do.

No key is added to `base_tile` (`views/base.py`) or `job_row` (`views/job.py`): the loop's snapshot test pins both key sets. An align key goes on the align tiles or in the align view.

**Tests.** Unit: `tests/test_align_flow.py`, `tests/test_server_align.py`, on the fake. Integration: `tests/integration/test_reveal_help.py` (the real `--help` against the registry's knobs and choices). Acceptance: `tests/acceptance/test_c_align_flow.py` in the shape of `test_b_pair_flow.py`, with the steps and values of `c_align_research.md` part 8. It never skips on the tool's md5.

**The fake** (`tests/fakes/reveal.py`) gains the options `--mode`, `--video`, `--aspect`, `--style`, `--seconds` with the real choices, a random `id`, the full key set of `Job.status()` with numbers that differ by mode, the two previews, stills smaller than the inputs, a decodable `transition.mp4` written before `metrics.json`, and two failures (a missing photo; a crash after the stills). A fake `align_inliers.py` joins it.

### Acceptance of part 1

- A job of the fixture match_4: `align` strict gives 481, 0.79 px, 94 and the stills' md5s 27c57e6703f827d0c3bb353ab0a8e09d and 6691c6d40d276019409ce5ecc075e29e, twice; the second run says unchanged.
- `align` loose gives 580, 1.4 px, 82 and leaves the strict folder's md5s as they were.
- An export `wipe` at `9:16` gives md5 7c8c5f5f965a36bff6de9698ae38261a, 137 frames, 1080×1920; the same name again answers 409.
- A job of mismatch_3 reads `refused` with the reason and leaves no `.part` folder.
- `inliers` on match_4 gives 481 points; with a polygon over the painted box the share reads 0.
- The originals' sha256s and the listing of `fixtures/` are unchanged after every step.

## Part 4: the slice of `reveal.py` (builder T1)

The owner ruled it in on 2026-11-18 ("lets add it"; plan rows E1 and E4; backlog T122 and T123). The research is `c_tool_research.md`; read it whole, its part 1 (the map), part 5 (the shapes) and part 6 (the harness checks) above all. The shape built is its shape B, the minimal port.

### Decisions

| # | Decision | Why (source) |
|---|---|---|
| 15 | A third `MODES` key, `surface`: a homography fitted on a subject's relief when a repaint left no shared appearance. `reshot` and `loose` and every `CFG` default keep their values and their outputs byte for byte. | Plan row E1; the name follows `STUDIO.md` section 14 ("surface fit"). The owner may rename it before it is used elsewhere |
| 16 | The mode is a branch in `run_alignment`, outside the estimation ladder. It runs the seed (the learned matcher under the loose profile), two rounds of groove maps with the learned matcher, then the window refinement with a quarter of the windows held out. It skips arbitration, ECC and the residual stage. | `c_tool_research.md` part 1: ECC worsened the held-out windows on both real pairs (173 to 157 of 174; 86 to 75 of 93) |
| 17 | The subject polygon is required: `--subject "x,y;x,y;…"` in BEFORE's full-resolution pixels after EXIF. Without it the mode raises an `AlignError`, from the CLI and over HTTP. | Without it a synthetic fit landed 65.3 px off on a second wall with 63 of 63 held-out windows agreeing; no statistic sees it |
| 18 | Without the learned dependencies or weights the mode raises an `AlignError` that names `./setup.sh --learned`. It checks `learned_available()` and `learned_weights_cached()` first, so a hard pair is never blamed on the installation. No fall back to the stock ladder. | The optional-layer rule of `HANDOFF.md` invariant 6; `c_tool_research.md` part 2 |
| 19 | When the seed finds too little shared appearance, the fit starts a second time from AFTER centred and scaled into BEFORE. The second start runs only then, and an INFO line says so. | The mode assumes shared appearance is gone; the centred start gave 0.38 px on a wall that fills both frames, and leaves both wall pairs bit-identical |
| 20 | The mode's confidence is `confidence_score(held-out inliers, held-out RMSE in work px)` times the held-out share, without the local-maximum penalty. No pixel-similarity term. | The local-maximum test reads the periphery, which can be another plane: it scored a correct synthetic fit 45 and a 65 px one 95. Decision 21's ban on pixel similarity holds; the penalty's absence in this mode is recorded as its own DECISIONS line |
| 21 | `passed` in the new mode needs a floor on the held-out share. The builder calibrates it in the manner of harness sections N and O: the share on good fits (0.925 to 1.0 measured) against the share on fits degraded on purpose (the seed alone; the fit with a known offset). The floor sits between the two populations and the DECISIONS line quotes both. | `AGENTS.md`: a threshold is derived or asked, never invented |
| 22 | The export gains `--frame before|after`, default `before`, for every mode. Under `after` it writes `after.png` (the decoded source photo, auto-exposure off), `before_aligned.png` (BEFORE warped by the inverse homography) and `before_coverage.png` (where BEFORE has real pixels). The default export keeps its bytes. | Plan row E4; Reveal's third invariant holds on the default path, and a `HANDOFF.md` section 11 row records the option |
| 23 | Under `--frame after` the video uses the largest rectangle BEFORE covers, so no empty area enters a frame. | `c_tool_research.md` part 5 |
| 24 | In the new mode the tool also writes `H.npy` and `matches.npz` in `wall_pairs.py`'s format. `wall_pairs.py render-after` gains `--fit DIR` to read them. | The smooth field and the completion stay in the script (decision 25); the accepted look of the wall pairs needs them |
| 25 | The smooth field, the completion, the crops that keep marked content, the joint measure and the three wipes stay in `wall_pairs.py`. The tool writes the coverage mask only. | The field has 44 and 30 effective parameters against invariant 5's 20 and clips per vector (decisions 16, 18, 20); open question 1 asks the owner whether to reopen them |
| 26 | Reveal's own page does not list the mode: it cannot draw a polygon. A `POST /api/job` with the mode and no polygon is refused. | Invariant 7 |
| 27 | `wall_pairs.py` takes its inputs by arguments (backlog T125): `--before`, `--after`, `--wall`, `--win45`, `--keep` (repeatable), `--strip`, `--progress`. The proof runs the new arguments against `fixtures/wall_1` and `wall_2`, since the script's source folder is gone. | `c_tool_research.md` part 7 |

### Acceptance of part 4

- `harness.py`: the 82 checks pass as before; a new section R adds the checks of `c_tool_research.md` part 6 (numbered from 83), each with its red-making mutation named and at least four of them applied. `reveal.py check` and both transitions gates stay green.
- match_4 keeps the roster numbers and its stills' md5s (27c57e6703f827d0c3bb353ab0a8e09d, 6691c6d40d276019409ce5ecc075e29e) in `reshot`; `loose` keeps 580, 1.4 px, 82.
- `wall_1` and `wall_2` in the new mode with the polygons of `wall_pairs.py`: the fit's log gives 423 and 169 groove inliers and held-out RMSE 1.18 and 1.41 px, and `H.npy` has the md5s 70a3dc5d3da0e7f7769f9a97bf471a4a and e71db0a1ae5dd1feb9cb7c893486812a. If the port's arithmetic cannot reach the md5s, the report says by how many pixels the polygon's corners differ.
- `--frame after` on both wall pairs: `after.png`'s pixels equal the decoded source (pixel md5s 15ec05fc47d459c1f4e57ac6763a17c6 and a8b70bf6f5c51c836cf9e03ad0ad6430); BEFORE's real share reads about 79.0 % and 97.9 % from the mask.
- `wall_pairs.py` with the new arguments on the fixtures: the eight file md5s and four pixel md5s of `c_tool_research.md` part 7; then `render-after --fit` from the tool's own fit gives the same.
- Three acceptance statements written before today are corrected by this note. Four of the twelve md5 anchors of `wall_method.md` hold for pixels only (the PNG's colour profile stores its creation time). Plan row E4's 77.6 % and 97.4 % include the completion's cross-fade band. Plan row E1's "strict refuses" is tested as a plane error, since `wall_2` passes strict on the wrong plane.

### What may extend part 4 after the owner answers

Open question 1 (the field behind an option) and open question 2 (outputs for the studio: the inlier points, the homography, the crop rectangle and the change mask; the seven fine-tune values as input). Each is an addition to the branch above and changes none of its decisions. The builder leaves room: the new options sit in one argument group.

## The owner's answers of 2026-12-26 (they supersede the rows above where they differ)

Asked in one batch at 14:40; each answer is the option he chose, verbatim.

| Question | His answer | What it changes |
|---|---|---|
| Does the smooth field enter `reveal.py`? | "Keep it in the script (Recommended)" | Decision 25 stands. Open question 1 is closed |
| May the slice add off-by-default options the studio needs: outputs (the inlier points, the homography, the crop rectangle, the change mask) and inputs (the seven fine-tune values)? | "Outputs and fine-tune (Recommended)" | Decisions 28 and 29 below. Decisions 9, 10 and 14 of part 1 are replaced by 9a, 10a and 14a |
| How does the import into `fixtures/` work? | "Studio copies, session writes the row (Recommended)" | Decision 13 is replaced by 13a; `AGENTS.md` gains one sentence |
| How far does the revamp go? | "Restructure inside the light table (Recommended)" | Part 2 below; `DESIGN.md`'s visual world stays |

### Part 4, added

| # | Decision | Why |
|---|---|---|
| 28 | `reveal.py align` gains `--emit`, off by default. With it the run also writes, into `--out`: `geometry.json`, `change_mask.png` and `before_full.jpg`. Without it every output keeps its bytes. | His second answer; the studio's inlier map, polygon drawing and mask need them |
| 29 | `reveal.py align` gains the seven fine-tune inputs `--dx --dy --rot --scale --kh --kv --exposure`, each unset by default. A given value is applied as the page's fine-tune applies it, is refused outside the page's own limits, and shows in `metrics.json` under `params`. Each option's help line states its unit and its range, read from the page's sliders. | His second answer; `HANDOFF.md` section 3.7 |

`geometry.json` (the contract the studio reads; coordinates in full-resolution pixels of each source photo after EXIF):

```
{"mode", "method", "inliers": N, "rmse_px", "passed", "frame": "before" | "after",
 "size_a": [w, h], "size_b": [w, h], "crop": [x, y, w, h],         # the crop of before.jpg inside A
 "H": [[…3×3…]],                                                   # B → A, full resolution
 "points_a": [[x, y]…], "points_b": [[x, y]…],                     # the inliers only, paired by index
 "full_scale": f,                                                  # before_full.jpg pixels per source pixel
 "held_out": {"n", "within_3px", "rmse_px"} | null}                # the surface mode only
```

`before_full.jpg` is BEFORE uncropped, long edge 2400 px or less, JPEG quality 88. `change_mask.png` is the changed region the metrics count (`changed_region_mask`), 8-bit, one channel, on the frame of `before.jpg`.

### Part 1, replaced rows

| # | Decision | Why |
|---|---|---|
| 9a | The change mask is the tool's own `change_mask.png`. The package holds no copy of the algorithm; `media/changed.py` is not built. The mask route turns the file into a transparent PNG at the preview's size. | Decision 28 |
| 10a | There is no `inliers` stage and no wrapping script. The studio's `align` stage always passes `--emit`. The page draws the inlier dots over `before_full.jpg` from `geometry.json`; the view computes the share inside the subject polygon in plain Python, so a new polygon needs no rerun. | Decision 28 |
| 13a | The import into `fixtures/` is a script stage, `import_fixture`, run on his click: `scripts/research/fixture_import.py --before A --after B --name <group>_<n> --out <job>/fixture_import.part`. The script copies the two photos to `fixtures/<name>_S.<ext>` and `_F.<ext>`, refuses a name that exists, checks both sha256s after the copy and writes `import.json` with a draft row for `fixtures/MANIFEST.md`. The job then writes `requests/import_<stamp>.json` with that row; a session appends the row to the tracked file. | His third answer. The sentence added to `AGENTS.md`: the import stage is the one path by which the studio writes outside `benchmarks/runs/` and the job folders |
| 14a | The `align` stage takes the seven fine-tune knobs, folded under "fine-tune by hand", with the ranges the tool's help states. A change reruns the alignment (about 4.5 s on match_4); the knobs ride the record. | Decision 29 |

The argv of part 1 becomes:

```
align    .venv/bin/python reveal.py align <A> <B> --out <job>/align/<mode>.part --mode <mode> --emit [--subject "x,y;…"] [--dx … --dy … --rot … --scale … --kh … --kv … --exposure …]
render   .venv/bin/python reveal.py align <A> <B> --out <job>/<pair>/<name>.part --mode <mode> --video --style <style> --aspect <aspect> --seconds <seconds> [--frame before|after] [--subject …] [the fine-tune values of the reviewed alignment]
```

The mode `surface` and `--frame` appear in the studio's choices only when the tool offers them (`reveal.py align --help`, read by the integration test). `inliers.json` of part 1 is `geometry.json`; the `inliers` summary in the align view is computed from it.

## Part 2: the page's new structure on the three flows that exist (builder P1)

The spec is `c_ux_critique.md`, from "The proposal" to "How the align flow sits": structure 2. Read it whole, with `c_function_inventory.md` as the contract that nothing is lost. The rulings below settle what it left open.

| # | Ruling | Why |
|---|---|---|
| 30 | Structure 2 is built in the critique's own order, steps 1 to 6. Each step leaves a page that works. Step 5's Judge panel comes last and only if steps 1 to 4 and 6 pass the parity crawl; the drawing tool of step 5 belongs to part 3. | The first three steps carry most of the gain |
| 31 | The strip is compact by default (one 44 px row, three groups). A switch in the job's head, beside strip and graph, brings back today's large tiles; the choice is kept in `localStorage`. | The owner chose the restructure; the 96 px strip is `DESIGN.md`'s signature, so it stays one press away until his eye decides |
| 32 | `FLOW_UI[flow].groups` and `FLOW_UI[flow].next(view)` are the two new entries per flow, in the shapes the critique gives. `next` is a pure function of the job view. The bar holds the only amber button of a screen. | The views' JSON is pinned by `tests/test_loop_snapshot.py`; grouping and the next step are computed in the page |
| 33 | "Build the page without a second look" is one press in the bar. It sends the page's override, and the page prints the override, as today. | The review gate's rule of `STUDIO.md` section 4 is kept; the path to it is shorter |
| 34 | The page speaks to its reader as "you". Display words follow the critique's table ("not yet" for `none`, "still 1 not lined up" for `k1 identity`); the key stays in the hint and in the record. Registry sentences in Python are not rewritten in this part. | Friction 12; the loop's sentences are pinned by the snapshot |
| 35 | New hint rows live in a new table, `registry/hints_shell.py`, merged by one line in `registry/hints.py`. The loop's pinned hint digest does not move. | Two other builders edit the registry today |
| 36 | The starter plan is made in the page from the playbook's first recipe (`loops.md` section 4) and saved through the existing plans route with "starter" in its words. It names no scene. | Friction 4; "never overfit" |
| 37 | The page-side halves of the leftovers go to this builder: T87's `alertMsg`, T93's dead handlers, T104, T106's key, T107, T118's row text, T121, N2 (`c_leftovers.md`, sections 2 and 5, and the list in `c_leftovers_build.md`). | They edit the same files |

Parity is checked after each step: the crawl of `c_ux_drive/` against `c_function_inventory.json` (ids, chips, read-only keys), 0 hint misses, the 31 keyboard rows, and the selectors that `studio/tests/acceptance/` uses.

## Part 3: the align panels and the drawing tool (builder P2, after parts 1 and 2)

| # | Ruling | Why |
|---|---|---|
| 38 | `web/js/align.js` and `web/css/align.css` register `FLOW_UI.align` with the groups Prepare (`import`, `align`), Compare (`review`), Save (`render`), and the `next` rows the critique lists ("Line them up"; after a refusal "They share too little detail. Try the loose match?"; "Compare them"; "Save the clip"; "Save the photos"). | `c_ux_critique.md`, "The next bar" |
| 39 | The start screen's first tile is "Line up a before and an after". Its form takes a fixture pair's name or two paths, as the pair's form does. | Part 2's start screen |
| 40 | The review opens in the wipe with After on the left and Before on the right. The sources are the two previews at fit and the two stills at 1:1 and 2×; the difference mode reads the previews. | Reveal's slider; two 45-megapixel stills would cost about 180 MB each in the difference mode |
| 41 | The drawing tool is one new file, `web/js/draw.js`: a box and a polygon on the viewer's picture, each use with its own pixel space (the critique's table under "Viewer"). In part 3 it serves the subject polygon on `before_full.jpg` and the keep boxes on After, saved through the annotations route. The loop's lock windows and the measure's boxes use it when their fields are focused; their text fields stay editable. | Friction 9; `STUDIO.md` section 14's "subject" stage |
| 42 | The inlier map is a viewer source: `before_full.jpg` with the dots drawn by the page, the polygon over it, and the line "N of M inliers inside the subject". The change mask is an overlay with an opacity. | Decision 10a |
| 43 | Fine-tune by hand is a folded part of the align settings (decision 14a) with "reset" and the rerun in the bar. | Reveal's page offers it |
| 44 | The export panel lists the saved clips with a download link each, and "save the photos" links the two stills with the `download` attribute. | Reveal's page offers both |

## Ownership (a file outside your column is not yours)

| Builder | Owns | Shared files it may edit, small hunks only, re-read first |
|---|---|---|
| W2-A, the leftovers (running) | the package's Python and `studio/tests/` for the rows of its brief; `scripts/research/loop_seq.py` | — |
| T1, the slice (running) | `reveal.py`, `harness.py`, `scripts/research/wall_pairs.py` | — |
| P1, the page | every file under `web/` except `align.js`, `align.css`, `draw.js`; `registry/hints_shell.py`; its text tests | `registry/hints.py` (the merge line), `tests/test_registry.py` and `tests/test_server.py` (the pinned lists and counts) |
| C1, the align backend (after W2-A) | `registry/align.py`, `registry/hints_align.py`, `runner/argv_align.py`, `views/align.py`, `server/routes_align.py`, `jobs/annotations.py`, `scripts/research/fixture_import.py`, the fakes, its tests | the files of `c_align_research.md` part 5's second table, except those under `web/` |
| P2, the align panels (after P1 and C1) | `web/js/align.js`, `web/css/align.css`, `web/js/draw.js` | `web/index.html`, `web/js/viewer.js`, `web/js/strip.js`, `web/js/inspector.js` (the hooks C1's research names), `registry/hints_align.py` |

## Open questions

None blocks a builder. For the owner's eye after the build: the compact strip against the large one (ruling 31); the director's 16 measures as words; the main-knob split of the inspector.

## Part 5: the wall stages on the research script (builder C2, after C1; the panels with part 3)

The tool's slice is built (`c_tool_build.md`): the mode `surface`, `--frame after`, `--emit` and the fine-tune inputs exist in `reveal.py`, and `wall_pairs.py` takes its inputs by arguments. The smooth field, the completion and the three clips stay in that script by the owner's answer. Two stages bring them to the align flow.

| # | Decision | Why |
|---|---|---|
| 45 | A stage `finish`, titled "completed export", runs `wall_pairs.py render-after`. It reads the fit of a finished `surface` alignment (`H.npy`, `matches.npz` in `<job>/align/surface/`) and refuses, before the script starts, when none exists. | `STUDIO.md` section 14's render with the field; the accepted look of the wall pairs needs the field and the completion |
| 46 | `finish` writes into `<job>/<pair>/finish_<name>/` and is never overwritten. The Runner's never-overwrite rule reads a stage flag (`keep: true`) as well as the name `render`. | The rule is keyed on the name today (`runner/process.py`); a completed export is a deliverable like a render |
| 47 | Its knobs: `name`; `field`, the width in px of the smooth field (default 0, the homography alone; the help states no range); `win45` (optional, `X,Y,W,H` in AFTER px). The subject polygon and the keep boxes come from the job's annotations. | `wall_pairs.py --help` |
| 48 | A run with `field` above 0 carries the chip "field ungraded" until a skeptic's answer names that export. | Section 14: a correction to a fit is graded by a measure that does not share the fit's method |
| 49 | A stage `measure`, a branch under `finish`, runs `wall_pairs.py verify-after` on one export and shows the joints per zone with the control shift's reading beside them. | Section 14's measure |
| 50 | The skeptic is the request stage the other flows have, with the kind `skeptic` and the two exports to compare. An align job that holds a `finish` export gains the group Judge (`skeptic`); a job without one keeps the three groups of the core. | Section 14; `c_ux_critique.md`, "How the align flow sits" |

The argv:

```
finish   .venv/bin/python scripts/research/wall_pairs.py render-after --out <job>/<pair>/finish_<name>.part --fit <job>/align/surface --before <A> --after <B> --wall "<polygon>" [--keep X,Y,W,H …] [--win45 X,Y,W,H] --field <field> --progress
measure  .venv/bin/python scripts/research/wall_pairs.py verify-after --out <job>/<pair>/finish_<name>/measures/<stamp>.part --fit <job>/align/surface --before <A> --after <B> --wall "<polygon>" --field <field of that export>
```

The builder reads the script for the exact inputs of `verify-after` and for the names of the files each command writes, and reports any difference from this sketch.

Acceptance of part 5, on the fixtures `wall_1` and `wall_2` with the polygons of `wall_pairs.py`'s constants:
- `align` in `surface` logs 423 and 169 groove inliers and held-out RMSE 1.18 and 1.41 px; the tile reads `done`, never "below the bar".
- `finish` with `field` 200 writes the three clips and the coverage mask with the md5s of `wall_method.md`, and `after.png` and `before_aligned.png` with the pixel md5s of `c_tool_research.md` part 7.
- `measure` on `wall_1` reads the control shift of (2.0, −1.5) px within 0.2 px.
- A `finish` run in a job with no `surface` alignment answers 409 with a sentence that names the alignment.
