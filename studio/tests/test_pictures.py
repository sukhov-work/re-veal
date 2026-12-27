"""The small pictures of the page (media/pictures.py, server/handler.py): the second drive of 2026-12-27 met nine clips
whose picture answered with a server error while the page asked for it several times at once (its finding A4)."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, write_json
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.store import create_pair_job, find_job
from reveal_studio.media import pictures
from reveal_studio.registry.flows import stage_def
from reveal_studio.runner.choosers import run_now
from reveal_studio.runner.process import Runner

from .conftest import Client, wait_record

Job = tuple[Path, Json]


@pytest.fixture
def pair(settings: Settings, runner: Runner, fixture_pair: str) -> Job:
    j = create_pair_job(settings, fixture=fixture_pair)
    d = find_job(settings, j["id"])
    rec = run_now(runner, d, j, stage_def("pair", "render"), {"draft": 480})
    assert wait_record(d, rec["id"])["state"] == "done"
    return d, j


def shown(settings: Settings, at: Job) -> Path:
    c = candidates(settings, *at)[0]
    return pictures.thumb_path(settings, *at, "render", c["kind"], c["name"])


def test_a_picture_asked_for_at_once_is_made_once_and_served_whole(
    settings: Settings, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A write takes a moment, and whoever finds the file meanwhile reads half of it. Mutations: the lock out of
    thumb_path, or the picture written in its place in place of beside it."""
    wrote: list[str] = []
    real = cv2.imencode

    def slowly(path: str, im: Any, opt: list[int]) -> bool:
        wrote.append(path)
        data = real(Path(path).suffix, im, opt)[1].tobytes()
        with open(path, "wb") as f:
            f.write(data[: len(data) // 2])
            f.flush()
            time.sleep(0.15)
            f.write(data[len(data) // 2 :])
        return True

    monkeypatch.setattr(cv2, "imwrite", slowly)
    got: list[bytes] = []

    def ask(after: float) -> None:
        time.sleep(after)
        got.append(shown(settings, pair).read_bytes())

    asks = [threading.Thread(target=ask, args=(0.02 * i,)) for i in range(8)]
    for t in asks:
        t.start()
    for t in asks:
        t.join()
    assert len(got) == 8 and len(set(got)) == 1 and len(wrote) == 1
    assert cv2.imdecode(np.frombuffer(got[0], np.uint8), cv2.IMREAD_COLOR) is not None
    assert [p.name for p in (pair[0] / "cache" / "thumbs").iterdir() if p.name.startswith(".")] == []


def test_a_decode_under_way_is_not_read(settings: Settings, pair: Job) -> None:
    """The first frame of a decode stands there half written while the others follow. Mutation: the frame read without
    a look at the decode's own marker."""
    c = candidates(settings, *pair)[0]
    folder = pair[0] / "cache" / "frames" / f"{c['kind']}_{c['name']}_{c['md5_mp4'][:8]}"
    folder.mkdir(parents=True)
    cv2.imwrite(str(folder / "f0000.jpg"), np.zeros((48, 64, 3), np.uint8))  # black, as what is not written yet
    im = cv2.imread(str(shown(settings, pair)))
    assert im is not None and im.mean() > 20


def test_what_cannot_be_shown_says_so_and_is_no_server_error(client: Client, settings: Settings, pair: Job) -> None:
    """Mutation: the code 500 back, or the reason left out."""
    d, j = pair
    c = candidates(settings, d, j)[0]
    mp4 = c["dir"] / c["mp4"]
    mp4.write_bytes(b"no clip")
    code, body, _ = client.get(f"/api/jobs/{j['id']}/thumb/render/{c['kind']}/{c['name']}")
    assert (code, body["error"]) == (404, f"the clip {c['name']} holds no frame that can be read")
    (d / "photo.heic").write_bytes(b"a photo that cv2 does not read")
    row = {**j["inputs"][0], "path": str(d / "photo.heic"), "link": None, "sha256": "f" * 64}
    write_json(d / "job.json", {**j, "inputs": [row, *j["inputs"][1:]]})
    code, body, _ = client.get(f"/api/jobs/{j['id']}/thumb/raw/0")
    assert code == 404 and body["error"].startswith("no picture can be read from ") and "photo.heic" in body["error"]
    with pytest.raises(StudioError, match="no draft render gone"):
        pictures.thumb_path(settings, d, j, "render", "draft", "gone")
