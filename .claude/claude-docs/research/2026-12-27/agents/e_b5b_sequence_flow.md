---
reader: the main thread, the fix round, the records round, the next session; none saw this session
shape: report
date: 2026-12-27
---
# B5b: the sequence flow (clips and photos in one job)

**Photos and clips now go into one job, with a transition between neighbours and one timeline over all of it.** From two or
more picked files, one press gave a joined draft in about 20 s with nothing typed. Built on commit a337c86, driven with
real clicks on 2026-12-27 between 18:20 and 18:35. It is not committed.

| Drive | Result |
|---|---|
| clip, photo, clip (a clip of the cabinet, `match_4_S`, a loop of the angel) | a 480 draft of 208 frames after 21.3 s; three items and two joints on the timeline |
| the first joint | a flow morph of 2 s, made in a job of its own |
| the second joint | no shared geometry (6 matched points): a plain cut, with the pair flow's sentence in the bar |
| the same at full size, with a fourth item | 31.5 s; 328 frames at 1536×1920, equal to the sum of its parts |
| clip 1 inside the full clip against its own frames | lowest 42.63 dB |

| Asked of the main thread | Why |
|---|---|
| Decide whether a drive's jobs may stay in the owner's rail | mine added 7 sequences and 13 jobs of joints today; the joints' jobs are hidden, the sequences are not |
| Give the documents to the records round | `ARCHITECTURE.md`, `conventions/studio.md` and `contracts.md` do not know the flow; the section "Contracts as built" has what they need |

Words used here. An **item** is one photo or clip of the sequence. A **joint** is the place between two items. A **joint's job**
is the pair job that makes the transition there, or a directed job that a change of technique opened beside it. The
**sequence** is the parent job. B5a is the builder of the script (`e_b5a_join_script.md`).

## Contracts as built

### The files of a sequence job

| File | What |
|---|---|
| `plans/<name>.json` | the sequence, below; each version is one plan, so pending changes, undo and `work/render` work as built |
| `raw/<seq>/<nn>_<name>` | a link to each original. `job.json` `inputs` lists them and only grows |
| `read/<record>/probe.json` | what the script found out about each file, with a small picture of each |
| `joints/<record>/<key>/a.png`, `b.png` | the two frames of a joint. The key holds the joint, both files, both frame numbers and the canvas, so nothing is ever written over a picture that a job links |
| `joints.json` | `{<key>: {joint, job, seconds, at}}`: which job makes the transition of those two frames |
| `stages/<record>/sequence.json` | the resolved copy a run reads, with the file of each transition: the shape of the brief |

```
{"canvas": {"like": "i2" | null},
 "items": [{"id": "i1", "kind": "clip", "path", "sha256", "in": 0, "out": 80}, {"id": "i2", "kind": "photo", ..., "hold_s": 2.0}],
 "joints": {"i1-i2": 1.5}}
```

- `in` absent is 0, `out` absent is the clip's end. How many frames a clip has stands in `probe.json`, not in the plan.
- `joints` holds only what he asked for: a length in seconds, or 0 for a plain cut. A joint that is absent has the length
  its own job gives it.
- The canvas is the main thread's rule: the first clip's size and rate, else the first photo's at 30; 1920 px at most.

### Stages and chains

| Stage | Script | Notes |
|---|---|---|
| `read` | `join_clips.py probe FILE… --out DIR` | the files that no reading holds yet |
| `stills` | `join_clips.py stills SEQUENCE.json --out DIR` | the joints without their two frames |
| `joints` | none | its tile counts how the joints stand |
| `render` | `join_clips.py join` | knobs `name`, `draft`, `plan`, `crf` |

- `POST /api/jobs/<id>/chain` takes `first_cut` (a 480 draft) and, new, `full`. Both bring the sequence up to date and pass over
  what is there. A bare `work/render` answers 409 while a transition is still to be made.
- `runner/choosers.py` has a new answer `Wait(note, what)`. The step stays running, and `runner/chain.py` `WAITS[what]` is asked
  each time the chain moves. The step then holds `job`, the job it waits for.
- `runner/process.py` tells the sequence when a joint's job has nothing running any more. It does so in a thread of its own,
  because the caller may hold the sequence's lock.

### Where a joint stands (`jobs/sequence.py` `view`, the job view's key `sequence`)

| `state` | Meaning |
|---|---|
| `unread`, `cut`, `new` | its files are not read; he asked for a cut; no transition yet |
| `moved` | its two frames changed. The next run makes a new job from the old one's settings; undoing the trim brings the old job back |
| `length` | it waits for another length |
| `making` | something runs in its job |
| `none` | no transition could be made: a plain cut, with the reason in `why` |
| `draft`, `ready` | made as a draft; made in full |

- The clip is the one he kept there, else the newest one he asked for. A preview never counts.
- His own later clip in that job overrules a length that the sequence asked for earlier.
- `behind` lists the joints whose transition is another one than the newest joined clip holds. Nothing in the sequence
  changes when he edits a transition, so the bar reads this.

### Routes and keys

- `POST /api/jobs` `{flow: "sequence", files: [path, …], seq}`; `POST /api/jobs/<id>/sequence/add` `{files, after}`;
  `timeline/op` takes `remove` and `move` for a sequence.
- A joint's job holds `joint_of: {job, joint, key}` and `start` (settings its first cut takes over a recipe's). Its row in
  `GET /api/jobs` has `joint_of`, and the rail and the start screen leave it out. No other job row gained a key, so the
  pinned set in `test_views.py` did not move.
- Page: `FLOW_UI` has five new keys, `props`, `wireProps`, `adds`, `words`, `figures`, explained in `core.js`.

## What was built

New: `registry/sequence.py`, `registry/hints_sequence.py`, `jobs/sequence.py`, `runner/argv_sequence.py`, `runner/joints.py`,
`views/sequence.py`, `server/routes_sequence.py`, `web/js/sequence.js`, `web/css/sequence.css`, three test files.

Small edits: `jobs/{plans,work,siblings,store}.py`, `runner/{argv,chain,choosers,first_cut,process}.py`,
`registry/{affects,flows,hints,hints_pick,ranges}.py`, `views/{job,render,timeline}.py`, `server/{routes,routes_preview}.py`,
`cli.py`, `web/index.html`, `web/js/{changes,core,editor,home,panels,rail,strip,timeline}.js`. All were in the brief or granted.

Removed: `media/video.py` with its two tests. `probe` and `frame` run as stages by the main thread's decision, so nothing
called it.

**How it is turned off:** `enabled: False` in `registry/sequence.py` takes the tile away and refuses new jobs; old ones still open.
Otherwise `[revert: the commit]`.

## Shapes that differ from the brief, and why

| Brief | Built | Why |
|---|---|---|
| state in `sequence.json` | the flow's plan; `sequence.json` is the resolved copy | confirmed by the main thread |
| `joints` as a list with `job` and `clip` | lengths by the joint's name; `job` and `clip` are looked up | the machine writes those two, and a saved plan is never changed |
| stages `probe`, `join` | `read`, `render` | the page's words for `probe` are the loop's; the Runner and the page find a flow's clip by the name `render` |
| `probe` writes one file for each item | one `probe.json` a run, for every new file | one process in place of one for each file; a file that cannot be read keeps its place and its reason |
| a trim changes the joint's stills | a new job for the new frames, made only when a run needs it | condition of the main thread |
| the fourth choice on the start screen | the fifth | four stood there |
| — | the files can be put in order in the form | the dialog returns them by name, so the first cut would join the wrong neighbours |

## Tests and their mutations

| File | Tests | Covers |
|---|---|---|
| `test_sequence_flow.py` | 46 | the plan's check, one press, trims, lengths, the full size, the list, the restart cases, the tiles |
| `test_server_sequence.py` | 6 | the same over HTTP, with the timeline's model |
| `integration/test_sequence_script.py` | 3 | the timeline's lengths against the real script's `join.json`, for four rates; the two frames of a joint; a record's command run again |
| `test_page.py` | 5 new | the page's text |
| `test_video.py` | 1 new, 2 removed | the two lines the studio copies from the script |

I applied 49 mutations one at a time to a private copy. 48 turned their test red. Four of those had stayed green at first
and showed a weak test, which I rewrote. The one that stays green changes only the name of a joint's key, which no
behaviour depends on.

The main thread's three conditions, each with a test in `test_sequence_flow.py`:

| Condition | Result |
|---|---|
| the server stops while the sequence waits; the run goes on | the next server watches it; `done` |
| the same, and the run is lost | `failed`: "The transition between walk.mp4 and door.jpg was not finished: the server restarted and the run was lost. Press again to go on from there." |
| the joint's job ended while no server ran | `done` |
| the sequence is stopped | the joint's job is stopped too |
| he stops the joint's job himself | the sequence goes on with a plain cut and says "Cancelled by you."; the next draft tries again |
| a drag | no job and no render; the joint says that its two frames changed |

Pinned lists that moved: `test_flows.py`, `test_registry.py`, `test_ranges.py`, `test_views.py` (the render view by flow),
`test_server.py` (script, sheet, route), `test_jobs.py`, `test_chain.py` (the kinds), `test_page.py`.

## What I drove and observed

A server on port 8455 with the played dialog (`tests/fakes/dialog.py`), and mouse presses in a headless Chrome. **The
system's real dialog was not opened.** Pictures: `benchmarks/runs/2026-12-27/studio/agents/pictures/e_b5b_sequence_flow/`.

| Press | Observed |
|---|---|
| the fifth task, three files, two arrows, "make a first cut" | 21.3 s to the draft; each step with its sentence in the bar |
| the end of clip 1 dragged | 30 to 14 frames; the bar: "cabinet.mp4, its end, the clip's → frame 14."; after a reload the change is there |
| the next draft | `join.json`: clip 1 with `in` 0, `out` 14, 14 frames; one new joint's job; the other joint passed over |
| the photo's end dragged | 2 to 2.6 s; in the draft after that 78 frames |
| "edit this transition", then "back to the sequence" | the pair job opens with everything the editor has; back on the same joint |
| 1.2 typed as the length; "a plain cut here"; "put a transition here" | the bar follows each; nothing renders |
| `]` on the clip, Cmd-Z, "later", Delete on an item | one frame more; undone; moved; taken out; each undone with one press |
| "+ photo or clip…" with a joint chosen | the photo stands at that joint, read at once |
| "render full" | the transitions are made in full first, then the join: 31.5 s |
| "stop" while a transition is made, then again "make a first cut" | the joint's job is `cancelled` too; the second press went on from there |
| the technique changed to a wipe in the joint's job | its live preview changed nothing in the sequence; after a draft there the bar said that the transition changed |
| my server killed with the child alive, and with the child killed too | `done`; `failed` with the joint's name |
| a turned HEVC clip with sound, a HEIC photo, an uneven clip (the clips made with ffmpeg) | 150 frames, equal to the sum; the notes on sound and on uneven times stand beside their clips |
| the newest job of each other flow, every tile of its strip | no page error |

**The picture across a joint** in the full clip: 46.6 and 37.0 dB at the first transition's two ends, 42.0 and 34.9 dB at the
second's. The plain cut between two scenes reads 8.5 dB.

**Layout and detector.** At 2560×1440, 1440×900 and 1280×800 nothing scrolls and the timeline ends 8 px above the window's edge.
The detector found nothing in 18 scans (the whole sequence, a clip, two joints, a photo, the form). It found a gradient title
that I put in as a control.

**Found by the drive and fixed:** the dialog refused the prompt; the "+" button did nothing; the mark of a plain cut covered the
ends of its two neighbours; the pictures did not appear once the files were read.

**Gates (written by builder B5c, who verified this work; B5b stopped before it could).** On the tree as B5b left it, 19:01 to
19:19: `make qa` green with 1,589 unit tests, `make test` green with 1,661 passed and 1 skipped. What did not hold, and what
changed since, stands in `e_b5c_sequence_verify.md`; where the two reports differ, that one counts.

## NOT done

- **Motion through a joint, sound and HDR tone mapping** are not built, as the brief says. The page says it beside the clip or
  the joint. No real phone clip was read, no HDR clip was joined, and the RAW branch never ran.
- **"Aligned wipe" in a joint's job** opens an align job whose clip has a shape of its own. The sequence does not take it.
- **A directed transition does not survive a trim.** The marks lie on the old frames, so the new job starts without them, and the
  joint says so. The old job stays and comes back with an undo.
- **"let the director plan it" in a joint's job was not pressed**: it costs money and sends the frames.
- **Long clips.** The longest sequence I joined had 11 s. The viewer decodes every frame of a clip to a JPEG, as in every flow, so
  a sequence of minutes at full size would fill the cache. Not timed.
- **Items are moved with two buttons**, not by dragging: the timeline's drag counts bars, and the joints stand between them.
- **Old joints' jobs pile up**: each trim that is rendered leaves one more. Nothing clears them.
- A value typed in a field and a press on a button in the same moment: the field is stored and the press is lost, since the
  panel is drawn again. I saw it with the length of a joint; I did not test other flows. (Fixed for a sequence by B5c.)
- His eye. He has seen none of this.

## What the design text left open

- Whose size and rate the joined clip takes: the main thread's rule.
- What a draft does with a joint that failed: a question for him is not asked again; a failed run or a stop is tried again.
- What `seconds` means once he changed the transition in its own job: the later of the two wins.

## Processes started and stopped

Written by B5c from B5b's `pids.txt`: servers on port 8455, one after another, 38819, 39791, 43290, 46659, 51607, 55532, 60357,
61215 and 79900; Chrome 38993. None of them ran at 19:35.
