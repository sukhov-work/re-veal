---
reader: the main thread that designs the recipe registry, cold on the pair history
shape: report
date: 2026-12-27
---
# R2: pairs (matches, semi-matches, mismatches), the knowledge base for the recipe registry

## Findings: pairs, summary

He accepted two transitions: `mismatch_3` (window pane) and `mismatch_4` (sun onto sun). He also accepted the aligned stills and wipes of `wall_1` and `wall_2`, made by `wall_pairs.py`. No morph or in-place repaint of a matched pair was ever accepted; those hold picks only.

What this asks of the design:

1. Read the pair's class at 1920 px. The studio's 480 px relation stage misreads 3 of 21 fixture pairs (probe, section C).
2. Give each plan field a one-frame preview. One frame at 480 px takes 0.33 to 1.81 s and equals the full clip's frame exactly (six frames on four plans, section D).
3. Take his brush marks as elements. The renderer accepts hand-drawn masks with no model weights (probe, section G).
4. Fill the empty half of `registry/rulings.py`: it has 7 rows, none on a pair or director knob. Section B holds 8 rows that fit it now and 9 that need a condition field first.
5. Ignore every picks file under `workbench/` and `studio/`: they hold test grades, not his.

Open: round 13 of the director (2026-10-21) has no grade on record, so its values are marked UNGRADED.

**Status words.** ACCEPTED: he ticked "acceptable as-is" or said so. PICK: his closest clip, not acceptable. LIKED: a praised effect or still. UNGRADED: measured, or read by a skeptic subagent only. REJECTED: his words against it.

**Terms.** A, B: start and finish photo. Class A, B: `transitions.py`'s routing (shared geometry found, or not). Beat: one transform's time window in a director plan. Container: the region of B that holds A at the start. Guard: the renderer rule that hides a beat's target in B until the beat delivers it. Matte: a soft-edged mask. Chain: `keyframe_chain`, A to generated pictures to B.

**Sources.** `DS` = `.claude/claude-docs/benchmarks/2026-10-17-director.md`. `FB` = `benchmarks/2026-10-09-fabra-boxes.md` there. `T§` = `TRANSITIONS.md`. `RET` = `research/2026-10-20/retrospective.md`. `TOOL` = `research/director-tooling.md`. `SCH` = `scripts/research/plans/SCHEMA.md`. `DR` = `scripts/research/director_render.py`. `P:<date>` = his picks file of that date under `benchmarks/runs/`. `BL` = `tracked-backlog.md`. Dates are 2026.

## A. Pairs table

"Inliers" is the SIFT count of `transitions.py` at 1920 px; "certainty" is its mean forward-backward agreement (both re-measured today, section C).

| Pair | Situation and measured relation | Tried, in order | His pick or acceptance | Rejected, and why |
|---|---|---|---|---|
| match_1, a person re-posed | Match. A, 492, certainty 0.48, 64 px median move | dissolve, morph 1/3 s, flow-dissolve, snap-morph; RoMa field; depth camera; morph 2 s | PICK flow-dissolve 1 s (09-13); PICK morph 2 s: "only morph_2s makes sense" (P:09-23) | Dissolve "very junky"; "morph_3s too slow, in this case as movement is subtle"; camera moves "unnecessary pans" |
| match_2, a person moved far | Match. A, 899, 0.81, 141 px | The same | PICK morph 2 s, "still with weird lateral move of image" | "image shifts first ,then morphs" (09-13) |
| match_3, a person by a lake | Match. A, 986, 0.41, 38 px | The same, then the in-mask effects | PICK RoMa field: "as if person grows, although still quite messy" (09-14, 09-15) | Morph: "it just disintegrates"; hold variants "just fade out - fade in of a person" |
| match_4, a graffiti box to a mural | Match, repaint. A, 295, 0.65, 15 px; Reveal 481 / 0.79 px / 94 | Presets; RoMa; hold, luma, edge-grow, melt | PICK morph 3 s (09-13); PICK `dis` morph: "mix dis + maybe a bit luma looks promising" (09-15) | RoMa hold "a bit boring … fades out and new one fades in"; "melt is too wobly" |
| match_5, grey boxes to painted | Match, repaint. A, 89, 0.32, 85 px | The same | PICK morph 3 s, "probably the best morph across this run"; PICK `hold-dis` (09-15) | "i wish the boxes … didn't shift at all" |
| fabra_17 and six steps between | Match, repaint in place. A, 875, 0.61, 31 px; the six steps 658 to 1970 | 15 clips; luma+melt mix 2 s; merged; re-timed; pinned chain; `draw` | LIKED `tr14_luma_3s`, `tr14_melt-soft_3s`, `edge-grow`; the job closed "not fully satisfied … none of those was fully ideal" (10-17, FB) | Joined clips "hard jumps and visible cuts and stops"; crop into the boxes; automatic layered clip "just wipe" |
| wall_1, wall_2 | Match with no shared appearance. B, 5 and 10; surface fit 423 and 169 groove inliers | Strict and loose Reveal (wrong plane), groove fit, BEFORE's frame, AFTER's frame | ACCEPTED 11-18: "all 3 variants look amazing , exactly what was needed" (aligned stills and wipes) | The first set cropped AFTER's text and credit |
| Loop pair (a man at a laptop, `benchmarks/runs/2026-10-20/loop/in`) | Near-duplicate that reads as B: 12 inliers | Plain morph, forced class A, 7 to 29 hand anchors | LIKED "i really like glide 2 version" (10-21); glide 5 UNGRADED | Class B gave a pan with two ducks; `--class A` tore the background (BL T53) |
| mismatch_7, one skyline, two conditions | **Semi-match**. A, 70, certainty 0.053, 250 px; Reveal strict passes at 78 | Morph; RoMa; hold; depth camera; layered rounds 5 to 7 | PICK morph 2 s, all three boxes; PICK `auto_r7`: "marginally better than morph" (P:09-29) | RoMa "cheap 3d cloth effect"; rounds 5 and 6 doubled buildings, then "reveal with solid margin" |
| mismatch_1, two skies over one city | Mismatch. B, 10 | Presets; anchors; layered 4 to 7; director 12 (a tilt), 13 (a zoom out) | None. PICK `auto_r4` once, "quite distorted" (09-27) | "hiden wipe"; "this whole transition should have been a rapid zoom out" (10-20) |
| mismatch_2, a man to a group in a café | Mismatch. B, 5 | Presets; anchors; layered 5 to 7; director 8 to 13 | None since `auto_r5`. "still a bit stepped animation , but overall improvement from r11" (10-20) | "cut out yellow man , move him onto man B"; tear showing B early |
| mismatch_3, a bar crowd to a lounge | Mismatch. B, 6 | Presets; anchors; layered 1 to 7; nested camera; director 8 to 12 | **ACCEPTED** director 11 and 12: "looks cool, i would tentatively accept this result" (10-20) | "2d mixup/melt"; "too many random layered details juggling" |
| mismatch_4, sunset to sunset | Mismatch, shared theme. B, 8 | Presets; anchors; layered 1 to 7; keyframes; director 12 planned blind | **ACCEPTED** director 12: "overall pretty precise transition" (10-20) | "skyline transforms in weird wavy pattern"; "weird oval shape" of the sun |
| mismatch_5, a sun behind a bridge to a galaxy | Mismatch, theme by art direction. B, 36 but the homography fails the sanity test | Presets; anchors; layered 4 to 7; nested camera; director 8 to 13 | PICK director 11: "overall this is best result so far"; 12 "not much diff"; 13 UNGRADED | "context is completely disregarded"; rings and halos |
| mismatch_6, a day city to a night sky | Mismatch, nothing shared. B, 0 | Presets; anchors; layered 1 to 7; keyframes; director 12 planned blind | PICK `layered_r5_flow`, three boxes in three rounds: "much more direction and stability" (09-28) | Director 12 "ugle and regression"; keyframe layers "inventing too much stuff" |

Totals: 18 graded pages, about 340 clips by 09-26 and 17 director clips to 10-20 (`RET` head). Two of the seven mismatches ended accepted.

## B. His taste as rules

"Program" means a measure exists today; "partly" means it reads a piece of the fault; "eye" means none does.

| # | Rule | His words, date | Who can check |
|---|---|---|---|
| 1 | The content of A becomes the content of B inside one picture | "transitions … that would preserve and gradually morph details" (P:09-23); "still at its core 2 separate pictures and flat 2d effect" (10-17) | Eye |
| 2 | A crossfade is a failure, in any order: luma, edge, noise | "still cross fade IS bad" (09-26); "still crossfades , just less obviously" (10-17) | Partly: double-exposure share; `dissolve_fit` does not separate his verdicts (area under the curve 0.46 to 0.48, T§11) |
| 3 | B stays hidden before its beat | "should never clip to underlaying next/last frame in advance (unless it was specific director intention" (10-20) | Program: `b_inside_first`, `guard_share_max` |
| 4 | Motion is continuous and never linear | "weird pauses and in very linear way, looks too artificial and clunky" (10-20) | Program: `motion_pauses`, `motion_jumps`; blind to one still element under a moving camera (BL T47) |
| 5 | A subject deforms; it is never slid as a cut-out | "rough cutout of man from A is just moved" (10-17); "really ugly linear 2d move of cut man" (10-18) | Eye |
| 6 | Matched things align by centre and shape | "do not align (perfectly ) neither by the centers nor by shapes" (10-20) | Partly: `end_blob` offset |
| 7 | An edge that neither photo has is a fault: rings, halos, frame borders | "hard halo and luma borders" (10-17); "concentric bands … blurred square shape" (10-18) | Program: `residual_edge_max`, `halo_ring_max` (uncalibrated) |
| 8 | The changed object keeps place and size while its surface changes | "i liked how the box itself holds position" (09-15); "I wanted boxes to be motionless" (10-17) | Program: features inside the box before and after |
| 9 | One idea per clip, at most three beats he can name | "no continuity , no story , no sense" (10-17) | Program: count of beats. Sense: eye |
| 10 | A camera carries the idea; a camera alone is decoration | "zoom out is cool" (10-17); "unnecessary pans and basiaclly cross fading" (09-25) | Partly: a camera without any transform |
| 11 | Nothing foreign appears; a generated helper is realistic and keeps half of the objects | "horrible neural slop" (09-22); "keeping 50+% of objects original", "not inventing completely new objects" (09-29) | Partly: faces and hands count |
| 12 | A dissolve is allowed when declared, and then takes its whole window | "crossfaded into forest … during single frame ( too fast, was expecting people from A to dissolve into forest)" (10-18) | Program: the mix curve inside the region |
| 13 | What stands nearer in B stays in front | "obscures part of the ceiling of B which should have been in foreground" (10-17) | Partly: `front_elements` in `info.json` |
| 14 | A sky gives way brightest points first, background last, with no rectangle | "brightest stars to appear first and then nice gradual luma cross fade" (10-17) | Partly |
| 15 | The rate fits the subject: subtle change 1 s, repaint 3 s, a receding sun fast | "morph_3s too slow" (09-13); "expect whole sun to rapidly shrink" (10-20) | Eye chooses; program verifies |
| 16 | AFTER is the frame of record for a promo pair | "all 3 variants look amazing" for that set (11-18); the ruling is in `wip-2026-11-17-wall-pairs` | Program: `after.png` equals the photo |
| 17 | A mechanism must hold on pairs it was not tuned on | "do not overfit!" (09-27, three times); "never overfit on specific pictures or flows" (10-20) | Program: a render on a held-out pair |

### Candidates for `registry/rulings.py`

**Fit today** (one knob, one value):

| Knob | Ruled-out value | Since | Why | Source |
|---|---|---|---|---|
| `render.preset` | `dissolve` | 09-14 | "dissolve_1s is very junky, just cross dissove" | `P:09-13` |
| `render.anchor_falloff` | 0 | 09-26 | "one picture rotates ( with hard ugly visible frame edges" | `2026-09-26/anchors/theme_anchors_picks.json` |
| `transforms[*].by` | `move_to` | 10-17 | "aimless layers shuffle" | `DS`, round 8 picks |
| `motion.kind` | `legacy`, or absent | 10-20 | "weird pauses and in very linear way" | `DS`, round 11 picks |
| `reveal.guard` | false | 10-20 | "you reveal man in B" | `DS`, round 11 picks |
| `front_per_element` | false | 10-18 | "frame B during movement still overlapped several foreground people" | `DS`, round 10 picks |
| `sky.shape` | `frame` | 10-18 | "preserving blurred square shape" | `DS`, round 10 picks |
| `sky.ring` | `window` | 10-21 | Measured: a dark ring 60 levels deep | `BL` T59, `SCH` round 13 |

**Need a condition field** (`Ruling` compares one knob with one value and cannot say "when"):

| Knob and value | Condition | Since | Why | Source |
|---|---|---|---|---|
| `render.preset`, any, as a final | Class B | 09-14 | "just cross-dissolve/ fade with primitive movement animation" | `P:09-13` |
| `render.camera` `ramp`, `model` | A matched pair | 09-25 | "just creates a harsh cross cut and misalignment" | `P:09-23` |
| `render.seconds` 3 or more | Small move, no repaint | 09-14 | "morph_3s too slow, in this case as movement is subtle" | `P:09-13` |
| `render.anchors`, few | Unrelated scenes | 09-26 | "ugly image plane 3d flip effect" | theme anchor picks |
| More than 3 beats | Colour and hold not counted | 10-17 | "transformations for the sake of transformations" | `DS`, round 8 picks |
| `by: morph_to` | Person onto person, or a crowd | 10-17 | "hard crossfaded onto man from B" | `DS`, round 9 picks |
| `end_effect`, any | It is the pane's only change | 10-17 | "at last moment frame A cheaply dissolves into background of frame B" | `DS`, round 8 picks |
| `<name>.hole_reveal` true | A subject moves there later | 10-20 | "because of tear in frame A" | `DS`, round 11 picks, his frame |
| `container` on a sofa or a phone | The object has no meaning for A | 10-17 | "the phone is backwards to us so it makes zero sense" | `DS`, round 8 picks |

## C. The decision procedure the sessions followed

**Measured today** (`e_recipes_pairs/relation_probe.py`, `certainty_probe.py`; the 1920 px numbers equal the recorded ones):

- At 480 px, `mismatch_7` (10 inliers), `fabra_23` (17) and `fabra_34` (20) read class B. At 1920 px they hold 70, 658 and 1186 and read A. The match step costs 0.05 to 0.49 s at 1920 px, so the small read saves nothing that matters.
- Certainty at 1920 px: 0.053 on the one semi-match, 0.322 to 0.806 on twelve matches. Class B always reports a fixed 0.5, so the number means something in class A only.
- `mismatch_5` holds 36 inliers and is still B: the sanity test fails. The inlier count alone is no signal.

| Step | Signal and branch | Kind |
|---|---|---|
| 1. Relation | A homography that passes the sanity test (warped area 0.15 to 6 times the canvas) with 30 or more inliers is class A, else B (`transitions.py:834`, `TCFG`) | Rule |
| 2. Reveal's verdict | Strict pass: a real match. Refusal: unrelated, or a repainted surface | Rule |
| 3. Wrong plane | A pass whose inliers miss the subject (`wall_1`, `wall_2`): draw them, ask for the outline, fit the surface | Eye, then rule (0.85 of held-out windows, DECISIONS 12-26 sixth) |
| 4. Semi-match | Class A with low certainty. A cut between 0.053 and 0.322 rests on one semi-match: PROVISIONAL | Rule proposes, AI judges |
| 5. Near-duplicate read as B | The photos plainly show one scene: place hand anchors | AI judges, he confirms |
| 6. Repaint or motion | Class A with one compact changed region that holds its place: repaint. Shares: 13.3 % (`fabra_17`), 27.6 % (`match_4`), 49 % (`match_5`) (T§10.3, FB) | Rule finds the mask; AI names the case |
| 7. Reading | Two sentences on what each photo shows, and which things are the same kind | AI |
| 8. Concept for class B | A luminary in both: disc container. A frame, window or empty region in B that can hold A: quad or rect. A subject in both: no container, chain. None of these: no accepted route | AI (the planner prompts under `scripts/research/plans/PLANNER_PROMPT_*`) |
| 9. Thresholds per photo | The planner measures the disc, its luma cut, the horizon rows; the blind plan of `mismatch_4` raised `min_L` 120 to 220 for that reason | AI with a small script |
| 10. Helper pictures | Needed when a subject turns into another, or a pane's content changes kind | AI writes the prompt; the second machine renders; AI screens faces and hands |
| 11. Draft, read the measures, change one thing | First and last step under 1 level; `b_inside_first` after the first beat; pauses and jumps; edges in neither photo | Rule |
| 12. Skeptic at full size | Faults by frame, before he looks. "The only measure that predicted his verdict" (`TOOL` §6) | AI |
| 13. Grade | Best, acceptable, three boxes | His eye |

**Work done by hand, or outside this laptop:**

| Work | Tool | Cost | State today |
|---|---|---|---|
| Element layers | SAM 3 in a scratch environment | 70 s per photo | Weights gone (BL T166) |
| Soft mattes | `matte_source.py` | 0.5 to 16 s per element | Weights on disk; not run today |
| Generated stills | FLUX.3 distilled, the second machine | 180 to 392 s each | On his press |
| Generated backgrounds | FLUX.2 klein, the second machine | 34 to 136 s | Never graded alone |
| Operator settings on director clips | 51 settings over 15 clips (`RET` section 5) | A session's time | What a recipe should hold |
| Loop-pair anchors | Points read off enlarged crops | A session's time | His marks can replace it |

## D. The knob catalogue

### D.0 Previews

| Preview | Wall time | Source |
|---|---|---|
| One frame of a director plan at 480 px, scene build included | 0.33 s (`mismatch_2`), 1.37 s (`mismatch_4`), 1.81 s (`mismatch_3`) | `one_frame_probe.json`, today |
| All 90 frames of the same plans at 480 px, no encoding or measuring | 3.19, 6.27, 9.34 s | The same |
| A 480 px director draft from the studio, measures included | 10.3 to 18.8 s, median 13.3; one at 26.6 s | `info.json` of 59 drafts of `mismatch_3`, 10-21 to 12-27 |
| A full director clip at 1920 px | 6 to 67 s | `DS` |
| `transitions.py` morph, 3 s at 480 px | 0.12 s to match, 1.39 s for 90 frames | `one_frame_probe.json` |
| `transitions.py` morph at 1920 px | 1 s: 1.5 to 13.4 s. 3 s: 13 to 37 s | `b_pair_research.md` |

**A single frame is possible, and no flag offers it.** I rendered frames 1, 20, 45, 70, 86 and 88 without the others, on four plans. Each equals the full clip's frame (largest difference 0 levels, `six_frames_probe.json`). One plan was the round-10 café, which uses the `vacated_first` path. Both loops compute a frame from its time only (`DR:1821`, `transitions.py` `iter_frames`). A `--frames 45` flag, default-off, is a small change; `transitions.py` itself needs his word.

### D.1 `transitions.py pair`

| Knob | On screen | Range (default) | Picked or liked | A wrong value looks like |
|---|---|---|---|---|
| `--preset` morph | Shapes travel while pictures mix | Default | PICK on match_2, 4, 5, mismatch_7 | A person "disintegrates" when the match fails |
| flow-dissolve | A morph whose mix starts 0.1 later | | PICK match_1, 1 s, rendered at warp 1.0, not the preset's 0.6 (BL T108) | Fixing T108 silently changes the clip he picked |
| snap-morph | Shapes wait, then go | | "pretty close" to morph (09-13) | An abrupt start |
| luma | B arrives in A's brightness order | | LIKED on fabra ("can you do same but with `luma_3s` effect", 10-09) | A crossfade on unrelated photos |
| dissolve | A plain mix | | REJECTED | |
| iris, wipe | A circle opens; an edge passes | | Ungraded as presets; the wipe is ACCEPTED on aligned walls through Reveal | "iris wipe" as a complaint |
| `--seconds` | Length | 0.1 to 10 (1.0) | 1 s subtle, 2 s `mismatch_7`, 3 s repaints and mismatches | "too slow", "too direct and rushed" |
| `--color` | How far both palettes meet midway | 0 to 1 (0.7) | 0.7; 0.5 on a loop leg | Colours jump, or turn grey |
| `--warp` | How far shapes travel | 0 to 1 (1.0) | 1.0; 0.85 on a loop leg | 0 is a dissolve |
| `--anchors` | You say which point becomes which | 0, or 3 and more pairs | 7 to 29 points on one scene | The picture turns like a card |
| `--anchor-falloff` | How far from the border the pull fades | 0 to 0.5 (0.45) | 0.45; 0.25 on the loop pair | 0 shows the frame edge; 0.2 tears |
| `--class` | Forces the route | A, B, empty | Empty | Forced A tears a background |
| `--canvas` | Whose shape the frame takes | finish, common (finish) | finish (his ruling 09-14) | |
| `--fps`, `--max-long` | Smoothness; size | 1 and up (30); 0 is native (0) | 30; 1920 | A 480 px class can differ from the 1920 px one |
| `--camera`, `--zoom` | Near things move more; how far the zoom goes | 3 kinds; 0.02 to 0.5 (0.10) | "really liked the effect on all individual images especially z25" (09-23), as an effect only | "unnecessary pans" |

No flag exists for `warp_curve`, `mix_curve`, `mix_delay` and `portal_feather` (`TransitionSpec`, `transitions.py:181`): only a preset sets them.

### D.2 The in-place repaint (`tr14_variants.py`, `chain_luma.py`)

| Knob | On screen | Values | Status |
|---|---|---|---|
| variant `luma` | New paint fills in by the old paint's brightness, inside the changed region | Front width 0.15 | LIKED |
| `edge-grow` | New paint grows out of its own lines | | LIKED (10-17) |
| `melt-soft`, `luma-melt-soft` | Paint swirls and resettles; both together | Swirl 1.2 % of the long edge | LIKED; the mix was his order |
| `melt` | The same swirl up to the object's edge | | REJECTED "too wobly" |
| `draw` with `--front`, `--overlap` | A slow per-pixel drawing through several photos | 0.35, 0.35 | UNGRADED |
| `--local-pin sift` | Pins each box on its own details | Under 0.25 px on most stills | Ordered by him 10-09 |
| `--match-light` | Evens the exposure between stills | auto | UNGRADED |
| `--ease`, `--hold`, `--crop none` | Pace, last-photo hold, no crop | Hold 3 s | His orders |

`tr14_variants.py` has no named flags: it reads `sys.argv` positions and the variables `TR14_VARIANTS` and `TR14_FEATHER`, and it needs RoMa field files or a stub (FB). It must get real arguments before the studio runs it. `chain_luma.py` takes any photo paths.

### D.3 The director plan

`registry/director.py` `SET_KEYS` already lists 104 working keys with type, default and condition. This table adds what it lacks. "Acc." is a value inside an accepted clip.

| Key | On screen | Values that worked | A wrong value looks like |
|---|---|---|---|
| `container.kind`, `spec` | Where A sits inside B when the camera pulls back | Acc. disc (962, 459) r 33; Acc. quad with every edge behind something of B | A card in space; a face fitted into a sofa |
| `end_scale` (disc only) | How small A ends | Acc. 0.85 sun to sun; 0.4 sun to galaxy | Horizon misses B's |
| `cont_feather` | Softness of the pane's edge, px | Acc. 14; 24 and 40 tried | A hard card edge |
| `rim: glass`, `reflect` | B's reflections over A | Acc. 0.18 | 0.35 was in the clip he called "light layer and depth manipulation"; that this value caused it is my inference |
| `front_ids` | Things of B forced in front | Acc. `[1]`, the ceiling | A covers the ceiling |
| `front_margin` | How much nearer a thing must be to come in front | Acc. 0.3 | 0.05 lifts the walls; a smeared fill shows |
| `parallax_push` | How far outside the frame B's front starts | Acc. 1.5 (default 2.5) | People arrive late, over a fill |
| `parallax_gain`, `parallax_gain_A` | Depth in B, depth in A | Acc. 0.4 and 0.8 (pane); 0.3 and 0.3 (sun) | Sky stretched above thin posts |
| `parallax_sources`, `parallax_A_elements` | Which photo or things carry depth | `["A"]` on a galaxy; the bridge only | Vertical bands in the sky |
| `motion.kind`, `edge`, `overlap` | No stop between beats | Acc. continuous, 0.35, 0.1 | "weird pauses" |
| `reveal.guard`, `ramp`, `band` | B waits for its beat | Acc. true, 0.08, 0.01 | Off: B leaks. On a target wider than the moving thing: a pale silhouette (BL T55) |
| `<beat>.window` | When a beat runs | Acc. colour [0, 0.6]; morph [0.1, 0.8]; sun [0.25, 1]; pane [0.3, 0.92] | Under 0.25 s reads as a cut |
| `colour`, `strength` | A's palette leans to B's first | Acc., 0.85, always the first beat | A jagged pale patch under a hard mask |
| `morph_to`, `map`, `ot_weight`, `mix` | One shape becomes another | Acc. a dark band onto a dark band, `box`, `mix: edge` | Wavy girders; blobs on people |
| `recede`: `end_shape`, `blob_frac`, `blob_L` | The sun lands on B's light | Acc. `b_blob`, 0.9, 220 | A red ring when the glow joins the disc |
| `recede`: `profile`, `rate`, `limb_flatten`, `mix_window` | How fast it shrinks, how its rim melts | geometric, fast_in, 0.4, [0.65, 0.98] (PICK) | Two suns; a dark rim |
| `line_to`: `stretch`, `end_taper` | A wire becomes a streak | 2.6, 0 (PICK) | Two lines side by side |
| `exit`: `direction`, `fade` | A thing leaves | left, 0.3 | Leaves a hole with B in it |
| `keyframe_chain`: `keyframes`, `times`, `depth`, `damp`, `arc_floor` | A passes through generated stills | Acc. one still at 0.4, linear; `front`, 0.5 on the café | Steps, double faces |
| `sky.key_window`, `key_band` | When and how softly the sky gives way | Acc. [0.2, 0.9], 0.35 | Narrow band: an iris |
| `sky.stars`, `star_window` | B's stars first | true, [0.08, 0.7] (PICK) | Stars and sky together |
| `sky.shape`, `radial_width`, `out_border` | How A's sky leaves the sun | Acc. radial, 0.35; UNGRADED `radial_out`, 0.6, false | An orange halo; a square |
| `end_kind`, `end_window`, `end_band` | The last of A clears | Acc. `b_luma_reveal`, [0.92, 1] and [0.86, 1], 0.4 | Early or alone: a crossfade |

**Keys that change nothing through `--set`:** `ease`, `edge`, `rate`, `depth`, `hide_target` per beat, `hole_reveal_from`, `hole_reveal_over`, `sky.key_end` (`SET_KEYS` table D). They must be written into the plan. No field sets the camera's own rate, which his "rapid zoom out" needs (BL T58).

## E. Fault to fix table

"Seen by" names the number or the look. "From → to" is the change made. Status is what came of it. Rounds: D8 to D13 are the director's, L1 to L7 the layered probe's, T the transitions sweeps.

| # | Fault (his words in quotes) | Clip | Seen by | From → to | Status |
|---|---|---|---|---|---|
| 1 | "you can see next frame square borders" | T, class B, 09-13 | A windowed edge step at 12 px | Whole-frame move → pan and zoom that always covers the frame | Fixed; still "naive" crossfade |
| 2 | "hard ugly visible frame edges" | Anchors, 09-26 | Eye | `anchor_falloff` 0 → 0.45 | Default since |
| 3 | "image plane 3d flip" | Anchors, mismatch_2, 5 | Eye | Few whole-frame anchors → a container, or anchors inside one thing | Technique switched |
| 4 | "morph_3s too slow" | match_1, 2 | Median move 64 px, no repaint | 3 s → 1 to 2 s | PICK |
| 5 | "i wish the boxes … didn't shift at all" | match_5 | Box points before and after | `dis` field → `hold-dis` field | PICK |
| 6 | "fades out and new one fades in" | match_4, 5 | Eye | Held field alone → held field plus luma or edge-grow order | LIKED |
| 7 | "melt is too wobly" | match_4, 5 | Box edge straightness 5.31 against 2.54 px | `melt` → `melt-soft` (no swirl within 24 px of the edge) | LIKED |
| 8 | Boxes pinned "so they don;t float" | fabra | Box features 8 to 14 px off | Pin on the wall ring → pin on the box's own features | Within 0.25 px, UNGRADED |
| 9 | "hard jumps and visible cuts and stops" | fabra | Step peak 12.93 | Joined clips → one overlapping `draw` | 1.74, UNGRADED |
| 10 | "you cropped parts of boxes" | fabra | Eye | Crop to the shared rectangle → `--crop none` | Fixed |
| 11 | A pop inside a still hold | fabra | A 1.45-level step | Periodic keyframes → one per clip | Fixed |
| 12 | Near-duplicate shows two ducks | Loop pair | Class B, 12 inliers | Automatic field → 7, then 29 hand anchors | LIKED |
| 13 | Gaze dissolves inside the eye | Loop pair | Eye | Socket anchors → iris centres plus eye corners | LIKED |
| 14 | "very juny patchy dirty" | L1 | Eye | Noise-ordered patches → dropped | REJECTED for good |
| 15 | "decorations in 2d scene", things slide in and out | L2, L3 | Eye | Slide → `morph_to` its counterpart | PICK in L4 |
| 16 | "very linear manner" | L2 | Peak speed 1.6 times the mean | Cosine ease → smootherstep | Not enough; see row 28 |
| 17 | "morphs into some duplicate final picture" | L5, mismatch_1, 7 | Pixels held by two layers, up to 96 % | Every pixel in one layer | Fixed in L6 |
| 18 | "clouds skewed alot" | L5 | Cloud travel 366 px, bend 2.98 | Bend capped at 0.75 | 32 px |
| 19 | "reveal with solid margin" | L6, mismatch_1, 7 | Reveal share 34 and 48 % | Transport field → one map for the whole ground | 21 and 13 %, still "hiden wipe" |
| 20 | "crudely cut out … rough edges" | L6 | Eye | Hard masks → soft mattes (`matte_source.py`) | "rough" not repeated since D10 |
| 21 | "some boundary where it crossfades to final B shot" | L4 | Held frames against B | `settle`: the frames beside the ends equal the photos | Fixed |
| 22 | "a bit off center" | Nested probe | Sun fit 130 px off | Brightest blob → `circle_fit` on the limb | Fixed |
| 23 | "still too large at the end" | Nested probe | End radius | 87 px → `end_radius` 25 | Fixed in D8 |
| 24 | B's people at once on frame 1 | Nested probe | First step 20 to 33 levels | A fills a clear pane; B's front becomes a layer | 0.2 to 0.8 |
| 25 | "missing Z depth/ parallax" | Nested probe | Eye | Off → `parallax: depth` | "really cool" (D8) |
| 26 | "frame A cheaply dissolves into background" | D8, mismatch_3 | Eye | End reveal → a chain through one generated pane picture | ACCEPTED in D11 |
| 27 | "( iris wipe )", galaxy "too quickly" | D8, mismatch_5 | Eye | Narrow sky key → stars [0.08, 0.7], key band 0.35 | Not named again; then row 34 |
| 28 | "weird pauses and in very linear way" | D11 | 28 pauses, 11 jumps on the café | Ease per layer → `motion: continuous`, overlap 0.1 | 17 and 0; "overall improvement" |
| 29 | "reveal man in B (because of tear" | D11, mismatch_2 | `b_inside_first`; his frame | `hole_reveal=true` → guard on | Fixed in D12 |
| 30 | Pale silhouette where the guard waits | D12, mismatch_2 | Skeptic, frames 31 to 41 | Exit held until the guard lets go, 0.40 → 0.49 | Open (BL T55) |
| 31 | "crossfaded into forest … during single frame" | D10, mismatch_3 | The dissolve took 0.24 s | Double ease → linear; window end 0.85 → 0.92; still at 0.55 → 0.4 | 1.1 s, ACCEPTED |
| 32 | "overlapped several foreground people" | D10, mismatch_3 | Eye | One shared front → `front_per_element`; `parallax_push` 2.5 → 1.5 | ACCEPTED |
| 33 | "obscures part of the ceiling" | D9, mismatch_3 | `front_elements` | `front_ids` [] → [1] | Fixed |
| 34 | "blurred square shape" of sky | D10, mismatch_5 | Eye | `sky.shape` frame → radial | Fixed, then row 35 |
| 35 | "too distinct orange halo" | D12, mismatch_4 | Ring depth 10.7 at frame 30 | `radial` → `radial_out`, `out_border=false` | 0.0, UNGRADED |
| 36 | "a bit of limb around sun" | D12, mismatch_5 | Sun still 0.61 of its radius at t 0.34 | `sun_recedes.window` [0.15, 1] → [0.15, 0.6]; the sky shape did not help | UNGRADED |
| 37 | "concentric bands" on the sun | D10 | Four radii at once | `soften` → 0, `limb_flatten` 0.55, plate from 1.6 radii | Better in D11 |
| 38 | "neither by the centers nor by shapes" | D11, mismatch_5 | `end_blob` | Fixed radius → `end_shape=b_blob` | "shrinks better" |
| 39 | Orange ring from the glow | D12 draft, mismatch_4 | The session's eye on a draft | `blob_L` 110 → 220 | ACCEPTED |
| 40 | Vertical bands in the sky | D9, mismatch_5 | His frame | Depth on all of A → bridge elements only | Fixed |
| 41 | A smeared column beside the pane | D8, mismatch_3 | Skeptic, 0.8 s | `front_margin` 0.05 → 0.3 | Fixed |
| 42 | A layer's box vanishes: a local cut | D8, mismatch_3 | Step 30 at frame 41 | Box as the layer → element 3 only | Fixed |
| 43 | "too many random layered details juggling" | D8, mismatch_3 c1-full | Count of beats | `crowd…skip`, `flag…skip` = true | The cut version was his best |
| 44 | Dark band along the streak's path | D12, mismatch_5 | 30 levels against 61 to 68 | `wire_to_streak.reveal_ahead` false → true | Fixed |
| 45 | A translation-only camera cuts | D12, mismatch_1 | First step 46 | Zoom camera → corner camera (automatic) | Fixed |
| 46 | "should have been a rapid zoom out" | D12, mismatch_1 | Eye | Rect at scale 1 → rect at 0.5 on B's roofline | UNGRADED; skeptic: not rapid |
| 47 | "move him onto man B": a rigid glide | D10 to D12 | Template match 0.98 to 1.00 | Eased lead by the face | Open (BL T45) |
| 48 | Two faces at once | D10, D11 | Flow agreement 0.10 to 0.29 | Box guide → face landmarks; damp 0.5; RIFE frames | Open; RIFE failed at 13.6 % against 1 % |
| 49 | "ugle and regression", patchy sky | D12, mismatch_6 | Peak step 26.9, 9 jumps | None found | Outside the plan grammar (BL T54) |
| 50 | "horrible neural slop" | Per-frame generation, 09-22 | Eye | Dropped | REJECTED for good |
| 51 | Clip cut instead of a transition | LTX video, 09-23 | A 38-level step | Dropped | REJECTED for good |
| 52 | A passed fit on the wrong plane | wall_1, wall_2 | Inliers drawn: all on the fence or the cap course | Photo features → groove maps inside his outline | 423 and 169 inliers; ACCEPTED |
| 53 | AFTER's text and credit cut | walls, first set | Eye on what the crop removes | BEFORE's frame → AFTER's full frame | ACCEPTED |
| 54 | Joints jump at the seam | wall_1, wall_2 | Median seam step 0.65 and 1.07 px | Homography alone → `--field 200` | 0.44 px on both; ACCEPTED |
| 55 | Invented ground looks fake | walls | Skeptic at 1080×1350 | Mirrored texture, one-band noise → noise in three bands | ACCEPTED |

**What the table says for an automatic proposer.** Rows with a number beside them (1, 7, 8, 9, 17, 22 to 24, 28, 29, 31, 35, 36, 38, 40 to 42, 44, 45) can propose their change without an eye. Rows 19, 30 and 47 to 49 have no known fix, so the proposal there is a different technique or a plain "no known fix".

## F. Starter recipes

Triggers read at 1920 px. "Show first" lists the knobs to put on top, at most four.

| Recipe | Trigger | Technique and start values | Show first | Evidence |
|---|---|---|---|---|
| 1. Aligned wipe | A subject repainted whole, he wants before and after | `wall_pairs.py`: groove fit in his outline, AFTER's frame, field 200, completed ground, wipe | Outline, frame, crop, wipe or fade | **ACCEPTED** 11-18, two pairs, by this script. `reveal.py --mode surface --frame after` does the same fit without field and completion: his eye has not seen it. A `reshot` wipe on an ordinary match (`fabra_17`) was shown and not picked |
| 2. Flow morph | Class A, certainty 0.3 or more, a subject moved | `morph`, 1 s when the move is small, 2 s otherwise, color 0.7, warp 1.0. Semi-match (certainty near 0.05): the same at 2 s with a warning that the sky will be dirty | Seconds, warp, color | PICK on four of five matches and on `mismatch_7`. The trigger also fires on `match_3`, where he picked no morph (09-13, 09-25) and the RoMa field once |
| 3. Repaint in place | Class A, one compact changed region | Held field, `luma-melt-soft`, 3 s, pinned on the object, hold 3 s | Region, reveal order, swirl, seconds | LIKED 10-09, 10-17; "none … fully ideal" |
| 4. Hand-anchored morph | Class B by number, one scene by eye | `morph` with 7 or more points, falloff 0.25, 0.44 to 1 s | Points, falloff, warp | LIKED 10-21 |
| 5. Through the window | B holds a pane, screen or empty region big enough for A | Quad or rect; feather 14, margin 0.3, push 1.5, gains 0.4 and 0.8, reflect 0.18; chain [0.3, 0.92], one still at 0.4; end [0.92, 1]; motion and guard on | Region, when the pane changes, front things, depth | **ACCEPTED** 10-20, twice |
| 6. Light onto light | A bright disc in both, of like size | Disc; end scale = the radii's ratio; colour [0, 0.6]; dark band onto dark band [0.1, 0.8]; recede [0.25, 1] to `b_blob` 0.9; `min_L` and `blob_L` 220 measured per photo | Both discs, end scale, sky halo, sun timing | **ACCEPTED** 10-20, planned blind |
| 7. Light into a distant light | A big disc in A, a small core in B | Recipe 6 plus stars [0.08, 0.7]; geometric, fast_in; recede [0.15, 0.6] (UNGRADED; [0.15, 1] was graded) | Shrink timing, stars, halo shape | PICK, "best result so far" |
| 8. Subject becomes subject | A person or thing in both, nothing else shared | No container; the background arrives first; chain in front through generated stills; guard on; `arc_floor` 0.5 | Who becomes whom, stills, glide timing | "overall improvement", never accepted; needs stills |

**First render without a question.** Matches: recipe 2 or 3 by the changed region, in under 40 s. Mismatches: recipes 5 to 8 need a region or a pair of things named by him or by the AI. Until then show a one-frame storyboard of the best candidate, never a class B preset as a result.

**No recipe exists** for a day to a night with nothing shared (`mismatch_6`). His closest clip is a hand-written score, `scripts/research/scores/mismatch_6_r5_flow.json`. A zoom out onto a skyline (`mismatch_1`) is recipe 5 with a rect; it is his order, UNGRADED.

**Never propose:**

- a dissolve, or any reveal, as the mechanism;
- a layered shuffle, `move_to`, or a slide in and out;
- noise-ordered patches, `melt`, per-frame generation, full video generation ("never full video generation", 09-26);
- 4-bit models; a model named or filtered by its licence;
- LoFTR, MPS or GPU inference inside `reveal.py`, the ffmpeg `xfade` filter, a pixel-similarity score, a model download during a run (`AGENTS.md`, permanently out);
- a redraw of the box clip: "Do not redraw anything" (10-17).

## G. Where regions enter today

### G.1 Inputs, their coordinates and who made them

| Input | Where | Coordinates | Made by | Needs weights absent here? |
|---|---|---|---|---|
| Subject outline | `reveal.py --subject`, `wall_pairs.py --wall` | BEFORE's full-resolution px after EXIF (`reveal.py:1217`) | He draws it (studio), or a session | No |
| Boxes to keep, 4:5 window | `wall_pairs.py --keep`, `--win45` | AFTER's full-resolution px, `X,Y,W,H` | He draws them | No |
| The studio's drawn shapes | `annotations.json` (`jobs/annotations.py`) | Full-resolution px of the photo drawn on, after EXIF | He draws; two roles, `subject` (polygon on A) and `keep` (box on B), align flow only | No |
| Anchors of a morph | `transitions.py --anchors "ax,ay,bx,by;…"` | **The run's canvas px**, A and B both cover-cropped and centred. They scale with `--max-long` and `--canvas` | A session, off enlarged crops | No |
| Plan boxes, points, quads, rows | `container.spec`, `anchors[*]`, `transforms[*].a/.b` | **The layer table's canvas** (the centred cover crop at 1920). The renderer scales by width and shifts A when the crop is anchored (`DR:462`, `DR:597-618`) | The planner | No |
| Element ids | `{"kind": "element", "ids": […]}`, `front_ids`, `a_elements`, `parallax_A_elements` | An id map at the layer canvas, `layers.npz["element"]` | SAM 3 in a scratch environment | **Yes** for a new photo (BL T166); 24 photos have tables |
| Soft mattes | `mattes/<photo>/el_<id>.png` | The layer canvas, 8-bit | `matte_source.py` (ViTMatte) | No: 197 MB on disk. 12 photos have mattes; `mismatch_7` and `match_2` to `match_5` have none |
| Changed region | Inside `tr14_variants.py`, `chain_luma.py` | The run's canvas | The detector | No, and **no input flag**: a drawn region cannot replace it yet |
| The two boxes of a repaint | `chain_luma.py:118` | The run's canvas | The two largest changed parts | No, and no input flag |
| Vacated place | `hole_reveal`, `hole_from`, `hole_over`, `plate` | From the element's mask | The renderer | No |
| Chain keyframes | `params.keyframes`, `frame: canvas` or `A` | B's layout, or A's | FLUX.3 on the second machine | Second machine, on his press |
| Faces | YuNet inside the chain | The run's canvas | A model on disk | No |

**Conversion.** For a canvas W by H and a photo w by h after EXIF: `s = max(W/w, H/h)`, `x' = x·s − (round(w·s) − W)/2`, and y alike (`transitions.py` `cover`). A mark outside the crop has no place on the canvas, so the page should show the crop before he paints.

### G.2 A drawn region works without weights

Probe `drawn_region_probe.py`, on `fabra_17`, a pair with no layer table:

1. One rough rectangle per box per photo, typed by hand.
2. `cv2.grabCut` at quarter size turned four rectangles into four masks in 0.6 to 0.9 s.
3. The masks went into a minimal layer table (`canvas`, `elements`, `element`) and 8-bit mattes.
4. The renderer took both and ran two `morph_to` beats, with no matte fallback. At frame 60, 91 % of the pixels inside the drawn boxes stood nearer to B, against 72 % outside.

This proves the input path. By my eye on `drawn_masks_overlay.jpg` the masks cover the painted faces, with ragged sides, the narrow side panels missing and two small holes. The look of the clip is untested, and he has not seen it.

Backlog row T165 (a drawn shape becomes element ids) says it waits for the layer weights (T166). This probe says it need not. Two obstacles remain. `director_render.py` finds a pair only under `fixtures/`, so a new pair must be copied there. `matte_source.py` reads its masks from `layers_v3` only and has no folder flag, so a finer edge from ViTMatte needs a small change.

### G.3 What a mark with a meaning can set

| His mark | Technique | Sets | Still needs |
|---|---|---|---|
| "These people become those people" | Chain in front | `a` and `b` elements of one beat, the lead's boxes, the guard's target | Generated stills between them; without stills say so (rule 5) |
| "This wall becomes that window" | Through the window | `container.spec.points` from the mark on B; the pane's beat from the mark on A | One still of the pane; what stands before the window becomes `front_ids` |
| "This sun becomes that light" | Light onto light | Both disc boxes; radius and luma cut measured inside them | Nothing |
| "This band becomes that band" (bridge, skyline) | `morph_to` | `a`, `b`, `map: box`, dark or bright by mean luma | Nothing |
| "This line becomes that line" | `line_to` | `rows` around the stroke on A; two end points on B | Nothing |
| "This goes away" | `exit` | `a`; direction from the stroke or the nearest edge | A place that is not hiding a guarded target |
| "This stays in front" | Any quad or rect | `front_ids`, on B | Nothing |
| "This must not move" | Flow morph; repaint | Matching points inside both marks: anchors or the pin | A flag for the pin in `chain_luma.py` |
| "Only this changes" | Repaint in place | The changed region | A mask flag in `tr14_variants.py` |
| "This point is that point" | Hand-anchored morph | One anchor pair; three at least | More points on the same thing |
| "This was the subject" | Surface fit | `--subject` | Nothing |
| "Do not cut this" | Export | A `keep` box | Nothing |
| A mark on frame N of a clip | Any | A fault with a place: the beat open at that time and the layer under the mark | `info.json` lists each beat's window; no map says which layer covers a pixel at a given frame |

A mark on one photo only means "goes away" (A) or "arrives" (B). An arriving thing has no beat of its own in the grammar; it comes with the front layer or the end effect.

## H. Confidence and gaps

**Confidence:** 90 % on sections A, B and G.1 (read from his picks files, the sheets and the code). 85 % on D and E. 65 % on C step 4 and on the triggers of section F, which rest on one to three pairs each.

**Gaps:**

- No accepted morph or repaint exists for a matched pair. Recipes 2 and 3 start from picks and likes.
- One semi-match is on record. The certainty cut needs more pairs; he promised a held-out pair (DECISIONS, digest of 10-20) and none is catalogued.
- Round 13's seven clips have no grade. I searched the picks files, `DECISIONS.md`, `DECISIONS_ARCHIVE.md`, the handover and the memory leaves; `mem:core` says "round 13 ungraded".
- The boxes he ticked and the clip he picked disagree on some pairs (`mismatch_6`, 09-28). I report both.
- Fault rows marked "Skeptic" are a subagent's readings; I replayed no clip. The skeptic reports of D10 to D13 were read through their summaries in `T§13.17` to `§13.23`, not in full.
- The layered probe's own keys (3,711 lines, 34 scores) are not catalogued here. He called the family "very advanced crossfade" and no recipe starts from it.
- Frame equality was tested at 480 px on four plans. Other sizes, and a plan with a `disc` and stars (`mismatch_5`), are UNVERIFIED.
- Today's timings ran beside a gate chain, so they are upper bounds.
- He tried `snap-morph` at 1.5 s on `mismatch_3` in the studio (`pair_mismatch_3_20261226-235929`); a second look called it NOT READY (DECISIONS 12-27). A class B preset on that pair repeats a verdict he gave on 09-13.

- The writing skill asks for a cold read by a fresh reader. I skipped it.

**Probe files:** `e_recipes_pairs/` beside this report: `relation_probe`, `certainty_probe`, `one_frame_probe`, `six_frames_probe`, `drawn_region_probe` (each `.py` with its `.json`). The two tools, the scripts and the frozen plans are untouched.
