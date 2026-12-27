"""The file dialog (server/pick.py, POST /api/pick), played by tests/fakes/dialog.py: no test opens a real one. The
plain settings have no program at all; `Dialog` gives them the fake and steers it per press."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any
from urllib.parse import quote

import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json
from reveal_studio.jobs.store import PHOTO_EXTS
from reveal_studio.registry.hints import HINTS
from reveal_studio.runner.process import Runner
from reveal_studio.server import pick
from reveal_studio.server.app import App, StudioServer

from .conftest import FAKES, FLAGS, Client, wait_for, write_stills

WEB = Path(__file__).resolve().parents[1] / "src" / "reveal_studio" / "web"
PICK_JS = (WEB / "js" / "pick.js").read_text()


class Dialog:
    """The fake program, the answer it gives next, and what it was started with."""

    def __init__(self, folder: Path) -> None:
        self.program = folder / "dialog"
        self.program.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{FAKES / "dialog.py"}" "$@"\n')
        self.program.chmod(0o755)
        self.steer = folder / "dialog.json"

    def gives(self, *paths: Path | str, **more: Any) -> None:
        self.steer.write_text(json.dumps({"paths": [str(p) for p in paths], **more}))

    @property
    def seen(self) -> list[Json]:
        f = Path(f"{self.steer}.seen")
        return [json.loads(x) for x in f.read_text().splitlines()] if f.is_file() else []


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    h = tmp_path / "home"
    h.mkdir()
    monkeypatch.setenv("HOME", str(h))
    return h


@pytest.fixture
def dialog(tmp_path: Path, home: Path, monkeypatch: pytest.MonkeyPatch) -> Dialog:
    folder = tmp_path / "program"
    folder.mkdir()
    d = Dialog(folder)
    monkeypatch.setenv("FAKE_DIALOG", str(d.steer))
    return d


@pytest.fixture
def served(settings: Settings, dialog: Dialog) -> Iterator[Client]:
    """A live server whose settings name the fake program."""
    s = replace(settings, dialog=dialog.program)
    httpd = StudioServer(App(settings=s, flags=FLAGS, runner=Runner(s, FLAGS)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield Client(s.port)
    finally:
        httpd.shutdown()
        httpd.server_close()


@pytest.fixture
def photos(tmp_path: Path) -> list[Path]:
    """Two photos in a folder named like his: a space, Cyrillic, and letters whose accents are their own code points."""
    folder = tmp_path / "Telegram Desktop" / "ангел e\u0301 \u00e9, й"
    return [folder / f"IMG_{i:04d}.jpg" for i in (1, 2) if write_stills(folder)]


def gone(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return True
    return False


def ask(c: Client, kind: str, **more: Any) -> tuple[int, Json]:
    code, body, _ = c.post("/api/pick", {"kind": kind, **more})
    if code == 200:  # an id per path; what they open is the test of the start screen's pictures
        assert len(set(body.pop("ids"))) == len(body["paths"])
    return code, body


def test_one_photo_comes_back_as_the_dialog_gave_it_and_makes_a_job(
    served: Client, dialog: Dialog, photos: list[Path]
) -> None:
    """Mutation: a path normalised on the way (NFC), or split at its comma or its space, turns this red; the job route
    then checks and links the two as it does typed ones."""
    got = []
    for p, key in zip(photos, ("prompt.before", "prompt.after"), strict=True):
        dialog.gives(p)
        code, body = ask(served, "photo", prompt_key=key)
        assert (code, body) == (200, {"paths": [str(p)], "cancelled": False})
        got += body["paths"]
    assert [s["ask"]["prompt"] for s in dialog.seen] == ["Choose the before photo.", "Choose the after photo."]
    code, made, _ = served.post("/api/jobs", {"flow": "align", "a": got[0], "b": got[1], "seq": "two"})
    assert code == 201 and [i["path"] for i in made["job"]["inputs"]] == [str(p.resolve()) for p in photos]
    code, refused, _ = served.post("/api/jobs", {"flow": "align", "a": got[0], "b": str(photos[0].parent)})
    assert code == 400 and refused["field"] == "b"  # a picked path is refused as a typed one is


def test_several_photos_come_in_the_order_of_their_names(served: Client, dialog: Dialog, photos: list[Path]) -> None:
    """Mutation: the dialog's own order kept, or `multiple` not handed on."""
    dialog.gives(photos[1], photos[0])
    code, body = ask(served, "photo", multiple=True)
    assert (code, body["paths"]) == (200, [str(p) for p in photos])
    said = dialog.seen[0]["ask"]
    assert (said["multiple"], said["folder"]) == (True, False)
    assert said["prompt"] == HINTS["prompt.photos"]["what"]


def test_what_each_kind_lets_through(served: Client, dialog: Dialog) -> None:
    """Mutation: a format both tools read left out of the photos, or a folder pick that lets files through."""
    dialog.gives()
    for kind in pick.KINDS:
        assert ask(served, kind)[0] == 200
    said = {k: s["ask"] for k, s in zip(pick.KINDS, dialog.seen, strict=True)}
    assert {f".{t}" for t in said["photo"]["types"]} == PHOTO_EXTS
    assert said["photo_or_clip"]["types"] == [*said["photo"]["types"], *said["clip"]["types"]]
    assert [k for k, a in said.items() if a["folder"]] == ["folder"] and said["folder"]["types"] == []


def test_the_dialog_starts_where_the_last_pick_of_that_kind_was_made(
    served: Client, dialog: Dialog, photos: list[Path], home: Path, settings: Settings
) -> None:
    """Mutation: one memory for every kind, a picked folder opened from its inside, a cancel that forgets, or a folder
    that is gone handed to the dialog, turns this red."""
    folder = photos[0].parent
    dialog.gives(folder)
    ask(served, "folder")
    dialog.gives()
    ask(served, "folder")
    ask(served, "photo")
    ask(served, "folder")
    starts = [s["ask"]["start"] for s in dialog.seen]
    assert starts == [str(home), str(folder.parent), str(home), str(folder.parent)]
    kept = settings.runs / "studio_pick.json"
    assert json.loads(kept.read_text()) == {"folder": str(folder.parent)}
    shutil.rmtree(folder.parent)
    ask(served, "folder")
    kept.write_text("[]")  # a file that holds something else
    ask(served, "folder")
    assert [s["ask"]["start"] for s in dialog.seen[-2:]] == [str(home), str(home)]


def test_a_cancel_is_an_empty_answer(served: Client, dialog: Dialog, settings: Settings) -> None:
    """Mutation: a cancel answered as an error, or kept as a pick."""
    dialog.gives()
    assert ask(served, "photo") == (200, {"paths": [], "cancelled": True})
    assert not (settings.runs / "studio_pick.json").exists()


def test_a_second_press_while_a_dialog_is_open_is_told_so(served: Client, dialog: Dialog, photos: list[Path]) -> None:
    """Mutation: the lock taken after the child starts (two dialogs open), or not given back."""
    dialog.gives(photos[0], seconds=1.5)
    first: list[tuple[int, Json]] = []
    t = threading.Thread(target=lambda: first.append(ask(served, "photo")))
    t.start()
    wait_for(lambda: dialog.seen)
    code, body = ask(served, "folder")
    assert (code, body) == (409, {"error": HINTS["pick.open"]["what"]})
    t.join(20)
    assert first == [(200, {"paths": [str(photos[0])], "cancelled": False})]
    assert len(dialog.seen) == 1
    dialog.gives()
    assert ask(served, "folder")[0] == 200


def test_a_dialog_nobody_answers_is_ended(served: Client, dialog: Dialog, monkeypatch: pytest.MonkeyPatch) -> None:
    """The child ignores SIGTERM. Mutation: terminate() in place of kill(), no end at all, a 408 (a browser sends the
    request again and a new dialog opens), or a lock that stays taken."""
    assert pick.LIMIT_S == 600 and "10 minutes" in HINTS["pick.left_open"]["what"]
    monkeypatch.setattr(pick, "LIMIT_S", 1.5)
    dialog.gives(seconds=60, stubborn=True)
    t0 = time.monotonic()
    code, body = ask(served, "photo")
    assert (code, body) == (504, {"error": HINTS["pick.left_open"]["what"]}) and time.monotonic() - t0 < 10
    assert gone(dialog.seen[0]["pid"])
    dialog.gives()
    assert ask(served, "photo") == (200, {"paths": [], "cancelled": True})


@pytest.mark.parametrize(
    "answer", [{"dies": "execution error: no window server (-600)"}, {"says": "/a.jpg, /b.jpg"}, {"paths": ["b.jpg"]}]
)
def test_a_dialog_that_fails_is_no_cancel(
    served: Client, dialog: Dialog, answer: Json, capsys: pytest.CaptureFixture[str]
) -> None:
    """Mutation: the exit code not read, or an answer that is no list of absolute paths taken as one. The reason goes to
    the server's log."""
    dialog.steer.write_text(json.dumps(answer))
    assert ask(served, "photo") == (500, {"error": HINTS["pick.failed"]["what"]})
    assert "file dialog: exit" in capsys.readouterr().err


def test_a_program_that_does_not_start_is_a_failure_too(settings: Settings, dialog: Dialog, tmp_path: Path) -> None:
    """Mutation: the OSError let through (a 500 that names FileNotFoundError), or the lock kept."""
    for _ in range(2):
        with pytest.raises(pick.StudioError, match="did not open") as e:
            pick.pick_paths(replace(settings, dialog=tmp_path / "absent"), "photo")
        assert e.value.code == 500


def test_no_text_of_ours_is_part_of_the_script(served: Client, dialog: Dialog, tmp_path: Path) -> None:
    """The start folder and the prompt travel in one JSON argument. Mutation: either formatted into SCRIPT."""
    odd = tmp_path / "a'); $.exit(1); \" \\ й"
    odd.mkdir()
    dialog.gives(odd / "x.jpg")
    ask(served, "photo")
    dialog.gives()
    ask(served, "photo", prompt_key="prompt.after")
    for s in dialog.seen:
        assert s["argv"][:4] == ["-l", "JavaScript", "-e", pick.SCRIPT] and len(s["argv"]) == 5
    assert dialog.seen[1]["ask"]["start"] == str(odd)
    assert "Choose the" not in pick.SCRIPT and "%" not in pick.SCRIPT


def test_a_request_it_does_not_know_opens_nothing(served: Client, dialog: Dialog) -> None:
    """Mutation: one of the checks dropped, or run after the program starts."""
    dialog.gives()
    for body in (
        {},
        {"kind": "app"},
        {"kind": ["photo"]},
        {"kind": "photo", "multiple": "false"},
        {"kind": "folder", "multiple": True},
        {"kind": "photo", "prompt_key": "control.pick"},
        {"kind": "photo", "prompt_key": "prompt.nothing"},
        {"kind": "photo", "prompt_key": 3},
    ):
        assert served.post("/api/pick", body)[0] == 400, body
    assert served.get("/api/pick")[0] == 404
    assert dialog.seen == []


def test_without_a_program_the_page_is_told_to_show_a_typed_field(client: Client, settings: Settings) -> None:
    """The plain settings have none, so no other test can open a dialog. Mutation: `typed` dropped from the answer, or
    settings that look on the process's own PATH."""
    assert settings.dialog is None
    code, body, _ = client.post("/api/pick", {"kind": "photo"})
    assert (code, body) == (501, {"error": HINTS["pick.no_program"]["what"], "typed": True})


@pytest.mark.skipif(shutil.which("osacompile") is None, reason="osacompile is part of macOS")
def test_the_script_is_javascript_the_system_takes(tmp_path: Path) -> None:
    """Compiled, never run. Mutation: a bracket dropped from SCRIPT (every other test plays the program)."""
    out = subprocess.run(
        ["osacompile", "-l", "JavaScript", "-o", str(tmp_path / "pick.scpt"), "-e", pick.SCRIPT],
        capture_output=True,
        text=True,
    )
    assert out.returncode == 0, out.stderr


# ---------------------------------------------------------------- the page's two functions, read as text


def test_the_page_asks_for_prompts_the_table_holds() -> None:
    """Mutation: a prompt key a form names that registry/hints_pick.py lacks (the press would answer 400)."""
    named = {k for p in (WEB / "js").glob("*.js") for k in re.findall(r"'(prompt\.\w+)'", p.read_text())}
    assert sorted(k for k in named if k not in HINTS) == []
    assert all(f"prompt.{k}" in HINTS for k in pick.KINDS)


def test_a_typed_field_shows_only_after_the_server_said_there_is_no_dialog() -> None:
    """His order: no raw path in the browser. Mutation: a field drawn without S.noDialog, S.noDialog set by any other
    refusal, or a second script that posts to the route by itself."""
    draw = PICK_JS.split("function drawPicked(")[1]
    typed, normal = draw.split("return;}\n host.innerHTML=", 1)
    assert "if(S.noDialog){" in typed and "<input " in typed and "<input" not in normal and "<textarea" not in normal
    assert "if(e.extra&&e.extra.typed){S.noDialog=e.message;" in normal
    assert PICK_JS.count("S.noDialog=") == 1
    scripts = {p.stem: p.read_text() for p in (WEB / "js").glob("*.js")}
    assert [n for n, t in scripts.items() if "'/api/pick'" in t] == ["pick"]
    assert not [n for n, t in scripts.items() if n != "pick" and "noDialog" in t]


def test_the_pressed_button_says_the_dialog_is_open() -> None:
    """The dialog may stand on another screen. Mutation: the words dropped, or the press sent twice (busy's guard)."""
    ask_js = PICK_JS.split("async function pickPath")[1].split("\nconst ")[0]
    assert "busy(o.btn,()=>{o.btn.textContent='the file dialog is open';" in ask_js
    assert "title=\"'+esc(all)" in PICK_JS and "change</button>" in PICK_JS


# ---------------------------------------------------------------- the start screen's pictures (server/routes_start.py)


def picked(c: Client, kind: str) -> list[str]:
    ids: list[str] = c.post("/api/pick", {"kind": kind})[1]["ids"]
    return ids


def test_a_picture_is_shown_for_what_the_dialog_returned_and_nothing_else(
    served: Client, dialog: Dialog, photos: list[Path], tmp_path: Path
) -> None:
    """The main thread's condition. Mutations: a path in the request read as one, an id served for another file, or a
    folder's hidden and raw files listed as stills."""
    dialog.gives(photos[0])
    [one] = picked(served, "photo")
    code, got, _ = served.get(f"/api/picked/{one}")
    assert (code, got["name"], got["count"]) == (200, photos[0].name, 1)
    code, jpg, h = served.get(got["stills"][0]["url"])
    assert (code, jpg[:2], h["content-type"]) == (200, b"\xff\xd8", "image/jpeg")
    assert served.get(f"/api/picked/{one}/1.jpg")[0] == 404
    dialog.gives(photos[0].parent)
    [folder] = picked(served, "folder")
    code, got, _ = served.get(f"/api/picked/{folder}")
    assert ([s["name"] for s in got["stills"]], got["count"], got["sequences"]) == (
        ["IMG_0001.jpg", "IMG_0002.jpg"],
        2,
        [],
    )
    asked = quote(str(photos[1]))
    for key in ("nobody", asked, asked.replace("/", "%2F"), quote(asked), "..", f"{one}x"):
        assert served.get(f"/api/picked/{key}")[0] == 404, key
        assert served.get(f"/api/picked/{key}/0.jpg")[0] == 404, key
    raw = tmp_path / "x.heic"
    raw.write_bytes(b"not read by cv2")
    dialog.gives(raw)
    [heic] = picked(served, "photo")
    assert served.get(f"/api/picked/{heic}")[1]["stills"] == [{"name": "x.heic", "url": None}]
    assert served.get(f"/api/picked/{heic}/0.jpg")[0] == 404


def test_an_older_run_folder_names_its_photo_sets(served: Client, dialog: Dialog, tmp_path: Path) -> None:
    """The adoption asks for no typed name. Mutation: a folder under in/ without a prep offered."""
    for name in ("angel", "wand"):
        (tmp_path / "run/in" / name).mkdir(parents=True)
    (tmp_path / "run/in/angel/prep.json").write_text("{}")
    dialog.gives(tmp_path / "run")
    [key] = picked(served, "folder")
    assert served.get(f"/api/picked/{key}")[1]["sequences"] == ["angel"]


def test_the_memory_of_picks_is_bounded(monkeypatch: pytest.MonkeyPatch) -> None:
    """Mutation: the oldest kept in place of the newest."""
    monkeypatch.setattr(pick, "PICKED", {})
    monkeypatch.setattr(pick, "PICKED_MAX", 2)
    ids = [pick._keep([f"/p/{i}"])[0] for i in range(3)]
    assert list(pick.PICKED) == ids[1:] and pick.picked_path(ids[2]) == Path("/p/2")
