---
reader: the main thread that designs the editor, then builders who own disjoint files; neither saw this session
shape: report
date: 2026-12-27
---
# R3: the studio as built, and the seams for an editor

## 0. Summary

The runner and the save routes already carry most of what the five additions need: a press can save a plan, set any declared knob and start a run in all four flows. Six things have no route, no key or no script today, and they decide the size of the work. All line numbers are of commit 89ac2fc.

| Missing | Why | Section |
|---|---|---|
| a list of changes from the second look | the script keeps only the verdict rows, the server reads only three of their fields, and Claude never receives the list of settings | 1 |
| a new director plan written for any pair | a render needs a plan that comes from a file under `scripts/research/plans/`, which the studio never writes | 1.4 |
| a chain of stages | no queue and no next-stage rule exist; the first loop plan is made in the browser | 2 |
| a property at chosen frames | the plan grammar has keys per step and per clip, none per frame | 3.2 |
| a painted or linked mark | the drawing tool knows one polygon or one box; the route serves the align flow only, with two roles | 4 |
| a clip as an input | every import accepts photos only | 5 |

Terms. A **knob** is one input of a stage's script. A **leg** is one transition step of a loop plan. A **second look** is the run of Claude that judges a clip. **View** means the JSON of `GET /api/jobs/<id>`. Paths are under `studio/src/reveal_studio/` unless they start with another folder; `js/` is `web/js/`.

Evidence. "Measured" means I ran it on 2026-12-27. Everything else is read from the cited line. A statement marked [INFERRED] is reasoning only.

## 1. Proposals: changes from the second look, applied with one press

### 1.1 The path of a second look today

| Step | Where | Shape or rule |
|---|---|---|
| press | `js/look.js:29-32` `askLook`, `startLook` | POST `requests/skeptic`, then POST `stages/look/run` with `{knobs:{request, model}}` |
| request written | `jobs/grades.py:30-98` `write_request` | `{kind, at, job, job_dir, root, seq, brief, candidates[], crops[], owner_frames[], answer{file, shape}}` |
| which clips | `jobs/grades.py:37,46-48` | full renders only; a draft's name is a 404 |
| one candidate | `jobs/grades.py:51-62` | `{name, path, md5_mp4, frames, canvas, plan_sha256}`; no knobs, no plan |
| run | `runner/argv_common.py:58-83` `argv_look` | the request's name must match `skeptic_<stamp>` (`:23`); 409 once answered |
| brief | `scripts/research/second_look.py:108-122` | seven fields filled into `second_look_brief.md` |
| what Claude may read | `scripts/research/second_look.py:151-152` | the request, the clips' folders, its own folder; not the registry, not the plan library |
| check | `scripts/research/second_look.py:354-380` | per clip: a verdict of three, the md5, a non-empty text for `note` and for every other key the shape names |
| answer built | `scripts/research/second_look.py:427-436` | `{at, by, candidates, report}`; any other top-level key of the draft is dropped |
| read by the server | `jobs/candidates.py:211-225` `verdicts` | `verdict, judged_md5, note` plus `from, at`; any other key is dropped |
| shown | `js/look.js:76-78` `lookVerdicts` | the chip and the note |

The transcript goes: child stdout (`second_look.py:233`) → plain lines (`:262-290`, printed by `say`, `:73`) → the record's `log.txt` (`runner/process.py:213`) → `log_bytes` and `line` in the view (`views/look.py:49-51`) → byte ranges from the file route (`js/look.js:69-74`) → `paintLook` (`:80`).

### 1.2 Seams to change

| Seam | File:line | What it needs |
|---|---|---|
| S1 the request carries what can change | `jobs/grades.py:65-95` | the current knobs (the record's `knobs`), the plan, the allowed keys with type, range and choices, the rulings (`registry/rulings.py:49`) |
| S2 the answer's shape | `jobs/grades.py:78-93` and `second_look_brief.md:66-73` | a list named outside the per-clip text keys |
| S3 the check | `second_look.py:376-378` | **measured**: a list named in the shape fails with "has no changes", since every shape key must be a text; a list left out of the shape passes unchecked |
| S4 the answer | `second_look.py:427-431` | copy the checked list |
| S5 the reader | `jobs/candidates.py:211-225`, `views/look.py:29-54` | expose the list per request; a new key of the view moves `studio/tests/test_views.py:58` |
| S6 the buttons | `js/look.js:76`; each flow's apply function (1.3) | one press per change |
| S7 drafts | `jobs/grades.py:37,46` | accept `kind: draft`, or every round of proposals costs a full render |

The request kinds `plan` and `director` already exist (`jobs/grades.py:15`), but nothing answers them at once: `second_look.py:90` and `argv_common.py:23` accept `skeptic` only.

### 1.3 How the page applies a change today, per flow

| Flow | The change | Functions to call | Route that writes | Kept where |
|---|---|---|---|---|
| (a) loop plan | any key by JSON pointer, e.g. `/timeline/1/n` | `planOf` (`js/next.js:114`), `setAt`, `delAt` (`js/plan.js:65-66`), then as `makeStarter` does (`js/plan.js:245`) | POST `/plans` (`server/routes.py:241`) → `jobs/plans.py:164` | `plans/<name>.json` with `provenance.changes` |
| (a) then render | the saved plan | `postRun('render', {plan:'job:<name>', draft:480, name})` (`js/next.js:91`) | POST `/stages/render/run` | `stages/<rid>/stage.json` |
| (b) pair knobs | any of the 14 | `knobState(v, stage)[key]=x` (`js/inspector.js:7`), then `startRun('render',{draft:480})` (`js/next.js:88`) | the same run route | the record's `knobs`; before a run, the page's memory only |
| (c) director `--set` | any of 104 writable keys | `dSt().set[key]=x` after `dSnap` (`js/director.js:14,17`), then `dRun(true)` (`:184`) | the same run route | the record's `knobs.set`; before a run, the page's memory only |
| (c) director plan JSON | concepts, beats | none: no page code posts a director plan | POST `/plans` accepts one (`jobs/plans.py:49-67`) | `plans/<name>.json` |
| (d) align fine-tune | `dx dy rot scale kh kv exposure` | `alSt(v).tune[mode][key]=x` (`js/align.js:30,61`), then `alStart(mode)` (`:68`) | POST `/stages/align/run` | the record's `knobs`; `null` means unset |

Rules the apply function must respect:
- A render's name is never reused, drafts included (`runner/process.py:192`). `renderName` (`js/next.js:86`) and `dTagFor` (`js/director.js:183`) find a free one.
- A full render is a 409 while the last round has no grade (`runner/process.py:164-172`). A draft is not.
- A ruled-out value warns and never refuses (`jobs/plans.py:129`; chips in `js/plan.js:52`).
- A saved plan's author is `owner`, `session` or `generator` (`jobs/plans.py:64`). A change by Claude needs one of the three, or a fourth value and its test.
- **Measured**: `validate_plan` (`registry/schema.py:433`) accepts `n: "twelve"`, an unknown step key, a still that does not exist and a first step that is a transition. A proposal needs a stricter check. The page's own `planMissing` and `planStranger` (`js/next.js:104,110`) ask about the missing still, in the browser only; the other three pass there too.

### 1.4 A switch of technique

| Switch | Possible today | Where |
|---|---|---|
| the method of one leg (12 methods) | yes, a plan key | `registry/schema.py:36` |
| a pair's preset (7), class, camera, canvas | yes, knobs | `registry/pair.py:58` |
| align to pair, same photos | yes, the form opens filled in | `js/align.js:455` `alToTransition` |
| pair to director | only for the 6 pairs that a plan names, `mismatch_1` to `mismatch_6` (19 plans) | `jobs/store.py:413-419` |
| a new director plan for another pair | no | `runner/argv_director.py:80-95`: the render folder takes the stem of a frozen plan; a plan without one is a 400 |
| a director clip of two photos by path | no | the renderer finds photos in `fixtures/` by the plan's pair name (`jobs/store.py:405-420`) |

His own request shows the need. On the job `pair_mismatch_3_20261226-235929` he wrote as the brief of 00:02 (`requests/skeptic_20261227-000253.json`): "people in the middle of frame a go to people in lounge in frame B". That is a direction, and the page had only a field for what to look at. The look of 13:42 gave the clip the verdict NOT READY, and its report says "A plain cut, or a transition that does not match points, may suit this pair better", which no button can apply (`answers/skeptic_20261227-134239/report.md`).

### 1.5 Rendering one window again

No script takes a frame range: the `--help` of `loop_seq.py render`, `transitions.py pair` and `director_render.py` lists none. For a loop there is a way without a script change.

**Measured**, on the angel loop's plan at 480 px (`e_seams/probe/`):

| Plan | Frames | Wall time |
|---|---:|---:|
| whole loop, two effects | 50 | 14.8 s |
| leg 1 alone (a hold of 1, then the leg), two effects | 13 | 7.7 s |
| whole loop, no effects | 50 | 13.5 s |
| leg 1 alone, no effects | 13 | 4.7 s |

Without effects the leg's 13 frames are the same pixels as in the whole loop (largest difference 0 at `crf` 0). With `breath` and `parallax` they differ by 4.9 grey levels on average, because an effect runs over the whole clip. Tested on one RIFE leg only. A `rewind` step reads the frames before it (`loop_seq.py:1861`), so it cannot be cut out this way.

## 2. An automatic first result

### 2.1 How a stage starts

`post_run` (`server/routes.py:162`) → `Runner.start_stage` (`runner/process.py:159`) → `coerce` (`runner/argv.py:98`) → `argv_for` (`:198`) → the flow's builder → `Popen` (`process.py:214`) → a thread waits (`:256`) → `finalize` (`:263`) → `after_done` (`:454`).

| Fact for a chain | Where |
|---|---|
| there is no queue; two runs may work at once | `start_stage` refuses only the same `.part` path (`process.py:196-198`) and a registration beside another run (`:173-176`) |
| `after_done` runs before the record reads `done`, under the state lock | `process.py:385-397`; the next stage must start after `finalize` returns, in `_wait` (`:256`) and in `_watch_pid` (`:491`) after a restart |
| the page can follow a run, only while its tab is open | `S.follow`, `followRun` (`js/next.js:94-96`) |
| the default knobs come from the registry | `coerce` fills them (`argv.py:129-131`) |
| the first loop plan exists in JavaScript only | `starterPlan` (`js/plan.js:242`); a chain on the server needs it in Python |
| the chain's state must be in the job folder | the job folder is the only state (`.claude/conventions/studio.md`, State) |

### 2.2 What he does today, from a new job to the first clip

Counted from the code (`js/home.js`, `js/next.js`, each flow's `next`). The loop's 5 presses and 1 typed field match the count in `STUDIO.md` section 13. Times are the records of the acceptance jobs of 2026-12-27.

| Flow | Presses, in order | Typed | Machine time |
|---|---|---|---|
| loop | tile · start the loop · line them up · make a first plan · render a 480 draft (5; one more when a still did not line up) | the folder; name optional | line-up 5.5 to 7.2 s, draft 12.8 s |
| pair | tile · start the transition · read the relation · render a 480 draft (4; the relation may be skipped) | two paths, or 1 choice of a fixture | relation 2.8 s, draft 2.8 s |
| director | tile · start the clip · render a 480 draft (3) | none: one choice of a pair | draft 15.3 to 19.4 s; scene check 8.2 s, optional |
| align | tile · open the pair · line them up · compare them · save the clip… · save the clip (6; one or two more when a chip questions the fit) | two paths, or 1 choice | strict fit 5.5 to 13.0 s, clip 6.8 to 8.9 s |
| align, painted wall | tile · open · draw the outline · surface fit · fill in the frame… · fill in the frame | two paths, at least 3 corners | fit 18.0 to 27.6 s, export 27.3 to 29.0 s |

A pair's first result therefore costs under 10 s of machine time and four presses.

### 2.3 What a chain must choose by itself

| Flow | Choice | What exists to decide it |
|---|---|---|
| all | which flow fits the photos | nothing proposes one (`STUDIO.md` section 5, amendment of 2026-12-26); inputs for a rule: Reveal's verdict, the relation's class, the number of photos |
| loop | go on with a still that no fit held | `notLinedUp` (`js/next.js:101`), which asks him |
| loop | the first plan | `starterPlan`: 2 stills get holds of 12 and 8 in-betweens each way; more get one chain |
| pair | preset, class, seconds | defaults `morph`, automatic, 1.0 s; `relation/report.json` gives class, inliers and certainty, and no rule reads them |
| director | plan and concept | the newest plan by round and its first concept (`js/director.js:31,35`) |
| align | the match | strict, then loose after a refusal: `alBadRow` (`js/align.js:439`) offers it, he presses |
| align | the outline | must be drawn; no detector is wired |
| align | the clip's style, shape, frame | defaults `wipe`, `4:5`, 4.6 s, After's frame |

## 3. A timeline editor

### 3.1 What a bar can do now

| Action | Loop plan (`js/plan.js`) | Director plan (`js/director.js`) |
|---|---|---|
| select | press or arrows (`:299`, `:313-324`) | focus only |
| drag to move | **no** (no pointer handler on a bar, measured) | yes, the time window (`:296-304`) |
| drag an end to resize | **no** | yes, within 6 px of an end, step 0.01 of the clip (`:298`) |
| keyboard move and resize | no | yes, 0.01 and 0.1 (`:307-309`) |
| add | a hold or a transition after the selected bar (`:252-255`) | no |
| delete | yes, `remove` (`:257`) | no; mute instead (`:258`) |
| reorder | "move left", "move right" (`:256`) | no |
| retime | type `n` or `hold`; "% faster" over all (`:259`) | length in seconds in the settings (`:177`) |
| pictures on the bar | the still of a hold, or a chain's stills (`:142`); none on a leg | none |
| undo | 300 steps (`:69`, `:77`) | 300 steps (`:15-18`) |

The structure behind the missing handlers:

1. **The timeline and the picture are never on one screen.** The panel shows one stage. The loop's viewer stands on `registration readers probe render measure` (`js/viewer.js:227`) and on the Judge panel, never on `plan`. The director's stands on `render` and the Judge panel (`js/director.js:374`).
2. **The data that joins them exists.** Each frame of a loop render carries `step`, the index of its bar (`views/render.py:60`), and the render view carries the plan it was made from (`:74`). A director frame carries `beats`, the names of the open bars (`views/director.py:744-762`).
3. **Unsaved edits live in the tab.** Measured: a loop edit and a director `--set` edit are both gone after a reload. The loop's bar names the unsaved change first (`js/next.js:169`); the director's does not.

At 1440×900 the step series starts at 892 px of a 900 px window on the loop's and the pair's render, so he must scroll to see it (measured; screenshots 04, 05 and 14).

### 3.2 Saving and checking a plan

`peSave` (`js/plan.js:269`) → POST `/plans` `{name, plan, from, words, author}` → `save_plan` (`jobs/plans.py:164`) → `validate_plan` (`registry/schema.py:433`). A name is never overwritten (`plans.py:187`), so each edit that is rendered makes a new file. The forms come from `PLAN_SCHEMA`: 158 entries in 22 groups (`registry/schema.py:145`), served as `plan_schema`. Of its 81 number entries, 1 has a range, so a slider has no bounds for the other 80.

The grammar has no per-frame property. A step has one method and one ease (7 names); a chain adds `weights`, `soft` and `knot_margin`; an effect runs over the whole clip. A change "at frames 1, 2 and 5" needs either a split of the leg into more steps or a new key in `loop_seq.py`, default off.

### 3.3 Data per frame

| Data | Loop | Pair | Director | Align | Where |
|---|---|---|---|---|---|
| what the frame is | tag, t, still, step, from, to, method | photo or blend, t | beats, end, generated | none | `views/render.py:51-67`, `views/pair.py:382`, `views/director.py:744` |
| double exposure | per generated frame | no | no | no | `frames.json` `dexp` |
| step series | yes, 0 to 255 | yes, 0 to 1 | yes, plus flow in px | yes, 0 to 1 | `measure.json`, `media/pair.py:23`, `media/overlays.py:180` |
| stalls and jumps | yes | no | pauses and jumps by the renderer's rule | no | `views/measures.py:68`, `views/director.py:821` |
| shift of a window | after a measure run | no | no | no | `views/measures.py:137` |
| faces | count per frame | no | no | no | `measure.json` `faces_per_frame` |
| his marks | frame and note | the same | the same | the same | `jobs/grades.py:195`, `owner_frames/` |

A mark holds a frame number and a text. It has no place in the picture and no shape. The second look receives the marks (`grades.py:75`). `jobs/annotations.py` holds no frame number.

### 3.4 One frame or one window alone

| Need | Today |
|---|---|
| show frame i of a finished render | GET `…/render/<kind>/<name>/frame/<i>` (`server/routes.py:127`), decoded once per md5 (`media/pictures.py:69`) |
| render one loop leg alone | possible with a two-step plan (section 1.5) |
| render one frame | the probe draws t 0.25, 0.5 and 0.75 of a pair of stills, 3.7 s (`runner/argv_loop.py:65`); for other scripts, no |
| see a director's scene without frames | the resolve, 8.2 s (`argv_director.py:148`) |

### 3.5 In place of a timeline: pair and align

The pair flow has no plan and no bars. Its time is `seconds`, `fps` and a preset. The tool has five fields that shape time or edges and that its command line does not offer: `warp_curve`, `mix_curve`, `mix_delay`, `portal_feather` and `style` (`transitions.py:186-193`); a preset sets them. Offering them changes `transitions.py`, which needs the owner's word (`references/studio.md` of the reveal skill). The align flow has one length and two styles.

## 4. Marks on pictures

### 4.1 Shapes and where they go

| Shape | Drawn on | Started at | Saved in | Read by |
|---|---|---|---|---|
| subject, one polygon | Before, whole | `js/align.js:133` | `annotations.json` | `align --subject` in the surface mode (`argv_align.py:149`), `--wall` (`:318`, `:383`), the count of points inside |
| keep, any number of boxes | After, whole | `js/align.js:138` | `annotations.json` | `render-after --keep` (`argv_align.py:303,320`) |
| `lock_window`, boxes | still 0 | `js/viewer.js:109` | the knob's text | `prep --lock-window` |
| `windows`, named boxes | still 0 | the same | the knob's text | `prep --windows`, measured only |
| measure windows | the shown frame | the same | the knob's text | `measure --window` |

Drawn nowhere, typed as numbers: every box and point of the loop plan (11 `box` and 5 `point` entries of the schema; inputs in `js/plan.js:197`), and the pair's `anchors` (`"ax,ay,bx,by;…"`, three pairs or more, canvas px).

`draw.js` knows a polygon and a box, one shape at a time (`:17`). It has no brush, no mask, no colour per region and no link between a shape on A and one on B. It is free of any flow: the caller gives `space` and gets corners back in those pixels (`:3-11`).

### 4.2 Coordinate spaces

| Space | Used by | Conversion |
|---|---|---|
| full photo after EXIF, px | annotations; `--subject`, `--wall`, `--keep`, `--win45` | the server checks the size against `geometry.json` (`jobs/annotations.py:100`) |
| frame 0 before the crop, px | `lock_window`, `windows` | `prep.crop` gives the corner (`js/viewer.js:103`); only when still 0 is the reference (`:101`) |
| the clip's px | measure windows | a draft and a full render differ in scale |
| canvas fractions or prep-canvas px | loop plan boxes, by key | `units` of the schema entry |
| transition canvas px | the pair's `anchors` | the canvas depends on `max_long` and `canvas` [INFERRED: an anchor typed for 1920 does not fit a 480 draft; not run] |
| table canvas | director elements, mattes | `media/overlays.py:32`, 960 px for the picture |

### 4.3 Routes and limits for new marks

- GET and POST `/annotations` answer an align job only; another flow gets a 404 (`server/routes_align.py:35-39,68-75`).
- `ROLES` has two entries, each fixed to one photo and one kind (`jobs/annotations.py:26`). `KEYS` (`:25`) refuses any other key: no colour, no pair id, no frame.
- `_input_sha` finds a photo by role A or B (`:33`); a loop's stills have no role, only an index.
- A POST body is at most 2 MB of JSON (`server/handler.py:107`). A painted mask needs a compact form or a raised limit.
- The page can only show masks that exist: layer tables are on disk for 12 fixture pairs and mattes for 7, all made by research scripts. No stage segments a photo, so a "magic selection" needs a new stage. The director's element map (`media/overlays.py:113`) is the nearest thing to it, and its rows are pressable (`js/director.js:67`).

## 5. Clips as inputs, and a timeline over several clips

### 5.1 Every place that assumes a still photo

| Place | File:line | What it assumes |
|---|---|---|
| loop import | `jobs/store.py:78`, `:204-211` | `.jpg` and `.jpeg` in a folder, 2 or more |
| photo formats | `jobs/store.py:270-287` | 12 photo suffixes, else 400 |
| job inputs | `jobs/store.py:290` | role, path, sha256, bytes, link; no length, rate or frame count |
| fixtures | `jobs/store.py:254` | `<name>_S.*` and `<name>_F.*` |
| line-up | `scripts/research/loop_seq.py:457` | JPGs in; `k<i>.png` out, read whole at render (`:1807`) |
| plan | `registry/schema.py:145` | `key` and `to` are indexes of stills |
| both tools | `reveal.py:219`, `transitions.py:272` | photo formats; an mp4 is refused |
| pictures of inputs | `media/pictures.py:17,41,108` | `cv2.imread` |
| picture on the page | `js/panels.js:57` | a suffix of a photo |
| argv | `argv_pair.py:42,72`, `argv_align.py:129`, `argv_common.py:27` | exactly two inputs, A and B |
| director | `argv_director.py:118` | two photos named by the pair |
| start forms | `js/pair.js:113`, `js/align.js:458`, `index.html:36` | "photo", "folder of photos (JPG)" |

`cv2.VideoCapture` already runs in the package, for the studio's own clips only (`media/pictures.py:86`, `media/pair.py:36`, `media/overlays.py:180`).

### 5.2 How finished clips are kept and served

| Fact | Where |
|---|---|
| folder per render: loop `<job>/<seq>/<name>/loop.mp4`, pair and align `<job>/<pair>/<name>/transition.mp4`, director `<job>/run/<stem>_<concept>/transition.mp4`; drafts under `drafts/` | `argv_loop.py:128`, `argv_pair.py:89`, `argv_align.py:185`, `argv_director.py:205` |
| identity: the mp4's md5, from the record or hashed once | `jobs/candidates.py:95,150` |
| served with byte ranges, `video/mp4` | `server/handler.py:125-168` |
| served per job: a job reads its own folders, `fixtures/`, layers, mattes and named helpers | `handler.py:170-183` |
| playback is JPEG frames on a timer; no `<video>` element is used in the viewer | `js/viewer.js:219` |

### 5.3 What a timeline over several clips meets

- A job is one scene of one flow. Nothing refers to another job, and the file route cannot serve another job's clip.
- Rates differ: 25 fps for a loop, 30 for a pair and a director clip. Sizes differ per scene.
- Encoding needs ffmpeg, which is `imageio_ffmpeg` in the main venv (`loop_seq.py:1898`). The package may not add it without a decision and opens no encoder itself, so joining clips is a new script run as a stage.
- A new flow fits the pattern: `registry/<flow>.py`, `argv_<flow>.py`, `views/<flow>.py`, `routes_<flow>.py`, `js/<flow>.js`. Phase C's align flow is the example (`studio/ARCHITECTURE.md`, Phase C).
- To join two clips with a transition, the last frame of one and the first of the next can enter `transitions.py` as two PNG files [INFERRED; the tool accepts PNG, the join was not run].

## A. Module map of the page

16 scripts, 2,652 lines, 435 KB; 8 style sheets, 816 lines. There is no bundling. All scripts share one global scope and the object `S`, so a function name is global and must be unique.

| Script | Lines | Owns | Main functions others call | Called by |
|---|---:|---|---|---|
| `core.js` | 112 | `S`, `api`, chips, hints, focus, `FLOW_UI` | `api chip setMsg flowEntry flowUI hintBtn busy focusKey restoreFocus` | the 15 others |
| `rail.js` | 66 | the rail, the job list, running tasks | `loadJobs goJob fmtElapsed markOpenJob` | home, boot, next, look, strip |
| `strip.js` | 78 | opening a job, the poll's redraw rules, the tiles | `openJob selectStage stageOf tileWord` | most |
| `panels.js` | 182 | loop panels, the Judge panel, review requests | `renderPanel stageHead candList plainReason sendReview wireReview` | pair, director, align, viewer |
| `plan.js` | 328 | the loop's plan editor, rulings, starter plan, page variants | `openPlanAt peSave peUndo makeStarter variantsControl rulingChips` | next, panels, pair, inspector, director |
| `viewer.js` | 227 | the comparator, scrubber, plots, marks, loop boxes | `renderViewer showFrame xOf plotW svgText plots stopPlay showInViewer` | align, pair, director, panels, inspector |
| `inspector.js` | 81 | settings, numbers, record | `renderInspector knobState knobBase` | next, align, viewer, panels |
| `graph.js` | 90 | the graph view | `renderGraph` | strip |
| `next.js` | 179 | the next bar, all runs, the checks | `renderNext startRun postRun goStage planOf reviewRow barRow` | 13 scripts |
| `look.js` | 83 | the second look | `askLook lookAsk lookRequests lookRow drawLook` | align, next, panels, strip, pair |
| `home.js` | 66 | the start screen, forms, keys list | `showHome openForm closeForms makeJob` | align, rail, pair, director |
| `pair.js` | 161 | the pair flow | `pairPhotos pairPicksView pairFixtures` | align, director, panels |
| `director.js` | 378 | the director flow, its bars | none | — |
| `draw.js` | 81 | one shape on the picture | `drawStart drawOver drawEnd linePath boxPts` | align, viewer |
| `align.js` | 523 | the align flow | none | — |
| `boot.js` | 17 | start, frame keys | none | — |

| Sheet | Lines | Holds |
|---|---:|---|
| `studio.css` | 138 | tokens, base controls |
| `shell.css` | 226 | start screen, strip, next bar, folds |
| `plan.css` | 79 | the loop's bars and forms |
| `viewer.css` | 81 | the frame and the comparator |
| `graph.css`, `pair.css`, `director.css`, `align.css` | 38, 27, 109, 118 | one view or flow each |

**To add a script:** put the file in `web/js/`, add its tag in `web/index.html:66-81` before `boot.js`, start it with `'use strict'`, register with `flowEntry(<flow>)`. A script reads others at load only when they stand above it.

### A.1 Pinned lists: what an addition moves

| Added | Test that turns red | File:line |
|---|---|---|
| a script or its order | the list of 16 | `studio/tests/test_server.py:85-102` |
| a style sheet | the list of 8 | `test_server.py:103-112` |
| a shared route | `len(CORE) == 28`; every route must be hit | `test_server.py:421` |
| a flow's route | 4, 5 and 5 | `test_server_pair.py:215`, `test_server_director.py:191`, `test_server_align.py:189` |
| a key in a flow's `FLOW_UI` entry | the comment in `core.js` must name it | `test_page.py:109` |
| a stage | one group per stage; the union of names | `test_page.py:28`, `test_flows.py:38` |
| a shared stage | `COMMON_STAGES` and `OFF_STRIP` compared whole | `test_flows.py:50`, `test_look.py:85` |
| any loop stage, knob, hint, schema entry or ruling | digests and counts (295 hints, 158 entries, 7 rulings) | `test_registry.py:440-466`; also `test_loop_snapshot.py`, never regenerated |
| a loop knob with a range | "no loop knob states a range" | `test_registry.py:135` |
| a hint or a sentence | at most 40 words, no-slop checker | `test_prose.py:80,88` |
| a hint key used in a script | must be in the table | `test_registry.py:193` |
| a chip text | must resolve to a hint | `test_registry.py:206` |
| a key of the job view | the exact set | `test_views.py:58` |
| a key of the registry view | the exact set | `test_views.py:403` |
| a script the runner starts | `SCRIPTS` against `.importlinter`; `config.py:47-50`; a fake in `conftest.py:28` | `test_registry.py:469` |
| a second amber button | one in `next`, one per start form | `test_page.py:37` |
| a browser storage key | four in localStorage, one in sessionStorage | `test_page.py:149` |
| a flag of the `claude` child | every flag pinned | `test_look.py:196` |
| the way a look is asked for or read | five text tests | `test_page.py:173-212` |

The function inventory (`.claude/claude-docs/research/2026-12-26/c_function_inventory.md`) lists 154 kinds of control on the page of commit b9ba734. It is no test: a restructure reruns the crawl and explains each missing id. No test runs JavaScript.

## B. The registry in one table

A knob is `K(key, type, default, what, flag, choices, rng)` (`registry/entries.py:12`). Its hint is its own `what`, under the key `knob.<stage>.<key>`. Align's fine-tune knobs add `group` and `range_by_mode`. The page shows every declared knob; "not shown" lists flags of the script's `--help` that no knob declares. Paths and progress flags are left out.

| Flow | Stage | Script, command | Knobs | With range / choices | Outputs | Not shown |
|---|---|---|---:|---|---|---|
| all but align | import, grades | — | 0 | | links; `rounds/`, `picks/` | |
| align | import | — | 0 | | links | |
| loop | registration | `loop_seq prep` | 9 | 0 / 0 | `k<i>.png`, `prep.json`, depth maps | `--depth-blend` |
| loop | readers | `loop_seq readers` | 0 | | `readers.json`, depth pictures | |
| loop | probe | `loop_seq probe` | 2 | 0 / 0 | strips, crops, `probe.json` | |
| loop | plan | — | 158 schema entries | 1 / 24 | `plans/<name>.json` | keys outside the schema, as JSON |
| loop | render | `loop_seq render` | 4 | 0 / 0 | `loop.mp4`, gif, sheet, `frames.json`, `measure.json` | `--set` (used for `in`) |
| loop | measure | `loop_seq measure` | 3 | 0 / 0 | `measures/<stamp>/measure.json` | `--margin` |
| loop | page | `loop_seq page` | 4 | | `index.html` | |
| pair, director | verdict | `reveal align` | 0 | | `metrics.json`, two stills | all: it runs at the defaults |
| pair | relation | `transitions pair` | 0 | | `report.json`, strip, mp4 | all: 480 px, 1 s |
| pair | render | `transitions pair` | 14 | 5 / 4 | `transition.mp4`, `strip.jpg`, `report.json` | none; 5 fields of the tool have no flag (3.5) |
| pair | page | written by the studio | 4 | | `index.html`, two pictures | |
| director | resolve | `director_render --resolve-only` | 4 | 0 / 0 | canvases, `anchors.json`, `info.json` | |
| director | plan | — | 112 `--set` rows, 8 read-only | 2 / 14 | the tab's memory | |
| director | render | `director_render` | 8 | 0 / 0 | `transition.mp4`, montage, `info.json` | |
| director | page | `director_page` | 4 | | `run/index.html` | |
| align | add to fixtures | `fixture_import` | 1 | | copies in `fixtures/` | |
| align | align | `reveal align --emit` | 8 | 7 / 1 | `align/<mode>/` | |
| align | review | — | 0 | | | |
| align | export (`render`) | `reveal align --video` | 6 | 1 / 4 | clip, two stills | |
| align | completed export (`finish`) | `wall_pairs render-after` | 3 | 0 / 0 | three clips, stills, coverage | `--scale`, `--no-video` |
| align | joint measure | `wall_pairs verify-after` | 2 | 0 / 0 | `verify.json` | |
| all | skeptic | a request | 0 | | `requests/*.json` | |
| all | look (shared) | `second_look` | 2 | 0 / 1 | `answers/*.json`, report, crops | |

So the page hides almost no script flag. The settings he misses are in the plan grammar without ranges, in the tool's fields without flags, or in no script at all.

## C. Screenshots

1440×900, under `benchmarks/runs/2026-12-27/studio/agents/e_seams/`.

| File | What he can change there | What it only shows |
|---|---|---|
| `01_start_screen.png` | picks one of four tasks or an old job | where 11 scenes stand |
| `02_loop_plan_bars_and_step_form.png` | the selected leg's fields; add, move, remove by buttons | the bars; no picture of the leg |
| `03_loop_registration.png` | 9 knobs, 3 of them open; the boxes on still 0 | the lined-up still; the fit's tables are below the window's edge |
| `04_loop_viewer_scrubber_step_series.png` | the plan's name, a mark on a frame | 13 measures, the frame; the plot is under the window's edge |
| `05_pair_render_viewer_and_knobs.png` | 14 knobs, 2 of them open | the report and the quality list |
| `06_pair_relation.png` | nothing | class and method in one line, photo A; the strip and the quality list are below the window's edge |
| `07_judge_panel_second_look_transcript.png` | the brief and the clips of the next request | the transcript, the verdict, the note: his complaint in one picture |
| `08_director_plan_beats.png` | beats by drag, named knobs, the `--set` table | the plan's identity and idea |
| `09_director_render.png` | 6 settings | 16 measures and 4 plots, one of them inside the window |
| `10_director_resolve.png` | 3 settings | both canvases, the container's outline on B, layers, motion |
| `11_align_review_wipe.png` | 7 sliders that move the photo at once, boxes to keep | the wipe, the score, the overlays |
| `12_align_subject_outline.png` | the match, the outline | 8 facts of the fit |
| `13_align_completed_export.png` | field, window, name, boxes | three views, the filled-in part |
| `14_loop_step_series_scrolled.png` | the frame, by a press on the plot | the step series and one window's shift, after scrolling |

Screen 11 is the only one where a setting changes the picture before a run (`alPreview`, `js/align.js:122`; move, turn and size only).

## D. Controls against read-only facts

His "metadata viewer" holds for the pair and the director flows, and less for the loop and align flows. The count is of one finished job per flow, from the served page; folded parts count, and the shared Judge panel counts once (`e_seams/probe/shots.mjs`, `counts.json`). A fact is a filled table cell or a chip.

| Flow | Controls that change a result | Controls of the view or the review | Facts shown | Facts per result control |
|---|---:|---:|---:|---:|
| loop | 50 | 108 | 214 | 4.3 |
| pair | 14 | 82 | 215 | 15.4 |
| director | 84 | 149 | 1,276 (949 cells are the import's element tables) | 15.2; 3.9 without those cells |
| align | 32 | 107 | 173 | 5.4 |

What the ratio hides:
- 33 of the loop's 50 result controls stand on the plan stage, which shows no clip.
- The Judge panel holds 0 controls that change a result, in every flow.
- A changed knob shows nothing until a run ends, except the align sliders.

## E. Rules, gaps and housekeeping

### Rules a builder must not break

| Rule | Held by |
|---|---|
| the job folder is the only state; browser storage holds conveniences only | `test_page.py:149`, `.claude/conventions/studio.md` |
| a render, a saved plan and a completed export are never overwritten | `runner/process.py:192`, `jobs/plans.py:187` |
| a full render waits for the last round's grade; a page waits for a verdict or his override | `process.py:164`, `views/page.py:65-78` |
| every heavy call is a subprocess of the main venv's python, with its argv in the record | `runner/argv.py`, `process.py:214` |
| no import of a tool or a research script; cv2 in `media/` only; the layer order | `studio/.importlinter` |
| no connection by the server; only `look` starts `claude`, on his press | `AGENTS.md`; an automatic look inside a chain is a new decision |
| a research script gains default-off flags only, byte-identical by default | `STUDIO.md` section 7 |
| `reveal.py` and `transitions.py` change only on the owner's word | the reveal skill's `references/studio.md` |
| `scripts/research/plans/` and `models/` are never written | `jobs/plans.py`, `test_plans.py` |
| one amber button a screen; the page says "you"; every control has a hint of 40 words at most | `test_page.py:37,65`, `test_prose.py:88` |
| originals are linked, never changed | `jobs/store.py:290` |

### Files that two features would both touch

| File | Wanted by |
|---|---|
| `js/viewer.js` | timeline, marks, clips |
| `js/plan.js` | timeline, proposals |
| `js/next.js` | proposals, automatic first result |
| `runner/process.py` | automatic first result, clips |
| `jobs/annotations.py`, `server/routes_align.py` | marks; the route must leave the align flow first |
| `jobs/grades.py` | proposals, marks (the request carries both) |
| `web/index.html`, `core.js` (comment), `test_server.py`, `test_views.py` | every feature: one owner, or edits in turn |

### Gaps

- No real run of the second look exists on a loop, an align or a director job (`STUDIO.md` section 13, 2026-12-27). Proposals for them are UNVERIFIED ground.
- The presses of section 2.2 are read from the code; I drove no new job, since a new job writes into the tree.
- The leg test covers one RIFE leg of two stills. Chains, `sheets`, `slices`, `snap` and `repaint` legs are not tested alone.
- The counts of section D depend on the job opened. They are a ratio, not a measure of use.
- The stronger reviewer I may consult was rate-limited, so no second reader checked this report.

### Processes and files of this track

| Item | State |
|---|---|
| my studio server, pid 55350, port 8461 (its shell 55344) | stopped by pid; gone |
| my headless Chrome, pid 55384, port 9461 (helpers 55391, 55392, 55393, 55397, 55399, 55453; its shell 55378) | stopped by pid; gone |
| six `loop_seq.py render` runs of section 1.5 | ended by themselves; none left |
| `scripts/session_sweep.sh`, plain listing after the stop | none of these pids; the owner's 98416 and 98448 kept; the other rows were the watch chain's or another track's |

Outside my folder, viewing the jobs made my server write derived pictures under `cache/` of the opened jobs of 2026-12-27 and thumbnails of others. No record, plan, request or answer changed. `e_seams/probe/` holds 20 MB of scripts and drafts and can be deleted.
