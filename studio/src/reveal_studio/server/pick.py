"""The system's file dialog, opened as a child of the server on his press (his order of 2026-12-27; backlog T179).

A browser gives a page no path of a file it picked, and the studio links originals by path, so the server opens the
dialog: it runs on his own Mac, on 127.0.0.1. `pick_paths` starts `osascript` with SCRIPT, one NSOpenPanel, waits for
its answer and returns the paths as the dialog gave them. The program is `Settings.dialog`, resolved once at start
(config.py): a test's settings have none, so no test opens a dialog on his screen. The function opens none of the
picked files: the route that takes a path checks it as it checks a typed one (jobs/store.py).

What the dialog is told travels as one JSON argument, so no prompt and no path is ever part of the script's source. The
child ends in one of three ways, told apart by its exit and its output: a JSON list of paths (empty after a cancel), a
failure with its reason on stderr, or no answer within LIMIT_S, after which it is killed.

The child stays in the server's process group: Ctrl-C in the server's terminal closes an open dialog too.

Each path gets an id, kept in memory with the path for as long as the server runs (`PICKED`). The start screen's
pictures are asked for by that id (server/routes_start.py), so no request can name a file of its own.
"""

from __future__ import annotations

import json
import secrets
import subprocess
import threading
from pathlib import Path
from typing import Any

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, log, read_json, write_json
from reveal_studio.jobs.store import PHOTO_EXTS
from reveal_studio.registry.hints_pick import HINTS

LIMIT_S = 600.0
"""How long a dialog may stand open; the sentence `pick.left_open` names the same 10 minutes."""
MEMORY = "studio_pick.json"
"""Under benchmarks/runs/: {kind: the folder the last pick of that kind was made in}."""
PHOTO_TYPES = sorted(e.removeprefix(".") for e in PHOTO_EXTS)
CLIP_TYPES = ["public.movie"]
"""The system's own type for every video, so this list names no format the import has yet to rule on."""
KINDS: dict[str, list[str]] = {
    "photo": PHOTO_TYPES,
    "folder": [],
    "clip": CLIP_TYPES,
    "photo_or_clip": PHOTO_TYPES + CLIP_TYPES,
}
"""What may be picked, with the types the dialog lets through (a suffix or a type of the system)."""

SCRIPT = """
function run(argv) {
  ObjC.import('AppKit');
  const ask = JSON.parse(argv[0]);
  const app = $.NSApplication.sharedApplication;
  app.setActivationPolicy($.NSApplicationActivationPolicyAccessory);
  const panel = $.NSOpenPanel.openPanel;
  panel.canChooseFiles = !ask.folder;
  panel.canChooseDirectories = ask.folder;
  panel.canCreateDirectories = false;
  panel.allowsMultipleSelection = ask.multiple;
  if (ask.types.length) panel.allowedFileTypes = $(ask.types);
  panel.message = $(ask.prompt);
  panel.directoryURL = $.NSURL.fileURLWithPathIsDirectory($(ask.start), true);
  app.activateIgnoringOtherApps(true);
  const answer = Number(panel.runModal);
  if (answer !== Number($.NSModalResponseOK)) return '[]';
  return JSON.stringify(ObjC.unwrap(panel.URLs).map(u => ObjC.unwrap(u.path)));
}
"""
"""JavaScript for Automation. `panel.runModal` without parentheses is the call: the bridge runs a method that takes no
argument when it is read. An accessory app has no Dock icon and may still come to the front."""

PICKED: dict[str, str] = {}
"""The paths this server's own dialog returned, by the id its answer gave each: the newest PICKED_MAX of them."""
PICKED_MAX = 400

_open = threading.Lock()
"""Held while a dialog is open. One lock for the process, not one per App: there is one screen."""


def _say(key: str) -> str:
    return str(HINTS[key]["what"])


def _asked(kind: Any, multiple: Any, prompt_key: Any) -> tuple[str, bool, str]:
    """The request's three fields, checked: the kind, whether several may be chosen, and the prompt's sentence."""
    if not isinstance(kind, str) or kind not in KINDS:
        raise StudioError(f"the dialog picks one of {sorted(KINDS)}, not {kind!r}", 400)
    if not isinstance(multiple, bool):
        raise StudioError("`multiple` is true or false", 400)
    if multiple and kind == "folder":
        raise StudioError("the dialog picks one folder at a time", 400)
    key = prompt_key or ("prompt.photos" if multiple and kind == "photo" else f"prompt.{kind}")
    if not isinstance(key, str) or not key.startswith("prompt.") or key not in HINTS:
        raise StudioError(f"no prompt is named {key!r} (registry/hints_pick.py)", 400)
    return kind, multiple, _say(key)


def _start_folder(settings: Settings, kind: str) -> Path:
    """Where the last pick of this kind was made, while that folder exists; else the home folder."""
    kept = read_json(settings.runs / MEMORY)
    last = kept.get(kind) if isinstance(kept, dict) else None
    return Path(last) if isinstance(last, str) and Path(last).is_dir() else Path.home()


def _remember(settings: Settings, kind: str, first: str) -> None:
    """Keeps the folder the pick was made in: the parent of a file, and of a folder too, so the next dialog shows the
    folder's neighbours and not its inside."""
    kept = read_json(settings.runs / MEMORY)
    try:
        write_json(settings.runs / MEMORY, {**(kept if isinstance(kept, dict) else {}), kind: str(Path(first).parent)})
    except OSError as e:  # the pick stands; the next dialog starts in the home folder
        log(f"the picked folder was not kept: {e}")


def _keep(paths: list[str]) -> list[str]:
    """An id per path, no request can guess it."""
    ids = [secrets.token_urlsafe(12) for _ in paths]
    PICKED.update(zip(ids, paths, strict=True))
    for old in list(PICKED)[: max(0, len(PICKED) - PICKED_MAX)]:
        PICKED.pop(old, None)
    return ids


def picked_path(key: str) -> Path:
    """The path an id stands for; 404 for one this server did not give out."""
    if key not in PICKED:
        raise StudioError("no such pick: choose the file again", 404)
    return Path(PICKED[key])


def _answer(out: bytes) -> list[str] | None:
    """The paths the child printed, or None when it printed anything but a JSON list of absolute paths."""
    try:
        paths = json.loads(out)
    except ValueError:
        return None
    ok = isinstance(paths, list) and all(isinstance(p, str) and Path(p).is_absolute() for p in paths)
    return paths if ok else None


def _ask(program: Path, ask: Json) -> list[str]:
    """Opens the dialog and waits for it. The child is gone when this returns or raises."""
    argv = [str(program), "-l", "JavaScript", "-e", SCRIPT, json.dumps(ask)]
    pipe = subprocess.PIPE
    try:
        # 2026-12-27: S603: the argv is a list, and its one free text is the JSON argument
        child = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=pipe, stderr=pipe)  # noqa: S603
    except OSError as e:
        log(f"file dialog: {e}")
        raise StudioError(_say("pick.failed"), 500) from None
    log(f"file dialog: pid {child.pid}")
    try:
        out, err = child.communicate(timeout=LIMIT_S)
    except subprocess.TimeoutExpired:
        # 504, never 408: Chrome sends a request again after a 408 on a reused connection, which would open a new dialog
        raise StudioError(_say("pick.left_open"), 504) from None
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate()
    paths = _answer(out) if child.returncode == 0 else None
    if paths is None:
        log(f"file dialog: exit {child.returncode}: {(err or out).decode('utf-8', 'replace').strip()[-400:]}")
        raise StudioError(_say("pick.failed"), 500)
    return paths


def pick_paths(settings: Settings, kind: Any, multiple: Any = False, prompt_key: Any = None) -> Json:
    """Opens the dialog for one kind of thing and answers `{paths, ids, cancelled}`; several files come in the order of
    their names, as a folder's stills do. Refusals: 400 for a request it does not know, 501 with `typed` where no
    program opens a dialog (the page then shows its typed field), 409 while a dialog is open, 504 after LIMIT_S."""
    kind, multiple, prompt = _asked(kind, multiple, prompt_key)
    if settings.dialog is None:
        raise StudioError(_say("pick.no_program"), 501, {"typed": True})
    if not _open.acquire(blocking=False):
        raise StudioError(_say("pick.open"), 409)
    try:
        start = _start_folder(settings, kind)
        ask = {
            "folder": kind == "folder",
            "multiple": multiple,
            "types": KINDS[kind],
            "prompt": prompt,
            "start": str(start),
        }
        paths = sorted(_ask(settings.dialog, ask))
    finally:
        _open.release()
    if paths:
        _remember(settings, kind, paths[0])
    return {"paths": paths, "ids": _keep(paths), "cancelled": not paths}
