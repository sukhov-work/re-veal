# R4: region selection and video inputs, measured feasibility (2026-12-27)

A rough brush stroke becomes a region in 0.03 to 1.6 s with OpenCV alone. The region is good on subjects that stand apart and bad in a crowd. The director's renderer accepts a table made only of painted regions, so a new pair can get elements without the missing layer weights (backlog T166). Two clips and a transition can be joined with the main venv, once both clips have one size, rate and colour matrix.

**Asked of the design**
1. Build the selection in three layers: snap a stroke to an existing element, else `cv2.grabCut` on a crop, else the stroke's own painted area.
2. Let the owner correct with a second stroke and a "not this" stroke. One stroke is not enough in a crowd.
3. Fetch SAM 2.1 as the upgrade. It needs one warmup, probably no torchvision, and an owner decision if it is to run on the GPU.
4. Read clip frames through ffmpeg, not through `cv2.VideoCapture`: cv2 ignores the colour tag phone clips are expected to carry.

**One rule was broken.** At 14:21 my import probe called kornia's `VisualPrompter()` with no arguments, and kornia started to download the original SAM ViT-H. 1.95 GB arrived in `~/.cache/torch/hub/checkpoints/` before I stopped it at 14:24. I deleted that one partial file; the two older files there are untouched. Every later model probe ran with sockets blocked (`e_select/nonet.py`, checked by `nonet_check.py`). For the studio this means: never construct a kornia model without `pretrained=False`.

**How to read the numbers.** MacBook with an M3 Pro, 12 cores, 36 GB. A watch chain ran tests at the same time (load average 5.3 to 8.5), so every wall time is an upper bound. All probe files are under `benchmarks/runs/2026-12-27/studio/agents/e_select/`, called `e_select/` below. Commands run from the repo root as `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python e_select/<script>`. IoU is the overlap of two masks divided by their union: 1.00 is identical. The SAM 3 references are a model's output, not ground truth.

## Part 1. Marking regions on a photo

### 1.1 Classical, no weights

Command: `classical.py`. Results: `classical.json`; strokes: `strokes.json`. Each cell is IoU · seconds at 960 px / at 1920 px on the long side; the time is the median of 3 runs.

| Photo, subject | grabCut on a crop around the stroke | grabCut on the whole photo | Watershed, all colours at once | Flood fill from a click, IoU at 960 | Reference |
|---|---|---|---|---|---|
| mismatch_3_S, man in yellow | 0.65 · 0.22 / 0.63 · 0.95 | 0.57 · 1.15 / 0.41 · 6.97 | 0.14 · 0.02 / 0.21 · 0.11 | 0.03 | SAM 3 |
| mismatch_3_S, man in denim | 0.75 · 0.07 / 0.72 · 0.26 | 0.71 · 0.87 / 0.69 · 3.82 | 0.44 · 0.02 / 0.39 · 0.11 | 0.14 | SAM 3 |
| mismatch_3_S, flag | 0.92 · 0.07 / 0.91 · 0.24 | 0.92 · 0.71 / 0.91 · 3.02 | 0.85 · 0.02 / 0.19 · 0.11 | 0.16 | SAM 3 |
| mismatch_3_S, air conditioner | 0.47 · 0.13 / 0.46 · 0.69 | 0.09 · 1.77 / 0.09 · 7.99 | 0.27 · 0.02 / 0.23 · 0.11 | 0.27 | SAM 3 |
| mismatch_3_S, brick wall | 0.21 · 0.74 / 0.19 · 2.81 | 0.48 · 1.48 / 0.50 · 6.30 | 0.18 · 0.02 / 0.18 · 0.11 | 0.13 | SAM 3 |
| wall_1_S, wall face | 0.85 · 0.79 / 0.85 · 4.32 | 0.94 · 1.49 / 0.93 · 7.40 | 0.87 · 0.02 / 0.96 · 0.08 | 0.65 | my polygon |
| wall_1_S, yellow paint at left | 0.52 · 0.47 / 0.68 · 1.64 | 0.89 · 0.76 / 0.91 · 3.34 | 0.76 · 0.02 / 0.77 · 0.08 | 0.53 | my polygon |
| wall_1_S, dark patch | 0.77 · 0.03 / 0.76 · 0.14 | 0.79 · 1.08 / 0.79 · 4.88 | 0.72 · 0.02 / 0.74 · 0.08 | 0.02 | my polygon |
| match_4_S, graffiti box | 0.83 · 0.97 / 0.89 · 3.20 | 0.88 · 1.33 / 0.86 · 6.16 | 0.76 · 0.02 / 0.86 · 0.11 | 0.00 | my polygon |
| match_4_S, boarded window | 0.97 · 0.17 / 0.98 · 0.42 | 0.97 · 0.88 / 0.98 · 3.61 | 0.91 · 0.02 / 0.97 · 0.11 | 0.22 | my polygon |
| mismatch_2_S, man at the tree | 0.97 · 1.57 / not run | 0.91 · 2.54 / not run | 0.82 · 0.02 / not run | 0.12 | SAM 3 |
| mismatch_6_S, sky with clouds | 0.99 · 0.62 / not run | 0.60 · 11.09 / not run | 0.60 · 0.02 / not run | 0.17 | SAM 3 |

"Not run": the photo is smaller than 1920 px. mismatch_2_S (730×800) was enlarged 1.2 times for the 960 px run.

The settings: `cv2.grabCut`, 5 iterations. On a crop, the stroke is sure subject, pixels within a radius *r* of it are probable subject, up to 2*r* probable background, and the rest sure background; *r* is 30 % of the stroke's shorter side. Strokes of the other colours are sure background. On the whole photo, everything outside the strokes is probable background. The flood fill compares each pixel with the clicked one in Lab, tolerance 12.

**By eye** (overlays `e_select/ov_<photo>_<method>.jpg`, methods `grabring` for the crop, `grabfull`, `watershed`, `flood`):

| Subject | What the crop version gives | Verdict |
|---|---|---|
| Man at the tree, blurred background | follows hair, shoulder and sleeve | good |
| Sky down to the roofs | follows the roof line | good |
| Boarded window | exact | good |
| Flag | whole flag, plus a sliver of the head in front | good |
| Wall face | exact on three sides; runs into the pavement at the bottom | one "not this" stroke needed |
| Graffiti box | the body is right; the plain grey rim, the top and the foot are missing | a box drawn by hand is better |
| Man in yellow, in the crowd | takes mosaic tiles beside his arm, the drinks on the table, loses an elbow | bad after one stroke |
| Air conditioner, white on a white wall | only the fan grille and a strip | bad after one stroke |
| Brick wall behind objects | only a patch around the stroke, because the crop limits it | wrong tool |

Where it fails, plainly:
- **A person in front of a busy background.** Colour alone cannot tell a sleeve from a tile of the same colour.
- **Low contrast.** The whole-photo version leaked from the air conditioner over the bricks: IoU 0.09.
- **A large surface broken up by objects.** The crop radius stops it. The whole-photo version reaches further and still scores 0.50.
- **A click with a flood fill** scored under 0.30 on 10 of 12 subjects. Drop it.
- **More pixels do not help.** For the crop version 1920 px costs 2.5 to 5.5 times the time, and the IoU moves by 0.03 or less on 8 of 10 subjects.

**One correction round** (`followup.py`, part a; overlay `ov_mismatch_3_S_corrected.jpg`), 960 px:

| Subject | One stroke | With 2 to 4 more strokes and 3 to 4 "not this" strokes | Seconds |
|---|---|---|---|
| man in yellow | 0.65 | 0.81 | 0.19 |
| air conditioner | 0.47 | 0.79 | 0.15 |
| man in denim | 0.75 | 0.73 | 0.09 |

The denim figure did not improve because the SAM 3 element includes his trousers and my strokes marked only the jacket.

**Snapping a stroke to an element that exists already** is the best result of the whole probe (`followup.py`, part b; overlay `ov_mismatch_3_S_elements.jpg`). For the 24 photos in `layers_v3`, the element ids under the stroke are read from the table. All five strokes on mismatch_3_S found the one right element (16, 31, 9, 5 and 2) in 3 to 5 ms. Two limits:
- The table of `match_4_S` holds two elements, `building` and `sidewalk`. His graffiti box is not one of them, so the fallback is needed there.
- Element 2 (`building`) also covers the door, the window and the paintings on the wall.

**A soft edge does not repair a wrong region.** ViTMatte's weights are on this laptop. It moved the man in yellow from 0.649 to 0.656 with a 14 px band, and to 0.646 with a 45 px band (`matte_look.py`, `look_matte.jpg`). At 45 px his face became half transparent. Use it only after the region is right.

### 1.2 A model that segments from a click or a box

**Nothing is cached.** I searched the Hugging Face cache, `~/.cache/torch`, `models/`, every `hf_home` under `benchmarks/runs/`, and the disk for weight files named "sam". What exists: Mask2Former tiny (two), ViTMatte small (two), YuNet, Depth Anything V2 Small, DISK with LightGlue, RIFE. T166 stands: `benchmarks/runs/2026-09-28/layers/` is absent.

**The pinned `transformers` 5.17.0 holds the model classes.** Read in the installed package and by import:

| Fact | Evidence |
|---|---|
| Classes for SAM, SAM-HQ, SAM 2, SAM 3 Tracker and EdgeTAM import in the main venv | the import probe of 14:21 |
| `Sam2ImageProcessor` and `AutoImageProcessor` refuse without torchvision, which the main venv lacks | same probe: "requires the Torchvision library" |
| torchvision looks avoidable [INFERRED]: the model ran without it, and the preprocessing is a resize to 1024×1024 and an ImageNet normalisation. Scaling the points and resizing the mask by hand are not written | `sam2/image_processing_sam2.py:370-380`; `matte_source.py` already does the same for ViTMatte |
| The photo's embedding is computed once and reused for each click | `Sam2Model.get_image_embeddings`, `sam2/modeling_sam2.py:1353`; `forward(image_embeddings=…)`, `:1416-1423` |
| Points, boxes and a rough mask are all prompts | `modeling_sam2.py:836, 864, 1386` |
| `Sam3Model`, which `layer_merge.py` uses, takes words; clicks go to `Sam3TrackerModel` | `layer_merge.py:26-30`; `sam3_tracker/modeling_sam3_tracker.py:772, 826` |

**Speed on this laptop, measured with random weights.** Command: `model_speed.py`, output `model_speed.txt`. The arithmetic is the real model's; the masks are meaningless, so this says nothing about quality. "Per click" is 8 points in, one 256×256 mask out (288×288 for SAM 3).

| Model | Parameters | Size at 32-bit | Per photo, CPU | Per photo, GPU (MPS) | Per click, CPU | Per click, GPU |
|---|---|---|---|---|---|---|
| SAM 2.1 tiny | 31.4 M | 126 MB | 0.45 s | 0.14 s | 15 ms | 7 ms |
| SAM 2.1 small | 38.5 M | 154 MB | 0.63 s | 0.17 s | 38 ms | 11 ms |
| SAM 2.1 base+ | 73.3 M | 293 MB | 1.12 s | 0.41 s | 15 ms | 7 ms |
| SAM 2.1 large | 216.9 M | 868 MB | 2.32 s | 0.65 s | 14 ms | 6 ms |
| SAM (original) base | 93.7 M | 375 MB | 1.22 s | 0.57 s | 17 ms | 6 ms |
| SAM 3 Tracker | 458.3 M | 1,833 MB | 5.43 s | 1.62 s | 20 ms | 8 ms |

- The first GPU call is slower: up to 1.9 s per photo and 2.1 s per click.
- The published SAM 2.1 sizes are 38.9, 46, 80.8 and 224.4 M parameters (Context7, `facebookresearch/sam2` README). Mine are 7.5 M lower on all four. I read that constant gap as the video memory modules, which `Sam2Model` leaves out [INFERRED]. The gap also supports my layer settings for small, base+ and large, which I typed from memory; tiny, SAM base and SAM 3 use the package's defaults.
- Download sizes are UNVERIFIED: I computed bytes from parameters and fetched nothing.
- Segmentation quality on his photos is UNVERIFIED for every model here. The nearest evidence is `layers_v3`, whose element edges come partly from SAM 3 prompted by words.
- EdgeTAM and SAM-HQ import but were not timed. kornia 0.8.3 also ships the original SAM and MobileSAM, and it downloads when constructed with its defaults.

**The GPU needs a decision line.** `AGENTS.md` lists MPS inference as permanently out. The reason in `HANDOFF.md` decision 9 is that MPS can return wrong results silently. A warmup into `models/` is limited to the two tools. A research folder with its own manifest, as ViTMatte has, avoids the second limit. On the CPU no line on MPS is needed, and base+ costs about 1.1 s once per photo.

### 1.3 How a worker would be run

**Nothing like it exists.** `runner/process.py:214-221` starts one process per stage with no stdin and sends stdout to `log.txt`; `_wait` (`:256`) treats its exit as the end of the run. The children get their own session (`start_new_session=True`) and outlive the server by design (`server/app.py:74-79`).

Measured with a working prototype (`worker.py`, `worker_drive.py`; grabCut, the man in denim, 960 px):

| Way | Time per click |
|---|---|
| One process per click | 0.29 to 0.30 s |
| Persistent worker, first click | 0.16 s (it decodes the photo) |
| Persistent worker, later clicks | 0.08 to 0.12 s |

For OpenCV alone a process per click is acceptable. For a model it is not: each click would pay the load and the photo's embedding again. ViTMatte alone loads in 2.6 s, hash check and torch import included.

What a worker needs under the studio's rules:
1. A script under `scripts/research/`, run by `.venv/bin/python`. It reads one JSON request a line on stdin, writes the mask to a `.part` file, renames it, and answers one JSON line on stdout.
2. A new class beside the Runner, not a stage: one child, one lock, started on his first stroke. The Runner's records assume a process that ends.
3. Its stderr goes to a log file. stdout stays free for answers.
4. It ends when its stdin closes. The prototype exited 0 in 0.02 s, so it also ends if the server dies.
5. A timeout per request, one restart after a crash, and the script's name in the forbidden-import list of `.importlinter`.

The prototype answered a bad request with an error line and kept running.

### 1.4 Recommendation

**Build now, no download.** On each stroke:
1. If the photo has a layer table, take the elements under the stroke (3 to 5 ms).
2. Otherwise, or when he presses "not this object", run grabCut on the crop at 960 px (0.03 to 1.6 s).
3. Always offer "use exactly what I painted" and the polygon and box that exist today (`web/js/draw.js`).
4. Every colour's stroke is "not this" for the others, and a "not this" brush corrects.

**The simplest version that would work** is step 3 alone: a filled brush or polygon, with no algorithm. Part 2 shows the renderer takes it. The other steps save his time and add no new result.

**Then add SAM 2.1 base+ or large** in the persistent worker, prompted by points sampled along the stroke plus the "not this" points. Trigger: he marks people in crowds and corrects more than once per person. Try it first on the man in yellow and the air conditioner, the two failures above. SAM 3 Tracker is 2.3 times slower per photo than large on the CPU, and I have no evidence that it is better at clicks.

## Part 2. From marks to renderer inputs

**Yes, a painted mask stands in for a SAM 3 element.** I made a table from scratch for mismatch_3 with only painted shapes. On A it holds the man in yellow, from one stroke through grabCut. On B it holds two hand polygons, the front man and the window. `director_render.py` rendered it.

Commands:
```
make_painted.py
painted_table.py mismatch_3 e_select/layers_painted < e_select/painted/spec.json
scripts/research/director_render.py e_select/painted/plan.json e_select/render_draft --max-long 480 --seconds 2 --fps 15 \
  --layers-dir e_select/layers_painted --mattes-dir e_select/mattes_painted
```
Result: 30 frames at 480×360 in 3.2 s, `"unplaced": []`, layer `man_to_man` by `morph_to`. `--resolve-only` took 1.0 s. The log says "INFO matte: no soft matte for mismatch_3_S element 1 (el_1.png); the hard mask is used", so mattes are optional. A second draft used depth parallax, as the owner's round-12 plan of this pair does, and the mattes of the next section: 5.8 s, `matte_fallbacks: []`, and the painted front man listed in `front_elements` (`render_depth/`, plan `painted/plan_depth.json`). In `render_draft/montage.jpg` the bar crowd sits in the painted window and the man in yellow moves onto the front man. This proves the renderer accepts the files; the look of the result is not graded.

### What the renderer reads

| File | Required content | Evidence in `director_render.py` |
|---|---|---|
| `<layers-dir>/<pair>_S/layers.json` and `<pair>_F/` | `canvas`: `[W, H]`; `elements`: list of `{id, group}` | `:182-183`, `:208`, `:431`, `:856`, `:900` |
| `<layers-dir>/<photo>/layers.npz` | one array `element`, unsigned 16-bit, shape `(H, W)`, one id per pixel, 0 for nothing | `:189`, `:217`, `:716`, `:810` |
| `<mattes-dir>/<photo>/el_<id>.png` | optional; 8-bit grey, exactly `(H, W)`; another size is ignored and the hard mask is used | `:212-227` |

The studio also reads `label` and `area_share` for its element list (`views/director.py:78, 95`), and `disparity` from the npz for the disparity overlay only (`media/overlays.py:148`). My from-scratch files hold `id`, `label`, `group`, `route: "painted"`, `area_share`, `bbox`.

### Six traps

1. **The canvas belongs to the pair, not to the photo.** It is `transitions.common_canvas(A, B, 1920, "finish")`, then a centred cover crop. For mismatch_3_S that cuts the 3893×2775 photo to 1920×1440. A PNG at the photo's size must pass through the same crop with nearest-neighbour sampling, and anything painted outside the crop is lost. The page should show the crop before he paints.
2. **One id per pixel.** Two painted regions cannot overlap in one table; the later one wins.
3. **A container is a shape, not an element.** The renderer knows `disc`, `quad`, `rect` and `none` (`SCHEMA.md`, "Container kinds"). A painted window must be reduced to four corners or a circle. I typed the corners; a fit from a free brush region was not tested.
4. **`group` matters.** Elements in the groups person, furniture, ceiling, wall and object stand in front of a container by default (`:855`). A painted region needs a group from him, or `front_groups` in the plan.
5. **One argv builder ignores the job's own table folder.** A director job already records `layers_dir` and `mattes_dir` (`jobs/store.py:442-443`). The overlays and the file route read them from the job (`media/overlays.py:62-85`, `server/handler.py:41-56`). `runner/argv_director.py:99-104` passes the server's setting instead. A job with painted tables needs its own folder in `job.json` and that builder reading it; otherwise painted tables would have to go into the shared `layers_v3`.
6. **The photos must be in `fixtures/`.** The renderer finds them only by the pair's name (`layered_probe.py:152`). It uses `layered_probe.py` for that, the warp and the transport, and for no table (`director_render.py:421, 1125-1126, 1742-1759`), so the absent default folder there does no harm.

### The smallest script and flag

- **A script of about 30 lines**: `painted_table.py` is a working draft. Input: the pair, and per photo a list of `{id, label, group, png}`. Output: the two files above. To add painted ids to an existing table, start from its `element` array and use ids above its maximum [not run].
- **One flag, `--layers-dir`, for `matte_source.py`.** It hard-codes the folder (`LAYERS`, line 44). With that constant changed from my probe, its own functions made mattes of both painted men in 0.65 s each on the CPU, plus 2.6 s to load (`followup.py`, part c; files in `mattes_done/`). Its `run` command already has `--out`.
- `annotations.json` stores polygons and boxes with two roles for the align flow (`jobs/annotations.py`). Strokes, colours and the pair flow's roles are not in it yet.

## Part 3. Video clips as inputs

### 3.1 Read, extract, join

Pinned: `opencv-python-headless` 5.0.0.93 and `imageio-ffmpeg` 0.6.0, which bundles ffmpeg 7.1 and no `ffprobe`. The `ffprobe` on this laptop comes from Homebrew and is not a dependency. Commands: `clips.py`, `clips2.py`, `clips3.py`, `clips4.py`, `clips5.py`; output of the first in `clips.txt`. Run `clips.py` before the others: they read files it makes, and I deleted the large ones.

**Reading and the last frame**

| Clip | cv2 reports | Decoded | Seek to frame n−1 gives the last frame |
|---|---|---|---|
| `2026-10-20/director_r12/mismatch_3_r12_c1/transition.mp4` | 1920×1440, 30 fps, 90 | 90 | yes, 0.27 s |
| `2026-10-20/loop/loop_glide5.mp4` | 1588×1920, 30 fps, 25 | 25 | yes, 0.10 s |
| made: HEVC with sound and a turn tag | 720×960, 30 fps, 90 | 90, turned upright | yes, 0.08 s |
| made: uneven frame times | 960×720, "25.9551 fps", 77 | 77 | yes, 0.08 s |

- The seek worked on all four, and `ffmpeg -sseof -1 -i clip -update 1 last.png` gave the same frame. The safe rule is still to decode to the end and keep the last frame: 0.25 s for 90 frames at 1920×1440, and it does not trust the header's count.
- For uneven frame times cv2 reports an average rate. The frame times themselves must come from ffmpeg.

**What the tools write.** `transitions.py:1379-1392` (`FrameEncoder`): libx264, preset medium, CRF 18, yuv420p, `+faststart`, no sound, no colour tag. `reveal.py:1979-1983` is the same. `loop_seq.py:1902-1904` uses CRF 14.

**Joining clip 1, a 1 s transition and clip 2** (90 + 30 + 25 = 145 frames; the transition took 5.6 s with `transitions.py pair end1.png start2.png --seconds 1 --fps 30`):

| Way | Exit | Seconds | Frames | Result |
|---|---|---|---|---|
| Stream copy of the three files as they are | 0 | 0.17 | 145 | **broken without an error**: cv2 repeats the transition's last frame for all of clip 2; ffmpeg stretches clip 2 to clip 1's shape |
| Stream copy after clip 2 is re-encoded to clip 1's size, rate and settings | 0 | 0.16 | 144 | all 144 decoded frames are identical to the decoded inputs; converting clip 2 with `fps=30` had already lost 1 of its 25 frames |
| All frames through `FrameEncoder`, CRF 18 | 0 | 3.0 | 145 | one more generation: median 40.5 dB, lowest 36.9 dB, 10.5 MB |
| Same, CRF 14 | 0 | 3.2 | 145 | median 41.6 dB, lowest 38.3 dB, 15.3 MB |
| One ffmpeg command, `concat` filter with `fps=30` | 0 | 2.5 | 142 | loses 3 frames, near the joints and the end (`clips5.py`; the neighbours there are too alike to name them exactly) |
| The same command without `fps=30` | 0 | not timed | 145 | complete |

**The joint shows one picture twice.** The transition starts on clip 1's last frame and ends on clip 2's first, so the join holds each of them two times. The transition's end frames are 38.7 and 40.5 dB from the clips' frames, not byte-equal, because each was encoded separately. In the CRF 14 join, frames 89 and 90 differ by 43.0 dB, and 119 and 120 by 41.5 dB. Drop the transition's first and last frames when joining, which gives 143 frames here [not run]. Plan row UI4 asks for byte-equal endpoints, and only the stream copy keeps the clips' own frames that way.

So a join copies only when every part already has one size, rate and encoder setting; otherwise it re-encodes. Always count the frames after a join: exit code 0 proved nothing twice here. I did not find why the `fps` filter loses frames.

**Colour.** cv2 ignores a clip's BT.709 tag, and ffmpeg honours it (`clips3.py`). For a clip tagged BT.709:

| Colour | True RGB | cv2 reads | ffmpeg reads |
|---|---|---|---|
| red | 200, 30, 40 | 182, 10, 39 | 199, 30, 39 |
| green | 40, 170, 60 | 47, 189, 62 | 39, 170, 60 |
| skin | 205, 155, 125 | 197, 150, 125 | 204, 155, 125 |

On the tools' own untagged clips the two agree to within 3 levels. A phone clip read by cv2 would jump in colour at the joint. Read clips through `ffmpeg … -f rawvideo -pix_fmt bgr24 -`, and pick one matrix and tag for the joined file.

**Recommended path**: decode each part with ffmpeg to the canvas, resample the times in our own code, write all frames once through one encoder at CRF 14 to 18, then count. Sound is dropped by both encoders today. Plan row TR4 with PyAV (backlog T8, approved by the owner) covers exact frame times; the measurements above need no new dependency. The ffmpeg `xfade` filter stays out (decision 6).

### 3.2 Motion at the joint

The transition is made from two stills, so motion stops at both ends. Nothing was built or rendered for this table; "needs" is read from the code.

| Option | In the repo | What it gives | What it needs |
|---|---|---|---|
| Two stills (the pair flow) | `transitions.py pair` | works today; a visible stop at each end | nothing |
| Overlap: the transition's A and B are moving frames | no: `render_pair` takes two images | motion continues through a dissolve or wipe | a renderer that takes a frame per time step; the flow computed per step, or once and carried |
| RIFE in-betweens across the cut | `rife_probe.py` (`rife_at`), `loop_seq.py:640` | generated frames between two frames; still starts and ends on stills | frames that are close. Its own probe pair at 138 px median displacement had only 8.8 % of matte pixels with consistent flow (`2026-10-21/rife/arm1_k1_k3_n7/report.json`) |
| The loop's chain, one speed profile over many stills | `loop_seq.py:776` (`frames_chain`) | no stop at the inner stills | the last frames of clip 1 and first of clip 2 as the chain's stills; the profile matched to the clips' speeds |
| Slow the clip's end into the transition | no | hides the stop | retiming; RIFE for the added frames |

RIFE took 0.34 s a frame at 602×800 on the CPU (same report). Its frames are generated content and must be labelled.

### 3.3 Photo-only assumptions in the studio

Paths are under `studio/src/reveal_studio/` unless they start with `scripts/` or name a tool.

| Place | Assumption |
|---|---|
| `jobs/store.py:78-79` | a loop job's inputs are `.jpg` and `.jpeg` files of a folder |
| `jobs/store.py:204-210` | "developed JPGs, need 2 or more" |
| `jobs/store.py:221-222` | every link is named `<nn>.jpg` |
| `jobs/store.py:254-267` | a fixture pair is two files `_S` and `_F`, any suffix, no check of the kind |
| `jobs/store.py:270-287` | `PHOTO_EXTS` and `_photo`: any other suffix is refused with 400 |
| `jobs/store.py:290-302` | an input row holds name, path, hash and bytes; no kind, frame number, rate or length |
| `media/pictures.py:17, 46, 56` | `PHOTO_SUFFIXES`; the picture comes from `cv2.imread` |
| `media/pictures.py:99-125` | thumbnails `raw/<i>` through `cv2.imread` |
| `views/pair.py:42, 260` · `views/align.py:47, 345` | `THUMB_SUFFIXES` decides whether a tile has a picture |
| `media/overlays.py:137` | the director's base picture through `cv2.imread` |
| `jobs/annotations.py:3-10` | a shape belongs to one still, `A` or `B`, with no frame number |
| `runner/argv_pair.py:30-38` · `argv_align.py:57-65` · `argv_common.py:30-32` | exactly two inputs with the roles A and B, passed as files |
| `runner/argv_director.py:114-127` | the two photos as the renderer finds them under `fixtures/` |
| `runner/argv_loop.py:34-47` | `prep` gets the folder of linked JPGs |
| `web/js/panels.js:57-58` | `SHOWN_PHOTO`, a suffix test |
| `web/js/pair.js:114-115` · `align.js:459-460` | two path fields, one for each photo |
| `transitions.py:269-272, 312` · `scripts/research/loop_seq.py:457` | the tools refuse other suffixes themselves |

The import stages of the pair, align and director flows are `builtin` and run no script (`registry/align.py:138-141`, `registry/director.py:34-37`, `registry/pair.py:36`): the job's creation in `jobs/store.py` is the import. `import_fixture` copies two files by suffix (`scripts/research/fixture_import.py:106`).

**The smallest way in**: extract the chosen frame to a PNG in the job folder and hand that PNG to the flow as a photo. Record the clip's path, hash and frame number in the input row. Everything after `store.py` then stays as it is. This is also what `d_research.md` part 4 proposes for the first video option.

What helps already: the server knows `.mp4` (`server/handler.py:32`), but not `.mov`, which it would send as `application/octet-stream`, and `media/pictures.py:86` decodes a render's frames into a cache.

## Part 4. Confidence and gaps

| Claim | Confidence | Why |
|---|---|---|
| The renderer accepts a table of painted regions only | 95 % | rendered twice, with and without depth and mattes; one container kind (`quad`), one transform (`morph_to`), 480 px |
| grabCut on a crop is good on separated subjects, bad in crowds | 85 % | 12 subjects, 5 photos; I drew the strokes, not the owner |
| SAM 2.1 times on this laptop | 85 % | real arithmetic with random weights, 3 repeats, other work running |
| SAM 2.1 would fix the two failures | 50 % | no weights, not run |
| The joining rules | 90 % for the tools' clips; 50 % for phone clips | no phone clip was read |

Not done or not known:
- **No real phone clip.** The HEVC, turned and uneven clips were made from a tool's own render. HDR (10-bit HLG), 60 fps, long clips and sound kept in sync are UNVERIFIED.
- **No quality test of any click model**, and no check of whether the SAM 3 repository needs an accepted licence to download.
- **The references are imperfect.** SAM 3's element 16 misses the man's raised hand, which grabCut kept, so that row understates grabCut. My polygons for the wall and the box are drawn by eye.
- **mismatch_3_S strokes** were scored inside the pair's crop only.
- **No stroke came from a browser.** Drawing and undo were not tested. The server refuses a body above 2 MB (`config.py:26`), so the page should post the strokes as points, not a mask picture.
- **Why ffmpeg's `fps` filter loses frames** in the join is not explained; on each clip alone, with timestamps passed through, it lost none (`clips2.py`).
- **Tool failures**: two probe scripts failed once and were fixed (an ffmpeg frame selection; a preview over-drawn text). Neither affects a number above.
- **No cold reader** read this report.
