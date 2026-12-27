# Reveal + Transitions — Exploration plan (RANKED by the owner on 2026-09-13)

Status: **RANKED.** Authority: `HANDOFF.md` and `TRANSITIONS.md` (both under `.claude/claude-docs/`)
win; a slice that contradicts a recorded decision needs a new dated `DECISIONS.md` line before it
starts. This file is iterated in place (dated amendment rows at the bottom), never forked.

## Rank (revised 2026-09-13 night after the owner's first review; ordering is the agent's under the owner's "At your discretion")
Owner's review of the first sheet (verbatim, `benchmarks/2026-09-13-real-pairs.md §Owner review`):
match_1, match_4, match_5 "look promising … still missing accuracy and those interesing intermediate
transformations of parts of image"; match_2 "shifted sideways … and only then morphs"; match_3
"person from start of frame erased/ dissolved into person in end frame"; "such junky transition show
how we miss to grasp some themes or objects or ideas about given frame and build flows around them";
mismatches are "naive cross-dissolves … very generic ( but maybe this is intent for this phase )".
1. **TR5** dense matcher (RoMa): the accuracy step on the promising pairs; its per-pixel certainty
   replaces the DIS consistency weight and answers TR2b.
2. **TR9** object and theme correspondence: SAM 2 masks + DINOv2 part matches as automatic anchors,
   the anchor editor, mask portals. The answer to match_3 and to every mismatch.
3. **TR6** generative tier: "interesting intermediate transformations of parts" come from a
   generative backend steered by the deterministic skeleton; measure one backend first.
4. **TR7** speed: byte-identical levers only, when iteration time blocks 1–3.
5. **TR2b** certainty floor: folded into TR5 unless the owner asks for it earlier (S-sized).
6. **TR3 · TR4**, then **H1 · H3 · H2 · E1 · E2**.
Approval for 1–3 (owner, 2026-09-14, verbatim): "YES, this is personal project, fetch anything you
need" — weights and packages may be fetched at setup time without asking again; each backend still
lands behind warmup + manifest + refuse-to-download (`HANDOFF.md §11`) and its license is recorded.
PyAV for TR4: approved ("`T8 PyAV before slice TR4 ...` - ok"). Order within the rank: TR2c first
(small, the owner's most repeated complaint), then TR5 with TR2d measured beside it.

### Rank, revised 2026-09-15 (late) — the owner's direction after the TR14 picks
Owner (verbatim): "schedule everything relevant above for next session and to proceed with the plan , i
am ok with any experiments , tests and additional resources as long as we have more options to test.
While we want to imporve and make match pairs more interesting , the main problem remains with
mismatches , the still more reseble simple crossfades with various cheap effects on top and not
truthful continous transformations ( i guess this is where we will venture into generative area but i
want it also to keep all good computational,  flow and other tech aspects and math  we have in project
if this helps to keep as many details from both pictures and bridge them with unexpected cool flowing
transition - this is just my rant, not some specific instructions for you , simply to give you piece
of my mind, we still have .claude/claude-docs/transitions-research/impossible-0.1.0/impossible/RESEARCH-PLAN.md,
see where we can push it even more". Reading: mismatched pairs are the main problem; the generative
tier is the route, with the deterministic skeleton (fields, splat, color path, masks) kept as the
steering and the detail source (research E17: SDEdit from the skeleton frames, warped noise along the
skeleton's flow, frequency-split lift). Experiments, tests and resources are approved in blanket.
1. **TR6-A, the generative bridge on the skeleton** (research E17 + E14/E16 gates): SD 1.5 inpainting
   on MPS (installed, 15 s per 512-px frame) over the class B / `hold-dis` skeleton frames of
   mismatch_1 and mismatch_4 (+ match_4 as the control): independent noise vs warped noise along the
   skeleton's displacement (`generative.warp_noise_along_flow`, ported into the research script),
   then the frequency-split lift to the native canvas; measure adjacent-frame steps and warping error
   against the skeleton's flow; clips on a page. Then DiffMorpher (SD 2.1-base, S-Lab non-commercial:
   personal use, license recorded; gated weights need the owner's Hugging Face click-through) and
   DreamMover (SD 1.5) as the two published two-image morphers: minutes per pair on this Mac, look.
2. **TR6-B, LTX-2.3 levers** (background, 6–8 min each): motion prompt, end-frame strengths 0.8, 97
   frames, the q8 pack. Park the video route if none yields an in-between.
3. **TR10 depth camera move** (research E11): Depth Anything V2 Small on MPS, a 2.5D dolly from A into
   B on a mismatched pair — a continuous camera motion that keeps both photos' detail; s/frame.
4. **TR9 semantics** (research E9/E13): SAM 2 + DINOv2 anchors so the salient subjects land on each
   other; SAM-mask portals.
5. **TR14 second probe on the match pairs**: partial-strength luma over `dis` / `hold-dis`, a stroke-flow
   along the new content's structure, RoMa + partial luma on match_3.
Then TR2b/TR5 as components, TR7 speed only when iteration time blocks 1–5, TR3/TR4/H/E as before.

### Rank, revised 2026-09-23 — the owner's verdict on the bridge and on the depth move
Owner (verbatim, 2026-09-23): "regarding `TR10 — a depth-aware camera move for unrelated pairs` i
really liked the effect on all individual images especially z25, what was used to achieve that and
what is the cost? Transitions still mostly simple crossfades , nothing imporoved there but this
depth animation added really cool dynamics to before and after images , i think we can utilize that
in addition to anything else ( at least as option ).  As for the neural get bridge , added my picks
here: `benchmarks/runs/2026-09-15/gen/gen_bridge_picks.json` . But overall experience was horrible,
heavy neural arifacts, or halucinated intermediate images, noise, chaotic and same crossdes."
Picks: all five pairs `none` ("horrible neural slop … halucinations artifacts in almost all
intermediate frames which preserve no features"). Reading: the per-frame generative bridge is
rejected as measured; the E17 gate does not see what the owner sees (a feature-preservation number
is needed before any further generative run). The depth camera move is the one thing the owner
liked, and it is asked for as an option.
1. **TR10 as an option in `transitions.py`** (build; the dependency question is the owner's):
   `--camera flat|ramp|model` (working name) for the class B skeleton — `flat` = today, byte-identical;
   `ramp` = the pan-zoom field × (0.5 + a top-to-bottom disparity ramp), no weights; `model` = the
   same with Depth Anything V2 Small (99 MB, Apache-2.0; torch + `transformers`, a new dependency)
   behind `transitions.py warmup` + manifest + refuse-to-download, CPU by default (0.34 s per image
   at 1024 px), MPS only with a CPU-equivalence check (`HANDOFF.md §11`); `--zoom` exposed (the
   owner liked 25 %). Harness: offline proof as Reveal 80–82, frame hash for `flat`, a decoded-mp4
   check that near rows move more than far rows under `ramp`. Owner 2026-09-23: "yes to model, and
   run it on matched pairs too ( as a test, need to compare)" → the `model` leg is approved; the
   class A use is a research render first (the matched fixtures through the class B camera move,
   and a push-in that is zero at both ends on top of the class A field), one page, the owner's eye,
   then the option's class A semantics.
   **Built 2026-09-23** (the option, its harness section and the sweep; DECISIONS 2026-09-23 third line).
2. **A feature-preservation number in the basket** before any generative run: SIFT matches from
   each in-between frame to the nearer endpoint against the skeleton's count; the owner's three
   screenshots are the calibration cases.
3. **TR9 semantics** (research E9/E13) as before.
4. **Generative route**: parked as measured (TR6-A rejected by the picks; TR6-B rejected 2026-09-23:
   "transition between animations are usually a cut or dumb fade so this defeats all purpose";
   TR6-A2 failed its gate); the remaining levers (auto-regressive input, weaker LTX anchors, 768 px canvas) only
   after item 2 exists and only if the owner asks.

### Rank, revised 2026-09-26 — after the retrospective (RANKED: the owner confirmed the goal paragraph and ordered the metrics the same day; DECISIONS 2026-09-26 second line)
Owner (verbatim, 2026-09-26, with the 2026-09-23 picks): "run was auwful , i feel like we are stuck ,
conceptually. I went ahead and repeated for every junky mismathing pair same logic with applied z
depth pass, which was not expected to help with transition in any way and as i said can be at most
nice additioal touch to image. Revisit full plan and my original goals , do additional deep reseatch,
analyze in retrospect all recent runs and my answers and  see what is not working for us in our
research and what prevents you from understanding my goals clearly and designing precise metrics to
pursue." Retrospective: `.claude/claude-docs/audits/retrospective-2026-09-26.md` (the goal in one
paragraph for the owner to confirm, the method failures, four goal metrics calibrated on the recorded
verdicts, the mismatch_4 anchor probe, five questions). Diagnosis in one line: every slice since
2026-09-13 varied geometry and none varied the combination of A and B (an alpha crossfade since TR1),
which is what the owner grades; the basket could not see it (AUC 0.46–0.48 against the owner's
"crossfade" verdicts).
1. **Goal paragraph + reference** (owner): CONFIRMED 2026-09-26 ("totally right") with two added
   sentences (tunable per scene; colours, luminosity and transparency natural, one higher-order flow)
   and a refined F3 (generated KEYFRAMES as helper elements, deterministic interpolation between
   them, never full video generation). The reference for mismatch_4 is the owner's sentence: sun →
   sun, skyline with depth and river → their counterparts independently and consistently, clouds
   materialising, "the scene basically got rebuilt and transformed in real time".
2. **Goal metrics in the basket** — **BUILT 2026-09-26** (DECISIONS 2026-09-26 third line;
   `TRANSITIONS.md §2` item 6, §5 section M, §6, §11): `feat_floor`, `laplace_floor`, `contrast_floor`,
   `dissolve_fit`, `motion_share` in `assess()` (`local_share` dropped: within-pair AUC 0.46), harness
   52–53 with paid mutations, the numbers on the sheet and the page, three per-property boxes per clip
   exported under `props`. Open: the motion-compensated `dissolve_fit` (a panned crossfade reads 0.195
   on mismatch_4) and a seam / colour-border number (the partition probes).
3. **Layered scene transition, designed first** (Deep design pass; research tracks D and E of
   2026-09-26 under `benchmarks/runs/2026-09-26/research/`): the owner's sentence for mismatch_4 is
   the specification — semantic layers (sky, clouds, sun, skyline with depth, water), a
   correspondence and a field per layer (theme anchors from Track B's recipe: Mask2Former-tiny
   panoptic + DINOv2-S mutual-NN inside label-matched masks + YuNet faces + a brightest-blob sun,
   about 280 MB; the depth model already offline), a combination per layer that is not a global
   alpha and not a hard switch (colour-harmonised, gradient-domain or flow-advected), compositing
   by depth. Hand-placed anchors on all six mismatches first (the `--anchors` path; fix T16 there),
   graded with the three boxes. Track E (2026-09-26, `research/track_E.md`) gives every step a
   deterministic technique: OneFormer / Mask2Former on ADE20K (MIT) for the layers, the closed-form
   Bures–Wasserstein map for the sun, convolutional Wasserstein displacement + Neyret's advected
   texture for the clouds, Lipman's four-point Möbius map + MLS for the skyline, a per-layer Lab
   colour path, a Laplacian-pyramid composite ordered by the existing depth; estimated 1–3 min per
   1080p clip [INFERRED]. First probe: the sun layer (one sun sliding and reshaping) plus a
   horizon-aligned water layer on mismatch_4, nothing else changed.
   **Progress 2026-09-26 (second half; owner: "Go on with theme anchors , feel free to explore")**:
   the hand-placed anchors page exists (`benchmarks/runs/2026-09-26/anchors/index.html`: six
   mismatches × flat / anchors_alpha / anchors_falloff 0.45 / anchors_auto, three boxes per clip;
   `scripts/research/theme_anchors.py`); T16 closed by `--anchor-falloff` (default 0); the automatic
   probe (`scripts/research/auto_anchors.py`: DINOv2-S mutual patch matches + brightest-blob sun +
   strongest-edge horizon + YuNet faces) gives 0–6 DINOv2 matches across the unrelated pairs, faces on
   mismatch_2 / 3, the sun on mismatch_4, and wrong "suns" and "horizons" on mismatch_1 / 6: patch
   matching across whole unrelated scenes is not the anchor source; label-matched panoptic layers
   (Track B recipe 1, Mask2Former-tiny) and the classical detectors are.
   **Owner picks 2026-09-26 (verbatim in DECISIONS 2026-09-26, late)**: `one_picture` and
   `transforms` ticked on none of the 22 clips, `not_invented` on every graded one; a whole-frame
   warp from a few anchors reads as "one picture rotates" or a "3D plane flip" (mismatch_1, 2, 5);
   the frame edge is "hard ugly", so the falloff is preferred on 1, 3, 6 and the plain anchors on 4
   (the sun landing); mismatch_3 asks for depth layers (background behind the people and the
   people in front transforming independently, colours and objects shifting in place); mismatch_6
   is scored in time by the owner: clouds dissolve into dark, the background sky darkens on its
   own, then stars appear, the buildings go down and out, the trees and the air-conditioning unit
   enter, optional zoom-out / rotation / parallax. So item 3 is the layered, ORCHESTRATED
   transition: layers × an action and a time window each (darken, dissolve, materialise, exit,
   enter, move, hold), a field per layer with anchors only inside a layer, a colour path per
   layer, compositing by depth, and a per-scene score the owner edits. First probe: mismatch_6 as
   scored, then mismatch_4 (sun, skyline, river) and mismatch_3 (depth layers).
   **Progress 2026-09-26 (third session)**: designed as `TRANSITIONS.md §12` (the score: layers ×
   one action each × a time window; mask rules on the offline depth model and the photo; per-layer,
   per-row colour path; compositing back to front; frame 0 = A and the last frame = B exactly) and
   probed by `scripts/research/layered_probe.py` from the tracked scores
   `scripts/research/scores/{mismatch_6,mismatch_6_overlap,mismatch_4,mismatch_3}.json`: the page
   `benchmarks/runs/2026-09-26/layered/index.html` (sheet `benchmarks/2026-09-26-layered.md`) shows
   each probe beside the two clips the owner graded on the anchors page, with the three boxes. Numbers
   in §12.2 (mismatch_6: first / last interior step 0.05 / 0.05 levels, `edge_ratio` 0.0105; two runs
   byte-identical). Defects by the agent's eye in §12.3; the owner's boxes decide; nothing entered
   `transitions.py`. Next: the picks, then the tool shape of §12.4 (`--score FILE`) for a graded probe.
   **Owner picks 2026-09-26 (verbatim in DECISIONS 2026-09-26 third session late; `TRANSITIONS.md
   §12.6`)**: mismatch_6 `layered` and `layered_overlap` are the first clips on record with "content
   transforms" ticked ("one picture" on none): "interesting movements of clouds / front objects" but
   "a lot of countours , afterimages", "too direct and rushed", "crossfade is present in all
   variants"; mismatch_4 and mismatch_3 layered clips "very juny patchy dirty transitions , not useful
   at all" (the owner's cause: luma and colours vary between frames, many distinct edges) → the
   noise-ordered patch reveals are out. Next: one more mismatch_6 probe aimed at "one picture"
   (no residual crossfade, no recolour during erosion, no matte contours, no afterimages, 3–4 s
   with overlapping windows), then the owner grades; the tool shape waits for that grade.
   **Owner 2026-09-26 (last message; verbatim in DECISIONS)**: the afterimages seen are "tree crown,
   distinct clouds, bottom buildings contours"; "keep 3s for now"; the box run (item 4) is scheduled
   for the next session without the owner ("do not wait for me … just be careful with resources");
   more work per session with Opus 5.5 subagents. Round 2 = those three targets at 3 s.
   **Round 2 rendered (2026-09-26, fourth session; `TRANSITIONS.md §12.7`; page
   `benchmarks/runs/2026-09-26/layered_r2/`)**: three 3-second clips from one score (`mismatch_6_r2{,_L,_drift}.json`)
   beside round 1's `layered` and `flat`; the three targets addressed at their source (the trees carry
   their own sky through a wide soft region around a leaf-level core; the clouds are opaque and erode
   thin-first over the clear-sky fit; the skyline snaps to the roof edges and the vacated band continues
   the sky; residual holes filled over a per-band quadratic fit); steps 0.28 / 0.05, `edge_ratio` 0.093–0.097,
   two runs byte-identical. Ungraded. Next: the owner's boxes; the tool shape (§12.4) waits.
   **mismatch_4 round 2 also rendered (Track D, the same page)**: the sun disc moves and B's sun takes
   over on arrival, the skyline band with its masts exits down behind the water, B's band rises, the
   waterline slides, no cloud layer (the L-density rule takes a sunset glow for cloud), no patches;
   steps 0.12 / 0.10, `edge_ratio` 0.172, byte-identical. Ungraded.
   **Owner picks 2026-09-26 late (verbatim in DECISIONS; `TRANSITIONS.md §12.8`)**: the first "one picture"
   ticks on record — mismatch_6 `layered` and all three `layered_r2…` clips one picture + transforms +
   nothing invented (closer: round 1's `layered`, "still very raw"); mismatch_4 `layered_r2` transforms +
   nothing invented (closer). Named for round 3: clouds that dissolve "more like real clouds would do in
   nature ( but again , NOT crossfade)", the "hard distint edges" on every moving part, the "very linear"
   motion; mismatch_4's clouds and sun reflection "still crossfaded". The §12.4 gate is met on its letter;
   build `pair --score FILE` or run round 3 first — the owner's call.
   **Round 3 rendered (2026-09-27, fifth session; `TRANSITIONS.md §12.9`; page
   `benchmarks/runs/2026-09-27/layered_r3/`)**: on mismatch_6 one clip per named fault and one with both
   (the clouds erode from each cloud's edge inward with a soft turbulent front and the haze holes of the
   round-2 matte filled, first step 0.28 → 0.03; motion blur at a 180-degree shutter, the trees and the
   AC unit relit to the sky they slide over, smootherstep); on mismatch_4 the motion changes only (a
   layer for B's thin bright clouds was tried four ways and rejected on the frames). The probe measures
   the three faults on the composite and the page prints the numbers. Every clip byte-identical on two
   runs; no tool change. Ungraded. Next: the owner's boxes; the tool shape (§12.4) waits.
   **Owner picks on round 3 (2026-09-27 evening; verbatim in DECISIONS and `TRANSITIONS.md §12.10.1`)**:
   nothing picked as closer; the three boxes stay on four mismatch_6 clips; the fault named on both
   pairs is the action — "sliding of different elemetns in and out of frame is too linear and naive ,
   again as decorations in 2d scene", "buildings skyline does not transform into final one"; "Only Sun
   movement is cool". The owner restates the goal as a universal, tunable solution and warns against
   overfitting on the fixture pairs (`TRANSITIONS.md §11`, amendment 2026-09-27).
   **Round 4 rendered (2026-09-27 evening; `§12.10`; page `benchmarks/runs/2026-09-27/layered_r4/`)**: a
   layer transforms into its counterpart (`morph_to`: an optimal-transport map between the two mattes,
   appearance mixed mid-window with matched colour statistics) — the skyline of mismatch_4, the
   buildings-to-trees of mismatch_6; backdrop textures follow the scene's flow; the clouds darken,
   drift and thin. An automatic score (`--auto`, fixed rules, no per-pair parameter) renders mismatch_1,
   mismatch_5 and mismatch_3 untuned. Five clips byte-identical on two runs; earlier md5s unchanged; no
   tool change. Ungraded. **Rule from 2026-09-27: every review page carries automatic clips on pairs the
   mechanism was not tuned on.**
   **Mask routes compared (2026-09-27 evening; `§12.11`; page `benchmarks/runs/2026-09-27/masks/`)**:
   fixed rules find a sky on 18 of 18 photos (interiors included) and have no notion of what a region
   is; Mask2Former Swin-Tiny names regions (sky on 14–15 of 18), matches the tuned mismatch_6 buildings
   at IoU 0.94–0.95 untuned, has no sun / cloud / star and no depth order, misnames the river and the
   AC unit; weights 190 MB, CC BY-NC 4.0 upstream; the stock `transformers` load needs scipy and
   torchvision. The owner decides between rules, the model behind a warmup, or both.
   **Round 5 rendered (2026-09-28; `TRANSITIONS.md §12.13`; page `benchmarks/runs/2026-09-28/layered_r5/`)**:
   three faults measured on round 4 first (an outline of the skyline matte standing in mismatch_4's
   held frames, 84 levels at most; mismatch_6's clouds darker than the sky around them from t = 0.2;
   a 1.42-level step where a warp is switched off) and gone in round 5 by the same numbers. The
   clouds transform into parts of the night sky; the automatic score matches labelled elements
   (`--auto2`, seven pairs, two of them never rendered before). Twelve clips byte-identical on three
   runs; the fourteen earlier md5s unchanged; no tool change. Ungraded.
   **The layer source measured (2026-09-28; `TRANSITIONS.md §12.14`; page `benchmarks/runs/2026-09-28/layers/`)**:
   OneFormer Swin-L ADE20K (MIT, 880 MB) + CLIPSeg (Apache-2.0, 605 MB) in `scripts/research/layer_source.py`,
   8.8–22.5 s per photo, byte-identical, offline; mean IoU 0.788 against the tuned mattes (the Swin-T
   baseline 0.746; the reference is 4 photos and cannot rank the large models); no model finds a star
   or the air-conditioning unit; SAM 3 is gated and was not run.
   **Owner picks on round 5 (2026-09-28; verbatim in DECISIONS 2026-09-28 afternoon; `TRANSITIONS.md §12.16`)**:
   `layered_r5_flow` closer on mismatch_6 and `layered_r5_stagger` on mismatch_4 (the first "one
   picture" ticks on mismatch_4); `auto_r5` closer on mismatch_5, 3 and 2 ("promising", "borders and
   edges visible in intermediate frames"); a regression on mismatch_1 and mismatch_7, where the second
   photo's content shows twice (measured: two layers hold it over 32–38 % of the canvas of mismatch_1
   from t = 0.63). The layer source uses every route (Grounding DINO + SAM 2.1, the OneFormer and
   CLIPSeg elements, depth, normals); SAM 3 is authorized. Round 6 is next.
   **Round 6 rendered (2026-09-28 evening; `TRANSITIONS.md §12.17`; page `benchmarks/runs/2026-09-28/layered_r6/`)**:
   the faults the owner named were measured on round 5 first (`layered_diag.py fields`, `rim`,
   `holes`). The automatic score of round 6 (`--auto3`) draws no pixel in two layers (17.3 / 39.7 %
   of the canvas on mismatch_1 in round 5, 0.000 % now), its clouds travel 9–38 px against 252–366 px
   and bend 0.24–0.49 against 2.81–2.98, and the surfaces move as one layer steered by the matched
   elements of the merged layer source. Faults that stand: a smooth fill where an object stood
   (13.7 % of the canvas on mismatch_3), a ground that travels under half of its field on three
   pairs, no rule for mismatch_5's bridge. Nine clips byte-identical on two runs; the 25 earlier md5s
   unchanged; no tool change. Ungraded.
   **The merged layer source and SAM 3 (2026-09-28 evening; `TRANSITIONS.md §12.18`; page `benchmarks/runs/2026-09-28/layers_v2/`)**:
   `scripts/research/layer_merge.py` adds Grounding DINO + SAM 2.1 instances to the layer source's
   elements (mismatch_1_S 15 → 34 elements, 2 → 9 buildings) and SAM 3 behind a flag (25–35 s per
   photo on the CPU, 12.7 GB peak; IoU 0.690 alone against 0.614 for Grounding DINO + SAM 2.1); both
   need torchvision, which stays in the scratch environment. Graded 2026-09-29 (next paragraph).
   **Owner picks on round 6 (2026-09-29; verbatim in DECISIONS 2026-09-29; `TRANSITIONS.md §12.20`)**:
   `auto_r6` closer on mismatch_6, 5 and 3; no pick on mismatch_4, 1, 7 and 2. The duplicate is gone
   ("R6 doens't have double building anymore"), and the skyline pairs now read as "some form of
   reveal with solid margin , it looks pretty 2d and fake, nothing is transforming there". On
   mismatch_7 the owner wants the buildings that are the same in both photos to keep their shapes
   while the rest morphs around them, as in the class A clip of 2026-09-23, without its artifacts.
   Objects are "very crudely cut out of background with rough edges" (mismatch_3, mismatch_2).
   Rulings: generated content is allowed as a helper (at least half of the objects original and
   consistent, no new objects); the layer source is the merged source with SAM 3; the five
   automatic pairs stay automatic. Round 7 is next.
   **Round 7 rendered (2026-09-29; `TRANSITIONS.md §12.21–12.23`; page `benchmarks/runs/2026-09-29/layered_r7/`)**:
   a measure of what explains a frame's change (`layered_diag.py change`: motion, reveal, mix; its
   three controls pass) orders five graded clips as the owner did: the ground's reveal share is
   6.1–7.7 % on the three accepted clips and 34.3 and 48.3 % on the two he called a reveal. The
   automatic score of round 7 (`--auto4`, elements from `layers_v3`) lowers it to 21.2 %
   (mismatch_1, the ground scales as one piece) and 13.4 % (mismatch_7, the ground follows a map
   fitted to 74 shared keypoints, so the towers keep their shapes), and keeps round 6's field on
   mismatch_6 and mismatch_4, where that field registers the two outlines (IoU 0.842, 0.829). On
   mismatch_3 and mismatch_2 the place an object leaves shows a generated background (item 4) and
   the object mattes are smoother (outline over smoothed outline 1.01–1.33, round 6 1.08–2.14).
   Not done: mismatch_5's crossfade, the boundaries on mismatch_6 and mismatch_4. Ungraded as of
   2026-09-29; the owner's boxes on the page are the next input.
4. **Generated keyframes as helper elements** (Research on the Strix Halo box; Track D): one or
   several intermediate keyframes from a multi-reference image model (FLUX.2-class), fixed seed,
   both photos as references, screened by `feat_floor` against both endpoints, then the
   deterministic engine interpolates between consecutive keyframes. No build before a measured
   keyframe passes the owner's boxes on two mismatched pairs. Full video generation stays out.
   Track D (2026-09-26, `research/track_D.md`): Qwen-Image-Edit-2511 (20 B, Apache-2.0, 1–3 input
   images, 57.5 GB bf16, 113 s cold per 1.6 MP image on a Strix Halo with the 4-step Lightning LoRA)
   first, FLUX.2 [klein] 4B (Apache-2.0, 7.75 GB) as the fallback; FLUX.2 [dev] and HunyuanImage-3.0
   do not fit the box or the licence; ROCm 10.0 lists gfx1151 with PyTorch 2.11–2.13 (FP16 validated,
   BF16 not; GPU pool defaults to half the RAM). The keyframes are made by a separate script the
   operator runs on the box and cached with a manifest; `transitions.py` only reads files (the
   offline contract holds). Every speed is reported or inferred, nothing measured.
   **Box facts 2026-09-26 (`mem:project/strix-halo-box`; track F `research/track_F.md`)**: the box is
   a shared production LLM sidecar (llama-swap on Vulkan RADV, 34 GB + 8B models resident, about
   30 GB free), auto-suspends, reboots Thu 05:00 BST, "never global changes". Least invasive route:
   stable-diffusion.cpp's Vulkan container pinned by digest (`/dev/dri` only, no ROCm), Qwen-Image-
   Edit-2511 Q4_K_M + Qwen2.5-VL-7B Q4_K_M + mmproj + VAE = 19 GB, one-shot with caps and a
   pre-flight (`scripts/research/strix_keyframe.sh`, NOT RUN); a container memory cap does not cover
   GPU pages on this APU, so the pre-flight and the quant budget are the protection. Lemonade covers
   image editing only with FLUX.2 klein and runs as a daemon. Probed read-only on 2026-09-26 (late;
   `mem:project/strix-halo-box`): 35 GB available beside the resident LLMs, GTT 53 of 123 GB used,
   Vulkan 1.4 RADV GFX1151, Docker 28.2 rootful (the user is not in the `docker` group → `sudo docker`
   with `--user`), the box's Tailscale logged out (reach = `ssh -J beelink yevhen@10.10.10.2`). Owner
   2026-09-26: "i am ok with your reccomended route in general" → the first one-shot run is the next
   session's item, with the owner reachable.
   **First run 2026-09-26 (fourth session, Track B; DECISIONS Track B line; `mem:project/strix-halo-box`)**:
   the recipe ran twice on the box without the owner (the owner's order of the same day); the inhibitor
   needed a patch (probe once, rely on `~/halo-hold`); two keyframes byte-identical (sha256 `c8d6f50f…`),
   wall 1,804 / 1,941 s at 1344×768, 17.7 GB of weights on the GPU, 22 GB of the 38 GB headroom used;
   the keyframe reproduces image 2 (sun 5 px from B's, 4.8 levels from B, 33.1 from A), not a midpoint.
   Page `benchmarks/runs/2026-09-26/keyframes/index.html`; the owner's eye decides (handover q2). Next
   experiment: a prompt that names the change, or a single-reference edit, or FLUX.2 klein 4B.
   **Prompting researched 2026-09-27** (`research/keyframe-prompting.md`; generator `scripts/research/keyframe_prompt.py`):
   both pipelines label the inputs "Picture N"; the guides say what changes and what stays, direct verbs,
   a role per reference, no "halfway"; the prompt is generated from the layered score at a clip time
   (one clause per layer, progress in words). Next runs: kf_02 single reference, kf_03 two references,
   kf_04 mismatch_6, kf_05 references pre-resized (sd.cpp keeps 2-MP references at full size).
   **Runs kf_02–kf_05 done (2026-09-27, fifth session, Track B, an Opus 5.5 subagent without the
   owner; DECISIONS Track B line; `research/keyframe-prompting.md §5.1`; page
   `benchmarks/runs/2026-09-27/keyframes/`)**: a single-reference, state-describing prompt leaves both
   photos (kf_02: 44.8 levels from A, 33.7 from B) but puts the sun at B's place (6.4 px) rather than the
   midpoint; both pictures as references reproduce Picture 2 again (kf_03: 4.3 levels from B); the
   day-to-night pair (kf_04) darkens the sky and adds stars over A's unchanged daylit buildings; a 1-MP
   reference costs the same per step as a 2-MP one (46.78 against 46.74 s), the second reference doubles
   it (82.16 s). Box clean after (hold file removed, no container, 38 GiB available). Ungraded: the
   owner's three questions are on the page. Next prompt experiment: the midpoint said as a position,
   not as a fraction of a move; then FLUX.2 klein 4B as the speed fallback.
   **Evening runs kf_06–kf_13 (2026-09-27; DECISIONS Track B2; `research/keyframe-prompting.md §5.2`;
   page `benchmarks/runs/2026-09-27/keyframes2/`)**: the owner found mismatch_4's keyframes "either too
   close to before, or to after" and kf_04 "promising , maybe still too hard edges". A positions prompt
   on photo A gives a new scene (kf_06); the deterministic composite as the only reference gives a
   cleaned picture with the composite's layout (kf_07: the sun within 1.1 px, 14.87 levels from the
   composite); FLUX.2 klein 4B (Apache-2.0, 9.0 GB on the box) does the same in 38.6 s against Qwen's
   969 s, byte-deterministic, recolouring more (32.85 levels). FLUX.2 [pro] is hosted only and was never
   used. Next: cleaned keyframes at three clip times of a round-4 clip, the deterministic engine between
   them. Ungraded.
   **The keyframe-cleaned clip built (2026-09-28; DECISIONS Track B; `research/keyframe-prompting.md §5.4`;
   `TRANSITIONS.md §12.15`; page `benchmarks/runs/2026-09-28/keyclip/`)**: kf_17–kf_22 (FLUX.2 klein 9B
   Q8_0, 50–69 s each) and the clips A → K1 → K2 → K3 → B on mismatch_4 and mismatch_6. Three faults
   measured: the tool chose class B on 1 of 4 and 4 of 4 segments; klein raised mismatch_4's exposure
   (mean L 18.8, 36.7, 33.2, 46.5, 26.2 along the clip); the motion stalls at every keyframe. Next:
   hold the exposure, one timing curve across the segments, the layered probe's fields between the
   keyframes. Ungraded.
   **Owner on the keyframe-cleaned clips (2026-09-28, verbatim)**: "mostly just sequences of crossfades
   betweeen interrmediate generated frames"; "not usable , if you plan to utilize those intermediate
   keyframes , lets see". The chain of the tool's morphs between keyframes is out. Open: a clip in
   which the layered probe uses the keyframes.
   **Keyframes used inside the layered probe (2026-09-28 evening; `TRANSITIONS.md §12.19`;
   `research/keyframe-prompting.md §5.5`; clips `benchmarks/runs/2026-09-28/keylayer/`)**: kf_23–kf_28
   (FLUX.2 klein 9B Q8_0, 50–95 s each) corrected the owner's two round-5 picks around three frames
   each, the correction moving with the clip. Mean L, the motion and the endpoints hold; the
   Laplacian variance at the keyframe frames falls by 20 to 66 %, because matching a keyframe's
   contrast to its composite scales its detail down. None of the six clips is a candidate. Untested:
   a colour match at low frequency that keeps the keyframe's detail. Graded 2026-09-29: on
   mismatch_6 "All keylayers in this example are inventing too much stuff" and their "transitions
   between states are just too discreet and dirty" (the owner confirmed on 2026-09-29 that this
   names the keyframe clips); on mismatch_4 both keep "one picture" and "transforms" and lose
   "nothing invented".
   **Generated backgrounds (2026-09-29; `TRANSITIONS.md §12.23`; `research/keyframe-prompting.md §5.6`)**:
   the first use of a generated picture as a helper under the owner's ruling of 2026-09-29. klein 9B
   at Q8_0 made one background per photo of mismatch_3 and mismatch_2 with the named objects removed
   (objects counted in the zone 28 → 1, 17 → 2, 1 → 0, 7 → 5); the probe shows it where an object
   has left, on at most 12.4 and 3.6 % of the canvas. Three of the four zones cover over half of
   their photo; the owner judges the ruling's first condition. Ungraded.
5. **The combination where nothing aligns** (Design): Track A's candidates (Regenerative Morphing as
   the reference; per-pixel switches only with colour harmonisation), after 3.
6. **Parked**: `--camera` stays an option (not a default); the per-frame generative bridge; TR7.

### Rank, revised 2026-10-17 — after the owner's verdicts on the box clip and on round 7 (`TRANSITIONS.md §12.24.9`, `§12.25`, `§13`)
Note of 2026-10-18 (round 10, `TRANSITIONS.md §13.17`): items 1–3 below ran through rounds 8–10; after his grades on round 9 (none on all three pairs) round 10 added soft mattes from a matting model, a fill and a soft reveal under a lifted layer, the sunset's finishing, and generated FLUX.3 keyframes inside a layer's matte bridged by the tool's own morph; three clips are on the round-10 page for his grades (ungraded as of 2026-10-18 01:00). Open rows from the round: T40–T44.
Owner (verbatim, 2026-10-17): "i feel like we are make small incremental fixes but we are stuck
conceptually". His two descriptions of the transition he wants (mismatch_5: "a super out zoom …
sun became very distant and eventually converted to galaxy core"; mismatch_3: "zoom out as if people
from the first phote are in the window pane of the second photo") are one mechanism no round built:
one scene inside a region of the other, revealed by one camera pulling back. Probed the same day
(`scripts/research/nest_probe.py`, page `benchmarks/runs/2026-10-17/nest/`, ungraded).
1. **The owner's picks on the probe page** (the two nested-camera clips) and his answers to the five
   questions of `TRANSITIONS.md §13.8`. DONE 2026-10-17 evening (`§13.10`): no pick, six faults, the
   framing "roughly correct", the camera ruling narrowed (§11 amendment), the egress and FLUX.3's terms yes.
2. **The transformation inside the container** (`§13.4` item 1): the bridge onto the dust lane by
   `morph_to` or the log-polar map, A's crowd onto B's group by `morph_to`, on the probe; the blind
   planner's plan for mismatch_5 (`§13.6`) is the specification. BUILT 2026-10-17 evening as the
   plan-driven renderer `scripts/research/director_render.py` (`§13.11`): the sun recedes into the
   core, the deck turns into the streak, the truss goes to the dust lane by an axis map; on
   mismatch_3 A sits in the glass plane by a homography, B's foreground is a depth layer; three
   plans by the planner (mismatch_2 blind). Page `benchmarks/runs/2026-10-17/director/`, UNGRADED. The director flow's first planned
   render follows on a held-out pair (every fixture pair carries a description by the owner; a new
   pair is asked for), by the session's model unless the owner has said yes to the egress.
3. **The nested camera as score keys** (`pullback` and `anchors`, the container as an `element`
   mask rule with a role; default-off in `layered_probe.py`, rounds 1–7 byte-identical through
   them; first the no-code test of `TRANSITIONS.md §13.6` stage 2), with parallax by the depth
   model as a knob; the transformation inside the container (`§13.4` item 1) comes BEFORE the keys. DROPPED 2026-10-17 evening: the renderer is a separate script that imports the
   layered probe's primitives, so no key enters `layered_probe.py` and the no-code test has no
   purpose; rounds 1–7 stay byte-identical by construction.
4. **Bridge → arm** (`§13.4` item 2): a semantic correspondence inside label-matched elements
   (DINOv3 or the layer source's own match), then `morph_to` or the log-polar warp.
5. **FLUX.3 image klein on the box** (`§13.5`): after the owner accepts the gated terms and the
   stable-diffusion.cpp container is re-pulled, one plate and one keyframe side by side with
   FLUX.2 klein 9B; adopt only on a measured win.
6. **The box repaint by ordered strokes** (`§13.4` item 3) over the pinned plate of `§12.24.8`.
7. **Parked, unchanged**: `--camera` as decoration; the per-frame bridge; TR7; the keyframe chain;
   whole-frame diffusion morphers (F3 by their own account, `§13.4`).

### Rank, revised 2026-10-20 — after the owner's grades on round 11 (the first accepted clip), the retrospective over eighteen graded pages (`research/2026-10-20/retrospective.md`) and the owner's order for a user-facing surface and a flow-analysis research line

1. **The two rules every pair needs, as renderer mechanisms** (`TRANSITIONS.md §13.20`, `plans/SCHEMA.md` "Additions of round 12"): the continuous motion model and the reveal guard, with their measures (`motion_px`, pauses, jumps, `b_inside`, `residual_edges`) run by the skeptic before any page. Round 12 is the first render under them, on the three graded pairs and three held-out pairs (mismatch_4, mismatch_6, mismatch_1) planned blind.
2. **UI1** (`ui_design.md` phase 1): the director's workbench, after the owner's answers Q1–Q2; the renderer's `--progress`, `--resolve-only` and stamp first.
3. **FL1–FL2** (`flow_research.md`): flow and tracking measures on adjacent frames (P1 DIS against the renderer's own maps, P2 CoTracker3); shape correspondence (contour Procrustes + thin-plate spline + YuNet, P4; DINOv3 parts).
4. **FL3** the chain's segments: P3, then denser FLUX.3 keyframes with the pose named (T45, T40).
5. **UI2–UI4**, **FL4** (frame interpolation inside a matte; after the owner's answer, T50).
6. **Parked, unchanged**: `--camera` as decoration; the per-frame bridge; TR7; whole-frame diffusion morphers; LoFTR (T51 measured: stays out).

## H — harness before exploration (evidence: `HANDOFF.md §7`, `harness.py`, backlog T2–T5)
| Slice | Goal (acceptance) | Seam | Revert | Gate / check | Size | Depends on |
|---|---|---|---|---|---|---|
| **H1** section selection | `harness.py --only C,O` runs the named lettered sections in ~seconds; default (no flag) runs every check unchanged (the count in `HANDOFF.md §7`); numbering untouched | `harness.py` top: wrap sections in `if want("C"):` guards; argparse | `[revert: commit]` — default path identical | the full run still passes whole; `--only A` runs exactly checks 1–5 (count asserted) | S | — |
| **H2** benchmark sheet | `scripts/bench.sh` (or `reveal.py bench`) runs `align` over every `fixtures/MANIFEST.md` row and writes one table row per pair (pair · mode · method · inliers · rmse_px · confidence · residual · changed_pct · wall s) to `benchmarks/<date>.md`; a baseline is committed once and every later run is diffed against it pair-by-pair | CLI section (`cmd_align` already writes `metrics.json`) or a script | `[revert: commit]` — no product behaviour changes | the sheet reproduces itself on a second run (deterministic); a deliberately broken constant changes the row | M | T4 (done); `scripts/bench_transitions.py --reveal` already writes the Reveal rows — H2 is the diff-against-baseline step on top of it |
| **H3** video frame-level checks | a new harness section (S; R went to the surface mode on 2026-12-26): decode the exported mp4 and assert per style — frame count = fps × seconds ± 1, first/last frames equal the stills, wipe seam position monotone, no all-black frame, fade luminance monotone between holds | `harness.py` after section L (checks 34–37 stay) | `[revert: commit]` | each new check names its red-making mutation (e.g. drop the last hold → frame-count check red) | S–M | — |

## E — exploration directions (each needs its own design pass in `/reveal` Design type before code)
| Slice | Direction (owner's words → concrete candidate) | Lane | Must not touch | First falsification probe |
|---|---|---|---|---|
| **E1** additional modes (first candidate RULED IN 2026-11-18: a subject repainted whole, fitted on its relief; "lets add it"; backlog T122; the research version is `wall_pairs.py fit`, the record `research/2026-11-17/wall_method.md`). **BUILT 2026-12-26** (commit 8a82c97) as `align --mode surface --subject "x,y;…"`. On `wall_1` and `wall_2`: 423 and 169 groove inliers, held-out rmse 1.18 and 1.41 full px, confidence 99 and 92. `H.npy` equals the research version's md5 on both. Harness 83–90, 92, 96, 97; `HANDOFF.md §11` | a third `MODES` key for a pair class `reshot` refuses and `loose` mis-fits (candidates the owner names — e.g. large parallax, mirrored/rotated re-shots, night/day) | new key; `reshot` and `loose` byte-identical | `CFG` defaults; the strict profile (`§9.8`) | one synthetic scenario triple (strict refuses · new aligns · same-scene still passes) in the harness N style, before any ladder change. Corrected 2026-12-26: "strict refuses" is tested as a plane error, because `wall_2` passes strict on the wrong plane (harness 86, 87, 89) |
| **E4** the AFTER-frame export (RULED IN 2026-11-18: "lets add it"; backlog T123) | an export that keeps the AFTER photo's full frame and warps BEFORE onto it, with a coverage mask of BEFORE's real pixels; the research version is `wall_pairs.py render-after`. **BUILT 2026-12-26** (commit 8a82c97) as `align --frame after`, for every mode: `after.png`, `before_aligned.png`, `before_coverage.png`; harness 91, 93–95; `HANDOFF.md §11` | a new export option, default `before`; the default export byte-identical | Reveal's third invariant on the default path (a `HANDOFF.md §11` row at ship records the option); the frames-piped renderer | `wall_1` and `wall_2`: `after.png` equal to the decoded source photo, and BEFORE's real share 77.6 % and 97.4 %. Corrected 2026-12-26, two statements. The shares: 77.6 and 97.4 % leave out the completion's cross-fade band; the mask alone reads 79.14 and 97.92 %. The md5 anchors of `wall_method.md`: 4 of the 12 (`after.png` and `before_aligned.png` of both pairs) hold for the pixels only, because a PNG's colour profile stores its creation time |
| **E2** algorithm improvements | a candidate estimator or refinement competing inside `estimate_alignment` (e.g. a second learned matcher, a better ECC seed, residual-field order/regularisation) | competes as a candidate; arbitrated on peripheral SSIM (decision 23) | ranking by inlier count; the score formula (decision 21); masked/dense flow (18, 20) | the H2 sheet before/after on every catalogued pair — no sheet, no claim |
| **E3** video transitions | new `--style` values beyond `wipe`/`fade` (e.g. radial wipe, split/blinds, zoom-reveal, morph-through-residual) + easing/hold parameters | new style branch in `export_video`; `wipe` default untouched | the frames-piped renderer (decision 6 rules out the xfade filtergraph) | H3 checks for the style's observable, on a synthetic pair, before the page control exists |

## TR — the transitions engine (added 2026-09-13; supersedes E3's "new `--style` values" as the home of transition work)
Owner order (verbatim, 2026-09-13): "we need to start building transitions feature/engine, alogside
existing logic ( do not alter and regress it )". Reference: `.claude/claude-docs/transitions-research/`
(the Impossible v0.1.0 artifact; its `RESEARCH-PLAN.md` E-numbers are cited below). Design of record:
`TRANSITIONS.md`. Every slice: zero diff to `reveal.py` unless the slice says otherwise.
| Slice | Goal (acceptance) | Seam | Revert | Gate / check | Size | Depends on | State |
|---|---|---|---|---|---|---|---|
| **TR1** deterministic core (rank: done) | `transitions.py pair A B --out DIR` renders morph / dissolve / flow-dissolve / snap-morph / iris / wipe / luma to mp4 + strip + report; harness with isolation, ground-truth field, byte-exact endpoints, decoded-mp4 checks | new files `transitions.py`, `transitions_harness.py` | `[revert: delete both files + the doc rows]` | Gate 1b 36/36; paid mutation (truncating casts → 4 red) | L | — | **DONE 2026-09-13** (synthetic only) |
| **TR2** real pairs (research E2; rank 2) | ten catalogued pairs × {morph, flow-dissolve, snap-morph} × {1 s, 3 s}: one sheet of `report.json` rows + strips; class routing right on every related pair; `edge_ratio` ≤ 1.5 on the smooth presets; owner rates ≥ 6/10 "usable as-is" | a bench script over `fixtures/MANIFEST.md` (shares H2's catalogue) | `[revert: commit]` | the sheet reproduces on a second run | M | T4 (done) | **first sheet 2026-09-13**, 12 pairs; owner picks 2026-09-14: 0 of 12 usable as-is; 3 closest-to-intent picks (match_1 flow-dissolve 1 s, match_4 and match_5 morph 3 s), "very far from perfect" — E2 gate NOT met; findings → TR2c, TR2d, TR9 |
| **TR3** Reveal seam (rank 5) | `reveal.py align … --video --style morph` (and the page) renders through `transitions` when importable, else degrades to `wipe` with a visible INFO line | `export_video` gains a lazy `import transitions` branch; `wipe`/`fade` untouched | new `--style` value (experimental lane) | H3-style decoded-mp4 checks in `harness.py`, in the next free section (S since 2026-12-26); the count in `HANDOFF.md §7` grows | M | TR2 verdict; owner yes on the one-way import (backlog T10) | OPEN |
| **TR4** clips and sequences (research E3, E8; rank 5) | `clips a.mov b.mov --cut-a --cut-b`, `sequence spec.json`, PTS-exact cuts, frame-exact stitch | new sections in `transitions.py`; video decode dependency | `[revert: commit]` | frame accounting vs `ffprobe -count_frames` | L | **T8** PyAV decision (duplicate `libavdevice` warning beside cv2, measured) | OPEN |
| **TR5** dense matcher upgrade (research E4; rank 3) | RoMa as the class A field when installed, behind `transitions.py warmup` with manifest + refuse-to-download; measured on the CPU first, then on MPS with a CPU-equivalence check on a fixture (median field difference stated in px); adopted when it wins on ≥ 5 of 7 related pairs by warping error and the owner's eye | correspondence branch | new method value; default path untouched | harness: offline proof as Reveal 80–82; device equivalence check | L | T11; a `fixtures/` row for the equivalence check | **NOT ADOPTED as a drop-in (owner verdicts 2026-09-15)** — 24 clips on six pairs: RoMa better 1 (match_3), same 1, DIS better 3 (match_4, match_5, mismatch_7), neither 1 (match_2); the ≥ 5 of 7 rule fails. Kept alive as a component: the owner likes RoMa's background motion (match_4 "wall and floor, more natural") and match_3 ("person grows"); rejected as the changed-region behaviour ("box … simply fades out and new one fades in, no transformations") and on low-certainty pairs (mismatch_7 "cheap 3d cloth effect"). Re-enter through TR14 (hybrid: RoMa where confident, a designed transformation inside the changed region) once TR14's design says what the changed region should do; speed 35–55 s per pair accepted by the owner, and on 2026-09-15: "i am ok even with 3-5 min of claculations pair for tests, if that will be needed, in general no hard upper limit ( reasonably still) while we experimenting". Scripts: `scripts/research/`. 2026-09-15: `hold-dis` (the tool's DIS field gated by the photometric changed mask, no weights) measured beside `hold` (RoMa): match_4 straightness 4.42 vs 2.54 px, `edge_ratio` 0.136 vs 0.027 — the owner's eye decides whether RoMa's background motion is worth 35–55 s and 1.7 GB per pair (`TRANSITIONS.md §10.8`) |
| **TR6** generative tier (research E14–E17) | measured s/frame and seed reproducibility for one backend on this Mac BEFORE any code lands; the device (MPS via torch, or MLX) is chosen by that measurement, with a CPU-equivalence check where a CPU run is feasible | — (research first) | — | the numbers in `TRANSITIONS.md §6` | XL | owner opt-in per backend (license, size) | **RESEARCHED + FIRST MEASUREMENT 2026-09-15** (`TRANSITIONS.md §10.7`): candidates and licenses from primary sources; SD 1.5 inpainting on MPS fp16 as a masked SDEdit pass on match_4: 1.43–1.62 s/step at 512×640, 14–16 s per image, seed-reproducible byte for byte, 2.4 GB RSS, a coherent intermediate mural but no temporal coherence; LTX-2.3 int4 through the MLX port (`keyframe`, start+end frame) is the video route — int4 pack subset 30 GB + Gemma 8 GB fetched into the session scratchpad, first run's status in the handover. **Fourth session 2026-09-15 (`TRANSITIONS.md §10.7`, sheet `benchmarks/2026-09-15-generative.md`)**: the bridge on the skeleton measured — SD 1.5 SDEdit with warped noise, a sin(πu) strength ramp and a flow-guided filter passes the E17 gate on all three pairs (mean step 1.15–1.39× the skeleton, endpoints the tool's), with identity drift on match_4 and tile artifacts on the wide mismatch_4 by eye; LTX keyframe cuts on both mismatches at 0.8, is continuous on match_4 at 0.6, and with five skeleton frames anchored is continuous on mismatch_1 but copies the skeleton's crossfade; DreamMover and DiffMorpher fail the E16 gate (time, endpoints, licence, gated weights). Owner picks 2026-09-22: all five pairs `none`, "horrible neural slop"; **REJECTED as measured** (Rank revised 2026-09-23) |
| **TR8** splat quality (research E5) | compare `forward_splat` against the softmax-splatting reference (Niklaus & Liu 2020, CPU fallback) on three fixture pairs with strong occlusion; port its importance metric only if disocclusion edges are visibly better | Warp section | `[revert: commit]` | frame hash + the owner's eye on strips | M | TR2 sheet | OPEN — rank after TR6 |
| **TR9** class B semantics and the anchor editor (research E9, E10, E13) | SAM 2 masks + DINOv2 patch matches as automatic anchors for unrelated pairs; a stdlib `http.server` page to drag anchor pairs and preview; SAM-mask portals | Correspondence section; a new page (its own module is a decision) | new method values; default path untouched | on the 5 mismatch fixtures the morph lands the salient subject without hand anchors; the owner produces a liked morph with ≤ 5 anchors | XL | TR2 verdict on mismatch pairs; weights need the TR5 warmup shape | OPEN — after TR6 |
| **TR10** depth camera move (research E11) | Depth Anything V2 Small per endpoint, layered mesh, virtual dolly/zoom-through, inpainted disocclusions | new style | new `STYLES` value | a 2 s zoom-through on a landscape fixture without tearing; s/frame recorded | XL | TR5 warmup shape | **FIRST MEASUREMENT 2026-09-15** (`scripts/research/depth_dolly.py`, sheet `benchmarks/2026-09-15-generative.md §4`): Depth Anything V2 Small on MPS, 0.3–2.7 s per image; v0 = the class B pan-zoom scaled by 0.5 + disparity with the depth as the splat importance (no layered mesh, no inpainting): no tearing at 10 % or 25 % zoom, holes ≤ 0.9 % at the mid frame, mean step 10–14 % below the uniform pan-zoom; still a crossfade with parallax by eye, and as the bridge's skeleton it doubles the flicker. The layered mesh with inpainted disocclusions is not built. **Owner 2026-09-23: "really liked the effect on all individual images especially z25 … at least as option" → rank 1, build as `--camera` (Rank revised 2026-09-23)**; `ramp` control added the same day (weight-free, correlation 0.62–0.93 with the model's disparity on the two landscape pairs)). **BUILT 2026-09-23** as `transitions.py pair --camera flat|ramp|model --zoom` (`TRANSITIONS.md §2.3`; harness L 44–51, 51/51; `flat` byte-identical on 14 preset × class hashes; `model` = Depth Anything V2 Small behind `transitions.py warmup` + `models/DEPTH_MANIFEST.json`, CPU, 0.3 s per image; sweep with the three cameras on the twelve fixtures `benchmarks/2026-09-23-camera.md`, the owner's picks 2026-09-25: 0 of 12, every camera "unnecessary pans and basically cross fading"; `--camera` stays an option, not the transition (DECISIONS 2026-09-26) |
| **TR11** color science and HDR (research E12) | OKLab and optimal-transport transfer vs the Lab path on day→night pairs; 10-bit decode, HLG/PQ kept in the clip's transfer function, `yuv420p10le` HEVC tagged `hvc1` | Color and Encode sections | new option values | an HLG iPhone clip round-trips without banding or a brightness step | L | TR4 (video I/O) | OPEN — after TR4 |
| **TR12** product surface (research phase 4) | sequence editor page (items, cut points, one transition card per join, advanced disclosure), audio crossfade across the window, presets saved as JSON | new page; sequence JSON | — | the owner edits a sequence without the CLI | XL | TR4 | OPEN — last |
| **TR4b** motion carry-over (research E7) | velocity from the 4 frames before and after a cut, extrapolated into the first third of the transition and eased into B's motion | Render section, `motion_carry` flag (default on for clips, off for photos) | flag | on a pan→pan cut the mean flow direction never reverses | M | TR4 | OPEN — with TR4 |
| **TR2b** certainty floor for the DIS residual (proposed from the sheet) | in class A, when the mean forward-backward certainty is below a floor calibrated on the sheet (match pairs 0.33–0.81; mismatch_7 0.05), morph on the homography alone and print an INFO line; mismatch_7's clouds stop tearing, the five match pairs are byte-identical | `dense_displacement` | new method value `homography-only`; default untouched above the floor | harness: a synthetic pair with an inconsistent region routes to the fallback and the INFO line appears; sheet re-run diffed pair by pair | S | the owner's rating of mismatch_7 | PROPOSED |
| **TR2c** class B frame border (defect, backlog T13) | on the seven mismatched fixtures no rectangular edge of the warped finish frame is visible in any frame: warp only the salient region under a soft mask and crossfade the rest, or feather by the warped frame's validity; the mismatch strips re-rendered and re-picked | Warp / Render sections, class B path | new behaviour behind the class B branch only; class A byte-identical (hash) | harness: a synthetic class B pair whose finish frame is shifted shows no border step inside the canvas (column profile has no edge); sheet re-run on `mismatch_*` | S–M | — | **DONE 2026-09-14** — shipped as a coverage-preserving pan-and-zoom per frame (`panzoom_field`, method `saliency-panzoom`, `classb_zoom` 10 %) instead of a masked warp: the seven mismatched fixtures go from 9–52 % uncovered canvas to none; harness K 41–43 with the paid mutation; class A byte-identical; sheet re-run 2026-09-14; the owner's review of the re-rendered strips (2026-09-15): none accepted, "more subtle", still "junky cross-dissolves" |
| **TR2d** certainty-weighted warp | inside low-certainty regions the displacement is scaled toward zero so textures dissolve in place instead of arriving from one side (match_4) and the subject does not shift (match_5); measured against §5a's warning: no straight edge bends (signed-edge metric from Reveal harness O on the box edges) | `morph_frame` | new `TCFG` switch, default on only after the sheet and the edge metric agree | frame hash on match pairs when off; box-edge straightness on match_4/match_5 when on | M | TR2 picks (done) | **MEASURED 2026-09-15, as written REJECTED**: displacement × certainty detaches the changed object from the camera motion (match_5 2.9 px vs 70 px; mismatch_7's sky freezes while the skyline moves 330 px); the basket cannot see it (warping error falls). Superseded by the residual form `hold` inside TR14 (`TRANSITIONS.md §10.2`) |
| **TR13** canvas modes | `--canvas letterbox` (pad instead of crop, both photos fully visible) and `--canvas shared` (the largest area both photos cover, the old `common` rule) beside the default `finish`; the owner ruled 2026-09-14: "finish target ratio wins, also may want to add letterbox optional mode + find least common ration/area mode" | `common_canvas`, `cover` | new option values; default untouched | harness J | S | — | OPEN — when a pair needs it |
| **TR14** changed-region transformation (owner verdicts 2026-09-15) | design pass first: what a repainted box, a re-posed person or a changed sky should DO between the endpoints — the owner rejects both "texture arrives from one side" (DIS, 2026-09-14 picks) and "fades out and fades in, no transformations" (RoMa, 2026-09-15) for the paint on the box, likes the box holding its position ("i liked how the box itself holds position"), and asks for "interesting intermediate transformations of parts". Candidates to measure on match_4 / match_5 / match_3, cheapest first: (1) certainty-scaled displacement (TR2d) as the floor, (2) a designed deterministic effect inside the low-certainty mask (luma-ordered or gradient-flow reveal, structured dissolve) over RoMa's background field, (3) the generative tier (TR6) steered by the mask; keep "fade in place" as a named mode (owner: "may be useful as transition mode in our reveal app") | Correspondence + Render sections; a mask from RoMa certainty or the DIS changed-region detector | new mode / option values; default untouched | box-edge straightness (Reveal harness O) on match_4/5; the owner's clips verdict | M design, then L | TR5 probe scripts; TR6 measurement for candidate (3) | **DESIGN WRITTEN 2026-09-15** (`TRANSITIONS.md §10`; probe `scripts/research/tr14_variants.py`, nine variants on match_3/4/5 + mismatch_7, page `benchmarks/runs/2026-09-15/tr14/index.html`, numbers `benchmarks/2026-09-15-real-pairs.md`). TR2d as written rejected (an uncertain region stops following the camera: match_5's boxes move 2.9 px against 70 px of camera motion). The floor is `hold` = camera motion + (field − camera motion) × certainty: the object holds its place on every pair and mismatch_7 loses the cloth effect (warping error 0.0081 vs DIS 0.012, RoMa 0.0194). Three deterministic effects inside the photometric changed mask (`luma`, `edge-grow`, `melt`) and a weight-free `hold-dis` await the owner's picks. Implementation shape: one spec option `--changed flow\|hold\|luma\|edge-grow\|melt`, default `flow` byte-identical; five harness checks named in §10.6. Owner picks 2026-09-15: 0 of 4 acceptable, "hardly see any improbements since previous runs"; match_4 → `dis`, match_5 → `hold-dis`, match_3 → `roma`, mismatch_7 none; `melt` out ("too wobly"); direction = "even more transformation" with "a bit luma": next probe = motion-bearing field + partial-strength luma reveal + a stroke-flow along B's structure (sheet §Owner picks) |
| **TR7** speed pass, deterministic tier | per-frame cost at 1080p from 0.160 s toward ≤ 0.10 s and at 4K from 0.69 s toward ≤ 0.45 s, frames byte-identical (hash before/after on the harness pair) or the DECISIONS line says what moved and by how many levels. Profile 2026-09-13 (morph, M3 Pro, per frame at 1080p / 4K): color path 0.055 / 0.243 s (34 %), hole fill + mix + cast 0.049 / 0.213 s (30 %), two forward splats 0.040 / 0.159 s (25 %), two backward warps 0.017 / 0.071 s (10 %); correspondence once 0.36 / 1.51 s; encode 0.037 / 0.064 s per frame. Levers in order: Lab of A and B converted once per transition instead of per frame; in-place hole fill; `cv2.blendLinear` for the per-pixel mix; skip the backward-warp fallback when coverage has no hole; splat both endpoints in one scatter | `transitions.py` Color / Warp / Render sections | `[revert: commit]`; output unchanged by contract | Gate 1b + the frame hash | M | — | **rank 1** |

## UI — the director's workbench (added 2026-10-20; design of record `research/2026-10-20/ui_design.md`; backlog T52)

| Slice | What | Where | Revert | Gate | Size | Depends | Rank |
|---|---|---|---|---|---|---|---|
| **UI0** renderer hooks | `--progress` (a `PROGRESS i n` line to stderr every 5 frames), `--resolve-only` (the canvases, the resolved anchors, faces, discs, lines and the guard's arrival per beat, then stop), a renderer stamp (md5 of `director_render.py` and `transitions.py`) and `--layers-dir` / `--mattes-dir` in `info.json`; each default-off, the mp4 md5 equal with and without the flag on a round-11 plan | `scripts/research/director_render.py` | the flags | md5 equality | S | — | DONE 2026-10-21: the three flags and the stamp in `info.json`; the round-11 café renders byte-identical with `--progress` (md5 d1dd9762…, 19 progress lines) and the round-12 sunset without the new keys (0485681a…); `--resolve-only` writes `canvas_A.png`, `canvas_B.png`, `anchors.json` in 7.8 s |
| **UI1** phase 1 | `scripts/research/director_ui.py`: a stdlib `ThreadingHTTPServer` on 127.0.0.1:8379 (the shape of `reveal.py`'s server), one embedded vanilla-JS page, the job folder `benchmarks/runs/<date>/workbench/<id>/` as the only state; panels Inputs (the pairs with a plan), Analysis (Reveal's verdict and numbers, the transitions class, element / disparity / matte overlays, the element tables), Plan (the concept's knobs with range and default, a timeline with draggable windows → `<name>.window` knobs, mute and solo by `skip`), Render and review (480 px draft or full, the progress line and log tail, a frame scrubber with the motion and step profiles and the pauses and jumps marked, A | frame | B), Grade (the picks form in the shape of `director_picks_11.json`, saved into the job folder); acceptance: he loads mismatch_3, sees the overlays within 30 s, edits two knobs, renders a draft with progress, scrubs it, grades it, and the picks file has exactly the keys of `director_picks_11.json`; re-rendering from `render.json` gives the same md5 | a new research script (a third root tool `director.py` is the owner's decision, Q1) | delete the file | the acceptance check; neither tool touched | M (4–6 h best case, two sessions worst) | UI0 | BUILT 2026-10-21 (`scripts/research/director_ui.py`, 1,161 lines, an Opus 5.5 subagent; the §7 acceptance check passed headless step by step except the automatic browser open, UNVERIFIED; the mismatch_3 480 px draft md5 5b3ee379… on six renders; the Fable review in `research/2026-10-21/ui1_review.md`) · 2026-11-05: superseded by the studio's director flow (phase B of `STUDIO.md §9`, built that day; `STUDIO.md §13`). `director_ui.py` was removed on 2026-11-06 (`git rm`, md5 ab4a1366e1349bf04c56c81a7a71f44d) after the fix round made row 22 of the retirement checklist pass, the grade form pre-filled from the last picks file (DECISIONS 2026-11-05 eleventh line). The other 15 counted rows passed on 2026-11-05 (`research/2026-11-05/b_acceptance.md`) |
| **UI2** every knob, plans with provenance, import | every schema key with its range (a range table beside `SCHEMA.md`); "save as plan" writes `plans/<pair>_<stamp>_owner.json` with an `edited` provenance block, never the frozen plan; importing a new pair (copy into `fixtures/`, the layer source and the mattes as background tasks with progress); the jobs rail with cancel | `director_ui.py`; `layer_merge.py`, `matte_source.py` as subprocesses | — | the owner's eye | M | UI1 | 5 · 2026-11-05: partly in the studio (phase B, `STUDIO.md §13`). The director flow holds the renderer's `--set` table as data (112 rows; a range only where `SCHEMA.md` states one) and saves a plan in the job with its provenance through `POST /api/jobs/<id>/plans`; the plan panel has no save control yet (`research/2026-11-05/b_director_build.md`). The pair flow links two photos given by path. The rail lists the running tasks, and the inspector cancels one. The import into `fixtures/` with the layers and mattes as background tasks stays phase C (`STUDIO.md §9`) · 2026-12-26: the import into `fixtures/` is built as the align flow's stage "add to fixtures"; its layers, mattes and readers as background tasks are not (backlog T151, T166) |
| **UI3** annotation, layers, suggestions, requests | box / point / stroke / polygon on either photo snapped to element ids and stored in the plan's coordinates with provenance; the layer list (order, inside / front, soft / hard, solo, mute, the plate shown); faces, discs, lines from `--resolve-only`; the skeptic's faults as scrubber markers; "ask the planner" and "ask for a keyframe" as request files the Claude Code session picks up (the approved egress, T36); the suggestions panel from the tooling list filtered by the relation | `director_ui.py` | — | the owner's eye | L | UI2 | 5 · 2026-11-05: stays for the studio's phase D (`STUDIO.md §9`: annotations snapped to layer ids) · 2026-12-26: a polygon and a box can be drawn on the viewer's picture (`web/js/draw.js`), for the align flow only. Snapping to element ids is phase D's sixth slice (T165) · 2026-12-27: marks painted on the photos are BUILT in the four flows of commit a337c86 and become matched points, `leg_anchors`, the surface fit's outline or a directed clip's elements; the layer list with solo and mute, and "ask for a keyframe", are not |
| **UI4** match pairs, sequences, photo ↔ video | match pairs through the same panels (Reveal's aligned stills and changed-region mask as overlays); a sequence as N−1 pair jobs plus a stitch task on one shared canvas (`director_stitch.py`, the shape of the loop track's `build_loop.py`); V1 a clip's first or last frame as an endpoint (cv2 extraction, the stitch), V2 a still into a clip by the depth camera, V3 a transition landing on a moving clip after TR4 (PyAV, T8) | `director_ui.py`, a new `director_stitch.py` | — | the stitch's endpoints byte-equal | L | UI2, TR4 for V3 | 5 · 2026-11-05: its match pairs stay for the studio's phase C (the align flow), its sequence stitch and video endpoints for phase D (`STUDIO.md §9`) · 2026-12-26: match pairs are BUILT as the studio's align flow. The stitch and the video endpoints are phase D's fifth slice (T164) · 2026-12-27: V1 and the stitch are built as the studio's sequence flow, of which the script `join_clips.py` is committed (a337c86) and the rest is in commit f6071fc of the same evening; V2, V3 and motion through a joint are not |
| **UI5** the studio: one page over every flow (owner order 2026-11-04: "full control over everything from UI … expose all the tool, show visually all the processes (and let me tune them) … regardless on type of match / mismatch … with external and internal models, optional halo box support … also original reveal features") | `scripts/research/studio.py` per `STUDIO.md` (the design of record, 2026-11-04): a stage strip per job, a registry of stages (argv, outputs, knob schema), the job folder with restart reconciliation, the four flows (align, pair, director, loop), the comparator and the shared frame axis, request files for the session, the models panel and the box queue; `PRODUCT.md` and `DESIGN.md` ("the light table") at the root; impeccable's passes on the served page | a new research script and a new port; `loop_seq.py` gains default-off flags (`STUDIO.md §7`); neither tool | delete the file | the acceptance checks of `STUDIO.md §9` (phase A: the angel sequence from the folder to a graded page; a2's md5 reproduced; a restart during a render reconciled) | L (phase A one session; B–D a session each) | UI1, LP1–LP4 | PHASE A1 BUILT 2026-11-04 evening (`scripts/research/studio.py`, 127.0.0.1:8380: the loop flow end to end on the angel sequence, the a2 md5 reproduced through the page, a restart reconciled; the acceptance drive 13 of 15 then fixed; the Fable review's two high defects fixed; the detector at 0; `STUDIO.md §12`'s last paragraph names what A2 keeps) · DESIGNED 2026-11-04 (`STUDIO.md`; two skeptic lenses and a comp under `research/2026-11-04/`); his six answers recorded the same evening (§10: a full rewrite, the workbench retired at phase B, a graph view and hints in A2, the box optional in every flow); phase A1 is the next session's build — 2026-11-05: the studio became the package `studio/` (`reveal-studio` 0.2.0; `STUDIO.md §13`; its own uv venv, 373 unit, 14 integration and 2 acceptance tests, Gate 3 `make -C studio qa`); the A1 acceptance reproduced on it 15 of 15 and `scripts/research/studio.py` RETIRED; phase A2 BUILT on the package the same day (the plan editor with bars, forms and undo, the rulings table, the page's variants, the fits table, the probe and measure stages, the stalls and jumps, the stability plot, the comparator's five modes, the graph view) and reviewed before his eye (DECISIONS 2026-11-05 third and fourth lines); phases B, C and D stay as `STUDIO.md §9` lists them · 2026-11-05: phase B BUILT on the package (`STUDIO.md §13`): the pair transition and director plan flows on the shared shell, the loop's repaint leg default-off. The two director anchors reproduced (01b3cf3c…, 5b3ee379…) and the a2 md5 c302623f… held. The tree of commit 0a5a260 collects 550 unit, 24 integration and 5 acceptance tests. The Fable review passed 12 of 13 constraints, the critique scored 26 of 40, and the acceptance drive passed 54 of 61 checks. The fix round of 2026-11-06 fixed 49 of the 50 items they listed, every gate green (`research/2026-11-05/b_fixes.md`) · 2026-12-26: phase C BUILT on the package, except the readers of the import (`STUDIO.md §9`, `§13`, `§14`). The align flow runs Reveal's own features and the wall pairs' method; match_4 gives 481, 0.79 px and 94 through it, and `wall_1` and `wall_2` their recorded md5s. The page was restructured by his order: a start screen, one bar that names the next step, a grouped strip. A first loop draft takes 5 clicks and 1 typed field (13 and 8 before). At commit 8d7a755 `make qa` passed with 709 unit tests; at 8d04591 the six acceptance drives passed. The same evening two reviews found 1 MAJOR (in `reveal.py`, fixed in commit 29ffc56) and none in the studio, a critique scored the page 27 of 40 (22 for the old one), and a fix round closed 57 of 59 items; `make qa` then passed with 752 unit tests (`STUDIO.md §13`). Phase D is DESIGNED in six slices (`research/2026-12-26/d_research.md`; backlog T160–T165). The next session builds the first one, "improve on the box", with his answers: FLUX.3 distilled, the box on his press, 30 minutes of quiet · 2026-12-27: the editor came before it (`STUDIO.md §9` row E, `§13`); "improve on the box" (T160) is next |
| **LP1** loops from a photo sequence (2026-10-30) | the owner's Halloween sequences as looped clips: `scripts/research/loop_seq.py` (registration, a plan of holds and transitions, RIFE in-betweens inside the change matte, a teleport, cuts, a rewind, a breath; the page); 24 candidates on `benchmarks/runs/2026-10-30/halloween/index.html` | a research script and plans; neither tool | — | his grades on round 2; then T63 (a prop by anchors), T64 (a plain-wall still), T65 (a teleport's plate), T66 (a many-person pair), T67 (the breath on holds) | M (a session) | — | BUILT 2026-10-30, round 2 GRADED the same day (his words in the sheet), round 3 rendered from them (a continuous chain, a slide, a rise; `TRANSITIONS.md §13.25`), UNGRADED |
| **LP2** the loop flow in the app and UI (owner order 2026-10-30: "make this functiaonality a tunable part of our main app and UI ( separate additional flow )") | a separate flow: a sequence folder in, registration, a plan with every knob of `loops.md` tunable (holds, counts, the chain's profile and weights, the method per leg, boxes drawn on the still), drafts with progress, the measures, mp4 and gif out; the playbook `.claude/skills/reveal/references/loops.md` is the spec; the host is a decision (`director_ui.py`'s job folder and subprocess runner, or Reveal's page) | a design first (where it lives, the request shape, what the UI draws), then the build in slices | its own decision line; nothing in either tool without his word | he runs a sequence to a graded loop without the session | L (two sessions) | LP1, UI1 | DESIGNED 2026-11-04 as part of UI5 (`STUDIO.md`: the loop flow is phase A of the studio); BUILT as phase A1 the same evening (registration with the lock windows, readers, the plan editor, drafts and full renders with progress, the viewer with the step series, the skeptic request, the page behind the review gate, his grade text per round); the bars and forms, the probe and the comparator modes are A2 |
| **LP3** the seasons loop (2026-11-01; owner order of that day) | three stills of one city view across seasons as looped clips. Round 1 (`loop_seq.py` `slices`: bands, a lattice, chevrons, a streak, a wave; the RIFE loop; the director's barcode) REJECTED by his word the same day; round 2 (`sheets`: two whole pictures sliding across the held summer from opposite corners, passing each other, leaving; carried, drifting with depth parallax, or a wipe; a contact shadow; a small motion blur; buildings that take a season early and keep it late by Poisson plates) on `benchmarks/runs/2026-11-01/seasons/index.html` | two research-script methods and twelve plans; neither tool | — | his grades on round 2 | M (a session) | LP1 | BUILT 2026-11-01, round 1 REJECTED, round 2 UNGRADED (`TRANSITIONS.md §13.27`, the sheet `benchmarks/2026-11-01-seasons.md`) |
| **LP4** the angel portrait loop (2026-11-04; owner order of that day) | two portrait stills of two people on a couch, the ring light behind one as a halo; "fluid, breathing, nice depth, see what else can be added". Round 1: the registration locked on the ring (`prep --lock-window`), whole-frame RIFE with a 4 % margin and the mouth on its own snap ease, a breath about the halo, a depth sway (`parallax`), the halo's bloom (`glow`), a slower tempo (3.4 s) and a breath pushed in by depth (`breath.depth_k`); five candidates on `benchmarks/runs/2026-11-04/angel/index.html` | research-script keys and five plans; neither tool | — | his grades | S (a session) | LP1 | BUILT 2026-11-04; a2 and a3 ACCEPTED the same day ("options 2 and 3 are fine , close this effort"); CLOSED (`TRANSITIONS.md §13.28`, the sheet `benchmarks/2026-11-04-angel.md`) |

## FL — flow, tracking, in-betweens and shape correspondence (added 2026-10-20; research of record `research/2026-10-20/flow_research.md`; backlog T47–T51)

| Slice | What | Where | Revert | Gate | Size | Depends | Rank |
|---|---|---|---|---|---|---|---|
| **FL1** flow measures on adjacent frames | P1: DIS (and RAFT-large, torchvision, a research dependency) against the renderer's own displacement maps on a round-12 clip, the error per element; P2: CoTracker3 offline on the CPU on the café clip: per-element tracks and visibility, the plateau at frames 54–71 of round 11 read from the tracks; weights behind a warmup + manifest in the research tree; the measure lands in `info.json` beside `motion_px` | `scripts/research/` (a probe), `director_render.py` | a probe; the measure default-off | the numbers against the skeptic's hand count | M (1.5 days) | — | 3 |
| **FL2** shape correspondence | P4: contour Procrustes between A's element and B's counterpart, a thin-plate spline from matched contour points plus YuNet's five landmarks (a numpy solve), DINOv3 ViT-S patch pairs inside label-matched elements as extra pairs; the test is rule 4's Chamfer ≤ 8 px RMS at 1920 px on the sun → core, the truss → dust lane and the man → man | a probe, then the chain's lead and `morph_to` | the plan field | Chamfer | M (1 day) | — | 3 |
| **FL3** the chain's segments | P3: matches inside the man's matte on k1 → k3 (is the low consistency the estimator's or the content's); then denser FLUX.3 keyframes with the pose named and A as the first reference (T45), so no segment is a dissolve (consistency ≥ 0.5 as the bar) | `director_render.py` (`keyframe_chain`), the box recipe | the keyframes are files | consistency per segment | S + box time | FL2 | 4 |
| **FL4** frame interpolation inside a matte | P5: RIFE (MIT) or EMA-VFI (Apache-2.0) between two of our own stills of the same person at nearby poses, inside the subject's matte, labelled as generated; one face per frame as the screen; only after the owner's answer to T50 | a probe | — | the keyframe screen | S (0.5 day) | the owner's answer | PROBED 2026-10-21 (`scripts/research/rife_probe.py`, RIFE v4.26 from `hzwer/RIFE`, weights behind `warmup` + `RIFE_MANIFEST.json`, CPU 0.34 s per frame): one face per frame PASS, flow consistency 0.787 against 0.153 PASS, double exposure inside the matte 13.6 % against the 1 % bar FAIL (a see-through phone hand); the seven in-betweens ride the round-13 café variant as chain keyframes, labelled generated, for his eye; `research/2026-10-21/fl4_rife.md` |
| **FL5** LoFTR | measured 2026-10-20: stays out (decision 22; T51 closed) | — | — | — | — | — | closed |

## Open decisions — answered by the owner on 2026-09-13 (verbatim; DECISIONS line of the same date)
1. **Rank:** "speed up phases so we have results including potential models quicker" → the Rank
   section above; TR slices before H/E slices.
2. **Fixture location (T4):** "gitignored fixtures INSIDE project" → `fixtures/` at the repo root,
   `/fixtures/*` ignored, `fixtures/MANIFEST.md` tracked.
3. **Lint gate (T6):** "At your discretion , i want to get to dense matcher upgrade and generative
   tier soon enough" → no lint gate now (agent's call: the two harnesses and `py_compile` are the
   gates; revisit at the first phase boundary). Backlog T6 → DEFERRED.
4. **Push policy:** "direct to `origin main` all the time , no need for branches" → the agent commits
   on `main` and pushes at Phase 4; no branches, no PRs.
5. **`HANDOFF.md` role:** "migrate and adjust as needed" → moved to `.claude/claude-docs/HANDOFF.md`
   with a dated §11 Amendments section; `TRANSITIONS.md` lives beside it.
Open now: none from this list. Standing questions live in `NEXT_SESSION_PROMPT.md §5`.

## Amendments
| Date | Change | By |
|---|---|---|
| 2026-12-27 | UI5: the studio's editor BUILT from his order of that day (commit a337c86), and UI3's marks with it; UI4's sequence flow followed in commit f6071fc the same evening. The drive of the evening calls it not ready for his eye (`e_acceptance.md`), and a fix round follows. The marks and the clips came before "improve on the box" (T160), which is next. `STUDIO.md §9`, `§13`; `research/2026-12-27/` | the documents track of the 2026-12-27 session |
| 2026-12-26 | UI5, phase C BUILT: the align flow with the wall pairs' stages, and the page's restructure ("make it intuitive and straightforward ( without loosing functions)"). UI4's match pairs are done with it; UI2 and UI3 carry a note. Phase D designed in six slices, none built: the first is scheduled for the immediate next session by his answer of 19:50 ("whole first sclice but can schedule for immediate next session if too big"). `STUDIO.md §9`, `§13`, `§14`; backlog T144–T167; `research/2026-12-26/` | the documents track of the 2026-12-26 session |
| 2026-12-26 | E1 and E4 BUILT as one slice of `reveal.py` (commit 8a82c97), both off by default: the mode `surface` and the export `--frame after`. With them came `--emit` and seven fine-tune options for the studio (the owner's answer of the same day). The harness went from 82 to 102 checks and from under one minute to about two, which raises the value of H1. Three acceptance statements in the two rows carry a correction of this date. H3's section letter moved from R to S. The smooth field and the completion stay in `scripts/research/wall_pairs.py`, which now takes its inputs by arguments (backlog T125 closed) | the documents track of the 2026-12-26 session |
| 2026-11-18 | E1 and E4 RULED IN by the owner ("lets add it"): the surface fit as a new mode and the AFTER-frame export enter `reveal.py` as one slice after a design pass, before phase C's stages for them; `STUDIO.md` section 14 lists what the design must settle; DECISIONS 2026-11-18 third line | the main thread |
| 2026-11-18 | UI5, phase C: the align flow also takes the wall pairs' method (the inlier map, the surface fit on groove maps, the smooth field, AFTER as the frame of record, the coverage mask and the completion, crops that keep marked content, the joint measure, the skeptic's A/B); `STUDIO.md` section 14; the owner's order of 2026-11-18 in DECISIONS; the record `research/2026-11-17/wall_method.md` | the main thread |
| 2026-11-05 | UI5: the studio is the package `studio/` (the port, the A1 acceptance on it, the retirement of the research script, phase A2 built, reviewed and fixed: 37 of the 39 items the review and the critique listed); LP2's host question closed by the package; `STUDIO.md §13`, `AGENTS.md`, `conventions/studio.md`, the skill's `references/studio.md` | the 2026-11-05 session |
| 2026-11-05 | LP1, LP3, LP4 and the grade questions (s7, s9, s10; c1) CLOSED by the owner's word ("that work is done"); the files and logs stay; from now on an ad-hoc request for a transition, a sequence or a mismatch pair goes through the studio (UI5), and each one is an occasion to improve it; phase B is the next session's whole mission | the owner, 2026-11-05 |
| 2026-10-20 | Rank revised after the owner's grades on round 11 and the retrospective: the two universal rules as renderer mechanisms first, then UI1 and FL1–FL2; two slice families added (UI, FL) with the design and research of record under `research/2026-10-20/` | round-12 session |
| 2026-10-17 | Rank revised after the owner's verdicts on the box clip and round 7 (no pick on 5 of 7 pairs; "stuck conceptually"): the nested camera probed on mismatch_5 and mismatch_3, the director flow designed (`TRANSITIONS.md §13`), FLUX.3 image klein researched; items 1–7 above | rethink session, 2026-10-17 |
| 2026-09-13 | Drafted at bootstrap from the owner's directions and `HANDOFF.md §7/§9`; unranked | bootstrap session |
| 2026-09-13 | Added §TR (transitions engine, six slices) from the owner's order and the Impossible research artifact; TR1 shipped the same day; E3 stays as the Reveal-side `--style` lane and is now reached through TR3. H1/H3 unchanged, still unranked | transitions session |
| 2026-09-13 | Owner answered the five open decisions (quoted above); plan RANKED; TR7 (speed pass) added with the measured profile; TR5/TR6 carry the device rule from `HANDOFF.md §11`; design docs moved under `.claude/claude-docs/` | transitions session, evening |
| 2026-09-14 | Owner picks ingested (0 of 12 usable as-is, 3 closest-to-intent picks; E2 not met); canvas ruling "finish target ratio wins" implemented as the default policy; TR2c (class B border defect), TR2d (certainty-weighted warp), TR13 (canvas modes) added; blanket approval to fetch backends; PyAV approved | transitions session, 2026-09-14 |
| 2026-09-13 | Rank revised after the owner's first review of the sheet: TR5 → TR9 → TR6 → TR7 → TR2b → TR3/TR4 → H/E (quotes in §Rank) | transitions session, night |
| 2026-09-23 | TR10 built as the `--camera flat|ramp|model` + `--zoom` option of `transitions.py` (rank item 1 of 2026-09-23); TR10 row and §Rank item 1 marked built | transitions session, 2026-09-23 (second) |
| 2026-09-14 | TR2c shipped (class B pan-and-zoom within the coverage slack; T13 closed); TR5 preparation started in a scratch venv (romatch 0.1.2, MIT; DINOv2 backbone Apache-2.0; two weight files) | transitions session, 2026-09-14 evening |
| 2026-09-15 | Rank revised after the owner's direction (mismatches first, generative bridge on the deterministic skeleton, blanket approval for experiments and resources); TR6-A/TR6-B, TR10, TR9, TR14 second probe scheduled | transitions session, 2026-09-15 (third, late) |
| 2026-09-15 | Owner picks on the TR14 page ingested: 0 of 4 acceptable; the position hold reads as a fade; next probe = motion-bearing field + partial luma + stroke-flow; `melt` out | transitions session, 2026-09-15 (third, late) |
| 2026-09-15 | TR14 design written (`TRANSITIONS.md §10`): TR2d as written rejected, `hold` (residual form) is the floor, three deterministic effects + `hold-dis` on the review page for the owner's picks; TR6 researched and first-measured (SD 1.5 inpainting on MPS; LTX-2.3 MLX keyframe fetched) | transitions session, 2026-09-15 (third) |
| 2026-09-15 | Owner verdicts on the RoMa clips: 1 better / 1 same / 3 DIS better / 1 neither → TR5 not adopted as a drop-in; TR14 (changed-region transformation) added as the next design pass; rank now TR14 design → TR2d measure → TR6 measurement → TR9 → TR5 hybrid | transitions session, 2026-09-15 |
| 2026-09-14 | TR5 probe on match_2/3/5 at the owner's order: 2 wins, 2 ties of 4 pairs; speed gate for the dense matcher lifted by the owner; TR5 integration is the next slice, TR2d folds into it (RoMa's certainty is the weight) | transitions session, 2026-09-14 late |
| 2026-09-13 | Coverage map of the research artifact written (`TRANSITIONS.md §8`); every experiment not yet planned got a slice: TR8 splat quality, TR9 class B semantics + anchor editor + SAM portals, TR10 depth camera move, TR11 color science + HDR, TR12 product surface, TR4b motion carry-over. Owner: "make sure we account … for any useful content in … impossible artifact prototype" | transitions session, late |
| 2026-09-26 | Owner picks on the camera sweep ingested (0 of 12; all cameras "unnecessary pans and basically cross fading"); retrospective written (`audits/retrospective-2026-09-26.md`); §Rank 2026-09-26 PROPOSED, owner to confirm: goal paragraph → goal metrics → theme anchors (hand-placed, then Track B's recipe) → the combination where nothing aligns → cameras and generative parked | retrospective session, 2026-09-26 |
| 2026-09-26 | Owner confirmed the goal paragraph and refined F3 (verbatim in DECISIONS); §Rank 2026-09-26 RANKED; item 2 (goal metrics) BUILT; items 3–4 rewritten as the layered scene transition and generated keyframes on the second machine | retrospective session, 2026-09-26 (second half) |
| 2026-09-26 | Second half: owner named the second machine's docs and ordered the theme anchors; hand-placed anchors page (four variants × six pairs) + automatic probe rendered; `--anchor-falloff` built (T16 closed); Strix Halo route researched (track F) and recorded, not run | retrospective session, 2026-09-26 (late) |
| 2026-09-26 | Owner picks on the theme-anchors page ingested (no clip one picture or transforming; the frame edge rejected; whole-frame rotations rejected; per-pair layered orchestration described); item 3 rewritten as the orchestrated layered transition with a per-scene score; the anchors' default falloff set to 0.45 | retrospective session, 2026-09-26 (late) |
| 2026-09-26 | Third session: the orchestrated layered transition designed (`TRANSITIONS.md §12`) and probed from hand-written scores on mismatch_6 (as the owner scored it, two timings), mismatch_4 (sun by the Gaussian map, skyline, water, clouds) and mismatch_3 (depth bands); page + sheet; no tool change; owner grades next | layered session, 2026-09-26 (third) |
| 2026-09-26 | Owner picks on the layered page ingested: mismatch_6 layered clips are the first graded "content transforms" (one picture on none; contours, afterimages, rushed, crossfade present); mismatch_4 / mismatch_3 layered clips rejected as "patchy dirty" → noise-ordered patch reveals out; next = a mismatch_6 probe aimed at one picture | layered session, 2026-09-26 (third, late) |
| 2026-09-26 | Owner orders for the next session recorded: the box run scheduled without the owner (resource rules stand); round 2 on mismatch_6 targets the tree crown, the distinct clouds and the bottom buildings' contours at 3 s; Opus 5.5 subagents for the box track and the compaction | layered session, 2026-09-26 (third, last) |
| 2026-09-26 | Fourth session, Track A: round 2 on mismatch_6 rendered at 3 s (three clips, one score, the three afterimages addressed at their source; `TRANSITIONS.md §12.7`); no tool change; owner grades next | round-2 session, 2026-09-26 (fourth) |
| 2026-09-26 | Fourth session, Track C: `DECISIONS.md` compacted (era 2026-09-13 → 2026-09-23, 37 lines, moved byte-verbatim to `DECISIONS_ARCHIVE.md`, md5 `70a09c0e…`; 118 KB → 71 KB) | round-2 session, 2026-09-26 (fourth) |
| 2026-09-26 | Fourth session, Track D: mismatch_4 round 2 rendered at 3 s (sun move, sliding skyline bands and waterline, no cloud layer, no patches); no tool change; owner grades next | round-2 session, 2026-09-26 (fourth) |
| 2026-09-26 | Fourth session, Track B: the keyframe recipe ran twice on the box (inhibitor patched; keyframes byte-identical, sha256 `c8d6f50f…`; 1,804 / 1,941 s); the keyframe reproduces image 2; box clean | round-2 session, 2026-09-26 (fourth) |
| 2026-09-26 | Owner picks on the round-2 page ingested: the first "one picture" ticks (mismatch_6, four clips); mismatch_4 gains "transforms"; round-3 targets named (cloud dissolve like a real cloud, soft edges on moving layers, non-linear motion); the defect list confirmed | round-2 session, 2026-09-26 (fourth, late) |
| 2026-09-27 | Keyframe prompting researched (BFL guides, Qwen rewriter rules, both pipelines' "Picture N" labels, sd.cpp reference sizing) and made dynamic (`keyframe_prompt.py` from a score at a clip time); runs kf_02–kf_05 planned | round-2 session, 2026-09-27 |
| 2026-09-27 | Fifth session, Track A: round 3 rendered on mismatch_6 (three clips: the cloud erosion from the edge inward, motion blur + relit regions + smootherstep, both) and mismatch_4 (motion only; the streak-cloud layer rejected on the frames with numbers); the probe measures the three faults on the composite; no tool change; owner grades next | round-3 session, 2026-09-27 (fifth) |
| 2026-09-27 | Fifth session, Track B: kf_02–kf_05 ran on the box (single reference leaves both photos, the sun at B's place; two references reproduce Picture 2; reference size does not set the step time, the second reference does); box clean; owner grades next | round-3 session, 2026-09-27 (fifth) |
| 2026-09-27 | Owner picks on round 3 ingested (nothing picked; sliding layers rejected as "decorations in 2d scene"; the skyline must transform; the sun's move praised) and the goal restated (universal, tunable, no overfitting on the fixture pairs; photos and videos) | round-4 session, 2026-09-27 evening |
| 2026-09-27 | Round 4 rendered: `morph_to` (layer-to-layer transformation by optimal transport), backdrop flow from the matched layers, clouds darkening and advected, an automatic score on three untuned pairs; the mask routes compared on 18 photos (rules vs Mask2Former Swin-Tiny; weights CC BY-NC 4.0); no tool change | round-4 session, 2026-09-27 evening |
| 2026-09-27 | Evening, Track B2: kf_06–kf_13 on the box (the composite as the model's base keeps the layout; FLUX.2 klein 4B measured: 38.6 s per keyframe, deterministic); the decision log compacted (round 2, md5 `962aa787…`) | round-4 session, 2026-09-27 evening |
| 2026-09-27 | Owner picks on round 4 ingested (`layered_r4` closer on both tuned pairs, `auto_r4` on mismatch_1; first "one picture" ticks on mismatch_5 and mismatch_3) and five answers recorded: round 5 first; the layer source uses every route; FLUX.2 [dev] as a local quant wanted, [pro] declined | round-4 session, 2026-09-27 late evening |
| 2026-09-27 | Owner rulings of the night recorded: licensing never a constraint; 8-bit files, no 4-bit quants; FLUX.2 [dev] out for now, klein 9B tried; video input specified (OUT / IN moments chosen per clip, the neighbouring frames read for the motion, a hybrid video-and-photo mode): a design pass after round 5 | round-4 session, 2026-09-27 night |
| 2026-09-27 | Night, Track B3: FLUX.2 klein 9B at 8-bit measured on the box (68 s per keyframe, deterministic, closer to the composite than 4B; 18 GiB of memory); the recipe computes its memory floor from the files | round-4 session, 2026-09-27 night |
| 2026-09-28 | Round 5 rendered: three faults of round 4 measured and removed (`settle`, `unmix`, the exact warp), the clouds transform into parts of the night sky, the automatic score matches labelled elements (`--auto2`) on seven pairs; twelve clips byte-identical on three runs | round-5 session, 2026-09-28 |
| 2026-09-28 | Track E2: the layer source measured and written (`layer_source.py`: OneFormer Swin-L ADE20K + CLIPSeg, elements with label, group and depth; ten routes compared on 18 photos); Track B: the keyframe-cleaned clip built from kf_17–kf_22 with three measured faults; the decision log compacted (round 3, md5 `332c6824…`) | round-5 session, 2026-09-28 |
| 2026-09-28 | Owner picks on round 5 ingested (hand-written scores closer on both tuned pairs; the automatic score closer on three pairs and a regression on two, the duplicate measured); the keyframe-cleaned clips rejected as rendered; the layer source uses every route; SAM 3 authorized; round 6 next | round-5 session, 2026-09-28 afternoon |
| 2026-09-28 | Round 6 rendered: the automatic score draws every pixel in one layer (`--auto3`: surfaces as one layer steered by the matched elements, objects over a fill, a bend cap of 0.75, local balance for clouds, the sky shows a fill last, mattes on the photo's edge); `mix: "shape"` on the two hand-written picks; nine clips byte-identical on two runs; three new measures (`fields`, `rim`, `holes`) | round-6 session, 2026-09-28 evening |
| 2026-09-28 | Track E3: the merged layer source (`layer_merge.py`, Grounding DINO + SAM 2.1 instances; SAM 3 fetched and run on the CPU as a third route, default off); Track B2: generated keyframes used inside the layered probe (six clips, detail falls 20–66 %, none a candidate); the decision log compacted (round 4, md5 `e822c56b…`) and its two oldest digests folded (106 KB → 49 KB) | round-6 session, 2026-09-28 evening |
| 2026-09-29 | Owner picks on round 6 ingested (`auto_r6` closer on mismatch_6, 5 and 3; none on four pairs; the duplicate gone, the skyline pairs read as a reveal; objects crudely cut out) and three rulings recorded: generated content allowed as a helper, the layer source is the merged source with SAM 3, the five automatic pairs stay automatic; round 7 next | round-6 session, 2026-09-29 |
| 2026-09-29 | Round 7 rendered: a measure of what explains a frame's change (`change`: motion, reveal, mix) and one of an object's outline (`edge`); the automatic score of round 7 (`--auto4`: elements with SAM 3, a ground that follows shared keypoints or scales as one piece where round 6's field does not register the outlines, one cloud layer, generated backgrounds, smoother object mattes); seven clips byte-identical on two runs; the layer source with SAM 3 reproduced on 24 of 24 photos; the decision log compacted (round 6, md5 `c32f74e8…`, one digest folded, 79 KB → 57 KB) | round-7 session, 2026-09-29 |
