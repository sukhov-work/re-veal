# Brief B5: clips as inputs, the join, and one timeline over a sequence of photos and clips

You are builder B5 of the Reveal studio. First read `.claude/claude-docs/research/2026-12-27/agents/_builders.md` and
follow it exactly. Then the design note's sections 4, 7 and 9, `studio/ARCHITECTURE.md` (how the align flow was added as
a fourth flow in phase C: the pattern you follow), and in `.claude/claude-docs/research/2026-12-27/agents/`:
`e_select_video.md` part 3 IN FULL (measured: reading a clip, its last frame, what the tools' encoders write, six ways to
join and which of them fail silently, colour, motion at the joint; its 3.3 lists every place that assumes a photo),
`e_seams.md` section 5, `e_f1_changes_chain.md` and `e_f3_timeline_model.md` ("Contracts as built"),
`e_b2b_first_cut.md` (the start screen and the first cut as built), `e_bw_editor_wiring.md` (the editor as built).
Your report: `.claude/claude-docs/research/2026-12-27/agents/e_b5_sequence_clips.md`.

## Why
The owner: "i should be able to join two vide clips there in the same manner ( to have transition ) and have global
timeline like in final cut/ after effects to work on sequence of images + videos".

## The design (decided by the main thread; say in your report where the code forced another shape)
1. A fifth flow, `sequence`: an ordered list of items, each a photo or a clip, with a joint between neighbours. Two
   clips with one transition is a sequence of two items. State in the job folder, `sequence.json`:
   `{"canvas": {"size": [W, H], "fps": 30}, "items": [{"id", "kind": "photo" | "clip", "path", "sha256", "size", "fps",
   "frames", "in": 0, "out": <frames>, "hold_s": 2.0}], "joints": [{"id", "between": ["<item>", "<item>"],
   "job": "<the child job's id>" | null, "clip": {"kind", "name"} | null, "seconds": 1.0}]}`. A photo plays for
   `hold_s`; a clip plays from `in` to `out` (trims in frames). Originals are linked, never changed or copied.
2. A joint is a CHILD JOB of the pair flow (or of the director flow after a `technique` change), made from two stills:
   the last shown frame of the item before and the first shown frame of the item after (a photo is its own frame). A
   script writes those two frames as PNG files into the sequence job (`joints/<id>/a.png`, `b.png`); the child job
   links them as its two photos. Everything the editor can do to a pair it can do to a joint: its recipe and first cut
   (builder B2b), its marks, the director's proposals, its own timeline. The sequence shows the child's kept clip (the
   "keep this one" pick, else its newest draft).
3. A new script, `scripts/research/join_clips.py`, run as stages by the main venv's python (it joins `SCRIPTS`,
   `config.py`, `studio/.importlinter`, `tests/conftest.py` with a fake under `tests/fakes/`):
   - `probe <file>`: size, rate, frame count by decoding to the end, the turn tag, the colour tag, whether frame times
     are even; as JSON.
   - `frame <file> --at first|last|<n> --out x.png`: decoded through ffmpeg (`imageio_ffmpeg`'s program; cv2 ignores a
     clip's BT.709 tag, measured: a phone clip read by cv2 would jump in colour at the joint), upright.
   - `join <sequence.json> --out <folder>`: every part decoded through ffmpeg to the canvas (cover, as the tools'
     canvas does), a photo repeated for its hold, a joint's clip WITHOUT its first and last frames (they repeat the
     neighbours' own), all frames written once through one encoder with the tools' settings (libx264, yuv420p,
     `+faststart`, CRF from a knob, default 16), then the frames of the result are COUNTED and compared with the sum
     of the parts: a difference is a failure with both numbers (a stream copy of unlike parts exits 0 and shows a
     frozen clip; ffmpeg's `fps` filter lost 3 of 145 frames, measured). It writes `join.json`: per part its first and
     last frame in the result. No `xfade` filter (`AGENTS.md`, permanently out). Sound is dropped, and the record says
     so.
4. The timeline over all of it (`views/timeline.py`, edit-only): the clips track holds the items in order (a photo
   with a `length` handle on `hold_s`; a clip with `start` and `end` handles on `in` and `out`, and a thumbnail of its
   first frame) and each joint as a transition item whose `length` is its `seconds` and whose `select` names the child
   job, so the page offers "edit this transition" (it opens the child job in the editor) and "back to the sequence".
   Structure ops for a sequence: add an item (through the file dialog), remove, move left and right; they change
   `sequence.json` through the same pending changes as every other edit (a new change target is NOT needed if
   `sequence.json` is the job's plan: make it the flow's plan, checked by a validator, so `work.json`, `work/render` and
   undo work as built; say how you did it).
5. The first cut of a sequence (a chain, `runner/first_cut.py`, edit-only): probe every item, write the joint frames,
   make each child job and run ITS first cut, then `join` at 480 px. A joint whose two frames share no geometry stops
   with the sentence the pair flow gives, on that joint only; the join then uses a plain cut there and the bar says so.
6. The page (`web/js/sequence.js`): the start screen's fourth choice, "a sequence of photos and clips" (builder B2b owns
   `web/js/home.js`: edit-only, one row); the editor on a sequence job shows the joined clip, the global timeline, and
   the selected item's settings (the hold of a photo, the trims of a clip, the joint's technique in words with "edit
   this transition"). `<video>` is not used for the result; the viewer's own frame playback is (`web/js/viewer.js`).
7. What is NOT built, and said on the page where he would look for it: motion that carries through a joint (the
   transition is made from two stills, so motion stops at both ends; `e_select_video.md` 3.2 lists the options), sound,
   clips with uneven frame times beyond a warning, HDR.

## You own
`scripts/research/join_clips.py`, `studio/src/reveal_studio/registry/sequence.py`, `registry/hints_sequence.py`,
`runner/argv_sequence.py`, `views/sequence.py`, `server/routes_sequence.py`, `media/video.py`, `web/js/sequence.js`,
`web/css/sequence.css`, `studio/tests/test_sequence_flow.py`, `test_server_sequence.py`, a fake `join_clips.py`, an
integration test with the real script. Edit-only: `registry/flows.py`, `jobs/store.py`, `media/pictures.py`,
`views/timeline.py`, `runner/first_cut.py`, `runner/argv.py`, `config.py`, `studio/.importlinter`, `tests/conftest.py`,
`server/routes.py`, `web/index.html`, `web/js/home.js`, `web/js/core.js`, `web/js/panels.js`, `tests/test_server.py`,
`tests/test_page.py`, `tests/test_flows.py`, `tests/test_registry.py`, `tests/test_views.py`.

## Acceptance
- The real script: `probe` and `frame` on two clips the tools rendered (find any `transition.mp4` and `loop.mp4` under
  `benchmarks/runs/`; they differ in size and rate) and on one clip you make with a turn tag and a BT.709 tag; the last
  frame equals the last decoded frame. `join` of clip 1, a 1 s transition and clip 2 gives a frame count equal to the
  sum minus the two dropped frames, and the frames of clip 1 inside the result are within codec loss of clip 1's own
  (quote the lowest PSNR).
- Through the page with real clicks (the dialog played, as `e_s1_file_dialog.md` section 6 says): a new sequence of
  clip, photo, clip goes from the start screen to a joined 480 draft with no typed value; the timeline shows three
  items and two joints; a trim of clip 1's end and a longer hold of the photo survive a reload and show in the next
  draft's `join.json`; "edit this transition" opens the child job and "back to the sequence" returns.
- A job of every other flow opens as before; a2 still renders to c302623f293eacd069218fd7518e0967 through the strip
  view (run the one A1 drive under `caffeinate -i` only if your change touches what it presses, else say why it cannot
  have moved).
- The detector at 0 on a sequence job's editor at three sizes.
- `make -C studio qa` and `make -C studio test` green.

## Added 17:11: the script is built (builder B5a, `e_b5a_join_script.md`); you are B5b and build the rest
- `scripts/research/join_clips.py` exists with `probe`, `frame` and `join`, its fake, its tests and `media/video.py`
  (a reader of its JSON). Read its "Contracts as built" first. You own the script from now on.
- Decided by the main thread: `probe` and `frame` run as STAGES of the sequence flow through the Runner, like every
  other script call (the layer contract forbids `runner/first_cut.py` from importing `media/video.py`, and the argv
  belongs in a record). Give `probe` an `--out` that writes its JSON as a file (default-off; without it the script
  prints as now). The flow's stages: `probe` (every item, one file each), `stills` (the two frames of every joint,
  with `--canvas W,H` on both, or the picture jumps in scale at the joint), the child jobs' own first cuts, `join`.
- From B5a: pass `--long 480` for drafts; a joint needs a `path` to its clip file; the length of a part on the
  timeline is `max(1, floor(n * F / f + 0.5))` in plain floats, as the script computes it (50 frames at 25 fps become
  60 at 30 fps): the timeline's model uses the same line, with a test against the script's own `join.json`.
- Not verified by B5a, to say on the page where he would meet it: no real phone clip was read, HDR gets no tone
  mapping, a clip with non-square pixels is refused, the RAW photo branch never ran.
- `reveal-studio check` (`cli.py`) and `studio/ARCHITECTURE.md` do not list the script yet: `cli.py` is edit-only for
  you; the architecture file is the records round's.
