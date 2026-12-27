---
reader: the builders of 2026-12-27 and the next session, cold
shape: report
date: 2026-12-27
---
# The studio as an editor: design note of 2026-12-27

## Summary

The owner tested the studio on 2026-12-27 and called it "very complex metadata viewer and previewer". This note turns it into an editor. Decided by the main thread from his order (DECISIONS 2026-12-27, third line), not yet seen by him.

- A new view, the editor, opens by default. It holds the picture, a timeline and a right panel on one screen. The stage panels stay under "strip", unchanged.
- Every change to a result is one object, a **change**. His hand, a recipe and the director all write changes; one server path checks and applies them.
- A **chain** runs several stages on the server after one press: the first cut, and the director's rounds.
- The director (the second look, grown) returns **proposals**: lists of changes he applies and renders with one press.
- **Recipes** choose the first technique from measured signals and say why.
- **Marks** painted on photos become inputs of the plans and of the director's request.
- Clips as inputs come last and may move to the next session.

Asked of a builder: read sections 1 to 3, then your own section, then the ownership table. Research behind this note: `benchmarks/runs/2026-12-27/studio/agents/e_seams.md`, `e_recipes_pairs.md`, `e_recipes_loops.md`, `e_select_video.md`.

## Glossary

| Term | Meaning |
|---|---|
| change | one edit of one value: a plan key, a stage's knob, a director `--set` key, or a switch of technique (section 2) |
| pending | a change stored in the job's `work.json` and not yet in a run's record |
| effective | the base (the last record's knobs, the base plan) with the pending changes applied |
| proposal | a titled list of changes with a reason, written by the director or a recipe (section 5) |
| chain | a list of stage runs the server starts one after another (section 4) |
| first cut | the first draft clip of a job, made by a chain without a question |
| director | the Claude run the studio starts on his press; it judges a clip, proposes changes or writes a plan |
| recipe | a named technique with its trigger, its start values and the knobs to show first (section 6) |
| mark | a region he painted or selected on a photo, with a colour, an optional label and a meaning (section 8) |
| track, item | a row of the timeline; one bar on it (section 7) |
| leg | one transition step of a loop plan |
| draft | a render at 480 or 960 px |

## 1. Decisions

| # | Decision | Why, source |
|---|---|---|
| 1 | The editor is a fourth view beside strip, pictures and graph, and the default. Nothing leaves the strip view | "make it intuitive ... without loosing functions" (2026-12-26); the function inventory stays whole |
| 2 | One change object, one apply path on the server, strict checks there | `e_seams.md` 1.3: four flows apply a change in four ways, all in the tab |
| 3 | Pending changes live in `<job>/work.json`. A reload keeps them | measured: an unsaved loop edit and a director `--set` edit are gone after a reload |
| 4 | Logic in Python: the timeline's model, the starter plan, the checks, the recipes. The page draws and posts | no test runs the page's JavaScript |
| 5 | A full render no longer waits for the last round's grade. The refusal becomes a chip. The review page keeps its gate | his words: "i have to tediouslty rank each round this is super tiresome". Supersedes the rule of `runner/process.py:164` |
| 6 | "Keep this one" on a clip writes a picks file with one press. The grade form stays in the strip view | the same words |
| 7 | The director may run several times after one press, inside a chain, under two caps he sees on the button: rounds (default 2) and dollars per run (default 1.00) | his order: the ambiguous parts "can still be handled with ai skeptic/director"; backlog T181 |
| 8 | The director receives the settings it may change, with type, range, choices and rulings, and the recipes' fault table | `e_seams.md` 1.1: today it receives none |
| 9 | A proposal never applies itself outside a chain he started. A change that fails its check is shown as refused, never dropped silently | degrade-path rule of the reveal skill |
| 10 | Recipes trigger on measured values only, never on a fixture's name. Each threshold is shown with its number and marked provisional | "never overfit on specific pictures or flows" |
| 11 | The relation of a pair is read at 1920 px | `e_recipes_pairs.md` C: at 480 px three of 21 pairs read as unrelated |
| 12 | A file or a folder is picked through the system's file dialog, started as a subprocess on his press | his order of 2026-12-27; backlog T179 |
| 13 | New per-job files are additive. A job made before today opens unchanged; a2 and s6 reproduce | the acceptance anchors |
| 14 | `reveal.py` and `transitions.py` do not change today. A research script gains default-off flags only | `AGENTS.md` |

Cut line, written before the build: clips as inputs (section 9) move to the next session first, then the box stage of phase D. Sections 2 to 8 are today's work.

## 2. The change and the proposal

A change, as JSON:

```
{"target": "plan", "path": "/timeline/1/n", "from": 12, "to": 18}
{"target": "knob", "stage": "render", "key": "seconds", "from": 1.5, "to": 2.0}
{"target": "set",  "stage": "render", "key": "pane_becomes_view.window[1]", "from": 0.92, "to": 0.9}
{"target": "technique", "to": {"flow": "director", "recipe": "through_the_window"}}
```

| Field | Rule |
|---|---|
| `target` | `plan` (a JSON pointer into the job's base plan; loop and director plans), `knob` (a declared knob of a stage; the align fine-tune is a knob of the stage `align`), `set` (a key of the director's `--set` table), `technique` (section 6; opens a sibling job with the same inputs) |
| `from` | the value the writer saw. Apply answers 409 when the present value differs, unless the body says `force` |
| `to` | the new value; `null` removes a plan key or resets a knob to its default |
| optional | `why` (one sentence), `frames` ([first, last] of the clip where the fault shows), `mark` (a mark's id), `by` (`owner`, `director`, `recipe`), `proposal` (its id) |

The check (`jobs/changes.py`), stricter than today's `validate_plan`:
- a knob: declared for that stage, coerced by `runner/argv.py` `coerce`, inside its range and choices;
- a plan pointer of a loop plan: the key exists in `PLAN_SCHEMA` for its group, the type fits, a still index exists, the first step is a hold, an effect has its required keys (the crash of `e_recipes_loops.md`, "Found today");
- a `set` key: one of the director's writable keys, the type of its row;
- a ruled-out value warns and never refuses (`registry/rulings.py`).

A proposal:

```
{"id": "p1", "title": "Slow the first leg", "why": "Frames 14 to 22: the hand jumps 31 px in one step.",
 "changes": [ ... ], "frames": [14, 22], "expect": "The hand moves over 14 frames in place of 8.",
 "confidence": "high", "render": {"draft": 480, "steps": [1]}}
```

`render.steps` names loop steps that can be rendered alone as a preview (`e_seams.md` 1.5: one leg alone gives the same pixels when the plan has no effect). `confidence` is `high`, `medium` or `low`.

## 3. The working state and its routes

`<job>/work.json`: `{"base": {"plan": "job:<name>" | "frozen:<name>" | null}, "pending": [change, ...]}`. A later change on the same target and key replaces the earlier one. The file is rewritten whole through a `.part` file.

| Route | Does |
|---|---|
| `GET /api/jobs/<id>/work` | `{base, pending, effective: {plan, knobs: {<stage>: {...}}, set: {...}}, warnings}`; the page never merges by itself |
| `POST /api/jobs/<id>/work/changes` | body `{changes, by, proposal, force}`: checks each, stores, answers the new work view; one bad change refuses the whole body with the reason per change |
| `POST /api/jobs/<id>/work/discard` | body `{all: true}` or `{keys: [...]}` |
| `POST /api/jobs/<id>/work/render` | body `{stage, draft, steps, name}`: for a plan flow saves the effective plan under a free name (author by the changes' `by`: a new author value `director` joins `owner`, `session`, `generator`), then starts the stage with the effective knobs; answers the record |

When any run of a stage starts (the old run route included), the pending changes of that stage leave `work.json`: they are in the record now. A loop render that names a plan sets `base.plan` to it.

The job view gains two keys, `work` (the count of pending changes and the base) and `chain` (section 4). `studio/tests/test_views.py:58` pins the key set and moves with them.

## 4. The chain

`<job>/chain.json`:

```
{"id": "chain_<stamp>", "kind": "first_cut" | "improve", "state": "running" | "done" | "failed" | "cancelled",
 "cursor": 1, "caps": {"looks": 2, "usd": 1.0}, "stopped": null,
 "steps": [{"stage": "registration", "knobs": {...} | null, "choose": "<chooser name>" | null,
            "record": "<record id>" | null, "state": "waiting" | "running" | "done" | "skipped" | "failed", "note": "<why this choice>"}]}
```

| Rule | Detail |
|---|---|
| start | `POST /api/jobs/<id>/chain` body `{kind, caps}`; 409 while another chain of the job runs |
| advance | after `finalize` returns for a record the chain started (`runner/process.py` `_wait`, and `_watch_pid` after a restart); never under the state lock |
| choose | a step with `choose` calls a Python function by name (`runner/choosers.py`) with the job folder; it returns the knobs and a one-sentence note, or says stop with a reason |
| stop | a failed or cancelled record, a chooser's stop, a cap reached, or `POST .../chain/cancel`; `stopped` holds the reason in plain words |
| restart | the runner reconciles its records first; then a running chain goes on from its cursor, or ends `failed` with "the server restarted and the run was lost" |
| state | only the job folder; the page reads `chain` from the job view and draws the steps with their notes |

A chooser ships in the first wave for each flow's defaults, and the loop's starter plan moves from `js/plan.js` `starterPlan` to Python with the same output. Section 6 adds the choosers that read recipes.

## 5. The director

The second look grows; its script, its sandbox and its transcript stay (`scripts/research/second_look.py`, DECISIONS 2026-12-27 second line).

| Part | Change |
|---|---|
| request | carries, per clip, the record's knobs and the plan; the allowed targets with type, range, choices and hint (from the registry); the rulings; the recipe table and the fault table of section 6; the marks (section 8) with one overlay picture per marked photo; his words |
| clips | a draft is accepted (`jobs/grades.py:37`), so a round costs seconds of rendering |
| kinds | `look`: verdict, note and proposals. `plan`: no clip yet; the director reads the photos, the signals and the marks and writes the first plan as one proposal |
| answer | per clip the three keys of today, plus a top-level list `proposals` (section 2), at most five, the most useful first; a clip that is READY may have none |
| check | the script checks the shape; the server checks every change again (section 2) and marks a proposal `refused` with the reason when one fails |
| page | the Judge panel and the editor's right panel show each proposal as a card: title, why, each change as "key: from → to" in the words of its hint, the frames as a link that moves the playhead. Buttons: "apply and render a draft" (the one amber button of the card list), "apply only", "dismiss" |
| rounds | `improve` chain: apply the first proposal that is not refused, render a draft, look again; stop at READY, at the round cap or at the cost cap. Every round's clip stays as a candidate; the comparator shows two rounds side by side |
| cost | the child gets a budget flag when the `claude` program has one (the builder reads `claude --help`; `studio/tests/test_look.py:196` pins every flag); the cap is in the request and in the record |
| model | Opus 5.6 by default, Sonnet 5.6 as the second choice, as today |

What the director must never propose is a table in its brief, built from section 6's "never" rows and `registry/rulings.py`.

## 6. Recipes and the first cut

A recipe (`registry/recipes.py`):

```
{"id": "flow_morph", "title": "Flow morph", "flow": "pair", "when": "<plain words>", "trigger": <python predicate over signals>,
 "start": [change, ...], "show_first": ["seconds", "warp", "color"], "evidence": "<his words, date>", "provisional": ["certainty >= 0.3"]}
```

Signals come from files the stages already write: `relation/report.json` at 1920 px (class, inliers, certainty, median move), Reveal's verdict (`metrics.json`), the loop's `prep.json` and `probe.json`, the count of inputs, the marks. The pair recipes are `e_recipes_pairs.md` section F (8 rows), the loop recipes `e_recipes_loops.md` section F (8 rows); their "never propose" tables become rulings with a scope.

| Inputs | First cut, without a question | When signals do not decide |
|---|---|---|
| 2 photos, Reveal passes, class A, certainty 0.3 or more | pair flow, flow morph, 2 s (3 s when one compact region changed) | — |
| 2 photos, class A, certainty under 0.3 | the same, with a chip "partly the same scene" | the director's `plan` |
| 2 photos, class B | no preset is shown as a result. The bar asks for marks or for the director's `plan` | the director's `plan`; a directed clip needs section 8's layers |
| 2 photos, a subject repainted whole | align flow; the bar asks for the subject's outline, then the surface fit | his mark |
| 2 or more photos, "loop" chosen | registration (falls back to `reveal.py align` when `prep` loses a still, and says so), the starter plan by recipe 1 or 3, a 480 draft | the director's `plan` names the kind of change per leg |

The start screen asks what to make in three words (a transition, a loop, a before and after) and takes the files through the dialog. "Make a first cut" starts the chain. The bar shows the recipe's title, its reason with the numbers, and the other recipes that fit as chips; a press on a chip is a `technique` change.

Known defects the first cut must not hide (found on his own job of 2026-11-08): a registration that fell back to `identity` reads `done` today; the chain stops there with the reason.

## 7. The editor view and the timeline

The layout holds at 1440×900 and 1280×800 without a scroll. The picture with the comparator stands at the top of the centre column, and the timeline is docked under it. The right panel has two tabs: "properties" (the selected item's settings) and "director" (his words, the proposals, the transcript folded). The next bar stays on top with the recipe's reason. The builder draws this layout in the tab on a real job first, measures that the picture, the timeline and the step series fit both sizes, and records the numbers.

The timeline's model is built in Python (`views/timeline.py`, `GET /api/jobs/<id>/timeline?kind=<draft|full>&name=<render>`; without a render, from the effective state):

```
{"fps": 25, "frames": 50, "seconds": 2.0, "source": {"render": {"kind": "draft", "name": "..."} | null, "plan": "job:..." | null, "stale": false},
 "tracks": [
  {"id": "clips", "title": "clips", "items": [
    {"id": "t0", "kind": "hold", "a": 0, "b": 14, "label": "still 0", "sub": "hold, 14 frames", "thumb": "<url>" | null,
     "select": {"pointer": "/timeline/0", "group": "hold", "keys": []},
     "edit": {"length": {"change": {"target": "plan", "path": "/timeline/0/hold"}, "unit": "frames", "min": 1, "max": 600, "step": 1},
              "start": null, "end": null, "remove": true, "move": true}}]},
  {"id": "effects", "title": "effects", "items": [...]},
  {"id": "marks", "title": "marks", "items": [{"id": "m1", "a": 22, "b": 22, "label": "double hand", "by": "owner" | "director"}]},
  {"id": "measure", "title": "step", "series": [...], "unit": "grey levels", "lines": [{"y": 0.12, "label": "flicker max bar"}],
   "flags": [{"frame": 16, "kind": "stall" | "jump"}]}]}
```

| Flow | Items on the clips track |
|---|---|
| loop | holds, legs and chains from the plan, each with its stills' thumbnails; a leg's `length` is `n`, a hold's is `hold` |
| pair | photo A, the transition, photo B; the transition's `length` is the knob `seconds` (unit seconds) |
| director | the beats with `start` and `end` as fractions of the clip (their `--set` keys), the end effect, the generated stills as marks |
| align | one clip; `length` is the export's seconds |

`stale` is true when pending changes exist that the shown render does not hold; the timeline then draws the effective plan and dims the measure track.

Hand edits: a drag of an item's end or body computes the new number in the page and posts one change to `work/changes`. Structure edits go through `POST /api/jobs/<id>/timeline/op` with `{op, item, args}`, where `op` is one of `add_hold`, `add_leg`, `remove`, `move`, `split`, `duplicate`, `set_method`; Python computes the new plan and stores it as pending changes. A selected item fills the properties tab from `select`. "Render this part" posts `work/render` with `steps`. Keys: arrows move the playhead, space plays, `[` and `]` trim the selected item by one frame, delete removes it, Cmd-Z undoes the last pending change.

Settings in the properties tab: a number with a known range is a slider with its field. Ranges for sliders come from a new table beside the schema (`registry/ranges.py`: path or knob, min, max, step, source), so the pinned digests of `PLAN_SCHEMA` do not move. Each setting also names what it acts on (`registry/affects.py`: the item kinds, a box or point key of the same group, or the whole frame); focusing a setting highlights that item on the timeline and that box on the picture. A box or a point of a plan is drawn on the picture, never typed only.

## 8. Marks

He paints on any photo of the job, or on the shown frame, with a brush or with a selection that grows from a stroke or a click. Each colour is one thing. The same colour on photo A and photo B says "this becomes that". A colour on one photo only says "this goes away" or "this arrives". A mark may carry a meaning from a short list: becomes, stays in front, must not move, only this changes, the subject, do not cut, look here.

Stored as `<job>/marks/marks.json` (id, photo or frame, colour, label, meaning, partner, bounding box, the mask's file, the photo's sha256 and size) and one 8-bit PNG per mark at the photo's full size after EXIF. The selection runs as a subprocess of the main venv (`scripts/research/select_region.py`, classical: GrabCut from the stroke, flood fill from a click); the engine and its measured times are in `e_select_video.md`.

Consumers, from `e_recipes_pairs.md` G.3 and `e_recipes_loops.md` G:

| Meaning | Becomes |
|---|---|
| becomes (A and B) | pair: an anchor row per matched pair of marks, on the run's canvas; loop: `leg_anchors` rows; director: the `a` and `b` of a beat, the container from the mark on B |
| must not move | loop: a `--lock-window` box; pair: identity anchors round it |
| only this changes | loop: a `local` box |
| the subject, do not cut | align: `--subject`, `--keep`, as today |
| stays in front | director: `front_ids` |
| look here (on a frame of a clip) | a fault with a place in the director's request |

Every mark also goes to the director as an overlay picture and a row of JSON. A directed clip for a new pair needs a layer table. A script writes one from the marks' masks; `e_recipes_pairs.md` G.2 proved that the renderer takes it. `director_render.py` gains default-off flags for two photo paths and for single frames. The studio accepts a director plan saved in the job.

## 9. Clips as inputs (last; may move to the next session)

A clip is an input with a length, a rate and a frame count. The join takes the last frame of clip 1 and the first frame of clip 2 as the two photos of a pair job, renders the transition, and a new script joins clip 1, the transition and clip 2 at one size and rate. A sequence job holds an ordered list of stills and clips with a transition between neighbours and one timeline over all of them. Details follow `e_select_video.md` part 3.

## 10. Who owns which file

A builder edits only its own files. A shared file is edit-only: small edits at named places, never a rewrite. Nobody runs `git stash`, `checkout`, `reset` or `commit`.

| Wave | Builder | Owns | Edit-only |
|---|---|---|---|
| 1 | F1, the changes, the working state, the chain | `jobs/changes.py`, `jobs/work.py`, `runner/chain.py`, `runner/choosers.py`, `server/routes_edit.py`, `runner/process.py`, `jobs/plans.py`, `jobs/grades.py`, their tests | `server/routes.py`, `views/job.py`, `registry/schema.py` (no entry changes), `tests/test_views.py`, `tests/test_server.py` |
| 1 | F3, the timeline's model | `views/timeline.py`, `server/routes_timeline.py`, `registry/ranges.py`, `registry/affects.py`, their tests | `server/routes.py`, `tests/test_server.py` |
| 1 | F2, the editor view | `web/js/editor.js`, `web/js/timeline.js`, `web/js/changes.js`, `web/css/editor.css`, `web/css/timeline.css`, `web/index.html`, `web/js/strip.js`, `web/js/viewer.js`, `web/js/inspector.js` | `web/js/plan.js`, `web/js/director.js`, `web/js/align.js`, `web/js/next.js`, `web/js/core.js`, `tests/test_page.py`, `tests/test_server.py` (the two lists) |
| 1 | S1, the file dialog | `server/pick.py`, `web/js/pick.js`, `registry/hints_pick.py`, its test | `config.py` (the field `dialog`), `server/routes.py`, `web/index.html` |
| 1 | B2a, the knowledge | `registry/recipes.py`, `registry/faults.py`, `registry/knowledge.py`, `registry/rulings.py`, their tests | `tests/test_registry.py` |
| 1 | B3a, marks on the server | `jobs/marks.py`, `server/routes_marks.py`, `scripts/research/select_region.py`, their tests | `server/routes.py`, `runner/argv.py`, `config.py`, `studio/.importlinter` |
| 1 | B4, a directed clip for any pair | `scripts/research/marks_to_layers.py`, `scripts/research/director_render.py` and `matte_source.py` (default-off flags), `runner/argv_director.py`, `jobs/store.py`, `registry/director.py`, `server/routes_director.py`, `views/director.py` | `web/js/director.js`, `config.py`, `studio/.importlinter` |
| 2 | B1, the director | `scripts/research/second_look.py`, its briefs, `jobs/proposals.py`, `views/proposals.py`, `views/look.py`, `server/routes_proposals.py`, `web/js/look.js`, their tests | `jobs/grades.py`, `runner/chain.py`, `web/js/panels.js`, `web/js/editor.js` |
| 2 | B2b, the first cut and the start screen | `runner/first_cut.py`, `runner/choosers.py`, `web/js/home.js`, `web/js/next.js`, `registry/pair.py`, their tests | `web/index.html`, `web/js/pair.js`, `web/js/align.js`, `web/js/rail.js`, `jobs/changes.py`, `jobs/store.py` |
| 2 | B3b, marks on the page | `web/js/marks.js`, `web/css/marks.css` | `web/js/viewer.js`, `web/js/draw.js`, `web/js/editor.js`, `web/index.html` |
| 3 | B5, clips as inputs | a new flow's five files, `scripts/research/join_clips.py` | `jobs/store.py`, `media/pictures.py` |

The table's first four rows of wave 1 stand as written above; S1, B2a, B3a and B4 started in the same wave because their files are disjoint. The builders' briefs are under `benchmarks/runs/2026-12-27/studio/agents/briefs/`.

Rulings made while wave 1 worked (14:42, from builder F3's questions):
- A plan change may replace a whole list (`/timeline`, `/effects`) or the whole plan (the empty pointer); the check then runs on the whole resulting plan.
- A change that replaces a pending one moves to the end of the list; a change at a pointer drops the pending changes under it.
- A `set` change may name one index of a list (`<name>.window[0]`); the effective table merges it into the list.
- `POST /api/jobs/<id>/work/base` body `{kind, name, discard}` means "go on from this clip": the base becomes that render's plan and knobs.
- A leg is split only at a still between its ends. A speed change inside one leg needs a new default-off key in `loop_seq.py` (a curve of time points per leg); it is not built in wave 1.

A new script that the studio runs goes into `runner/argv.py` `SCRIPTS`, `config.py`, `studio/.importlinter` and `tests/conftest.py` in the same change (`e_seams.md` A.1); a missing `.importlinter` row failed the GitHub workflow on 2026-12-26.

## 11. Acceptance

| Check | Passes when |
|---|---|
| old jobs | a job made before 2026-12-27 opens in the editor and in the strip view; a2 renders to c302623f293eacd069218fd7518e0967 through the page |
| reload | a drag on the timeline survives a reload of the tab |
| apply | a proposal's change shows in the properties tab with its old value, and "apply and render a draft" ends in a new draft whose record holds the new value |
| refused | a proposal with a value out of range is shown as refused with the reason |
| first cut | a pair that no recipe was written on goes from two picked files to a draft with no typed value, and the bar names the recipe and its numbers |
| chain | a server restart in the middle of a chain ends in `done` or in `failed` with a reason, never in `running` |
| one screen | at 1440×900 and 1280×800 the picture, the timeline and the step series show without a scroll |
| marks | a brush stroke on a person gives a region in under 2 s at 960 px, and two marks of one colour give an anchor row or a `leg_anchors` row in the rendered record |
| gates | `make -C studio qa`, `make -C studio test`, the six acceptance drives, the detector at 0 on the editor at three sizes |
