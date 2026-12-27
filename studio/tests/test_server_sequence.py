"""The sequence flow over HTTP (2026-12-27): a new sequence, its timeline, the changes a hand makes there, the joined
clip as the viewer reads it, and the flow's own route."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.store import find_job
from reveal_studio.registry.hints_sequence import say
from reveal_studio.server.routes_sequence import ROUTES

from .conftest import Client, wait_for
from .test_first_cut import related
from .test_sequence_flow import clip, photo


@pytest.fixture
def files(tmp_path: Path) -> list[str]:
    d = tmp_path / "His Files"
    made = [clip(d / "walk.mp4", 20, 25), photo(d / "door.jpg"), clip(d / "street.mov", 30, 30, base=60)]
    return [str(p) for p in made]


def new(client: Client, files: list[str]) -> str:
    code, body, _ = client.post("/api/jobs", {"flow": "sequence", "files": files, "seq": "trip"})
    assert code == 201, body
    return str(body["id"])


def cut(client: Client, jid: str, kind: str = "first_cut") -> Json:
    code, c, _ = client.post(f"/api/jobs/{jid}/chain", {"kind": kind})
    assert code == 202, c
    done: Json = wait_for(lambda: (c := client.get(f"/api/jobs/{jid}")[1]["chain"])["state"] != "running" and c, 60)
    assert done["state"] == "done", done
    return done


def model(client: Client, jid: str, clip: tuple[str, str] | None = None) -> Json:
    code, m, _ = client.get(f"/api/jobs/{jid}/timeline" + (f"?kind={clip[0]}&name={clip[1]}" if clip else ""))
    assert code == 200, m
    return dict(m)


def bars(m: Json) -> list[Json]:
    (track,) = [t for t in m["tracks"] if t["id"] == "clips"]
    return list(track["items"])


def post(client: Client, jid: str, change: Json, to: Any) -> Json:
    code, w, _ = client.post(f"/api/jobs/{jid}/work/changes", {"changes": [{**change, "to": to}]})
    assert code == 200, w
    return dict(w)


def test_a_sequence_from_the_files_to_a_clip_he_can_look_at(
    client: Client, settings: Settings, files: list[str]
) -> None:
    """Acceptance: three items and two joints on the timeline, each joint naming the job that makes it; the clip on the
    frames of join.json; the jobs of the joints named as such in the list. Mutations: `select.job` left out, a photo
    of the kind the page draws as a cap without settings, or the joints' jobs in the rail."""
    related(settings)
    jid = new(client, files)
    m = model(client, jid)
    assert [(b["kind"], b["est"]) for b in bars(m)][:2] == [("clip", True), ("transition", True)] and m["estimated"]
    cut(client, jid)
    v = client.get(f"/api/jobs/{jid}")[1]
    assert [c["name"] for c in v["candidates"]] == ["trip"] and v["sequence"]["behind"] == []
    m = model(client, jid, ("draft", "trip"))
    assert [(b["id"], b["kind"], b["b"] - b["a"]) for b in bars(m)] == [
        ("i1", "clip", 20),
        ("i1-i2", "transition", 48),
        ("i2", "hold", 50),
        ("i2-i3", "transition", 48),
        ("i3", "clip", 25),
    ]
    assert (m["fps"], m["frames"], m["estimated"], m["ops"]) == (25.0, 191, False, ["remove", "move"])
    assert not m["source"]["stale"] and not m["source"]["base_differs"] and m["source"]["plan"] == "job:trip"
    joint = bars(m)[1]
    made = client.get(f"/api/jobs/{joint['select']['job']}")[1]["job"]
    assert made["flow"] == "pair" and made["joint_of"]["job"] == jid and joint["select"]["pointer"] is None
    rows = client.get("/api/jobs")[1]  # the page leaves the named ones out of its lists (web/js/rail.js jobGroups)
    assert [r["id"] for r in rows if "joint_of" not in r] == [jid]
    assert [r["joint_of"] for r in rows if "joint_of" in r] == [jid, jid]
    assert client.get(bars(m)[0]["thumb"])[0] == 200
    r = client.get(f"/api/jobs/{jid}/render/draft/trip")[1]
    assert (r["frames_available"], r["fps"], r["join"]["counted"], r["join"]["sound"]) == (191, 25, 191, "dropped")
    tags = r["frames_tags"]
    assert [tags[i]["tag"] for i in (0, 20, 68, 118, 166)] == ["clip", "transition", "photo", "transition", "clip"]
    assert [tags[i]["step"] for i in (0, 20, 68, 118, 166)] == [0, 1, 2, 3, 4] and len(r["steps"]) == 190
    assert client.get(r["mp4_url"])[0] == 200


def test_a_hand_on_the_timeline_waits_in_the_job_and_shows_in_the_next_draft(
    client: Client, settings: Settings, files: list[str]
) -> None:
    """Acceptance: a trim and a longer hold survive a reload (they are read back here), make no job, and are in the next
    join.json. Mutations: a handle in the joined clip's frames where the clip counts its own, or the draft drawn as if
    it held the change."""
    related(settings)
    jid = new(client, files)
    cut(client, jid)
    first, _, hold, _, last = bars(model(client, jid, ("draft", "trip")))
    end, start = last["edit"]["end"], last["edit"]["start"]
    assert (end["value"], end["min"], end["max"], round(end["frames_per_unit"], 4)) == (30, 1, 30, 0.8333)
    assert (start["value"], start["max"], start["change"]["path"]) == (0, 29, "/items/2/in")
    assert (hold["edit"]["length"]["value"], hold["edit"]["length"]["unit"]) == (2.0, "seconds")
    post(client, jid, first["edit"]["end"]["change"], 10)
    post(client, jid, hold["edit"]["length"]["change"], 3.5)
    post(client, jid, start["change"], 6)
    w = client.get(f"/api/jobs/{jid}/work")[1]
    assert [p["id"] for p in w["pending"]] == ["plan:/items/0/out", "plan:/items/1/hold_s", "plan:/items/2/in"]
    code, p, _ = client.post(f"/api/jobs/{jid}/work/preview", {"keys": ["plan:/items/0/out"], "at": 0.5})
    assert (code, p) == (200, {"what": "wait", "why": "length"})
    m = model(client, jid, ("draft", "trip"))
    assert m["source"]["stale"] and [b["b"] - b["a"] for b in bars(m)] == [10, 48, 88, 48, 20]
    assert [b.get("state") for b in bars(m)] == [None, "moved", None, "moved", None]
    assert bars(m)[1]["why"] == say("joint.moved")
    cut(client, jid)
    d = find_job(settings, jid)
    doc = read_json(d / "drafts/trip/trip_v2/join.json")
    assert [(p["id"], p["frames"]) for p in doc["parts"]] == [
        ("i1", 10),
        ("i1-i2", 48),
        ("i2", 88),
        ("i2-i3", 48),
        ("i3", 20),
    ]
    assert (doc["parts"][0]["out"], doc["parts"][4]["in"]) == (10, 6)
    m = model(client, jid, ("draft", "trip_v2"))
    assert not m["source"]["stale"] and m["frames"] == doc["frames"] == 214
    old = model(client, jid, ("draft", "trip"))
    assert old["source"]["base_differs"] and old["frames"] == 191 and bars(old)[0]["edit"]["end"] is None
    assert client.post(old["source"]["go_on"]["post"], old["source"]["go_on"]["body"])[0] == 200
    assert not model(client, jid, ("draft", "trip"))["source"]["base_differs"]


def test_a_transition_changed_in_its_own_job_makes_the_clip_out_of_date(
    client: Client, settings: Settings, files: list[str]
) -> None:
    """Nothing of the sequence says so, since the change is in another job. Mutation: the joints left out of the
    comparison (the old clip then reads as the newest state)."""
    related(settings)
    jid = new(client, files)
    cut(client, jid)
    child = bars(model(client, jid))[1]["select"]["job"]
    code, r, _ = client.post(f"/api/jobs/{child}/work/render", {"draft": 480, "name": "slow"})
    assert code == 202, r
    wait_for(lambda: client.get(f"/api/jobs/{child}/stages/{r['record']}")[1]["state"] == "done")
    v = client.get(f"/api/jobs/{jid}")[1]["sequence"]
    assert v["behind"] == ["i1-i2"] and v["joints"][0]["clip"]["name"] == "slow"
    assert model(client, jid, ("draft", "trip"))["source"]["stale"]
    cut(client, jid)
    assert client.get(f"/api/jobs/{jid}")[1]["sequence"]["behind"] == []


def test_the_list_is_changed_over_http(client: Client, settings: Settings, files: list[str], tmp_path: Path) -> None:
    related(settings)
    jid = new(client, files)
    cut(client, jid)
    code, got, _ = client.post(f"/api/jobs/{jid}/sequence/add", {"files": [str(photo(tmp_path / "cat.png", 40))]})
    assert code == 200 and got["item"] == "i4" and got["reading"] and len(got["work"]["pending"]) == 1
    code, got, _ = client.post(f"/api/jobs/{jid}/timeline/op", {"op": "move", "item": "i4", "args": {"dir": "left"}})
    assert code == 200 and [b["id"] for b in bars(model(client, jid))][::2] == ["i1", "i2", "i4", "i3"]
    assert bars(model(client, jid))[4]["edit"]["moves"] == ["left", "right"]
    for path, body, says in (
        ("sequence/add", {"files": []}, "choose a photo or a clip to add"),
        ("sequence/add", {"files": ["/nowhere.jpg"]}, "is not a file"),
        ("timeline/op", {"op": "split", "item": "i1"}, "the op is one of remove, move"),
        ("timeline/op", {"op": "move", "item": "i1", "args": ["left"]}, "args is an object"),
        ("chain", {"kind": "improve"}, "The director works on one transition at a time"),
        ("requests/skeptic", {"brief": "the cut", "candidates": ["trip"]}, "The director works on one transition"),
        ("requests/plan", {}, "The director works on one transition"),
    ):
        code, err, _ = client.post(f"/api/jobs/{jid}/{path}", body)
        assert code == 400 and says in err["error"], err
    child = client.get(f"/api/jobs/{jid}")[1]["sequence"]["joints"][0]["job"]
    code, err, _ = client.post(f"/api/jobs/{child}/sequence/add", {"files": files})
    assert code == 400 and "a pair job has no sequence to add to" in err["error"]


def test_a_new_sequence_says_which_field_is_wrong(client: Client) -> None:
    for body, field in (({"files": []}, "files"), ({"files": ["x.txt"]}, "files")):
        code, err, _ = client.post("/api/jobs", {"flow": "sequence", **body})
        assert code == 400 and err["field"] == field


def test_every_route_of_the_flow_is_hit() -> None:
    """The one row is walked by the tests above. Mutation: a second route added without a test here."""
    assert [(r.method, r.name.split()[1]) for r in ROUTES] == [("POST", "post_add")]
