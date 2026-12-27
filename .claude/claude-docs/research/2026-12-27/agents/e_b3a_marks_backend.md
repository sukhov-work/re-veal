---
reader: the main thread, builders B3b (the page), B1 (the director), B4 (a directed clip from marks); none saw this session
shape: report
date: 2026-12-27
---
# B3a: marks, the server side

State at 15:29: built and driven on a pair and a loop. Stopped by the main thread's hold. The gates are not run on the final files.

## Summary

- He can paint on a photo, and the server turns the stroke into a region, stores it, links it to the same colour on the other photo, and says which settings the marks would set.
- One string of matched points now serves a 480 px draft and a 1920 px render of a pair. The stored points are pixels of the photos, and each run converts them to its own canvas.
- Open: the gates, the drive of an align job and of a pair of one scene, and 35 of 38 mutations.
- Builder B3b must read "Contracts as built". It is the whole interface.

**A correction for the search after the deleted folders.** At 15:21:49 I wrote that my command had edited the old report "at about 15:20:40" and that my test had read reports in both folders. Both statements were wrong. The edit ran at 15:20:03. So `2026-12-27` existed at 15:20:03 and was gone at 15:21:17, when my shell reported its working folder missing. My test reads the renders of `mismatch_3` under any date, and `2026-12-26` holds some, so its pass proves nothing about either folder. I last saw `2026-11-05` myself in a listing before 14:58.

| Acceptance line | State |
|---|---|
| a stroke on the man at the tree, under 2 s, and a "not this" stroke cuts it | met at 15:02: 1.28 s through the route. The engine changed after that and was timed on a busy machine only (2.1 s at a load of 58): time it again |
| two marks on a pair give points on the same things, and a 480 draft holds the string | met |
| two marks on the angel stills give `leg_anchors` that pass the fold test, and a 480 draft renders with them | met, with three colours at once; one colour alone was not driven |
| a job made before today answers an empty list and writes nothing | met in a unit test on new jobs; not asked of an old job on disk |
| `make -C studio qa` and `make -C studio test` | NOT RUN |

## Contracts as built

### `<job>/marks/marks.json` (builder B4 reads this file)

`{"version": 1, "next": 3, "marks": [row, ...]}`. Rows stand in the order the marks were made, so "the later mark wins" is the later row. A removed mark's id is never given again. One row:

```
{"id": "m1",
 "on": {"kind": "photo", "index": 0, "role": "A", "name": "mismatch_3_S.jpg"},
 "colour": "red", "label": "the man in yellow", "meaning": "becomes", "partner": "m2",
 "mask": "marks/m1_r1.png",
 "bbox": [1210, 1388, 1642, 2690],
 "outline": [[1311, 1388], ...], "parts": [],
 "area_share": 0.0337,
 "points": {"centroid": [x, y], "long": [[x, y], [x, y]], "short": [[x, y], [x, y]],
            "left": [x, y], "right": [x, y], "top": [x, y], "bottom": [x, y]},
 "image": {"sha256": "...", "w": 3893, "h": 2775},
 "made_by": {"engine": "grabcut", "asked": "auto", "elements": [], "seconds": 0.62, "argv": ["...", "select", "..."]},
 "strokes": [{"tool": "brush", "pts": [[x, y], ...], "r": 24, "not": false}],
 "rev": 1, "at": "2026-12-27T15:20:11.120"}
```

| Key | Rule |
|---|---|
| every coordinate | full pixels of the photo after EXIF, the size in `image`; for a frame, the frame's own pixels |
| `on` | a photo: `kind` `photo`, `index` its place in the job's inputs, `role` `A` or `B` (null in a loop). A frame of a clip: `{"kind": "draft" or "full", "name": "<render>", "frame": 12}` |
| `mask` | path from the job folder; one 8-bit channel, 0 or 255, at the size of `image`. The name changes with every revision: read this key, never build the name |
| `bbox` | `[x0, y0, x1, y1]`; `x1` and `y1` are one past the last pixel |
| `outline`, `parts` | the largest part of the region as a closed polygon, then its other parts. Holes are in the mask only |
| `points` | the centre, the two ends of the longer and of the shorter axis, and the four extremes, each a hundredth of the region in from its side |
| `partner` | two-photo jobs only: the mark of the same colour on the other photo. Null in a loop, where the colour is matched per step |
| `image` | a mark is stale when `image.sha256` is not the job's input any more (for a frame: when `image.md5_mp4` is not the clip's). `load` adds `stale`; a reader of the file checks it itself |

### Python

| Call | Does |
|---|---|
| `jobs/marks.load(settings, d, job)` | the rows, each with `stale`; writes nothing |
| `jobs/marks.marks_for_request(settings, d, job)` | `{"marks": [...], "overlays": [...]}` for the director's request; both empty, and nothing written, without marks |
| `jobs/marks_changes.changes_from_marks(settings, d, job, sizes=None)` | `{"changes", "notes", "annotations"}`; without `sizes` it knows only the photo sizes that a file of the job states |
| `jobs/marks_space.anchors_for_run(text, job, long, policy)` | a pair's `anchors` string for one run; `runner/argv_pair.py` calls it |

`marks_for_request`: a mark keeps its row without `strokes`, `outline`, `parts`, `rev`, `made_by` and `stale`, and gains `n` (its number on the picture) and `engine`. An overlay is `{"on", "file": "marks/overlay_photo0_<8 hex>.jpg", "path": "<repo-relative>", "size": [w, h], "scale": 0.411, "legend": [{"n", "mark", "colour", "label", "meaning"}]}`. The name follows the content, so an older request keeps its picture. A label in Cyrillic is drawn as written.

### Routes

| Route | Body | Answer |
|---|---|---|
| `GET /api/jobs/<id>/marks` | | `{marks, palette, meanings, tools, engines, photos}` |
| `POST /api/jobs/<id>/marks` | `{on, size, colour, label, meaning, tool, strokes, mark, engine, tolerance}` | `{mark, marks}`; 201 for a new mark, 200 when `mark` names one to go on with |
| `POST /api/jobs/<id>/marks/<mid>` | any of `{label, meaning, colour}` | `{mark, marks}` |
| `POST /api/jobs/<id>/marks/<mid>/remove` | | `{marks}` |
| `GET /api/jobs/<id>/marks/<mid>/mask.png` | | the mask, grey 0 or 255, at the photo's full size |
| `GET /api/jobs/<id>/marks/changes` | | `{changes, notes, annotations}`; nothing is applied |

`GET marks`, a real answer of job `pair_mismatch_2_20261227-150216`, cut:

```
{"marks": [],
 "palette": [{"id": "red", "hex": "#ff4d4d"}, ... 8],
 "meanings": [{"id": "becomes", "hint": "mark.becomes", "flows": ["pair", "loop", "director"], "what": "This thing turns into ..."}, ... 7],
 "tools": ["brush", "click", "polygon", "box", "whole"],
 "engines": ["auto", "elements", "grabcut", "exact", "flood"],
 "photos": [{"on": {"kind": "photo", "index": 0, "role": "A", "name": "mismatch_2_S.jpg"}, "size": [730, 800],
             "crop": [[64.0, 0.0], [666.0, 0.0], [666.0, 800.0], [64.0, 800.0]]},
            {"on": {"kind": "photo", "index": 1, "role": "B", "name": "mismatch_2_F.jpg"}, "size": [964, 1280], "crop": null}]}
```

- `crop` is the part a render shows: four corners, clockwise from the top left. In a loop it is a tilted frame, since the registration turns a still. Null means that the whole photo is shown, or that the part is not known yet (a loop before its registration, an align job).
- `size` null means that nothing here reads the photo (HEIC, RAW). It takes no mark.
- `flows` lists where a meaning sets a value. `look here` has none.

`POST marks`, a first stroke, a correction, "not this object", and the whole photo:

```
{"on": {"kind": "photo", "role": "A"}, "size": [730, 800], "colour": "red", "label": "the man at the tree", "tool": "brush",
 "strokes": [{"pts": [[335.8, 40.0], [343.1, 200.0], ...], "r": 5, "not": false}]}
{"mark": "m1", "strokes": [{"pts": [[219, 640], [547.5, 640]], "r": 25, "not": true}]}
{"mark": "m1", "strokes": [], "engine": "grabcut"}
{"on": {"kind": "photo", "role": "A"}, "colour": "red", "tool": "whole"}
```

| Key | Rule |
|---|---|
| `on` | a photo by `index` or by `role`, or a frame as above. Left out together with `mark` |
| `size` | `[w, h]` the points are counted in: always send the photo's `size`. Another size is a 400, which catches points of the reduced picture on the screen |
| `strokes` | full pixels, never a bitmap; `r` is the brush's radius in the same pixels; a stroke may carry its own `tool`. At most 200 strokes and 20,000 points a mark |
| `tool` | `brush` (points with `r`), `click` (one point), `polygon` (three corners or more), `box` (two opposite corners), `whole` (the whole photo in one press, no strokes; asked by builder B4) |
| `mark` | goes on with that mark: a second stroke adds, a `not` stroke cuts, and a later stroke wins over an earlier one |
| `colour` | one mark a colour and picture. A second one answers 409 with `{"error", "field": "colour", "mark": "m1"}`: send `mark` |
| `label`, `meaning` | left out, a new mark takes those of the same colour on another photo; else no label, and `becomes` |
| `engine` | `auto` when left out: a drawn shape as drawn; the elements of a catalogued photo under the stroke; else a region grown from the stroke. A click without a table floods. `made_by.engine` says which one ran, and `made_by.elements` what it snapped to |
| refusals | 400 with `field`; 409 with a sentence for the reader (an empty region, a HEIC photo, a grown region that covers the whole photo). The mark stays as it was |

`GET marks/changes`, real answers, cut:

```
{"changes": [{"target": "knob", "stage": "render", "key": "anchors", "from": "",
   "to": "A=3893x2775@b40d042b B=2560x1920@bd04d1e7: 1373.9,2000.4,1417.2,1331.3; 1099,2000.4,1227,1331.3; ...",
   "why": "The red marks on both photos give 5 matched points (place alone, since the sizes would fold the picture). They fold the picture on 5.3% of its area.",
   "by": "marks", "mark": "m1"}],
 "notes": [{"text": "The red marks on both photos give ...", "marks": ["m1", "m2"], "used": true}], "annotations": null}

{"changes": [{"target": "plan", "path": "/timeline/1/through", "from": null, "to": [], ...},
             {"target": "plan", "path": "/timeline/1/leg_anchors", "from": null, "to": [{"pairs": [[612.1, 1137.7, 589.2, 1112.1], ...]}],
              "why": "Step 1: from still 0 to still 1, the red, blue and green marks give 15 matched points; the picture folds nowhere.", ...}],
 "notes": [..., {"text": "Step 1 has margin and local, and a chain does not read them.", "marks": [...], "used": false}], ...}
```

- "Use them" posts `{"changes": changes, "by": "marks"}` to `work/changes`. Both answers above passed builder F1's check.
- `annotations` is a list for an align job only. Post `{"annotations": annotations}` to the existing `POST /annotations`, then the changes.
- A note with `used` false says why a mark set nothing. Asked again after "use them", `changes` is empty and the notes end in "It is set already."
- A string of points with `A=... B=...` in front holds pixels of the two photos. A point written `ax,ay,=` keeps its place on the canvas. The run's argv holds the converted string, and the knob in the record holds this one. A string typed by hand passes unchanged.

## What was built

| File | Holds |
|---|---|
| `scripts/research/select_region.py` | `select` (strokes to a mask), `overlay` (a photo with its marks and a legend), `fold` (how far matched points fold the picture). cv2 and numpy only |
| `studio/src/reveal_studio/jobs/marks.py` | the file, the child process, the strokes, the director's part |
| `jobs/marks_space.py` | the canvas of a pair and of a loop, and the string of points |
| `jobs/marks_changes.py` | what the marks set, per flow |
| `media/marks.py`, `views/marks.py`, `server/routes_marks.py` | photo sizes measured in memory, the two views, the six routes |
| `registry/marks.py`, `registry/hints_marks.py` | colours, meanings, tools, engines; every fixed sentence. Builder B3b adds the tools' hints to `hints_marks.py` |

Small edits in shared files: `runner/argv_pair.py` (`argv_render`), `runner/argv.py` (`SCRIPTS`), `config.py`, `.importlinter`, `server/routes.py`, `registry/hints.py`, `tests/conftest.py`, `tests/test_server.py`, `tests/test_registry.py`.

What each meaning sets:

| Flow | Rule |
|---|---|
| pair | "becomes" on both photos: five points a colour (the centre and the ends of both axes). "must not move": nine points that keep their place. A photo marked whole sets nothing and points to a directed clip |
| loop | "becomes" on two neighbouring stills: `leg_anchors` for the step, with `through: []` when it is missing, the border held, and the rows swapped on the way back. A colour on one still slides out or in. "must not move": a `lock_window` box and held points. "only this changes": a `local` box |
| align | "the subject": an outline of at most 24 corners, and the match set to `surface`. "do not cut": a box |
| directed clip | nothing here; builder B4's layer table reads the marks |

Where I left the brief or the design note, and why:
- **A pair of marks gives five points, where the brief asked for three or more.** The centre and the two ends of the longer axis lie on one line, and the tool's deformation then crushes the picture onto that line.
- **Points are stored in photo pixels**, the option the main thread offered. It removes the case where a string meets a canvas of another shape.
- **The region reaches further when it is cut off.** The research engine stops at a fixed distance from the stroke. Mine looks for the reach at half size first. Overlap with the reference rose from 0.47 to 0.75 on the air conditioner and from 0.53 to 0.93 on the yellow paint. It fell from 0.75 to 0.72 on the man in denim.
- **A colour on a photo is one mark.** A second mark of that colour is refused with the id of the first.
- **The palette** has eight colours and no amber, which stays the colour of the next action. These colours are new on the page.

## Tests and their mutations

`studio/tests/test_marks.py` holds 59 tests and runs the real script in tmp folders. All 59 passed at 15:24:55. After that I changed one condition in `jobs/marks_changes.py` (the note "it replaces the one drawn before" no longer counts an outline that a mark made), and no test ran since.

`studio/tests/integration/test_select_region.py` holds 6 tests against the tools themselves; all passed at 15:20. They compare the canvas and the crop with `transitions.py` on 30 combinations. They compare the canvas with real reports of `mismatch_3` and `match_4` at 480 and 1920 px, and the fold test with `loop_seq.py` on five sets. One runs a real registration on two photos of known relation. After that run I rewrapped one docstring.

`tests/test_registry.py`, `test_prose.py`, `test_server.py`, `test_config.py` and `test_pair_flow.py`: 289 passed at 15:21:03. mypy was clean at 15:24, and ruff is clean on my files now.

Every test names its mutation. Of 38 mutations, 3 were applied and each turned its test red: points scaled twice, "not this" left out, the other colours left out. The run was stopped at 15:23. The other 35, of which some need new wording after a refactor, are NOT applied. The script is in the appendix.

## What I drove and observed

My server ran on port 8437. The jobs and pictures named here were deleted with the folder; the numbers were read before that.

- **The man at the tree** (`mismatch_2`, photo A): 1.28 s through the route at 15:02. The region equals the research probe's own (overlap 1.00) and overlaps his layer element by 0.95. Two "not this" strokes took the 24,063 pixels under them to 0. A second colour with `auto` snapped to element 3, "person", in 0.34 s.
- **All 12 research subjects** through the script, before the longer reach: 0.31 to 1.21 s each with process start, photo decoding and PNG writing. Afterwards, at a load of 58: 0.50 to 2.30 s.
- **A pair** (`mismatch_3`, the man in yellow and the man in front): the same string gave the canvas points 165.8,259.1 at 480 px and 662.6,1037.8 at 1920 px. Both reports named the canvas I had predicted. In the clip with the marks the yellow shirt lands on the man in front at frame 15. In the plain clip the man in yellow stays left of him. I looked at both.
- **The two angel stills**, three colours (two cookies, one face), 480 px, plan `angel_a2`. The largest double exposure (`dexp_max`):

| Render | `dexp_max` |
|---|---|
| `angel_a2` as it is, with its margin and its mouth box | 0.0302 |
| the same plan as a chain, without points | 0.0696 |
| the chain with the marks' 15 points and 8 border points | 0.0342 |

So the points halve the double exposure of a chain. They do not beat the plan he accepted, which has a box a chain cannot read. The rows landed on the same things on `k0.png` and `k1.png`; I looked. He has seen none of these clips.

## What is not done

- The gates on the final files, and the mutations above.
- The align flow, a pair of one scene (`match_4`) and the overlay picture were not driven or looked at. Unit tests cover the first and the last.
- HEIC and RAW photos take no mark, because the script reads with cv2 only.
- `reveal-studio check` does not list `select_region.py`: `cli.py` was not on my list.
- For a pair of one scene the fold test measures the marks' points alone, not the photos' own motion that the tool adds.
- With depth-blended registration a near thing is placed by the far fit, so its points can be off by the distance between the two fits.
- The thresholds for "one thing seen twice" (sides within a factor of two, a move under 17 % of the canvas) come from `loop_pin.py` and my judgement, not from graded clips.

## What the design note did not settle

- The size a run will have when a change is written. Solved by photo pixels.
- Where the align flow takes an outline from a change. Ruled by the main thread: `annotations` beside `changes`.
- What `partner` means with three stills or more. I leave it null and match the colour per step.
- A box for the registration and matched points at once. The points fit the old registration, so a note says to run the registration first and ask again.

## What I ran between 15:05 and 15:22

Every time is local, from my transcript. `ROOT` is the repo. My shell started in `ROOT/benchmarks/runs/2026-12-27/studio/agents/briefs` each time, and each command changed the folder itself. I ran no `rm`, `rmtree`, `mv` or `git` command that writes, and I made no link by hand.

| Time | Folder | What |
|---|---|---|
| before 14:58 | `.../agents/e_b3a_probe` | `mkdir -p` of that folder, my only new folder in the tree |
| 15:02 to 15:08 | the same | my drives. The studio made six jobs under `2026-12-27/studio/`, each with links from `raw/` to the originals: `pair_mismatch_2_20261227-150216`, `pair_mismatch_3_20261227-150252` and `-150322` (to `fixtures/`), `loop_angel_20261227-150414`, `-150506` and `-150746` (to `~/Downloads/Telegram Desktop/angel-portrait`) |
| 15:07:43 to 15:08:23 | the same | `srv.sh` (stops my own server by pid, starts it again), then `drive3.py red,blue,green` |
| 15:11:10 to 15:11:20 | `ROOT/studio` | `.venv/bin/pytest tests/test_marks.py -q -x` |
| 15:11:37 to 15:14:40 | `.../e_b3a_probe` | `grow_probe.py`, `grow_probe2.py`: read photos, print numbers |
| 15:14:54 to 15:15:20 | the same | `select_probe.py`: writes 12 PNG files beside itself |
| 15:15:24 to 15:16:30 | `ROOT/studio` | `.venv/bin/pytest tests/test_marks.py -q` |
| 15:16:42 to 15:18:02 | `ROOT/studio` | `.venv/bin/pytest tests/test_marks.py -q --durations=5` |
| 15:18:50 to about 15:19:20 | `ROOT/studio` | `.venv/bin/pytest tests/integration/test_select_region.py -q` |
| 15:19:25 to 15:19:45 | `ROOT/studio` | `.venv/bin/pytest tests/test_marks.py -q -k "whole or click or drawn or other_colours or bad_stroke or heic"` |
| 15:20:03 to 15:21:03 | `ROOT`, then `ROOT/studio` | edited this report in the old folder, then `pytest tests/integration/test_select_region.py -q`, then `pytest tests/test_registry.py tests/test_prose.py tests/test_server.py tests/test_config.py tests/test_pair_flow.py -q` |
| 15:21:17 | none | my next command did not run: the working folder was gone |

After that:

| Time | What |
|---|---|
| 15:22:07 | stopped my server, pid 8984 |
| 15:22:38 | started `mutate_marks.py` in `scratchpad/b3a_mut`. It copies files by their bytes into `scratchpad/b3a_mut/tree`, makes no link and removes nothing. I started it after I had asked for the test runs to stop, because it writes only there. The main thread stopped it at 15:23 |
| 15:23:55 to 15:24:55 | `ROOT/studio`: `pytest tests/test_marks.py -q`, 59 passed. This was after the hold began and before its message reached me |

The two test files stand in the tree: `studio/tests/test_marks.py` and `studio/tests/integration/test_select_region.py`. Their folders are pytest's `tmp_path`. The integration test starts `transitions.py`, `loop_seq.py prep` and `select_region.py` in `ROOT`, each with its output under `tmp_path`.

One more thing I changed outside my list: at 15:01:14 a `ruff format` with the pattern `jobs/marks*.py` also reformatted builder B4's `jobs/marks_plan.py`. The layout changed and the code did not.

`benchmarks/runs/2026-12-27` exists again since 15:25, with `studio/agents/e_b2a_knowledge.md` in it. I did not make it.

## Processes started and stopped

My servers on port 8437: pids 98427, 1282, 3099 and 8984, all stopped by pid. A fifth start did not run. No browser. Every render and test ended by itself, except the mutation run.

## Appendix: the scripts

### `mutate_marks.py`

````
"""B3a: one mutation at a time on a private copy; which tests of test_marks.py turn red. Writes inside this folder only."""
import os, subprocess, sys
from pathlib import Path
R = Path("/Users/yevhens/Projects/personal/reveal-1.5.0"); S = Path(__file__).resolve().parent / "tree"
FILES = [*(R / "studio/src").rglob("*.py"), *(p for p in (R / "studio/src/reveal_studio/web").rglob("*") if p.is_file()), *(R / "studio/tests").glob("*.py"), *(R / "studio/tests/fakes").glob("*.py"), R / "studio/pyproject.toml", *(R / "scripts/research" / n for n in ("select_region.py", "fixture_import.py", "second_look.py", "second_look_brief.md")), *(R / "scripts/research/plans").rglob("*.json"), R / ".claude/skills/no-slop/scripts/slop-check.py"]
EXTRA = [p for p in (R / ".claude/skills/no-slop").rglob("*") if p.is_file()]
def copy(p):
    q = S / p.relative_to(R); q.parent.mkdir(parents=True, exist_ok=True); q.write_bytes(p.read_bytes())
for p in FILES + EXTRA: copy(p)
SR, J = "scripts/research/select_region.py", "studio/src/reveal_studio/jobs/"
M = [
 ("none", None, None, None),
 ("points scaled twice", SR, 'p = np.float64(st["pts"]) * s\n', 'p = np.float64(st["pts"]) * s * s * .9\n'),
 ("not-this left out", SR, 'draw(m, st, s, 2 if st.get("not") else 1)', 'draw(m, st, s, 1) if not st.get("not") else None'),
 ("others left out", J + "marks.py", '"others": _rivals([m for m in rows if m["id"] != mid and place(m["on"]) == place(on)], strokes),', '"others": [],'),
 ("others: shapes round it kept", J + "marks.py", 's["not"] and not round_mine(s)]', 's["not"]]'),
 ("auto sends shapes to grabcut", SR, 'if asked == "auto" and all(filled(', 'if asked == "never" and all(filled('),
 ("tolerance dropped", J + "marks.py", '"tolerance": _tolerance(body),', '"tolerance": 12.0 if _tolerance(body) else 0,'),
 ("table crop offset", SR, 'self.at = self.big[1] / fw, ((self.big[0] - ch) // 2, (self.big[1] - cw) // 2)', 'self.at = self.big[1] / fw, (0, 0)'),
 ("table sha not compared", J + "marks.py", 'same = fixture.is_file() and sha256_file(fixture) == row.get("sha256")', 'same = True'),
 ("exif ignored", SR, 'im = cv2.imread(str(path))  ', 'im = cv2.imread(str(path), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)  '),
 ("earlier strokes dropped", J + "marks.py", '_strokes(body, old["strokes"] if old else [])', '_strokes(body, [])'),
 ("partner by label", J + "marks.py", 'x["colour"] == m["colour"] and place(x["on"]) != place(m["on"])', 'x["label"] == m["label"] and place(x["on"]) != place(m["on"])'),
 ("colour check gone", J + "marks.py", '        _free_colour(rows, colour, on, old["id"] if old else None)\n', ''),
 ("size not compared", J + "marks.py", 'if size is not None and known and size != known:', 'if False:'),
 ("sha of the photo", J + "marks.py", '    if sha != row.get("sha256"):', '    if False:'),
 ("stale read", J + "marks_changes.py", 'if m["stale"]:', 'if False:'),
 ("request file removed", J + "marks.py", '        rows = [row if m["id"] == mid else m for m in rows] if old else [*rows, row]\n', '        (folder / f"{stem}.json").unlink()\n        rows = [row if m["id"] == mid else m for m in rows] if old else [*rows, row]\n'),
 ("GET writes the photo's picture", "studio/src/reveal_studio/media/marks.py", '    out = known_sizes(settings, d, job)\n', '    out = known_sizes(settings, d, job)\n    from reveal_studio.media.pictures import photo_picture\n    [photo_picture(settings, d, job, i) for i in range(len(out))]\n'),
 ("cover offset not halved", J + "marks_space.py", '(rw - w) // 2, (rh - h) // 2', '(rw - w), (rh - h)'),
 ("ratio of A", J + "marks_space.py", 'r = b[0] / b[1]', 'r = a[0] / a[1]'),
 ("other photos accepted", J + "marks_space.py", 'if (held.get("A"), held.get("B")) != (g[2], g[5]):', 'if False:'),
 ("shrink left out", J + "marks_space.py", 'k = s if abs(own - 1) < abs(own - s) else 1.0', 'k = 1.0'),
 ("shrink always", J + "marks_space.py", 'k = s if abs(own - 1) < abs(own - s) else 1.0', 'k = s'),
 ("argv passes the knob as it is", "studio/src/reveal_studio/runner/argv_pair.py", 'knobs = {**knobs, "anchors": anchors}', 'knobs = {**knobs}'),
 ("one line of points", J + "marks_changes.py", 'return [(cx, cy), (x0, cy), (x1, cy), (cx, y0), (cx, y1)]', 'return [(cx, cy), (cx, cy), (cx, cy), (cx, y0), (cx, y1)]'),
 ("turn limit gone", J + "marks_changes.py", 'got[i]["turned_share"] <= TURN_LIMIT', 'True'),
 ("border rows left out", J + "marks_changes.py", 'hold: list[Row] = [(p, p) for p in border]', 'hold: list[Row] = [(p, p) for p in border[:3]]'),
 ("leg back not swapped", J + "marks_changes.py", '    i, j = leg\n    a, b = stills[i], stills[j]\n', '    leg = i, j = min(leg), max(leg)\n    a, b = stills[i], stills[j]\n'),
 ("labels ignored", J + "marks_changes.py", 'if a["label"] and b["label"] and a["label"].lower() != b["label"].lower():', 'if False:'),
 ("soft_a and soft_b swapped", J + "marks_changes.py", 'key = "soft_a" if m["on"]["index"] == i else "soft_b"', 'key = "soft_b" if m["on"]["index"] == i else "soft_a"'),
 ("lock box in full pixels", J + "marks_changes.py", 'xs, ys = [p[0] * w / nw for p in pts], [p[1] * h / nh for p in pts]', 'xs, ys = [p[0] for p in pts], [p[1] for p in pts]'),
 ("local list replaced", J + "marks_changes.py", 'new = [*kept, *(', 'new = [*('),
 ("outline with every corner", J + "marks_changes.py", 'pts = fewer_corners(m["outline"])', 'pts = [[float(x), float(y)] for x, y in m["outline"]]'),
 ("frame kept on the cache", J + "marks.py", '        shutil.copy2(p, kept)\n        return kept, {"sha256": sha256_file(kept)', '        return p, {"sha256": sha256_file(p)'),
 ("overlay channels swapped", SR, 'tuple(int(v) for v in reversed(m["rgb"]))', 'tuple(int(v) for v in m["rgb"])'),
 ("numbers per photo", J + "marks.py", 'n = numbers[m["id"]]', 'n = marks.index(m) + 1'),
 ("route dropped", "studio/src/reveal_studio/server/routes_marks.py", '    _r("POST", MARK + r"/remove$", post_mark_remove),\n', ''),
 ("whole refused", SR, 'if m.all() and engine in ("grabcut", "flood"):', 'if m.all():'),
 ("a long note", "studio/src/reveal_studio/registry/hints_marks.py", 'H("No mark is painted yet.")', 'H("This should probably work once you have painted a mark somewhere on one of the photos.")'),
]
only = sys.argv[1:]
env = {**os.environ, "PYTHONPATH": str(S / "studio/src"), "PYTHONDONTWRITEBYTECODE": "1"}
for name, f, old, new in M:
    if only and name not in only: continue
    if f:
        q = S / f; keep = q.read_text(); assert keep.count(old) == 1, (name, keep.count(old)); q.write_text(keep.replace(old, new))
    p = subprocess.run([str(R / "studio/.venv/bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-x" if f else "-q", "tests/test_marks.py"], cwd=S / "studio", env=env, capture_output=True, text=True)
    if f: q.write_text(keep)
    red = [l.split("::")[1].split(" ")[0].split("[")[0] for l in p.stdout.splitlines() if l.startswith("FAILED")]
    print(f"{name}: {'RED ' + red[0] if red else 'GREEN ' + p.stdout.strip().splitlines()[-1][:120]}", flush=True)

````

### `srv.sh`

````
#!/bin/zsh
# restarts my own server on 8437 (its pid in server.pid)
cd /Users/yevhens/Projects/personal/reveal-1.5.0; P=benchmarks/runs/2026-12-27/studio/agents/e_b3a_probe
[ -f $P/server.pid ] && kill $(cat $P/server.pid) 2>/dev/null; sleep 1
nohup studio/.venv/bin/reveal-studio serve --port 8437 --lock $P/studio.lock --no-browser >> $P/server.log 2>&1 &
echo $! > $P/server.pid; echo "$(date +%H:%M:%S) $!" >> $P/server_pids.txt; sleep 2.5; tail -1 $P/server.log
````

### `api.py`

````
"""B3a drive helpers: the studio's API on my port, and the research strokes in a photo's full pixels."""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[5]; BASE = "http://127.0.0.1:8437/api"
sys.path.insert(0, str(HERE.parent / "e_select"))
def call(method, path, body=None, raw=False):
    r = urllib.request.Request(BASE + path, method=method, data=None if body is None and method == "GET" else json.dumps(body or {}).encode(), headers={"Content-Type": "application/json"})
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(r, timeout=300) as a: b = a.read(); code = a.status
    except urllib.error.HTTPError as e: b = e.read(); code = e.code
    return code, (b if raw else json.loads(b)), round(time.perf_counter() - t, 3)
def get(p, raw=False): return call("GET", p, raw=raw)
def post(p, b=None): return call("POST", p, b)
def lines(ls, w, h, r, no=False): return [{"pts": [[x * w, y * h] for x, y in l], "r": r, "not": no} for l in ls]
````

### `drive3.py`

````
"""Acceptance 3: marks of one colour on the two angel stills give leg_anchors that pass the fold test; 480 drafts before and after."""
from api import *
from drive2 import run
import cv2, numpy as np
SRC = "/Users/yevhens/Downloads/Telegram Desktop/angel-portrait"
def disc(cx, cy, r, n=9): return [(cx + r * np.cos(t), cy + r * .75 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, n)]
THINGS = {"red": ("the left cookie", [disc(.482, .597, .035), [(.455, .597), (.51, .6)]], [disc(.476, .665, .037), [(.445, .667), (.51, .668)]]),
          "blue": ("the left face", [[(.27, .41), (.38, .41)], [(.29, .47), (.38, .47)], [(.30, .51), (.36, .51)]], [[(.27, .46), (.38, .465)], [(.28, .52), (.39, .53)], [(.30, .57), (.37, .575)]]),
          "green": ("the right cookie", [disc(.692, .607, .03), [(.665, .607), (.715, .61)]], [disc(.703, .677, .032), [(.67, .677), (.735, .68)]])}
def wait_render(jid, r):
    while True:
        rec = get(f"/jobs/{jid}/stages/{r['record']}")[1]
        if rec["state"] not in ("running", "cancelling"): return rec
        time.sleep(.3)
def numbers(rec):
    d = ROOT / rec["out_final"]; m = json.loads((d / "measure.json").read_text()); f = json.loads((d / "frames.json").read_text()); rows = f if isinstance(f, list) else f["frames"]
    return {k: m.get(k) for k in ("frames", "canvas", "dexp_max", "step_max", "step_max_at", "seam_step", "md5_mp4")} | {"anchors": sorted({r.get("anchors") for r in rows if r.get("anchors")})}
if __name__ == "__main__":
    use = sys.argv[1].split(","); 
    c, j, _ = post("/jobs", {"flow": "loop", "folder": SRC, "seq": "angel"}); jid = j["id"]; print("job", jid)
    print("marks before the registration:", [n["text"] for n in get(f"/jobs/{jid}/marks/changes")[1]["notes"]])
    print("registration", run(jid, "registration", {"ref": 0, "lock_window": "422,371,582,441;248,478,318,618;757,458,827,538"})["state"])
    print(post(f"/jobs/{jid}/work/changes", {"changes": [{"target": "knob", "stage": "render", "key": "plan", "from": "", "to": "frozen:angel_a2"}]})[0])
    ph = get(f"/jobs/{jid}/marks")[1]["photos"]; print("photos", ph)
    c, r, _ = post(f"/jobs/{jid}/work/render", {"stage": "render", "draft": 480, "name": "a2_plain"}); rec = wait_render(jid, r); print("a2 plain", rec["state"], numbers(rec))
    for col in use:
        label, *both = THINGS[col]
        for i, ls in enumerate(both):
            w, h = ph[i]["size"]; c, m, t = post(f"/jobs/{jid}/marks", {"on": {"kind": "photo", "index": i}, "size": [w, h], "colour": col, "label": label, "strokes": lines(ls, w, h, .009 * h)})
            print(col, i, c, t, "s", m.get("error") or (m["mark"]["id"], m["mark"]["made_by"]["engine"], m["mark"]["area_share"], m["mark"]["bbox"]))
    c, ch, t = get(f"/jobs/{jid}/marks/changes"); print("changes", c, t, "s"); print(json.dumps(ch)[:6000])
    chain = [x for x in ch["changes"] if x["path"].endswith("/through")]
    c, w, _ = post(f"/jobs/{jid}/work/changes", {"changes": chain, "by": "marks"}); print("chain only", c, w.get("error"))
    c, r, _ = post(f"/jobs/{jid}/work/render", {"stage": "render", "draft": 480, "name": "a2_chain"}); rec = wait_render(jid, r); print("a2 as a chain, no points", rec["state"], numbers(rec))
    c, ch, t = get(f"/jobs/{jid}/marks/changes"); c, w, _ = post(f"/jobs/{jid}/work/changes", {"changes": ch["changes"], "by": "marks"}); print("points", c, w.get("error"), w.get("refused"))
    c, r, _ = post(f"/jobs/{jid}/work/render", {"stage": "render", "draft": 480, "name": "a2_marks"}); print(c, r.get("error")); rec = wait_render(jid, r); print("a2 with the marks", rec["state"], rec["knobs"], numbers(rec))
    print("asked again:", get(f"/jobs/{jid}/marks/changes")[1])
````

