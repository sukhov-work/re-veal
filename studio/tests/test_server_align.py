"""The align flow over HTTP (phase C, 2026-12-26): a new job, the runs through the shared stage route, the five rows of
server/routes_align.ROUTES, the shared rows an align job uses (the file route, the export's render view, its frames
and thumbnail, the import request), and a walk that hits every row of the flow's list with this file's own spy. Every
assertion names the mutation that turns it red."""

from __future__ import annotations

import re
import struct
import time
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.server import routes, routes_align

from .conftest import Client

HITS: set[str] = set()
TERMINAL = ("done", "failed", "refused", "lost", "cancelled")
OUTLINE = {
    "still": "A",
    "kind": "polygon",
    "role": "subject",
    "pts": [[40, 4], [60, 4], [60, 40], [40, 40]],
    "image": {"w": 64, "h": 48},
}


@pytest.fixture(autouse=True)
def record_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every route the dispatcher matches is recorded, so the walk can assert the flow's list is covered."""
    real = routes.match

    def spy(method: str, path: str) -> tuple[routes.Route, re.Match[str]] | None:
        found = real(method, path)
        if found:
            HITS.add(found[0].name)
        return found

    monkeypatch.setattr(routes, "match", spy)


def poll(client: Client, jid: str, rid: str, timeout: float = 30) -> Json:
    deadline = time.time() + timeout
    while time.time() < deadline:
        code, rec, _ = client.get(f"/api/jobs/{jid}/stages/{rid}")
        assert code == 200, rec
        if rec["state"] in TERMINAL and (rec["state"] != "done" or rec.get("outputs")):
            return dict(rec)
        time.sleep(0.05)
    raise AssertionError(f"{rid} did not finish in {timeout} s")


def run(client: Client, jid: str, stage: str, knobs: Json | None = None) -> Json:
    code, body, _ = client.post(f"/api/jobs/{jid}/stages/{stage}/run", {"knobs": knobs or {}})
    assert code == 202, body
    return poll(client, jid, str(body["record"]))


def new_align(client: Client, **body: Any) -> str:
    code, made, _ = client.post("/api/jobs", {"flow": "align", **body})
    assert code == 201, made
    return str(made["id"])


def test_a_job_its_runs_and_its_view(client: Client, fixture_pair: str) -> None:
    """The page sends every knob of the inspector, an unset one as null or as an empty text. Mutation: `coerce` without
    its rule for an unset knob (a 400 on the first run), or the align view missing from the job view, turns this
    red."""
    import cv2
    import numpy as np

    code, reg, _ = client.get("/api/registry")
    assert "align" in reg["flows"] and "review" in reg["stage_order"] and "control.align_run" in reg["hints"]
    jid = new_align(client, fixture=fixture_pair)
    unset = {"mode": "reshot", "dx": None, "dy": "", "rot": None, "scale": None, "kh": "", "kv": None, "exposure": None}
    rec = run(client, jid, "align", unset)
    assert rec["state"] == "done" and rec["argv"][-3:] == ["--mode", "reshot", "--emit"]
    assert rec["knobs"]["exposure"] is None and rec["knobs"]["dy"] is None
    code, v, _ = client.get(f"/api/jobs/{jid}/align")
    assert code == 200 and v["modes"]["reshot"]["metrics"]["confidence"] == 94
    code, whole, _ = client.get(f"/api/jobs/{jid}")
    assert code == 200 and whole["align"] == v
    core = ["import", "import_fixture", "align", "review", "render"]
    assert [s["name"] for s in whole["stages"]] == [*core, "finish", "measure", "skeptic"]
    for s in v["sources"]:  # every picture the viewer is offered opens, at the size the view states
        code, data, h = client.get(s["path"])
        assert code == 200 and h["content-type"] in ("image/jpeg", "image/png"), s["key"]
        im = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_UNCHANGED)
        assert (s["w"], s["h"]) == im.shape[1::-1], s["key"]
        if "full" in s:
            assert client.get(s["full"]["path"])[0] == 200, s["key"]
    code, g, _ = client.get(v["modes"]["reshot"]["geometry"])
    assert code == 200 and len(g["points_a"]) == 481


def test_the_mask_route_serves_a_transparent_png_of_a_known_mode(client: Client, fixture_pair: str) -> None:
    """Mutation: the mode joined to the path unchecked, or the opaque change_mask.png served as it is, turns this
    red."""
    jid = new_align(client, fixture=fixture_pair)
    code, body, _ = client.get(f"/api/jobs/{jid}/align/mask/reshot.png")
    assert (code, body["error"]) == (404, "no alignment in the mode reshot yet")
    run(client, jid, "align")
    code, png, h = client.get(f"/api/jobs/{jid}/align/mask/reshot.png?m=abc")
    assert (code, h["content-type"], h["cache-control"]) == (200, "image/png", "private, max-age=3600")
    w, height, depth, colour = struct.unpack(">IIBB", png[16:26])
    assert (w, height, depth, colour) == (30, 22, 8, 6)  # colour type 6: RGB with alpha
    for mode in ("overlays", "loose"):
        assert client.get(f"/api/jobs/{jid}/align/mask/{mode}.png")[0] == 404
    assert client.get(f"/api/jobs/{jid}/align/mask/..%2Freshot.png")[0] == 404


def test_the_annotations_over_http(client: Client, fixture_pair: str) -> None:
    """Mutation: a bad list answered 200, or the surface run started without its outline, turns this red."""
    jid = new_align(client, fixture=fixture_pair)
    base = f"/api/jobs/{jid}/annotations"
    assert client.get(base)[:2] == (200, [])
    code, body, _ = client.post(f"/api/jobs/{jid}/stages/align/run", {"knobs": {"mode": "surface"}})
    assert code == 409 and "draw the subject's outline" in body["error"]
    code, body, _ = client.post(base, {"annotations": [OUTLINE, OUTLINE]})
    assert code == 400 and body["error"].startswith("one subject polygon at most")
    code, body, _ = client.post(base, {"annotations": [OUTLINE]})
    assert code == 200 and body["ok"] is True and body["annotations"][0]["id"] == "subject_1"
    assert client.get(base)[1] == body["annotations"]
    rec = run(client, jid, "align", {"mode": "surface"})
    assert rec["state"] == "done" and "40,4;60,4;60,40;40,40" in rec["command"]


def test_an_export_and_its_downloads(client: Client, fixture_pair: str) -> None:
    """Mutation: the render view falling back to the loop's (fps 25, no decode), or a file of the export the route
    does not serve, turns this red."""
    jid = new_align(client, fixture=fixture_pair)
    assert run(client, jid, "render", {"name": "e1", "seconds": 2.5})["state"] == "done"
    code, r, _ = client.get(f"/api/jobs/{jid}/render/full/e1")
    assert code == 200 and (r["fps"], r["frames"], r["canvas"]) == (30.0, 75, [108, 134])
    for f in r["files"]:
        code, data, _ = client.get(f["url"])
        assert code == 200 and len(data) == f["bytes"], f["name"]
    assert client.get(r["frame_url"] + "74")[0] == 200
    assert client.get(f"/api/jobs/{jid}/thumb/render/full/e1")[0] == 200
    code, body, _ = client.post(f"/api/jobs/{jid}/stages/render/run", {"knobs": {"name": "e1"}})
    assert code == 409 and "never overwritten" in body["error"]


def test_the_import_request_route(client: Client, settings: Settings, fixture_pair: str) -> None:
    """The shared requests row hands the kind `import` to its own writer. Mutation: `import` added to REQUEST_KINDS (a
    skeptic-shaped file with no row) turns this red."""
    a, b = (settings.root / f"fixtures/{fixture_pair}_{s}.jpg" for s in "SF")
    jid = new_align(client, a=str(a), b=str(b), seq="mine")
    path = f"/api/jobs/{jid}/requests/import"
    code, body, _ = client.post(path)
    assert code == 409 and "no pair of this job was copied" in body["error"]
    assert run(client, jid, "import_fixture", {"name": "tiny_9"})["state"] == "done"
    code, body, _ = client.post(path)
    q: Any = read_json(settings.root / body["file"])
    assert code == 201 and q["row"].startswith("| tiny_9 | tiny_9_S.jpg | tiny_9_F.jpg |")
    assert [r["name"] for r in client.get("/api/requests")[1]] == [body["name"]]  # listed until it is answered
    assert client.get(f"/api/jobs/{jid}/align")[1]["fixture"]["request"] == body["name"]


def test_the_routes_refuse_a_job_of_another_flow(client: Client, fixture_pair: str) -> None:
    """Mutation: the flow check dropped (a pair job then answers with an empty align view) turns this red."""
    code, body, _ = client.post("/api/jobs", {"flow": "pair", "fixture": fixture_pair})
    assert code == 201
    base = f"/api/jobs/{body['id']}"
    for path in ("/align", "/align/mask/reshot.png", "/annotations"):
        code, err, _ = client.get(base + path)
        assert code == 404 and "is a pair job; this route serves align jobs" in err["error"], path
    assert client.post(base + "/annotations", {"annotations": []})[0] == 404
    assert not (Path(client.get(base)[1]["job"]["root"]) / "annotations.json").exists()


def test_every_row_of_the_align_routes_is_hit(client: Client, fixture_pair: str) -> None:
    """One walk over the flow's list, so the coverage holds when this test runs alone. Mutation: a row added to
    routes_align.ROUTES without a test that reaches it turns this red."""
    jid = new_align(client, fixture=fixture_pair)
    run(client, jid, "align")
    for path in ("/align", "/align/mask/reshot.png", "/annotations"):
        assert client.get(f"/api/jobs/{jid}{path}")[0] == 200, path
    # the cut route answers for a completed export (tests/test_wall_flow.py); here it knows none
    assert client.get(f"/api/jobs/{jid}/align/cut/finish_a/full/fit/after.jpg")[0] == 404
    assert client.post(f"/api/jobs/{jid}/annotations", {"annotations": []})[0] == 200
    missing = sorted(r.name for r in routes_align.ROUTES if r.name not in HITS)
    assert not missing, f"align routes no test reaches: {missing}"
    assert len(routes_align.ROUTES) == 5
    names = [r.name for r in routes.ROUTES]
    assert all(names.index(r.name) < names.index("GET job_route_unknown") for r in routes_align.ROUTES)
