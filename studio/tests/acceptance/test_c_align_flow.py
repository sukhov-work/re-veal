"""The align flow's acceptance (phase C, 2026-12-26) on the fixture pairs match_4, mismatch_3 and wall_2, through a
`reveal-studio serve` subprocess on a free port with a tmp lock against the real tree and the real reveal.py.

It makes three new align jobs under benchmarks/runs/<today>/studio/ (gitignored) and writes into no other job.
- match_4: the strict alignment twice (481 inliers, 0.79 px, confidence 94, the two stills' md5s; the second run says
  unchanged); the loose one (580, 1.4 px, 82), which leaves the strict folder as it was; the inlier map, with no point
  on the painted door; the change mask as a transparent PNG; an export on BEFORE's frame at its recorded md5 (137
  frames, 1080×1920) and its refused second run; an export on AFTER's frame, the studio's default; a fine-tune value
  past its limit, refused by the tool; one inside it, which an export then takes along.
- mismatch_3: refused with the reason, no .part folder.
- wall_2: a server restart during the strict alignment, re-attached and done with 86 inliers, none of them on the
  wall; the surface mode refused without an outline, then fitted inside it (169 inliers on the relief, 1.41 px on the
  held-out windows, the values of the wall pairs' method of 2026-11-17).
The originals and the listing of fixtures/ are compared at the end. The stage that copies a pair into fixtures/ never
runs here: its test is a unit test on a tmp root.

It skips when the repo root, the main venv's python or a photo at its recorded sha256 is absent. It never skips on
reveal.py's md5: a change of the tool that moves one of these numbers is what this test is for. Run it alone (about
two minutes): `studio/.venv/bin/pytest tests/acceptance/test_c_align_flow.py -m acceptance -s -q`.
"""

from __future__ import annotations

import contextlib
import os
import signal
import struct
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import ConfigError, Settings, resolve_settings
from reveal_studio.fs import Json, md5_file, read_json, sha256_file
from reveal_studio.media.align import picture_size

from ..conftest import Client, free_port
from .test_a1_loop_flow import Server, alive, foreign_running, md5s_of, poll, run, start, wait_quiet

pytestmark = pytest.mark.acceptance

PHOTOS = {
    "match_4": (
        "e9c5e9a4aa8a65c27da5102bd360fbe4f71b7e7eaadf235bfc9e8710e1f236fb",
        "43ce34cb746a9b9927b2784780bb7c2055a0414e5b15d798b3d93967ee1af8fd",
    ),
    "mismatch_3": (
        "b40d042bc390244796ecee27a9164529a7713533df0963bb6765080e444e27c9",
        "bd04d1e782ce2f842e912203f513019d1304deb90d6af3a96d35d02a41d617ed",
    ),
    "wall_2": (
        "1686c1d6c58440d9609af85907decd7bbc81d8e0950301485cb22d4f06ed5afa",
        "ad635c1b12f8badf71213e7088532613c584ab03c28cd8ffeb46ba28b286ae1b",
    ),
}
STRICT = {
    "before.jpg": "27c57e6703f827d0c3bb353ab0a8e09d",
    "after_aligned.jpg": "6691c6d40d276019409ce5ecc075e29e",
}
WIPE_9X16 = "7c8c5f5f965a36bff6de9698ae38261a"
"""match_4's wipe at 9:16 and 4.6 s on BEFORE's frame (c_align_research.md, 2026-12-26)."""
DOOR = [[690, 420], [1285, 420], [1285, 1865], [690, 1865]]
"""The painted door of match_4's utility box, read off before_full.jpg, in the photo's full pixels."""
WALL = [[0, 880], [4032, 1130], [4032, 3024], [3300, 3024], [1400, 2530], [0, 2000]]
"""wall_2's painted face (scripts/research/wall_pairs.py, the pair `b`)."""


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    """The real tree's settings on a free port with a tmp lock; skips with the reason when an input is absent."""
    try:
        s = resolve_settings(port=free_port(), lock=tmp_path / "studio.lock", open_browser=False)
    except ConfigError as e:
        pytest.skip(f"no repo root: {e}")
    if not s.python.exists():
        pytest.skip(f"the main venv's python {s.python} is absent (./setup.sh at the root)")
    for p, sha in originals(s):
        if not p.is_file() or sha256_file(p) != sha:
            pytest.skip(f"{p.name} is absent or not the photo the recorded values belong to")
    return s


def originals(s: Settings) -> list[tuple[Path, str]]:
    return [
        (s.fixtures / f"{name}_{side}.jpg", sha)
        for name, shas in PHOTOS.items()
        for side, sha in zip("SF", shas, strict=True)
    ]


def numbers(view: Json, mode: str) -> tuple[Any, ...]:
    m = view["modes"][mode]["metrics"]
    return m["method"], m["inliers"], m["rmse_px"], m["confidence"]


def stills(d: Path, mode: str) -> dict[str, str]:
    return {n: md5_file(d / "align" / mode / n) for n in STRICT}


def outline(pts: list[list[int]], size: list[int]) -> Json:
    image = {"w": size[0], "h": size[1]}
    return {"annotations": [{"still": "A", "kind": "polygon", "role": "subject", "pts": pts, "image": image}]}


class Drive:
    """The client of one served studio, and the jobs this test made."""

    def __init__(self, s: Settings, client: Client) -> None:
        self.s, self.client = s, client
        self.dirs: list[Path] = []

    def job(self, fixture: str) -> tuple[str, Path]:
        code, body, _ = self.client.post("/api/jobs", {"flow": "align", "fixture": fixture})
        assert code == 201, body
        job = body["job"]
        # linked, never copied; red if the creator copies a photo or takes A from the _F file
        assert [i["sha256"] for i in job["inputs"]] == list(PHOTOS[fixture])
        assert [os.readlink(self.s.root / i["link"]) for i in job["inputs"]] == [
            str(self.s.fixtures / f"{fixture}_{side}.jpg") for side in "SF"
        ]
        self.dirs.append(self.s.root / job["root"])
        return str(body["id"]), self.dirs[-1]

    def align(self, jid: str) -> Json:
        code, v, _ = self.client.get(f"/api/jobs/{jid}/align")
        assert code == 200, v
        return dict(v)

    def tile(self, jid: str, name: str) -> Json:
        return dict(next(t for t in self.client.get(f"/api/jobs/{jid}")[1]["stages"] if t["name"] == name))

    def refused(self, path: str, body: Json) -> tuple[int, str]:
        code, err, _ = self.client.post(path, body)
        return code, err.get("error", "")


def on_match_4(t: Drive, lines: list[str]) -> None:
    client = t.client
    jid, d = t.job("match_4")
    # the roster numbers through the studio's stage; red if the argv drifts from the CLI's default run or a change of
    # the tool moves the strict path
    first, _ = run(client, jid, "align", {})
    assert first["state"] == "done", first.get("reason")
    v = t.align(jid)
    assert numbers(v, "reshot") == ("sift", 481, 0.79, 94) and stills(d, "reshot") == STRICT
    again, _ = run(client, jid, "align", {})
    assert stills(d, "reshot") == STRICT and again.get("unchanged_from") == first["id"]
    assert t.align(jid)["modes"]["reshot"]["unchanged"] is True
    lines.append(f"match_4 {jid}: strict 481 · 0.79 px · 94 in {first['wall_s']} and {again['wall_s']} s, unchanged")

    # red if the two modes share a folder
    loose, _ = run(client, jid, "align", {"mode": "loose"})
    v = t.align(jid)
    assert numbers(v, "loose") == ("sift", 580, 1.4, 82) and stills(d, "reshot") == STRICT != stills(d, "loose")
    lines.append(f"  loose 580 · 1.4 px · 82 in {loose['wall_s']} s; the strict stills untouched")

    # the map: 481 points, none on the painted door, and a chip that names it; red if the points come in the pixels of
    # the reduced picture, or the count is taken over AFTER's points
    s = v["inliers"]["reshot"]
    assert (s["points"], s["share"], s["size_a"], s["crop"]) == (481, None, [1960, 2450], [13, 6, 1938, 2428])
    code, body, _ = client.post(f"/api/jobs/{jid}/annotations", outline(DOOR, s["size_a"]))
    assert code == 200, body
    s = t.align(jid)["inliers"]["reshot"]
    assert (s["inside"], s["share"], s["chip"]) == (0, 0.0, "no inlier on the subject")
    code, geometry, _ = client.get(s["geometry"])
    assert code == 200 and len(geometry["points_a"]) == 481
    code, err = t.refused(f"/api/jobs/{jid}/annotations", outline([[1, 1], [900, 1], [900, 900]], [1920, 2400]))
    assert code == 400 and "photo A is 1960×2450 px" in err
    lines.append("  481 points, 0 on the painted door")

    # every source opens at the size the view states; the mask is a PNG with alpha at the preview's size
    for src in v["sources"]:
        assert client.get(src["path"])[0] == 200, src["key"]
    code, png, _ = client.get(v["modes"]["reshot"]["mask"])
    preview = picture_size(d / "align" / "reshot" / "preview_before.jpg")
    assert code == 200 and list(struct.unpack(">IIBB", png[16:26])) == [*(preview or []), 8, 6]

    # the export at its recorded md5; red if the stage passes another frame, length or shape than its knobs say
    knobs = {"name": "wipe916", "aspect": "9:16", "frame": "before"}
    rec, _ = run(client, jid, "render", knobs)
    assert rec["state"] == "done", rec.get("reason")
    assert md5s_of(rec)["transition.mp4"] == WIPE_9X16 and md5s_of(rec)["before.jpg"] == STRICT["before.jpg"]
    code, r, _ = client.get(f"/api/jobs/{jid}/render/full/wipe916")
    assert code == 200 and (r["frames"], r["canvas"], r["fps"], r["unjudged"]) == (137, [1080, 1920], 30.0, False)
    code, err = t.refused(f"/api/jobs/{jid}/stages/render/run", {"knobs": knobs})
    assert code == 409 and "never overwritten" in err
    lines.append(f"  export wipe916 in {rec['wall_s']} s: {WIPE_9X16}, 137 frames, 1080×1920; the same name: 409")

    # AFTER's frame is the studio's default: its photo at its own size, and no before.jpg; red if the default is the
    # tool's
    rec, _ = run(client, jid, "render", {"name": "after45"})
    assert rec["state"] == "done" and rec["argv"][-2:] == ["--frame", "after"], rec.get("reason")
    folder = d / "match_4" / "after45"
    assert picture_size(folder / "after.png") == [2149, 2686] and not (folder / "before.jpg").exists()
    mine = next(e for e in t.align(jid)["exports"] if e["name"] == "after45")
    assert [f["name"] for f in mine["files"]] == [
        "transition.mp4",
        "after.png",
        "before_aligned.png",
        "before_coverage.png",
    ]
    lines.append(f"  export after45 in {rec['wall_s']} s on AFTER's frame, md5 {md5s_of(rec)['transition.mp4']}")

    # a value past its limit is the tool's to refuse, and the strict result stands; one inside it reaches the export
    rec, _ = run(client, jid, "align", {"dx": 0.2})
    tile = t.tile(jid, "align")
    assert rec["state"] == "refused" and "--dx 0.2 is outside its limits" in rec["reason"]
    assert (tile["state"], tile["last_attempt"]) == ("done", "failed: reshot") and stills(d, "reshot") == STRICT
    rec, _ = run(client, jid, "align", {"dx": -0.01, "exposure": 40})
    moved = t.align(jid)["modes"]["reshot"]
    assert rec["state"] == "done" and (moved["params"]["dx"], moved["params"]["exposure"]) == (-0.01, 40)
    assert stills(d, "reshot")["after_aligned.jpg"] != STRICT["after_aligned.jpg"]
    rec, _ = run(client, jid, "render", {"name": "tuned", "frame": "before", "style": "fade", "seconds": 2.5})
    assert md5s_of(rec)["after_aligned.jpg"] == stills(d, "reshot")["after_aligned.jpg"]
    lines.append("  --dx 0.2 refused; dx -0.01 with exposure 40 moves the still, and the export carries both")


def on_mismatch_3(t: Drive, lines: list[str]) -> None:
    """Red if a refusal reads as a failure, or its work folder stays."""
    jid, d = t.job("mismatch_3")
    rec, _ = run(t.client, jid, "align", {})
    tile = t.tile(jid, "align")
    assert rec["state"] == "refused" and "Could not find enough" in rec["reason"], rec
    assert (tile["state"], t.align(jid)["modes"]["reshot"]["chip"]) == ("refused", "refused")
    assert not list((d / "align").glob("*")), "a refusal leaves no folder"
    lines.append(f"mismatch_3 {jid}: refused in {rec['wall_s']} s: {rec['reason']}")


def on_wall_2(t: Drive, server: Server, tmp_path: Path, lines: list[str]) -> Server:
    """The restart, then the surface mode. Returns the server that runs at the end."""
    client, s = t.client, t.s
    jid, d = t.job("wall_2")
    wait_quiet(s, d)
    rid = start(client, jid, "align", {})
    child = int(read_json(d / "stages" / rid / "stage.json")["pid"])
    server.stop()
    assert alive(child), "the alignment died with the server (it should run in its own session)"
    if busy := foreign_running(s, d):
        pytest.skip(f"{busy} started in another job during the restart: a serve start here would reconcile it")
    server = Server(s, tmp_path / "server2.log")
    server.start()
    try:
        attached = f"{rid}: pid {child} still runs after a restart; re-attached"
        assert attached in server.text(), f"no re-attach (did it end before the restart?): {server.text()}"
        rec, _ = poll(client, jid, rid)
        assert rec["state"] == "done" and "finished after a restart" in rec["note"], rec
        v = t.align(jid)
        assert v["modes"]["reshot"]["metrics"]["inliers"] == 86
        lines.append(f"wall_2 {jid}: strict re-attached after a restart, 86 inliers in {rec['wall_s']} s")
        # the strict fit passes and holds no point on the repainted wall (STUDIO.md section 14); red if the share is
        # counted in another photo's pixels
        code, err = t.refused(f"/api/jobs/{jid}/stages/align/run", {"knobs": {"mode": "surface"}})
        assert code == 409 and "draw the subject's outline" in err
        code, body, _ = client.post(f"/api/jobs/{jid}/annotations", outline(WALL, v["inliers"]["reshot"]["size_a"]))
        assert code == 200, body
        strict = t.align(jid)["inliers"]["reshot"]
        assert (strict["points"], strict["inside"]) == (86, 0)
        assert t.tile(jid, "align")["warnings"][0]["key"] == "align.no_inlier_on_subject"
        rec, _ = run(client, jid, "align", {"mode": "surface"})
        assert rec["state"] == "done", rec.get("reason")
        v = t.align(jid)
        held, m = v["inliers"]["surface"]["held_out"], v["modes"]["surface"]["metrics"]
        assert (m["surface"]["groove_inliers"][0], held["rmse_px"]) == (169, 1.41) and m["passed"] is True
        assert v["inliers"]["surface"]["share"] == 1.0 and v["modes"]["surface"]["outline_moved"] is False
        lines.append(
            f"  strict: 0 of 86 on the wall; surface in {rec['wall_s']} s: 169 on the relief, {held['within_3px']} of"
            f" {held['n']} held-out windows within 3 px, 1.41 px"
        )
    except BaseException:
        server.stop()
        raise
    return server


def test_the_align_flow_on_three_fixture_pairs(settings: Settings, tmp_path: Path) -> None:
    s = settings
    photos = [p for p, _ in originals(s)]
    mtimes = [p.stat().st_mtime_ns for p in photos]
    fixtures_before = sorted(p.name for p in s.fixtures.iterdir())
    t = Drive(s, Client(s.port))
    lines: list[str] = []
    wait_quiet(s, None)
    server = Server(s, tmp_path / "server.log")
    try:
        server.start()
        on_match_4(t, lines)
        on_mismatch_3(t, lines)
        server = on_wall_2(t, server, tmp_path, lines)
        # the originals: never modified, nothing new under fixtures/
        assert [p.stat().st_mtime_ns for p in photos] == mtimes
        assert [sha256_file(p) for p in photos] == [sha for _, sha in originals(s)]
        assert sorted(p.name for p in s.fixtures.iterdir()) == fixtures_before
    finally:
        # no stage of these jobs outlives the test or stays `running` on disk (the A2 test's rule)
        for sj in (sj for d in t.dirs for sj in (d / "stages").glob("*/stage.json")):
            rr: Any = read_json(sj) or {}
            if rr.get("state") not in ("running", "cancelling"):
                continue
            with contextlib.suppress(OSError):
                t.client.post(f"/api/jobs/{sj.parents[2].name}/stages/{rr['id']}/cancel")
            if (read_json(sj) or {}).get("state") in ("running", "cancelling") and rr.get("pid"):
                with contextlib.suppress(OSError):
                    os.killpg(int(rr["pid"]), signal.SIGTERM)
        server.stop()
    print()
    for ln in lines:
        print(f"  {ln}")
