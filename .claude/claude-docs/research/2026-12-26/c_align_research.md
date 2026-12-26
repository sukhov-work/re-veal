---
reader: the main thread that writes the phase C design note, then a cold session through the research copy
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_align_research.md (gitignored). Its author is the align research subagent (Opus 5.6). Its brief is briefs/w1a_align.md. The evidence stays beside the original: align_probe/. For the record: built from: decisions 1 to 14 of c_design.md. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the W1-A research subagent (Opus 5.6), read-only on the repo. It wrote this file and the folder align_probe/ beside it. -->

## Findings: align

Verdict: the core of the align flow can be built on `reveal.py` as it stands. match_4 gives 481 inliers, 0.79 px and confidence 94 from the CLI, on two runs (real-pair-VERIFIED). Two parts of phase C need new flags in the tool: the "Fine-tune by hand" sliders and the wall pairs' stages of `STUDIO.md` section 14. The inlier map needs a flag or a script that wraps the tool.

Asked of the main thread:
- Name the export stage `render`, titled "export", so the Runner's overwrite rule covers it.
- Give each mode its own folder, since a rerun replaces a stage's folder.
- Change the section 14 chip rule: it fires on match_4, a correct alignment.
- Copy Reveal's own mask algorithm for the overlay, in place of the Lab difference of section 7.
- Pass the list "What the studio needs from the tool" (end of part 7) to the parallel track that researches the tool.

Open for the owner:
- Do the seven fine-tune sliders come to the studio? They need new flags in `reveal.py`.
- May the studio write into `fixtures/`? He approved the copy on 2026-11-04; the hard constraint written on 2026-11-05 leaves it out.

Terms. The Runner is `studio/src/reveal_studio/runner/process.py`. A stage record is one run of a stage. The tool's slice is the change to `reveal.py` the owner ruled in: the surface fit and the AFTER-frame export (backlog T122 and T123); track W1-B researches it. Studio paths below are under `studio/src/reveal_studio/` unless they start with another folder.

### Key facts

**1. `reveal.py align` as a backend.** The CLI (`reveal.py:2544-2552`):

```
reveal.py align BEFORE AFTER --out OUT [--mode {reshot,loose}] [--video]
                [--aspect {4:5,9:16,16:9,1:1,original}] [--style {wipe,fade}] [--seconds SECONDS]
```

`--help` gives no sentence for any option and states no range. The defaults are `reshot`, `4:5`, `wipe` and 4.6 (`reveal.py:2548-2552`). `export_video` clamps `--seconds` to 2.5–12 (`reveal.py:1451`); `--seconds 1` gave 75 frames.

Files in `--out` for match_4, strict, in write order:

| File | Format | Bytes | md5, or why it varies |
|---|---|---|---|
| `jobs/<16 hex>/` | an empty folder (`reveal.py:1185-1186`) | — | a random name per run |
| `preview_before.jpg`, `preview_after.jpg` | JPEG q88, long edge 1400 (`:1389-1397`) | 437,842 and 380,750 | the same on both runs |
| `before.jpg` | JPEG q95, 1938×2428, cropped (`:1405-1414`) | 2,070,592 | 27c57e6703f827d0c3bb353ab0a8e09d |
| `after_aligned.jpg` | the same size | 1,789,062 | 6691c6d40d276019409ce5ecc075e29e |
| `transition.mp4`, with `--video` only | H.264 yuv420p, 30 fps, 137 frames (`:1450-1464`) | see below | see below |
| `metrics.json`, last (`:2530`) | the whole `Job.status()` | 745 | changes on every run: it holds the random `id` |

The runs, on this laptop at load average 3 to 8 because other tracks were working:

| Run | Exit | Wall (s) | Result |
|---|---|---|---|
| match_4 strict, twice | 0 | 4.37, 4.45 | sift · 481 · 0.79 px · 94; the four JPEGs identical |
| match_4 loose | 0 | 6.96 | sift · 580 · 1.4 px · 82; `before.jpg` 1944×2430 |
| wipe 9:16, twice | 0 | 6.57, 7.17 | 1080×1920, 1,451,025 bytes, md5 7c8c5f5f965a36bff6de9698ae38261a both times |
| fade 4:5, twice | 0 | 5.55, 6.81 | 1080×1350, 2,860,859 bytes, md5 5bd2e23531095cda56ee12d9badff538 both times |
| wipe 4:5 | 0 | 6.85 | 1080×1350, md5 899530234c3dca7c8aa58a5cf12aedce |
| wipe original | 0 | 7.36 | 1532×1920, 1,950,188 bytes, md5 bf3e994e8e8e516e957ee67762bc31fe |
| match_1, two HEIC files | 0 | 7.48 | sift · 368 · 0.74 px · 95; stills 5720×7864, 12 MB each |
| wall_2 strict | 0 | 21.17 | learned · 86 · 1.2 px · 86 |
| wall_1 strict | 0 | 19.80 | learned · 26 · 1.18 px · 40, `passed: false` |
| wall_1 loose | 0 | 19.46 | learned · 76 · 2.91 px · 31 |
| mismatch_3 strict, then loose | 2 | 8.19, 10.66 | refused |

Keys of `metrics.json` (`reveal.py:1218-1227, 1311-1338`):
- Top level: `id state note error metrics params mode limits auto_exposure exports`.
- `metrics`: `method inliers rmse_px ecc_rho peripheral_ssim sharpness local_max edge_overlap luma_distance residual changed_pct passed confidence`.
- `params`: `dx dy rot scale kh kv exposure`. `limits`: `shift rot scale`.
- Absent: the homography, the crop rectangle, the inlier points, the change mask, and the clip's size, fps and frame count.

Exit codes. The `FAILED:` line does not separate a refusal from a failure, against the align row of `STUDIO.md` section 7:

| Case | Exit | Last line | The Runner's state (`runner/process.py:243-253`) |
|---|---|---|---|
| the photos share too little (`reveal.py:697-703`) | 2 | `FAILED: Could not find enough …` | `refused`, right |
| a missing or unreadable photo (`:229-261`) | 2 | `FAILED: File not found: …` | `refused`, misleading |
| any crash inside `run_alignment` (`:1345-1347`) | 2 | `FAILED: Unexpected problem while aligning: …` [read, not run] | `refused`, misleading |
| the video encoder fails (ffmpeg replaced by `/usr/bin/false`) | 1 | a traceback; stills written, no `metrics.json` | `failed`, right |
| a wrong option value | 2 | argparse's line, no `FAILED:` | `failed`, right |
| a fit below the bar (wall_1 strict: 26 inliers, the bar is 30) | 0 | — | `done`, with `passed: false` in the metrics |

The two refusal texts start with "Could not find enough" (`reveal.py:698, 701`). The align view can tell a refusal by that prefix without a tool change. A run below the bar must not read as a plain `done`: the align tile needs a "below the bar" chip from `passed`.

The "unchanged" chip never fires for Reveal. The shared verdict stage compares `metrics.json` (`registry/common.py`, `identity`), whose `id` is random. Its test passes only because the fake writes no `id` (`studio/tests/test_runner.py:591-593`). The identity files must be `before.jpg` and `after_aligned.jpg`.

The CLI also matches the light by itself. On all five pairs that aligned it applied exposure 70 to AFTER (`reveal.py:1307-1309`), and no flag turns it off.

**2. The inlier map.** `align` writes no point anywhere. `_estimate_h` receives the inlier mask from OpenCV and keeps only the count and the error (`reveal.py:481-486`).

| Way | Same inliers as the run | Cost |
|---|---|---|
| A. a default-off output in `reveal.py`, inside the ruled slice | yes | no extra run time. The candidate tuple `(tag, H, inliers, rmse)` is unpacked at `:617-618`, `:641-650` and `:704`; about 20 to 35 lines [estimate] |
| B. a script beside the tool that wraps its functions in one process (my `align_probe/inlier_probe.py`) | yes: 481 from the mask, both stills at the CLI's md5 | no tool edit. A second run (4.1 s on match_4, 18.1 s on wall_2), or it replaces the CLI as the stage's script. It names seven tool functions, so the slice can break it |
| C. `benchmarks/runs/2026-11-17/wall/probe1.py` | no: 2400 px working size, its own error threshold (1.5 times), no candidate ranking | rejected: its dots are not the 481 |

I recommend A, with B as the fallback if the slice slips.

What the probe measured (inlier points in BEFORE's full-resolution pixels):

| Pair | Inliers | Inside the subject | Outside the crop of `before.jpg` |
|---|---|---|---|
| wall_2 strict | 86 | 0 in the wall polygon of `scripts/research/wall_pairs.py:50` | 1 |
| wall_1 loose | 76 | 0 in the polygon of `:44` | 1 |
| match_4 strict | 481 | 0 on the painted box (read off `inliers.jpg`) | 2 |

The two wall rows confirm the first acceptance line of section 14. The match_4 row breaks its chip rule. That rule names the surface fit when under a tenth of the inliers sit inside the polygon. It would fire on match_4, which section 14 itself excludes from the surface fit. Neither the inlier share (0 and 0) nor the confidence (94 and 86) separates match_4 from wall_2. I suggest a neutral chip, "no inlier on the subject: check its edges".

A map needs more than the points:
- The polygon needs BEFORE uncropped, and `before.jpg` is cropped by a rectangle no file records (13, 6, 1938, 2428 on match_4).
- A JPEG or PNG fixture is fine: the file route serves `fixtures/<name>` uncropped at full size (`server/handler.py:49-62`). That covers match_4, wall_1 and wall_2.
- A HEIC cannot be shown uncropped: `cv2.imread` returned None on `match_1_S.HEIC` and `fabra_17_S.heic` today, and a DNG or ARW is untested.
- A photo given by path from outside `fixtures/` is served only as a 192 px thumbnail; its link answers 404 (`server/handler.py:170-183`, `studio/tests/test_server.py:183`).
- No polygon or box can be drawn in the page. Section 14 cites "the lock windows' drawing tool of the loop flow", which does not exist: those windows are typed (`web/js/panels.js:17`). The page's pointer drags are the wipe (`viewer.js:81`) and the director's bars (`director.js:262`).

**3. Reveal's page against the studio's comparator.** The page is `INDEX_HTML` (`reveal.py:1757-2402`).

| Reveal's page | Anchor | The studio today | Needed |
|---|---|---|---|
| Two drop fields for files | `:1939-1951, 2108-2157` | paths or a fixture's name; bodies are JSON up to 2 MiB (`config.py:24`, `server/handler.py:107-113`) | reuse the pair form; a drop needs a new multipart route |
| Mode choice with a hint sentence | `:1953-1961, 2088-2100` | none | the `mode` knob |
| Four progress steps | `:1970-1975, 2160-2186` | progress reads `PROGRESS i n` lines only (`jobs/records.py:46-55`) | the view can read the log's four state lines, or show elapsed time |
| Slider: AFTER left of the seam, BEFORE right | `:1980-1987, 2252-2272` | wipe with source A left and B right (`viewer.js:111`) | see below |
| A sweep on first open, off under reduced motion | `:2273-2283` | none | optional |
| Four numbers, the method in words, a note | `:1990-2001, 2221-2249` | the verdict panel shows 5 of the 13 metrics (`views/pair.py:197`) | an align panel with `changed_pct`, `mode` and `auto_exposure` |
| Seven fine-tune sliders, live preview, reset | `:2003-2035, 2285-2363` | none | tool flags: `align` has no option for any of the seven |
| Save video: 5 shapes, 2 styles, 3 lengths | `:2037-2063, 2371-2378` | none | the export stage |
| Save photos, then automatic downloads | `:2366-2393` | the file route serves inline | a link with the `download` attribute |
| One-click loose retry after a refusal | `:2074, 2194-2199` | none | a button that runs `align` with `mode` loose |

The studio already has what Reveal lacks: single, A/B, onion, difference, fit, 1:1 and 2× (`viewer.js:11-12`).

The wipe's side. The slider and the exported video both show AFTER on the left. In every studio flow A is the start photo, on the left. Choosing AFTER as source A gives the right picture with no code, but the page then labels AFTER "A". A flow entry with side labels ("After", "Before") is the clean fix.

The viewer needs no axis for this. A host stage other than `render` draws the frame alone with the modes above it (`viewer.js:41-58`), from the flow's `sources` list.

One size risk: the difference mode copies both pictures at full size (`viewer.js:125-129`). For match_1 that is about 180 MB per picture (5720 × 7864 × 4 bytes) [computed, not run]. `preview_before.jpg` and `preview_after.jpg` are the safer sources at fit.

**4. The changed-region mask.** `changed_region_mask` (`reveal.py:879-913`) runs up to three times: in `_arbitrate` (`:608`), for the ECC mask (`:711`) and for the metrics (`:1261`). The last one gives `changed_pct` at the 1600 px working size, over the overlap before the crop (`:1330-1331`). It is never written to disk.

`media/overlays.py` draws four director overlays from layer tables: `base`, `elements`, `disparity`, `matte_<id>`. Nothing in it compares two stills. Its route matches every job's `/overlay/(A|B)/…png` and answers 400 to a job of another flow (`server/routes_director.py:32-36, 66`). An align overlay therefore needs another path.

I compared two masks the studio could compute from the two written stills with Reveal's own mask on the same crop:

| Pair | Reveal's share | Lab above 14: share, overlap | Reveal's algorithm on the stills: share, overlap |
|---|---|---|---|
| match_4 | 28.6 % | 25.4 %, 0.65 | 28.9 %, 0.97 |
| match_5 | 53.1 % | 49.7 %, 0.76 | 52.3 %, 0.97 |
| match_1 | 10.3 % | 6.1 %, 0.45 | 10.4 %, 0.98 |
| wall_2 | 58.3 % | 72.7 %, 0.66 | 59.5 %, 0.95 |
| wall_1 | 74.0 % | 83.5 %, 0.78 | 71.8 %, 0.95 |

Overlap is intersection over union. The mask picture is `align_probe/inliers_match_4_reshot/masks_own_lab14_ported.jpg`.

I recommend the third column: a copy of about 45 lines (`changed_region_mask`, `_norm_gray`, `_fill_holes`) in a new `media/changed.py`. cv2 and numpy are allowed there, and the import contract forbids importing `reveal`. The copy must run on the stills reduced to about 1600 px on the long edge, as I ran it: its kernels (5 to 21 px) are sized for that scale. The panel labels it "computed from the aligned stills" and prints `changed_pct` as Reveal's number.

The simplest display is a transparent PNG listed as a viewer source: the onion mode then lays it over BEFORE with an opacity slider. A toggle over the wipe needs a fourth layer in `viewer.js:52`.

A Lab trap: `loop_seq.py`'s Lab distance uses 8-bit Lab (`scripts/research/loop_seq.py:2064-2068`). On match_4 it reads 47.8 % above 14; true Lab units read 27.1 %.

**5. The package's places for a fourth flow.** New files:

| File | Holds |
|---|---|
| `registry/align.py`, `registry/hints_align.py` | the stages, the knobs, the candidate spec; hint rows under `control.align_` and `align.` |
| `runner/argv_align.py` | one function per script stage |
| `views/align.py` | tiles, `extras`, the align view, the render view |
| `server/routes_align.py` | `GET …/align`, `GET …/align/mask/<mode>.png` |
| `media/changed.py` | the mask |
| `web/js/align.js`, `web/css/align.css` | panels, sources, wiring, the new-job form |
| `studio/tests/`: `test_align_flow.py`, `test_server_align.py`, `integration/test_reveal_help.py`, `acceptance/test_c_align_flow.py` | the four test files |

Shared source files to edit:

| File | What to touch |
|---|---|
| `registry/flows.py:14, 18` | the import and `ALL_FLOWS`, with `align` last |
| `registry/hints.py:1189` | `merge_hints(…)` |
| `registry/common.py` | `VERDICT_STAGE["identity"]` |
| `jobs/store.py:79-101, 281` | `create_job`'s dispatch; `create_pair_job` generalized by flow, or a sibling |
| `jobs/candidates.py:186` | `fields` reads top-level keys; Reveal's numbers sit under `metrics` |
| `runner/argv.py:166-177` | the import and the `flows` table of `builder_of` |
| `views/job.py:20, 26, 28` | the import, `TILES`, `EXTRAS` |
| `views/render.py:89-93` | `RENDER_VIEWS` |
| `server/routes.py:27, 226` | the import and the `ROUTES` sum |
| `web/index.html:7-12, 50-60` | one stylesheet; one script before `boot.js` |
| `web/js/inspector.js:16` | the sentence about drafts, shown under any stage named `render` |
| `web/js/strip.js:6, 14` | a job opens on `render`; an align job should open on `align` |
| `web/js/viewer.js:52, 111-116` | side labels, and the mask layer if chosen |

The documents follow: `studio/ARCHITECTURE.md`, `studio/GUIDE.md`, `.claude/conventions/studio.md` and `contracts.md`. `config.py` and `cli.py` need nothing: `Settings.reveal` and its `check` row exist (`config.py:68`, `cli.py:134`).

Tests that go red by design and must be updated:

| Test | Pins |
|---|---|
| `studio/tests/test_flows.py:22, 68-69` | the list of three flows; the verdict's identity |
| `studio/tests/test_server.py:82-102, 363, 399` | the script and stylesheet lists; the route sum; the "registered but not built yet" message |
| `studio/tests/test_jobs.py:367` | the same message |
| `studio/tests/test_views.py:525-531` | the exact `RENDER_VIEWS` |
| `studio/tests/test_registry.py:170-171` | the `HINTS` count and set |

`studio/tests/test_loop_snapshot.py` must not move. It pins, for the loop only:
- the argv, output paths and inputs of nine runs;
- the ten tiles of three job states, each with its exact key set (17 keys on every tile, and a few per stage);
- the rail row's 16 keys, the `round.json` keys, and the round's files.

So no key may be added to `base_tile` (`views/base.py:81`) or `job_row` (`views/job.py:158`). An align key goes on the align tile or in `extras`.

How a stage's name changes the Runner's rules:

| Name | Effect |
|---|---|
| `render` | never overwritten (`runner/process.py:118-121`); waits for an ungraded round (`:90-98`); fills the rail's chip (`views/job.py:174`); every full render reads `unjudged` until a skeptic answers (`jobs/candidates.py:184`, printed by the rail and `viewer.js:55`) |
| any other name | a rerun deletes the finished folder and replaces it (`:231`), so a loose run would erase the strict result in a shared folder |
| `verdict` | goes to `argv_common` before the flow's own module (`runner/argv.py:171-172`); pinned at no knobs (`test_flows.py:59`) |
| `crop` | collides with a loop plan key (`registry/schema.py:50`, `registry/rulings.py:102-105`) |

**6. Photo import into `fixtures/`.** Today a pair job takes two paths, symlinks them under the job's `raw/` and hashes them (`jobs/store.py:249-321`). Nothing writes `fixtures/`, and no code parses `fixtures/MANIFEST.md`.

The row format has seven columns: `id | before | after | mode | class | exercises | expected`. The files are `<group>_<N>_S.<ext>` and `_F.<ext>`. The groups `match` and `mismatch` are swept by `scripts/bench_transitions.py`; other groups are not. `mode`, `before`, `after` and Reveal's half of `expected` can be filled from an align run. `class` needs `transitions.py`; `exercises` needs a person.

What reads which format:

| Format | `reveal.py` | The studio's own cv2 |
|---|---|---|
| JPEG, PNG | yes | yes |
| HEIC | yes; two 48 MP files aligned in 7.5 s | no; `preview_before.jpg` after the first align is the picture to show |
| DNG, ARW | through rawpy (`reveal.py:230-245`) | untested |

No DNG or ARW file has been decoded in a test (`fixtures/MANIFEST.md`, "Wanted next").

The constraint conflict. On 2026-11-04 the owner answered question 5 of `STUDIO.md` section 10 with "Per your recomendation". That question (commit bf72dbf, line 173) read: "import photos into `fixtures/` and run the readers: recommended yes". It pointed to `research/2026-10-20/ui_design.md:294-296`, whose recommendation adds that "the session appends the MANIFEST row (a tracked file)". The phase C row of the same commit says something else: the pair "appears in `fixtures/MANIFEST.md` as a draft row the session confirms". So he approved the copy; who writes the row is stated two ways.

The sentence "writes only under `benchmarks/runs/` and the job folders" entered `AGENTS.md` a day later (commit 93af7e9) without an exception for the import.

| Design | Who writes what | Needs from the owner |
|---|---|---|
| 1. request | The studio writes the draft row and the two paths as a request file in the job. The session copies the photos and appends the row. | nothing; the constraint stands. The row appears only after a session |
| 2. copy by a script, row by the session (recommended) | On his click the studio runs a small new script as a stage. It copies the two photos under a new name, refuses an existing name, and checks the sha256s. The draft row waits in a request file. | one sentence added to the constraint, for a copy he already approved |
| 3. copy and row by the script | As 2, and the script appends a row marked `draft` to `fixtures/MANIFEST.md`. | the same sentence, and his yes to the studio changing a tracked file. It alone meets the acceptance sentence of section 9 row C literally |

Designs 1 and 2 add a request kind to `REQUEST_KINDS` (`jobs/grades.py:14`).

Readers as background tasks. The loop's stage runs `loop_seq.py readers PREP_DIR`, and its argv refuses without `prep.json` (`runner/argv_loop.py:50-62`). The script itself needs only same-sized `k<i>.png` files. I gave it match_4's two aligned stills as `k0.png` and `k1.png`: exit 0 in 4.4 s, with two depth maps, no face, and the Lab share. An align job can therefore offer the readers after `align`, once `media/` writes those two PNGs. On two raw photos of different sizes the script stops (`loop_seq.py:2108-2109`) [read, not run].

**7. Proposed stages of the core.**

| Stage | Kind | Backend | Output | Knobs |
|---|---|---|---|---|
| `import` | builtin | links A and B under `raw/<pair>/`; a fixture's name or two paths | `job.json` | — |
| `align` | script | `reveal.py align A B --out <job>/align/<mode>.part --mode <mode>` | the two stills, the two previews, `metrics.json` (terminal); identity: the two stills | `mode`: `reshot` (default), `loose` |
| `review` | builtin | none; the viewer over a finished `align` folder | — | — |
| `render`, titled "export" | script | `reveal.py align A B --out <job>/<pair>/<name>.part --mode <mode> --video --style … --aspect … --seconds …` | the stills, `transition.mp4`, `metrics.json` (terminal); identity: the mp4 | `name`; `mode`; `style`: `wipe` (default), `fade`; `aspect`: `4:5` (default), `9:16`, `16:9`, `1:1`, `original`; `seconds` 4.6 |

Notes on the table:
- There is no export without a new alignment: each one costs 5.5 to 7.4 s on match_4. The stills repeat byte for byte, so an export equals the reviewed alignment.
- `--help` states no range for `seconds`. The pair flow took its ranges from a clamp in the code, and `reveal.py:1451` gives [2.5, 12.0] the same way.
- `render` takes `stale_after: []`, as in the pair flow, because it reads A and B only.
- The core has no skeptic stage to clear the `unjudged` chip. Either the flow hides that chip, or the skeptic stage of section 14 comes with the core.
- Section 2 gives this flow no page and no grades. Without a page no round opens, so the round rule never blocks an export.
- The candidate reader needs its frame count from the decode, since `metrics.json` holds none.

Branches and what each waits for:

| Branch | Waits for |
|---|---|
| change mask (a view, under `review`) | nothing |
| readers (under `align`) | the two-PNG adapter |
| inlier map (under `align`) | the tool's slice, or the wrapping script |
| subject polygon and keep boxes | a drawing control; for a HEIC, a RAW file or a photo given by path, also an uncropped picture the page can show |
| surface fit, field, AFTER-frame export, joint measure | the tool's slice (T122, T123), and T125 for what stays in `wall_pairs.py` |

What the studio needs from the tool, for W1-B, in order of use:
- the inlier points of both photos in full-resolution pixels, with the inlier flags;
- the crop rectangle and the homography;
- an uncropped BEFORE as a JPEG, for the photos the page cannot show itself;
- the change mask as a PNG;
- the fine-tune parameters as input, if he wants the sliders. Reveal's page re-renders in about 0.4 s from memory (`HANDOFF.md:429`); a new process pays the 4.4 s alignment again.

**8. The acceptance test and the fake.** The model is `studio/tests/acceptance/test_b_pair_flow.py`: a served subprocess on a free port with its own lock. Proposed `test_c_align_flow.py`, about 90 s [estimate]:

| Step | Asserts |
|---|---|
| a job from the fixture `match_4` | links and sha256s (e9c5e9a4aa8a65c27da5102bd360fbe4f71b7e7eaadf235bfc9e8710e1f236fb, 43ce34cb746a9b9927b2784780bb7c2055a0414e5b15d798b3d93967ee1af8fd) |
| `align` strict, twice | 481, 0.79, 94; the two still md5s; the second says unchanged |
| `align` loose | 580, 1.4, 82; the strict folder's md5s untouched |
| export wipe 9:16, then the same name again | md5 7c8c5f5f…, 137 frames, 1080×1920; then a 409 |
| a second job on mismatch_3 | `refused`, with the reason, and no `.part` folder |
| a restart during `align` on wall_2 (18 to 21 s) | re-attached, then done with 86 inliers |
| the originals and the `fixtures/` listing | unchanged |

Do not copy one habit of the pair test: it skips when the tool's md5 differs (`test_b_pair_flow.py:61-62`). The slice will change `reveal.py`'s md5, and a skip would then hide the roster check. The import's own test belongs on a temporary root.

The fake `studio/tests/fakes/reveal.py` takes `--out` only, so any new option makes it exit 2 with no `FAILED:` line. It needs:
- the options `--mode`, `--video`, `--aspect`, `--style` and `--seconds`, with the real choices;
- a random `id` and the full key set of `Job.status()`, with numbers that differ by mode;
- the two previews, and stills smaller than the inputs, as the crop makes them;
- a decodable `transition.mp4` written before `metrics.json`;
- two more failures: a missing photo, and an encoder crash after the stills are written.

The pair and director verdict tests share this fake. The random `id` turns `test_runner.py:593` red until the identity is fixed; that is the proof the fix works.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `reveal.py:2517-2534` | `cmd_align` | the headless run; no `try` around the exports |
| `reveal.py:477-486` | `_estimate_h` | where the inlier mask is dropped |
| `reveal.py:879-913` | `changed_region_mask` | the algorithm to copy into `media/` |
| `reveal.py:1350-1382` | `_render_pair` | the crop and the exposure match |
| `runner/process.py:85-155, 180-310` | `start_stage`, `finalize` | the gates, the replace rule, the refusal rule |
| `web/js/viewer.js:40-65, 107-129` | `renderViewer`, `applyCompare`, `drawDiff` | the comparator |
| `web/js/pair.js:144-148` | the pair's `FLOW_UI` entry | the shape `align.js` registers |
| `benchmarks/runs/2026-12-26/studio/agents/align_probe/` | one folder per run, `logs/`, `inlier_probe.py` with its pictures | the evidence of this report |

### Constraints discovered

- The studio may not import `reveal` (`studio/.importlinter`); cv2 only in `media/`.
- A knob sentence comes from the script's help or a design document. `align --help` has none, so cite `HANDOFF.md` sections 2a and 3.7.
- Every sentence of the new flow is held to 40 words (`studio/tests/test_prose.py`).
- Doc errors found and not fixed. `fixtures/MANIFEST.md` calls wall_2's method "sift", but the recorded run of 2026-11-17 and today's say `learned`. It calls wall_1 "refused (strict)", but both runs exit 0 with `passed: false`. `.claude/conventions/contracts.md:16, 45` name the video `reveal_<aspect>.mp4`; the tool writes `transition.mp4`.
- The blank line 32 of `fixtures/MANIFEST.md` cuts its table in two; a script that appends a row must write after the `wall_2` row.

### Confidence: 85%

The CLI facts, the md5s, the inlier counts and the mask overlaps are command output of 2026-12-26. The package facts are read from the source at the lines cited. The line counts, the test's duration and the memory of the difference mode are estimates.

### Gaps

- Nothing ran through the studio. That match_4 gives the roster numbers through a stage is read from `runner/argv_common.py`, which starts the same command.
- No DNG or ARW file exists to test. TIFF, WebP and BMP inputs were not tried.
- The inlier counts on the box of match_4 come from the drawn picture and a rectangle I chose, not from a polygon the owner drew.
- The mask comparison ran at the working size on five pairs, all with exposure matched at 70.
- Wall times carry the load of the parallel tracks; the quiet-machine times are lower by an unknown amount.
- Whether Chrome handles the difference mode on two 45-megapixel stills was not tried.
- The handover was read in part (its output was cut at 40 KB), and `HANDOFF.md` only in sections 2 and 2a.
- MCP servers that failed to connect: playwright, jira, mcp-s and five others. This track used none.
- The no-slop pass's cold read by a second reader was not run.
