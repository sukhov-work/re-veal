<!-- provenance: a verbatim copy, made on 2026-12-26, of benchmarks/runs/2026-12-26/studio/agents/c_leftovers.md (gitignored). Its author is the leftovers audit subagent. Its brief is briefs/w1d_leftovers.md. The evidence stays beside the original: c_leftovers_probe/. For the record: read on commit b9ba734. This is a research artifact, so its claims carry their author's own confidence and gaps. -->

# Phase B's leftovers and the open studio rows, verified on 2026-12-26

Written by the leftovers audit (brief W1-D) for the main thread and the builders of today's session. Tree: commit b9ba734 and
the uncommitted docs after it. No repository file was edited. "Row" means a row of
`.claude/skills/reveal/references/tracked-backlog.md`; every T-number below is one, verified here and not discovered here.

## Findings: W1-D leftovers

**Verdict.** Of the 61 rows T74 to T134, 50 are open, 10 are closed and 1 is answered. Of the 50 open rows, 45 hold on today's
tree, 4 hold in part (T87, T92, T96, T106) and 1 is stale (T111). A builder can close 22 of them now without the owner's word, and 3 new defects with them.

| Class | Count | Rows |
|---|---|---|
| web | 3 | T104, T107, T121 |
| package | 21 | T84, T85, T86, T87, T88, T89, T90, T92, T93, T96, T101, T106, T112, T115, T116, T118, T119, T120, T129, T133, T134 |
| script | 9 | T78, T79, T80, T81, T82, T83, T100, T125, T126 |
| tool | 4 | T75, T113, T122, T123 |
| owner | 12 | T74, T94, T102, T103, T105, T108, T109, T110, T114, T117, T127, T130 |
| stale | 1 | T111 |

**The race (T134) is in the product.** A page record reads `done` before its round exists, and a server that stops in between
loses the round for good. Four unit tests have the same hole, not one.

**Actions asked of the main thread**
1. Give the builders the fix-now set at the end of this report.
2. Rule whether `tests/test_loop_snapshot.py` may ever be repinned. T100, T120, a knob for T80 and any new loop stage all break it.
3. Correct the register where section 8 below names it.

### Key facts

#### 1. The page record's race (T134)

The order of writes in `Runner.finalize` (`studio/src/reveal_studio/runner/process.py`):

| Step | Line | Write |
|---|---|---|
| 1 | 242 | `stages/<id>/done`, the marker |
| 2 | 281 | `stage.json` with state `done` and no outputs |
| 3 | 285–319 | the outputs' md5s, then `stage.json` again with `outputs` |
| 4 | 322–323 | `after_done`, which calls `open_round` (`jobs/rounds.py:29–46`): `page.md5`, the page's copy, then `round.json` last |

`wait_record` in `tests/conftest.py:76–86` returns after step 3, so a test can read the round before step 4.
`tests/test_loop_snapshot.py:165` already waits for the round and says why.

Probes ran on a scratch copy of the package. The scripts are in `c_leftovers_probe/`.

| Probe | Result |
|---|---|
| Unit layer, unchanged | 555 passed |
| Unit layer with `open_round` delayed by 0.5 s (`slow_round.py`) | 551 passed, 4 failed |
| The job view inside the window | the page tile reads `done` with "round —", and `rounds` is `[]` in the same answer |
| A full render started inside the window | accepted; the round gate (`process.py:90–98`) sees no round and does not answer 409 |
| The wait thread ended inside the window, then a second Runner | `reconcile_all` finds 0 records; the page exists; `rounds` stays `[]` |

The four tests:
- `test_director_flow.py:471`, the one that failed today
- `test_runner.py:742`
- `test_server_director.py:165`
- `test_views.py:218`

`open_round` itself took 1 to 4 ms on two real pages (`round_time.py`, on a machine at load 5), so the window opens in practice only under load or when a
server stops. The loss after a stop is permanent, because `finalize` returns early on a record that is not running (lines 186–187).

The smallest fix moves two calls, about 6 lines, and no test changes:
1. In `finalize`, call `self.after_done(d, rec)` for a `done` record just before the `write_json` of line 281, and drop lines
   322–323. The marker of line 242 stays first, so a second server still opens no second round.
2. In `build_pair_page` (`views/pair.py:640–643`), call `open_round` before `write_json`. The pair's page has the same order.

- Test: a record whose `open_round` is held by an event must not read `done`. Mutation: the call moved back after the write.
- What it leaves: a server killed between the marker and the record write leaves the record `running`. That is T119's second
  half. Its window grows by the time `after_done` takes: 1 to 4 ms for `open_round`, plus the read of the candidates. The
  proposal for T88 and T119 below closes it.
- Do not make `open_round` skip a record that already has a round: `test_runner.py:735–742` expects a second round there.
- An exception inside `open_round` (a full disk) would also leave the record `running`. The builder catches it and writes a note.
- UNVERIFIED: I did not run this fix. The command that built a patched copy was refused by the permission system, and I did
  not try another way. `slow_round.py` is the check to run on it: 555 passed is the bar.

A test-only fix is one `wait_for` line in each of the four tests. It hides the lost round and is not recommended.

#### 2. Three new defects (no row names them)

| Id here | Defect | Evidence | Fix, effort | Test and mutation |
|---|---|---|---|---|
| N1 | With one server, a stage that fails can be recorded as `lost: the server restarted while the stage ran`. `_wait` drops the child from `procs` before `finalize` takes the lock, so a poll in between sees a running record with a dead process. | `process.py:175–178`, `376–387`. Probe: a script that exits 1, one Runner, one job view in the window gives `lost`, exit code null. | package, S: drop the child after `finalize`; in `start_stage` set `procs[rid]` before line 169 writes the record. | A Runner with a delayed `finalize` and a job view must give `failed` with exit 1. Mutation: the pop moved back first. |
| N2 | The registration panel cannot draw a prep written by `loop_pin.py`: it calls `.join` on `reference_size` and `crop`, which are null. Adopting the snowman's run folder is allowed and then breaks the page. | `web/js/panels.js:17–20`; `pinned_prep_probe.py` on `benchmarks/runs/2026-12-24/snowman`. Read from the code, not driven in a browser. | web, S: draw the canvas line only from the keys that exist, and show the prep's `method`. | A view test on a pinned `prep.json`, plus a text test that `reference_size` is guarded. Mutation: the guard removed. |
| N3 | The loop's skeptic tile still shows a green "answered" for an answer with 0 verdicts. The fix round corrected the pair and the director only. | `views/tiles_loop.py:246–256` against `views/base.py:125–139` | package, S: the loop's tile calls `skeptic_state`. The texts for 1 verdict or more are the same, so the snapshot holds by reading. | The test of the pair's tile, repeated for the loop. Mutation: the old line. |

#### 3. The loop interludes' keys in the studio (T133, T129, T126)

The brief says the snapshot test pins the registry's digest. The digests moved in phase B.

| What | Pinned in | An added schema entry and its hint | An added stage |
|---|---|---|---|
| Schema digest and count (155) | `tests/test_registry.py:279, 407–415` | red; repinned with the date | unchanged |
| Hints digest and count (294, and 296 at line 87) | `tests/test_registry.py:87, 407–415` | red; repinned with the date | red if hints are added |
| Stage digest, stage order, `loop_seq` as the only script | `tests/test_registry.py:72, 94, 113, 124, 407–415` | unchanged | red |
| Each tile's sentence and knobs, and the tile list | `tests/test_loop_snapshot.py:119, 195–199` | unchanged | red, and this file is never regenerated |

So the schema entries are free of the snapshot. In memory (`schema_probe.py`) three entries and three hint rows move the
schema digest from 28130182bcbb2232 to a new value at 158 entries, and the hints from 294 to 297. The ten tile digests equal
the snapshot's.

**The smallest change for T133** (package, S, about 30 lines with the tests):
1. `registry/schema.py`: add `json` to `TYPES` (line 52) and three entries to the `rife` group.
   - `rife_scale`: float, default 1.0 from SCHEMA.md, choices 1, 0.5, 0.25
   - `rife_scales`: list of float
   - `leg_anchors`: type `json`
2. `registry/hints.py`: the rows `plan.timeline.rife_scale`, `plan.timeline.rife_scales` and `plan.timeline.leg_anchors`. None is taken.
3. `tests/test_registry.py`: the two digests, 296 to 299, 294 to 297, 155 to 158, with the date.
4. The same file's frozen-plan test must not walk into a `json` key. With the three entries alone `snowman_c3.json` passes and
   `snowman_c4.json` still fails on seven keys inside `leg_anchors`, because one of its steps starts with an object.
   With that change both plans give no gap (`schema_probe.py` runs the test's loop on them, effects included).
5. Move `snowman_c3.json` and `snowman_c4.json` to `plans/loops/`. Correct the path in `loops.md`, the snowman's sheet, the
   handover and `plans/pins/snowman_page.json`. Lines in DECISIONS and its archive are never edited and keep the old path.
   The other files of `plans/pins/` are not plans and stay.

Why a new type: `leg_anchors` holds null, lists of rows and objects. `editor_probe.js` ran the editor's own functions on it.

| Entry type | The field shows | An edit reads back |
|---|---|---|
| `list` | `1,2,3,4,5,… [object Object]` | flat strings: the anchors are destroyed |
| `object` | the JSON | refused: "takes a JSON object" |
| `json` | the JSON on one line | the same value; `plan.js` needs no change |

- Test: the frozen-plan test with both files under `plans/loops/`. Mutation: one of the three entries dropped.
- Neither plan holds a value the rulings warn about.

**What the develop and pin steps need as stages** (T126, T129; package, L):

| Need | Fact |
|---|---|
| Two different scripts share the word | `loop_develop.py` crops a wide still and matches its tone (`--wide`, `--ref`, `--margin`, `--no-tone`). `loop_pin.py develop` writes upright numbered stills (`--order`). |
| Terminal files | `develop.json` for both develop steps and `prep.json` for the pin; each is written last. |
| A refusal | Both scripts end with `sys.exit("FAILED: …")`, exit code 1. The runner reads `refused` from exit 2 only (`process.py:243`), so a refusal shows as `failed`. |
| Progress | Neither prints `PROGRESS` lines. |
| The pin's inputs | A readings file from readers, a cfg file, and `develop.json` in its run folder. The studio has no request kind for such readers. |
| The pin's name | `prep.json` takes `seq` from the output folder's name (`loop_pin.py:436`), so a run into `<seq>.part` records `seq.part`. |
| The import | `list_stills` takes `.jpg` and `.jpeg` only (`jobs/store.py:75–76`), so a folder of HEIC or PNG stills is refused before any stage. |
| The panel | Defect N2 above. |

Two ways exist to add the stages. A new flow, "pinned loop", with its own stage list reuses the loop's argv, tiles and panels and
leaves the loop's snapshot untouched. Or the main thread repins the snapshot once, with a date. I recommend the new flow, and not
in this session: the owner closed both interludes today, and no open request needs it.

#### 4. Package rows

| Row | Holds today | Effort | Fix | Test; the mutation that turns it red |
|---|---|---|---|---|
| T84, job id collision | Yes. Probe: two loop jobs of one sequence in one second raise `FileExistsError` (`jobs/store.py:121, 195, 274`). | S | One helper gives the job id a `_2` suffix while its folder exists, as `start_stage` does for records. | A fixed `stamp`, two creations, two listed jobs; the loop over the suffix removed. |
| T85, cancel note, prep name collision | Yes. `finalize` removes the `.part` of a cancelled record and writes no note (`process.py:203–212`); probe: note null. The registration's `_prev_<stamp>` has no suffix (line 218). | S | Write the note in that branch, and take a free `_prev_` name. | A `cancelling` record finalized by the wait thread keeps the note; the line removed. |
| T86, unchecked runs date | Yes. `reveal-studio check --runs-date ../escaped` prints it as the runs date (`config.py:185`). | S | Accept `date.fromisoformat` values only, else `ConfigError`. | `../escaped` is refused from the flag and the environment; the check removed. |
| T87, absolute link, dead function | Yes, in part. The loop's `inputs[].link` is absolute (`store.py:209`; the pair's is right, line 268). `alertMsg` is never called (`rail.js:27`). Frame JPEGs still carry no md5, by design. | S | Use `link.relative_to(root)` and delete `alertMsg`. | A new loop job's link starts with `benchmarks/`; `rel()` put back. |
| T88, a second server re-attaches records | Yes (`process.py:376–387`, `server/app.py` `serve`). The fix written in the row would turn two acceptance tests red: they restart a server on its own lock and assert the re-attach (`test_a1_loop_flow.py:370–371`, `test_b_pair_flow.py:279–280`). | M | A proposal, not run, in place of the row's fix. Record the server's pid in `stage.json`. A server leaves a running record alone while another live studio process owns it. | A record owned by a live foreign studio pid is not finalized, and a dead owner's is; the ownership check removed. |
| T119, two servers finalize one record | Yes (`_finished_elsewhere`, `process.py:326–337`). | M, with T88 | The same rule. Once the owner is dead, a terminal file newer than the start means `done`, not a deferral. | A record with its output renamed, no marker and a dead owner becomes `done`; today it stays `running`. |
| T89, traceback per dropped socket | Yes. Probe: one reset socket prints 23 lines on stderr. `StudioServer` has no `handle_error`. | S | Override it: a reset or a broken pipe prints one line. | The probe asserts one line at most; the override removed. |
| T90, mypy skips the tests | Yes, and larger than written: with `mypy_path = "src"` the tests give 17 errors in 9 files, not 1. | M | Fix the 17, then set `files = ["src", "tests"]`. | The gate itself: `make typecheck` with an untyped test added. |
| T92, cancelled attempt's wall time | Half. The reason is fixed (`attempt_note`). Probe: after a 77.7 s render and a cancelled one the tile reads 1.0 s beside `done` (`views/base.py:116`). | S | Take the wall time from the newest done record in the three `tile_render`. The snapshot replaces the value by a token, so it holds. | The probe's case reads 77.7; the line removed. |
| T93, hint gaps, dead editor code | Yes. Four hints have no `default` (`hints.py:78, 128, 138, 154`). The old JSON editor's handlers have no element (`panels.js:96–98`). The ease hint names no method that ignores it: snap, rewind and morph do. | S | Add the defaults and the sentence, delete the handlers and `planText`, `planFrom`, `editorDirty`. | The hint and schema digests repinned; the schema test compares a hint's default with the entry's. |
| T115, repaint leg stalls under smooth | Yes. The repaint runs one profile over the chain (`loop_seq.py:851, 894`), so `smooth` stops at both ends. The recipe row does not say it (`loops.md:145`). | S, with T93 | One sentence in the ease hint: on a repaint leg, `linear` avoids the stop. | A text test on the hint; the sentence removed. |
| T96, complexity grades | In part. `stage_views` is B (6) since phase B, not F (92). `Runner.finalize` is F (73), up from 57; `graph_view` E (35). | L | Split `finalize` by outcome once the race fixes are in. Not this session. | The existing runner tests; no new one. |
| T101, hints quote the angel pair | Yes, and wider: `plan.timeline.margin` and `plan.effects.parallax.ref` name the angel too, and the knobs `bg_depth` and `windows`. | S | Drop the examples' numbers from the hints. The knob sentences are pinned by the snapshot. | A text test that no hint names a sequence; one example put back. His eye decides, by the row. |
| T106, unmark a frame, probe height | Two parts remain. No route removes a mark (`routes.py:221` is the only one). Every probed pair is drawn open: the critique measured 4,264 px of height for one pair, not width as the row's later note says. | M | `m` on a marked frame removes the mark through a new route. Pairs after the first fold in `<details>`. | The route test and the route table's coverage test; the file left in place. |
| T112, which disparity map is drawn | Yes, UNVERIFIED as filed. The overlay draws `layers.npz` (`media/overlays.py:148–160`); the render computes its own map and blurs it (`director_render.py:681–682`). | S | Compare both on one pair with the depth model, then say in the hint what the overlay shows. | None until the measurement exists. |
| T116, plan author constant | Yes (`jobs/plans.py:183`). | S | `save_plan` takes `author`: owner, session or generator; the route passes it; default owner. | An unknown author answers 400 and `session` is kept; the constant put back. |
| T118, generated share of director renders | Yes. The tile knows it (`views/director.py:658`), the rows do not (`director.js:317`). | S | `frame_tags` already marks each frame. Put its share on the candidate, and print it as the loop's row does. | A chain window of 0.2 to 0.8 gives the share by hand; the key dropped. |
| T120, loop sentences over 40 words | Yes. | S | Split the six sentences. Blocked: each is in a tile digest of the snapshot. | The 40-word prose test over the loop's sentences. |

T129, T133 and T134 are in sections 1 and 3.

#### 5. Web rows

| Row | Holds today | Effort | Fix | Test; the mutation that turns it red |
|---|---|---|---|---|
| T104, gate message's wording | Yes. The reason comes from `jobs/candidates.py:86, 191`, not `views/page.py`. The snapshot pins the text at lines 956 and 1282, so the server string cannot change. | S | `gateMessage` (`panels.js:82`) drops " for this candidate" when a reason covers two or more names. | A text test on `gateMessage`, and one drive with two unjudged renders; the replacement removed. |
| T107, fetches while a render runs | Yes, by reading: progress is in the panel's signature (`strip.js:18`), and each redraw calls `loadRender` (`panels.js:95`). The rate at runtime is UNVERIFIED. | S | Fetch only when the shown render's md5 or measure runs differ from the job view's. | Count the render requests in a drive over one running render; the condition removed. |
| T121, cut long values | Yes. `.knob select` is 160 px wide (`studio.css:99`), and the import's cell prints every id (`director.js:47`). | S | A `title` with the whole value, the select at the column's width, and ids past the eighth folded. | A text test for the `title`; the attribute removed. |

#### 6. Script rows (default-off, byte-identical on the default path)

| Row | Holds today | Effort | Fix | Test; the mutation that turns it red |
|---|---|---|---|---|
| T78, missing face model | Yes (`loop_seq.py:1987`). | S | Catch `cv2.error` too, with a log line. Only the crash path changes. | `measure` with a missing model path writes `measure.json`; the old `except`. |
| T79, page on a root with drafts | Yes (`loop_seq.py:2281`). | S | Skip a folder with no `in/<name>/prep.json`. A root that worked before gives the same page. | A root with `drafts/` writes a page; the filter removed. |
| T80, lock window at the search's border | Yes (`loop_seq.py:491`). `_shift_edge` (line 309) already knows the border and the lock does not use it. | S | A flag that refuses a lock window whose peak lies on the border. A studio knob for it breaks the snapshot. | A window shifted by 40 px is refused with the flag; the check removed. |
| T81, double exposure off mid-leg | Yes (`rife_probe.py:215–223`; the default reference is the mean). | S | A `dexp_t` value beside `dexp`, behind a flag, since it adds a key to `frames.json`. | A dissolve at t 0.25 scores high on `dexp_t`; the mean put back. |
| T82, morph rows' t | Yes (`loop_seq.py:943`). | S | The warp's own progress as a second key, behind the same kind of flag. | The key reads 0.15 at t 0.25; the position written instead. |
| T83, measures not computed | Yes. The studio derives stalls and jumps itself (`views/measures.py:68–104`). | M | Move them into `measures_of` behind a flag only when a second reader needs them. | Not needed now. |
| T100, no knob ranges | Yes: `--help` states no range. | M | Ranges in the help lines, then the registry. Blocked: the knobs are in the snapshot, and `test_registry.py` asserts that no loop knob has a range. | The integration help test. |
| T125, wall_pairs constants | Yes (`wall_pairs.py:37–57`, `709–717`). | M | The arguments the row lists, after the tool's slice decides what is left. | The md5 table of `wall_method.md` on the default path. |
| T126, develop step outside the import | Yes; `prep` reads `.jpeg` as well as `.jpg` (`loop_seq.py:457`). | L | Section 3. | Section 3. |

#### 7. Tool, owner and stale rows

No builder touches these without the owner's word. The fix and the test are what each row would take after it.

| Row | Class | State on today's tree | Effort | Fix | Test; the mutation that turns it red |
|---|---|---|---|---|---|
| T75, knobs no surface reaches | tool | Holds: `--set` takes top-level keys only (its `--help`). The count of 23 keys was not recounted. | L | A flag per key he asks for, one at a time. | The help test of the integration layer; the flag dropped. |
| T113, md5s missing in the reports | tool | Holds: `director_render.py:2099` keeps 16 characters of the sha256; `transitions.py:1326, 1442–1452` has three clock keys and no mp4 md5. The studio's records carry the full values. | S | Add the mp4's md5 and the full sha256 to both files. | The report's md5 equals the file's; the key dropped. |
| T122, the surface fit | tool | Holds: `MODES` has `reshot` and `loose` only (`reveal.py:157–159`). Ruled in on 2026-11-18; brief W1-B designs it. | L | A third mode that fits on groove maps. | W1-B's harness checks. |
| T123, the AFTER-frame export | tool | Holds; ruled in and designed with T122. | L | An export option on AFTER's frame with a coverage mask. | W1-B's harness checks. |
| T74, request pickup at boot | owner | Holds: `.claude/hooks/session-start.sh` names no request. | S | The hook line of `b_pair_research.md`, Part 3. | An open request in a scratch copy is printed; the line removed. |
| T94, stall rule on sheets | owner | Holds: one bar for every method (`views/measures.py:16, 89`). The row says not to ask again. | S | A sheets pass's opening frames close motion. | The s6 series gives no stall; the rule put back. |
| T102, one blue for two meanings | owner | Holds: `DESIGN.md:19, 21`. A question for today's redesign. | S | A new value for the Info colour. | A text test that the two values differ; the old value. |
| T103, hints without a key | owner | Holds: `core.js:21`. A question for today's redesign. | S | One key opens the focused region's hints. | A keyboard drive on `region.strip`; the key's handler removed. |
| T105, the small window's frame | owner | Holds: `FRAME_MIN` 240 (`viewer.js:90`). A question for today's redesign. | S | His choice of the floor. | The frame's height in a drive at 1280×800; the old floor. |
| T108, the warp default | owner | Holds: `transitions.py:1596`. | S | `--warp` defaults to none, and the preset's own value stands. | `flow-dissolve` reports 0.6 without the flag; the default 1.0 put back. |
| T109, eight dead `--set` keys | owner | Holds: `director_render.py:878–881`. | S | Read the three plan values after the knob loop; drop the other five. | `<name>.edge=0.2` changes `info.json`; the old order. |
| T110, the page script's plan folder | owner | Holds: `director_page.py:18, 173`. | S | A default-off `--plans-dir`. | A saved plan's words appear on the page; the flag ignored. |
| T114, the repaint zone | owner | Holds by reading; the share of 0.911 was not measured again. | M | A light match before the matte, or a `matte.thr` per leg. | The boxes' zone share falls; the match removed. |
| T117, the full director render's time | owner | Not timed: the load average was 5.2 at 13:06. | S | One timed render on an idle machine, then a decision. | None until it is timed. |
| T127, the glow on snow | owner | Holds in the script. It waits for a request about loops he closed today. | M | A `warm` key and a window on `glow`. | a3's md5 holds; snow glows without the key. |
| T130, the thaw's last leg | owner | Holds for stills 14 to 15 by the row; the loop is accepted. | M | A height order on the repaint leg. | a2 and s6 keep their md5s; the default order changed. |
| T111, open test requests | stale | The A1 test answers its own request (`test_a1_loop_flow.py:315–318`), and `reveal-studio requests` prints "no open requests". | S | Close the row. | None. |

#### 8. The register itself

- At 13:14 today the header says "T1–T125 · 125 rows · 106 OPEN". The file holds 134 rows, T1 to T134.
- The header's closed list lacks T76, T128 and T131, which their own rows close.
- T88's written fix would turn two acceptance tests red. T90's count is 17 errors, not 1. T96's grades are out of date.
- T104 names the wrong module. T106's later note calls 4,264 px a width.
- T115 says the recipe row covers the ease. It does not.

### Recommendation: the fix-now set (22 rows and N1 to N3)

| Class | Effort | Rows |
|---|---|---|
| web | S | T104, T107, T121, N2 |
| package | S | T134 with N1, T84, T85, T86, T87, T89, T92, T93 with T115, T116, T118, T133, N3 |
| package | M | T88 with T119, T90, T106 |
| script | S | T78, T79 |

That is 21 rows with code, and T111, which needs only its closing line. A row is in the set when its defect is confirmed in the
code. T107's defect is confirmed and only its rate is not, so its drive counts the requests before and after. T112's defect is
itself unknown, so it waits.

Order and ownership:
1. T134 with N1 first, alone: it changes `runner/process.py`, and T85, T88 and T119 change the same file after it.
2. T88 with T119 is a change to the runner's rules, so `references/studio.md` asks for `make acceptance` after it.
3. T93, T115 and T133 repin the same digests in `tests/test_registry.py`. One builder takes all three.
4. The web rows and N2 go to whoever owns the redesign's files, since both edit `panels.js` and `viewer.js`.
5. T90 last, once the other builders' tests are in.

Left out on purpose:
- T101 needs his eye.
- T100 and T120 wait for the snapshot rule.
- T80 to T83 have no reader today, and T96 is a refactor.
- T112 needs its measurement first.
- T125, T126 and T129 follow the tool's slice or a new flow.

### Relevant artifacts

| path:line | symbol | purpose |
|---|---|---|
| `studio/src/reveal_studio/runner/process.py:175–323` | `_wait`, `finalize` | the order of writes; the site of T134, N1, T85 |
| `studio/src/reveal_studio/jobs/rounds.py:16–48` | `open_round` | writes `round.json` last |
| `studio/src/reveal_studio/views/pair.py:578–645` | `build_pair_page` | the same order for the pair's page |
| `studio/src/reveal_studio/registry/schema.py:52, 172–173` | `TYPES`, the `rife` entries | where T133 lands |
| `studio/tests/test_registry.py:87, 279, 349, 407` | the counts, the frozen-plan test, the digests | what T133 and T93 repin |
| `studio/tests/test_loop_snapshot.py:119, 195–199, 637, 917` | the tile digests | what no loop stage or knob may change |
| `benchmarks/runs/2026-12-26/studio/agents/c_leftovers_probe/` | 7 probe files | every probe named above; the `test_probe_*.py` files run from a copy of `studio/tests/` |

### Constraints discovered

- `tests/test_loop_snapshot.py` is never regenerated (`references/studio.md`, "What phase B taught the routine"), yet T120's own
  text proposes to repin it. The two disagree, and a loop knob, a loop stage or a loop sentence cannot change until one yields.
- A review gate reason is part of a pinned override text, so its server wording is fixed too.
- The unit layer runs no JavaScript. A web fix gets a text test and needs a drive for its behaviour.

### Confidence: 90%

The race, N1, T84, T85, T86, T89, T92 and T133 rest on probes that ran. The other rows rest on reading today's files.

### Gaps

- The T134 fix was not run. One command was denied by the permission system: it deleted a scratch folder, patched a copy of the
  package there and ran the tests on it. I did not retry it.
- N2 and T107 were read in the code and not driven in a browser. The only servers were the unit fixtures' own, on free ports.
- T112 (two depth maps) and T117 (one timed render) need a measurement on an idle machine. Neither was made.
- T75's count of 23 keys and T114's share of 0.911 were taken from the rows.
- The fixes and tests in the tables are proposals. None was built.
- The integration and acceptance layers were not run. The unit layer ran twice on a scratch copy.
- The Playwright server did not connect at the start of this agent; nothing here needed it.
