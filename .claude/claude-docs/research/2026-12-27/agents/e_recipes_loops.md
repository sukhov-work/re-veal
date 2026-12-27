---
reader: the main thread of the 2026-12-27 studio session, then the builder of the recipe registry, cold
shape: report
date: 2026-12-27
---
# R1: what the loop and sequence sessions did, as data for recipes and an AI director

**Result.** Of 16 sequences on record he accepted 14 and liked the duck; he did not accept the boxes. The accepted plans fold
into eight recipes (section F), and the record gives 42 faults, most with the plan change that answered them (section E). No
measure we have predicts his grade: the studio's stall and jump rule flags 4 of the 20 clips on his accepted pages and passes
both snowman clips he refused. So a recipe can fill the first plan, but the kind of change on each leg must come from an AI's
look or from his marks.

**Found today, outside the record.** The studio holds one loop job on photos from his own folder: `~/Downloads/lights`, two
night stills of one crossing, lamps off and on (`benchmarks/runs/2026-11-08/studio/loop_lights_20261108-020034`). It
is his by inference: his skeptic job of 2026-12-26 23:59 starts three minutes after its last stage. What happened:
1. `prep` found 12 inliers (the floor is 40), then ECC failed at 0.41 (the floor is 0.45). It wrote `method: identity`, `trusted: false`. The stage still read `done`.
2. A plan copied from `group1` with an empty `parallax` effect ran for 19 s and died on `KeyError: 'amp'`. `validate_plan`
   checks the effect's kind and not its required keys (`registry/schema.py`).
3. The angel's plan then rendered on the unregistered pair. Midway (frames 18 to 20) the near post bends, the box at its foot shows
   twice and the far posts fade out and in.

`reveal.py align` in its strict mode registers the same pair: learned matcher, 212 inliers, 1.26 px, confidence 85, 19 s.
The overlay shows the posts and the building on one place (`e_recipes_loops/lights_overlay.jpg`, left before, right after).

**Sources.** The playbook is `.claude/skills/reveal/references/loops.md`. Each job has a sheet of its name under
`.claude/claude-docs/benchmarks/` (2026-10-30-halloween, 2026-11-01-seasons, 2026-11-04-angel, 2026-12-13-fir, 2026-12-24-snowman,
2026-10-09-fabra-boxes); a grade or a fault stands in its job's sheet unless a source is named. The duck is in `DECISIONS_ARCHIVE.md`,
2026-10-21, and `research/2026-10-20/loop_report.md`. Plan keys: `plans/loops/SCHEMA.md` and `scripts/research/loop_seq.py`.
"R2" is his grade of round 2. "Today" marks a number computed for this report; scripts and output lie in `e_recipes_loops/`.

**Terms.** *Leg*: the stretch between two neighbouring stills. *n*: its count of in-betweens at 25 fps. *RIFE*: the offline network that
draws in-betweens. *DIS morph*: the optical-flow morph of `transitions.py`. *Skeptic*: an AI pass that judges a render on single frames.
*Reader*: an AI agent that marks points or boxes on stills. *Matched points*: pairs that say where a spot of still A lies in still B.
*Lit copy*: a still with its lamps made brighter. *Pin*: placing every still on one contact point at one scale.

## A. Jobs table

Checked today: for each accepted clip on disk, the mp4's md5 equals the sheet's, and the `plan.json` beside it equals the
tracked plan. Plans lie in `scripts/research/plans/loops/`. A still's index counts from 0. "Holds 9/9" is frames on each still.

| Job | Stills and registration | Final plan | His grade, verbatim | Tried and refused |
|---|---|---|---|---|
| evgen-npc | 3 poses; SIFT 464, 275 | `evgen-npc.json`: one RIFE chain 0→1→2→0, n 44, linear, `soft` 0.5, breath 2 % | R2: "severely discreet and blocky, visible frame transtions, must be very natural and fluid resembe npc selection idle animation in games, breathing effect is fine here" | a hold and an ease per still |
| evgen-thug | 6; he walks up and draws; SIFT 75, 72, 86; stills 4, 5 unregistered (5–9 inliers) | `evgen-thug_c2.json`: hold 10, chain n 36, `accel`, `soft` 0.3, weights 1.2, 0.001, 1.6, 0.55, 0.55, hold 18, rewind stride 3 | R2: "c2 but  more fluid , slower in the begiining with big speed ramp up for last 3 frames" | cuts between stills |
| group-teleport | 2; one woman stands elsewhere, the others shift; SIFT 420 | `group-teleport_c2.json`: `slide` `mode: dissolve`, n 13 each way, holds 10/10, windows [0, 0.55] and [0.45, 1] | R3: "just dissolbe morph person into background and do inverse in destination … also whole scene 20% faster" | the squeeze: "cardbard cut out very cheap and photoshop-style" (R2); the flight: "bad very dirty" (R3) |
| zeke-back | 5; a ghoul in 1–4 only; SIFT 89, 175, 181, 181 | `zeke-back_c2.json`: `snap` n 3, blur 2.2 %; chain 1→4 n 36 linear, weights 2, 1, 1, `knot_margin` 0.04; hold 12; `snap` back | R3: "do a more immediat snap from 1 to 2 frame like in c3 but more fluid and with slight motion blur  and then nice gradual single clean  motion animation" | the rise from behind: "ugly and has lots of artifacts" (R3) |
| zeke-bite | 2; the second is all motion blur; ECC 0.56 | `zeke-bite.json`: RIFE n 3/3, sine, holds 14/6, breath 2 % | R2: "c1 almost good, a bit more fluide ( with same speed )" | n 4 (the skeptic: the ghost doubled) |
| talk | 2; a wand swings 45°; SIFT 265 | `talk.json`: RIFE n 6/8, sine, holds 12/8 | R2: "c1 but more fluid , no breathing effect" | the breath; an anchored morph doubled both people (not shown) |
| wand | 2; SIFT 99 | `wand.json`: RIFE n 7/7, sine, holds 4/4, breath 1.5 % | R2: "alnost just a 20% faster and slightly more natural girl transition" | — |
| group1 | 2; 14 people; SIFT 443 | `group1.json`: RIFE n 8/8, sine, holds 9/9 | R2: "c1 almost there, a 30% faster, no breathing" | the breath |
| nose, sveta-head | 2 each; one head tilts; SIFT 141, 93 | `nose.json` (n 4 `snap`, 8 back), `nose_c2.json`, `sveta-head.json` (n 10/10), `_c2` | never named; under R3 "All else is good as is" and R4 | — |
| all ten | | | R4, 2026-10-30: "all looks good" | |
| seasons | 3 of one city view; SIFT 276, 157 (chained, 34 direct) | `seasons_s6.json`: `sheets`, n 135, lateral, `carry` 0, `edge_depth` 120, four building plates, hold 30, crop 0.75 | 2026-11-01: "good keep s6 it is perfect" | R1, diagonal cells: "simple 2d pattern transtions, boring, tasteless and junky"; R2, moving pictures: "all ugly except s4", "horribly misaligned". Bands s7, s9, s10: no grade, closed 2026-11-05 |
| angel | 2 portraits, a ring lamp as a halo; the lamp moved; SIFT 467 + lock | `angel_a2.json`: whole-frame RIFE n 12/12, sine, `margin` 0.04, mouth box on `snap`, holds 14/12, breath 1.8 %, sway 1.4 %. `angel_a3.json` adds `glow` 0.15 | 2026-11-04: "options 2 and 3 are fine , close this effort" (read as a2, a3) | a1, a4, a5: no grade |
| fir | 3 in 4 s, two framings; SIFT 3,066, 2,775 after `loop_develop.py` | `fir.json`: hold 16, RIFE n 3, one frame of still 1, n 1, hold 16, back, linear. `_c2` lights answer; `_c3` + sway 0.4 %; `_c4` hard cuts | 2026-12-24: "previus session with 3 frames pose request was success, i like result" (no candidate named) | n 7–8 on the sidestep (the skeptic) |
| snowman | 18, shot 4 to 23 December from many spots; pinned by `loop_pin.py` | `snowman_c4.json`: RIFE chains with matched points, 200 in-betweens, a moving hold of 24 on still 11, `soft` 0.45, breath 8 %, 9.0 s | 2026-12-26: "snowman was ok". c3, 2026-12-24: "almost perfect" | c1, c2: "garbage in terms of transitions … ugly lame regular  cross-dissolves / hard cuts" |
| boxes | 7 of two utility boxes repainted; Reveal strict 813–2,141 | `chain_luma.py --variant draw` (no loop plan) | **Not accepted**, 2026-10-17: "I  ended up not fully satisfied … I wanted boxes to be motionless … content on boxes very subtly and naturally evolve" | joined clips: "hard jumps and visible cuts and stops"; the crop: "you cropped parts of boxes" |
| duck (added) | 2; 12 inliers | 21 hand anchors in `transitions.py`, 0.67 s per leg (glide3); no plan file | 2026-10-21: "i really like glide 2 version"; glide3–5: no grade | plain morph: a double exposure; 29 anchors: "revert to glide3 version" |

s6 today renders to md5 5908af3d…, not the graded 5ec0fe31…: a reach fix entered the script after that render
(`mem:project/wip-2026-11-04-angel-portrait`).

## B. His taste as rules

"Program" names the plan key or measure that can test the rule; "eye" means a look at frames.

| # | Rule | His words, date | Who can check |
|---|---|---|---|
| 1 | Several stills of one motion are one move; no stop on an inner still | "not like 1-2 (small pause) 2-3 etc", 2026-10-30; "not holding frames , it is as fluent as i wanted", 2026-12-24 | program: a `key` step between two transitions of a chain. Two-pose loops hold both ends, and rule 14 is the exception |
| 2 | Nothing flashes, repeats or jerks | "no flashes, no double pokes, nothing jerky", 2026-10-30 | program in part: `teleport.flash`, `steps`. nose c2 plays tick-tock and was not refused |
| 3 | No cut-out that flies, squeezes or rises | "cardbard cut out", "very dirty", "ugly", 2026-10-30 | program: `slide.mode` fly, `teleport.mode` squeeze, `rise` (in `rulings.py`) |
| 4 | A person who changes places fades out there and in here; the rest morph | "dissolbe morph person into background and do inverse in destination", 2026-10-30 | program: `slide.mode: dissolve` |
| 5 | A sudden appearance is a short blurred snap | "a more immediat snap … with slight motion blur", 2026-10-30 | program: `snap`, n 3 |
| 6 | In a long transformation every leg is a morph, the closing too | "every part of one frame flowing to next", 2026-12-24 | program: `dissolve` between two different photos of a long chain; `lit.json` and `zoom.json` in the prep folder name the stills that are copies. Eye: whether a RIFE leg reads as a fade |
| 7 | One view, several seasons: content never moves, only the edges | "horribly misaligned", 2026-11-01 | program: `carry` above 0 (in `rulings.py`) |
| 8 | The edge moves sideways and keeps its slant; depth is slight | "purele lateral( keep slightly diagonal  slant as now", "tiny bit 3d depth", 2026-11-01 | program: `motion`, `edge_depth` |
| 9 | No pattern of cells | "simple 2d pattern transtions", 2026-11-01 | program: `slices` (in `rulings.py`) |
| 10 | The breath is per clip | on: "breathing effect is fine here"; off: "no breathing", 2026-10-30 | his eye; a switch |
| 11 | Pace comes in per cent of the frame count | "20% faster": 28→22 and 56→46 frames; "30% faster": 48→34; "50% slower": n 90→135; "1.5 times faster": 59→39 | program |
| 12 | The subject stays put, in place and in size | "always keeping snowman ( its base is pivot ) steady in frame", 2026-12-24; "even more stable bewtween frames", 2026-10-09 | program: `measure --window` on a marked box |
| 13 | Never crop into the subject | "do not crop anythjing", 2026-10-09 | program: a marked box against `prep.json` `crop` |
| 14 | The finished subject gets a glimpse that keeps moving | "adding hold ( in dynamic way) … for around 1 sec", 2026-12-24 | program: no step near 0 in the hold |
| 15 | Change only what he names | "do not change anything excpet", 2026-12-24; "do not break", 2026-11-01 | program: a diff of the plans |
| 16 | A repaint is drawn slowly, not melted at once | "really gradual and elaborate drawing process", 2026-10-09 | eye; no accepted example |
| 17 | One idea per clip; the technique stays unseen (the playbook's reading) | "funny ( but technically sofisticated and nice looking", 2026-10-30 | eye |

## C. The decision procedure

Kinds: **rule** = a program can take the step from a value on disk; **AI** = it was taken by looking at pictures, and no bar
exists; **eye** = his. "By hand" marks a step done outside `loop_seq.py`.

| # | Step | Signal (file: key) | Threshold in code or record | Branch | Kind |
|---|---|---|---|---|---|
| 1 | Do the framings match? | `prep.json`: `sources[].native`, `frames[].scale_to_canvas` | none; the fir's wide still had twice the field | crop the wide still to the others' footprint (`loop_develop.py --wide --ref`; fails under 40 inliers) | by hand; could be a rule |
| 2 | Do the tones match? | `readers.json`: `pairs[].lab_above_14` | none; the fir read 0.53 and 0.64 before the match, 0.22 and 0.27 after | match the tone (same script) before `prep` | by hand, AI |
| 3 | Register on the background | `prep.json`: `frames[].method`, `inliers`, `residual_px`, `cc`, `trusted` | 40 inliers; MAGSAC 2.5 px on a 1,200 px proxy; scale 0.5–2.0; corner move ≤ 0.6 of the long side; ECC `cc` ≥ 0.45 | SIFT to still 0 → SIFT through the previous still → ECC → `identity` | rule |
| 4 | `method: identity` | `trusted: false` | — | the sessions declared a cut (`--cut`) or a snap. Today: `reveal.py align` registers a pair that `prep` loses, so try it first | rule |
| 5 | Look at the registered stills | a montage; `windows.jpg` | a few dozen inliers on a frame the subject fills can be a wrong fit | go on, or lock, or cut | AI |
| 6 | Which still is the canvas? | `scale_to_canvas`, `reference` | default: the widest framing | `--ref` = the still that is held longest (fir), or 0 when the scales are near 1.00 | rule + AI |
| 7 | Did the object of the joke stay put? | `prep.json`: `frames[].windows.<name>.fits.<fit>` `dx`, `dy`, `corr`, `edge` | none; accepted leftovers 0.45 px (fir) and 2.14 px (ring) | moved: `--lock-window` and `matte.all` | boxes AI, the rest rule |
| 8 | No shared background | the fit sits on the skyline (10 of 18 snowman pairs), or 0–10 inliers (5 more) | — | `loop_pin.py`: readers mark the contact point and a yardstick per still, then one scale fit | AI marks, then rule; by hand |
| 9 | What kind of change is each leg? | none used; see the table below | none | small pose · big move · change of place · appears · one view, other season · unlike pictures | **AI, or his marks** |
| 10 | Can the DIS morph be used? | `probe.json`: `pairs[].methods.morph.flow` | `saliency-panzoom` = no fit; the strip is a double exposure (11 of 18 snowman pairs) | leave the morph out | rule |
| 11 | How many in-betweens? | from step 9 | 1–3 on a big move; 4–18 on a small one; 8–14 with matched points | `n` | rule after step 9 |
| 12 | Boxes, points, outlines | reader reports | ±2–10 px (Halloween), ±15 px (duck) | `slide` boxes, `local`, `leg_anchors` | AI; by hand |
| 13 | Do the matched points fold the picture? | `anchors.json`: `legs[].fold_share`, `det_min`, `soft_gain` | 1.2 % for exact points, 1.5 % for soft ones, 8 % for slides (`plans/pins/snowman.json`) | drop a group of points or lower the gain | rule |
| 14 | Is the render technically sound? | `measure.json`: `steps`, `seam_step`, `dexp_max`; `views/measures.py` | stall: 2 or more steps under 0.3; jump: above 3× the mean of both neighbours and at least 0.3 | re-time | rule, advice only |
| 15 | Second look | crops at full size | READY / WITH A NOTE / NOT READY | faults as notes, not as a gate on taste | AI |
| 16 | Grade | the page | — | next round from his words only | eye |
| 17 | Words to changes | his text | per cent → frames (rule 11 of section B) | a plan diff | rule for pace, AI for the rest |

**Keys by file**
| File | Keys |
|---|---|
| `prep.json` | `sources[]`: `native`, `scaled`; `frames[]`: `method`, `inliers`, `matches`, `residual_px`, `cc`, `trusted`, `scale_to_canvas`, `lock`, `windows`; `reference`, `canvas`, `crop`, `cuts` |
| `readers.json` | `stills[]`: `faces`, `depth_stats`, `mean_level`, `clipped_high_px`, `clipped_low_px`, `laplacian_var`; `pairs[]`: `lab_above_14`, `lab_above_30` |
| `probe.json` | `pairs[]`: `matte_share`, `faces`, `methods.<rife, morph, dissolve>`: `strip`, `flow` (morph), `frames[]`: `t`, `dexp`, `dexp_frame`, `step_a`, `step_b` |
| `frames.json` | per frame: `key` or `from`, `to`, `t`, `method`, `generated`, `dexp`, `matte_share`, `segment`, `step` |
| `measure.json` | `steps`, `step_mean`, `step_max`, `step_max_at`, `seam_step`, `faces_per_frame`, `generated_share`, `dexp_max`, `render_s`; with windows `stability`, `stability_max` |
| `pin.json`, `anchors.json` | `stills[]`: `hole_share`, `roll_deg`, `canvas_px_per_unit`, `gains_bgr`; `legs[]`: `fold_share`, `soft_gain`, `max_move_px`, `background_kept` |

`dexp` (double exposure) was read and never decided anything: accepted clips run from 0.03 to 0.25, the refused snowman c1
has 0.16.

**Signals for step 9, computed today on the accepted legs at 960 px** (`leg_signals.py`). No session used them. "Mismatch"
is the share of changed pixels where the DIS flow forward and back disagree by more than 3 px.

| Legs | In-betweens in the accepted plan | `lab_above_14` | Mismatch |
|---|---|---|---|
| npc ×3, nose, sveta-head, angel, zeke 2→3→4 | 4–15 | 0.03–0.29 | 0.02–0.24 |
| group1, talk, wand, zeke 1→2, group-teleport | 6–18 | 0.14–0.52 | 0.34–0.48 |
| fir ×2, zeke-bite, zeke 0→1 (the snap) | 1–3 | 0.17–0.80 | 0.54–0.63 |
| evgen-thug ×5 | 20, a jump, 11, 3, 2 | 0.38–0.71 | 0.83–0.92 |
| seasons ×3 | none (a wipe) | 0.81–0.97 | 0.61–0.77 |
| snowman ×18 | 8–14 with matched points; 3 legs without | 0.29–0.91 | 0.24–0.99 |

A bar at 0.5 splits the first three rows (17 legs) without an error. It was fitted after the fact, the gap is 0.48 to 0.54,
and the thug breaks it. `lab_above_14` does not split them. Use it to order the candidates, not to choose alone.

## D. The knob catalogue

**No flag renders a few frames only.** `--frames` writes every decoded frame as a JPEG, and `--draft PX` scales the whole clip.
One leg can be rendered today by overriding the timeline, which `--set` allows for any top-level key:
`render PLAN --set 'timeline=[{"key":2,"hold":1},{"to":1,"n":3,…},{"key":1,"hold":1}]' --set 'effects=[]'`. It shifts the
phase of the effects, so leave them out.

| Preview (row 1 is wall time with the start-up; the rest is `render_s`, without the encode) | 480 px | 960 px | Full |
|---|---|---|---|
| one fir leg of 3 in-betweens (today) | 4.7 s | 6.1 s | 12.2 s |
| angel a2, 50 frames, 24 generated (median of 31, 26 and 54 runs) | 5 s (4.8–10.9) | 17 s (8.8–26.6) | 57 s (27–82) |
| snowman c4, 225 frames | 48 s at 810 px | 83 s at 1,080 px | 177 s |
| seasons wipe, 164 frames | — | 5.5 s | 69 s |
| cuts and holds only; `repaint` of 7 stills, 112 frames | 1.2 s | — | 0.4 s for fir c4 |
| `probe`, 3 methods at 3 moments per pair | — | 2–3 s per pair | — |
| Halloween pairs and chains, full | — | — | 7–52 s |

A draft misleads in three places:
- a see-through body looked whole at 960 px (the fir);
- GrabCut at 480 px finds 1.9–4.8 % of the frame where full size finds 5.7–6.1 % (today, the teleport's woman); 960 px agrees with full;
- `morph.anchors` are canvas px and are not scaled in a draft (`frames_morph` in `loop_seq.py`, by reading; not run).

**Before the plan** (a registration takes 1–2 s for 2 stills at 1,920 px, 5 s with depth maps; `readers` 0.4 s)
| Flag | What it changes | Default | Accepted | A wrong value looks like |
|---|---|---|---|---|
| `prep --long` | the size of everything after | 1920 | 1920; 3600 where a crop follows (seasons) | soft output |
| `prep --ref` | whose framing the clip has | the widest | 2 (fir: the still held longest), 0 (angel) | the held photo is resampled |
| `prep --cut` | a still is not registered | none | thug 4, 5 | ECC fits the person: a wrong zoom |
| `prep --bg-depth`, `--min-inliers` | register on the far field only | off, 40 | none (0.15 and 25 tried on the angel) | a near object changes shape |
| `prep --lock-window` | the boxed thing stays put, the room drifts | none | three boxes on the ring | the box beside the thing: a false "still" |
| `prep --depth-maps` | writes the depth for sway and bent edges | off | fir | the render stops without them |
| `loop_pin.py pin`: cfg `scale`, `nudge`, `--pivot` | size and place of the subject on each still | —, 0, 0.55,0.90 | 290–395 px per tile; 3–23 px; the default | the subject slides or pumps |
| `loop_develop.py lit`: `--box`, `--warm`, `--gains` | which lamps swell, how much | —, 40, 1.3,3.2,2.6 | from 40 % of the height; 45, 60; the default | brick or snow glows; one flat blob |

"Accepted" lists the values in accepted plans. Ranges are the code's; most keys have none.

| Key | What it changes on screen | Type, default | Accepted | A wrong value looks like |
|---|---|---|---|---|
| **Holds and pace** | | | | |
| `key` + `hold` | the photo stands still, byte-exact | frames, 1 | 1–18; 30 on the seasons | a freeze inside a motion; on a sequence, "small pause" |
| `n` | how long a change takes | frames, 0 | 1–3 big move, 4–15 small, 36–110 a chain, 135 a wipe | too many: a ghost or see-through body; too few: a cut |
| `ease` | where the change is fast | linear, smooth, snap, accel, accel3, decel, sine; default smooth | sine (two poses), linear (chains, gestures), accel (the draw) | sine after a snap: a stall; decel: a stutter on landing; accel into a slow leg: a brake |
| `--fps` | playback | int, 25 | 25 | 30: the gif runs 10 % fast |
| `rewind` `stride` | the frames so far, played back fast | int, 3 | 3 (thug) | — |
| **Chain (`through`)** | | | | |
| `through` | passes several photos in one move | list of stills; `[]` is allowed | all sequences | absent: a stop at each photo |
| `weights` | each leg's share of the time | list, equal | by the size of the move; 0.001 turns a leg into a jump | one leg crawls, the next races |
| `soft` | slows near each photo, never stops | 0–1, 0 | 0, 0.3, 0.45, 0.5, 0.75 | 0: photos flash by; near 1: a stop |
| `knot_margin` | keeps frames off a photo | share of a leg, 0 | 0.04; 0 on a one-leg chain | 0: one-frame stop at each photo |
| **RIFE (generated in-betweens)** | | | | |
| `method: rife` | the change moves instead of fading | — | 17 of 20 accepted plans | doubles on a big move |
| `margin` | the same as `knot_margin` for one leg | 0–0.5, 0 | 0.04 (angel) | 0: starts late, lands in one frame |
| `local[]` `box`, `ease`, `feather` | one region runs at its own speed | box in fractions; `snap`; 0.01 | the mouth: [0.26, 0.52, 0.41, 0.59] | teeth fade through closed lips |
| `rife_scale(s)` | how coarse the motion guess is | 1, 0.5, 0.25 | 1; 0.5 with matched points | 1 on unlike photos: smears; 0.25: two outlines |
| `leg_anchors` | named points travel to their partner | rows [ax, ay, bx, by], ≥ 3, per leg | snowman: 13–42 exact rows per leg | contradicting points: folds of 9–20 % |
| — `soft`, `sigma`, `gain` | masses drift toward a partner | px 140, 0–1 | sigma 110, gain 0.3–1 | low gain: it fades in place |
| — `soft_a`, `soft_b`, `gain_slide` (not in `SCHEMA.md`) | a thing leaves or enters the frame | rows, 0–1 | 0.7–1 | the way out crosses something: the chair rose into the hat |
| — `still` | only one photo is bent (grow, sink) | "a" or "b" | "b" on one thaw leg | — |
| **Change matte** | | | | |
| `matte.thr`, `grow`, `feather` | which pixels count as changed | 14 Lab, 0.015, 0.01 of W | defaults; 6, 0.03, 0.02 (snowman) | low: the background pulses |
| `matte.all` | RIFE on the whole frame (single legs only) | bool, false | angel | off with a locked object: the room steps |
| **Other methods** | | | | |
| `snap` `n`, `blur_frac`, `direction` | a blurred jump, nothing generated | 0.015 of H, vertical | 3, 0.022 | longer: a visible double |
| `dissolve` | a plain fade | — | only a photo to its own lit copy, 6 frames (fir c2–c4) | between two photos: refused |
| `cut` | nothing between | — | fir c4 | — |
| `slide` `mode` | a person changes places | fly (default!), dissolve | dissolve | fly: a cut-out in flight |
| — `box_a`, `box_b`, `exclude` | where she stands in each photo | fractions | from a reader | a neighbour's piece comes along |
| — `window_out`, `window_in` | when she fades out and in | shares of the leg | [0, 0.55], [0.45, 1] | no overlap: an empty moment |
| — `fill`, `floor_y`, `donor_box_b` | what is painted where she was | donor+vertical | same, 0.76 | another person's old head |
| `teleport` | squeeze to a line, or fade | squeeze (default!) | none | "cardbard" |
| `rise`, `slices` | — | — | none; refused | — |
| `morph` `anchors` | the DIS morph | canvas px | none here; the duck's tool | doubles or pan-and-zoom |
| `repaint` `front`, `overlap`, `zone_erode` | paint appears pixel by pixel | 0.35, 0.35, 15 px | none; no pin per box, no light match | `overlap` 0: a stop at each photo; the zone covers 91 % of the boxes photos |
| **Wipe (`sheets`)** | | | | |
| `sheets[].side`, `width`, `carry` | which photo enters from where; `carry` moves its content | ±, 0.8, 1.0 (default!) | 0.8, 0 | above 0: "horribly misaligned" |
| `motion`, `angle` | the edge's travel and slant | normal, 62° | lateral, 62 | — |
| `edge_depth` | near things are reached later | px, 0 | 120 on a 3,522 px canvas | far above: a notch on a near tree |
| `overlap_alpha`, `shadow`, `shadow_px` | how the two sheets mix; a soft shadow | 1.0, 0, 40 | 0.5, 0.25, 40 | shadows from both edges: a tube |
| `objects[].box`, `lead`, `linger` | a building takes the season early, keeps it late | px, 6, 10 | 4, 14 | lead 8: a colour smudge ahead of the edge |
| **Whole clip** | | | | |
| `breath` `z`, `cx`, `cy` | a slow push-in and back | required, 0.5, 0.5 | 0.015–0.02; 0.08 on the snowman | a hold near its start or middle freezes |
| `parallax` `amp`, `ref`/`ref_at` | near things sway against far ones | required, 0 | 0.014 (angel), 0.004 (fir c3) | a mirrored strip at the border |
| `glow` `box`, `thr`, `gain` | a lamp breathes | whole frame, 235, 0.15 | 0.15 on the ring | snow and brick glow too |
| `crop` | the centre share that is output | 1.0 | 0.75, 0.99 | the subject is cut |

`parallax` and `edge_depth` need `depth_k<i>.npy`: `prep --depth-maps`, or the `readers` stage, which writes missing maps.
Three defaults are looks he refused: `slide.mode`, `teleport.mode`, `sheets[].carry`. A recipe must write all three out.

## E. Fault and fix table

"Named by": **he**, the **skeptic** (an AI pass on frames), or the **session**. "After" says what became of the fixed
version: `his` = it lies in a clip he accepted; `his page` = it lies on the fir page, which he accepted as a whole; `open` = no grade.
Skeptic and grade disagreed on two of four December clips, so a row named by the skeptic alone is a repair, not his taste.

| # | Fault, in words | Job | Named by; how it shows | Plan change (from → to) | After |
|---|---|---|---|---|---|
| **Pace** | | | | | |
| 1 | It stops at every photo in the middle | npc, thug, zeke | he; dips in `steps` at the inner stills | an inner `key` hold and an ease per leg → one `through` step, linear, `soft` 0.5 | his |
| 2 | Held photos break a long transformation | snowman c1 | he | seven inner holds → chains with no hold | his |
| 3 | Too slow, too fast | wand, group1, teleport, seasons, duck, snowman | he, in per cent | scale `n` and `hold` together (group1: holds 12→9, n 12→8) | his; the duck's open |
| 4 | "more fluid" | talk, zeke-bite | he | `ease` accel and smooth → sine; talk also n 3/5 → 6/8 | his |
| 5 | The end needs a ramp | thug | he | three cuts and an ease per leg → one chain, `accel`, the last two legs at weight 0.55 each (5 frames) | his |
| 6 | It stalls after the snap, then slows | zeke | skeptic; steps 0.00–0.04 | `ease` sine → linear, weights equal → 2, 1, 1, `knot_margin` 0 → 0.04 | his |
| 7 | A leg starts late and lands in one frame | angel | skeptic | `margin` 0 → 0.04 | his |
| 8 | The head stutters on landing | fir | skeptic; 10.2, 4.0, 9.0 px per frame | decel with a margin → linear, n 3 | his page |
| 9 | A kick after a hold: the hat drops 35 px in one frame | snowman c4 | skeptic; steps 4.2, 16.9, 13.6. The jump rule misses it | the leg leaves the long chain: own step, n 13, linear, `soft` 0.75, `knot_margin` 0. (`accel` moved the fault to the leg's end) | his |
| 10 | The picture freezes as the breath turns | angel a1, snowman | skeptic, session; steps 0.0–0.3 | add a `parallax` sway; or put a moving leg at the clip's middle, one frame on the first still | his (a2, c4) |
| 11 | The finished snowman passes too fast | snowman c3 | he | `loop_pin.py zoom` 1.8 %, then a chain 11→18→11, n 24 | his |
| **Doubles and fades** | | | | | |
| 12 | See-through body on a sidestep | fir | skeptic; crops at t 0.27–0.74, 4 frames | n 7 and 8 → 3 | his page; 1 frame left |
| 13 | Two faces on the turn | fir | skeptic | n 2 → 1, or `cut` (c4) | his page |
| 14 | A ghost beside the lunging head | zeke-bite | skeptic | n 4 → 3 | his |
| 15 | A prop doubles through a blurred photo | thug | skeptic | that leg's weight 1.4 → 0.001 (a jump) | his |
| 16 | Teeth fade in through closed lips | angel | skeptic; 6 frames | `local` box on the mouth, `snap` | his; 1–2 frames |
| 17 | Plain cross-fades between photos, the closing too | snowman c1, c2 | he | `dissolve` → RIFE with `leg_anchors`, `rife_scales` 0.5; the closing is the chain's last leg | his. The skeptic had asked for *shorter dissolves* |
| 18 | A thing fades in place instead of leaving | snowman c3 | skeptic; the chair moved 49 of 376 px | slides at their own gain: 0.45 → `gain_slide` 0.7–1, a distance that clears the edge | c3 "almost perfect" with the fault still there |
| 19 | Two heads in one | snowman c3 | skeptic, he ("cleaner morphs needed  between 8,9,10 frames") | 6 coarse outline points → 21–29 landmarks; the shield 49 points → a 24 px grid | his; 2 frames left |
| 20 | A melting body turns transparent | snowman | skeptic; 18 of 64 frames | outline points inside a ring of 12 held points (`ring_scale` 1.4) | his; one leg still fades |
| 21 | A thin stick vanishes or doubles; many people double | talk, wand, group1 | skeptic | none found (T63, T66); hand anchors doubled the people | he accepted it |
| **Cut-outs** | | | | | |
| 22 | A person squeezed to a beam | teleport | he | `teleport` squeeze → `slide` | he refused the next one too |
| 23 | A person flying across | teleport | he | `slide.mode` fly → dissolve, windows [0, 0.55], [0.45, 1] | his |
| 24 | A ghoul rising, pasted in front | zeke | he | `rise` → `snap` n 3, blur 1.5 → 2.2 % | his |
| 25 | A pale halo round her | teleport | skeptic | matte `erode` 0.004 → 0; a double matte factor fixed in code | his |
| 26 | A neighbour's strip or forearm comes along; boots stay | teleport | skeptic, session | `kind` box → grabcut plus `exclude` boxes; box down to the floor; `box_thr` 30 → 24 | his (c2) |
| 27 | A grey square or an old head where she lands | teleport, zeke | skeptic | `fill` → donor+vertical, `donor_box_b` round the other person | his |
| **Wipes** | | | | | |
| 28 | A pattern of cells | seasons | he | `slices` → `sheets` | his |
| 29 | Pictures drift out of register | seasons | he | `carry` 1, 0.2 and 0.12 → 0 | his |
| 30 | The wipe moves the wrong way, flat | seasons | he | `motion` normal → lateral, `edge_depth` 0 → 120 | his |
| 31 | A shiny tube between two sheets | seasons | skeptic | `shadow_from` all → front; 0.35 and 56 px → 0.25 and 40 | his |
| 32 | A smudge runs ahead of the edge | seasons | skeptic | `lead` 8 → 4 | his |
| 33 | A sliver stays at the last frame and jumps at the seam | seasons | skeptic; corner pixel count | code: the travel includes `edge_depth` and the feather | his. New sheet keys must join the travel |
| 34 | Motion blur wipes out both pictures | seasons | skeptic | `shutter` 0.3 → 0.1; 0 in the accepted clip | his |
| **Placement, tone, camera** | | | | | |
| 35 | The object of the joke changes shape | angel | skeptic; 7.9 px at the ring's top | `prep --bg-depth 0.15` → all keypoints + `--lock-window` ×3 + `matte.all` | his; 2.14 px |
| 36 | The subject slides between photos | snowman | skeptic; 45, then 64 and 84 px | drop the fit "on the body" from the pin; place by contact + `nudge` | his ("aligned somewhat fine") |
| 37 | The background pulses between holds | fir | session; `lab_above_14` 0.53–0.64 | tone match in `loop_develop.py` | his page |
| 38 | The seam flashes | snowman | skeptic; mean level 110, 140, 105 | pin cfg `level` over 13 stills | his |
| 39 | The breath does not suit it | talk, group1 | he | drop `breath` | his |
| 40 | A light effect lights the wall, or burns a blob | fir | skeptic; brick +18–27 levels | `lit --box` top 28 → 40 %, `--warm` 40 → 45 and 60, softer `--gains` | his page |
| 41 | A mirrored strip at the border under a sway | fir c3 | skeptic; 5 px | `amp` 0.005 → 0.004, `crop` 1 → 0.99 | his page |
| 42 | The bloom ends at a straight edge | angel a3 | skeptic | `glow.box` widened from x 0.03–0.42 to 0.135–0.611, the whole ring | his |

Boxes, no accepted fix: "boxes still shift" was answered by a pin on each box's own features (13.99 px → 0.25 px), and
"hard jumps" by one chain with overlapping fronts. He called the whole "not fully satisfied".

**The rule on accepted clips (today):** `stalls_and_jumps` flags evgen-thug c2, seasons s6, fir c2 and fir c4 (the last two
on `dissolve` legs to a lit copy). A director that obeys it would "repair" four accepted clips.

## F. Starter recipes

The trigger column needs one answer per leg to "what kind of change is it?". Signals alone do not give it (section C). "Mismatch" exists
only in today's `leg_signals.py`; no script of the pipeline writes it.

| # | Name | Trigger | Skeleton (stills by place) | Show these knobs first | Evidence |
|---|---|---|---|---|---|
| 1 | **Two poses, gentle** | 2 stills, registered; mismatch under 0.5; a small move | hold a 9 · RIFE n 8 sine · hold b 9 · RIFE n 8 sine | n (4–12), holds, breath on/off, `local` box on a mouth | talk, wand, group1, sveta-head, nose |
| 2 | **Quick gesture** | 2–3 stills; a lunge, a turn or a sidestep; mismatch above 0.5 | hold 14–16 · RIFE n 3 linear or sine · [one frame of the middle still · n 1] · hold · back | n (1–3), holds, `cut` instead of RIFE; a lit copy as the answer (n 6, hold 3, n 6) | zeke-bite, fir |
| 3 | **One motion through several poses** | 3–6 stills of one move | first still 1 frame, or a hold at the ends only · `through` chain, linear, `soft` 0.5, `knot_margin` 0.04, n about 12–15 per leg | n, `weights`, `ease` (accel = a ramp), `soft`; an unregistered still at weight 0.001 | evgen-npc, evgen-thug, zeke-back |
| 4 | **Someone appears** | a person or thing in one still only, at one place | `snap` n 3, blur 0.022 · then recipe 3 or a hold · `snap` back | n (3), blur, direction | zeke-back |
| 5 | **One person changes places** | one person far apart in two stills, the rest nearly still | hold 10 · `slide` `mode: dissolve` n 13, windows [0, 0.55], [0.45, 1], grabcut mattes · hold 10 · back | the two boxes, `exclude` boxes, the windows, n | group-teleport |
| 6 | **Portrait with one thing that must not move** | 2 stills, a subject near the camera, one named object | `prep --lock-window` · `matte.all` · hold 14 · RIFE n 12 sine, `margin` 0.04 · hold 12 · back · breath 0.018 about the object · parallax 0.014, `ref` = its depth | breath, sway, `glow` on a lamp, `local` box | angel a2, a3 |
| 7 | **One view, other season or light** | the view registers; `lab_above_14` above 0.8; nothing changes place | hold 30 · `sheets` n 135, lateral, 62°, two sheets from opposite sides, `carry` 0, `overlap_alpha` 0.5, `shadow` 0.25, `edge_depth` 120, crop 0.75 | n, `edge_depth`, sides, `objects` boxes | seasons s6 |
| 8 | **One subject over many photos** | no shared background: the fits lock on the skyline or find 0–10 inliers, while one subject stands in most stills | pin (`loop_pin.py`) · one RIFE chain over all legs and the closing, `soft` 0.45, `knot_margin` 0.04, 8–14 per leg, `leg_anchors` and `rife_scales` 0.5 on unlike legs · a moving hold of 24 on the finished subject | total length, the glimpse still, matched points per leg, breath | snowman c4 |

Recipe 7 was accepted on daylight photos of one city view. For the night pair of `lights` it is a guess to test.
Recipe 8 cannot run unattended: it took seven reader reports over three rounds, and round 1 took 87 minutes (the playbook, §7).

**No recipe fits** when `prep` and `reveal.py align` both fail and no still can be pinned: offer the pair or director flow.
For a repaint of fixed objects (the boxes) say that no version was accepted.

**Never propose**
| What | Scope |
|---|---|
| `slide.mode` fly, `teleport` squeeze or flash, `rise`, `slices` | everywhere |
| `sheets[].carry` above 0 | everywhere |
| `dissolve` between two different photos | in a sequence of more than two photos. Allowed to a lit copy (listed in `lit.json`), and inside `slide` |
| a still hold on an inner photo | in a chain. Allowed as a moving hold on a still he names (its enlarged copy is in `zoom.json`) |
| the DIS morph | when `flow` is `saliency-panzoom`; on a big move |
| n of 4 or more | on a big move of one subject without matched points |
| breath | where he took it off (talk, group1); offer it as a switch |
| a crop | through a marked subject |
| a new plan in place of an accepted one | when he asked for one change |

## G. Regions in a loop plan

Five coordinate spaces are in use. **No key takes a painted mask**: each region is a box, a point, a pair of points or a range
of depth. GrabCut starts from a box (`GC_INIT_WITH_RECT`), so a brush mask needs a code change there or a box round it.

| Key or flag | Space | Shape | Made so far by | What a mark must give |
|---|---|---|---|---|
| `prep --lock-window` | still 0 scaled to `--long`, before the crop, px | 1 or more boxes | the session by eye, drawn on the still | boxes with texture on the thing that must not move |
| `prep --windows` | same | named boxes | same | a box to watch. `box_canvas` in `prep.json` gives it in canvas px |
| `measure --window` | px of the clip (a draft or `crop` changes them) | named boxes | same | a box to watch over time |
| `rife.local[].box` | canvas fractions | box + own ease | the session by eye | "this part changes fast" |
| `slide.box_a`, `box_b`, `donor_box_b`, `matte_*.exclude` | canvas fractions | boxes | a reader (`research/2026-10-30/readings.md`) | the person in each photo; the neighbour to leave out |
| `teleport.out_box`, `in_box`; `rise` boxes | canvas fractions | boxes | a reader | refused looks; not needed |
| `glow.box`; `loop_develop.py lit --box` | canvas fractions | box | the session by eye | the lamp |
| `breath.cx`, `cy`; `parallax.ref_at` | canvas fractions | point | the session by eye | the thing the camera breathes about |
| `sheets.objects[].box` | prep-canvas px | box, GrabCut inside | a reader | a building or a tree |
| `sheets[].layer`, `layer_y`; `prep --bg-depth` | depth 0 far to 1 near; rows in px | range | the session by eye | the depth under a mark |
| `leg_anchors` `pairs`, `soft`, `soft_a`, `soft_b` | prep-canvas px | rows [ax, ay, bx, by] | `loop_pin.py anchors` from readers' points | a mark in A and its partner in B |
| `morph.anchors` | canvas px, one string | same rows | a reader | same; not scaled in a draft |
| pin readings (`pivot`, `body`, `tiles`, `table`) | fractions of the upright source still | points, quads | a reader | where the subject touches the floor |

**The key for "this becomes that" exists.** `leg_anchors` is read on a RIFE step with `through`, and an empty list counts:
snowman c4 renders its first thaw leg as `{"to": 12, "through": [], "n": 13, "leg_anchors": [ … ]}`. So any pair of stills can
take matched marks today. Tried today on the talk pair with 16 rows (`talk_marks.json`; `talk_compare_wand.jpg`). The wand
now turns through frames 2 to 5, where plain RIFE fades it out and in, and nobody doubles. `dexp_max` fell from 0.049 to 0.012. Its
knob still fades on two frames, her hand is see-through on one, and his face is softer on frame 3. UNVERIFIED as a repair; backlog
row T63 (the thin prop) stays open. The rows to build from marks:
- the same thing in both photos → `pairs` from its outline (left, right, top, contact);
- a rough match, or two unlike things → `soft` rows (centre and four sides), `sigma` 110;
- a thing in A only, or B only → `soft_a`, `soft_b`, a row that ends outside the frame;
- a thing that must stay → identity rows round it.

The builder that keeps these from folding the picture is `loop_pin.py anchors`. It reads the pin's cfg and readers' files, so
marks need an adapter or a smaller builder with the same fold test. An anchored leg runs RIFE on the whole frame. The chain
path reads neither `margin` nor `local`, so one leg cannot take matched marks and a mouth box together.

## H. Confidence and gaps

**Confidence: 90 %** on sections A, D, E and G (read from sheets, plans and code; md5s checked today); **60 %** on the trigger
signals in F, which no session used.

- The fault table was built from the sheets and digests. The 16 skeptic reports were not re-read.
- Nobody, in any session, watched a clip at speed except the owner. Each skeptic fault comes from still frames.
- His grades cover whole pages for the fir and for nose and sveta-head; "options 2 and 3" for the angel is a reading.
- The mismatch bar of 0.5 rests on 17 legs and was fitted after the fact. `reveal.py align` as a second registration rests on
  one pair, and its output (cropped, photo 1's frame) is not in the prep folder's format.
- Not run: `morph.anchors` in a draft; `soft` and slide rows made from brush marks; any recipe on `lights` after a good registration.
- The talk test is one leg of 6 in-betweens, judged by my eye on crops. The owner has not seen it.
- That the `lights` job is his is inferred from its folder and the time beside his skeptic job.
- No second reader without context read this report.
- `registry/hints.py` gives `soft` as "0 none .. 0.5", while the accepted c4 uses 0.75.
- The probe files stay in `e_recipes_loops/` (gitignored). No server was started, and this track changed no file outside that folder and this
  report. `git status` also shows `scripts/session_sweep.sh`, which is not this track's change.
