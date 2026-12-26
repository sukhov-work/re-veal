---
reader: the main thread that writes the design of the tool's slice, then a cold session
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_tool_research.md (gitignored). Its author is the tool research subagent (Opus 5.6). Its brief is briefs/w1b_tool.md. The evidence stays beside the original: fit_probe/ and synth_probe/. For the record: built from: decisions 15 to 29 of c_design.md. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the W1-B research subagent (Opus 5.6), read-only on the repo. It wrote this file and the folders fit_probe/ and synth_probe/ beside it. -->

## Findings: tool

Verdict: the slice is feasible as a minimal port (shape B in part 5). `fit` is deterministic on this laptop: two runs per pair gave the recorded homographies bit for bit. The smooth field does not fit Reveal's fifth invariant as written, so it stays outside the tool unless the owner rules otherwise.

Asked of the main thread:
- Correct three acceptance numbers before building on them: 4 of the 12 md5 anchors cannot be reproduced by the script as written, row E4's shares include a cross-fade band, and row E1's "strict refuses" is false for `wall_2`.
- Make the subject polygon required. Without it the fit can land on another plane at 65 px of error with perfect held-out numbers.
- Skip ECC and the local-maximum penalty in the new mode. ECC makes the wall fit worse on both real pairs. The penalty scored a correct synthetic fit 45 and a wrong one 95.
- Add a second start for the fit, used only when the photos give no seed. The first leg of row E1's harness triple (check 86) depends on it: without it I have no scene where strict fails and the mode aligns.

Open for the owner: the seven questions of part 8.

Terms. The *surface fit* is `scripts/research/wall_pairs.py fit`. The *seed* is its first homography, matched on the photos. A *groove map* is an image of the dark thin joints, without the paint. The *held-out share* is the part of the held-out windows that land within 3 px of the fit. *Plane error* is the largest distance from the true position at the subject's corners. Pair a is `wall_1`, pair b is `wall_2`. "Full px" are pixels of the original photo; "work px" are pixels of Reveal's 1600 px copy (1 work px = 2.52 full px here).

### Key facts

**1. The map of `reveal.py`.** Line numbers are today's (md5 d859dfb4dc1198babe05d372404b7236).

| Part | Where | What the slice touches | What must stay |
|---|---|---|---|
| `CFG`, `MODES`, `profile` | `:103-148`, `:157-176`, `:179-184` | one new `MODES` key; a mode is a dict laid over `CFG` | `reshot` = `{}`, `loose`, every `CFG` value (decisions 8 and 11) |
| Estimation ladder | `estimate_alignment` `:624-725` | nothing inside it. It sees 1600 px grays; the surface fit needs both photos at 0.5 and 1.0 scale plus a polygon, so the mode is a branch in `run_alignment` at `:1246` | the ladder, for both old modes |
| `_arbitrate` | `:589-621`, called `:683-687` | not called: the mode has one candidate, and the score reads the periphery, which can be another plane | decision 23 |
| ECC | `:525-571`, called `:721` | skipped; `ecc_rho` is null | the masked call for the old modes |
| Residual stage | `:1056-1156`, gate `:1271-1299` | off, by `residual_mode: "off"` as in `loose` | the stage, its 6 px cap, its gate |
| `confidence_score` | `:982-1010`, called `:1336` | the function stays; the caller passes other inputs (part 5) | the signature; harness 70–73 pin it |
| Crop | `crop_rect` `:811-832`, used in `_render_pair` `:1374` | an AFTER-frame export does not crop its stills | the default crop |
| Stills | `_render_pair` `:1350-1382`, `export_images` `:1405-1415` | a second render path, with PNG output and a mask | `before.jpg`, `after_aligned.jpg` byte for byte |
| `export_video` | `:1433-1493`; it calls `export_images` again at `:1440` | it takes the pair from the chosen frame | the frames-piped renderer (decision 6) |
| `align` CLI | `cmd_align` `:2517-2534`, options `:2544-2552` | the polygon and frame options; `--mode` offers the new key by itself (`choices=list(MODES)`) | the default command's outputs |
| `Job.status` | `:1218-1227` | new `metrics` keys in the new mode only | the key set of the old modes; `metrics.json` is this dict |
| The page's mode control | radios `:1953-1957`, hints `:2088-2094` | nothing; the radios are written by hand | the page |

What this map shows beyond a new key:
- **A key off the page is still reachable.** `POST /api/job` passes its `mode` field to `Job`, which accepts any `MODES` key (`:1183`, `:1687-1689`). A request with the new mode and no polygon must be refused.
- **Auto-exposure would recolour the AFTER photo.** It switches on when the luma distance passes 0.05 (`:1307-1309`) and recolours AFTER (`:1369-1373`). All four stock runs on the wall pairs have it at 70 (`benchmarks/runs/2026-11-17/wall/baseline/*/metrics.json`). An AFTER-frame export must leave it off, or `after.png` is not the source photo.
- **JPEG cannot meet row E4.** The tool writes JPEG at quality 95 only (`:1409`), so "equal to the decoded source photo" needs a PNG.

What the stock stages do to the correct wall fit, measured (`fit_probe/stages.log`, `render_probe.log`):

| Stage | Pair a | Pair b | So |
|---|---|---|---|
| Sanity gate `_h_sane`, both profiles | passes (area ratio 0.984) | passes (area ratio 0.489; the strict floor is 0.45) | keep it |
| Masked ECC: held-out windows within 3 px | 173 → 157 of 174 | 86 → 75 of 93 | skip it |
| Masked ECC: held-out median | 0.96 → 1.34 px | 1.24 → 1.96 px | skip it |
| Arbitration, peripheral SSIM, stock against surface | 0.165 against 0.370 | 0.235 against 0.394 | it picks the surface fit on these pairs; no conflict with decision 23 |
| Local-maximum test | true | true | harmless here, wrong in the scene below; leave it out of the score |

Two readings of this table need care:
- **The local-maximum test can invert.** It reads the periphery, which in this mode can be another plane. In a synthetic scene with a second wall behind the subject, the correct fit (0.29 px) fails the test and scores 45. The fit on the wrong wall (65.3 px) passes and scores 95 (`synth_probe/run6_local_max.log`).
- **The ECC rows are graded by the fit's own windows.** `STUDIO.md` section 14 wants a measure that does not share the fit's method. The independent reason is where ECC looks: 0.79 (a) and 0.51 (b) of its mask lies on the wall, and the rest on other planes.

The rules this rests on, quoted from `HANDOFF.md`:
- Decision 8: "Constants, no settings.yaml". Decision 9: "Learned matcher … on CPU, optional install".
- Decision 21: "Confidence on geometry only (rmse + inliers) x local-max penalty".
- Decision 23: "Cross-matcher arbitration on peripheral SSIM".
- Invariant 4: "Convergence is judged on inlier statistics, not pixel similarity." Decision 1 rejects "edge-map similarity as optimization target", because "edges of the changed subject would fight the optimizer".
- Section 9.8: "Do not widen the strict profile in response to loose-mode feedback."
- Invariant 3: "BEFORE is the reference frame. B is always warped onto A, never the reverse." The AFTER-frame export is an exception to it and needs the dated row in section 11 that plan row E4 already asks for.

Decision 1 needs a sentence in the design, because the windows are matched by correlation on a groove map. Against the slice: a groove map is close to an edge map. For it: each window only yields a point pair, MAGSAC and the held-out share judge the fit, and the paint's edges are what the map removes. Stock ECC is the precedent for a photometric step judged by inliers. I read the slice as allowed, and the owner's ruling covers it.

**2. `wall_pairs.py`, function by function.** 26 functions, 604 lines, some lines 150 columns wide.

| Functions (lines) | Borrowed from `reveal` | Learned matcher |
|---|---|---|
| `load_pair` 3 · `poly_mask` 5 · `warp_level` 5 | `load_image_rgb` | no |
| `seed_h` 13 | `profile`, `scaled_copy`, `gray_of`, `_match_learned`, `_estimate_h`, `scale_h` | yes |
| `groove_map` 8 · `groove_u8` 5 | — | no |
| `groove_matches` 14 | `gray_of`, `_match_learned`, `profile` | yes |
| `window_matches` 42 | — | no |
| `fit` 66 · `residual_plot` 15 | `gray_of` | through the two above |
| `smooth_field` 20 | — | no |
| `warp_after` 30 · `warp_before` 32 · `save_srgb` 8 | — | no |
| `complete_before` 69 · `_band` 2 | — | no |
| `window_4x5` 6 · `real_window_4x5` 18 | `crop_rect` | no |
| `render` 29 · `render_after` 43 · `wipe_video` 35 | `crop_rect`, `ASPECTS`, `_ease` | no |
| `joint_offsets` 30 · `verify` 27 · `verify_after` 30 · `blink_sheet` 21 | `gray_of` | no |
| `main` 28 | — | no |

Everything repeats on this machine except the embedded colour profile (part 7). The random draws are seeded: the held-out split (`:181`, `:215`) and the noise of the completed ground (`:590-591`).

`_match_learned` returns `None` both when the model is absent and when too few points match (`reveal.py:430-456`). `seed_h` answers both with "run ./setup.sh --learned" (`wall_pairs.py:94`). The port must check `learned_available()` and `learned_weights_cached()` first, or it blames the installation for a hard pair.

**3. Probe 1: `fit` is deterministic here.** real-pair-VERIFIED.

The script cannot run as it is: its source folder `/Users/yevhens/Downloads/wall` no longer exists. I ran its own `fit` through a wrapper (`fit_probe/run_fit.py`) that points `SRC` and the four file names at `fixtures/`. The four fixture md5s equal the recorded sources. Four fresh processes, one after another, under `caffeinate -i`:

| Run | `H.npy` md5 | Equals the record | Wall (s) |
|---|---|---|---|
| a, run 1 and run 2 | 70a3dc5d3da0e7f7769f9a97bf471a4a, both | yes | 13.9 and 13.5 |
| b, run 1 and run 2 | e71db0a1ae5dd1feb9cb7c893486812a, both | yes | 13.6 and 13.1 |

- `fit.json` and `residuals.jpg` also have the recorded md5s, and every array of `matches.npz` is equal. So the log matches: 423 and 169 groove inliers, held-out RMSE 1.18 and 1.41 px.
- CPU time is about 30 s per fit. Versions: OpenCV 5.0.0, torch 2.13.0, kornia 0.8.3, numpy 2.2.6. Another machine or version is UNVERIFIED.
- The windows do the precision work. After the groove rounds the homography is 1.06 px (a) and 1.81 px (b) from the final one in the median, and up to 2.88 and 6.45 px.
- On pair a the second groove round moves the homography by 0.003 px. On pair b it moves the polygon's corners by 6 to 24 px.

**Held-out RMSE alone is a weak judge.** The script computes it over windows already within 3 px (`wall_pairs.py:223`, `:228`), so it can never exceed 3 px, however bad the fit. The held-out share carries the information: 173 of 174 (a) and 86 of 93 (b).

**4. The smooth field against the decisions.** The text supports the second reading: as written, the field is not allowed in Reveal's alignment output.

- Invariant 5: "The residual field is low-order by construction. Phase 3 applies only a robustly fitted 20-parameter (2D cubic) field […] a field exceeding the 6 work-px cap anywhere is rejected whole, never clipped […] Never reintroduce spatially masked dense flow".
- Decision 16, why: "spatially varying attenuation of a smooth correction bends straight structures".
- Decision 18: "Fitted low-order residual field, DIS as samples only", over "dense flow + rigidification".
- Decision 20: "Whole-field rejection over the cap", over "per-pixel clipping".

| Question | Reading 1: a low-order correction | Reading 2: a dense field applied to pixels |
|---|---|---|
| Parameters | smooth over 200 px | 44 (a) and 30 (b) effective parameters (twice the trace of the smoother, `field_order.py`), against 20 |
| Source | window offsets on relief; no optical flow, so it cannot follow the paint | samples sit on the repainted subject; invariant 5 takes them from the static periphery |
| The cap | never reached: 2.04 and 2.14 px of 4 | the code clips each vector (`wall_pairs.py:287`), which decision 20 rejects |
| The edges | fades where windows end | that fade (`:285`) is the attenuation decision 16 rejects |
| Bending | the skeptic measured at most 0.26 px over 384 px | the mechanism is there; the measurement covers two pairs of one wall |

- The amendment of 2026-09-13 does not help. It limits the ban to "the ALIGNMENT output (`after_aligned.jpg`, the slider, the metrics)", which is where this field would go.
- Swapping in the 20-parameter cubic would lose most of the gain [INFERRED]. The cubic that best imitates the field leaves 0.50 of its 0.60 px RMS (a) and 0.57 of 0.74 px (b).
- A width of 450 px has 11 and 8 effective parameters and would be low-order by count. Its effect on the seam step is UNVERIFIED.

What leaving it out costs: the skeptic's median seam step on the homography alone is 0.65 px (a) and 1.07 px (b), against 0.44 px on both with the field. Pair b's left edge steps by 4.00 px instead of 0.92 px (`wall_skeptic.md`). The owner accepted the renders made with the field at 200.

**5. The shapes.** Line counts for `reveal.py` are my estimates from part 2, rewrapped to its 79 columns.

| | A. Full port | B. Minimal port (recommended) | C. B plus the field, off by default |
|---|---|---|---|
| Enters `reveal.py` | everything in `wall_pairs.py` | the mode (groove maps, windows, held-out split) and the AFTER-frame export with a coverage mask | B and `smooth_field` behind an option |
| Lines added | 650 to 750 | 300 to 350 | 350 to 400 |
| Harness lines | about 250 | about 150 | about 190 |
| Stays in `wall_pairs.py` | nothing | field, completion, crops that keep marked content, joint measure, the three wipes | completion, crops, joint measure, wipes |
| Risk to the roster | high: new video, crop and colour code beside the old | low: one branch at `:1246`, one new render function | medium: needs a new dated decision on invariant 5 |
| Gives the accepted look | yes | no, the homography alone | nearly: the completion is missing |

Why B: it holds what the owner ruled in (the fit and the export) and crosses no permanently-out line. The strongest argument against it is the look: B alone does not give the renders he accepted. The remedy is small. The tool writes `H.npy` and `matches.npz` in the script's format, and `wall_pairs.py render-after --fit` adds the field and the completion. This corrects `STUDIO.md:299`: the studio's render stage for a wall still runs the script.

How the mode behaves, under A, B and C:
- **Polygon:** a CLI option, `--subject "x,y;x,y;…"`, in BEFORE's full px after EXIF. That matches the script's polygons, the studio's `annotations.json` (`STUDIO.md:79`) and the form of `transitions.py --anchors`.
- **No polygon:** refused with an `AlignError`, from the CLI and over HTTP.
- **No learned deps or weights:** refused with an `AlignError` naming `./setup.sh --learned`. No silent fall back to the stock ladder.
- **Reveal's own page:** does not list the mode, because the page cannot draw a polygon.
- **Confidence:** `confidence_score(held-out inliers, held-out RMSE in work px)` times the held-out share, without the local-maximum penalty. It gives 99 (a) and 92 (b), with no pixel-similarity term. Dropping the penalty departs from decision 21's formula for this mode, so it needs its own decision line.
- **Sanity gate:** `area_ratio` is a value the new key must settle. Pair b sits at 0.489 against strict's floor of 0.45.
- **`passed`:** needs a floor on the held-out share, and no source gives one. I measured 0.925 to 1.0 on good fits.

Why the polygon is required, measured. On the two real pairs the fit without it lands within 0.66 px of the fit with it. In a synthetic scene with a second, busier wall it lands on that wall: 65.3 px of plane error, 63 of 63 held-out windows, 0.13 px RMSE. The confidence formula gives that 95. No statistic of the fit, and no stock test, sees the mistake.

The second start. The seed needs shared appearance, which this mode assumes is gone; on the wall pairs the fence and the cap course supplied it. On a synthetic wall that fills both frames the seed fails, and a start from AFTER centred and scaled into BEFORE gives 0.38 px of plane error. That start alone is not enough: it fails on pair b. Used only when the seed fails, it leaves both wall pairs bit-identical.

The AFTER-frame export, for every mode:
- An option `--frame before|after`, default `before`. Outputs under `after`: `after.png`, `before_aligned.png`, `before_coverage.png`.
- It warps BEFORE by the inverse homography. If the strict residual field was kept, BEFORE is read at `H(y) − flow(H(y))`; otherwise the correction is lost without a message [INFERRED; not run].
- Its video uses the largest covered rectangle, so no black area enters a frame.
- It stays a CLI option. `POST /export` reads only `video`, `aspect`, `style` and `seconds` (`:1496-1504`), so the page and `SAFE_EXPORTS` do not change. The new names in `job.exports` appear in `metrics.json` (`:1227`) only when the option is used.
- `before_aligned.png` will not have the script's md5: the tool resamples once, linearly (`:1363`), and the script uses Lanczos at twice the size.

The studio track also asks for the inlier points, the crop rectangle and the change mask (`c_align_research.md:271`). `matches.npz` answers the first for this mode only.

**6. The harness checks.** Numbers continue from 82, in a new section R after Q.

A synthetic repaint keeps relief and loses appearance this way: pixel = coat × (1 − depth × joints). Both photos share the joint map and the plane's homography. The coat is replaced whole, fine grain included, and each photo gets its own noise. Joint depth sets the difficulty:

| Depth (BEFORE, AFTER) | Stock strict | Surface fit |
|---|---|---|
| 0.55, 0.45 | passes, 9.7 px of plane error | 0.11 px; without the black-hat it still gives 0.50 px, so the pair is too easy |
| 0.40, 0.30, background behind | passes with 99 inliers, 65.9 px off | 0.37 px |
| 0.35, 0.25, wall fills the frame | does not pass: 12 inliers, 26.7 px | 0.60 px, from the centred start |
| 0.30, 0.20 | refuses, or 68.6 px off with a background | refuses |

| Check | Asserts | Mutation that turns it red | Mutation run? |
|---|---|---|---|
| 83, always | `reshot`, `loose` and `CFG` equal a pinned copy | edit one `loose` value | no |
| 84, always | with `learned_available` patched to false, the mode raises and names setup | fall back to the ladder | no |
| 85, always | without a polygon it raises, from the CLI and over HTTP | default to the whole frame | no |
| 86 | row E1's triple, first part: strict does not pass, the mode is under 1.5 px (depth 0.35, 0.25) | remove the black-hat | yes: the fit refuses (from the centred start, which this check needs) |
| 87 | a background behind: strict passes over 20 px off, the mode is under 1.5 px | return the stock candidate | measured: stock gives 65.9 px |
| 88 | two walls: the polygon decides, under 1.5 px | ignore the polygon | yes: 65.3 px |
| 89 | same scene, no repaint: strict passes and the mode agrees (measured 0.15 and 0.03 px) | make the mode's warp use the uninverted homography | no |
| 90 | another wall's joints, and a coat that hides the joints, both raise | drop the 30-inlier floor | no |
| 91 | `--frame after`: `after.png` equals the input, the mask equals the true footprint, a round trip lands under 1 px, the default files keep their bytes | leave auto-exposure on | no |
| 92 | confidence falls with the held-out share, and in check 88's scene the correct fit is not penalised; no SSIM name in the code | pass the local-maximum result | measured: 45 for the correct fit |

- Checks 86 to 92 need the learned deps and sit in a skip block like section Q; check 91 can use a stock pair and always run.
- Row E1 says "strict refuses". Test the plane error instead: `wall_2` passes strict at confidence 86 on the wrong plane.
- Each synthetic fit took 5 to 10 s at the lower depths (2000×1500), so section R adds roughly 30 to 45 s to a 63 s harness [estimate].
- An exactly periodic wall was refused in all three settings I ran. A slip by one whole block was not seen, and is not excluded.

**7. Backlog T125 and the byte-identity proof.**

| Argument | Replaces | Note |
|---|---|---|
| `--before`, `--after` | `SRC` and the file names (`:37`, `:43`, `:49`) | the positional pair tag becomes optional (`:712`) |
| `--wall` | the polygon (`:44`, `:50`) | `skip` (`:45`) needs the same form if the studio draws exclusions |
| `--win45 x,y,w,h` | `:46`, `:52` | AFTER px |
| `--keep x,y,w,h` (repeatable) | nothing today | a new row in `render.json`: is each box inside each crop. It never changes a crop by default |
| `--progress` | nothing today | `PROGRESS i n phase` on stderr, as `loop_seq.py:121-131` |
| `--strip` | `:45`, `:51` (96 and 32) | missing from T125; `verify` and `verify-after` read it |

The proof cannot use the default path, which stops at "File not found" on this laptop. It has to run the new arguments against `fixtures/`.

**Four of the twelve anchors cannot be met.** I rendered both pairs from today's fit with the field at 200 (20 and 21 s). The three videos and the coverage mask match on both pairs. `after.png` and `before_aligned.png` do not, though their pixels are equal. Pillow writes the creation time into the sRGB profile (`save_srgb`, `:325`), and only those bytes differ. `STUDIO.md` section 14 asks for all six md5s per pair, so its acceptance fails for any code. Compare decoded pixels instead:

| File | Pixel md5, pair a | Pixel md5, pair b |
|---|---|---|
| `after.png` | 15ec05fc47d459c1f4e57ac6763a17c6 | a8b70bf6f5c51c836cf9e03ad0ad6430 |
| `before_aligned.png` | 89b561e0955d0d8042a3a940d3ac2f81 | 5cb2ae0c4162a450f91bcd1592da3aad |

These are the md5 of the RGB array's bytes (`np.asarray(Image.open(f)).tobytes()`).

**Row E4's shares belong to the completion.** 77.6 % and 97.4 % leave out the 32 px band where completed pixels are cross-faded. A tool that writes only a mask reads about 79.0 % and 97.9 %.

The proof, then: `H.npy` and `fit.json` md5 for the fit; eight file md5s and four pixel md5s for the renders. `render.json` holds the file names and will differ. For the tool's own slice, the port should reproduce the two `H.npy` md5s, since the arithmetic is the same.

**8. Questions for the owner.**

| Question | Recommended answer | Why |
|---|---|---|
| The mode's name? | `surface` | `STUDIO.md` section 14 already says "surface fit"; "repaint" is taken by a loop leg in the studio |
| Where is the polygon given? | a CLI option; the studio draws it and passes it | invariant 7 keeps engineer features off Reveal's page |
| Is the polygon required? | yes | the 65 px failure above is invisible in the numbers |
| The tool's default frame? | `before` | row E4 says so, invariant 3 holds, and the default files keep their bytes; the studio passes `after` |
| Does the smooth field enter `reveal.py`? | no, it stays in the script | invariant 5 and decisions 16, 18 and 20. The cost is a median step of 1.07 px instead of 0.44 px on pair b in the tool's own export |
| Completion, or the mask only? | the mask only | invented pixels stay out of the tool; the script and, later, the generated fill cover it |
| May the AFTER-frame export work with every mode? | yes | it does not depend on how the homography was found |

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `reveal.py:1230-1347` | `run_alignment` | the branch point is `:1246`; the metrics are `:1311-1338` |
| `reveal.py:1350-1415` | `_render_pair`, `export_images` | the BEFORE-frame path to leave alone |
| `scripts/research/wall_pairs.py:77-241` | `groove_map` to `fit` | the code to port |
| `scripts/research/wall_pairs.py:503-534` | `warp_before` | the reference for the AFTER-frame warp |
| `harness.py:442-560`, `:616-772`, `:811-916` | sections N, O, Q | the styles to match |
| `fit_probe/run_fit.py`, `stages.py`, `render_probe.py`, `png_diff.py`, `field_order.py` | probe scripts | parts 1, 3, 4 and 7, with their logs |
| `synth_probe/synth_wall.py`, `seedless.py`, `two_walls_dense.py`, `local_max.py` | the synthetic scenes | the starting point for section R |
| `benchmarks/runs/2026-11-17/wall/final_after/` | the anchors' files | `deliver/` and `after_frame_f200/` there are an older render and do not match the md5 table |

### Constraints discovered

- For byte identity on the default path, `c_align_research.md` lists match_4's md5s: `before.jpg` 27c57e6703f827d0c3bb353ab0a8e09d and `after_aligned.jpg` 6691c6d40d276019409ce5ecc075e29e. Take them again before the first edit.
- `rmse_px` in `metrics.json` is in work px. The surface fit measures full px, so convert it, or the two modes report different units under one name.
- The centred start must run only after the seed fails. On pair a it gives a homography up to 0.19 px away, which breaks the md5 anchor.
- Reversal: the mode is a new `MODES` key and the export a default-off option, so a clean revert removes both.
- Nothing recommended here crosses the permanently-out list. Shape C would, without a new dated decision.

### Confidence: 88%

High on parts 1, 3, 4 and 7, which are measured or quoted. Lower on the line counts, and on how far a synthetic wall stands for real ones.

### Gaps

- **Three probes.** The brief's title promises three and names one. I counted the fit's determinism, the stock stages on the real fit, and the synthetic repaint. I added the render check.
- **One wall.** Both real pairs show the same block wall. Brick, plaster, wood and curved surfaces are UNVERIFIED.
- **Nothing was ported.** That a port inside `reveal.py` gives the same `H.npy` md5 is an expectation, as are the line counts and the harness time.
- **Mutations.** Two of the ten were run (86 and 88), on `wall_pairs.py` and not on a port; 87 rests on stock's measured error. The checks' behaviour below 2000×1500 is unknown.
- **The held-out floor for `passed`** has no source. No wrong-but-plausible real fit was available to set it.
- **Tools.** One shell command was denied by the permission system. It ended in an `rm -rf` on an absolute path, which matches the deny rule `Bash(rm -rf /*)`; that reading is mine. I removed the delete and wrote the file with the Write tool. Nothing was deleted.
- **Not run:** the gates, a server, the skeptic's seam measure on a field of another width, and a cold read of this report by a second reader. Wall times were taken while other tracks were working.
