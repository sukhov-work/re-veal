---
reader: the main thread that decides whether phase D fits, then the two builders of its first slice, cold
shape: report
date: 2026-12-26
---
<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/d_research.md (gitignored). Its author is the phase D research subagent (Opus 5.6). Its brief is briefs/w3d_phase_d_research.md. The evidence stays beside the original: one ssh probe of the box, quoted in the report. For the record: the owner answered its first three questions the same evening; nothing of it is built. This is a research artifact, so its claims carry their author's own confidence and gaps. -->
<!-- Written by the researcher of the phase D brief (w3d_phase_d_research.md), Opus 5.6. Read-only: no file of the repository was edited, no warmup ran, nothing was started on the box. The one ssh probe the brief allows ran at 12:54 GMT by the box's clock. -->

# Phase D of the studio: the box, the models, snapped annotations, the stitch

## Summary

Verdict: phase D does not fit beside today's work. Its first slice is large, changes the Runner's rules, and waits for two answers of the owner and for the align panels. Build it next, in six slices. The first is "improve on the box": one stage in every flow that sends a picture and a prompt to the second machine and brings the result back beside its input. It alone meets the acceptance line of phase D in `STUDIO.md` section 9. The model warmups can wait: all five sets of local weights match their manifests today.

Asked of the main thread:
1. Put the questions of part 6 to the owner. The first two block the build of slice 1.
2. Give slice 1 to two builders, with the contracts of part 5 and the ownership table. It starts after the align panels are done, because it hooks into the same page files.
3. Decide nothing yet on slices 3 to 6; each waits for a result or a missing input that part 5 names.

Open: the model he wants by default, whether the studio may reach the box on his press, and the width of the quiet windows.

Terms:
- The box: the owner's second machine, `ssh strix` (`mem:project/strix-halo-box`).
- The recipe: `scripts/research/strix_keyframe.sh`, which makes one picture on the box in a container.
- The hold file: `~/halo-hold` on the box. While it exists the box does not suspend itself.
- The driver: a new script on this laptop, `scripts/research/box_image.py`. The box script: a new file, `scripts/research/box_side.sh`, that the driver copies to the box.
- A record: one run of a stage, `stages/<stamp>_<name>/stage.json`. The Runner: `runner/process.py`. An item: one picture asked of the box; it is one record.
- Paths without a folder are under `studio/src/reveal_studio/`.

## Findings: phase D

### Key facts

1. **The design names another default model than the owner does.** `STUDIO.md` sections 2 and 5, written on 2026-11-04, say FLUX.2 klein 9B Q8_0 and cite no ruling for it. His words of 2026-10-17 are: "i liked `FLUX.3 image klein, distilled, bf16 (16 steps, cfg 1.0)` lets stick with it for now" (`DECISIONS_ARCHIVE.md:202`, 2026-10-17, ninth line). `DECISIONS.md` calls it "the image model of record", and I found no later line that goes back to klein.
2. **The recipe on the box is old.** `~/keyframes/strix_keyframe.sh` has sha256 `91e19c6d…` and knows no FLUX.3. The repo's copy has `d4cfd0ee…`, the hash the October report gives for `strix_keyframe_flux3.sh` on the box. The studio must send its own copy and check the hash.
3. **The box's clock is two hours behind the laptop's.** The box runs on GMT, the laptop on EET (UTC+2; `date` on each). Every rule about 05:00, 06:00 and 18:00 is in the box's time, so the pre-flight reads the time from the box.
4. **Two byte anchors for an acceptance run exist on this laptop.** The reference pictures, the prompt files and the outputs are in the tree. A FLUX.3 picture of 183 s has md5 `b531e765d670976a1ef9d5f959494c08`; a klein 9B picture of 34 to 54 s has sha256 `8533f5fb…`. I hashed both outputs today.
5. **Only the director flow can use a generated picture today.** Its plans take `keyframes` by path (`scripts/research/plans/SCHEMA.md:119-120`), and a render hashes each one as a helper (`runner/argv_director.py:128-131`). The loop, the pair and the align flows have no input for one.
6. **New layer tables cannot be made on this laptop now.** The folder with the 8.3 GB of layer weights and their environment, `benchmarks/runs/2026-09-28/layers/`, is gone; its parent last changed on 4 December. I found no copy of its models (OneFormer, CLIPSeg, Grounding DINO, SAM) in the repository or in the ten models of `~/.cache/huggingface/hub`. The 24 photos in `layers_v3` keep their tables.

### The box as the probe found it (2026-12-26, 12:54 GMT)

| What | Value |
|---|---|
| up since | Thursday 2026-12-24, 05:00, which confirms the weekly reboot (`halo-reboot.timer`: next on Thursday at 05:00) |
| hold file | none |
| free memory | 45.2 GiB of MemAvailable; 60.4 GiB of GPU memory free |
| running | two `llama-server` processes; no keyframe job |
| models | `models_flux3` (5 files), `models_klein9` (3), `models_klein` (4), `models` (4, the 4-bit Qwen set) |
| disk | 611 GB free |

## Part 1. The models panel

**Today.** `views/models.py:18-23` lists four manifests and adds two rows for the director's layer tables and mattes. A row is "ready" when its manifest parses as JSON (`models.py:26-39`). Missing weights with a manifest in place would still read "ready", while the tools themselves check each file's size (`reveal.py:400`, `transitions.py:672`). The rail prints "6 of 6 models ready" and opens into names with a chip (`web/js/rail.js:42-43`, read at 15:01 while a builder works on the page). The hint says "The studio never downloads one: a missing model is fetched from the shell" (`registry/hints_shell.py`, `control.models`).

| Model | Manifest | Weights | Warmup | Its network use |
|---|---|---|---|---|
| Reveal's matcher (DISK, LightGlue) | `models/MANIFEST.json` | `models/hub/checkpoints/`, 52.0 MB | `.venv/bin/python reveal.py warmup` (`reveal.py:2958`) | downloads what is missing [INFERRED from torch's cache; not run] |
| depth (Depth Anything V2 Small) | `models/DEPTH_MANIFEST.json` | `models/depth/hub/`, 99.2 MB | `.venv/bin/python transitions.py warmup` (`transitions.py:1490`) | asks Hugging Face on every run; takes the repository's newest revision |
| RIFE v4.26 | `benchmarks/runs/2026-10-21/rife/RIFE_MANIFEST.json` | the same folder, 47.5 MB | `.venv/bin/python scripts/research/rife_probe.py warmup` (`:89`) | pinned revision and commit; always reads two files from GitHub |
| mattes (ViTMatte, two sets) | `benchmarks/runs/2026-10-17/mattes/MATTE_MANIFEST.json`; not in the panel's list | `mattes/hf_home/`, 206.6 MB | `.venv/bin/python scripts/research/matte_source.py warmup` (`:61`) | asks for the newest revision on every run |
| faces (YuNet) | `benchmarks/runs/2026-10-18/face/FACE_MANIFEST.json` | the same folder, 0.2 MB | none; the file was fetched by hand on 2026-10-18 | — |

I compared every file with the sha256 in its manifest: all five sets are intact.

**What the rules say.** The runtime never downloads; only the two tools' `warmup` write under `models/` (`AGENTS.md`, "Build / test / run" and "Hard constraints"). `STUDIO.md` section 0 allows a subprocess to open a connection "on an explicit warmup click". `AGENTS.md` does not have that exception, and it says the studio writes only under `benchmarks/runs/` and the job folders. Today's fixture import needed his ruling and a sentence there for the same reason. A warmup button needs both too.

**The task's shape.** A warmup prints no `PROGRESS` line and no `FAILED:` line. It exits 1 with a plain last line, for example "Could not prepare the depth model: …" (`transitions.py:1526`). So the Runner writes `failed` with that line as the reason, and the page can show elapsed time only. A warmup has no job. Its record would live in `benchmarks/runs/studio_tasks/stages/`, a folder the restart check also reads. The Runner's rule for a script that writes in place fits it: the manifest is the terminal file, and the previous one is kept beside the record (`runner/process.py:150-157`).

**One trap.** A second warmup of the mattes or of the depth model can bring other weights, since neither pins a revision. Every recorded md5 of a render with depth or mattes would then be in doubt. The panel must offer a warmup for a missing row only.

## Part 2. The box queue

### The commands per model

The usage comment in the recipe is not enough to run it. These are the values that ran (`fx_run.sh`, `kf_run4.sh`, copies under `benchmarks/runs/2026-10-17/flux3/scripts/` and `benchmarks/runs/2026-09-27/keyframes2/box/`):

| Key | Environment of `strix_keyframe.sh REF_A REF_B\|- NAME` | Memory it needs | Wall times measured |
|---|---|---|---|
| `flux3` | `MODEL=flux3 MODELS=~/keyframes/models_flux3 FLUX3_LLM=qwen3vl_4b_bf16_lm.safetensors` | 26 GB | 180–203 s at 608×800 and 309–392 s at 1024×768 with two pictures; 312 and 351 s at 1024×1280 with one |
| `klein9` | `MODEL=klein MODELS=~/keyframes/models_klein9 KLEIN_DIFFUSION=flux-2-klein-9b-Q8_0.gguf KLEIN_LLM=Qwen3-8B-Q8_0.gguf` | 24 GB | 34–54 s at 608×800; 68–95 s at 1344×768; 89–136 s at 1344×1008 |
| never offered | `MODEL=qwen`, the recipe's default, is Qwen Q4_K_M | — | his rule: no 4-bit quants |

Both also take `IN`, `OUT`, `W`, `H`, `SEED`, `PROMPT` and `DOCKER="sudo -n docker"`. Three traps:
- `FLUX3_LLM` must be set. The recipe's default encoder file is rejected by the container (`strix_keyframe.sh:31-34`).
- The memory need is computed by the recipe from the file sizes, in whole GB plus 6 (`:60-74`). The "26 GB floor" of the design is right for FLUX.3 only.
- Every run used multiples of 16 for W and H. The largest sizes that finished are 1024×1280 and 1344×1008. One run at 1920×1440 failed after 45 s in the GPU budget, with 15.39 GiB still free.

### Who may use the box, and when

- One item at a time. The box also serves the owner's other project.
- The hold file is needed: the box checks every 5 minutes and suspends after 15 idle minutes. Its check looks at logins, load, builds and language-model requests, never at a container (`halo-idle-suspend.sh` in the epistemic-filter repository).
- The Thursday reboot at 05:00 is a fact. The reloads at 06:00 and 18:00 were inferred in September. Restarts at 18:00:45 and 18:12:01 were seen on 2026-10-17 (`research/2026-10-17/flux3_run.md`, Gaps). The probe of today says nothing about them.
- The design says an hour around each; its reviewer in November said 30 minutes (`research/2026-11-04/lens1_feasibility.md`, item 5). With an hour, 19:00 to 21:00 on the laptop's clock is closed every evening.

### What can go wrong, and what answers it

| Failure | Answer in the design |
|---|---|
| the hold file outlives a killed run or a reboot | the file names its item, so the studio can tell its own from his and offer to remove it |
| his hold, or another session's | the item is refused with the time the file was made; the studio never removes it |
| the container goes on after a cancel | the container has a name and the box script stops it by that name; the memory guards of the earlier wrappers killed every container |
| `timeout 45m sudo docker …` may not be able to stop a root process [UNVERIFIED] | the box script has its own time limit and stops the container itself |
| the laptop sleeps or the server stops | the item runs on the box without a connection; the driver reads a state file and picks the result up |

## Part 3. "Improve on the box" in each flow

| Flow | Pictures it may send | What can use the result today | What is missing |
|---|---|---|---|
| director | the two photos, `canvas_A.png` and `canvas_B.png` of a resolve, any frame of a render | a plan's `keyframe_chain`, by path; the page labels it by `--keyframes` (`director_page.py:29-34`) | a button that puts the path into a new plan |
| align | the two photos, the aligned stills, `before_full.jpg`, a frame of an export; the completed BEFORE | nothing | section 14's fill: an option of `wall_pairs.py render-after` (below) |
| loop | a registered still, a frame of a render | nothing | a still marked as generated in `prep` and in `frames.json`; without it a generated still would count as a photo |
| pair | the two photos, a frame of a render | nothing; `transitions.py` takes two photos | a mark on a job whose photo is generated |

**How the result enters the job.** It is saved in the job with its prompt, seed, model and hashes. It carries the violet mark wherever it is shown (`DESIGN.md:146`), and the panel says it is generated. His three conditions of 2026-09-29 stand under it as a sentence: realistic for the scene, at least half of the objects original and consistent, no new objects (`DECISIONS_ARCHIVE.md:179`). His eye decides; the studio makes no claim that they hold.

**Where the prompt, the seed and the size are set.** They are knobs of the stage. The prompt field starts with the text the runs of September taught (`research/keyframe-prompting.md`, sections 2 and 5.6): "Edit image 1. … Keep everything not mentioned exactly as it is in image 1. …, no new people, no new objects, no split screen, no border, no text." The seed starts at 20260926 and the long edge at 1024, both the recipe's defaults (`strix_keyframe.sh:49,76`).

**Section 14's fill.** On `wall_1` BEFORE is real on 79.0 % of AFTER's frame, so the rule of 90 % applies; on `wall_2` it is 97.9 % (`c_design.md`, acceptance of part 4). Two reasons to test it before building it:
- The frame is 4032×3024 and the box has finished no picture above 1.36 megapixels, so the ground would be enlarged about three times.
- The model has no mask. It moved the picture outside the wanted zone by 14.15 and 15.14 levels on average (`TRANSITIONS.md` section 13.12), so the join needs a colour match.

One run on `wall_1` and one composite by hand answer both, before any option is written.

## Part 4. Snapped annotations and the stitch

**Annotations snapped to layer ids (plan row UI3): not in the first slice.** What exists: tables for 24 photos (12 pairs), mattes for 14 photos, the element overlay and the id maps (`media/overlays.py:143-146`). `annotations.json` exists since today, with two roles and routes that answer align jobs only (`server/routes_align.py`). What it needs:
- the element under a point or a polygon, read from the id map, and the shapes in the table's canvas pixels, not the photo's;
- the roles of the design of 2026-10-20 (`anchor`, `lift`, `protect`, `target`). Two plan knobs take a list of element ids today, `parallax_A_elements` and `front_ids` (`scripts/research/plans/SCHEMA.md:114-118`);
- for a new photo, the layer weights, which are gone from this laptop.

**The sequence stitch and video endpoints (plan row UI4): not in the first slice.** `director_stitch.py` does not exist. The stitch needs one canvas over every pair of a sequence and endpoints equal byte for byte. The first video option is small and needs no stitch: take a clip's first or last frame as a photo, with the clip's hash and the frame number in the job. The third option waits for the decision on a video library.

## Part 5. The design

### Options for the queue

| | A: a driver process per item, run by the Runner (recommended) | B: a queue thread inside the server that calls ssh |
|---|---|---|
| The server opens no connection | holds: the driver does | broken, or read loosely |
| Survives a server restart | today's re-attach by pid does it (`process.py:468-490`) | new code to rebuild the queue |
| Progress, log, cancel, `.part`, md5s | the Runner's, unchanged but for one number | new code |
| Two servers at once | an order kept in files, whichever server started the item | a lock between servers |
| Cost | one waiting python process per queued item | none |

The simplest version that works today needs no code: a session reads a request and runs the box, as in October. `POST …/requests/keyframe` is accepted already (`jobs/grades.py:17`), though the page has no button for it. It fails his order for a stage he can press himself.

### Decisions

| # | Decision | Why (source) |
|---|---|---|
| 1 | One stage, `improve`, titled "improve on the box", defined once in the shared table. An item is a record of that stage in its job. | his answer 6 of 2026-11-04: "same as in other flows"; the shared verdict stage (`registry/common.py`) |
| 2 | The stage is in no flow's stage list. The job view carries it under its own key, `improve`, and the page draws its tile once an item exists or the panel is open. `stage_def` falls back to the shared table, as `identity_of` does (`flows.py:51`). `STAGE_NAMES` becomes the flows' names and then the shared ones, so a hint may name the stage. `GET /api/registry` gains the key `shared`, which gives the page the stage's knobs. | the pinned loop snapshot counts the tiles; "a stage the flow does not need is absent" (`STUDIO.md` section 3). Two pinned tests change with it, on purpose: the stage names as the union of the flows (`tests/test_flows.py:38-44`) and the shared table's content (`:49`) |
| 3 | The Runner starts the driver as any script stage. Only the driver calls `ssh`. | `AGENTS.md`: the server opens no connection; section 0 allows the box's `ssh` in a subprocess |
| 4 | The default model is `flux3`; `klein9` is the quick choice. No other key is accepted. | his words of 2026-10-17 (fact 1); his rule on 4-bit quants. Question 1 |
| 5 | `remote_queue.json` is not built. The order of items is kept in `benchmarks/runs/box/queue/`, one small file per waiting item. The oldest whose process lives goes first. | one item at a time spans jobs and servers; a file per job cannot order them. Amends section 4 |
| 6 | The driver waits, with the reason shown, for its turn, for a pause and for the end of a quiet window. It refuses at once when the box does not answer, when a hold is there, when memory is short, or when a model file or the container's image is missing. | the first three end by themselves; the others need him |
| 7 | The check reads the time, the hold, the memory, the containers and the image digests from the box in one call. A run may start when its expected end plus 5 minutes is before the next quiet window. | fact 3. Question 3 sets the width; the 5 minutes are my choice. A missing image would make `docker run` download 564 MB unasked |
| 8 | Every item sends its own folder: the recipe, the box script, the pictures, the prompt as a file. The box checks the sha256s before it starts. | fact 2; the prompt is his text and the box's login shell is zsh |
| 9 | The hold is made by the box script in one step that fails when the file exists, with the item's id as its text. The script's exit trap removes it only if the text is still its own. | past wrappers used `touch` and `rm -f`, which overwrite and delete someone else's hold |
| 10 | The container is named through `DOCKER=./docker_named.sh`, a three-line file in the item's folder. The recipe is not edited. | the recipe stays the reference whose bytes the anchors pin |
| 11 | A record's cancel waits up to 25 s for this stage, from a field `grace_s` in the registry (5 s elsewhere). The driver stops the container and confirms that the hold is gone. | the Runner kills after 5 s today (`process.py:520-525`); an ssh round trip may take longer. The 25 s are my choice |
| 12 | An improved picture is never overwritten: the stage carries the flag `keep` that the wall stages bring today (`c_design.md`, decision 46). | a run costs minutes |
| 13 | A rerun of the registration ignores a running `improve` record. | `process.py:124-127` blocks it for any running record; the driver copies its picture first and reads no prep |
| 14 | No ssh runs without his press. `GET /api/box` returns the last check with its age; a button makes a new one. While an item runs, the driver asks every 10 s. | section 0; 10 s is my choice, since a step takes 2.5 to 18 s |

### Contracts of slice 1

**The driver** (`scripts/research/box_image.py`; the main venv; `transitions.load_image_rgb` reads HEIC and JPEG):

```
make     .venv/bin/python scripts/research/box_image.py make --out <job>/improve/<name>.part --record <record folder>
         --ref <path[@frame]> [--ref2 <path[@frame]>] --prompt-file <record folder>/prompt.txt
         --model flux3|klein9 --long 1024 --seed 20260926 [--pickup <item>] --ssh ssh --host strix
check    … box_image.py check --ssh ssh --host strix          one JSON object on stdout; gives up after 8 s (my choice)
release  … box_image.py release --ssh ssh --host strix        removes a hold only when a studio item that no longer runs made it
```

- `--ref clip.mp4@52` takes frame 52. A picture already at the generation size is sent byte for byte; any other is resized with INTER_AREA to a multiple of 16 on both sides.
- `PROGRESS i n <phase>` with the phases `waiting`, `sending`, `sampling`, `fetching`. The steps come from the container's log: the lines `5/16 - 10.87s/it` after "sampling using", never the bars of the loading or the decoding.
- Exit 2 with `FAILED: <sentence>` for a refusal. Exit 1 for a run that failed or a box that stopped answering.
- The remote commands, each a short ssh call with a time limit of its own (`S` is `ssh -o ConnectTimeout=6 -o BatchMode=yes strix`):

```
check    S 'bash -s -- check'  < scripts/research/box_side.sh                      leaves nothing on the box
send     S 'mkdir -p keyframes/studio/<item> && tar -xf - -C keyframes/studio/<item>'  < one tar stream
start    S 'cd keyframes/studio/<item> && nohup bash box_side.sh run > run.out 2>&1 < /dev/null &'
poll     S 'bash keyframes/studio/<item>/box_side.sh state'                        state.json and the log's last lines
fetch    S 'tar -cf - -C keyframes/studio/<item> out run.log mem.log state.json'   > one tar stream
stop     S 'bash keyframes/studio/<item>/box_side.sh stop'
```

  Everything goes through ssh, so one program is enough to fake. The item's id is made of letters, digits and dashes by the driver, so no text of his enters a command. The box script writes its own pid into `state.json`, and the driver copies it into `remote.json`.
- The refusals, each after `FAILED: `:
  - "The box does not answer. It may be asleep: `ssh beelink '~/epistemic-filter/deploy/halo/wake-halo.sh'` wakes it."
  - "The box is held since <time>, not by the studio. Try again when `~/halo-hold` is gone."
  - "The box has <n> GB free and this model needs <m>. Try again later, or take klein 9B."
  - "The model file <name> is not on the box."
  - "The container for <model> is not on the box. Nothing was downloaded. Pull it by its digest first: <command>."

**On the box**: `~/keyframes/studio/<item>/` with `box_side.sh`, `docker_named.sh`, `strix_keyframe.sh`, `prompt.txt`, `in/`, `out/`, `run.log`, `mem.log`, `state.json`. The commands of `box_side.sh` are `check`, `run`, `state`, `stop` and `release`. `run` starts the recipe in the background and waits for it, because bash runs a trap only after a foreground child ends. It keeps the memory guard of October: under 10 GiB free it stops its own container.

**Written into the job** (`<job>/improve/<name>/`): `input.png` (the reference at the generation size), `image.png`, `prompt.txt`, `manifest.json` (the recipe's), `run.log`, and last `improve.json`, the terminal file:

```
{"name", "model": "flux3" | "klein9", "seed", "size": [w, h], "steps", "cfg", "prompt_sha256", "generated": true,
 "source": {"key", "path", "frame": i | null, "sha256", "size": [w, h]}, "second": {…} | null,
 "image": {"md5", "sha256"},
 "box": {"item", "container", "recipe_sha256", "started", "ended", "wall_s", "mem_min_gib"}, "check": {…}}
```

**The record folder** gains `remote.json`: `{"item", "pid", "phase", "say", "submitted", "expected_s", "last_seen", "state"}`. `say` is the sentence the page prints, for example "Waits for the box's quiet time to end, 20:30 on your clock." It outlives the `.part` folder, so a lost item can be picked up. A restart of the server loses nothing. A restart of the laptop ends the drivers: an item that already ran on the box can be picked up, one that still waited reads `lost` and is pressed again.

**The knobs**: `name`, `source`, `second`, `prompt`, `model`, `long`, `seed`, `pickup`. No range is stated for `long`; its hint lists the sizes that ran. A size above the largest that finished starts with a warning and is not refused.

**The routes** (`server/routes_box.py`; each with a test that hits it):

| Route | Answers |
|---|---|
| `GET /api/box` | the last check with its age, the queue in order, paused or not, the models with their measured times |
| `POST /api/box/check` | runs `check`, answers the new state; 502 with the sentence when the box does not answer |
| `POST /api/box/pause` | `{"paused": bool}`: running items go on, waiting ones wait |
| `POST /api/box/release` | removes a hold a dead studio item left; 409 for any other hold |
| `GET /api/jobs/<id>/improve` | the pictures this job can send, and its items |
| `POST /api/jobs/<id>/stages/improve/run` | the shared run route; it replaces `POST /api/box/queue` of section 5 |

**The check** as the page reads it:

```
{"at", "reachable": true, "box_time": "2026-12-26T12:54:22+00:00", "hold": null | {"since", "text", "ours": bool},
 "mem_gib": 45.2, "gtt_free_gib": 60.4, "container": null | "…", "quiet": {"from", "to", "why"} | null,
 "rows": [{"key": "reach" | "hold" | "memory" | "quiet" | "models" | "image" | "turn", "ok": bool, "say": "…"}]}
```

**The job's view** (`GET /api/jobs/<id>/improve`, and in the job view the tile and the items):

```
{"sources": [{"key": "photo:A" | "still:3" | "canvas:B" | "align:reshot.after" | "frame:full/<name>/<i>" | "improve:<name>",
              "label", "url", "w", "h"}],
 "items": [{"record", "name", "state", "phase", "say", "progress", "input": url, "image": url, "model", "seed", "size",
            "prompt", "wall_s", "generated": true, "can_pick_up": bool}]}
```

**The models rows** gain `weights`, `bytes`, `command` and `missing` (the files whose size differs), and `ready` then means that every listed file is there with its size. The mattes' own manifest joins the list. No button.

**The page** (`web/js/improve.js`, `web/css/improve.css`): a button "improve on the box…" beside the comparator's modes opens the panel with the picture on screen as its source. The panel shows the prompt, the second picture, the model with its measured time, the check's rows, then the queue and the items. The result opens in the comparator against `input.png`, with the violet mark. The rail's foot gains one line, "the box: checked 4 min ago, free". The next bar never proposes the stage; the amber button of the panel's own screen runs it.

### Tests

Unit, on a fake ssh (`tests/fakes/ssh`) that runs the remote command under bash with a temporary folder as the box's home, and on fakes of `sudo`, `docker` and the recipe. The real `box_side.sh` runs, so its trap and its hold are what is tested. It must run on bash 3.2 (this laptop) and read `/proc` and `/sys` through two variables.

| Test | Mutation that turns it red |
|---|---|
| the hold is there while the item runs and gone after done, failed, cancelled | the trap line removed |
| a hold made by hand is refused and still there | the exclusive creation replaced by `touch` |
| two items: the second waits, then runs; a dead process in the queue is passed over | the process check left out |
| a server restart during `sampling` re-attaches and ends in `done` | the item's folder missing from the driver's arguments |
| a driver killed with SIGKILL: `lost`, then a pick-up brings the picture without a second run | `remote.json` written into the `.part` folder |
| the quiet window is read on the box's clock, two hours from the laptop's | the laptop's clock used |
| a prompt with both kinds of quotes, a `$(touch x)` and a line break arrives with the same sha256 | the prompt passed in the command |
| the loop's snapshot test stays green, untouched | the stage added to the loop's list |

No test may reach the real box. `Settings` holds `ssh` and `box_host`; `conftest.py` always sets the fake, and one test asserts that no test setting names a program outside the temporary folder. The integration layer runs `--help` and `bash -n` only.

### Acceptance of slice 1 (on the real box, from the page)

1. A pair job made from the two pictures `r10_m2F_608x800.png` and `r10_m2S_608x800.png` (`benchmarks/runs/2026-10-17/keyframes_r10/in/`), in that order as first and second picture. The prompt is the file `prompts/m2_k1.txt` without its last line break, as October's wrapper passed it. Model `flux3`, long edge 800, seed 20260926. `image.png` has md5 `b531e765d670976a1ef9d5f959494c08`. The run of October took 183 s. If it differs, the same item runs twice and the report says whether the two agree.
2. The check's rows are on screen before the press. During the run the hold names the item; after it, no hold and no container.
3. Two items: the first samples, the second says that it waits for its turn. The server is stopped and started then. The first ends `done` with the same md5, and the second runs after it.
4. A hold made by hand in a shell: the item is refused, and the file is still there.
5. A cancel during `sampling`: container and hold gone within 25 s, the record `cancelled`.
6. The owner's two `llama-server` processes keep their start times, and the original photos their sha256s.

### Ownership of slice 1

| Builder | Owns | Shared files, small hunks |
|---|---|---|
| D1, the package's Python | `box_image.py`, `box_side.sh`, `docker_named.sh` in `scripts/research/`; `registry/improve.py`, `registry/hints_improve.py`, `runner/argv_improve.py`, `runner/box.py` (the check), `jobs/box.py` (the queue's files), `views/improve.py`, `server/routes_box.py`; the fakes and tests | `registry/common.py`, `registry/flows.py`, `registry/hints.py`, `runner/argv.py`, `runner/argv_common.py`, `runner/process.py` (decisions 11 and 13), `views/job.py`, `views/models.py`, `server/routes.py`, `config.py`, `cli.py`, `.importlinter`, `tests/conftest.py`, `tests/test_flows.py`, `tests/test_registry.py` |
| D2, the page | `web/js/improve.js`, `web/css/improve.css` | `web/index.html`, `rail.js`, `viewer.js`, `strip.js`, `inspector.js`; `registry/hints_shell.py` |

D2 starts when D1's views answer on the fake box. Size, my estimate from today's align flow: about 1,300 lines of Python and shell with 40 to 50 tests, and about 350 lines of page. Tier Deep, since the Runner's rules change. If it must be smaller, leave out the queue's pause first; the release of a dead hold and the pick-up each answer a failure of part 2.

### The slices

| Slice | Gives him | Size | Waits for |
|---|---|---|---|
| 1. improve on the box | a picture from any flow, improved by his prompt, with the check, the queue and the restart | L | questions 1 and 2; the align panels |
| 2. use it in a plan | "use in the plan" writes a new director plan with the keyframe; the page labels it; a wake button | M | slice 1; question 4 |
| 3. the generated ground of section 14 | a fill of BEFORE beyond its photo, inside the coverage mask | S for the trial, M to build | one trial on `wall_1`; question 5 |
| 4. warmups from the panel | a button on a missing model | S | the sentence in `AGENTS.md` |
| 5. a clip's end frame as a photo, then the stitch | a transition that starts or ends on a clip; one clip over a sequence | S, then L | a design of the stitch script |
| 6. annotations snapped to elements | a drawn shape becomes element ids in a plan | L | the layer weights for any new photo |

What slice 1 leaves: outside the director flow the improved picture is a file to look at and to download. Its models panel tells more and still downloads nothing. A box asleep is a likely first answer, since it suspends after 15 idle minutes; he then wakes it from a shell. If he answers yes to question 4, the wake button moves into slice 1.

### Contracts of slice 4, the warmups

- `POST /api/models/<name>/warmup` starts the command of part 1 through the Runner and answers 202 with the record. It answers 409 for a row that is ready, for the faces, which have no command, and while another warmup runs.
- The record lives in `benchmarks/runs/studio_tasks/stages/<stamp>_warmup/`. `reconcile_all` reads that folder too. `GET /api/models` gives each row its last record: the state, the elapsed time and the last line.
- The fake: the fake tools gain `warmup`, which writes a manifest and one small file. `FAKE_FAIL=warmup` ends it with exit 1 and the real sentence. No test starts a real warmup.

| Test | Mutation that turns it red |
|---|---|
| a missing model: a press, `done`, the row reads ready | the row read from the manifest alone while the fake leaves the file out |
| a ready row answers 409 and its manifest keeps its md5 | the check for a ready row removed |
| a failed warmup shows the tool's last line, and the earlier manifest stands | the Runner's in-place rule not applied |

**How to turn it off.** Slice 1 is new files, one key in the job view, one shared table row and one number in the Runner. `[revert: the commit]`; the folders `~/keyframes/studio/` on the box are his to delete.

## Part 6. Questions only the owner can answer

| # | Question | Recommended answer |
|---|---|---|
| 1 | Which model improves a picture by default? The studio's design says klein 9B; your words of 2026-10-17 say FLUX.3 image klein, distilled, bf16. | FLUX.3, by your words, which the design does not cite. It takes 3 to 7 minutes a picture. klein 9B stays beside it as the quick try, about a minute and a half |
| 2 | May the studio reach the box when you press the button? It copies the picture you chose and your prompt to `~/keyframes/studio/` over ssh, makes the hold file and removes it. May a later button download a missing model into `models/`? | Yes to both. `AGENTS.md` gains one sentence for each, as it did for the fixture import |
| 3 | How long before and after the box's 06:00 and 18:00 reloads should nothing run? That is 08:00 and 20:00 on your clock. | 30 minutes on each side, not the hour in the design. A press inside it waits and says until when |
| 4 | When the box sleeps, may a button wake it? The command runs on your production machine (`wake-halo.sh`). | Yes, as a separate press in slice 2. Until then the page shows the command to copy |
| 5 | May one trial picture be made for the missing ground of `wall_1` before anything is built for it? | Yes. You grade the trial; the option is written only if you like it |

## Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `scripts/research/strix_keyframe.sh:43-163` | the recipe | the three models, the memory check, the manifest |
| `benchmarks/runs/2026-10-17/flux3/scripts/fx_run.sh` | the wrapper of October | the environment that ran, the memory guard |
| `runner/process.py:110-200, 409-503` | `start_stage`, `pid_alive`, `reconcile` | what the driver reuses |
| `runner/process.py:505-549` | `cancel` | the 5 s that decision 11 changes for one stage |
| `registry/common.py:29`, `registry/flows.py:46-52` | `COMMON_STAGES`, `identity_of` | the shared stage and its lookup |
| `tests/test_loop_snapshot.py:187-219`, `tests/test_flows.py:49` | the pins | why the stage is in no flow's list; the second pin changes with it |
| `views/models.py:18-40` | `MODEL_MANIFESTS`, `models_view` | the panel's rows |
| `scripts/research/wall_pairs.py:596` | `complete_before` | where a generated fill would enter |

## Constraints discovered

- Texts to change with slice 1 or 4: the hard constraint on the studio in `AGENTS.md`; the hint `control.models`; `studio/GUIDE.md:104-105`, `studio/README.md:66` and `studio/ARCHITECTURE.md:209`, which say the studio writes nothing under `models/`; `STUDIO.md` sections 2, 4 and 5.
- `scripts/session_sweep.sh` does not know the driver. It should list a running driver and not stop it, since stopping it cancels a picture he asked for.
- The flag `keep` belongs to the wall stages' builder, whose report did not exist when I finished. Slice 1 depends on it.
- `COMMON_STAGES` names are reserved: a pair named `improve` would sit in the stage's folder, so the name joins the reserved lists of the pair and align flows.

## Confidence: 85 %

The commands, times and hashes come from files and from the probe. Lower, about 70 %, on the size of slice 1 and on the cancel path, since no run on the box was ever stopped from the laptop.

## Gaps

- **Not probed.** The one probe did not read when the two language-model processes started, whether the two container images are still there, or the content of `strix_keyframe_flux3.sh`. The digests are from the recipe.
- **Not run.** No picture was made, so the anchors of the acceptance hold only if the box's driver and container are as in October.
- **Not checked in the documentation.** The brief allows no network but the probe. The behaviour of `docker --name`, of `docker kill` under `sudo` and of torch's cache is from the scripts and from memory.
- **Files in motion.** Two builders were editing the page and the align stages. I read `rail.js` and `next.js` at 15:01; `c_page_build.md` and `c_wall_build.md` did not exist.
- **Unproven.** The quality of a generated ground, and of any FLUX.3 picture outside the café, window and box pairs.
- **Tool failures.** One `grep` failed on an unquoted pattern and ran again; one check of folder sizes exited 1 because the layer weights' folder is absent, which is fact 6. The probe itself answered on the first try.
- **No cold reader.** I ran no reader without the session's context over this report.
