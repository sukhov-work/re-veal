---
reader: the main thread, builder B2 (the start screen on these functions), the next session
shape: report
date: 2026-12-27
---
# S1: the system file dialog

The studio's server now opens the Mac's own file dialog on a press and answers with full paths. The real dialog came up in front of the owner's Chrome and returned a folder's path through my server. Only the folder kind was on screen, and no person has clicked in it yet. No form uses it so far: builder B2 puts the forms on it.

This copy stands outside the repo. `benchmarks/runs/2026-12-27/` was deleted at about 15:21, with the first copy and my probe folder `e_s1_probe/`. The numbers below were read before that; the files behind them are lost. The cause of the deletion is not established. My own test run on the shared tree (15:20:24 to 15:22:58) overlaps it.

| Gate, 2026-12-27 | Result |
|---|---|
| commit 89ac2fc plus my change alone, in a copy, 15:14 to 15:20 | green: ruff, mypy, 802 unit tests (783 before, 19 are mine), vulture, deptry, the import contracts, the prose check. `pip-audit` was not run there; no dependency changed |
| `make -C studio qa` on the shared tree, 14:57 and 15:04 | red both times: first ruff on `registry/hints_marks.py`, then 10 of 1,062 unit tests; none is mine (section 4) |
| `make -C studio test` on the shared tree, 15:20 | never finished. Its 38 integration tests passed; a SIGTERM I did not send ended it at 15:22:58. A second start was killed after 6 s |

## 1. What was built

| File under `studio/` | What it holds |
|---|---|
| `src/reveal_studio/server/pick.py` | `pick_paths(settings, kind, multiple, prompt_key)`: the checks, the child, the memory of the last folder |
| `server/routes.py` | the row `POST /api/pick`; the shared table has 29 rows |
| `web/js/pick.js`, one tag in `web/index.html` after `look.js` | `pickPath` and `drawPicked` |
| `registry/hints_pick.py`, joined in `registry/hints.py` | 18 rows: 3 controls, 11 prompts, 4 sentences for the page |
| `config.py` and its test (the main thread's yes) | `Settings.dialog` and `REVEAL_STUDIO_DIALOG`. `_claude` became `_program`, which finds both programs; the module's docstring is wrapped anew |
| `tests/test_pick.py`, `tests/fakes/dialog.py` | 18 tests and the fake program |

| Body or answer | Shape |
|---|---|
| body | `{"kind": "photo", "multiple": false, "prompt_key": "prompt.before"}`; `kind` is `photo`, `folder`, `clip` or `photo_or_clip`; `multiple` is refused for a folder; `prompt_key` may be left out |
| 200 | `{"paths": [...], "cancelled": false}`; a cancel is `{"paths": [], "cancelled": true}`; several files come sorted by path |
| 400, 409, 500 | an unknown request; a dialog is open already; the program failed (the reason is in the server's log) |
| 501 with `"typed": true` | no program opens a dialog here; the page shows its typed field |
| 504 | the dialog stood open for 10 minutes and was ended |

- The dialog starts in the folder where the last pick of that kind was made, else in the home folder. The memory is `benchmarks/runs/studio_pick.json`. For a picked folder it keeps the parent, so the next dialog shows the neighbours.
- A photo pick lets through the 12 suffixes of `PHOTO_EXTS`. A clip pick uses the system's type for any video, since the repo has no list of clip formats.
- The timeout is a 504 and not a 408: Chrome 159 sent one POST three times after a 408, and once after a 504.
- To turn it off, take out the route's row and the script tag. Nothing calls either yet.

## 2. The two candidates

| | AppleScript `choose file` | JavaScript with `NSOpenPanel` (chosen) |
|---|---|---|
| seen | no window at 1.0 s and 2.2 s; ended at 3.0 s. `activate` alone takes 2.1 s here | 0.7 s after the start, the front app and the topmost window |
| several paths | printed joined by ", ", so a comma in a name breaks the parsing [INFERRED] | a JSON list |

The dialog asked for no Automation permission: the system's permission log of those minutes (640 lines) holds one silent keyboard check per child and no request for Apple Events.

## 3. Live probes: three, all on 2026-12-27

| Time | What | Ended by |
|---|---|---|
| 14:46:09, 3.0 s | AppleScript, pid 83621 | my kill by pid; gone |
| 14:46:34, 4.0 s | the shipped script, folder kind, pid 83916 | my kill by pid; gone |
| 14:50:35, 3.1 s | the shipped script through my server on port 8471, folder kind, pid 86393, over Chrome; a second press got the 409 | a timer the probe added, which ended the panel with the "Choose" code; gone |

The third answered 200 with a folder named with a space, Cyrillic, "é" and a comma. That is the start folder echoed, with its accents as separate code points; it does not show what a clicked file returns. Compare paths by file, never as text. For every kind, with one file and with several, I also ran the shipped script up to the line that shows the panel: seven runs, exit 0, types and prompt as asked.

## 4. Tests

27 mutations on a copy, one at a time, each turned a test red: 22 in `test_pick.py`, 2 in `test_config.py`, 1 each in `test_server.py`, `test_registry.py` and `test_prose.py`.

The ten red tests of 15:11 come from other builders' changes:

| Test | What it met |
|---|---|
| `test_server.py`, the page's assets | the scripts `changes`, `timeline`, `editor` are not in the pinned list; it passed right after I added `pick` |
| `test_server.py`, every route is hit | the row lists of `routes_edit` and `routes_timeline` are not in its splice |
| `test_page.py`, what the browser keeps | the key `studio_screen` in place of `studio_view` |
| `test_registry.py` (2), `test_server_pair.py` (1) | 15 rulings in place of 7 |
| `test_server_director.py` | three new director routes without a test |
| `test_chain.py`, `test_timeline.py`, `test_director_flow.py` (1 each) | a chain's state, the wording of a refusal, a saved director plan |

`mypy` named three errors in `registry/signals.py` at 14:57.

## 5. The drive

Real clicks in my headless Chrome on a server with the fake program: the pressed button read "the file dialog is open"; three presses started one program; a pick showed its short name, the full path in its title, and "change"; a cancel left it as it was; no typed field was on the page. Without the program, the first press turned that field into a typed one. A dialog open for 570 s still gave its path to the page. No page exception.

## 6. For builder B2

```
drawPicked(host, paths, {kind, multiple, prompt, label, aria, onpick})   // host.picked holds the full paths
pickPath(kind, {btn, multiple, prompt})                                  // resolves with the paths, [] after a cancel
```

- "Used before" calls `drawPicked(host, [path], opts)`. `formErr(err, text, '#hostId')` marks the host after a refusal; call `clearErr(host)` in `onpick`, since a pick fires no `input` event.
- Prompts: `prompt.before`, `prompt.after`, `prompt.photo_a`, `prompt.photo_b`, `prompt.photo_folder`, `prompt.run_folder`, and one per kind.
- `make acceptance` plays the dialog so: `REVEAL_STUDIO_DIALOG` names an executable that runs `studio/tests/fakes/dialog.py` (`Dialog` in `tests/test_pick.py` writes one), and `FAKE_DIALOG` names a JSON file. Write `{"paths": ["/full/path.jpg"]}` into it before each press. Such a drive overwrites `benchmarks/runs/studio_pick.json`: save it before and put it back after.

## 7. The sentence for `AGENTS.md`

> On the owner's press the server starts the system's file dialog as a child (`osascript`, `server/pick.py`; his order of 2026-12-27); it opens no connection and reads none of the files he picks, and the route that takes a path checks it as before.

## 8. Not done, not proved

- UNVERIFIED on screen: the photo and clip kinds, a person's click, several files, the cancel button, DNG and ARW, and a start in Downloads, where macOS may ask once for access.
- A server stopped by its pid alone leaves an open dialog on the screen. Ctrl-C in its terminal closes it too. Both were run with the fake.
- One dialog at a time holds per server process: the lock is a module variable, since `app.py` was not mine.
- Documents that need a line: `studio/README.md:98`, `cli.py:11` and its `check`, `studio/ARCHITECTURE.md` (lines 65, 107, 232), `conventions/studio.md`, `conventions/contracts.md`, `STUDIO.md` section 13, backlog row T179.
- The design note gives S1 `web/js/home.js` and T179 keeps a typed field as a second way; my brief says otherwise on both, and I followed the brief.

## 9. Processes

Servers 84331 (8471), 90747 (8473) and 91407 (8474) and headless Chrome 90749 (9473) are stopped and gone, and so are two short servers on port 8476. My drives made no job. I removed `benchmarks/runs/studio_pick.json`, which they had written.
