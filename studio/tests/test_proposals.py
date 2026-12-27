"""The director's proposals (2026-12-27): the settings a request lists, the answer a run of the real second_look.py
over the fake `claude` gives, each proposal's state, one press that applies and renders it, the rounds, and a first plan
while there is no clip. No test starts the real program. Every assertion names the mutation that turns it red."""

from __future__ import annotations

import json
import re
import threading
from collections.abc import Iterator
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.errors import StudioError
from reveal_studio.fs import Json, read_json, write_json
from reveal_studio.jobs import work as wk
from reveal_studio.jobs.candidates import candidates
from reveal_studio.jobs.grades import write_request
from reveal_studio.jobs.marks import save_mark
from reveal_studio.jobs.proposals import FILE, apply_proposal, dismiss_proposal, proposal_named, proposals_of
from reveal_studio.jobs.records import records
from reveal_studio.jobs.store import create_job, create_pair_job, find_job
from reveal_studio.jobs.targets import _reads
from reveal_studio.registry.called import CHOICES, LONGEST, NAMED, unnamed
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import ALL_FLOWS, stage_def
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.schema import PLAN_SCHEMA
from reveal_studio.runner import chain
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.improve import ask, show_proposal, stages_of
from reveal_studio.runner.process import Runner
from reveal_studio.server import routes, routes_proposals
from reveal_studio.server.app import App, StudioServer
from reveal_studio.views.proposals import change_words, proposals_view, value_words

from .conftest import FLAGS, PAIR, REPO, Client, free_port, run, wait_for, wait_record

Job = tuple[Path, Json]
HITS: set[str] = set()


@pytest.fixture(autouse=True)
def record_routes(monkeypatch: pytest.MonkeyPatch) -> None:
    real = routes.match

    def spy(method: str, path: str) -> tuple[routes.Route, re.Match[str]] | None:
        found = real(method, path)
        if found:
            HITS.add(found[0].name)
        return found

    monkeypatch.setattr(routes, "match", spy)


@pytest.fixture
def looker(with_claude: Settings) -> Runner:
    return Runner(with_claude, FLAGS)


def draft(runner: Runner, at: Job, **knobs: Any) -> Json:
    d, j = at
    rec = runner.start_stage(d, j, stage_def(j["flow"], "render"), {"draft": 480, **knobs})
    done = wait_record(d, rec["id"])
    assert done["state"] == "done", done
    return done


@pytest.fixture
def pair(looker: Runner, fixture_pair: str) -> Job:
    """A pair job with one draft, r1, of 0.4 s."""
    j = create_pair_job(looker.settings, fixture=fixture_pair)
    at = looker.settings.root / j["root"], j
    draft(looker, at, name="r1", seconds=0.4)
    return at


@pytest.fixture
def loop(looker: Runner, stills: Path) -> Job:
    """A lined-up loop job without a plan or a clip."""
    j = create_job(looker.settings, "loop", folder=str(stills), seq="tiny")
    at = looker.settings.root / j["root"], j
    assert run(looker, *at, "registration", {})["state"] == "done"
    return at


@pytest.fixture
def director(looker: Runner, fixture_pair: str) -> Job:
    j = create_job(looker.settings, "director", pair=fixture_pair)
    return find_job(looker.settings, j["id"]), j


def look(runner: Runner, at: Job, kind: str = "skeptic", **body: Any) -> Json:
    """A request and its run, as the page's press does it."""
    d, j = at
    request = ask(runner, d, j, kind, body)["name"].removesuffix(".json")
    rec = runner.start_stage(d, j, stage_def(j["flow"], "look"), {"request": request})
    return wait_record(d, rec["id"])


def rows(runner: Runner, at: Job) -> list[Json]:
    return proposals_of(runner.settings, *at, coerce)


def of_director(runner: Runner, at: Job) -> list[Json]:
    return [p for p in rows(runner, at) if p["source"] == "director"]


def by_hand(
    at: Job, *proposals: Json, clip: str = "r1", request: str = "skeptic_20261227-200000", **asked: Any
) -> None:
    """An answer as the script writes one, for a state no fake mode makes."""
    d, _ = at
    c = {"name": clip, "kind": "draft", "md5_mp4": "x"}
    write_json(d / "requests" / f"{request}.json", {"kind": "skeptic", "candidates": [c], **asked})
    listed = [
        {"id": f"p{i}", "why": "w", "clip": clip, "render": {"draft": 480}, **p} for i, p in enumerate(proposals, 1)
    ]
    said = {clip: {"verdict": "NOT READY", "judged_md5": "x", "note": "it jumps"}}
    write_json(d / "answers" / f"{request}.json", {"at": "2026-12-27", "candidates": said, "proposals": listed})


def seconds(old: Any, new: Any) -> Json:
    return {"target": "knob", "stage": "render", "key": "seconds", "from": old, "to": new}


def ended(d: Path) -> Json:
    c: Json = wait_for(lambda: (c := chain.read_chain(d)) and c["state"] != "running" and c, 60)
    return c


# ---------------------------------------------------------------- what the request lists


def test_every_setting_a_request_lists_is_one_the_check_knows(
    looker: Runner, pair: Job, loop: Job, director: Job, fixture_pair: str
) -> None:
    """Each row's own value, sent back as a change, passes the check, so the director names no dead key by copying one.
    Mutation: a knob of a stage outside STAGES, the last run's name among the knobs, a plan path without its step."""
    s = looker.settings
    align = create_pair_job(s, fixture=fixture_pair, flow="align")
    draft(looker, loop, plan="frozen:tiny_a1")
    draft(looker, director, plan=f"frozen:{PAIR}_r1")
    for at in (pair, loop, director, (find_job(s, align["id"]), align)):
        d, j = at
        kind = "plan" if j["flow"] == "align" else "skeptic"
        names = [f"draft:{c['name']}" for c in candidates(s, d, j)]
        q = read_json(d / "requests" / ask(looker, d, j, kind, {"candidates": names})["name"])
        changes = []
        for t in q["targets"]:
            assert t["called"] and t["called"] != t.get("key"), t
            if t["target"] in ("knob", "set"):
                changes.append({k: t[k] for k in ("target", "stage", "key")} | {"from": t["now"], "to": t["now"]})
            elif t["target"] == "plan" and "at" in t:
                changes += [{"target": "plan", "path": p, "from": v, "to": v} for p, v in t["at"].items()]
        assert len(changes) >= 9, j["flow"]
        assert wk.refusals(s, d, j, {"changes": changes, "by": "director"}, coerce) == [], j["flow"]
        assert q["targets"][-1]["target"] == "technique" and q["targets"][-1]["to"]
        assert q["caps"] == {"usd": 1.0} and q["knowledge"]["never"] and q["photos"]
        assert not {"name", "draft"} & {t.get("key") for t in q["targets"]}


def test_a_directors_rows_follow_the_container_of_its_plan() -> None:
    """The sky's keys are read under a disc and the pane's under four corners, so a key of the other one reaches no
    frame. Mutation: the container left out of `_reads`."""
    listed = {
        kind: {r["set_key"] for r in SET_KEYS if not r["readonly"] and _reads(r, {"container": {"kind": kind}})}
        for kind in ("disc", "quad")
    }
    assert {"sky.key_band", "end_scale"} <= listed["disc"] - listed["quad"]
    assert {"cont_feather", "reflect"} <= listed["quad"] - listed["disc"] and "motion" in listed["disc"] & listed[
        "quad"
    ]


def test_a_request_stays_readable(looker: Runner, pair: Job, loop: Job, director: Job) -> None:
    """One row a line and a bound on the size, since every byte is paid for. Mutation: the whole grammar in a look at a
    loop, or json.dumps with an indent for every key."""
    draft(looker, loop, plan="frozen:tiny_a1")
    size = {}
    for at, kind in ((pair, "skeptic"), (loop, "skeptic"), (loop, "plan"), (director, "plan")):
        d, j = at
        names = [f"draft:{c['name']}" for c in candidates(looker.settings, d, j)] if kind == "skeptic" else []
        p = d / "requests" / ask(looker, d, j, kind, {"candidates": names})["name"]
        size[j["flow"], kind] = p.stat().st_size
        assert json.loads(p.read_text())["targets"]
        lines = p.read_text().splitlines()
        assert sum(x.startswith('  {"target": ') for x in lines) == len(json.loads(p.read_text())["targets"])
    assert size["pair", "skeptic"] < 30_000 and size["loop", "skeptic"] < 60_000, size
    assert size["loop", "plan"] < 90_000 and size["director", "plan"] < 60_000, size


def test_the_request_says_where_the_clip_and_the_settings_part(looker: Runner, pair: Job) -> None:
    """Mutation: `now` read from the clip's record (a proposal is then born stale), or the waiting change left out."""
    d, j = pair
    wk.add_changes(looker.settings, d, j, {"changes": [seconds(0.4, 0.9)], "by": "owner"}, coerce)
    q = read_json(d / "requests" / ask(looker, d, j, "skeptic", {"candidates": ["draft:r1"]})["name"])
    assert next(t for t in q["targets"] if t.get("key") == "seconds")["now"] == 0.9
    assert q["differs"] == {"r1": ["seconds: 0.4 in the clip, 0.9 now"]}
    assert q["waiting"] == [{"target": "knob", "stage": "render", "key": "seconds", "to": 0.9}]


def test_a_value_with_a_scripts_name_is_said_in_words() -> None:
    """The second drive of 2026-12-27, its A6: the end of a directed clip offered `luma_reveal`. Mutations: a row out of
    CHOICES, the page's list or its row of changes back on the bare value, or a card's."""
    lists = [r["choices"] for r in SET_KEYS if r["choices"]] + [e["choices"] for e in PLAN_SCHEMA if e["choices"]]
    lists += [k["choices"] for f in ALL_FLOWS.values() for s in f["stages"] for k in s["knobs"] if k.get("choices")]
    bare = {str(v) for row in lists for v in row if "_" in str(v)}
    assert bare == set(CHOICES) and not [w for w in CHOICES.values() if "_" in w]
    assert value_words("b_luma_reveal") == "the bright parts of B first" and value_words("morph") == "morph"
    web = Path(__file__).resolve().parents[1] / "src" / "reveal_studio" / "web" / "js"
    assert "esc(saidChoice(o))+'</option>'" in (web / "director.js").read_text()
    assert "typeof x==='string'?saidChoice(x):" in (web / "changes.js").read_text()


def test_a_setting_is_called_by_words(settings: Settings) -> None:
    """No card shows a bare key. Mutation: a row taken out of NAMED whose hint starts with a value, or a name for a hint
    that is gone."""
    assert unnamed() == []
    assert all(len(v) <= LONGEST and "_" not in v for v in NAMED.values())
    assert [k for k in NAMED if not k.startswith("knob.") and k not in HINTS] == []


def test_a_box_shows_its_place_on_the_card() -> None:
    """The place is what he checks. Mutation: the lists of a part left out of its words."""
    local = [{"box": [0.24, 0.515, 0.42, 0.59], "ease": "snap", "feather": 0.01}]
    assert value_words(local) == "box 0.24, 0.515, 0.42, 0.59, ease snap, feather 0.01"
    assert value_words([{}, {}]) == "2 parts" and value_words([0.3, 0.86]) == "0.3, 0.86"


def test_a_preview_is_no_clip_to_judge(looker: Runner, pair: Job) -> None:
    """Builder BW's previews (`preview: true` in the record). Mutation: the filter out of write_request."""
    d, j = pair
    rec = records(d)[-1]
    write_json(d / "stages" / rec["id"] / "stage.json", rec | {"preview": True})
    with pytest.raises(StudioError, match="no draft of that name"):
        write_request(looker.settings, d, j, "skeptic", {"candidates": ["draft:r1"]})


# ---------------------------------------------------------------- an answer with proposals


def test_a_proposal_out_of_range_is_shown_as_refused(
    looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Acceptance: one open, one refused with its reason. Mutation: the server's check left out of `_state`, or a
    refused proposal dropped from the list."""
    monkeypatch.setenv("FAKE_CLAUDE", "propose")
    assert look(looker, pair, candidates=["draft:r1"])["state"] == "done"
    good, bad = of_director(looker, pair)
    assert (good["state"], good["title"], good["frames"]) == ("open", "Give the change more time", [1, 3])
    assert good["clip"]["name"] == "r1" and good["id"].endswith(".p1") and good["id"].startswith("skeptic_")
    assert (bad["state"], bad["reason"]) == ("refused", "seconds is 0.1 to 10, not 50")
    assert bad["refused"] == [{"index": 0, "reason": "seconds is 0.1 to 10, not 50"}]
    v = proposals_view(looker.settings, *pair, coerce, chain.CAPS)
    words = {"what": "the clip's length", "from": "0.4", "to": "0.6", "hint": "knob.render.seconds"}
    assert v["proposals"][0]["words"] == [words]
    assert v["proposals"][1]["reason"] == "the clip's length is 0.1 to 10, not 50"  # no bare key on a card
    assert (v["last"]["verdict"], v["last"]["cost"]["usd"]) == ("NOT READY", 0.2018)
    with pytest.raises(StudioError, match="the check refuses it") as e:
        apply_proposal(looker.settings, *pair, bad, coerce)
    assert e.value.code == 409 and wk.read_work(pair[0])["pending"] == []


def test_apply_and_render_ends_in_a_draft_that_holds_the_value(
    looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Acceptance. Mutation: `proposal` left out of the change (it reads open again), the draft rendered at full size,
    or a second press applied twice."""
    d, j = pair
    monkeypatch.setenv("FAKE_CLAUDE", "propose")
    look(looker, pair, candidates=["draft:r1"])
    p = of_director(looker, pair)[0]
    apply_proposal(looker.settings, d, j, p, coerce)
    assert proposal_named(looker.settings, d, j, p["id"], coerce)["state"] == "applied"
    assert [(c["key"], c["to"], c["by"]) for c in wk.read_work(d)["pending"]] == [("seconds", 0.6, "director")]
    rec = wait_record(d, show_proposal(looker, d, j, p)["record"])
    assert (rec["state"], rec["knobs"]["seconds"], rec["knobs"]["draft"]) == ("done", 0.6, 480)
    assert rec["changes"][0]["proposal"] == p["id"] and wk.read_work(d)["pending"] == []
    after = proposal_named(looker.settings, d, j, p["id"], coerce)
    assert (after["state"], after["record"]) == ("applied", rec["id"])
    with pytest.raises(StudioError, match="it is applied already"):
        apply_proposal(looker.settings, d, j, after, coerce)


def test_a_change_taken_back_opens_its_proposal_again(looker: Runner, pair: Job) -> None:
    """The state is read from what the job holds. Mutation: `applied` read from proposals.json alone."""
    d, j = pair
    by_hand(pair, {"title": "slower", "changes": [seconds(0.4, 0.8)]})
    (p,) = of_director(looker, pair)
    apply_proposal(looker.settings, d, j, p, coerce)
    wk.discard(looker.settings, d, j, {"all": True})
    assert of_director(looker, pair)[0]["state"] == "open"


def test_a_value_that_moved_makes_a_proposal_stale(looker: Runner, pair: Job) -> None:
    """Mutation: a 409 of the check read as a refusal, or `from` filled from the value of now."""
    d, j = pair
    listed = [{"target": "knob", "stage": "render", "key": "seconds", "now": 0.4}]
    late: Json = {k: v for k, v in seconds(0, 0.8).items() if k != "from"}
    by_hand(pair, {"title": "slower", "changes": [late]}, targets=listed)
    (p,) = of_director(looker, pair)
    assert (p["state"], p["changes"][0]["from"]) == ("open", 0.4)
    wk.add_changes(looker.settings, d, j, {"changes": [seconds(0.4, 0.5)], "by": "owner"}, coerce)
    (p,) = of_director(looker, pair)
    assert (p["state"], p["reason"]) == ("stale", "render.seconds is 0.5 now, not 0.4")
    wk.add_changes(looker.settings, d, j, {"changes": [seconds(0.5, 0.8)], "by": "owner"}, coerce)
    (p,) = of_director(looker, pair)
    assert (p["state"], p["reason"]) == ("stale", "this is set already")
    by_hand(pair, {"title": "slower", "changes": [seconds(0.4, 80)]})  # wrong and late: the lasting reason stands
    assert (of_director(looker, pair)[0]["state"], of_director(looker, pair)[0]["reason"][:14]) == (
        "refused",
        "seconds is 0.1",
    )


def test_what_claude_wrote_wrong_is_kept_and_named(looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """A verdict that was paid for is never lost with a bad proposal, and nothing goes missing without a line. Mutation:
    `problem` raised as a failure of the run, the sixth proposal kept, or the count of the rest left out."""
    d, _ = pair
    monkeypatch.setenv("FAKE_CLAUDE", "odd")
    rec = look(looker, pair, candidates=["draft:r1"])
    assert rec["state"] == "done"
    ps = of_director(looker, pair)
    assert [p["state"] for p in ps] == ["open", "refused", "refused", "open", "open"]
    assert ps[1]["reason"] == "it has no title" and ps[2]["reason"].startswith("a change has no target")
    assert ps[3]["frames"] is None  # frames that are no pair are left out, and the answer says so
    got = read_json(d / "answers" / f"{ps[0]['request']}.json")
    assert got["left_out"] == 2 and got["proposals"][3]["dropped"] == ["frames"]
    log = (d / "stages" / rec["id"] / "log.txt").read_text()
    assert "It wrote 7 proposals; the first 5 count." in log
    assert "The proposal p2 cannot be used: it has no title." in log
    monkeypatch.setenv("FAKE_CLAUDE", "text")
    assert look(looker, pair, candidates=["draft:r1"])["state"] == "done"
    assert of_director(looker, pair)[0]["reason"] == "it is no JSON object"


def test_a_run_stops_at_its_cap(looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """Mutation: the cap left out of the child's argv, a run at its cap read as an answer, or one that had written its
    answer thrown away."""
    d, j = pair
    monkeypatch.setenv("FAKE_CLAUDE", "budget")
    rec = look(looker, pair, candidates=["draft:r1"])
    assert (rec["state"], rec["reason"]) == (
        "failed",
        "FAILED: the run reached its cap of $1.00 before it gave an answer",
    )
    monkeypatch.setenv("FAKE_CLAUDE", "budget_late")
    request = ask(looker, d, j, "skeptic", {"candidates": ["draft:r1"], "caps": {"usd": 0.4}})["name"][:-5]
    assert read_json(d / "requests" / f"{request}.json")["caps"] == {"usd": 0.4}
    rec = looker.start_stage(d, j, stage_def("pair", "look"), {"request": request, "usd": 0.4})
    assert wait_record(d, rec["id"])["state"] == "done"
    argv = read_json(d / "answers" / request / "seen.json")["argv"]
    assert argv[argv.index("--max-budget-usd") + 1] == "0.4"
    assert read_json(d / "answers" / f"{request}.json")["cost"] == {"cap_usd": 0.4, "usd": 1.0312, "turns": 9}
    request = ask(looker, d, j, "skeptic", {"candidates": ["draft:r1"]})["name"][:-5]
    with pytest.raises(StudioError, match=r"0\.05 to 5 dollars"):
        looker.start_stage(d, j, stage_def("pair", "look"), {"request": request, "usd": 0})


def test_a_draft_and_a_full_render_of_one_name_keep_their_own_verdicts(
    looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the kind left out of `verdicts` (the draft's verdict then stands on the full render of its name)."""
    d, j = pair
    s = looker.settings
    rec = looker.start_stage(d, j, stage_def("pair", "render"), {"name": "r1", "seconds": 0.4})
    assert wait_record(d, rec["id"])["state"] == "done"
    monkeypatch.setenv("FAKE_CLAUDE", "none")
    assert look(looker, pair, candidates=["draft:r1"])["state"] == "done"
    held = {c["kind"]: c for c in candidates(s, d, j)}
    assert held["draft"]["verdict"]["verdict"] == "NOT READY"
    assert held["full"]["verdict"] is None and held["full"]["unjudged"]


# ---------------------------------------------------------------- the pictures and the brief


def test_the_child_sees_copies_and_no_file_of_his(looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """The photos are copied, reduced, into the one folder Claude may read beside the clips. Mutation: a photo's own
    path in the brief or in a rule of the child."""
    d, j = pair
    look(looker, pair, candidates=["draft:r1"])
    (work,) = [p for p in (d / "answers").iterdir() if p.is_dir()]
    assert sorted(p.name for p in (work / "photos").iterdir()) == ["photo_A.jpg", "photo_B.jpg"]
    seen = read_json(work / "seen.json")
    assert "photos/photo_A.jpg, photo A, 64x48, its own size" in seen["brief"]
    for i in j["inputs"]:
        assert str(i["path"]) not in " ".join(seen["argv"]) + seen["brief"]


def test_the_brief_holds_what_he_ruled_out_and_the_flows_own_examples(looker: Runner, pair: Job, director: Job) -> None:
    """Mutation: the never table left out, another flow's block kept, or the grammar missing from a director's plan."""
    look(looker, pair, candidates=["draft:r1"])
    look(looker, director, kind="plan")
    said = {}
    for d, j in (pair, director):
        (work,) = [p for p in (d / "answers").iterdir() if p.is_dir()]
        said[j["flow"]] = read_json(work / "seen.json")["brief"]
    asked = read_json(next((pair[0] / "requests").glob("*.json")))
    assert asked["knowledge"]["never"][0]["what"] in said["pair"]
    assert '"recipe": "through_the_window"' in said["pair"] and "/timeline/1/n" not in said["pair"]
    assert "Additions of round 13" in said["director"] and "Additions of round" not in said["pair"]
    assert "pane_becomes_view.window" in said["director"] and "[flow" not in said["pair"] + said["director"]
    assert "[end]" not in said["pair"] + said["director"] and "$" not in said["pair"] + said["director"]


# ---------------------------------------------------------------- a first plan


def test_a_plan_run_gives_a_loop_its_first_plan(looker: Runner, loop: Job) -> None:
    """Acceptance: one proposal, a plan the strict check accepts, a draft of it. Mutation: the plan without the job's
    sequence, the `from` of a whole plan asked of Claude, or a second proposal kept."""
    d, j = loop
    rec = look(looker, loop, kind="plan", brief="slow and calm")
    assert rec["state"] == "done" and rec["knobs"]["request"].startswith("plan_")
    (p,) = of_director(looker, loop)
    assert (p["state"], p["clip"], p["changes"][0]["from"]) == ("open", None, None)
    assert p["changes"][0]["to"]["seq"] == "tiny"
    assert change_words(j, None, p["changes"][0]) == {
        "what": "the whole plan",
        "from": "no plan yet",
        "to": "4 steps, 18 frames",
    }
    apply_proposal(looker.settings, d, j, p, coerce)
    made = wait_record(d, show_proposal(looker, d, j, p)["record"])
    assert made["state"] == "done" and made["knobs"]["draft"] == 480
    saved = read_json(d / "plans" / f"{made['knobs']['plan'].split(':')[1]}.json")
    assert [s.get("hold") or s["n"] for s in saved["timeline"]] == [4, 5, 4, 5]
    assert saved["provenance"]["author"] == "director"


def test_a_directors_request_holds_the_scene_of_its_marks(looker: Runner, fixture_pair: str) -> None:
    """Two photos he picked have the things he painted and no other, each with its box on the canvas. Mutation: the
    tables left as they were before the last mark, or a box read under the catalogued tables' key only."""
    s = looker.settings
    a, b = (str(s.root / f"fixtures/{fixture_pair}_{x}.jpg") for x in "SF")
    j = create_job(s, "director", a=a, b=b, seq="picked")
    d = find_job(s, j["id"])
    box = {"tool": "box", "strokes": [{"pts": [[10, 10], [40, 40]], "r": 0, "not": False}], "colour": "red"}
    for role in "AB":
        save_mark(s, d, j, {"on": {"kind": "photo", "role": role}, **box}, frame_of=lambda *_: d)
    q = read_json(d / "requests" / ask(looker, d, j, "plan", {})["name"])
    assert (q["pair"], q["canvas"], q["plan"]) == ("picked", [64, 48], None)
    assert [len(q["elements"][x]) for x in "AB"] == [1, 1] and len(q["elements"]["A"][0]["box"]) == 4
    assert [m["side"] for m in q["painted"]] == ["A", "B"] and len(q["overlays"]) == 2


def test_a_loop_is_lined_up_before_it_is_planned(looker: Runner, stills: Path) -> None:
    """Mutation: the refusal left out (a paid run then plans on stills nobody lined up)."""
    j = create_job(looker.settings, "loop", folder=str(stills), seq="new")
    with pytest.raises(StudioError, match="line them up first") as e:
        ask(looker, find_job(looker.settings, j["id"]), j, "plan", {})
    assert e.value.code == 409


def test_a_directors_plan_is_read_by_the_renderer_first(
    looker: Runner, director: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: the resolve left out of the script, its refusal not shown, or a plan of another pair taken."""
    d, j = director
    rec = look(looker, director, kind="plan")
    assert "--layers-dir" in rec["argv"] and "--photo-a" not in rec["argv"]
    p = of_director(looker, director)[0]
    assert p["state"] == "open" and p["resolve"] == {
        "ok": True,
        "said": "the renderer found everything the plan names",
    }
    apply_proposal(looker.settings, d, j, p, coerce)
    made = wait_record(d, show_proposal(looker, d, j, p)["record"])
    assert made["state"] == "done" and made["knobs"]["plan"].startswith("job:")
    monkeypatch.setenv("FAKE_CLAUDE", "unplaced")
    look(looker, director, kind="plan")
    p = of_director(looker, director)[0]
    assert p["state"] == "refused"
    assert p["reason"] == "the renderer cannot place unplaced: the a-mask is empty on this crop"


# ---------------------------------------------------------------- one press, more than one stage


def test_a_new_line_up_is_followed_by_its_draft(looker: Runner, loop: Job) -> None:
    """A loop's registration alone shows nothing. Mutation: show_proposal starting the first stage only."""
    d, j = loop
    draft(looker, loop, plan="frozen:tiny_a1")
    change = {"target": "knob", "stage": "registration", "key": "min_inliers", "from": 40, "to": 25}
    by_hand(loop, {"title": "fewer points", "changes": [change]}, clip="tiny_a1")
    (p,) = of_director(looker, loop)
    assert stages_of(j, p["changes"]) == ["registration", "render"]
    apply_proposal(looker.settings, d, j, p, coerce)
    assert show_proposal(looker, d, j, p)["chain"]["kind"] == "apply"
    c = ended(d)
    assert (c["state"], [(s["stage"], s["state"]) for s in c["steps"]]) == (
        "done",
        [("registration", "done"), ("render", "done")],
    )
    last = records(d)
    assert last[-2]["knobs"]["min_inliers"] == 25 and last[-1]["knobs"]["draft"] == 480


def test_steps_alone_or_the_whole_clip_with_the_reason(looker: Runner, loop: Job) -> None:
    """Mutation: a part that cannot be cut failing the press, or falling back without a word."""
    d, j = loop
    draft(looker, loop, plan="frozen:tiny_a1")
    n = {"target": "plan", "path": "/timeline/1/n", "from": 2, "to": 4}
    p = {"title": "x", "changes": [n], "render": {"draft": 480, "steps": [1]}}
    by_hand(loop, p, clip="tiny_a1")
    (p,) = of_director(looker, loop)
    apply_proposal(looker.settings, d, j, p, coerce)
    out = show_proposal(looker, d, j, p)
    assert out["part"]["steps"] == [1] and out["note"] == ""
    wait_record(d, out["record"])
    out = show_proposal(
        looker, d, j, p | {"render": {"steps": [1, 3]}}
    )  # two steps: the whole clip, and no word needed
    assert (out["part"], out["note"]) == (None, "")
    wait_record(d, out["record"])
    out = show_proposal(looker, d, j, p | {"render": {"steps": [9]}})
    assert out["part"] is None and out["note"].startswith("The whole clip is rendered: steps lists steps")
    wait_record(d, out["record"])


# ---------------------------------------------------------------- the rounds


def rounds(runner: Runner, at: Job, **body: Any) -> Json:
    chain.start_chain(runner, *at, {"kind": "improve", **body})
    return ended(at[0])


def test_the_rounds_stop_at_ready(looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """Acceptance: READY in round 2 ends the chain, and every round's draft stays. Mutation: the verdict read from the
    candidate of the full render's name, the change applied from the registry's defaults (0.4 s then reads 1.2), or the
    words he typed left out of a round's request."""
    d, j = pair
    monkeypatch.setenv("FAKE_CLAUDE", "ready=3")
    look(looker, pair, candidates=["draft:r1"])
    clip = {"kind": "draft", "name": "r1"}
    c = rounds(looker, pair, caps={"looks": 5, "usd": 0.5}, brief="the lounge", clip=clip)
    assert c["state"] == "done", c
    assert c["stopped"].startswith("Claude calls the clip READY: morph_0p8s doubles at the middle.")
    walked = [(s["stage"], s["state"]) for s in c["steps"]]
    assert walked[:4] == [("render", "done"), ("look", "done")] * 2 and {s for _, s in walked[4:]} == {"skipped"}
    assert (
        c["steps"][0]["note"] == "Round 1: “Give the change more time” is applied, and the draft morph_0p6s shows it."
    )
    assert c["steps"][3]["note"] == "Round 2: Claude looks at morph_0p8s, for $0.50 at most."
    drafts = [r["knobs"]["seconds"] for r in records(d) if r["stage"] == "render"]
    assert drafts == [0.4, 0.6, 0.8]
    assert sorted(x["name"] for x in candidates(looker.settings, d, j)) == ["morph_0p6s", "morph_0p8s", "r1"]
    asked = [read_json(p) for p in sorted((d / "requests").glob("*.json"))]
    assert [q["brief"] for q in asked] == ["", "the lounge", "the lounge"]
    assert [q["caps"]["usd"] for q in asked] == [1.0, 0.5, 0.5]


def test_the_rounds_stop_at_the_cap_and_say_so(looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """Acceptance, and no more runs than the button said. Mutation: the first look of a clip nobody looked at not
    counted, or a chain that ends without a reason."""
    d, _ = pair
    monkeypatch.setenv("FAKE_CLAUDE", "ready=99")
    c = rounds(looker, pair, caps={"looks": 2})
    assert [s["stage"] for s in c["steps"]] == ["look", "render", "look"]
    assert c["state"] == "done"
    assert c["stopped"] == "2 looks were the cap. Claude still sees: morph_0p6s doubles at the middle."
    assert sum(r["stage"] == "look" for r in records(d)) == 2


def test_the_rounds_stop_when_nothing_can_be_applied(
    looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Mutation: a refused proposal tried, another technique opened without his press, or a look that failed read as a
    good end."""
    d, _ = pair
    monkeypatch.setenv("FAKE_CLAUDE", "none")
    c = rounds(looker, pair)
    assert (c["state"], c["stopped"]) == (
        "done",
        "Claude proposes no further change. It says: r1 doubles at the middle.",
    )
    turn = {"target": "technique", "to": {"flow": "align", "recipe": "aligned_wipe"}}
    by_hand(pair, {"title": "A wipe", "changes": [turn]}, request="skeptic_20991227-200000")
    c = rounds(looker, pair)
    assert c["stopped"] == "Claude proposes another technique, “A wipe”. It opens a job of its own: press it."
    assert len(list(d.parent.iterdir())) == 1
    (d / "answers" / "skeptic_20991227-200000.json").unlink()
    (d / "requests" / "skeptic_20991227-200000.json").unlink()
    monkeypatch.setenv("FAKE_CLAUDE", "budget")
    c = rounds(looker, pair)
    assert c["state"] == "failed" and "reached its cap of $1.00" in c["stopped"]


def test_what_has_no_draft_goes_no_rounds(looker: Runner, fixture_pair: str) -> None:
    """Mutation: a chain written for a job without a clip."""
    for flow, why in (("align", "no draft to go round with"), ("pair", "no clip to improve yet")):
        j = create_job(looker.settings, flow, fixture=fixture_pair)
        d = find_job(looker.settings, j["id"])
        with pytest.raises(StudioError, match=why):
            chain.start_chain(looker, d, j, {"kind": "improve"})
        assert chain.read_chain(d) is None


# ---------------------------------------------------------------- the rules' proposals, and the routes


def test_a_rule_he_dismissed_stays_away_on_the_next_draft(
    looker: Runner, pair: Job, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A rule that fires on every draft of the job. Mutation: the clip's name in a rule's id, or the row kept without
    the proposal."""
    d, j = pair

    def always(flow: str, signals: Json) -> list[Json]:
        one = {"id": "rule_p4", "title": "Shorten it", "why": "It lasts long.", "changes": [seconds(0.4, 0.3)]}
        return [one | {"clip": {k: signals["clip"][k] for k in ("kind", "name")}, "confidence": "high"}]

    monkeypatch.setattr("reveal_studio.jobs.proposals.rule_proposals", always)
    s = looker.settings
    first = [p for p in rows(looker, pair) if p["source"] == "rule"]
    assert first and first[0]["state"] == "open" and first[0]["clip"]["name"] == "r1"
    dismiss_proposal(d, first[0])
    draft(looker, pair, name="r2", seconds=0.4)
    again = next(p for p in rows(looker, pair) if p["id"] == first[0]["id"])
    assert (again["state"], again["clip"]["name"]) == ("dismissed", "r2")
    assert read_json(d / FILE)["rows"][first[0]["id"]]["proposal"]["title"] == first[0]["title"]
    assert proposal_named(s, d, j, first[0]["id"], coerce)["state"] == "dismissed"


@pytest.fixture
def web(looker: Runner) -> Iterator[Client]:
    s = replace(looker.settings, port=free_port())
    httpd = StudioServer(App(settings=s, flags=FLAGS, runner=Runner(s, FLAGS)))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        yield Client(s.port)
    finally:
        httpd.shutdown()
        httpd.server_close()


def test_every_proposal_route_is_hit(web: Client, pair: Job, monkeypatch: pytest.MonkeyPatch) -> None:
    """The page's presses over HTTP. Mutation: a route without a line here, `render` ignored, or a dismissal lost."""
    d, j = pair
    base = f"/api/jobs/{j['id']}"
    by_hand(
        pair,
        {"title": "slower", "changes": [seconds(0.4, 0.8)]},
        {"title": "shorter", "changes": [seconds(0.4, 0.3)]},
        {"title": "a wipe", "changes": [{"target": "technique", "to": {"flow": "align", "recipe": "aligned_wipe"}}]},
    )
    code, v, _ = web.get(f"{base}/proposals")
    ids = [p["id"] for p in v["proposals"] if p["source"] == "director"]
    assert code == 200 and v["caps"] == {"looks": 2, "usd": 1.0} and len(ids) == 3
    first = web.get(base)[1]["look"]["stamp"]
    code, v, _ = web.post(f"{base}/proposals/{ids[1]}/dismiss")
    assert code == 200 and next(p for p in v["proposals"] if p["id"] == ids[1])["state"] == "dismissed"
    stamp = web.get(base)[1]["look"]["stamp"]
    assert stamp != first  # the page asks again after a press made in another tab
    code, got, _ = web.post(f"{base}/proposals/{ids[0]}/apply", {"render": True})
    assert code == 200 and got["run"]["record"] and got["not_started"] == ""
    assert wait_record(d, got["run"]["record"])["knobs"]["seconds"] == 0.8
    assert web.get(base)[1]["look"]["stamp"] != stamp
    code, got, _ = web.post(f"{base}/proposals/{ids[0]}/apply", {"render": True})
    assert code == 409 and "applied already" in got["error"]
    code, got, _ = web.post(f"{base}/proposals/{ids[2]}/apply", {"render": True})
    assert code == 200 and got["run"] is None and got["technique"]["job"] != j["id"]
    turned = next(p for p in got["proposals"] if p["id"] == ids[2])
    assert (turned["state"], turned["opened"]) == ("applied", got["technique"]["job"])
    assert web.post(f"{base}/proposals/nope.p1/apply")[0] == 404
    code, q, _ = web.post(f"{base}/requests/plan", {"brief": "x"})
    assert code == 201 and read_json(d / "requests" / q["name"])["kind"] == "plan"
    missing = sorted(r.name for r in routes_proposals.ROUTES if r.name not in HITS)
    assert not missing and len(routes_proposals.ROUTES) == 3


def test_the_briefs_are_the_ones_the_script_reads() -> None:
    """Mutation: a brief renamed on one side."""
    text = (REPO / "scripts/research/second_look.py").read_text()
    for name in ("second_look_brief.md", "director_plan_brief.md", "director_changes.md"):
        assert f'"{name}"' in text and (REPO / "scripts/research" / name).is_file()
