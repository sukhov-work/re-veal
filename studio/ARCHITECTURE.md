# reveal-studio: architecture

This file maps the modules of reveal-studio 0.2.0 as of 2026-12-27, after phase C, its fix round and the second look that runs at once. It also covers the
data flow, the import contracts, how the settings reach the code, the test layers, and each hard constraint with the
test that holds it. It is the home of the package's counts; another document that quotes one gives its date. Every count below was read on
the tree of 2026-12-27, unless it names a commit or another day.

The design of record is `.claude/claude-docs/STUDIO.md` at the repo root (its section 13 records the package). The
package ported `scripts/research/studio.py` (phase A1; retired on 2026-11-05 once the acceptance drive passed) and
keeps its URL grammar, its JSON shapes and its job folder layout. Phase A2 (2026-11-05) added the plan schema, the
rulings, the page's variants, the probe and measure stages, the fits table, the stalls and jumps, the stability plot,
the comparator modes and the graph view (`.claude/claude-docs/research/2026-11-05/plan_editor.md`, `views_a2.md`).

## Phase B (2026-11-05)

Phase B made every layer dispatch by the job's flow and added the pair transition and director plan flows beside the
loop; all three flows are enabled. The package grew from 34 Python files and 5,450 lines (commit 4f564b5, after phase
A2) to 55 files and 11,785 lines, and to 11,875 lines after the fix round. The reports are under `.claude/claude-docs/research/2026-11-05/`, beside the design
note `b_design.md`.

| Part | What it adds | Report |
|---|---|---|
| the generalization slice | the flow table (`registry/flows.py`) and Reveal's verdict as one stage the two-photo flows share. Eight Settings paths, `jobs/rounds.open_round` and the argv dispatcher over one module per flow. One tile function per stage, each flow's route list spliced before the two fallbacks, and the page's `FLOW_UI` table | `b_slice.md` |
| the pair transition flow | seven stages over `transitions.py pair`: import (two photos linked), verdict, relation (480 px, 1 s), render (14 knobs), skeptic, page (written by the studio), grades (the picks shape) | `b_pair_build.md` |
| the director plan flow | eight stages over `director_render.py` and `director_page.py`: import (by pair name), verdict, resolve, plan (the renderer's `--set` table as data, 112 rows), render, skeptic, page (written in place), grades (the picks shape) | `b_director_build.md` |
| the loop flow | the `repaint` leg method of `loop_seq.py`, default-off, with 4 schema entries and 4 hint rows (builder L); the import chips above 6 and 10 stills (the slice) | `b_loop_build.md`, `b_slice.md` |
| the fix round (2026-11-05 22:30 to 2026-11-06 00:20) | 49 of the 50 items the review, the critique and the acceptance drive listed. The restart rule for an in-place record and for a record another server finalizes. A button inert while its request runs. The director's knobs read-only in the inspector, its next render's controls in the side column, one grade form per round, and its timeline keys | `b_fixes.md` |

## Phase C (2026-12-26)

Phase C added a fourth flow over Reveal itself, the wall stages on `wall_pairs.py`, and a new structure for the page.
Seventeen leftovers of phase B were fixed first. The package grew from 55 files and 11,875 lines to 64 files and 14,535
lines, to 14,793 lines after the fix round, and to 65 files and 15,012 lines on 2026-12-27. The reports are under `.claude/claude-docs/research/2026-12-26/`, with the design note `c_design.md`.

| Part | What it adds | Report |
|---|---|---|
| the leftovers (commit c404ac1) | a record names the server that runs it, and a page's record reads `done` only once its round exists. Free suffixes for a job id taken in the same second. The route that takes a mark off a frame, a plan's author, three plan keys of the snowman loop | `c_leftovers_build.md` |
| the align flow (commit 8d04591) | eight stages over `reveal.py align`: import, add to fixtures, align (one folder per mode), review, export, and the three wall stages below. The subject's outline and the boxes to keep are annotations of the job. `scripts/research/fixture_import.py` copies a pair into `fixtures/` | `c_align_build.md` |
| the wall stages (commit 8d04591) | the completed export, the joint measure and the skeptic's request, over `wall_pairs.py render-after` and `verify-after`. The Runner learned three stage keys: `keep`, `links` and `scratch` | `c_wall_build.md` |
| the page's structure (commit 8d04591) | the start screen, the next bar, the strip in groups, the folding inspector, the Judge panel, the starter plan, the list of keys | `c_page_build.md` |
| the align panels (commit 8d7a755) | the align flow on that page, and `draw.js`, which draws a polygon or a box on the viewer's picture | `c_align_panels.md` |
| the fix round (2026-12-26, evening) | 57 of the 59 items of the review, the critique and the main thread's rulings. The Runner names a run by its job and its record. A copied pair cannot mix with another and is copied once per job. A route for a photo's picture before any run, the spread of a fit's points, one name per match, a refused field named, the loop's boxes drawn on the picture | `c_studio_fixes.md`, `c_studio_fixes_verify.md` |
| the second look that runs at once (2026-12-27) | a shared stage `look` in no flow's list, which starts the program `claude` on a skeptic's request, the transcript in the Judge panel, `views/look.py` and `look.js` | `c_second_look.md` |

## Module map

All modules sit under `src/reveal_studio/`. "Imports" lists the package's own modules only, as their import lines name
them on 2026-12-27.

| Module | Owns | Imports |
|---|---|---|
| `__init__` | `__version__` ("0.2.0") | nothing |
| `__main__` | `python -m reveal_studio` | `cli` |
| `cli` | the `serve`, `requests` and `check` commands; since phase B `check` also prints `flow_rows`: the md5s of the pair's and the director's four scripts and the counts of the director plans, the fixture pairs, the layer tables and the mattes. Since phase C it also prints the rows of the fixture copy and of `wall_pairs.py`, and since 2026-12-27 those of the second look and of the `claude` program | the root package, `config`, `fs`, `jobs.store`, `runner.argv`, `runner.argv_common`, `runner.lock`, `server.app`, `views.models` |
| `config` | `Settings` (frozen; since phase B it adds `transitions`, `reveal`, `director_render`, `director_page`, `director_plans`, `fixtures`, `layers_dir`, `mattes_dir`; since phase C also `fixture_import` and `wall_pairs`; since 2026-12-27 `second_look` and `claude`, the one path outside the root), `resolve_settings`, `ConfigError` | the root package, for `__version__` |
| `errors` | `StudioError(msg, code, extra)` | nothing |
| `fs` | file md5 and sha256, JSON read and atomic write, `rel`, `inside`, `tail_lines`, `stamp`, `now_iso`, `log` | nothing |
| `registry.entries` | `K` (a knob, of type `int float str bool list plan object`), `H` (a hint) and `merge_hints` (a key in two hint tables fails the import); every flow and hints module imports them from here | nothing |
| `registry.flows` | `ALL_FLOWS` (loop, pair, director, align), `FLOWS` (the enabled ones: all four), `STAGE_NAMES` (the union of the stage names in flow order, then the shared stages no flow lists: 18), `flow_def`, `stage_def` (the flow's own stage, else a shared one), `stage_order`, `identity_of` | `errors`, `registry.align`, `registry.common`, `registry.director`, `registry.loop`, `registry.pair` |
| `registry.common` | `VERDICT_STAGE` and `COMMON_STAGES`: Reveal's verdict, the optional branch under the import that the pair and director flows share; its name is reserved in every flow. Its identity files are the two stills since phase C, because `metrics.json` holds a random id. Since 2026-12-27 `LOOK_STAGE`, the second look by Claude (knobs `request` and `model`), and `OFF_STRIP`, the table of shared stages no flow lists | `registry.entries` |
| `registry.loop` | `LOOP_STAGES`, `FLOW`, `STAGE_ORDER`: the loop flow's 10 stages with their knobs (import, registration, readers, probe, plan, render, measure, skeptic, page, grades). Probe and measure are branch stages with `parent`, `branch` and `stale_after`. A script stage names its `script` and its `identity` files | `registry.entries` |
| `registry.pair` | the pair flow's 7 stages (import, verdict, relation, render, skeptic, page, grades), the render's 14 knobs with the 5 ranges `TransitionSpec.clamp` states, `PRESETS` (7), `RELATION_LONG` (480), `RELATION_SECONDS`, `RESERVED_NAMES` (12 folder names a pair may not take), the candidate spec | `registry.common`, `registry.entries` |
| `registry.director` | the director flow's 8 stages (import, verdict, resolve, plan, render, skeptic, page, grades). `SET_KEYS` is the renderer's `--set` table as data, 112 rows: table A 26 top-level keys, B 18 sky keys, C 60 transform keys, D 8 read-only keys that change no frame. Also `set_key_problem` and the candidate spec | `registry.common`, `registry.entries` |
| `registry.align` (phase C) | the align flow's 8 stages: import, import_fixture ("add to fixtures", a branch under the import), align, review, render ("export"), finish ("completed export"), measure ("joint measure", a branch under it) and skeptic. The seven fine-tune knobs carry `group` and `range_by_mode`, and are unset by default. `REFUSALS` holds the beginnings of the five sentences that mean "this pair does not fit". `BARS` is what each mode asks of a fit, and `MATCH_NAMES` the page's name for it (strict, loose, surface). The export's `frame` defaults to `after`. The candidate spec has `review: False` and a second reader, `also`, for the completed exports | `registry.entries` |
| `registry.hints` | `LOOP_HINTS`, the loop's 297 rows, and `HINTS`, which merges the five tables into the one the page and the tests read: 721 rows on 2026-12-27 (559 after phase B, 711 at commit 8d7a755, 714 after the fix round) | `registry.entries`, `registry.hints_align`, `registry.hints_director`, `registry.hints_pair`, `registry.hints_shell` |
| `registry.hints_pair` | the pair flow's 67 hint rows: `control.pair_` 22, `report.` 32, `relation.` 6, `verdict.` 7 | `registry.entries` |
| `registry.hints_director` | the director flow's 195 hint rows (196 until the fix round of phase C): `control.director_` 26, `director.` 13, `resolve.` 9, `anchors.` 9, `info.` 26, `set.` 112 (built from `SET_KEYS`). The fix round added 4 `director.` rows, among them `director.plans` and `director.set_group` | `registry.director`, `registry.entries` |
| `registry.hints_align` (phase C) | the align flow's 118 rows: the knobs, the controls, the drawing, the chips and the measures | `registry.align`, `registry.entries` |
| `registry.hints_shell` (phase C) | the 44 rows of what every flow shares since the restructure: the start screen, the rail, the next bar, the folding inspector, the second look | `registry.entries` |
| `registry.schema` | `PLAN_SCHEMA`: 158 entries in 22 groups, the last three (`rife_scale`, `rife_scales`, `leg_anchors`, with the type `json`) since 2026-12-26, each with path, type, default with its source, range, choices and hint key. The plan grammar's lists (`METHODS` holds 12), `ID_RE`, `NAME_RE` (60 characters since phase B), `ID_RE` (90 since phase C's fix round), and `validate_plan`, which reads its choices from the schema | `errors` |
| `registry.rulings` | `RULINGS` (7 rows `{knob, value, since, why, source}`, each citing a DECISIONS line or a playbook section) and the matching of a plan or a stage's knobs against them (a warning, never a refusal) | `registry.flows` (for `STAGE_NAMES`), `registry.schema` |
| `jobs.store` | `studio_dir`, `job_dirs`, `find_job`, `load_job`, `job_root`, `prep_dir`, `list_stills`, `fixture_photos`, `director_plans_of`. `create_job` refuses a disabled flow, then calls the flow's creator: `create_loop_job`, `adopt_loop_job`, `create_pair_job` (a fixture pair or two photos, for the pair and the align flow; a name in the flow's `RESERVED_NAMES` is a 400) or `create_director_job` (a pair that a director plan names). An id taken in the same second gets a suffix (`_job_dir`) | `config`, `errors`, `fs`, `registry.align`, `registry.flows`, `registry.pair`, `registry.schema`; `jobs.candidates` inside `adopt_loop_job` |
| `jobs.records` | `records`, `record_dir`, `outputs_of`, `progress_of`, `command_line` (every argument a shell would read otherwise is quoted), `link_line` (the links a run needs, before its command), `elapsed_of` (the seconds a record has run, for the rail's running entries), `record_detail` (the pure part of `record_view`) | `config`, `errors`, `fs`, `registry.schema` |
| `jobs.candidates` | `candidates` (by flow), `loop_candidates` (the loop's renders, read from `measure.json`), `spec_candidates` (another flow's renders, read by the spec in its registry entry and by that spec's `also`; `review: False` leaves the review state off), `cached_md5` (an mp4's md5 kept under `cache/md5/`), `candidate`, `verdicts`, `rounds`, `requests_of` (each request with its age, and `superseded` when a later answered one covers it) | `config`, `errors`, `fs`, `jobs.records`, `jobs.store`, `registry.flows`, `registry.schema` |
| `jobs.plans` | `frozen_dir` (the loop's `scripts/research/plans/loops/`, the director's `scripts/research/plans/`), `resolve_plan` and `save_plan` by the job's flow (`author` is owner, session or generator), `validate_director_plan`, `plans_of`, `frozen_plans`, `run_warnings`, `plan_diff` | `config`, `errors`, `fs`, `registry.rulings`, `registry.schema` |
| `jobs.rounds` | `open_round`, the one way a round opens: `page.md5` beside the page, a copy of the page under `rounds/<n>/` and `round.json` with the id of the record that wrote the page | `fs`, `jobs.candidates` |
| `jobs.grades` | `write_request` (for a director job the answer's shape adds `look` and `faults`; an align job's skeptic is asked about completed exports only), `write_import_request` (the request for a copied pair's catalogue row, one per pair), `check_picks`, `save_picks` (`picks/<flow>_picks_<stamp>.json` after the shape check), `save_grade`, `mark_frame`, `unmark_frame`, `owner_frames` | `config`, `errors`, `fs`, `jobs.candidates`, `registry.schema` |
| `jobs.annotations` (phase C) | `annotations.json`: `load` (each shape with `stale`), `save` (the whole list, after a check of every one), `subject`, `polygon_arg`, `inside` (the even-odd rule) | `errors`, `fs`, `registry.schema` |
| `runner.argv` | `ScriptFlags`, `probe_script_flags`, `coerce` (null or an empty text means unset for a knob whose default is null; a value outside a knob's choices is a 400), `as_object`, `as_list`, `SCRIPTS` (the 8 Settings keys a stage's `script` may name), `script_rel`, `builder_of`. `flags_of`: an object knob gives one `--set k=<json>` per key, keys sorted. `argv_for` dispatches: a shared stage goes to `runner.argv_common`, any other stage to its job's flow module | `config`, `errors`, `fs`; inside `builder_of`, `runner.argv_common` and the four flow modules (each of them imports this module) |
| `runner.argv_common` | `argv_verdict`: `reveal.py align A B --out <job>/verdict.part` on the job's two linked photos. Since 2026-12-27 `argv_look` (404 without the request, 409 when it is answered or no `claude` is there) and `no_claude`, why no run can start | `config`, `errors`, `fs`, `runner.argv` |
| `runner.argv_loop` | the loop's argv, one function per `loop_seq.py` stage (registration, readers, probe, render, measure, page), moved verbatim from `runner.argv` by the slice | `config`, `errors`, `fs`, `jobs.candidates`, `jobs.plans`, `jobs.store`, `registry.schema`, `runner.argv` |
| `runner.argv_pair` | `argv_relation` (480 px and 1 s into `<job>/relation.part`), `argv_render` (one `--max-long`: the `draft` knob when above 0, else `max_long`), `render_name`, `photos` | `config`, `errors`, `fs`, `jobs.store`, `registry.pair`, `registry.schema`, `runner.argv` |
| `runner.argv_director` | `argv_resolve` (into `<job>/resolve/<stamp>`), `argv_render` (into `<job>/run/<stem>_<concept>[-<tag>]`, a draft into `<job>/drafts/`) and `argv_page` (`director_page.py <job>/run …`, written in place). The checks before a script starts: the concept against the plan, `check_set` (a `--set` key that reaches no frame is a 400), and fewer than 3 frames | `config`, `errors`, `fs`, `jobs.candidates`, `jobs.plans`, `jobs.store`, `registry.director`, `registry.schema`, `runner.argv` |
| `runner.argv_align` (phase C) | `argv_align`, `argv_render`, `argv_import_fixture`, `argv_finish`, `argv_measure`. `reviewed` finds the last finished alignment of a mode, whose fine-tune values and outline an export repeats. `surface_fit` and `fit_changed` hold the refusals (409) of the wall stages, and `_fit_is_free` that of a surface alignment while one of them reads its fit; `_window` checks a 4:5 window before the script starts | `config`, `errors`, `fs`, `jobs.annotations`, `jobs.candidates`, `jobs.records`, `jobs.store`, `registry.align`, `registry.schema`, `runner.argv` |
| `runner.process` | `Runner`: `start_stage`, `finalize`, `after_done` (a page opens its round, a copied pair writes its request; both before the record reads `done`), `pid_alive`, `reconcile`, `reconcile_all`, `cancel`. Its children and the records it watches are keyed by the job's folder and the record. `script_of`: the script is the record's own `argv[1]`. The in-place rule: a stage whose `.part` path equals its final path keeps the previous file as `<record>/previous_<name>`. Since 2026-12-26 a record names its server (`server_pid`, `server_started`): `_owned_elsewhere` leaves it to that server while it lives, `_claim` takes it over under a lock once it is gone. A stage's `keep` forbids overwriting its output, `link_inputs` puts the files of `links` into the work folder, and `drop_work` takes them and `scratch` out again | `config`, `errors`, `fs`, `jobs.candidates`, `jobs.grades`, `jobs.plans`, `jobs.records`, `jobs.rounds`, `jobs.store`, `registry.flows`, `runner.argv` |
| `runner.lock` | `take_lock`, `LockHeld` (the handle stays open for the server's life; `serve` closes it, which releases the lock) | `config`, `errors`, `fs` |
| `media.pictures` | `jpeg_thumb`, `frames_dir` (one decode lock per render; it decodes the candidate's `mp4`), `thumb_path` (since phase B also a director job's latest resolve canvas), `photo_picture` (an original at 1,400 px at most, kept under `cache/photos/`, with the whole photo's size), `DECODE_LOCKS`; cv2 is imported inside its functions | `config`, `errors`, `fs`, `jobs.candidates`, `jobs.store` |
| `media.pair` | `step_series`: the step series of a pair's decoded `transition.mp4` (the mean grey difference between neighbouring frames on a 480 px proxy) with the decode's frame count, size, rate and darkest frame, cached under `cache/steps/` by the mp4's md5 | `fs` |
| `media.overlays` | `overlay_png` (a director job's four overlays `base`, `elements`, `disparity`, `matte_<id>`, cached under `cache/overlays/`), `step_series` (a director render's decoded steps), `photo_of`, `table_dir`, `matte_dir`, the colours of the 22 element groups | `config`, `errors`, `fs`, `media.pictures` |
| `media.align` (phase C) | `picture_size` (a JPEG's or a PNG's size from its header), `mask_overlay` (the tool's change mask as a transparent PNG at the preview's size), `cut_picture` and `cut_size` (a completed export's still cut to one of its three views, 1,400 px long or at full size) | `errors` |
| `views.base` | `TileContext` (the lazy reads a tile function takes), `base_tile`, `mark_stale` (the stale rule over a flow's tiles), `attempt_note` (a failed or cancelled attempt beside a done tile), `done_wall` (the wall time of the newest finished run). Also `is_draft` (a draft is no upstream of the page), `render_fps`, `file_url`, and `base_render_view` (the frames, the mp4 URL, `fps`, `frames_tags`). Since the fix round, `skeptic_state`: a two-photo skeptic tile reads waiting, answered, or "answered (0 verdicts)" | `config`, `fs`, `jobs.candidates`, `jobs.grades`, `jobs.plans`, `jobs.records`, `jobs.store`, `media.pictures`, `registry.schema` |
| `views.job` | `stage_views`: each stage's base tile, then its flow's tile function, then `mark_stale`. `graph_view` (ports and file edges from the records), `job_view` (the keys every flow shares, `look` among them since 2026-12-27, plus the flow's `extras`), `record_view`. `job_row(settings, d, runner=None)` reconciles a running record whose process is gone through the Runner; `running_entry` gives the rail `{id, stage, name, elapsed_s, progress}` | `config`, `fs`, `jobs.candidates`, `jobs.grades`, `jobs.plans`, `jobs.records`, `jobs.store`, `registry.common`, `registry.flows`, `runner.process`, `views.align`, `views.base`, `views.director`, `views.look`, `views.measures`, `views.pair`, `views.tiles_loop` |
| `views.tiles_loop` | the loop's tile functions (`TILES`, one per stage), `prep_summary` (with `fits`, `windows`, `windows_jpg`), `readers_summary`, `readers_moved` (the folder a later registration moved), `still_count_warnings` (the chips above 6 and 10 stills), `extras` (the loop's frozen plans) | `config`, `fs`, `jobs.candidates`, `jobs.plans`, `jobs.store`, `views.base`, `views.fits`, `views.measures` |
| `views.pair` | the pair's tiles (`TILES`), `extras` (`relation`, `verdict`), `relation_view`, `relation_frames`, `verdict_view`, `fixture_pairs`, `bars` (the report's numbers against their recorded bars), `render_view`, and `build_pair_page`: the page the studio writes (`index.html`, `page_A.jpg`, `page_B.jpg`) with a builtin page record | `config`, `errors`, `fs`, `jobs.candidates`, `jobs.records`, `jobs.rounds`, `jobs.store`, `media.pair`, `media.pictures`, `registry.pair`, `registry.schema`, `runner.argv`, `views.base` |
| `views.director` | the director's tiles (`TILES`); `extras` (`director`, `resolve`, `verdict`, and this pair's plans as `frozen_plans`); `pairs_view`, `map_knob`, `last_round`, `render_view`. `plan_view`: the concept's knob map in both name forms, the `--set` rows with this concept's defaults and conditions, the beats as bars, and the last round's knobs for the button | `config`, `errors`, `fs`, `jobs.candidates`, `jobs.plans`, `jobs.records`, `jobs.store`, `media.overlays`, `registry.director`, `views.base` |
| `views.align` (phase C) | the align flow's tiles (`TILES`); `align_view` with one run per mode, the inlier map's numbers and their `spread`, the pictures, the photos before any run, the bars, the exports and the copied pair; `SPREAD_FLOOR` (0.15, provisional); `chip_of`, which tells `refused`, `failed` and "below the bar" apart; `render_view` | `config`, `fs`, `jobs.annotations`, `jobs.candidates`, `jobs.records`, `jobs.store`, `media.align`, `media.pair`, `media.pictures`, `registry.align`, `registry.flows`, `runner.argv_align`, `views.base`, `views.finish` |
| `views.finish` (phase C) | the completed exports: `completed_exports` (one row per export with its three views, chips, files and measures), `measures` (a reading of the control is its median less the measure's own), `view_rects`, `clip_decodes` | `config`, `fs`, `jobs.candidates`, `jobs.store`, `media.align`, `media.pair`, `runner.argv_align` |
| `views.render` | `render_view` by flow (`RENDER_VIEWS`): the loop's `loop_render_view` (with `measures`, `stability`, `stalls_and_jumps`, `frame_kinds`), the pair's, the director's and the align flow's from their own modules; `frame_tag`; every render view carries `fps` | `config`, `fs`, `jobs.candidates`, `jobs.grades`, `jobs.records`, `media.pictures`, `views.align`, `views.base`, `views.director`, `views.measures`, `views.pair` |
| `views.fits` | `fits_summary`: `prep.json`'s named windows under each fit (`all far chain ecc final`) as the registration panel's table | `fs` |
| `views.measures` | `frame_kinds` (a repaint frame reads as a blend since the repaint leg), `measure_runs`, `latest_stability`, `probe_view`. `stalls_and_jumps` applies the playbook's bars: a stall is two or more steps below 0.3 while motion is open; a jump reaches 0.3 and exceeds 3× its neighbours' mean, outside a cut or a snap | `config`, `fs`, `jobs.records`, `jobs.store` |
| `views.look` (2026-12-27) | the job view's key `look`: `off`, why no run can start, and `runs`, the newest run of each request with its state and the transcript's last line. The page reads the whole transcript from the file route by byte ranges | `config`, `fs`, `jobs.records`, `runner.argv_common` |
| `views.models` | `models_view` (the models, and since phase B the layer tables and the mattes with their counts from `director_inputs`), `open_requests`, `registry_view` (the enabled flows, `stage_order` as the union of the stage names, the hints, `plan_schema`, `rulings`, the frozen plans, and `shared`, the stages no flow lists). `open_requests` leaves a superseded request out and says `looking` when a run works on one | `config`, `fs`, `jobs.candidates`, `jobs.plans`, `jobs.records`, `jobs.store`, `registry.common`, `registry.flows`, `registry.hints`, `registry.rulings`, `registry.schema`, `runner.argv` |
| `views.page` | `build_page`: the review gate over the listed candidates (`variants`), then the page stage's record, or for a builtin page stage the writer in `BUILTIN_PAGES` (the pair's); `page_variants` | `errors`, `fs`, `jobs.candidates`, `registry.flows`, `runner.argv`, `runner.process`, `views.pair` |
| `server.app` | `App` (the settings, the probed flags, the Runner, the enabled flows), `StudioServer` (bound to 127.0.0.1), `serve` | `config`, `fs`, `jobs.store`, `registry.flows`, `runner.argv`, `runner.lock`, `runner.process`, `server.handler` |
| `server.handler` | `Handler`: the Host check, the body rules, `_file` with Range, `_safe_file`, and 405 as JSON for PUT, DELETE and PATCH; `read_only_file` (the file route's read-only bases) | the root package, `config`, `errors`, `fs`, `jobs.store`, `server.routes`; `server.app` for type checking only |
| `server.route` | `Route`, `_r`, `JOB`, `RouteFn`: the row every route list is built from | `fs`; `server.handler` for type checking only |
| `server.routes` | `CORE` (the 28 rows every flow shares, the two fallbacks among them), `ROUTES` (42 rows: `CORE`'s 26 other rows, the pair's 4, the director's 5, the align flow's 5, then the 2 fallbacks), `match`, `dispatch`, `WEB_DIR` | `errors`, `fs`, `jobs.candidates`, `jobs.grades`, `jobs.plans`, `jobs.records`, `jobs.store`, `media.pictures`, `registry.flows`, `server.route`, `server.routes_align`, `server.routes_director`, `server.routes_pair`, `views.job`, `views.models`, `views.page`, `views.render`; `server.handler` for type checking only |
| `server.routes_pair` | the pair's 4 rows: `GET /api/fixtures`, `GET /api/jobs/<id>/relation`, `…/relation/frame/<i>`, `…/verdict` | `errors`, `fs`, `jobs.store`, `server.route`, `views.pair`; `server.handler` for type checking only |
| `server.routes_director` | the director's 5 rows: `GET /api/pairs`, `GET /api/plans/director/<stem>`, `GET /api/jobs/<id>/director/plans/<name>`, `…/overlay/(A\|B)/<kind>.png`, `…/thumb/canvas/(A\|B)` | `errors`, `fs`, `jobs.store`, `media.overlays`, `media.pictures`, `server.route`, `views.director`; `server.handler` for type checking only |
| `server.routes_align` (phase C) | the align flow's 5 rows: `GET /api/jobs/<id>/align`, `…/align/mask/<mode>.png`, `…/align/cut/<export>/<full\|real\|4x5>/<fit\|large>/<after.jpg\|before.jpg\|filled.png>`, `GET` and `POST /api/jobs/<id>/annotations` | `errors`, `fs`, `jobs.annotations`, `jobs.candidates`, `jobs.store`, `media.align`, `registry.align`, `server.route`, `views.align`, `views.finish`; `server.handler` for type checking only |
| `web/` | `index.html`, 8 style sheets under `css/` and 16 classic scripts under `js/` that share one global `S`; the next section describes them | — |

## The page (since 2026-12-26)

`index.html` holds the rail, the start screen, the job's head, the strip, the graph, the next bar, the panel, the
inspector and the list of keys. The style sheets load in this order: `studio`, `shell`, `plan`, `viewer`, `graph`,
`pair`, `director`, `align`. `shell.css` holds the structure of 2026-12-26.

The scripts load in this order, each in strict mode:

| Script | Holds |
|---|---|
| `core.js` | `S`, `api`, the chips and their words, the hints popover, the focus kept across a rebuild, `busy(btn, fn)` and the table `FLOW_UI` |
| `rail.js` | the rail: new, running, waiting for Claude, the jobs grouped by scene with a filter, the models; the loop's form |
| `strip.js` | `openJob`, the stage a job lands on, the strip in its two sizes (`compactStrip`, `largeStrip`), the switch to the graph |
| `panels.js` | the stage panels of the loop, and `judgePanel`, the one panel of the skeptic, the page and the grades |
| `plan.js` | the loop's plan editor (bars, schema forms, undo, "% faster", the JSON tab) and `starterPlan` |
| `viewer.js` | the comparator (single, wipe, A/B, onion, difference at fit, 1:1, 2×), the scrubber and the plots |
| `inspector.js` | the three folding parts: settings, numbers, record |
| `graph.js` | the graph view |
| `next.js` | the next bar: `barRow`, the checks before a run or a save, `startRun`, the review rows, the loop's rows |
| `look.js` | the second look: the press that writes the request and starts the run, the bar's rows, the transcript, the requests with their second try |
| `home.js` | the start screen, its forms, the recent paths, the list of keys |
| `pair.js`, `director.js` | the panels, forms and plots of those two flows |
| `draw.js` | one shape at a time on the viewer's picture, a polygon or a box, by mouse, by keyboard or as typed corners |
| `align.js` | the align flow's panels, its bar rows and its form |
| `boot.js` | starts the page |

Each script that draws for a flow registers its entries with `flowEntry(<flow>)`: the loop's come from `rail.js`,
`panels.js`, `plan.js`, `viewer.js`, `inspector.js`, `graph.js` and `next.js`, the others from their own file. The
comment above `FLOW_UI` in `core.js` explains all 33 keys, and a test compares it with the entries. By purpose they are:

| Purpose | Keys |
|---|---|
| the start screen and the rail | `newJob` (opens the form), `start` (`order`, `title`, `takes`, `word`, `paths`), `stands` (where a job stands, from its own view), `inputsWord` |
| the strip and the bar | `groups` (each stage without a parent stands in one group), `next` (a pure function of the job view and of what the page holds), `acts` (the open stage's own buttons), `shows` (leaves a stage out until the job has a use for it), `runIds`, `baseName` |
| the panels | `panels` (one function per stage), `wire`, `wireSide`, `review` (the request, page and grade calls), `candRow`, `candActs`, `candList` |
| the viewer | `hosts` (the stages that show it), `sources`, `side`, `over` (what lies on the picture), `axis`, `plots`, `skepticPlaceholder` |
| the inspector | `settings`, `wireSettings`, `brief` (the settings in a few words, on a narrow window), `main` (the knobs before "more settings"), `runKnobs`, `measures`, `numbers`, `record` |
| the graph | `graph` (`hosts`, `cost`) |

The browser keeps some choices of its own; none of them is job state. In `localStorage`: `studio_view` (strip, large
or graph), `studio_job` (the marked row), `studio_recent` (five paths per flow) and `studio_goon` (the rows answered
with "go on"). The button "forget these" on the start screen clears
the last two. In `sessionStorage`: `studio_open`, so a reload of the same tab reopens the job on its stage. A new tab
opens the last job on its next step (his word of 2026-11-04); the start screen meets a browser that never opened one.

## Data flow

1. `Handler` checks the Host header, then for a POST the body rules, then calls `routes.dispatch`. The first row
   of `ROUTES` whose method and regex match answers: the shared rows first, then the pair's, the director's and the
   align flow's, then the two fallbacks. A job route calls `load_job` first.
2. `POST /api/jobs/<id>/stages/<name>/run` calls `Runner.start_stage`. The gates run first: the round gate for a
   full render and the busy rule for a registration. `argv_for` builds the argv through the stage's module (the table
   below), and the record is written as `running`.
3. The child is `<root>/.venv/bin/python` with one of eight scripts as `argv[1]`, named by the stage's `script` key. It
   runs in its own session with the repo root as its working folder and its output in the record's `log.txt`. The
   record's `script_md5` is the md5 of that `argv[1]`.
4. When the child exits, `finalize` writes the terminal state. Exit 0 with the stage's terminal file renames the
   `.part` path and writes the `done` marker. Since 2026-12-26 `after_done` runs next, and only then does the record
   read `done`; the md5s of the outputs follow. Exit 2 with a `FAILED:` line is
   `refused`, and since the fix round a refusal removes its `.part` folder; any other exit is `failed` with the log's
   last line.
5. A stage written in place (since 2026-11-05, commit 9c78b83; as of that day the director's page) has a `.part` path equal to
   its final path. `start_stage` copies the existing file to `<record>/previous_<name>` before the child runs, the
   record carries `in_place` and `previous`, and `finalize` renames nothing. After a restart such a record is `done`
   when its file is newer than the record's start, and a page then opens its round; an older file leaves it `lost`.
   The fix round changed this on 2026-11-06 (`_written_since`; the Fable review's finding F5): before, a restart
   always marked such a record `lost`.
6. A finished page opens a round through `jobs.rounds.open_round`: `page.md5` beside the page, a copy of the page
   under `rounds/<n>/`, and `round.json` with the id of the page's record. The Runner's `after_done` calls it for a
   page record (`loop_seq.py page`, `director_page.py`). The pair's page has no script: `views.page.build_page` runs
   the review gate, then `views.pair.build_pair_page` writes the page, a builtin page record and the round.
7. `GET /api/jobs/<id>` returns `job_view`. Its `stage_views` reconciles every record, then reads the job from disk.
   The page polls every 1 s while a stage runs and every 5 s otherwise.
8. `serve` calls `reconcile_all` at start. Since 2026-12-26 a record names the server that runs it by its pid and its
   start time (`server_pid`, `server_started`). Another server leaves it alone while that one lives. Once it is gone,
   one server claims the record under a lock on its folder. A record whose child still runs is then watched; a gone one
   is finished from its files, an output already renamed included, or marked `lost`. A record without the two keys
   (made before that day) follows the rules of 2026-11-06 (`Runner._finished_elsewhere`).

The argv by flow (`runner/argv_*.py`; the paths are repo-relative and `A`, `B` are the job's links under
`raw/<pair>/`):

| Flow | Stage | `argv[1]` and its arguments |
|---|---|---|
| loop | registration, readers, probe, render, measure, page | `scripts/research/loop_seq.py <command> … --out <path>.part` |
| pair, director | verdict (the shared branch) | `reveal.py align A B --out <job>/verdict.part` |
| pair | relation | `transitions.py pair A B --out <job>/relation.part --max-long 480 --seconds 1` |
| pair | render | `transitions.py pair A B --out <job>/<pair>/<name>.part --max-long N` and the knobs' flags; a draft (`draft` above 0) goes under `drafts/<pair>/` |
| director | resolve | `scripts/research/director_render.py PLAN <job>/resolve/<stamp>.part --resolve-only --concept C --max-long N [--set k=<json> …] --layers-dir L --mattes-dir M` |
| director | render | `scripts/research/director_render.py PLAN <out>.part --concept C --max-long N --seconds S --fps F [--set k=<json> …] --progress --layers-dir L --mattes-dir M`; a full render under `<job>/run/<stem>_<concept>[-<tag>]`, a draft under `<job>/drafts/` |
| director | page | `scripts/research/director_page.py <job>/run --notes <record>/notes.json --title T --key K [--head H] [--keyframes J]`, written in place |
| align | align | `reveal.py align A B --out <job>/align/<mode>.part --mode M --emit [--subject "x,y;…"] [--dx=N …]`; one folder per mode |
| align | render ("export") | `reveal.py align A B --out <job>/<pair>/<name>.part --mode M --video --style Y --aspect R --seconds S --frame before\|after`, with the outline and the fine-tune values of the reviewed alignment |
| align | import_fixture | `scripts/research/fixture_import.py --before A --after B --name <group>_<n> --out <job>/fixture_import.part` |
| align | finish ("completed export") | `scripts/research/wall_pairs.py render-after --out <job>/<pair>/finish_<name>.part --fit <job>/align/surface --before A --after B --wall "x,y;…" [--keep X,Y,W,H …] [--win45 X,Y,W,H] --field W --progress` |
| align | measure ("joint measure") | `scripts/research/wall_pairs.py verify-after --out <export>/measures/<stamp>.part --fit <job>/align/surface --before A --after B --wall "x,y;…" --strip N` |
| every flow | look (shared, in no flow's list) | `scripts/research/second_look.py --request <job>/requests/skeptic_<stamp>.json --out <job>/answers/skeptic_<stamp>.json --claude <program> --model M`, written in place; its child is `claude -p` |

## Import contracts

`.importlinter` holds three contracts, and `make audit` runs `lint-imports` over them. On 2026-12-27 it analyzed 93
files and 559 dependencies and kept all three.

| Contract | Rule it encodes |
|---|---|
| no tool or script import | the package imports none of 19 names: `reveal`, `transitions`, `loop_seq`, `rife_probe`, `director_render`, `director_page`, `director_ui`, `chain_luma`, `layer_merge`, `matte_source`, `layered_probe`, `nest_probe`, `torch`, `transformers`, `kornia`, `huggingface_hub` (the eight from `director_render` to `nest_probe` since phase B's slice), `wall_pairs` and `fixture_import` since the fix round of phase C, and `second_look` since 2026-12-27 |
| cv2 only in media | only `reveal_studio.media` imports cv2 directly (`pictures`, `pair`, `overlays` and, since phase C, `align`); a view may call media |
| layered imports | server > views > runner or media > jobs > registry > config, errors or fs |

Modules on one layer line are siblings that never import each other. For that reason `config` raises its own
`ConfigError` instead of a `StudioError`. On 2026-11-05 an `import cv2` added inside a function of `views/render.py`
turned contract 2 red, and the revert turned it green. During phase B's slice an `import director_render` added to
`views/director.py` turned contract 1 red, and its removal turned it green (`b_slice.md`).

## Configuration

`resolve_settings` resolves a frozen `Settings` once, from the flags, the environment and discovery, in that order
(`README.md` has the table). Since phase B the settings hold eight more paths, each derived from the root:
`transitions`, `reveal`, `director_render`, `director_page`, `director_plans`, `fixtures`, `layers_dir` and
`mattes_dir`. Phase C added two more scripts, `fixture_import` and `wall_pairs`, without a flag or an environment name. The program `claude` comes from `REVEAL_STUDIO_CLAUDE`, else from the PATH.
The last two of phase B's paths also come from `--layers-dir` and `--mattes-dir`, or from `REVEAL_STUDIO_LAYERS_DIR` and
`REVEAL_STUDIO_MATTES_DIR`. Every function that reads or writes the disk takes `Settings`, or a `Runner` that holds
it. The `App` holds the settings, the `ScriptFlags` probed from the loop script's `--help` at start, the `Runner` and
the enabled flows. The handler reads it as `self.server.app`.

Module-level state is limited to constants and `media.pictures.DECODE_LOCKS`, one lock per decode folder. Two
modules read their own location: `config`, for the last-resort discovery of the repo root, and `server.routes`, for
the package's `web/` folder.

## Test layers

| Layer | Marker | Files | Needs | Tests collected (2026-12-27) |
|---|---|---|---|---|
| unit | none | `tests/test_*.py`, less the integration tests below | a temporary repo root with the seven fakes of `tests/fakes/`, the real `fixture_import.py` and `second_look.py`, a shell wrapper as its `.venv/bin/python`, and the fixture pair `tiny_1` with a director plan, layer tables and mattes | 783 |
| integration | `integration` | `tests/test_compat.py` (5) and one test each in `test_registry.py` and `test_fits.py`. Under `tests/integration/`: the real `--help` of five scripts against the registry (`test_loopseq_help.py` 7, `test_director_help.py` 6, `test_reveal_help.py` 6, `test_transitions_help.py` 4, `test_wall_pairs_help.py` 4), `test_claude_help.py` (2: the real `claude --help` names every flag the second look passes) and `test_loopseq_crash_paths.py` (3) | the real repo root and `../.venv`; each module skips when they are absent | 39 |
| acceptance | `acceptance` | six drives through the served page's API, one at a time, and the draft check; the table below | the owner's stills, the fixture pairs match_4, mismatch_3, wall_1 and wall_2, RIFE, the learned matcher, the real tree | 7 |

| Acceptance test | What it proves |
|---|---|
| `test_a1_loop_flow.py` | the registration against the recorded prep, the full a2 render at its md5, the gates, a restart, two cancels |
| `test_a2_loop_flow.py` | the fits table, the probe, a ruled knob's warning, the a2 md5 from a saved copy, the measure, the page's variants |
| `test_b_pair_flow.py` | on mismatch_3: the relation at its two md5s, the verdict's refusal, a 1920 morph, the page gate, a grade, a restart |
| `test_b_director_flow.py` | on mismatch_3: two drafts at their md5s, a full render across a restart, the page, a grade |
| `test_c_align_flow.py` (phase C) | match_4 strict twice (481 inliers, 0.79 px, 94) and loose, an export at its md5, the inlier map, a fine-tune value taken and one refused; mismatch_3 refused; wall_2 across a restart and in the surface mode |
| `test_c_wall_flow.py` (phase C) | wall_1 and wall_2: the surface fit, the completed export at its recorded md5s, each clip decoded, the joint measure with its control, the ungraded chip |
| `integration/test_draft_render.py` | run by `make draft-check` alone: a 480 draft into the job `loop_angel_20261104-220719` |

The counts come from `pytest tests --collect-only -q -m <marker>` in `studio/`; 829 tests in all, 822 of them in `make
test`. On 2026-12-27 the builder of the second look passed `make qa` with 783 and `make test` with 822; no test starts
a real run of Claude. What passed on 2026-12-26, by the main thread's runs: `make qa` with 752 unit tests and `make test` with 789 on
the fix round's tree, and `make acceptance` with 6 drives in 593 s (22:27 to 22:37; about 15 minutes at 16:18, on a
busier laptop). The verifier fixed six cut texts of the page after the
drives; `make qa` and `make test` passed again after that, the drives did not run again. The unit layer took 204 s for 699 tests that afternoon, on a laptop with other work
running (`c_wall_build.md`).

No test runs the page's JavaScript. `tests/test_page.py` (18 tests) reads the page's source as text and pins what an
edit could drop without a control going missing: the groups, the one amber button, the guards and the words.

`tests/test_prose.py` runs the no-slop checker over the registry's sentences twice. The first check holds every hint,
stage, flow, knob and `--set` sentence to the checker's 60 words. The second, since the fix round, holds the hints and
the sentences of every flow but the loop to 40 words; the loop's stage and knob sentences keep 60, because a digest pins them.

The fakes have the real subcommands, flags and `--help` text and write their outputs in the real shapes and order.
`tests/conftest.py` `FAKE_TABLE` maps each fake to its place in the tmp root.

| Fake | Command | Writes | The environment steers |
|---|---|---|---|
| `loop_seq.py` | `prep`, `readers`, `probe`, `render`, `measure`, `page` | `prep.json` with a `lock` block, `measure.json`, `frames.json`, `plan.json`, an mp4 that cv2 decodes | `FAKE_SLOW="render=3"` sleeps inside a command; `FAKE_FAIL` exits 1; `FAKE_REFUSE` exits 2; `FAKE_NO_FLAGS=1` plays a script without `--progress`, `--frames` and `readers`; `FAKE_NO_RIFE=1` makes the probe skip its RIFE strips |
| `reveal.py` | `align A B --out DIR` with every option of the real one | the previews and the stills, with `--emit` the three files of the studio, with `--video` an mp4, `H.npy` and `matches.npz` in the surface mode, then `metrics.json` with a random id | `FAKE_SLOW`, `FAKE_FAIL`, `FAKE_REFUSE`; `FAKE_FEW` refuses a mode, `FAKE_BELOW` writes `passed` false, `FAKE_SURFACE` picks one of the surface fit's four refusals |
| `transitions.py` | `pair BEFORE AFTER --out DIR` | `transition.mp4`, `strip.jpg`, then `report.json` | `FAKE_SLOW`, `FAKE_FAIL`, `FAKE_REFUSE` |
| `director_render.py` | `PLAN OUT`, with or without `--resolve-only` | the canvases, `anchors.json` and `info.json`; a render's `transition.mp4`, `montage.jpg`, then `info.json` | `FAKE_SLOW`, `FAKE_FAIL` |
| `director_page.py` | `RUN --notes --title --key` | `RUN/index.html` in place | `FAKE_FAIL` |
| `wall_pairs.py` (phase C) | `render-after`, `verify-after` | the stills, the coverage mask, three clips, then `render.json`; `verify.json` | `FAKE_SLOW`, `FAKE_FAIL`; `FAKE_JOINTS=0` measures a wall without a joint |
| `claude.py` (2026-12-27) | the `claude` program: `-p … --output-format stream-json` with the brief on stdin | the events of a real run, a report, a crop and the draft answer | `FAKE_CLAUDE`: an answer that is missing, wrong, cut or for another clip; a refused sign-in; a slow or a stubborn child |

## Hard constraints and their tests

| Constraint | Where it holds | Test |
|---|---|---|
| the server binds 127.0.0.1 only and answers a local Host only | `server.app.HOST`, `Handler._host_ok` | `test_server.py`: `test_the_server_binds_127_0_0_1_only`, `test_the_host_check` |
| the server opens no outbound connection. One stage's child does, on the owner's press only (his order of 2026-12-27): `look` starts `claude`, and the frames of the clips its request names go to Anthropic | a stdlib HTTP server; the runtime dependencies are numpy and cv2; `scripts/research/second_look.py` holds the child's narrow argv | the first import contract; deptry over `pyproject.toml`; `test_look.py::test_the_child_is_as_narrow_as_the_trial_proved` |
| the originals are linked and hashed, never modified. One copy exists by the owner's answer of 2026-12-26: the stage `import_fixture` copies a pair into `fixtures/` on his press | `jobs.store`: the three creators link each input and record its sha256; `scripts/research/fixture_import.py` refuses a taken name, gives each run its own part files and leaves both photos or neither; a job copies its pair once | `test_jobs.py`: `test_a_new_job_links_the_stills_in_order_and_hashes_them`, `test_a_pair_job_links_the_two_photos_with_their_extensions`; `test_align_flow.py`: `test_the_script_refuses_a_taken_or_a_bad_name`, `test_the_script_leaves_both_photos_or_neither`, `test_two_imports_of_one_name_never_share_a_file`, `test_a_job_copies_its_pair_once` |
| every heavy call is a subprocess of the main venv's python | `runner.argv.argv_for` and the five argv modules, `Runner.start_stage` | `test_runner.py`: `test_a_registration_runs_to_done_with_md5s_and_the_done_marker`, `test_argv_for_routes_a_shared_stage_before_the_flow_module` |
| the Runner hashes, watches and cancels the script a record's own `argv[1]` names, so a live child of any flow re-attaches after a restart (since phase B) | `runner.process.script_of`, `Runner.pid_alive`, `Runner.cancel` | `test_runner.py`: `test_reconcile_reattaches_a_live_child_of_another_flows_script`, `test_a_stage_whose_script_is_missing_is_refused_before_it_starts` |
| neither tool nor any research script is imported; only `media/` imports cv2, for the page's pictures and, since phase B, the decoded step series | `.importlinter` | `make audit` (lint-imports) |
| the job folder is the only state | every view reads the disk on each call | `test_compat.py`: the research script's records load |
| `models/` and the frozen plans are never written | `jobs.plans.save_plan` writes the job's `plans/` | `test_plans.py::test_frozen_plans_lists_the_tree_and_is_never_written` |
| an output that exists is one that finished, and a page that is `done` has its round (since 2026-12-26) | the `.part` path renamed in `Runner.finalize`, `after_done` before the record is written; a stage written in place keeps the previous file beside its record instead | `test_runner.py`: the cancel and reconcile tests, `test_a_page_record_never_reads_done_before_its_round_exists`, `test_a_stage_written_in_place_keeps_the_previous_file_beside_the_record`, `test_an_in_place_record_after_a_restart_is_done_when_its_file_is_newer_than_its_start` |
| one server finishes a record: the one it names, or the one that claimed it once that server was gone (since 2026-12-26) | `Runner._owned_elsewhere`, `Runner._claim`; `_finished_elsewhere` for older records | `test_runner.py`: `test_a_live_servers_record_is_left_alone_until_that_server_is_gone`, `test_a_gone_servers_live_child_is_claimed_by_one_server_only`; `test_two_servers.py` (two real servers) |
| a finished render is never overwritten, nor is a completed export (the stage key `keep`) | `Runner.start_stage` | `test_a_finished_render_is_never_overwritten` in `test_runner.py` and `test_pair_flow.py`; `test_wall_flow.py::test_a_completed_export_is_never_overwritten` |
| the page refuses unjudged or NOT READY candidates unless overridden, and prints the override. An align job has no page and no round, so it has no gate | `views.page.build_page`, for the three flows with a page; the pair's writer runs after it | `test_views.py` (the page gate tests), `test_server.py::test_the_page_gate_over_http`, `test_server_pair.py::test_the_page_through_the_shared_route_behind_the_gate` |
| the file route serves the run folder and the job folder. Since phase B it also serves, read-only, `fixtures/`, the job's layer and matte roots and the helper files its `job.json` names. `..`, an absolute path and a link out of the job are refused | `Handler._safe_file`, `server.handler.read_only_file` | `test_server.py`: `test_the_file_route_answers_ranges_and_refuses_escapes`, `test_the_file_route_serves_the_read_only_bases_of_a_director_job` |
| PyPI is the only index: the lock names `pypi.org` and `files.pythonhosted.org`, never a machine's mirror | `pyproject.toml` `[[tool.uv.index]]`, the Makefile's `UV_DEFAULT_INDEX` export | `test_lock.py` (both tests; the GitHub workflow's `uv sync --frozen` is the live check) |

## Changed from the research script

`scripts/research/studio.py` was retired on 2026-11-05 after the acceptance drive passed on the package
(`.claude/claude-docs/research/2026-11-05/port_acceptance.md`: 15 of 15). The port changed these on purpose:

| Change | The research script | The package |
|---|---|---|
| `ui_version` in new records | `studio A1 2026-11-04` | `reveal-studio 0.2.0`; records of both load |
| the `Server` header | `studio/A1` | `reveal-studio/0.2.0` |
| the command named by a hint, the skeptic panel and its message | `studio.py requests` | `reveal-studio requests` |
| the text for a key without a hint | "add it to the hints table in studio.py" | "… in registry/hints.py" |
| the hint `plan.effects.parallax` | one sentence of 69 words | five sentences, the same symbols and numbers |
| a busy port at `serve` | a traceback | one line on stderr, exit 1 |

## Known defects

The port kept four defects of the research script. All four are fixed since 2026-12-26 (commit c404ac1; backlog rows T84
to T86). They were two jobs of one sequence made in one second, a cancel's lost note, two registration reruns in one
second, and an unchecked `--runs-date`. The fix round of the same evening closed two more, T135 and T137. The defects
below are open; the backlog holds each with its evidence.

| Defect | Effect | Row |
|---|---|---|
| three tiles keep an unfinished attempt's wall time | the pair's relation, the director's resolve and the loop's measure show it beside `done` | T136 |
| a server that stops between a record's `done` and its md5s | the record keeps empty `outputs`, so a later run cannot say "unchanged" | T138 |
| a record whose live server failed to write its end | it stays `running` until something polls that server | T139 |
| a refusal of `wall_pairs.py` | it exits with 1, so it shows as `failed` with its reason, never `refused` | T143 |
| BEFORE covers too little for a 4:5 window | `wall_pairs.py` ends with a Python error; a window given by hand avoids it | T145 |
