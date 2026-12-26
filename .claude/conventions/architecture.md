# Architecture conventions — Reveal

Design of record is `HANDOFF.md` (§2 invariants, §3 pipeline, §4 HTTP, §5 frontend, §6 decisions).
This page adds only what agents need to navigate and extend the single file without breaking it.

## The single-file rule
`reveal.py` is one module by design (mirrors the media-organizer's `organize.py`/`viewer.py`).
New capability = a new function inside the matching section below, or a new section with the same
`# ----` divider style. No packages, no `src/` for the two tools — a helper that needs its own file is
a design decision for `DECISIONS.md`, not a refactor. The studio is the one package in the repo
(`studio/`, `reveal-studio`, since 2026-11-05 by owner order; its conventions are `studio.md`); it
imports neither tool and runs them as subprocesses. One such decision exists (2026-09-13): `transitions.py`
is a SECOND single-file tool with the same section style and its own harness; the two never import
each other (transitions harness 1–2). Its design of record is `TRANSITIONS.md`.

## Section map (line anchors as of 2026-12-26, commit 29ffc56 — re-grep `^# ---` after edits)
| Section | Lines | Owns |
|---|---|---|
| Configuration | 100–229 | `CFG`, `MODES` (`reshot`, `loose`, `surface`), `profile()`, extension sets, `ASPECTS`, `AlignError` |
| Decode | 231–308 | `load_image_rgb` (Pillow/HEIF/rawpy routing, EXIF, ICC→sRGB), `scaled_copy`, `gray_of` |
| Matching + estimation | 310–767 | SIFT/ORB/learned matchers, MAGSAC++, similarity fallback, sanity gate, ECC refine, phase-corr, `_arbitrate`, `estimate_alignment` |
| Coordinate transport | 769–812 | `scale_h`, `manual_matrix`, `default_params` |
| Valid mask + crop | 814–874 | `warp_valid_mask`, `largest_interior_rect`, `crop_rect` |
| Change / periphery / metrics | 876–1052 | `ssim_map`, `changed_region_mask`, `peripheral_mask`, `edge_overlap`, `bhattacharyya`, `peak_sharpness`, `confidence_score` |
| Exposure | 1054–1091 | `exposure_params`, `apply_exposure` |
| Residual field (phase 3) | 1093–1211 | `residual_flow` (DIS samples → cubic IRLS fit), `apply_residual` |
| Surface fit (2026-12-26) | 1213–1547 | `parse_subject`, `surface_ready` (refuses without an outline or the learned layer), `_subject_mask` and `_subject_size` (refuse an outline without area or too small), `_surface_match` (tells a failing matcher from "no match"), `_surface_seed`, `_groove_map`, `_groove_matches`, `_window_matches`, `surface_fit`, `surface_estimate`, `surface_confidence`, `surface_metrics` |
| Job + pipeline | 1549–1802 | `Job`, `run_alignment` (its branch for `surface` at 1629), `_render_pair`, `render_previews` |
| Export | 1804–2034 | `export_images`, `export_fit`, `export_geometry` (`--emit`), `_before_on_after`, `export_after_frame` (`--frame after`), `covered_pair`, `_cover`, `_ease`, `export_video` (frames piped to ffmpeg), `run_export` |
| HTTP | 2036–2292 | `parse_multipart`, `_clamp_params`, `tune_limits`, `tune_given`, `Handler`, `serve` |
| Frontend | 2294–2944 | one embedded HTML/CSS/JS string |
| CLI | 2946–3212 | `cmd_check`, `cmd_warmup`, `TUNE_HELP`, `align_files` and `keep_originals` (no output over an input photo), `cmd_align`, `main` |

## `transitions.py` section map (line anchors as of 2026-09-26 — re-grep `^# ---` after edits)
| Section | Lines | Owns |
|---|---|---|
| Configuration | 107–263 | `TCFG` (incl. `zoom_range`, `depth_*`), `CURVES`, `STYLES`, `PORTALS`, `CAMERAS`, `TransitionSpec` (`n_frames`, `clamp`, `progress`; `camera`, `zoom`), `PRESETS`, `spec_from`, `TransitionError` |
| Decode and canvas | 264–387 | `load_image_rgb` (re-implemented), `gray_of`, `even`, `to_u8` (rounding cast), `cover`, `common_canvas`, `_grid` |
| Correspondence | 388–583 | `sparse_homography`, `_sane`, `_dis`, `_homography_guided`, `consistency_weight`, `salient_box`, `_box_center`, `panzoom_field` (class B, coverage-preserving pan-and-zoom, 2026-09-14), `mls_affine`, `border_weight` (the anchor falloff, 2026-09-26), `_invert_disp` |
| Depth (2026-09-23) | 584–811 | the offline shape of Reveal's decisions 24–27 on the transitions surface: `MODELS_DIR`, `DEPTH_DIR` (`HF_HOME`), `DEPTH_MANIFEST`, `DEPTH_MODEL`, `DEPTH_PREP`, `_pin_hf_home`, `depth_available`, `depth_manifest`, `_depth_files`, `depth_weights_cached`, `_depth_status`, `_depth_model` (lazy torch/transformers, refuses without the manifest), `_dpt_size`, `model_disparity`, `_normalize_disparity`, `ramp_disparity`, `depth_modulate`, `_selftest_scene`, `depth_selftest` |
| Correspondence (cont.) | 812–908 | `dense_displacement` (class A/B routing, the camera move on the class B pan-and-zoom, the anchor falloff, INFO lines on B, on an ignored camera and on the falloff) |
| Warp | 909–1037 | `backward_warp`, `forward_splat` (1/4-res coordinate splat → one remap), `fill_holes`, `morph_frame`, `portal_mask` |
| Color path | 1038–1112 | `lab_stats`, `lerp_stats`, `apply_stats` (float correction, rounded once), `color_pair_at`, `luma_mask` |
| Quality basket | 1113–1301 | `warping_error`, `flicker` (`edge_ratio` = hidden-cut detector), `endpoint_fidelity`, `goal_numbers` (2026-09-26: `feat_floor`, `laplace_floor`, `contrast_floor`, `dissolve_fit`, `motion_share`; helpers `_gray8`, `_patch_std_median`, `_sift_matches`), `assess` (adds `goal`), `proxy_of`, `StreamStats` |
| Render | 1302–1371 | `prepare` (canvas + correspondence once, passes `camera`/`zoom`), `iter_frames` (generator, endpoints pinned), `render_frames` (in-memory convenience) |
| Encode | 1372–1455 | `FrameEncoder` (imageio-ffmpeg rawvideo pipe → libx264), `render_pair` (the whole job: mp4 + strip + report) |
| CLI | 1456–1636 | `cmd_check` (incl. the depth row), `cmd_warmup`, `parse_anchors`, `cmd_pair`, `main` (exit 0 / 2; `pair`, `check`, `warmup`) |

Seams: a **new preset** = a `PRESETS` entry + a harness assertion in section F (byte-exact
endpoints, `edge_ratio`, monotone approach) — nothing else changes; a **new style** = a branch in
`iter_frames` + `STYLES` + a section-H check that decodes the mp4 and asserts the style's own
observable (the wipe's monotone seam is the model, check 32); a **new correspondence method** =
a branch in `dense_displacement` that fills `dAB dBA wA wB method` and a section-D check against a
known field; any **model or weights** first need Reveal's warmup + manifest + refuse-to-download
shape (decisions 24–27) — the Depth section (2026-09-23) is the worked example (`_pin_hf_home`,
`depth_weights_cached`, `_depth_model`, `cmd_warmup`; harness 48–51), and check 3 allows the lazy
torch / transformers imports inside those four functions only, never at module level; a **new
camera** = a `CAMERAS` value, a disparity function beside `ramp_disparity` / `model_disparity`, and
a section-L check on the bottom-vs-top displacement ratio and the mid-frame hole fraction; a
**new goal number** = a key in `goal_numbers` + a section-M check with a synthetic positive control
and its red-making mutation, calibrated first on the graded real clips
(`scripts/research/verdict_metrics.py`).

## Extension seams (the experimental lane, `AGENTS.md §Reversibility`)
- **New matching mode** → a new key in `MODES` (overrides only; `reshot` stays `{}`), a harness
  section with a calibrated scenario pair (see N, checks 56–58), the CLI `--mode` picks it up
  through `choices=list(MODES)`, the page reads limits from `/status` (nothing hardcoded twice).
  `surface` (2026-12-26) is the worked example of a mode that cannot use the ladder: a branch in
  `run_alignment` with its own section, its refusals in `surface_ready` before any estimate, and
  harness section R. `POST /api/job` accepts any `MODES` key, so a mode the page cannot serve is
  refused there with a 400.
- **New video transition** → a new `style` branch in `export_video`; `wipe` and `fade` untouched;
  the CLI `--style` choices list (`reveal.py:3171`) and the page's export form both need the value;
  a harness check decodes the mp4 with `cv2.VideoCapture` and asserts frame count, size, and the
  style's own observable (seam position monotone, first/last frame equals the stills, no all-black
  frame).
- **New estimator or refinement** → competes as a candidate inside `estimate_alignment`'s ladder
  and is arbitrated on peripheral SSIM (decision 23); never ranked on its own inlier count.

## Data flow contract (do not reorder)
decode → working copies (1600 px) → estimate (B→A homography) → ECC refine (masked to the static
scene) → residual field (auto-gated, `reshot` only) → changed mask / periphery / metrics → exposure
(warp-then-match) → crop → preview / export. Manual params compose AFTER the automatic H, in the A
frame, as resolution-independent fractions.

Since 2026-12-26 `surface` replaces the estimate with its own fit (full-resolution B→A) and has no
ECC and no residual field. The measures and the preview are shared; `surface_metrics` replaces
`passed` and the confidence. `align --frame after` is an export branch after the measures: it warps
BEFORE by the inverse of the same H, without exposure matching, and its stills are not cropped. The
default export does not pass through it.
