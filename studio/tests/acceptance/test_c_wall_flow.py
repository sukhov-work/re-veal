"""The wall stages' acceptance (phase C, the design note's Part 5, 2026-12-26) on the fixture pairs wall_1 and wall_2,
through a `reveal-studio serve` subprocess on a free port with a tmp lock against the real tree, the real reveal.py and
the real wall_pairs.py. It makes two new align jobs under benchmarks/runs/<today>/studio/ (gitignored, about 240 MB)
and writes into no other job.

- the surface alignment with the outlines of wall_pairs.py's constants: 423 and 169 groove inliers, held-out RMSE 1.18
  and 1.41 px, the recorded H.npy, and a tile that reads `done`, never "below the bar";
- a completed export before it: 409 with a sentence that names the alignment;
- the completed export with the field at 200: the three clips and the coverage mask at the md5s of wall_method.md
  ("Acceptance anchors"), after.png and before_aligned.png at the pixel md5s of c_tool_research.md part 7 (the files
  hold a colour profile with a time in it, so their own md5 changes); each clip decoded: 150 frames, its first and last
  frame against the stills, a seam that runs from left to right, no black frame;
- the same name again: 409; without the field: another clip and no chip;
- the joint measure: on wall_1 the control shift of (2.0, -1.5) px read within 0.2 px. What the control reads is its
  median less the measure's own, the definition behind wall_method.md's (1.95, -1.52). wall_2, whose joints slope, is
  measured with a strip of 32 and its reading is printed, not bounded;
- the chip "field ungraded" through the measure, until an answer names the export; the skeptic's request over the two
  exports of wall_1 (the answer is this test's own, written into its own job and emptied again).
The originals and the listing of fixtures/ are compared at the end.

It skips when the repo root, the main venv's python or a photo at its recorded sha256 is absent. Run it alone (about
three minutes): `studio/.venv/bin/pytest tests/acceptance/test_c_wall_flow.py -m acceptance -s -q`.
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import signal
from pathlib import Path
from typing import Any

import cv2
import numpy as np
import pytest

from reveal_studio.config import ConfigError, Settings, resolve_settings
from reveal_studio.fs import Json, md5_file, read_json, sha256_file, write_json

from ..conftest import Client, free_port
from .test_a1_loop_flow import Server, md5s_of, run, wait_quiet
from .test_c_align_flow import WALL as WALL_2
from .test_c_align_flow import outline

pytestmark = pytest.mark.acceptance

PAIRS: dict[str, Json] = {
    "wall_1": {
        "sha256": (
            "5c17b5a5f84b366c6665f3dd5c5623efc1d2d1605cdbf1f942054bf7de20058e",
            "727e18f0588bb395904aff75d02a892ce7660ad20915bd66c35dbb3322dce848",
        ),
        "outline": [[0, 1010], [4032, 1010], [4032, 2840], [0, 2840]],
        "grooves": 423,
        "rmse": 1.18,
        "H": "70a3dc5d3da0e7f7769f9a97bf471a4a",
        "win45": "0,0,3024,3780",
        "field_max": 2.04,
        "files": {
            "before_coverage.png": "04bb2549d7ddcf753a9488c8ff264d66",
            "reveal_native.mp4": "c7c1e0a9ca1051a4bc9d6e2344fa80b5",
            "reveal_real_pixels.mp4": "84bedfda1d733e616666a44fc9d75c8c",
            "reveal_4x5.mp4": "500352734fb3adae3321e8e0c1188e2c",
        },
        "pixels": {
            "after.png": "15ec05fc47d459c1f4e57ac6763a17c6",
            "before_aligned.png": "89b561e0955d0d8042a3a940d3ac2f81",
        },
    },
    "wall_2": {
        "sha256": (
            "1686c1d6c58440d9609af85907decd7bbc81d8e0950301485cb22d4f06ed5afa",
            "ad635c1b12f8badf71213e7088532613c584ab03c28cd8ffeb46ba28b286ae1b",
        ),
        "outline": WALL_2,
        "grooves": 169,
        "rmse": 1.41,
        "H": "e71db0a1ae5dd1feb9cb7c893486812a",
        "win45": "",
        "field_max": 2.14,
        "files": {
            "before_coverage.png": "e5d6ad74883d13a5e7455a431476a4f5",
            "reveal_native.mp4": "86b0761ee32fe747d8c744356760efe8",
            "reveal_real_pixels.mp4": "c19a020c918915b1cff17a99a3caba55",
            "reveal_4x5.mp4": "424e13bd863d6c6bcebf32b954c30c1f",
        },
        "pixels": {
            "after.png": "a8b70bf6f5c51c836cf9e03ad0ad6430",
            "before_aligned.png": "5cb2ae0c4162a450f91bcd1592da3aad",
        },
    },
}
"""The outlines and wall_1's 4:5 window are wall_pairs.py's constants (PAIRS)."""
SHIFT = (2.0, -1.5)


def originals(s: Settings) -> list[tuple[Path, str]]:
    return [
        (s.fixtures / f"{name}_{side}.jpg", sha)
        for name, p in PAIRS.items()
        for side, sha in zip("SF", p["sha256"], strict=True)
    ]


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


def pixel_md5(p: Path) -> str:
    """The md5 of the picture's RGB bytes, as the record was made (with PIL)."""
    return hashlib.md5(cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).tobytes(), usedforsecurity=False).hexdigest()


def check_clip(folder: Path, view: Json) -> str:
    """A clip decoded: 150 frames, Before first and After last (each nearer to its own still than to the other by a
    factor of three), the seam moving right with After behind it, no black frame. Red if a clip is cut short, runs
    backwards or shows another rectangle than its view names."""
    x, y, w, h = view["rect"]
    cap = cv2.VideoCapture(str(folder / view["clip"]["name"]))
    frames = []
    darkest = 255.0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        darkest = min(darkest, float(f.mean()))
        frames.append(cv2.resize(f, (240, 300), interpolation=cv2.INTER_AREA).astype(np.float32))
    cap.release()
    still = {
        n: cv2.resize(cv2.imread(str(folder / n))[y : y + h, x : x + w], (240, 300), interpolation=cv2.INTER_AREA)
        for n in ("before_aligned.png", "after.png")
    }
    before, after = (still[n].astype(np.float32) for n in ("before_aligned.png", "after.png"))

    def off(a: Any, b: Any) -> float:
        return float(np.abs(a - b).mean())

    assert len(frames) == view["clip"]["frames"] == 150 and darkest > 5
    assert off(frames[0], before) * 3 < off(frames[0], after)
    assert off(frames[-1], after) * 3 < off(frames[-1], before)
    mid = frames[75]
    assert off(mid[:, :60], after[:, :60]) * 3 < off(mid[:, :60], before[:, :60])
    assert off(mid[:, 180:], before[:, 180:]) * 3 < off(mid[:, 180:], after[:, 180:])
    ends = f"{off(frames[0], before):.1f} and {off(frames[-1], after):.1f}"
    return f"{view['clip']['name']} ends {ends} levels off the stills, darkest frame {darkest:.0f}"


class Wall:
    """One align job on a wall pair."""

    def __init__(self, s: Settings, client: Client, name: str) -> None:
        self.s, self.client, self.name, self.p = s, client, name, PAIRS[name]
        code, body, _ = client.post("/api/jobs", {"flow": "align", "fixture": name})
        assert code == 201, body
        self.jid, self.d = str(body["id"]), s.root / body["job"]["root"]

    def view(self) -> Json:
        code, v, _ = self.client.get(f"/api/jobs/{self.jid}/align")
        assert code == 200, v
        return dict(v)

    def tile(self, name: str) -> Json:
        return dict(next(t for t in self.client.get(f"/api/jobs/{self.jid}")[1]["stages"] if t["name"] == name))

    def refused(self, stage: str, knobs: Json) -> tuple[int, str]:
        code, body, _ = self.client.post(f"/api/jobs/{self.jid}/stages/{stage}/run", {"knobs": knobs})
        return code, body.get("error", "")

    def export(self, name: str) -> Json:
        return dict(next(e for e in self.view()["completed"] if e["name"] == name))


def surface(t: Wall, lines: list[str]) -> None:
    """Red if the outline reaches the tool in another photo's pixels, or a good fit reads below the bar."""
    code, err = t.refused("finish", {"field": 200})
    assert code == 409 and "run the stage `align` in the mode surface first" in err, err
    lines.append(f"{t.name} {t.jid}: a completed export first: 409, {err}")
    body = outline(t.p["outline"], [4032, 3024])
    assert t.client.post(f"/api/jobs/{t.jid}/annotations", body)[0] == 200
    rec, _ = run(t.client, t.jid, "align", {"mode": "surface"})
    assert rec["state"] == "done", rec.get("reason")
    v = t.view()
    m, held = v["modes"]["surface"]["metrics"], v["inliers"]["surface"]["held_out"]
    assert (m["surface"]["groove_inliers"][0], held["rmse_px"]) == (t.p["grooves"], t.p["rmse"])
    assert md5_file(t.d / "align/surface/H.npy") == t.p["H"]
    tile = t.tile("align")
    assert (tile["state"], v["modes"]["surface"]["chip"], m["passed"]) == ("done", "done", True)
    lines.append(
        f"  surface in {rec['wall_s']} s: {t.p['grooves']} groove inliers, {t.p['rmse']} px over {held['within_3px']}"
        f" of {held['n']} held-out windows; the tile reads {tile['state']}"
    )


def complete(t: Wall, lines: list[str]) -> None:
    """Red if the stage passes another fit, field or window than its knobs say, or the script's bytes move."""
    knobs = {"name": "f200", "field": 200, "win45": t.p["win45"]}
    rec, _ = run(t.client, t.jid, "finish", knobs)
    assert rec["state"] == "done", rec.get("reason")
    folder = t.d / t.name / "finish_f200"
    assert {n: md5s_of(rec)[n] for n in t.p["files"]} == t.p["files"]
    assert {n: pixel_md5(folder / n) for n in t.p["pixels"]} == t.p["pixels"]
    e = t.export("finish_f200")
    assert (e["field"], e["field_max_px"], e["ungraded"]) == (200.0, t.p["field_max"], True)
    clips = [check_clip(folder, v) for v in e["views"]]
    for v in e["views"]:
        for src in v["sources"]:
            assert t.client.get(src["path"])[0] == t.client.get(src["full"]["path"])[0] == 200, src["key"]
    code, err = t.refused("finish", {"name": "f200"})
    assert code == 409 and "exists: choose another name" in err
    shares = ", ".join(f"{v['label']} {v['rect'][2]}×{v['rect'][3]} real {v['real_share']}" for v in e["views"])
    lines.append(f"  completed export in {rec['wall_s']} s: 4 file md5s and 2 pixel md5s as recorded; {shares}")
    lines.append(f"    decoded: {'; '.join(clips)}")
    lines.append("    the same name again: 409")


def measure(t: Wall, strip: int, lines: list[str]) -> Json:
    """Red on wall_1 if the control's raw median is taken for what it reads, or the links to the stills are wrong."""
    folder = t.d / t.name / "finish_f200"
    before = {p.name: p.stat().st_mtime_ns for p in folder.iterdir() if p.is_file()}
    rec, _ = run(t.client, t.jid, "measure", {"name": "finish_f200", "strip": strip})
    assert rec["state"] == "done", rec.get("reason")
    assert [Path(o["path"]).name for o in rec["outputs"]] == ["verify.json"]
    assert [p.name for p in (t.s.root / rec["out_final"]).iterdir()] == ["verify.json"]
    assert {p.name: p.stat().st_mtime_ns for p in folder.iterdir() if p.is_file()} == before
    e = t.export("finish_f200")
    m = dict(e["measures"][-1])
    assert m["strip_px"] == strip and len(m["zones"]) == 9 and min(m["joints"]) > 0
    assert e["ungraded"] is True, "the stage's own measure grades no field"
    raw = read_json(t.s.root / rec["out_final"] / "verify.json")["control_shift_2_-1.5"]
    lines.append(
        f"  joint measure (strip {strip}) in {rec['wall_s']} s: {m['joints'][0]} and {m['joints'][1]} joints, off by"
        f" {m['dx']} and {m['dy']} px; the control reads {m['control']['dx']} and {m['control']['dy']} (its raw medians"
        f" {raw['dx_median']} and {raw['dy_median']})"
    )
    return m


def grade(t: Wall, lines: list[str]) -> None:
    """Red if the chip shows on an export without a field, or outlives the answer that names its export."""
    rec, _ = run(t.client, t.jid, "finish", {"name": "f0", "win45": t.p["win45"]})
    assert rec["state"] == "done" and md5s_of(rec)["reveal_4x5.mp4"] != t.p["files"]["reveal_4x5.mp4"]
    assert t.export("finish_f0")["chips"] == []
    code, made, _ = t.client.post(f"/api/jobs/{t.jid}/requests/skeptic", {"brief": "the left edge, with and without"})
    assert code == 201, made
    asked = read_json(t.s.root / made["file"])["candidates"]
    assert [(c["name"], c["field"]) for c in asked] == [("finish_f0", 0.0), ("finish_f200", 200.0)]
    assert t.tile("skeptic")["state"] == "waiting" and t.tile("finish")["warnings"][0]["text"] == "field ungraded"
    given = {"verdict": "READY", "judged_md5": asked[1]["md5_mp4"], "note": "the acceptance test's own answer"}
    write_json(t.d / "answers" / made["name"], {"at": "acceptance", "candidates": {"finish_f200": given}})
    assert t.tile("skeptic")["state"] == "answered" and "warnings" not in t.tile("finish")
    assert t.export("finish_f200")["verdict"]["verdict"] == "READY"
    # no skeptic looked at this export: the answer is emptied, so the job on disk claims no grade and the chip is back
    write_json(t.d / "answers" / made["name"], {"at": "acceptance", "candidates": {}})
    assert t.export("finish_f200")["ungraded"] is True and t.export("finish_f200")["verdict"] is None
    lines.append(
        f"  without the field in {rec['wall_s']} s: no chip; the request names both exports, and its answer ends the"
        " chip of the other one"
    )


def test_the_wall_stages_on_the_two_wall_pairs(settings: Settings, tmp_path: Path) -> None:
    s = settings
    photos = [p for p, _ in originals(s)]
    mtimes = [p.stat().st_mtime_ns for p in photos]
    fixtures_before = sorted(p.name for p in s.fixtures.iterdir())
    client = Client(s.port)
    lines: list[str] = []
    jobs: list[Wall] = []
    wait_quiet(s, None)
    server = Server(s, tmp_path / "server.log")
    try:
        server.start()
        for name, strip in (("wall_1", 96), ("wall_2", 32)):
            t = Wall(s, client, name)
            jobs.append(t)
            surface(t, lines)
            complete(t, lines)
            m = measure(t, strip, lines)
            if name == "wall_1":
                read = m["control"]
                assert abs(read["dx"] - SHIFT[0]) <= 0.2 and abs(read["dy"] - SHIFT[1]) <= 0.2, read
                grade(t, lines)
        # the originals: never modified, nothing new under fixtures/
        assert [p.stat().st_mtime_ns for p in photos] == mtimes
        assert [sha256_file(p) for p in photos] == [sha for _, sha in originals(s)]
        assert sorted(p.name for p in s.fixtures.iterdir()) == fixtures_before
    finally:
        # no stage of these jobs outlives the test or stays `running` on disk (the A2 test's rule)
        records = [sj for job in jobs for sj in (job.d / "stages").glob("*/stage.json")]
        for sj in records:
            rr: Any = read_json(sj) or {}
            if rr.get("state") not in ("running", "cancelling"):
                continue
            with contextlib.suppress(OSError):
                client.post(f"/api/jobs/{sj.parents[2].name}/stages/{rr['id']}/cancel")
            if (read_json(sj) or {}).get("state") in ("running", "cancelling") and rr.get("pid"):
                with contextlib.suppress(OSError):
                    os.killpg(int(rr["pid"]), signal.SIGTERM)
        server.stop()
        print()
        for ln in lines:
            print(f"  {ln}")
