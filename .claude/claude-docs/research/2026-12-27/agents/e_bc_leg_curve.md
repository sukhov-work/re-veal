---
reader: the main thread and builder BW; neither saw this session
shape: report
date: 2026-12-27
---
# Builder BC: a speed curve inside one loop leg

**A loop leg can now run on its own speed curve, from the plan key to the timeline's model.** A leg without the key
renders as before: a2 and s6 reproduce with the new script. `make qa`
passes its parts with 1,376 unit tests, and `make test` is green with 1,432 passed and 1 skipped (16:07 to 16:21).

- The key is `curve`, a list of points `[u, t]` on a leg: `u` is the share of the leg's frames, `t` how far the change has
  come. It replaces the leg's `ease`, and it is off unless the plan holds it.
- A curve through an ease's own values gives that ease's frames, 0 levels apart. Where a curve rests, the
  leg's frames stand still; an effect over the whole clip, or a `local` box with its own ease, still moves.
- The studio refuses a broken curve with a sentence that names the point. The script refuses it in the same words.
- One point differs from the brief: a `morph` leg refuses the key, since the script never reads the ease there.

| Asked of | What |
|---|---|
| builder BW | draw it: "Contracts as built" below is served by the tree since 16:07 |
| the main thread | add the line of section 7 to `SCHEMA.md`; say whether a `morph` leg shall take a curve too (section 1) |

Words used here. BC is the builder who wrote this, BW the builder of the editor's page. "He" is the owner. The brief is
`briefs/bc_leg_curve.md` in this folder, the design note `../e_design.md`. A **leg** is one transition step of a loop plan, a **chain** a leg that passes other stills on its way. An
**ease** is one of the seven named speeds: `linear`, `smooth`, `snap`, `accel`, `accel3`, `decel`, `sine`. The **strict check** is the studio's test of a change before it is stored
(`jobs/changes.py`). A **rest** is a piece of the curve with one `t`.

## Contracts as built (for builder BW)

Written at 15:42; landed in the tree at 16:07 and served as written. A line that changes later gets a date and time.

### The plan key

`curve` stands on a leg (a step with `to`), beside `ease`. Absent or null, the leg runs on its `ease` as before.

```
{"to": 1, "n": 12, "method": "rife", "ease": "sine", "curve": [[0.4, 0.5], [0.6, 0.5]]}
```

| Rule | Detail |
|---|---|
| a point `[u, t]` | `u` is the share of the leg's frames, `t` is how far the change has come; both run from 0 to 1 |
| order | each `u` is above the one before it; no `t` is below the one before it. Equal `t` is a rest |
| the ends | `[0, 0]` and `[1, 1]` are added when absent. A point at `u` 0 has `t` 0, and a point at `u` 1 has `t` 1; another value there is refused |
| between two points | a straight line |
| an empty list | the straight line from `[0, 0]` to `[1, 1]`, NOT the ease. "Back to the ease" is `to: null` |
| the leg's `ease` | stays in the plan and is not read while a curve is there |

| Leg | What the curve does |
|---|---|
| `rife`, `dissolve`, `repaint`, `teleport`, `slide`, `rise` | sets the pace of the whole leg |
| a chain (`through`) | one curve over the whole chain, as its ease does. A list of curves, one per leg of the chain, is refused |
| `sheets` | sets the pace of each sheet's sweep, as its ease does: the whole leg, unless a sheet has its own `lag` or `dur` |
| `snap`, `cut`, `rewind`, `morph` | refused: these methods read no `ease` |
| `slices` | refused: its ease shapes each card's own slide, not the leg |

`margin`, `soft`, `knot_margin` and the `local` boxes work as before. A `local` box keeps its own ease, so a rest in the
leg's curve does not stop the mouth of the angel plan.

### The timeline's model

Every item of a loop's clips track has the key `curve`. It is null on a hold and on a leg whose method refuses the key.
Other flows have no such key.

```
"curve": {
  "points": [[0, 0], [0.4, 0.5], [0.6, 0.5], [1, 1]] | null,
  "change": {"target": "plan", "path": "/timeline/1/curve", "from": [[0.4, 0.5], [0.6, 0.5]] | null} | null,
  "ease_points": [[0, 0], [0.1, 0.0245], ..., [1, 1]]
}
```

| Field | Rule |
|---|---|
| `points` | the plan's curve with its two ends filled in, so the page draws it as it is; null when the leg runs on its ease |
| `change` | add `to` and post it to `work/changes`, like a handle's. `to` is the whole list, with or without the two ends; `to: null` goes back to the ease. `change` is null when the shown clip was made from another plan than the job's present one (`source.base_differs` in the model) |
| `change.from` | what the plan holds now, without added ends. Send it back untouched |
| `ease_points` | the leg's `ease` at eleven places (`u` 0, 0.1 ... 1), also while a curve is there. For drawing, and a sound start for his first edit: straight lines between the eleven stay within 0.01 of the ease in `t` |

For the page:
- The two ends do not move. A point between them moves between its neighbours: `u` strictly between theirs, `t` from the lower one's to the upper one's.
- When he first edits a leg that runs on its ease, post all the points drawn (`ease_points` with his change in them). If you post only the point he added, the rest of the leg changes from the ease to straight lines.
- A refused curve comes back as every refused change does: 400 with `refused: [{index, key, reason, code}]`, and `reason` names the point.
- 16:21: a plain change of `/timeline/<i>/method` to a method that refuses the key is answered with 400 while the leg has a curve ("a snap leg takes no curve: it reads no ease"). Use the op `set_method`: it takes the curve out and says so in its note.
- The item's words (`sub`) say `rife, curve` in place of `rife, sine` when a curve is there.

## 1. The key `curve` in `scripts/research/loop_seq.py`

Done and proved at 15:50. The script went from md5 `ff384ac597704987d024c0b32e5cdfa1` to
`5f9208a96369772d4b2eec57aeb41021`. Gate 0 (`py_compile`) passes.

Every place that reads the step's `ease`, and what the curve does there:

| Place | Curve | Why |
|---|---|---|
| `frames_rife`, `frames_dissolve`, `frames_teleport`, `frames_slide`, `frames_rise` | replaces the ease | one `t` per frame from the ease |
| `frames_chain` (`through`), `frames_repaint` | replaces the ease of the whole chain | the code runs one ease over the chain and finds the leg afterwards. One curve per leg does not fit it and is refused |
| `frames_sheets` | replaces the ease of each sheet's sweep | the ease runs over the leg, less a sheet's `lag`, or over its own `dur` |
| `frames_slices` | refused | the ease shapes each card's slide over `dur` frames; the leg's length comes from the schedule |
| `frames_morph`, `frames_snap`, `rewind`, `cut` | refused | they read no `ease` of the step |

**This differs from the brief in one point: `morph` refuses the key.** The brief lists plain `morph` legs among the places
an ease is read. `frames_morph` gets the `ease` and never uses it; transitions.py paces the morph with its own sine. The
hint of `ease` says the same since 2026-12-26. A morph leg could follow a curve only if the script replaced
`TransitionSpec.progress` of transitions.py on the object it makes, which I did not do without a word from you.

- The rules are checked for the whole plan before the first frame and before the output folder is made. The refusal is
  the script's usual one, exit 2: `FAILED: step 2: point 2 of the curve, [0.4, 0.6], does not come after ...`.
- The record: a line `render: step 1 curve [[0.0, 0.0], ...]` in the log, and `curves` in `measure.json` (the step's
  number and its points with both ends). Both appear only when a step has a curve. `plan.json` holds the key as given.
- The review page's line of a clip says `curve` in place of the ease's name for such a leg.
- `[revert: take the key out of the plan; the commit]`. Without the key, every call evaluates the same ease on the same
  number as before.

### 1.1 Proof of the default path (a2, s6)

Three sets of renders, one at a time, under `caffeinate -i`: with the untouched script, and twice after the edit. The
numbers are of the last set, made by the script as it stands (15:48 to 15:50).

| Render | mp4 md5, before and after | Seconds before, after |
|---|---|---|
| a2, `angel_a2.json` | `c302623f293eacd069218fd7518e0967` | 71.5, 60.5 |
| s6, `seasons_s6.json` | `5908af3d5300046579548848679b0cbb` | 77.2, 66.1 |
| a probe plan with one leg per method that reads an ease, and `morph`, `slices`, `snap`, `cut` (57 frames, 480 px, `crf` 0) | `c40a8f4e7263ada5a6d371d5a2df3504` | 5.7, 5.3 |

a2 runs `frames_rife` only and s6 runs `frames_sheets` only, so the third plan covers the other places I edited. For all
three renders the gif, the sheet, `plan.json`, `frames.json` without its seconds, and `measure.json` without its clock
keys and the script's md5 are equal too, with their keys in the same order.

### 1.2 Proof of the key

Drafts of the angel stills at 480 px, `crf` 0, no effects, `matte.all`, compared on the decoded clips.

| Proof | Result |
|---|---|
| a `rife` leg of 12 frames on `linear`, and on a curve through its twelve values | largest difference 0 levels in 16 frames; the two mp4 files are byte-equal |
| the same for `sine` | 0 levels, byte-equal. The `ease` beside the curve was `smooth`, so the curve won |
| control: `linear` against `sine` | up to 148 levels apart, in all 12 in-betweens |
| the probe plan of 1.1 with a curve in place of every ease it reads (11 legs, among them two `through` chains and a `repaint` through a still) | 0 levels in 57 frames; the same md5 `c40a8f4e...` |
| a rest: `[[0.4, 0.5], [0.6, 0.5]]` on 24 frames | six frames stand at `t` 0.5, and the five steps between them are 0.0 grey levels (the brief asks for under 0.3) |
| faster outside the rest | mean step 1.31, against 1.06 for the same leg on `linear` |

## 2. The schema entry

- `registry/schema.py`: `_e("transition", "curve", "json")`, after `ease`. No default, no range, no choices. The group is
  every transition's, as `ease` is; the methods that refuse the key are held by the strict check, not by the group.
- `registry/hints.py`: one row, `plan.timeline.curve`. It passes the prose test.
- `registry/affects.py`: one row, the same as `ease` has: it acts on legs and chains and shows in the step series.
- `registry/ranges.py`: no row. A list of points has no slider.

Pins moved in `tests/test_registry.py`:

| Pin | Before | After |
|---|---|---|
| schema entries, in two places | 158 | 159 |
| schema digest | `ee1a36d257a03964` | `b4adee769f811003` |
| loop hints, in `LOOP_HINT_COUNT` | 297 | 298 |
| loop hints without the two still-count chips | 295 | 296 |
| hints digest | `331d640ce01846de` | `2f020005f0fd2439` |

The stages and the rulings hold. `tests/test_loop_snapshot.py` stays green and was not touched.

## 3. The strict check of a plan change

`jobs/changes.py` holds `curve_fault(step)`, a copy of the script's function with the same words, since the studio may
import no research script. An integration test runs both on one table of 31 steps and compares the answers. The check runs
on the whole resulting plan like every other rule, so a drag, a change from the director, and a new timeline all pass it.

| Broken curve | Sentence |
|---|---|
| `[[0.4, 0.5], [0.6, 0.3]]` | point 2 of the curve, [0.6, 0.3], goes back: t may not fall below 0.5, the t of the point before it |
| `[[0.4, 0.2], [0.4, 0.6]]` | point 2 of the curve, [0.4, 0.6], does not come after the point before it: u has to rise above 0.4 |
| `[[0.5, 1.2]]` | point 1 of the curve, [0.5, 1.2], leaves the range: u and t run from 0 to 1 |
| `[[0, 0.3]]` | point 1 of the curve, [0, 0.3], moves an end of the leg: a curve starts at [0, 0] and ends at [1, 1] |
| one list per leg of a chain | a chain takes one curve over all of its legs, not a list of curves, one per leg |
| on a `snap` leg | a snap leg takes no curve: it reads no ease |

The old, looser check of a saved plan (`validate_plan`) does not read the curve. A plan saved in the strip view with a
broken one is refused by the script when it renders, with the same sentence.

## 4. The timeline's model

`views/timeline.py` adds `curve` to every step of a loop, as "Contracts as built" says. Three structure edits had to know
the key:

| Edit | What it does with a curve |
|---|---|
| `split` of a chain | cuts the curve where it reaches the still, and gives each part its own piece. The frames are shared at that `u`: 20 frames that reach the still at `u` 0.4 become 8 and 12 |
| `set_method` to a method that refuses the key | the key goes, and the note names it |
| `split` of a leg between two stills | is still refused; the sentence now says "Its curve moves the change inside the leg", where it said "Its ease" |

`tests/test_timeline.py` has one changed line for that sentence.

## 5. Tests and their mutations

`tests/test_curve.py` holds 34 unit tests, `tests/integration/test_curve_script.py` 4 against the real script in the main
venv. Every leg of the integration tests is a dissolve of two small flat pictures, so no model is loaded; the four take
about 1.5 s. One of them renders a leg on each of the seven eases and compares the `t` of its frames with `ease_points`.

I applied 28 mutations, one at a time, on a private copy without links. All 28 turned a test red, and the copy without a
mutation passed.

| Area | Mutations |
|---|---|
| the rules, studio | equal `t` refused; equal `u` taken; `t` above 1 taken; an end that is no end; `true` as a number; the check not called; the check on legs only; `morph` missing from the list |
| the model | the path of the next step; `from` with the drawn ends; a broken curve drawn; the change left on an older render; 5 lines in place of 10; one default ease for all methods; the first end added twice |
| the edits | the key kept on a refused method; the frames shared at `t`; the curve copied whole; the wrong word for `morph` |
| the tables | the schema row and the affects row taken out |
| against the script | one ease's formula; one word of a sentence; a rule taken out of the script; a wrong line between two points; the check after the folder is made; the curve not read; no `curves` in `measure.json` |

## 6. The drive through the studio's run route

At 16:07, over HTTP, on my own server on port 8461. The job is `loop_bc_curve_20261227-160714`, made from the two angel
stills with the a2 plan. I opened no browser; the page is builder BW's.

| Step | Observed |
|---|---|
| the model before | leg 1 reads `12 in-betweens (rife, sine)`, `points` null, eleven `ease_points` |
| the template posted with `[[0.4, 0.5], [0.6, 0.3]]` | 400, "point 2 of the curve, [0.6, 0.3], goes back: ..."; nothing stored |
| the template posted with `[[0.4, 0.5], [0.6, 0.5]]` | 200, one pending change; the leg reads `12 in-betweens (rife, curve)` |
| `POST work/render`, 480 px draft `c1` | `done` after 8.0 s; the record's `changes` holds the curve; the log prints the points; `measure.json` has them under `curves` |
| the model of the draft `c1` | `points` `[[0, 0], [0.4, 0.5], [0.6, 0.5], [1, 1]]`, neither stale nor another plan's |
| `POST stages/render/run` with the saved plan `job:a2_v2`, draft `c2` | `done`; the same md5 as `c1`, `63d972bddf07bf681a107e91e366761d` |
| the frames of leg 1 | `t` 0.4823, 0.5, 0.5, 0.5177 in the middle. The clip still moves there, 0.76 grey levels at the least, from the plan's breath, its sway and the mouth's own box |

The contact sheet of `c1` looks whole: 50 frames, no torn or doubled frame at sheet size.

## 7. The proposed line for `scripts/research/plans/loops/SCHEMA.md`

After the line on the eases ("Eases map frame i of N to t"):

```
- `curve` (2026-12-27; default absent) paces a leg by points in place of its `ease`: `[[0.4, 0.5], [0.6, 0.5]]`. A point is
  `[u, t]`: `u` the share of the leg's frames, `t` how far the change has come, both 0 to 1. `u` rises, `t` never falls, and
  straight lines join the points; two points with one `t` are a hold. `[0, 0]` and `[1, 1]` are added when absent, and an
  empty list is the straight line. A `through` chain takes one curve over the whole chain. On `sheets` it paces each
  sheet's sweep, as the ease does. `margin`, `soft`, `knot_margin` and the `local` boxes' own eases work as before.
  `snap`, `cut`, `rewind`, `morph` and `slices` refuse the key (exit 2, before a frame is rendered). The log prints the
  points, and `measure.json` holds them under `curves`.
```

## 8. What is NOT done

- **The page.** Nothing draws the curve yet; that is builder BW's part. The plan panel of the strip view writes its own
  words and still prints the ease's name on a leg with a curve (`web/js/plan.js:142`, a file on BW's list).
- **A `morph` leg takes no curve** (section 1). The brief named it as one that does.
- **A `local` box does not follow the curve.** On the angel plans the mouth keeps its `snap` ease while the leg rests. If
  he wants the mouth to rest too, its box has to go or needs a curve of its own.
- **SCHEMA.md** waits for the line of section 7. `loops.md` section 4 and `conventions/contracts.md` do not name the key
  either. `studio/ARCHITECTURE.md` holds test counts, and they moved.
- **His eye.** No clip with a curve was shown to him. How a rest inside a leg looks at full size is UNVERIFIED: the only
  full renders here are the two default-path proofs.
- `make -C studio acceptance` was not run, as ordered.

## 9. What the design note does not settle

| Open point | What I took |
|---|---|
| a point at `u` 0 or 1 with another `t` than the end's | refused. The brief says the ends are added "when absent" and does not say what a different end means; a leg that starts at 0.3 would jump |
| an empty list | the straight line, since both ends are implied |
| whether `points` carries the two ends | yes, for drawing; `change.from` holds the plan's own list |
| what a curve does on `sheets`, whose ease runs per sheet | the same as the ease there |
| what a split of a chain does with the curve | cuts it at the still |

## 10. Gates, md5s, pids

| Gate | Result |
|---|---|
| Gate 0, `py_compile` of `loop_seq.py` | passes |
| `make -C studio qa`, 16:07 to 16:13 | every part passed: ruff, mypy on 94 files, 1,376 unit tests, 3 import contracts, the audits, the prose check. I did not record the exit code of the whole run: my own command that stopped the drive's server also ended the shell that would have written it. Rerun one by one at 16:14, `lint`, `typecheck`, `audit` and `prose` each ended with 0 |
| `make -C studio test`, 16:14 to 16:20 | exit 0: 1,432 passed, 1 skipped (`test_fits.py`, whose preps the owner deleted), 7 acceptance tests left out |

The integrator counted 1,341 and 1,393 before my files. The 34 tests of `test_curve.py`, the 4 integration tests and one
more row of the schema's own test make up the difference.

| md5 of `loop_seq.py` | |
|---|---|
| before | `ff384ac597704987d024c0b32e5cdfa1` |
| after | `5f9208a96369772d4b2eec57aeb41021` |

Tiers: the default path and the key's frames are compared on real renders of the owner's stills (a2, s6 and drafts of the
angel pair). The rules, the model and the edits are covered by the studio's tests and one drive over HTTP. How a curve
looks is UNVERIFIED.

| Process | State |
|---|---|
| my studio server, pid 95013, with `caffeinate` 95015, port 8461 | stopped at 16:07; nothing listens on the port |
| the renders and the mutation run | ended by themselves |

No Chrome was started. The probe plans, the scripts, the logs and the renders are under
`benchmarks/runs/2026-12-27/studio/agents/bc_leg_curve/`; every number a proof rests on is quoted above. My private copies
and the mutation script are in `/private/tmp/claude-501/s/737861590267/scratchpad/bc_leg_curve/`.
