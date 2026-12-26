---
reader: the main thread that commits phase C, then the builder of the align panels, cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_align_build.md (gitignored). Its author is the builder of the align flow's backend (Opus 5.6). Its brief is briefs/w3a_align_backend.md. The evidence stays beside the original: the align jobs under benchmarks/runs/2026-12-26/studio/. For the record: the code is in commit 8d04591. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the builder of brief C1 (w3a_align_backend.md), Opus 5.6. Nothing was committed or pushed. No server ran on 8380. No file under web/ and neither tool was edited. -->

## Findings: the align flow's backend

Verdict: the align flow works end to end on the real `reveal.py` (md5 f91df397f94e33ebba0460fbcb2c2b08). Every decision of the brief is built, and no assertion waits for the tool. `make -C studio qa` is green with 655 unit tests, and `make -C studio test` passes 687. The acceptance test passed twice, in 87 s and 69 s.

Asked of the main thread:
1. Rule on one chip. In the surface mode the tool can refuse with "The relief on the subject is too faint or too regular…". Decision 8 reads only "Could not find enough" as a refusal, so that run shows `failed` with its reason. I kept decision 8.
2. Accept one file the design does not list, `media/align.py`. The mask route needs cv2, and only `media/` may import it.
3. Read my choice on `config.py`. You asked for the field's environment name, "in the same form as the other script paths". No script path has an environment name, so `fixture_import` has none either.
4. Commit `scripts/research/fixture_import.py` together with the tests. `conftest.py` copies it from the real repo into every tmp root, so without it every unit test fails in its setup, on GitHub too.
5. Sync the documents listed near the end. I touched none of them.

The flow is enabled, because the acceptance test needs it. The start screen builds its tiles from the page's own table, so it shows no align tile until the panels exist.

Terms. The *tool* is `reveal.py`. The *panels' builder* writes `align.js`, `align.css` and `draw.js` next (P2 in the design note). A *record* is one run of a stage (`stage.json`). The *outline* is the subject polygon drawn on BEFORE. Paths without a folder are under `studio/src/reveal_studio/` or `studio/tests/`.

### Key facts

#### 1. The decisions

| Decision | State | Where |
|---|---|---|
| 1. flow `align`, "align a pair"; one creator for both flows | BUILT | `registry/align.py`, `FLOW`; `jobs/store.py:296`, `create_pair_job(flow=…)` |
| 2. stages import, align, review, render titled "export" | BUILT, with the branch `import_fixture` second | `registry/align.py:101` |
| 3. one folder per mode, `<job>/align/<mode>/` | BUILT | `runner/argv_align.py:93` |
| 4. terminal file `metrics.json`, identity the two stills | BUILT | `registry/align.py` |
| 5. the shared verdict stage takes the same identity | BUILT; the fake's random `id` turned the old identity red first | `registry/common.py` |
| 6. the export is the stage `render`, never overwritten | BUILT | `runner/argv_align.py:123` |
| 7. no review state on an export | BUILT, by `review: False` in the flow's candidate spec | `jobs/candidates.py:168` |
| 8. the chips `refused`, `failed`, "below the bar" | BUILT | `views/align.py:65` |
| 9a. the tool's own mask, served as a transparent PNG | BUILT | `media/align.py:42`, `server/routes_align.py:43` |
| 10a. `--emit` on every alignment; the share computed on each read | BUILT | `views/align.py:155`, `jobs/annotations.py:60` |
| 11. `annotations.json` and its two routes | BUILT | `jobs/annotations.py` |
| 12. the chip "no inlier on the subject" below one tenth | BUILT; its hint never says the fit is wrong | `views/align.py:155` |
| 13a. the copy into `fixtures/`, then the request | BUILT; it never ran on the real `fixtures/` | `scripts/research/fixture_import.py`, `jobs/grades.py:91`, `runner/process.py:398` |
| 14a. seven fine-tune knobs in one group | BUILT | `registry/align.py:51` |
| the export's frame, `after` by default | BUILT | `registry/align.py`, `STUDIO_FRAME` |

#### 2. The gates

| Gate | At the start | At the end |
|---|---|---|
| `make -C studio qa` | 586 unit tests passed at 14:18 (`make test-fast` only) | exit 0, 655 unit tests in 155 s; 3 import contracts kept; vulture, deptry, pip-audit and prose clean (14:41) |
| `make -C studio test` | 613, by the leftovers builder | exit 0, 687 passed in 158 s (14:44) |
| the acceptance test, alone | — | passed at 14:33 and at 14:45 |

The first `qa` run stopped at vulture on an unused name in `media/align.py`; I fixed it and ran the whole gate again. The two page tests the brief expected to be red were green in every run of mine. `tests/test_loop_snapshot.py` is untouched and green.

#### 3. The acceptance on the real tool (real-pair-VERIFIED)

| Step | Observed |
|---|---|
| match_4 strict, twice | 481 · 0.79 px · 94; the stills 27c57e67… and 6691c6d4…; the second run says unchanged |
| match_4 loose | 580 · 1.4 px · 82; the strict stills untouched |
| the inlier map | 481 points, 0 inside an outline I read off the painted door |
| export wipe 9:16 on BEFORE's frame | 7c8c5f5f965a36bff6de9698ae38261a, 137 frames, 1080×1920; the same name again answers 409 |
| export on AFTER's frame (the default) | `after.png` at 2149×2686, no `before.jpg` |
| `dx` 0.2, then `dx` −0.01 with `exposure` 40 | the first is refused and the strict result stands; the second moves the still, and the next export carries both values |
| mismatch_3 | `refused` with the reason; no folder left |
| wall_2 strict, across a server restart | re-attached, 86 inliers, 0 on the wall |
| wall_2 in the surface mode | 409 without an outline; then 169 groove inliers, 86 of 93 held-out windows, 1.41 px |
| the originals and the listing of `fixtures/` | unchanged |

A separate drive ran the HEIC pair match_1: 368 inliers, 0.74 px, 95, and all four viewer pictures open. The job view answers in 3 to 12 ms on finished jobs.

#### 4. The mutations

I applied 21 mutations and each turned its named test red. One was the old identity under the fake's random `id`, in the tree. The other 20 ran in a scratch copy of the package. One of these stayed green at first: the outline test had only vertical edges, so a wrong crossing on a slanted edge passed. The test now has a triangle, and the mutation turns it red.

| Area | Mutations applied in the copy |
|---|---|
| argv | one folder for every mode; the export with the outline drawn now; the export without the reviewed values; a space for the equals sign |
| knobs | no rule for an unset knob; `exposure` at 0 by default; the tool's own default for `frame` |
| chips and share | the record's state as the chip; `passed` not read; the slanted edge; the chip's floor turned round |
| annotations, routes, creator | no size check; the opaque mask served; the pair flow's reserved names |
| review state and requests | every export unjudged; `after_done` without its import branch; `done` without a request; `import` as a skeptic-shaped request |
| `fixture_import.py` | the catalogue's rows not read; the clean-up only after a refusal |

### What the panels' builder needs

#### Routes

| Route | Answers |
|---|---|
| `POST /api/jobs` with `{"flow": "align", "fixture"}` or `{"flow": "align", "a", "b", "seq"}` | 201; `a` is BEFORE, `b` is AFTER; a pair named `align` or `fixture_import` is a 400 |
| `GET /api/jobs/<id>` | the job view, with the align view under the key `align` |
| `GET /api/jobs/<id>/align` | the align view alone |
| `GET /api/jobs/<id>/align/mask/<mode>.png` | the mask: magenta, transparent elsewhere, at the preview's size |
| `GET /api/jobs/<id>/annotations` | the list |
| `POST /api/jobs/<id>/annotations` with `{"annotations": [...]}` | the whole list replaces the file; 200 with `{"ok", "annotations"}`, or 400 with the reason |
| `POST /api/jobs/<id>/requests/import` | 201 with the request's name, the existing one if there is one; 409 before a copy |
| `POST /api/jobs/<id>/stages/<import_fixture, align or render>/run` | the shared run route |
| `GET /api/jobs/<id>/render/full/<name>` | an export: `frames`, `canvas`, `fps`, `steps`, `decode`, `files` |

#### The align view of a match_4 job after both modes (trimmed; `…` stands for `/api/jobs/align_match_4_20261226-144410`)

```
{"modes": {
  "reshot": {"mode": "reshot", "state": "done", "chip": "done", "record": "20261226-144410_align",
    "done_record": "20261226-144410_align", "reason": null, "last_attempt": null, "wall_s": 4.2, "unchanged": false,
    "metrics": {"method": "sift", "inliers": 481, "rmse_px": 0.79, "ecc_rho": 0.9461, "peripheral_ssim": 0.539,
      "sharpness": 0.254, "local_max": true, "edge_overlap": 0.919, "luma_distance": 0.1154, "residual": false,
      "changed_pct": 28.3, "passed": true, "confidence": 94},
    "auto_exposure": 70, "note": "", "tune": {}, "limits": {"shift": 0.05, "rot": 3.0, "scale": 0.06},
    "params": {"dx": 0.0, "dy": 0.0, "rot": 0.0, "scale": 1.0, "kh": 0.0, "kv": 0.0, "exposure": 70},
    "stills": {"before": "…/file/align/reshot/before.jpg?m=27c57e67", "after": "…/file/align/reshot/after_aligned.jpg?m=6691c6d4",
      "preview_before": "…/preview_before.jpg?m=de9454dd", "preview_after": "…/preview_after.jpg?m=59f0ff46"},
    "before_full": "…/file/align/reshot/before_full.jpg?m=fe49e80d",
    "geometry": "…/file/align/reshot/geometry.json?m=221e3b45", "mask": "…/align/mask/reshot.png?m=3a3d93e8"},
  "loose": {the same keys; 580, 1.4, 82}, "surface": null},
 "inliers": {
  "reshot": {"mode": "reshot", "method": "sift", "inliers": 481, "rmse_px": 0.79, "passed": true, "held_out": null,
    "size_a": [1960, 2450], "size_b": [2149, 2686], "crop": [13, 6, 1938, 2428], "full_scale": 0.9795918367346939,
    "points": 481, "inside": 0, "share": 0.0, "chip": "no inlier on the subject",
    "geometry": "…/geometry.json?m=221e3b45", "picture": "…/before_full.jpg?m=fe49e80d"},
  "loose": {… "points": 580, "inside": 1, "share": 0.0017 …}, "surface": null},
 "annotations": [{"id": "subject_1", "still": "A", "kind": "polygon", "role": "subject",
    "pts": [[690, 420], [1285, 420], [1285, 1865], [690, 1865]],
    "image": {"sha256": "e9c5e9a4…", "w": 1960, "h": 2450}, "label": "", "at": "2026-12-26T14:44:21.760", "stale": false}],
 "sources": [
  {"key": "reshot.after", "mode": "reshot", "label": "After", "path": "…/preview_after.jpg?m=59f0ff46", "w": 1117, "h": 1400,
   "full": {"path": "…/after_aligned.jpg?m=6691c6d4", "w": 1938, "h": 2428}},
  {"key": "reshot.before", "label": "Before", … with "full"},
  {"key": "reshot.mask", "label": "Change mask", "path": "…/align/mask/reshot.png?m=3a3d93e8", "w": 1117, "h": 1400},
  {"key": "reshot.inliers", "label": "Inlier map", "path": "…/before_full.jpg?m=fe49e80d", "w": 1920, "h": 2400},
  … the four of loose],
 "exports": [{"name": "reshot_wipe_9x16", "path", "record", "mtime", "md5_mp4": "912aa4fc…", "mode": "reshot", "style": "wipe",
   "aspect": "9:16", "seconds": 4.6, "frame": "after", "metrics": {…}, "params": {…},
   "files": [{"name": "transition.mp4", "kind": "clip", "url": "…/file/match_4/reshot_wipe_9x16/transition.mp4", "bytes": 1438779},
             {"name": "after.png", "kind": "photo", …}, {"name": "before_aligned.png", "kind": "photo", …},
             {"name": "before_coverage.png", "kind": "mask", …}]}],
 "fixture": null}
```

#### How to read it

- **A run.** `chip` says what the mode holds. When the last run left no result and an earlier one stands, the chip and the numbers are the earlier one's, and `last_attempt` says what happened. A mode that never finished holds only `mode`, `state`, `record`, `reason`, `chip`, `last_attempt` and `wall_s`, with `metrics` and `stills` null. A surface run adds `outline_moved`.
- **The dots.** Fetch `geometry`; draw each of `points_a` times `full_scale` on `picture`. The points are not in the polled view. In the surface mode they are the held-out windows that agree.
- **The outline.** Send pixels of the full photo, with `image: {w, h}` from `size_a`; divide what you draw on `picture` by `full_scale`. Once an alignment ran, another size is a 400. `sha256`, `id` and `at` are filled in when absent. A keep box is `{"still": "B", "kind": "box", "role": "keep", "pts": [corner, opposite corner]}` with `size_b`.
- **The surface mode needs a picture first.** `before_full.jpg` exists only after a strict or a loose run, even a poor one. A refused pair has no picture to draw on: a JPEG or PNG fixture can use `file/fixtures/<name>`; a photo given by path has only its 192 px thumbnail.
- **An export** repeats the last finished alignment of its mode: that run's fine-tune values and its outline, not the ones on the page now. Send the mode on screen with every export: without a finished run of the mode it exports the automatic fit.
- **The hints of a failed tile.** The tile sets `chip_key` for "below the bar" and `ready` only, so `failed` and `refused` show the shared rows. For `align.failed` and `align.refused`, key the chip from `modes[mode].chip`.

#### Knobs

- `align`: `mode`, then seven with `group` "fine-tune by hand": `dx`, `dy`, `rot`, `scale`, `kh`, `kv`, `exposure`. Their default is null, which means unset; the server takes null or an empty text. `range` holds the strict limits and `range_by_mode.loose` the wider ones. The surface mode has the strict limits.
- `render`: `name`, `mode`, `style`, `aspect`, `seconds`, `frame`. An empty name becomes `<mode>_<style>_<aspect>`, and a taken name is a 409.
- `import_fixture`: `name`, as `<group>_<n>`. A job made from a fixture answers 409.

#### Tiles and hints

`review` reads `ready` once an alignment finished. The tile keys beside the shared ones are `chip_key` (`align.below_the_bar`, `align.ready`), `warnings` (`align.no_inlier_on_subject`) and `last_attempt`.

`registry/hints_align.py` holds 71 rows, 37 controls and 34 chips and measures:
- knobs: `control.align_<knob>`, `control.align_export_<knob>`, `control.align_fixture_name`;
- the form: `control.align_` with `new_job`, `pair`, `before`, `after`, `job_name`, `create`;
- the panels: `control.align_` with `run`, `loose`, `surface`, `tune_fold`, `tune_reset`, `compare`, `mask`, `map`, `draw_subject`, `draw_keep`, `shape_remove`, `export_run`, `save_clip`, `save_photos`, `fixture_run`, `fixture_request`;
- chips: `align.` with `below_the_bar`, `refused`, `failed`, `no_inlier_on_subject`, `outline_moved`, `stale_shape`, `last_attempt`, `unchanged`, `ready`;
- measures: `align.` with each of the 13 metric names, and `params`, `auto_exposure`, `share`, `held_out`, `wall`, `export_frame`, `coverage`, `steps`, `decode_frames`, `decode_size`, `decode_fps`, `decode_darkest`.

### Relevant artifacts

| path | symbol | purpose |
|---|---|---|
| `registry/align.py`, `registry/hints_align.py` | `ALIGN_STAGES`, `FLOW`, `HINTS` | new |
| `runner/argv_align.py` | `argv_align`, `argv_render`, `argv_import_fixture`, `reviewed` | new |
| `views/align.py` | `align_view`, `run_view`, `TILES`, `render_view` | new |
| `jobs/annotations.py`, `media/align.py`, `server/routes_align.py` | `load`, `save`, `inside`; `picture_size`, `mask_overlay`; four rows | new |
| `scripts/research/fixture_import.py` | `check`, `copy_pair`, `draft_row` | new; standard library only |
| `test_align_flow.py`, `test_server_align.py`, `integration/test_reveal_help.py`, `acceptance/test_c_align_flow.py` | 62, 7, 5 and 1 tests | new |
| `fakes/reveal.py` | the whole file | rewritten with the real options, files and numbers |

Shared files, small hunks:
- named by the design: `registry/flows.py`, `registry/common.py`, `registry/hints.py`, `jobs/store.py`, `jobs/candidates.py`, `jobs/grades.py`, `runner/argv.py`, `views/job.py`, `views/render.py`, `server/routes.py`;
- approved by you today: `runner/process.py` (`after_done`, and the reason in `finalize`), and `config.py` with the "fixture copy" row in `cli.py`;
- wider than the design's line for it: `coerce` in `runner/argv.py` reads null or an empty text as unset, for any knob of any flow whose default is null. Only the seven fine-tune knobs have such a default today;
- tests: `conftest.py`, `test_cli.py`, `test_config.py`, `test_flows.py`, `test_jobs.py`, `test_pair_flow.py`, `test_registry.py`, `test_runner.py`, `test_server.py`, `test_views.py`.

Four of these tests are not on the research's list of tests red by design. `test_pair_flow.py` pinned the old identity. `test_registry.py`, `test_jobs.py` and `test_runner.py` used `align` as their example of an unknown flow; they use `warp` now.

### Choices the design left open

| Point | What I built | Why |
|---|---|---|
| `POST …/requests/import` | the shared requests row hands the kind to `write_import_request`; one request per copied pair | that row matches before the flow's rows; the route is also the way back when the first write failed |
| the fine-tune flags | `--dx=-0.01` as one argument | argparse refuses `--dx -1e-05` |
| `unchanged` in a run | computed per mode | the record compares with the stage's last run in any mode |
| the draft row | the four measured columns read "to fill"; the request carries the metrics of each alignment | the script has no measurements, and "not run" would be false |
| an export of a mode that never finished an alignment | it runs, on the automatic fit nobody reviewed; the knob `mode` starts at `reshot` | the design names no refusal. Ask for a 409 if you want one |
| the mask route | writes its cache under the Runner's state lock | a rerun replaces that folder under the same lock |

### Documents to sync

- `studio/ARCHITECTURE.md`: the new modules, the fourth flow, the routes (4 more rows), the stage names, the test counts, the fakes' table.
- `studio/GUIDE.md`; the acceptance line in `studio/Makefile` (now five drives); the description in `studio/pyproject.toml` (it names three flows).
- `.claude/conventions/studio.md` and `contracts.md`: the layout, the align view, `annotations.json`, the request kind `import`, a job's `align/<mode>/`.
- `STUDIO.md`: section 7's align row and section 14's chip rule. (`AGENTS.md` has its sentence already.)
- `studio/.importlinter`: `fixture_import` and `wall_pairs` are not on its list of scripts the package never imports.

### Constraints discovered

- Part 5 of the design note adds a stage `finish` whose exports need a skeptic. `review: False` covers the whole flow, and the candidate reader lists only folders that hold `metrics.json`. That builder needs a rule per export.
- An older studio server lists an align job in its rail and answers 404 when the job is opened. The owner's server on 8380 needs a restart after the commit. Read in the code, not run.
- The tool prints no `PROGRESS` line, so a running alignment shows its elapsed time only.

### Confidence: 92%

Tiers: real-pair-VERIFIED for the table of section 3 and the HEIC pair; harness-tested (the fake and a tmp root) for the chips, the annotations' refusals and the copy into `fixtures/`. Lower on how the view fits the panels, since no page has read it.

### Gaps

- **The copy into `fixtures/`** ran on a tmp root only, as ordered. A server stopped or a run cancelled in the milliseconds between the last hard link and `import.json` leaves both photos in place with no record of them. Read, not reproduced.
- **No browser** opened an align job.
- **DNG and ARW** files did not run; none exists to test. A HEIC pair has no thumbnail before its first alignment.
- **"Below the bar"** has shown on the fake only. Its real case is the strict run of wall_1, a pair that never went through the studio.
- **Seven align jobs** of today's test runs and one drive, and one of match_1, stay under `benchmarks/runs/2026-12-26/studio/` (gitignored, about 340 MB). I deleted nothing.
- **Tool failures.** One `radon` listing broke on a closed pipe; the same command passed inside `qa`. No cold reader without session context read this report.
