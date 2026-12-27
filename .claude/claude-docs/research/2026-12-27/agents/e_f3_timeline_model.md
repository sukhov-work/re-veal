---
reader: the main thread, builders F1 and F2, then the wave 2 builders; none saw this session
shape: report
date: 2026-12-27
---
# F3: the timeline's model

The timeline's model answers for all four flows. The seven structure edits of a loop plan are stored as pending changes, and both setting tables are served. The base comes from builder F1's `jobs/work.py`; no stand-in is left. My two test files pass (151 tests). `make -C studio test` and the lint of `make -C studio qa` are NOT green on the shared tree; the reds are in other builders' files, listed under "Gates".

**This is a second writing.** `benchmarks/runs/2026-12-27/` and `benchmarks/runs/2026-11-05/` vanished from disk at about 15:21, with the first report, my probe folder and the four jobs of my drive. The source and test files of the package are intact. See "The lost folders".

| Asked of you | Where |
|---|---|
| Find out what removed the two folders before anybody starts another run | "The lost folders" |
| Decide whether a loop leg gets a speed curve inside it, which needs a new default-off key in `loop_seq.py` | "Not done" |

Glossary: a **handle** is an end of a bar that a hand can drag. The **effective state** is the job's base with the pending changes applied. The **shown render** is the one that `kind` and `name` in the query name. A **part** is a render of some steps alone.

## Contracts as built

### What moved since 14:41, the first version of this section

- `split` works on a hold and on a chain at one of its `through` stills. A plain leg has `"split": false`, and the op answers 400 with the reason (the main thread's ruling).
- `edit.go_on` and `source.go_on` hold `{"post": "/api/jobs/<id>/work/base", "body": {"kind", "name"}}` with `base_differs`, else null. They are null too for a render that no run of the job made, since that route needs its record.
- An op stores its change itself: `"stored": true`, and `"work"` is the new work view. The page posts nothing after it.
- `source.part` is `{"steps": [1], "offset": 11}` for a render of some steps alone, else null. The items stay the whole plan's, with their handles. Frame k of the shown clip stands at timeline frame `k + offset`. The marks are moved already; the measure track carries `offset` too (0 for a whole render). `offset` is null when the steps do not follow one another.
- The measure track has `dim` (true when `stale`) and `frames`, the shown render's own frame count.
- A director item has `window`, the two shares asked for, and a beat has `muted`. The bar's `a` and `b` stand where the renderer put the beat.
- 15:13: `stale` counts only the changes the clip waits for. A pending change of `probe` or `page` leaves an older render's `base_differs` and `go_on` as they are.

### GET /api/jobs/<id>/timeline?kind=<draft|full>&name=<render>

Both query keys or none. Without them the model comes from the effective state.

| Key | Holds |
|---|---|
| `flow`, `fps`, `frames`, `seconds` | the clip as drawn |
| `estimated` | true when a step's length is known only once it runs (`rewind`, `slices`) |
| `source` | `render`, `plan`, `stale`, `base_differs`, `pending` (a count), `part`, `go_on` |
| `length` | the handle of the whole clip where one knob sets it (pair, director, align); null for a loop |
| `ops` | the seven ops for a loop with a plan; empty for every other flow and with `base_differs` |
| `tracks` | `clips` (with `lanes`), `effects`, `marks`, `measure`, in this order |
| `tables` | `ranges` and `affects` of the job's flow |

| Rule | Detail |
|---|---|
| `a`, `b` | `a` is the item's first frame, `b` the frame after its last one, so `b - a` is its length. A mark has `a == b` |
| handle | `{change, value, unit, min, max, step, frames_per_unit}`. The page adds `to` to `change` and posts it to `work/changes` |
| `change.from` | the present value as F1's check compares it: null for a plan key that is absent, while `value` holds the script's default |
| `min`, `max` | where a drag ends, from `tables.ranges`; `max` is raised to the present value. The number field takes any value |
| `frames_per_unit` | how many frames one unit is: 1 for frames, `fps` for seconds, `frames - 1` for a share of the clip |
| a null handle | that end cannot be dragged |
| `edit` | also `remove`, `move` with `moves` (`left`, `right`), `split`, `duplicate`, `set_method`. On a step, all but `set_method` are found by trying the op, so a button that is offered works |
| `lane` | director bars overlap in time: the row inside the track where the bar has room |
| `stale` | a pending change of the plan, of the stage `render` or of the line-up (`registration`, `align`) is not in the shown render. The items come from the effective state |
| `base_differs` | nothing is stale, and the render was made from another plan or other knobs than the base. The items are that render's own, and every handle is null, since a change would land on the other plan |
| marks | `kind` `mark` (`by` `owner`, his note as `label`) or `generated` (`by` `plan`, a still of a keyframe chain, `est` true) |
| measure | `series[i]` is the change from frame i to i + 1. A flag is `{frame, to, kind}` with `kind` `stall` or `jump` |

| Flow | Clips track | Measure track |
|---|---|---|
| loop | `t<i>`, kind `hold`, `leg` or `chain`; effects `e<i>` on their own track | grey levels 0 to 255, the 0.3 stall bar, stalls and jumps |
| pair | `A` and `B` (kind `photo`, no frames of their own, since they are the first and the last frame), `tr` (kind `transition`) | grey 0 to 1, the 0.12 flicker max bar, the report's max and mean; no flags |
| director | `b<i>` (kind `beat`) and `end` (kind `effect`), each with `start` and `end`; a drag of the body posts both | grey levels 0 to 255; the flags are the renderer's pauses and jumps, read on the motion in px |
| align | `clip`; a completed export has no handle | grey 0 to 1; no flags |

### POST /api/jobs/<id>/timeline/op

Body `{"op", "item", "args"}`. Answer `{"changes", "item", "note", "stored", "work"}`; `item` is the id to select next, `note` a sentence for the page or null. One op is one change that replaces the whole list (`/timeline` or `/effects`), since an op moves the numbers of the steps behind it. A second op replaces the first in `pending`. To undo one op, post its change with `from` and `to` exchanged; a test does this with F1's store.

| op | item | args (`*` required) | Rule carried over from `web/js/plan.js` |
|---|---|---|---|
| `add_hold` | the step to add after; null adds at the end | `still`, `frames` | `peInsert`, `peAddHold`: after the selected step, on the still it ends on, with no `hold` key (one frame) |
| `add_leg` | the same | `to`, `n` | `peAddTr`: to the next step's still; at the end to the first step's; one still on when it would lead to itself; 8 in-betweens |
| `remove` | `t<i>`, `e<i>` | | `peRemove`: no other step changes; the last effect takes the key `effects` with it |
| `move` | `t<i>` | `dir`* | `peMove`: changes places with the neighbour and stays selected |
| `split` | `t<i>` of a hold or a chain | `at`, `still` | none. A chain's `weights`, `rife_scales` and `leg_anchors` go with their legs |
| `duplicate` | `t<i>` | | none. A copy that would lead to its own still goes where a new leg would |
| `set_method` | `t<i>` of a leg | `method`* | none. The panel leaves the old method's keys behind; here they go, and the note names them |

### The two tables

Keys: a loop plan's setting by its schema `path` (`timeline[*].n`), a stage's knob as `<stage>.<knob>` (`render.seconds`), a director `--set` row by its `hint` (`set.tr.window`).

- `ranges[key]` is `{key, min, max, step, source}`, and for the align fine-tune `by_mode: {"loose": [min, max]}`. 61 rows: loop 27, pair 5, director 20, align 9.
- `affects[key]` is `{items, region, shows}`. `region` is `"frame"`, a list of keys beside the setting that the page can draw (one box or point, or two numbers that are a point), or null. `shows` is `picture`, `timeline`, `measure`, or null for a name.

### One real example per flow, shortened

Series, keys and tables are cut; everything else is the answer as served.

**Loop: `loop_angel_20261227-141920`, full render `a2` (items t0 and t1 of 4)**

```
{"flow": "loop", "fps": 25, "frames": 50, "seconds": 2.0, "estimated": false, "source": {"render": {"kind": "full", "name": "a2"}, "plan": "frozen:angel_a2", "stale": false, "base_differs": false, "pending": 0, "part": null, "go_on": null}, "length": null, "ops": ["add_hold", "add_leg", "remove", "move", "split", "duplicate", "set_method"],
 "tracks": [
  {"id": "clips", "title": "clips", "lanes": 1, "items": [
    {"id": "t0", "kind": "hold", "a": 0, "b": 14, "lane": 0, "est": false, "label": "still 0", "sub": "hold, 14 frames", "thumb": "/api/jobs/<id>/thumb/still/0", "thumbs": ["/api/jobs/<id>/thumb/still/0"], "select": {"stage": "plan", "pointer": "/timeline/0", "group": "hold", "groups": ["hold"], "keys": []}, "edit": {"length": {"change": {"target": "plan", "path": "/timeline/0/hold", "from": 14}, "value": 14, "unit": "frames", "min": 1, "max": 30, "step": 1, "frames_per_unit": 1}, "start": null, "end": null, "remove": false, "move": false, "split": true, "duplicate": true, "set_method": false, "moves": [], "go_on": null}},
    {"id": "t1", "kind": "leg", "a": 14, "b": 26, "lane": 0, "est": false, "label": "still 0 → 1", "sub": "12 in-betweens (rife, sine)", "thumb": "/api/jobs/<id>/thumb/still/0", "thumbs": ["/api/jobs/<id>/thumb/still/0", "/api/jobs/<id>/thumb/still/1"], "select": {"stage": "plan", "pointer": "/timeline/1", "group": "rife", "groups": ["rife", "transition", "chain"], "keys": []}, "edit": {"length": {"change": {"target": "plan", "path": "/timeline/1/n", "from": 12}, "value": 12, "unit": "frames", "min": 1, "max": 135, "step": 1, "frames_per_unit": 1}, "start": null, "end": null, "remove": true, "move": true, "split": false, "duplicate": true, "set_method": true, "moves": ["right"], "go_on": null}},
  ]},
  {"id": "effects", "title": "effects", "items": [
    {"id": "e0", "kind": "effect", "a": 0, "b": 50, "lane": 0, "est": false, "label": "breath", "sub": "z 0.018 · cx 0.374 · cy 0.31", "thumb": null, "thumbs": [], "select": {"stage": "plan", "pointer": "/effects/0", "group": "effect.breath", "groups": ["effect.breath", "effect"], "keys": []}, "edit": {"length": null, "start": null, "end": null, "remove": true, "move": false, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}},
    {"id": "e1", "kind": "effect", "a": 0, "b": 50, "lane": 0, "est": false, "label": "parallax", "sub": "amp 0.014 · ref 0.15 · amp2 0.5", "thumb": null, "thumbs": [], "select": {"stage": "plan", "pointer": "/effects/1", "group": "effect.parallax", "groups": ["effect.parallax", "effect"], "keys": []}, "edit": {"length": null, "start": null, "end": null, "remove": true, "move": false, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}},
  ]},
  {"id": "marks", "title": "marks", "items": [
    {"id": "m25", "kind": "mark", "a": 25, "b": 25, "label": "acceptance test: the breath's peak", "by": "owner", "est": false, "thumb": null},
  ]},
  {"id": "measure", "title": "step", "pairwise": true, "dim": false, "frames": 50, "series": [0.77, 0.89, 0.96, "... 49 values"], "unit": "grey levels, 0 to 255", "lines": [{"y": 0.3, "label": "stall bar"}], "flags": [], "offset": 0}
 ],
 "tables": {"ranges": {"timeline[*].n": {"key": "timeline[*].n", "min": 0, "max": 135, "step": 1, "source": "e_recipes_loops.md D: default 0; 1 to 15 a leg, 36 to 110 a chain, 135 a wipe"}}, "affects": {"in": {"items": [], "region": null, "shows": null}}}}
```

**Pair: `pair_mismatch_3_20261227-142510`, full render `restart3s`**

```
{"flow": "pair", "fps": 30.0, "frames": 90, "seconds": 3.0, "estimated": false, "source": {"render": {"kind": "full", "name": "restart3s"}, "plan": null, "stale": false, "base_differs": false, "pending": 0, "part": null, "go_on": null}, "length": {"change": {"target": "knob", "stage": "render", "key": "seconds", "from": 3.0}, "value": 3.0, "unit": "seconds", "min": 0.1, "max": 10, "step": 0.1, "frames_per_unit": 30.0}, "ops": [],
 "tracks": [
  {"id": "clips", "title": "clips", "lanes": 1, "items": [
    {"id": "A", "kind": "photo", "a": 0, "b": 0, "lane": 0, "est": false, "label": "photo A", "sub": "mismatch_3_S.jpg", "thumb": "/api/jobs/<id>/thumb/raw/0", "thumbs": [], "select": {"stage": "render", "pointer": null, "group": null, "groups": [], "keys": []}, "edit": {"length": null, "start": null, "end": null, "remove": false, "move": false, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}},
    {"id": "tr", "kind": "transition", "a": 0, "b": 90, "lane": 0, "est": false, "label": "morph", "sub": "3 s, 90 frames", "thumb": null, "thumbs": ["/api/jobs/<id>/thumb/raw/0", "/api/jobs/<id>/thumb/raw/1"], "select": {"stage": "render", "pointer": null, "group": null, "groups": [], "keys": ["name", "draft", "..."]}, "edit": {"length": {"change": {"target": "knob", "stage": "render", "key": "seconds", "from": 3.0}, "value": 3.0, "unit": "seconds", "min": 0.1, "max": 10, "step": 0.1, "frames_per_unit": 30.0}, "start": null, "end": null, "remove": false, "move": false, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}},
    {"id": "B", "kind": "photo", "a": 90, "b": 90, "lane": 0, "est": false, "label": "photo B", "sub": "mismatch_3_F.jpg", "thumb": "/api/jobs/<id>/thumb/raw/1", "thumbs": [], "select": {"stage": "render", "pointer": null, "group": null, "groups": [], "keys": []}, "edit": {"length": null, "start": null, "end": null, "remove": false, "move": false, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}},
  ]},
  {"id": "effects", "title": "effects", "items": [
  ]},
  {"id": "marks", "title": "marks", "items": [
  ]},
  {"id": "measure", "title": "step", "pairwise": true, "dim": false, "frames": 90, "series": [0.0, 0.003, 0.003, "... 89 values"], "unit": "grey, 0 to 1", "lines": [{"y": 0.12, "label": "flicker max bar"}, {"y": 0.0239, "label": "flicker max"}, {"y": 0.016, "label": "flicker mean"}], "flags": [], "offset": 0}
 ],
 "tables": {"ranges": {"render.color": {"key": "render.color", "min": 0, "max": 1, "step": 0.05, "source": "e_recipes_pairs.md D.1: 0 to 1"}}, "affects": {"render.draft": {"items": [], "region": "frame", "shows": "picture"}}}}
```

**Director: `director_mismatch_3_20261227-142223`, full render `mismatch_3_r12_c1-full`**

```
{"flow": "director", "fps": 30.0, "frames": 90, "seconds": 3.0, "estimated": false, "source": {"render": {"kind": "full", "name": "mismatch_3_r12_c1-full"}, "plan": "frozen:mismatch_3_r12", "stale": false, "base_differs": false, "pending": 0, "part": null, "go_on": null}, "length": {"change": {"target": "knob", "stage": "render", "key": "seconds", "from": 3.0}, "value": 3.0, "unit": "seconds", "min": 0.1, "max": 10.0, "step": 0.1, "frames_per_unit": 30.0}, "ops": [],
 "tracks": [
  {"id": "clips", "title": "clips", "lanes": 2, "items": [
    {"id": "b0", "kind": "beat", "a": 32, "b": 87, "lane": 0, "est": false, "label": "pane_becomes_view", "sub": "keyframe_chain", "thumb": null, "thumbs": [], "select": {"stage": "render", "pointer": "/concepts/0/transforms/0", "group": null, "groups": [], "keys": ["pane_becomes_view.window", "pane_becomes_view.skip", "..."]}, "edit": {"length": null, "start": {"change": {"target": "set", "stage": "render", "key": "pane_becomes_view.window[0]", "from": 0.35}, "value": 0.35, "unit": "share of the clip", "min": 0, "max": 0.96, "step": 0.01, "frames_per_unit": 89}, "end": {"change": {"target": "set", "stage": "render", "key": "pane_becomes_view.window[1]", "from": 0.97}, "value": 0.97, "unit": "share of the clip", "min": 0.36, "max": 1, "step": 0.01, "frames_per_unit": 89}, "remove": false, "move": true, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}, "muted": false, "window": [0.35, 0.97]},
    {"id": "end", "kind": "effect", "a": 82, "b": 90, "lane": 1, "est": false, "label": "end effect", "sub": "b_luma_reveal", "thumb": null, "thumbs": [], "select": {"stage": "render", "pointer": "/concepts/0/end_effect", "group": null, "groups": [], "keys": ["end_window", "end_kind", "..."]}, "edit": {"length": null, "start": {"change": {"target": "set", "stage": "render", "key": "end_window[0]", "from": 0.92}, "value": 0.92, "unit": "share of the clip", "min": 0, "max": 0.99, "step": 0.01, "frames_per_unit": 89}, "end": {"change": {"target": "set", "stage": "render", "key": "end_window[1]", "from": 1.0}, "value": 1.0, "unit": "share of the clip", "min": 0.93, "max": 1, "step": 0.01, "frames_per_unit": 89}, "remove": false, "move": true, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}, "window": [0.92, 1.0]},
  ]},
  {"id": "effects", "title": "effects", "items": [
  ]},
  {"id": "marks", "title": "marks", "items": [
    {"id": "g0_0", "kind": "generated", "a": 53, "b": 53, "label": "r10_m3_pane.png", "by": "plan", "est": true, "thumb": "/api/jobs/<id>/file/benchmarks/runs/2026-10-17/keyframes_r10/out/r10_m3_pane.png"},
  ]},
  {"id": "measure", "title": "step", "pairwise": true, "dim": false, "frames": 90, "series": [0.106, 0.693, 1.771, "... 89 values"], "unit": "grey levels, 0 to 255", "lines": [], "flags": [{"frame": 77, "to": 80, "kind": "stall"}], "offset": 0}
 ],
 "tables": {"ranges": {"set.end_window": {"key": "set.end_window", "min": 0, "max": 1, "step": 0.01, "source": "e_recipes_pairs.md D.3: a share of the clip, accepted 0.86 to 1 and 0.92 to 1"}}, "affects": {"render.concept": {"items": ["beat", "effect"], "region": "frame", "shows": "picture"}}}}
```

**Align: `align_match_4_20261227-142554`, no render named**

```
{"flow": "align", "fps": 30, "frames": 75, "seconds": 2.5, "estimated": false, "source": {"render": null, "plan": null, "stale": false, "base_differs": false, "pending": 0, "part": null, "go_on": null}, "length": {"change": {"target": "knob", "stage": "render", "key": "seconds", "from": 2.5}, "value": 2.5, "unit": "seconds", "min": 2.5, "max": 12, "step": 0.1, "frames_per_unit": 30}, "ops": [],
 "tracks": [
  {"id": "clips", "title": "clips", "lanes": 1, "items": [
    {"id": "clip", "kind": "clip", "a": 0, "b": 75, "lane": 0, "est": false, "label": "fade, 4:5", "sub": "2.5 s, 75 frames", "thumb": "/api/jobs/<id>/thumb/raw/0", "thumbs": [], "select": {"stage": "render", "pointer": null, "group": null, "groups": [], "keys": ["name", "mode", "..."]}, "edit": {"length": {"change": {"target": "knob", "stage": "render", "key": "seconds", "from": 2.5}, "value": 2.5, "unit": "seconds", "min": 2.5, "max": 12, "step": 0.1, "frames_per_unit": 30}, "start": null, "end": null, "remove": false, "move": false, "split": false, "duplicate": false, "set_method": false, "moves": [], "go_on": null}},
  ]},
  {"id": "effects", "title": "effects", "items": [
  ]},
  {"id": "marks", "title": "marks", "items": [
  ]},
  {"id": "measure", "title": "step", "pairwise": true, "dim": false, "frames": 0, "series": [], "unit": "grey, 0 to 1", "lines": [], "flags": [], "offset": 0}
 ],
 "tables": {"ranges": {"align.dy": {"key": "align.dy", "min": -0.05, "max": 0.05, "step": 0.001, "source": "reveal.py align --help: -0.05 to 0.05, loose -0.15 to 0.15", "by_mode": {"loose": [-0.15, 0.15]}}}, "affects": {"align.dx": {"items": ["clip"], "region": "frame", "shows": "picture"}}}}
```


## The lost folders

| Time | Fact |
|---|---|
| 14:36 | I listed both folders; `2026-11-05/studio/` held about 50 jobs |
| 15:21:13 | my mutation run in `2026-12-27/studio/agents/e_f3_probe/` ended and its files were readable |
| 15:21:20 | modification time of `benchmarks/runs/` |
| 15:22:18 | my command line still finished in the tree; the next write to the report failed |
| 15:22:40 | the only local snapshot listed (`com.apple.TimeMachine.2026-12-27-152240.local`), so it is probably too late |

The cause is NOT known. 2026-11-05 is the run date of the test settings and 2026-12-27 the server's default of today, which points at a test run or a clean-up after one. At 15:21 at least three test runs were going, one of them mine (`make -C studio test`, about 15:12 to 15:21). I read every `rmtree` in `studio/src` and `studio/tests` and found none that names the real run folder. I ran no command that deletes. `git` cannot bring the folders back, since they are ignored.

Lost with them, of mine: the jobs `loop_f3angel_20261227-145659`, `pair_match_4_20261227-145728`, `director_mismatch_3_20261227-145728` and `align_match_4_20261227-145728`; the drive scripts; the mutation script; the split draft.

## What was built

| File | Holds |
|---|---|
| `studio/src/reveal_studio/views/timeline.py` | the model per flow, the ops as pure functions (`apply_op`), the store through `jobs/work.add_changes` |
| `studio/src/reveal_studio/server/routes_timeline.py` | the two routes, spliced into `FLOW_ROUTES` |
| `studio/src/reveal_studio/registry/ranges.py` | the slider ranges, each with its source |
| `studio/src/reveal_studio/registry/affects.py` | what each setting acts on, by group and by key prefix |

- `server/routes.py` and `tests/test_server.py` took one import and one spliced list each. `len(CORE)` did not move for these routes.
- The two tables ride on the timeline route. That moves no pinned set; the registry view would move one (`tests/test_views.py`, the exact key set).
- The strict check of an op is F1's `plan_problems`, and only a fault that the op adds refuses it.

Two shapes differ from the design note. The note's example has a hold's drag end at 600 frames; mine ends at 30, the longest accepted hold in the catalogue. Structure changes replace the whole list, as the brief allows.

## Tests and their mutations

`tests/test_timeline.py` and `tests/test_ranges.py` hold 151 tests, on the fake scripts and on two tracked plans of the repo. I applied 33 mutations to the present code, one at a time, on a copy (15:14 to 15:21). Every one turned a test red, and the copy without a mutation passed.

| Area | Mutations |
|---|---|
| lengths | `at += n` dropped; a rewind counted by `n`; the render's counts left out; `seconds * 30` for an export; a photo given a frame |
| handles | the path one step on; `from` filled with the default; a beat's key misspelt; `--set` ignored; the drawn window ignored; `n` for `n - 1` |
| the two states | a stale timeline drawn from the render; `base_differs` off; the renderer's own keys compared; the line-up ignored; any pending change counted; `go_on` without a record; a part's lead frame left out |
| ops | a new step before the selected one; a leg to its own still; `weights` left whole; `through` cut twice; the strict check left out; an old jump reported again; empty `effects` kept; a plain leg split |
| routes and tables | rows behind the fallbacks; the query left out; a range without its default; a stated range moved; `end_` before `end_scale`; a region `box_c`; `n` shown in the picture |

| Acceptance line of the brief | Result |
|---|---|
| angel plan: 4 items, the sum is the length, a length change moves that item only | passes on the tracked `angel_a2.json`: 14, 12, 12, 12 frames, 50 in all |
| pair: the transition's frames equal seconds times fps | passes |
| `mismatch_3_r12`, concept c1: each `start` and `end` names a key the `--set` table takes | passes against `SET_KEYS` and `set_key_problem` |
| `split`, then `remove` of one half, passes the strict check | passes for a hold and for a chain; a plain leg is refused by the ruling |
| each range names a setting, min below max, default inside | passes; the 16 ranges the registry states are compared with their rows |
| qa and test green | not on the shared tree; see "Gates" |

## Driven and observed

The loop was driven with real renders. For pair, director and align I read the model of finished jobs and posted changes; my server rendered no clip of theirs. The jobs behind these lines are lost with the folders, so nobody can look them up.

- **Every job on disk.** 134 jobs with their 306 renders gave a model without an error. For each of the 109 loop renders the items' sum equals the frame count of its `measure.json`, and so does the length arithmetic from the plan alone.
- **A defect found this way.** `loop_seq.py` writes `_ref_depth` into its copy of a plan, so the angel's a2 first read as an older render. Keys that start with an underscore are now left out of the comparison.
- **Handles against F1's check.** On every job's effective state I asked `jobs/work.refusals` about each handle, moved by one step, and about each remove, split and duplicate of a step on offer. It took all 749 and stored nothing. The removal of an effect has its own test through the store.
- **Real renders over HTTP.** A drag of leg 1 from 8 to 14 gave a stale timeline of 46 frames. Five ops followed, then `work/render` with a 480 px draft: the model of the finished draft counted 12, 14, 5, 8 and 7 frames. A part of step 1 had 15 frames at offset 11. "Go on from this clip" gave the first draft its handles back.
- **The other three flows.** `work/changes` took every handle.
- **The split measurement.** A two-still leg split into 6 and 6 in-betweens at 480 px: the first part has steps of 3.4 to 5.3 grey levels, the second 0.00 to 0.03.

I opened no browser: the page is builder F2's.

## Gates

The main thread's baseline of 14:10 to 14:50 was green. Since then the tree moves under every run, so each row carries its time.

| Run | Result |
|---|---|
| `make -k -C studio qa`, ended 15:05 | 946 passed, 6 failed; lint and mypy red |
| `make -C studio test`, ended 15:09 | 1,030 passed, 11 failed, one of them mine |
| `make -C studio test`, about 15:12 to 15:21 | 1,302 passed, 11 failed, none in my two files |
| types, audit and prose, 15:12 | mypy green; the three import contracts kept; no known vulnerability |
| lint, mypy and my two files, 15:22 | lint red with 7 lines, none in my files; mypy green on 94 files; 151 passed |

Reds of the 15:21 run, none in a file I own:

| Red | Area |
|---|---|
| `test_marks.py`, 4 tests | the marks |
| `test_server.py::test_every_route_in_the_table_is_hit` | the marks' routes are not in the test's list; my rows are |
| `test_server.py::test_the_page_and_its_assets`, `test_page.py::test_what_the_browser_keeps…`, `test_registry.py::test_every_literal_hint_key…` | the editor page |
| `test_director_flow.py::test_a_plan_saved…`, `test_server_director.py::test_every_director_route_is_hit` | the director from two photo paths |
| `test_server_pair.py::test_a_grade…` | the grade rule of decision 5: 202 where 409 was |
| lint | `jobs/marks_changes.py`, `tests/integration/test_select_region.py`, `tests/test_director_flow.py` |

The red of mine at 15:09 pinned the wording of F1's check, which had changed. The row now looks for the key's name.

Second evidence, the unit layer only: a copy of commit 89ac2fc with my files, F1's `changes.py` and `work.py`, and the modules those import. It gave 930 passed and 3 failed at 15:10: two rulings tests and the row of mine named above. I did not rerun it.

## Not done

- **A speed change inside one leg.** A plan has no key for "half of a leg", so a plain leg cannot be split into two speeds. It needs a new default-off key in `loop_seq.py`, a curve of time points per leg. The main thread decides after this wave.
- **Marks by the director.** The marks track holds his marks and the generated stills. A proposal's frames (`by` `director`) come with builder B1's answers; `_owner_marks` in `views/timeline.py` is the place to add them.
- **A refused look stays a default.** `set_method` writes no `mode`, so a new `teleport` leg takes the squeeze he refused. The ruling warns in the work view. `slide` and `sheets` legs are refused until their boxes and sheets exist.
- **The studio's documents.** `studio/ARCHITECTURE.md`, `.claude/conventions/studio.md` and `contracts.md` do not name the new modules and routes yet.
- **A cold read of this report.** No reader without this session has checked it.

## What the design note left open

| Open point | What I took |
|---|---|
| whether `b` is the last frame or the one after it | the one after it |
| how a photo of a pair stands on the track when the transition is all of the clip | a cap of no frames |
| what the timeline shows for an older clip when nothing is pending | that clip's own items, handles off (`base_differs`) |
| what a render of some steps alone shows | the whole plan, with the part's place |
| the longest drag of a director clip | 10 s, the longest clip of `transitions.py`; `director_render.py` states no limit |
| where a slider's `step` comes from | my choice; the catalogues give none |

Some ranges are narrow, since they span accepted values only: `matte.feather` runs from 0.01 to 0.02. The field beside the slider takes any value.

## Processes

| What | State |
|---|---|
| my studio server, pid 93089, port 8431, with its `caffeinate`, pid 93091 | stopped by pid, 14:58 |
| the renders of my drive and of the split measurement, two runs of `make -C studio test`, two of `qa`, two mutation runs | ended by themselves |
