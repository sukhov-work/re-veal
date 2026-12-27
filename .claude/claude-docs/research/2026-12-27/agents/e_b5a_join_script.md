# B5a: the script that reads clips and joins a sequence (2026-12-27)

`scripts/research/join_clips.py` probes a clip, takes one frame and joins a sequence, and its count check catches a lost
frame. A real sequence of two clips our tools rendered, a transition and a photo came out at 223 frames, the sum of its
parts. My 38 tests and both studio gates are green. No real phone clip was read.

The brief is `briefs/b5_sequence_clips.md`, point 3. Builder B5b builds the sequence flow, its timeline and its page on
this script.

## Contracts as built

Every call is `.venv/bin/python scripts/research/join_clips.py <subcommand> ...` with the repo root as working folder.
A relative path is read against the working folder, in the argv and inside `sequence.json`. Frame numbers start at 0,
and `out` is the first frame NOT shown, so a clip shows `out - in` frames and its last shown frame is `out - 1`.

### `join_clips.py probe FILE`
One JSON object on stdout. A photo: `{"file", "kind": "photo", "size": [W, H]}`. A clip:

| Key | Meaning |
|---|---|
| `kind` | `"clip"`: every file whose suffix is not one of the photo suffixes of `transitions.py` |
| `size` | upright `[w, h]`, measured on the decoded frames, after the turn tag |
| `fps` | the rate by the frames' own times, 5 decimals (29.97 reads 29.97003); the mean when they are uneven |
| `frames`, `seconds` | frames decoded to the end of the file; `frames / fps` |
| `even_times` | false when any gap between two frames differs from the middle gap by more than a tenth |
| `turn` | degrees clockwise that a player turns the picture: 0, 90, 180 or 270; already applied to `size` |
| `colour` | `{"range", "matrix", "primaries", "transfer"}`, each a name or null for an untagged clip (the tools' clips) |
| `sound` | whether the file holds sound; the join drops it |
| `codec`, `errors` | the codec's name; up to 3 lines the decoder complained with (a cut-off file has them) |

An HDR clip shows as `transfer` `arib-std-b67` or `smpte2084`. It is read without tone mapping, so I expect it to look flat [INFERRED].

### `join_clips.py frame FILE --at first|last|N --out X.png [--canvas W,H]`
Writes one upright PNG (through a `.part` file) and prints
`{"file", "kind", "frame": <its number, null for a photo>, "size": [w, h], "out"}`. A photo is its own frame, whatever
`--at` says, and `--at` defaults to `first`. The last shown frame of a trimmed clip is `--at <out - 1>`.

**Pass `--canvas` with the sequence's canvas for both stills of a joint.** It crops the frame as the join will show it.
Without it `transitions.py` crops both stills to the second one's shape, and the join crops the result again.
Measured on a 4:3 clip and a 4:5 photo: the picture jumps in scale at the joint (9.6 dB between the frames on its two
sides, against 34.1 dB with `--canvas`).

### `join_clips.py join SEQUENCE.json --out FOLDER [--long PX] [--crf 16] [--progress]`
Writes `FOLDER/sequence.mp4` and `FOLDER/join.json`; a folder that already holds `sequence.mp4` is refused. Pass
`--long 480` for a draft: without it the join has the canvas's own size. Both sides are scaled by the same factor,
rounded, and taken down to an even number, as `transitions.common_canvas` does. The resolved `sequence.json`:

```json
{"canvas": {"size": [1920, 1440], "fps": 30},
 "items": [{"id": "i1", "kind": "clip", "path": "a.mp4", "fps": 30.0, "frames": 90, "in": 0, "out": 90},
           {"id": "i2", "kind": "photo", "path": "b.jpg", "hold_s": 1.5}],
 "joints": [{"id": "j1", "between": ["i1", "i2"], "path": "transition.mp4", "fps": 30.0, "frames": 30}]}
```

- `in` defaults to 0 and `out` to `frames`; a joint may lack an `id`. Every other key shown is needed. `canvas.fps` may
  be a fraction such as 29.97003.
- `fps` and `frames` come from `probe`, for a joint's clip as well: they are what the count is checked against.
- A joint with `path` null, or two neighbours without a joint, is a plain cut. A joint that names `clip` and no `path`
  is refused, so a joint nobody resolved cannot turn into a cut unseen. Other keys are ignored.
- **The length of a part in frames, for the timeline:** `max(1, math.floor(n * F / f + 0.5))` with F the canvas's rate.
  n is `out - in` for a clip and `frames - 2` for a joint, at the part's own `fps` f. A photo has n = `hold_s` and f = 1.
  Compute it with floats, in the order written. The script does the same. Exact fractions gave one frame more in 111 of
  the 27,009 holds I tried.

### `join.json`
`mp4`, `canvas` [w, h] as written, `fps`, `frames` (the sum of the parts), `counted` (decoded from the result), `seconds`,
`sound: "dropped"`, `parts`, `cuts`, `encoder`, `md5_mp4`, `sequence_sha256`, `script_md5`, `wall_s`.
- A part: `kind` (`clip`, `photo` or `joint`), `id`, `file`, `frames`, `first` and `last` (its frames in the result),
  `dropped` (a joint's own first and last frame number, else empty). A clip and a joint also have `of` (the source's
  frames), `fps`, `in`, `out`, `even_times`, `repeated` and `skipped` (what the change of rate did).
- `cuts` lists the plain cuts only: `{"id": <the joint's id or null>, "between": [a, b], "at": <the first frame after
  it>}`. A joint with a clip is a part.

### Exit codes and progress lines
| Code | Meaning | In the studio's Runner |
|---|---|---|
| 0 | done | `done` |
| 1 | a count differs; the last line on stderr holds both numbers | `failed`, with that line as the reason |
| 2 | refused; the last line on stderr starts with `FAILED: ` | `refused`, with that line as the reason |

- A Python crash also ends with 1; its last line is then the exception. argparse's own usage error ends with 2 and has no
  `FAILED: ` line.
- `probe` and `frame` end with 0 or 2. A file that does not open is a 2 for all three subcommands. So is a clip cut off
  inside its first picture; only a later cut reaches the count and ends `join` with 1.
- `--progress` prints `PROGRESS i n phase` on stderr, n the frames of the result: `read` once, `frames` every 5th,
  `count` once.
- `join` ends its stdout with one JSON line: `frames`, `seconds`, `canvas`, `fps`, `md5_mp4`, `wall_s`.

### The package's reader, `media/video.py`
- `probe(settings, file) -> dict`: the JSON of `probe`.
- `still(settings, file, at, out, canvas=None) -> dict`: the PNG of `frame`; `at` is a number, `"first"` or `"last"`.
- Both are short children of the main venv's python (300 s at most). A refusal is a `StudioError` 409 with the script's
  own sentence, any other end a 500 that points at the log.
- Views and the server may import it. `runner/` may not: `runner` and `media` are siblings in the layer contract. So the
  first cut (`runner/first_cut.py`) cannot call it, and the main thread has to say where its two calls live. A stage of
  the Runner would need `probe` to write a file, which it does not do yet: it prints only.

## What was built
- `scripts/research/join_clips.py`: `probe`, `frame`, `join`. `imageio_ffmpeg`, PIL, rawpy and pillow_heif are imported
  inside functions, so the studio's venv can load the arithmetic for unit tests.
- `studio/src/reveal_studio/media/video.py`: the reader above.
- `studio/tests/fakes/join_clips.py`: the same flags, keys, counts and exit codes with cv2 in place of ffmpeg. A file
  `<clip>.fake.json` beside a clip replaces keys of its probe, so a test can have an uneven or a turned clip.
  `FAKE_SLOW`, `FAKE_REFUSE` and `FAKE_FAIL` work as in the other fakes.
- Registration, a few lines each: `runner/argv.py` `SCRIPTS`, `config.py` (`JOIN_CLIPS`, `Settings.join_clips`),
  `studio/.importlinter`, `tests/conftest.py` `FAKE_TABLE`. `tests/test_registry.py` needed no edit: its test compares
  `SCRIPTS` with the contract by itself.

How the script does it:
- **Decoding.** The bundled ffmpeg 7.1 with `-map 0:V:0 -fps_mode passthrough`. Without the second flag ffmpeg makes up
  or drops frames for a raw output: 59 frames came out of a clip that holds 47.
- **Times.** `-f framecrc` with `-enc_time_base demux` lists every decoded frame's time in the file's own ticks, and the
  upright size. Without the time base ffmpeg rounds the times to a steady rate, and an uneven clip looks even.
- **Resampling.** N is the length above. Output frame k shows the source frame nearest to
  `t_first + k (t_last - t_first) / (N - 1)`, the earlier of two as near. 50 frames at 25 fps give 60 at 30 fps: all 50
  are shown and 10 are shown twice. The first and the last source frame are always shown, because the transition starts
  and ends on them. Equal rates give every frame once.
- **Crop.** `s = max(W / w, H / h)`, resize to `(max(W, round(w s)), max(H, round(h s)))`, area sampling when s < 1 and
  cubic otherwise, then the middle W by H with the corner at half the excess rounded down.
- **Count.** The sum comes from `sequence.json` before anything is opened. Each source's decoded count is compared with
  its `frames`, and the result's decoded count with the sum.
- **Offline.** Inputs are opened as `file:` with `-protocol_whitelist file`. A playlist that names an `http` address made
  no connection to a listening socket; ffmpeg with `http` allowed made one.

What differs from the brief:
1. `frame` has `--canvas`, which the brief does not name (the reason is under the contract).
2. The count comes before the rename. A `sequence.mp4` that exists has passed; on a difference `sequence.mp4.part` stays
   and no `join.json` is written.
3. The colour conversions use `accurate_rnd+full_chroma_int`, which the tools do not ask for (measured below).
4. The result's matrix is named in the file (`smpte170m`, the one it was written with). The tools write no tag. ffmpeg
   and cv2 decode a tagged and an untagged clip to the same colours.

## Tests and their mutations
25 unit tests in `studio/tests/test_video.py` and 13 integration tests in
`studio/tests/integration/test_join_clips.py` (42 s). The clips made there carry their frame's number in the picture, so
a claim about a frame is read back from pixels.

41 mutations were applied one by one to a copy of the tree without links (`scratchpad/b5a/copy`), and 35 turned a test
red. Of the six that stayed green, two showed a weak assertion (the refusal's words, the colour bound) and one a size
missing from the canvas test. Two were named in the wrong test, and one had no effect on ffmpeg. I fixed the assertions,
moved the names and replaced the one without effect; all six then turned red. Five more, for the canvas and the length
rule, turned red as well. Each test's docstring names its own.

## Measured
| What | Value |
|---|---|
| Real join at 1920×1440: `mismatch_3_r12_c1` (90 frames), a rendered 1 s transition (28 of 30), `match_4_S` held 1.5 s (45), loop `a2` at 25 fps (50 as 60) | 223 frames, equal to the sum; 6.5 s, and 2.5 s at 480 px |
| Clip 1's frames in that result against its own | lowest 42.06 dB, median 43.43 dB |
| The test's own tool clips (`test_the_tools_own_clips_survive_the_join`) | lowest 43.95 dB |
| Colours of a clip tagged BT.709 | 1 level off; 3 levels with ffmpeg's default conversion; cv2 up to 20 |
| One read and one write at CRF 16 with ffmpeg's default BGR conversions, `match_4` | 37.4 dB lowest; blue and red 3 levels darker |
| The same with the exact conversions | 42.7 dB lowest; 0.1 level or less |
| The joint's own first and last frame against its two stills | 0.5 level or less |
| The frames on the two sides of a joint made with `--canvas` | 34.1 and 35.1 dB |
| The same without `--canvas` | 9.6 and 30.3 dB; the picture jumps in scale |
| `frame --at last` of 90 frames at 1920×1440 | 0.8 s |

The darkening has two halves. A default read costs 1.3 to 1.8 levels in every colour, and cv2's reads equal it to the
level. A default write from BGR costs 1.4 in blue and red; from RGB it costs nothing. `transitions.py` writes from RGB,
so its clips are true. `loop_seq.py:1981` writes from BGR, so a loop's clip is 1.4 levels darker in blue and red than the
frames it rendered [INFERRED from the same ffmpeg call, not measured on a loop]. I changed nothing there: its md5 is an
acceptance anchor.

## Gates
- `make -C studio qa`, 17:03 to 17:11, on the final files: green, 1513 unit tests.
- `make -C studio test`, 16:54 to 17:03: green, 1574 passed and 1 skipped (`test_fits.py:113`, a missing prep folder).
  I changed the length rule of the script at 16:57, after that run had passed my integration tests. They ran again on the
  final script at 17:00, green.
- Earlier reds, gone by themselves: `ruff format` on `registry/common.py:57` at 16:44 and 16:54. In the test run of 16:45
  also five tests of `test_claude_help.py`, `test_chain.py` and `test_pick.py`, all in other builders' files.

## Not done
- **No phone clip was read.** Turned, BT.709, full-range, uneven, HLG and cut-off clips were made with ffmpeg. HDR is
  detected through `colour.transfer` and read without tone mapping.
- **RAW photos are UNVERIFIED.** `read_photo` has a branch for DNG and ARW, copied from `transitions.py`. No such file is
  in `fixtures/`, so no test runs it.
- **A clip whose pixels are not square is refused** (exit 2), since it would come out squeezed.
- **Sound** is dropped, and `join.json` says so.
- **A long 4K clip** goes through a pipe at full size before it is scaled. Not timed.
- **`reveal-studio check`** (`cli.py`) does not list the script, nor `select_region` and `marks_to_layers`;
  `studio/ARCHITECTURE.md` still counts 8 scripts and 19 forbidden names. Both files are outside my list.

## What the design text left open
- **How a joint's stills are cropped.** The brief says the child job is made from the two frames. Unless both have the
  sequence's canvas, the transition is cropped twice and jumps. Make both with `--canvas` and the size in
  `sequence.json`, also for a draft. The child's 480 px draft then has the same size as the join's.
- **What `joints[].clip` means here.** The script takes `path`. A joint that still names `clip` without a `path` is
  refused, so each run needs a resolved copy of `sequence.json`.
- **Uneven clips.** N uses the clip's mean rate, so the timeline can compute a length from `sequence.json` alone. A trim
  of an uneven clip can then play a little faster or slower than it was filmed.

## How to revert
Delete `scripts/research/join_clips.py`, `studio/src/reveal_studio/media/video.py`, `studio/tests/fakes/join_clips.py`,
`studio/tests/integration/test_join_clips.py` and `studio/tests/test_video.py`, all five untracked today. Take
`join_clips` out of `runner/argv.py`, `config.py`, `studio/.importlinter` and `tests/conftest.py`. No flow uses it yet.

## Processes
No server and no browser was started. Scratch files: `scratchpad/b5a/`.
