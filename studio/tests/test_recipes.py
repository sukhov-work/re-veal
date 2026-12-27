"""The recipes and the signals they read: the table's shape and sources, the choice on every catalogued pair and loop,
the marks that name a technique, the open questions, the starts against the strict check of jobs/changes.py, and the
signals from a job's own files.

Mutation applied once on 2026-12-27, to a copy: the class test of t_flow_morph dropped turned twelve cases of five
tests red; restored, all pass. Eleven more, one per named mutation, are listed in the report e_b2a_knowledge.md."""

from __future__ import annotations

import ast
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from reveal_studio.config import Settings
from reveal_studio.fs import Json, read_json
from reveal_studio.jobs.changes import plan_problems, set_default
from reveal_studio.jobs.plans import save_plan
from reveal_studio.jobs.store import create_job
from reveal_studio.jobs.work import effective, refusals
from reveal_studio.registry import concepts, fault_rules, faults, knowledge, recipes, rulings, signals
from reveal_studio.registry.director import SET_KEYS
from reveal_studio.registry.flows import ALL_FLOWS
from reveal_studio.registry.recipes import (
    BY_ID,
    LOOP_KINDS,
    NEEDS,
    PAIR_KINDS,
    RECIPES,
    STATUSES,
    choose,
    no_fit,
    open_recipes,
    signals_for,
    start_of,
)
from reveal_studio.registry.rulings import plan_hits, scoped_hits
from reveal_studio.registry.schema import PLAN_SCHEMA
from reveal_studio.registry.signals import loop_signals, mark_signals, relation_signals, reveal_signals
from reveal_studio.runner.argv import coerce
from reveal_studio.runner.process import Runner

from .conftest import REPO, run, wait_record

CHECKER = REPO / ".claude/skills/no-slop/scripts/slop-check.py"
REPORTS = [REPO / ".claude/claude-docs/research/2026-12-27/agents", REPO / "benchmarks/runs/2026-12-27/studio/agents"]


def report(name: str) -> str:
    """A report's text from the tracked folder, or from the agents' one; the test skips where neither holds it."""
    found = next((d / name for d in REPORTS if (d / name).is_file()), None)
    if found is None:
        pytest.skip(f"no {name} on this machine")
    return found.read_text()


def ids(choices: list[Any]) -> list[str]:
    return [c["recipe"] for c in choices]


# ------------------------------------------------------------------ the table


def setting_keys() -> dict[str, set[str]]:
    """The settings a flow's page can show: its knobs, the director's keys by kind of beat, the loop plan's."""
    out = {f: {k["key"] for s in d["stages"] for k in s["knobs"]} for f, d in ALL_FLOWS.items()}
    out["director"] |= {r["set_key"] for r in SET_KEYS if r["scope"] != "transform" and not r["readonly"]}
    out["director"] |= {f"<{by}>.{r['key']}" for r in SET_KEYS if r["scope"] == "transform" for by in r["kinds"] or {}}
    out["loop"] |= {e["key"] for e in PLAN_SCHEMA}
    return out


def test_every_recipe_has_its_fields_and_names_settings_that_exist() -> None:
    """Mutation: a `show_first` key no flow has ("speed"), a fifth one, a status outside the four words or a kind that
    two recipes share turns this red."""
    keys = setting_keys()
    assert len(RECIPES) == 16 and [r["flow"] for r in RECIPES].count("loop") == 8
    assert {r["kind"] for r in RECIPES} == {*PAIR_KINDS, *LOOP_KINDS} and len({r["kind"] for r in RECIPES}) == 16
    for r in RECIPES:
        assert r["status"] in STATUSES and set(r["needs"]) <= set(NEEDS), r["id"]
        assert 0 < len(r["show_first"]) <= 4 and set(r["show_first"]) <= keys[r["flow"]], r["id"]
        assert re.search(r'"[^"]+" \(2026-\d\d-\d\d\)', r["evidence"]), r["id"]
        assert re.fullmatch(r"e_recipes_(pairs|loops)\.md F row [1-8]", r["source"]), r["id"]
        assert (r["asks"] is None) == (r["id"] == "flow_morph"), r["id"]  # the one recipe the numbers decide alone


def test_his_words_stand_in_the_reports_as_they_are_quoted() -> None:
    """Mutation: one character of a quote changed ("amazing ," to "amazing,") turns this red."""
    texts = {n: report(n) for n in ("e_recipes_pairs.md", "e_recipes_loops.md")}
    for r in RECIPES:
        for quote in re.findall(r'"([^"]+)" \(2026', r["evidence"]):
            assert quote in texts[r["source"].split(" ")[0]], (r["id"], quote)


# ------------------------------------------------------------------ the choice: the catalogued pairs

PAIRS = [  # e_recipes_pairs.md A and C, read at 1920 px: the pair, class, points, certainty, move, the best recipe
    ("match_1", "A", 492, 0.482, 63.66, "flow_morph"),
    ("match_2", "A", 899, 0.806, 140.79, "flow_morph"),
    ("match_3", "A", 986, 0.41, 38.46, "flow_morph"),  # he picked no morph here: the recipe's known miss
    ("match_4", "A", 295, 0.652, 15.12, "flow_morph"),
    ("match_5", "A", 89, 0.322, 84.61, "flow_morph"),
    ("mismatch_7", "A", 70, 0.053, 249.85, "flow_morph"),
    ("fabra_17", "A", 875, 0.614, 31.4, "flow_morph"),
    ("mismatch_1", "B", 10, None, 105.04, None),
    ("mismatch_2", "B", 5, None, 46.06, None),
    ("mismatch_3", "B", 6, None, 121.92, None),
    ("mismatch_4", "B", 8, None, 97.6, None),
    ("mismatch_5", "B", 36, None, 85.06, None),
    ("mismatch_6", "B", 0, None, 84.66, None),
    ("wall_1", "B", 5, None, 109.75, None),
    ("wall_2", "B", 10, None, 104.99, None),
]


def read(cls: str, points: int, certainty: float | None = None, move: float = 100.0, long: int = 1920) -> Json:
    """The signals of a relation as report.json gives them: class B always reports a certainty of 0.5."""
    spec = {"max_long_edge": long, "force_class": ""}
    numbers = {"sparse_inliers": points, "mean_certainty": certainty or 0.5, "median_disp_px": move}
    return {"stills": 2, **relation_signals({"class": cls, "spec": spec, **numbers})}


@pytest.mark.parametrize(("pair", "cls", "points", "certainty", "move", "best"), PAIRS, ids=[p[0] for p in PAIRS])
def test_the_choice_on_every_catalogued_pair(
    pair: str, cls: str, points: int, certainty: float | None, move: float, best: str | None
) -> None:
    """Every matched pair gets the flow morph, with its numbers; every pair without a shared geometry gets no recipe and
    a sentence that says so. Mutation: the class test of t_flow_morph dropped, or a trigger that reads 30 points as
    class A (mismatch_5 holds 36), turns this red."""
    s = read(cls, points, certainty, move)
    got = choose("pair", s)
    if best is None:
        assert got == [] and no_fit("pair", s).startswith("The two photos share no geometry: ")
        assert f"{points} matched point" in no_fit("pair", s)
        return
    assert ids(got) == [best] and got[0]["why"].startswith(f"{points} matched points over one plane, certainty ")
    assert (got[0]["caution"] is not None) == (pair == "mismatch_7")  # the one pair under the certainty of 0.3
    assert ids(open_recipes("pair", s)) == ["repaint_in_place"]


def test_a_small_read_of_the_relation_calls_no_pair_unrelated() -> None:
    """At 480 px mismatch_7 (10 points), fabra_23 (17) and fabra_34 (20) read as class B (section C). Mutation:
    `_unrelated` without full_read turns this red."""
    s = read("B", 20, long=480)
    assert choose("pair", s) == [] and open_recipes("pair", s) == []
    assert "480 px" in no_fit("pair", s) and "1920 px" in no_fit("pair", s)
    assert choose("pair", {**s, "kind": "pane"})[0]["recipe"] == "through_the_window"  # a named kind needs no read
    assert open_recipes("pair", read("B", 20, long=0))  # 0 is the photos' own size
    assert "not read yet" in no_fit("pair", {"stills": 2})


def test_the_sentence_does_not_deny_what_reveal_found() -> None:
    """His two night photos of one crossing, held out of every row: the flow finds 17 points and Reveal 212. Nothing is
    chosen for them, and the sentence asks. Mutation: the branch on Reveal's state dropped turns this red."""
    s = {**read("B", 17), "reveal": {"state": "passed", "points": 212, "method": "learned"}}
    assert choose("pair", s) == [] and {"hand_anchored", "aligned_wipe"} <= set(ids(open_recipes("pair", s)))
    assert "Reveal lined the photos up on 212 points" in no_fit("pair", s)
    assert choose("pair", {**s, "kind": "one_scene"})[0]["recipe"] == "hand_anchored"


def test_an_answer_names_the_recipe() -> None:
    """Mutation: `named` that leaves the caller's `kind` out turns this red."""
    for r in RECIPES:
        if r["flow"] == "loop":
            continue
        for s in (read("A", 400, 0.6), read("B", 6)):
            if r["id"] == "flow_morph":
                continue
            first = choose("pair", {**s, "kind": r["kind"]})[0]
            # a press answers the question, but for what only his marks can show (ruling 7 of 2026-12-27)
            asks = r["asks"] if "marks" in r["needs"] else None
            assert (first["recipe"], first["level"], first["asks"]) == (r["id"], "named", asks)
    s = {**read("B", 6), "reveal": {"state": "refused"}}
    questions = open_recipes("pair", s)
    assert ids(questions) == [
        "through_the_window",
        "light_onto_light",
        "light_into_far_light",
        "subject_becomes_subject",
    ] and all(q["asks"] and q["asks"].endswith("?") for q in questions)


# ------------------------------------------------------------------ the marks


def on_canvas(size: list[int], canvas: tuple[int, int], box: list[float]) -> list[int]:
    """A box of the pair's canvas in the photo's own px: the photo covers the canvas and is centred
    (e_recipes_pairs.md G.1, the other way round)."""
    (w, h), (cw, ch) = size, canvas
    k = max(cw / w, ch / h)
    dx, dy = (w * k - cw) / 2, (h * k - ch) / 2
    return [round((v + (dx if i % 2 == 0 else dy)) / k) for i, v in enumerate(box)]


def mark(i: int, size: list[int], box: list[int], label: str = "", meaning: str = "becomes", fill: float = 1.0) -> Json:
    """A row of marks.json as the marks builder writes it: photo `i`, one colour, its partner on the other photo."""
    share = fill * (box[2] - box[0]) * (box[3] - box[1]) / (size[0] * size[1])
    return {
        **{"id": f"m{i}", "on": {"kind": "photo", "index": i, "role": "AB"[i], "name": "x"}, "colour": "red"},
        **{"label": label, "meaning": meaning, "partner": f"m{1 - i}", "bbox": box, "area_share": share},
        "image": {"sha256": f"s{i}", "w": size[0], "h": size[1]},
    }


# The two accepted pairs, each photo's size and the region its accepted plan names, in px of the plan's canvas
# (scripts/research/plans/mismatch_3_r12.json: the pane's quad inside the frame; mismatch_4_r12.json: the two discs).
WINDOW = ([3893, 2775], [2560, 1920], (1920, 1440), [0, 0, 1919, 1439], [585, 0, 1919, 925], 1.0)
SUNS = ([2660, 1712], [3192, 1815], (1920, 1092), [902, 186, 980, 264], [929, 426, 996, 493], 0.785)
SUN_AND_CORE = ([4128, 6192], [3840, 2160], (1920, 1080), [700, 0, 1290, 385], [850, 411, 1070, 631], 0.785)


def marked(where: tuple[Any, ...], a: str, b: str, points: int) -> Json:
    size_a, size_b, canvas, box_a, box_b, fill = where
    rows = [
        mark(0, size_a, on_canvas(size_a, canvas, box_a), a, fill=fill),
        mark(1, size_b, on_canvas(size_b, canvas, box_b), b, fill=fill),
    ]
    return {**read("B", points), "marks": mark_signals({"version": 1, "marks": rows}, ["s0", "s1"])}


def test_the_marks_of_the_two_accepted_pairs_name_the_accepted_technique() -> None:
    """Mutation: the area rule of `_pair_kind` dropped (the unlabelled window), or a light ratio read from the shares
    without the photos' sizes, turns this red."""
    for labels in (("the people at the bar", "window pane"), ("", "")):
        got = choose("pair", marked(WINDOW, *labels, 6))
        assert (got[0]["recipe"], got[0]["level"], got[0]["status"]) == ("through_the_window", "named", "ACCEPTED")
    got = choose("pair", marked(SUNS, "sun", "Sun", 8))
    assert ids(got) == ["light_onto_light"] and "0.8" in got[0]["why"] and got[0]["missing"] == []
    # without a word on the marks nothing says that two small regions are lights: an open question, not a guess
    s = marked(SUNS, "", "", 8)
    assert choose("pair", s) == [] and "light_onto_light" in ids(open_recipes("pair", s))


def test_a_big_light_and_a_small_one_take_the_other_recipe() -> None:
    """Mutation: LIKE_SIZE at 0.4 (the ratio here is 0.46) turns this red."""
    got = choose("pair", marked(SUN_AND_CORE, "the sun", "galaxy core", 36))
    assert ids(got) == ["light_into_far_light"] and "at 0.4" in got[0]["why"]


def test_the_other_meanings_name_their_recipes() -> None:
    size = [100, 100]
    rows = [mark(0, size, [10, 10, 30, 80], "a man"), mark(1, size, [50, 10, 70, 80], "the group")]
    s = {**read("B", 5), "marks": mark_signals(rows, ["s0", "s1"])}
    assert ids(choose("pair", s)) == ["subject_becomes_subject"]
    only = mark_signals([mark(0, size, [10, 10, 30, 80], meaning="only this changes")], ["s0", "s1"])
    got = choose("pair", {**read("A", 295, 0.65), "marks": only})
    assert ids(got) == ["repaint_in_place", "flow_morph"]
    assert ids(choose("align", {**read("B", 5), "outline": True})) == ["aligned_wipe"]


def test_marks_that_say_nothing_about_a_photo_are_left_out() -> None:
    """A mark on a clip's frame, and one on a photo whose bytes changed. Mutation: either check dropped turns this
    red."""
    frame = {**mark(0, [100, 100], [0, 0, 9, 9]), "on": {"kind": "draft", "name": "r1", "frame": 12}}
    assert mark_signals([frame, mark(0, [100, 100], [0, 0, 9, 9])], ["other", "s1"]) == []
    assert len(mark_signals([frame, mark(0, [100, 100], [0, 0, 9, 9])], ["s0", "s1"])) == 1


# ------------------------------------------------------------------ the choice: the loops


def prep(*lines: Any, cut: tuple[int, ...] = ()) -> Json:
    """prep.json of a set of stills: per still but the first its matched points, or the fallback and its correlation."""
    frames: list[Json] = [{"method": "reference", "trusted": True}]
    for i, x in enumerate(lines, 1):
        if i in cut:
            frames.append({"method": "cut (identity, excluded from the crop)", "trusted": False})
        elif isinstance(x, tuple):
            frames.append({"method": x[0], "cc": x[1], "trusted": x[0] != "identity", "direct": {"inliers": 12}})
        else:
            frames.append({"method": "sift+magsac", "inliers": x, "trusted": True})
    return {"frames": frames, "canvas": [1170, 1920], "crop": [0, 0, 1170, 1920], "long": 1920}


ACCEPTED_LOOPS = [  # e_recipes_loops.md A: the stills, their registration, and the recipe its accepted plan follows
    ("talk", prep(265), "two_poses"),
    ("wand", prep(99), "two_poses"),
    ("group1", prep(443), "two_poses"),
    ("zeke-bite", prep(("ecc-affine", 0.5565)), "quick_gesture"),
    ("fir", prep(3066, 2775), "quick_gesture"),
    ("evgen-npc", prep(464, 275), "one_motion"),
    ("evgen-thug", prep(75, 72, 86, 0, 0, cut=(4, 5)), "one_motion"),
    ("zeke-back", prep(89, 175, 181, 181), "appears"),
    ("group-teleport", prep(420), "changes_place"),
    ("angel", prep(467), "holds_still"),
    ("seasons", prep(242, 146), "other_season"),
]


@pytest.mark.parametrize(("seq", "registration", "want"), ACCEPTED_LOOPS, ids=[x[0] for x in ACCEPTED_LOOPS])
def test_the_choice_on_every_accepted_loop(seq: str, registration: Json, want: str) -> None:
    """Without an answer the first cut is one of the two starters, and the recipe the accepted plan follows is that one
    or stands among the open questions; with the answer it comes first. Mutation: the count of stills of any loop
    trigger moved by one turns this red."""
    s = loop_signals(registration)
    first = choose("loop", s)[0]
    assert (first["recipe"], first["level"]) == ("two_poses" if s["stills"] == 2 else "one_motion", "default")
    assert first["recipe"] == want or want in ids(open_recipes("loop", s))
    assert choose("loop", {**s, "kind": BY_ID[want]["kind"]})[0]["recipe"] == want


def test_the_numbers_call_for_the_wipe_only_when_every_still_matched_and_most_of_it_differs() -> None:
    """leg_signals.json's shares: 0.81 to 0.97 on the accepted wipe; 0.80 on a lunge that only the brightness lined up.
    Mutation: the `points` test of t_other_season dropped, or OTHER_LIGHT at 0.82, turns this red."""
    wipe = loop_signals(prep(242, 146), {"pairs": [{"lab_above_14": v} for v in (0.899, 0.809, 0.966)]})
    assert (choose("loop", wipe)[0]["recipe"], choose("loop", wipe)[0]["level"]) == ("other_season", "measured")
    lunge = loop_signals(prep(("ecc-affine", 0.5565)), {"pairs": [{"lab_above_14": 0.804}]})
    assert choose("loop", lunge)[0]["recipe"] == "two_poses"


def test_a_lost_still_stops_every_loop_recipe_and_says_why() -> None:
    """The numbers of his own job of 2026-11-08 (e_recipes_loops.md, found today). Mutation: `_ready` that ignores the
    lost stills turns this red."""
    s = loop_signals(prep(("identity", 0.4142)))
    assert s["lost"] == [1] and choose("loop", s) == [] and open_recipes("loop", s) == []
    assert no_fit("loop", s) == (
        "Still 1 was not lined up: 12 matched points of the 40 needed, correlation 0.41 of the 0.45 needed. "
        "Line it up with Reveal, or make a transition from the photos."
    )
    many = loop_signals(prep(300, ("identity", 0.2), 80, ("identity", 0.3)))
    assert choose("loop", many) == [] and ids(open_recipes("loop", many)) == ["one_subject"]
    assert "not lined up yet" in no_fit("loop", {"stills": 2})


def test_marks_name_a_loop_recipe() -> None:
    """Mutation: `_apart` that answers true for boxes that overlap turns this red."""
    size = [100, 100]
    s = loop_signals(prep(420))
    here, there = mark(0, size, [10, 10, 30, 80], "the woman"), mark(1, size, [60, 10, 80, 80], "the woman")
    for row in (here, there):
        row["partner"] = None  # a loop's marks are matched by colour
    s["marks"] = mark_signals([here, there], ["s0", "s1"])
    assert choose("loop", s)[0]["recipe"] == "changes_place"
    s["marks"] = mark_signals([here, {**there, "bbox": [20, 10, 40, 80]}], ["s0", "s1"])
    assert choose("loop", s)[0]["recipe"] == "two_poses"
    s["marks"] = mark_signals([{**here, "meaning": "must not move"}], ["s0", "s1"])
    assert choose("loop", s)[0]["recipe"] == "holds_still"


# ------------------------------------------------------------------ the starts against the strict check

LOOPS = [r["id"] for r in RECIPES if r["flow"] == "loop"]
TWO_MARKS = [mark(0, [1171, 1920], [100, 200, 300, 900], "she"), mark(1, [1171, 1920], [700, 200, 900, 900], "she")]


@pytest.mark.parametrize("recipe", LOOPS)
def test_a_loop_start_passes_the_strict_check_and_breaks_no_ruling(recipe: str) -> None:
    """For every count of stills the recipe takes. Mutation: `carry` left to its default in the wipe, `mode` left out of
    the slide, or a chain that names still n turns this red."""
    base = loop_signals(prep(*[300] * 5))
    for n in range(2, 7):
        s = {**base, "stills": n, "maps": [None] * n, "scaled": [[1171, 1920]] * n, "kind": BY_ID[recipe]["kind"]}
        s["marks"] = mark_signals(TWO_MARKS, ["s0", "s1"])
        if recipe not in ids(choose("loop", s)):
            assert n > 2 or recipe in ("one_motion", "one_subject"), (recipe, n)
            continue
        plan = start_of(recipe, s)["plan"]
        assert plan_problems(plan, n) == [], (recipe, n)
        assert plan_hits(plan) == [] and scoped_hits("render", {}, plan, s) == [], (recipe, n)


def test_the_slide_cannot_be_rendered_without_his_two_marks() -> None:
    """Mutation: a box typed into p_changes_place turns this red."""
    s = {**loop_signals(prep(420)), "kind": "changes_place"}
    start = start_of("changes_place", s)
    assert start["missing"] == ["marks"]
    found = plan_problems(start["plan"], 2)
    assert [ptr for ptr, _ in found] == ["/timeline/1", "/timeline/1", "/timeline/3", "/timeline/3"]
    assert all(box in text for (_, text), box in zip(found, ("box_a", "box_b") * 2, strict=True))


def test_the_slide_takes_the_marks_through_the_registration() -> None:
    """A box of still 1 goes through its fit and the crop. Mutation: the crop left out of canvas_box turns this red."""
    shift = [[1, 0, 50], [0, 1, 0], [0, 0, 1]]
    s: Json = {**loop_signals(prep(420)), "kind": "changes_place"}
    s |= {"maps": [None, shift], "scaled": [[1000, 1000]] * 2, "canvas": [900, 1000], "crop": [100, 0, 1000, 1000]}
    size = [2000, 2000]
    rows = [mark(0, size, [200, 200, 400, 800], "she"), mark(1, size, [1200, 200, 1400, 800], "she")]
    leg = start_of("changes_place", {**s, "marks": mark_signals(rows, ["s0", "s1"])})["plan"]["timeline"][1]
    assert leg["box_a"] == [0.0, 0.1, 0.1111, 0.4]  # x 100 to 200 at the prep's size, less the crop's 100, of 900
    assert leg["box_b"] == [0.6111, 0.1, 0.7222, 0.4]  # x 600 to 700, moved by 50, less 100, of 900
    assert leg["mode"] == "dissolve"


def refused(settings: Settings, d: Path, job: Json, changes: list[Json]) -> list[Json]:
    return refusals(settings, d, job, {"changes": changes}, coerce)


@pytest.mark.parametrize("recipe", ["flow_morph", "repaint_in_place", "hand_anchored"])
def test_a_pair_start_is_taken_by_the_strict_check(
    settings: Settings, root: Path, fixture_pair: str, recipe: str
) -> None:
    """Mutation: a preset the tool lacks, or a `from` that is not the setting's present value, turns this red."""
    job = create_job(settings, "pair", fixture=fixture_pair)
    d = root / job["root"]
    start = start_of(recipe, read("A", 300, 0.6), effective(settings, d, job))
    assert start["changes"] and refused(settings, d, job, start["changes"]) == []
    assert all(c["by"] == "recipe" for c in start["changes"])


def test_the_morph_of_a_repaint_runs_three_seconds() -> None:
    """Both picked morphs of a repaint ran 3 s (e_recipes_pairs.md A, the two box pairs)."""
    s = read("A", 295, 0.65)
    assert [(c["key"], c["from"], c["to"]) for c in start_of("flow_morph", s)["changes"]] == [("seconds", 1.0, 2.0)]
    assert start_of("flow_morph", {**s, "kind": "repainted"})["changes"][0]["to"] == 3.0
    state = {"knobs": {"render": {"preset": "luma", "seconds": 2.0, "color": 0.7, "warp": 0.6}}}
    changes = start_of("flow_morph", s, state)["changes"]
    assert [(c["key"], c["from"]) for c in changes] == [("preset", "luma"), ("warp", 0.6)]


def test_the_aligned_wipe_start_is_taken_by_the_strict_check(settings: Settings, root: Path, fixture_pair: str) -> None:
    job = create_job(settings, "align", fixture=fixture_pair)
    d = root / job["root"]
    changes = start_of("aligned_wipe", {}, effective(settings, d, job))["changes"]
    assert [(c["stage"], c["key"], c["to"]) for c in changes] == [
        ("align", "mode", "surface"),
        ("finish", "field", 200.0),
    ]
    assert refused(settings, d, job, changes) == []


BEATS = [("tint", "colour"), ("fold", "morph_to"), ("land", "recede"), ("glide", "keyframe_chain")]


def directed(settings: Settings, root: Path, pair: str, kind: str) -> tuple[Path, Json]:
    """A director job whose saved plan holds a beat of every kind the recipes set."""
    job = create_job(settings, "director", pair=pair)
    d = settings.runs / "2026-11-05/studio" / job["id"]
    beats = [{"name": n, "by": by, "window": [0.2, 0.8], "params": {}} for n, by in BEATS]
    parallax = {"kind": "depth", "gain": 0.4}
    concept = {"id": "c1", "transforms": beats, "container": {"kind": kind}, "pullback": {"parallax": parallax}}
    save_plan(settings, d, job, "beats", {"pair": pair, "concepts": [concept]}, author="session")
    return d, job


@pytest.mark.parametrize(
    ("recipe", "container"),
    [
        ("through_the_window", "quad"),
        ("light_onto_light", "disc"),
        ("light_into_far_light", "disc"),
        ("subject_becomes_subject", "none"),
    ],
)
def test_a_director_start_names_the_plans_beats_and_is_taken(
    settings: Settings, root: Path, fixture_pair: str, recipe: str, container: str
) -> None:
    """Mutation: `<recede>` left unresolved in a key, or own_value that reads a beat's window from its params, turns
    this red."""
    d, job = directed(settings, root, fixture_pair, container)
    start = start_of(recipe, {}, effective(settings, d, job))
    keys = [c["key"] for c in start["changes"]]
    assert "motion" in keys and start["left_out"] == [] and not [k for k in keys if "<" in k]
    assert refused(settings, d, job, start["changes"]) == []
    assert start_of(recipe, {})["changes"]  # without a plan the keys of a beat are left out, by name
    assert all(k.startswith("<") for k in start_of(recipe, {})["left_out"])


def test_a_settings_own_value_is_what_the_strict_check_reads() -> None:
    """registry/concepts.py against jobs/changes.py set_default, on every key the recipes, the rulings and the rules
    use. Mutation: the push of a pane at 1.5 in own_value turns this red."""
    keys = {c["key"] for r in RECIPES if isinstance(r["start"], list) for c in r["start"] if c["target"] == "set"}
    keys |= {r["knob"].removeprefix("render.set.") for r in rulings.RULINGS if r["knob"].startswith("render.set.")}
    keys |= {c["key"] for f in faults.FAULTS for c in f["fix"] if c["target"] == "set"}
    beats = [{"name": by, "by": by, "window": [0.2, 0.8], "params": {"times": [0.3]}} for _, by in BEATS]
    full = {
        "motion": {"kind": "continuous"},
        "pullback": {"parallax": {"kind": "depth", "gain": 0.5, "push": 1.0}},
        "container": {"kind": "disc", "params": {"sky": {"shape": "frame", "stars": True}, "reflect": 0.3}},
        "end_effect": {"kind": "edge_reveal", "window": [0.5, 1.0], "params": {"band": 0.2}},
    }
    seen = 0
    for concept in ({"container": {"kind": "quad"}}, {"container": {"kind": "disc"}}, {}, full):
        whole = {**concept, "transforms": beats}
        for key in sorted(keys):
            name = re.sub(r"^<(\w+)>", r"\1", key)
            if name.split(".")[0] in ("line_to",):
                continue
            assert concepts.own_value(whole, name) == set_default(whole, name), (name, concept)
            seen += 1
    assert seen > 100


@pytest.mark.integration
def test_a_settings_own_value_on_every_frozen_director_plan() -> None:
    """The same comparison on the 19 plans of the real tree, for every top-level and sky key the table can set."""
    plans = [read_json(p) for p in sorted((REPO / "scripts/research/plans").glob("*.json"))]
    keys = [r["set_key"] for r in SET_KEYS if r["scope"] != "transform" and not r["readonly"]]
    for c in [c for p in plans for c in p["concepts"]]:
        for key in keys + [f"{t['name']}.window" for t in c["transforms"]]:
            assert concepts.own_value(c, key) == set_default(c, key), (key, c["id"])


# ------------------------------------------------------------------ the signals of a job


def test_the_signals_come_from_the_jobs_files(
    runner: Runner, settings: Settings, root: Path, fixture_pair: str
) -> None:
    """Mutation: a relation read from the smaller of two reports turns this red."""
    from reveal_studio.registry.flows import stage_def

    job = create_job(settings, "pair", fixture=fixture_pair)
    d = root / job["root"]
    assert signals_for(d, job) == {"stills": 2, "outline": False, "marks": []}
    for stage, knobs in (("relation", {}), ("render", {"name": "r1", "seconds": 0.2, "preset": "luma"})):
        rec = runner.start_stage(d, job, stage_def("pair", stage), knobs)
        assert wait_record(d, rec["id"])["state"] == "done"
    s = signals_for(d, job)
    reported = read_json(d / fixture_pair / "r1/report.json")
    assert s["relation_long"] == 1920 and s["pair_class"] == reported["class"]
    assert s["matched_points"] == reported["sparse_inliers"] and ("certainty" in s) == (s["pair_class"] == "A")
    assert (s["clip"]["kind"], s["clip"]["name"], s["clip"]["knobs"]["preset"]) == ("full", "r1", "luma")
    small = signals_for(d, job, d / "relation")["clip"]
    assert small["name"] == "relation" and small["knobs"] == {}


def test_a_refusal_an_outline_and_marks_are_signals(settings: Settings, root: Path, fixture_pair: str) -> None:
    job = create_job(settings, "align", fixture=fixture_pair)
    d = root / job["root"]
    sha = job["inputs"][0]["sha256"]
    rec = {"id": "x_align", "stage": "align", "state": "refused", "knobs": {"mode": "loose"}, "started": "2026"}
    (d / "stages/x_align").mkdir(parents=True)
    (d / "stages/x_align/stage.json").write_text(json.dumps(rec))
    outline = {"role": "subject", "still": "A", "image": {"sha256": sha}, "pts": [[0, 0], [9, 0], [9, 9]]}
    (d / "annotations.json").write_text(json.dumps([outline]))
    (d / "marks").mkdir()
    row = mark(0, [64, 48], [0, 0, 9, 9], "the wall")
    row["image"]["sha256"] = sha
    (d / "marks/marks.json").write_text(json.dumps({"version": 1, "marks": [row]}))
    s = signals_for(d, job)
    assert s["reveal"] == {"state": "refused", "mode": "loose"} and s["outline"] is True
    assert [m["label"] for m in s["marks"]] == ["the wall"]
    outline["image"] = {"sha256": "another photo"}
    (d / "annotations.json").write_text(json.dumps([outline]))
    assert signals_for(d, job)["outline"] is False


def test_the_share_of_points_on_the_subject() -> None:
    """Two of the four points lie inside. Mutation: the even-odd toggle replaced by `True` turns this red."""
    metrics = {"mode": "reshot", "metrics": {"passed": True, "inliers": 4, "method": "learned"}}
    corners = [[0, 0], [10, 0], [10, 10], [0, 10]]
    got = reveal_signals(metrics, {"points_a": [[5, 5], [1, 9], [20, 5], [5, 20]]}, corners)
    assert got == {"state": "passed", "mode": "reshot", "method": "learned", "points": 4, "on_subject": 0.5}
    assert reveal_signals({}, None, None) is None


def test_the_signals_of_a_loop(registered: tuple[Path, Json], runner: Runner) -> None:
    d, job = registered
    run(runner, d, job, "render", {"plan": "frozen:tiny_a1", "name": "c1"})
    s = signals_for(d, job)
    assert s["stills"] == 2 and s["lost"] == [] and s["depth_maps"] is True and len(s["maps"]) == 2
    assert s["clip"]["plan"]["timeline"][1]["method"] == "rife"
    assert len(s["clip"]["made"]) == len(s["clip"]["steps"]) + 1 == len(s["clip"]["step_of"])
    assert ids(choose("loop", s)) == ["two_poses"]


def test_no_signal_depends_on_a_name(settings: Settings, root: Path, fixture_pair: str) -> None:
    """A job's id, its sequence, its fixture and its photos' names change nothing. Mutation: a signal that copies
    job["seq"] turns this red."""
    job = create_job(settings, "pair", fixture=fixture_pair)
    d = root / job["root"]
    other = {**job, "id": "z", "fixture": "wall_9", "inputs": [{**i, "name": "beach.jpg"} for i in job["inputs"]]}
    assert signals_for(d, job) == signals_for(d, other)
    assert fixture_pair not in json.dumps(signals_for(d, job)) and job["id"] not in json.dumps(signals_for(d, job))


# ------------------------------------------------------------------ no fixture in a rule, and the prose

MODULES = [recipes, faults, fault_rules, rulings, knowledge, signals, concepts]


def test_no_module_names_a_fixture_and_no_predicate_names_a_job() -> None:
    """The catalogue's names are searched in the whole text, the names of the loops' plans in every function's code
    without its docstring. Mutation: `if s.get("seq") == "angel"` in a trigger, or "match_4" in a source, turns this
    red."""
    fixture = re.compile(r"\b(?:mis)?match_\d|\bfabra_\d|\bwall_\d")
    folder = REPO / "scripts/research/plans/loops"
    jobs = {re.sub(r"_[a-z]\d+$", "", p.stem) for p in folder.glob("*.json")} | {"angel", "snowman", "seasons", "fir"}
    job = re.compile(r"\b(?:" + "|".join(map(re.escape, sorted(jobs))) + r")\b")
    for m in MODULES:
        text = Path(str(m.__file__)).read_text()
        assert not fixture.search(text), (m.__name__, fixture.search(text))
        for fn in [n for n in ast.walk(ast.parse(text)) if isinstance(n, ast.FunctionDef | ast.Lambda)]:
            body = fn.body if isinstance(fn.body, list) else [ast.Expr(fn.body)]
            code = " ".join(ast.unparse(x) for x in body if not (isinstance(x, ast.Expr) and is_text(x.value)))
            assert not job.search(code), (m.__name__, getattr(fn, "name", "lambda"), job.search(code))


def is_text(node: ast.expr) -> bool:
    return isinstance(node, ast.Constant) and isinstance(node.value, str)


def blocks(tmp_path: Path, texts: list[str]) -> list[Json]:
    """The checker's BLOCK findings over the texts, at 40 words a sentence."""
    page = tmp_path / "sentences.md"
    page.write_text("\n\n".join(texts) + "\n")
    argv = [sys.executable, "-I", str(CHECKER), "--json", "--profile", "file", "--max-sentence", "40", str(page)]
    p = subprocess.run(argv, capture_output=True, text=True, timeout=60)
    return [f for f in json.loads(p.stdout or "[]") if f["severity"] == "BLOCK"]


@pytest.mark.skipif(not CHECKER.is_file(), reason=f"the no-slop checker is absent at {CHECKER}")
def test_the_sentences_of_the_recipes_pass_the_prose_checker(tmp_path: Path) -> None:
    """What the page shows: titles, conditions, questions, gaps, the open thresholds, and the sentences `choose` and
    `no_fit` build. Mutation: a `when` over 40 words turns this red."""
    texts = [f"{r['title']}." for r in RECIPES] + [r["when"] for r in RECIPES]
    texts += [r[k] for r in RECIPES for k in ("asks", "gap") if r[k]]  # type: ignore[literal-required]
    texts += [f"It rests on {p}." for r in RECIPES for p in r["provisional"]]
    states = [read("A", 295, 0.65), read("A", 70, 0.05), read("B", 6), read("B", 36), read("B", 20, long=480)]
    states += [{**read("B", 17), "reveal": {"state": "passed", "points": 212, "method": "learned", "on_subject": 0.1}}]
    states += [marked(WINDOW, "the people", "window", 6), marked(SUNS, "sun", "sun", 8)]
    loops = [loop_signals(p) for _, p, _ in ACCEPTED_LOOPS] + [loop_signals(prep(("identity", 0.41)))]
    checks: list[tuple[str, list[Json]]] = [("pair", states), ("loop", loops)]
    for flow, rows in checks:
        for s in rows:
            got = choose(flow, s) + open_recipes(flow, s)
            texts += (
                [f"It fits: {c['why']}." for c in got] + [c["caution"] for c in got if c["caution"]] + [no_fit(flow, s)]
            )
    assert len(texts) > 100 and not blocks(tmp_path, texts)
    assert not [t for t in texts if re.search(r"\b(he|his|him)\b", t)]  # the page says "you"


@pytest.mark.integration
def test_the_signals_of_a_real_job_of_today() -> None:
    """The jobs the acceptance drive leaves on this laptop: a pair whose relation was read at 480 px and rendered at
    1920 px, the two stills of the ring lamp, and his own two night photos, whose second one was lost."""

    def found(name: str) -> list[Path]:
        return sorted((REPO / "benchmarks/runs").glob(f"*/studio/{name}/job.json"))

    pairs = [p for p in found("pair_*") if (p.parent / "relation/report.json").is_file()]
    if not pairs:
        pytest.skip("no pair job on this machine")
    d = pairs[-1].parent
    s = signals_for(d, read_json(d / "job.json"))
    assert s["pair_class"] in ("A", "B") and s["relation_long"] >= 480
    for p in found("loop_lights_*"):
        s = signals_for(p.parent, read_json(p))
        assert choose("loop", s) == [] and "12 matched points of the 40 needed" in no_fit("loop", s)


def test_a_reason_holds_only_what_was_measured() -> None:
    """Ruling 7: "both photos show a light of like size" stood on the page of a bar crowd and a lounge. Without his
    marks a recipe gives the relation's numbers and its question. Mutation: a clause of its own for the kind of change,
    or the question dropped once he pressed the recipe."""
    s: Any = {"pair_class": "B", "relation_long": 1920, "matched_points": 6}
    rows = open_recipes("pair", s)
    assert {"light_onto_light", "light_into_far_light", "subject_becomes_subject"} <= {r["recipe"] for r in rows}
    for r in rows:
        assert r["asks"] and r["measured"] == [r["why"]] == ["6 matched points, and 30 over one plane are needed"]
    pressed = next(r for r in choose("pair", {**s, "kind": "light"}) if r["recipe"] == "light_onto_light")
    assert pressed["level"] == "named" and pressed["missing"] == ["marks"] and pressed["asks"]
    unread = next(r for r in choose("pair", {"kind": "light"}) if r["recipe"] == "light_onto_light")
    assert (unread["why"], unread["measured"]) == ("", [])


def test_a_person_changes_places_once_two_places_are_marked() -> None:
    """The drive's F10: offered on two stills, then refused for want of a box. Mutation: any pair of marks counted."""
    s: Any = {"stills": 2, "lines": [{"i": 1, "how": "points", "points": 99}], "canvas": [100, 100]}
    row = next(r for r in open_recipes("loop", s) if r["recipe"] == "changes_place")
    assert row["missing"] == ["marks"]
    a = {"id": "m1", "on": 0, "colour": "red", "meaning": "becomes", "label": "cookie", "box": [0.1, 0.1, 0.3, 0.3]}
    b = {**a, "id": "m2", "on": 1}
    row = next(r for r in open_recipes("loop", {**s, "marks": [a, b]}) if r["recipe"] == "changes_place")
    assert row["missing"] == ["marks"]  # the same place on both: nothing changes places
    apart = {**b, "box": [0.6, 0.1, 0.8, 0.3]}
    rows = [*open_recipes("loop", {**s, "marks": [a, apart]}), *choose("loop", {**s, "marks": [a, apart]})]
    assert next(r for r in rows if r["recipe"] == "changes_place")["missing"] == []


def test_no_fit_says_what_reveal_found() -> None:
    """Row 11 of the follow-ups. Mutation: Reveal's answer left out."""
    s: Any = {"pair_class": "B", "relation_long": 1920, "matched_points": 6}
    assert "Reveal" not in no_fit("pair", s)
    assert "Reveal refused to line them up." in no_fit("pair", {**s, "reveal": {"state": "refused"}})
    weak = no_fit("pair", {**s, "reveal": {"state": "weak", "points": 11}})
    assert "Reveal lined them up on 11 points only, below its bar." in weak
    assert "Measured: 1 still" in no_fit("loop", {"stills": 1, "lines": []})
