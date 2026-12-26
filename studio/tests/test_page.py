"""The page's source read as text (no test runs JavaScript): what the structure of 2026-12-26 promises and a later
edit could drop without an id going missing. Each assertion names the mutation that turns it red."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from reveal_studio.registry.flows import ALL_FLOWS

HERE = Path(__file__).resolve().parent
WEB = next(p for p in (HERE.parent / "src" / "reveal_studio" / "web", HERE / "web") if p.is_dir())
JS = {p.stem: p.read_text() for p in (WEB / "js").glob("*.js")}


def groups_of(flow: str) -> list[tuple[str, list[str]]]:
    """The groups a flow registers on the page: the first `groups:[…]` in the script that names the flow's entry."""
    src = JS["next"] if flow == "loop" else JS[flow]
    m = re.search(r"groups:(\[\[.*?\]\]\])", src)
    assert m, f"{flow} registers no groups"
    return [(g[0], g[1]) for g in json.loads(m.group(1).replace("'", '"'))]


@pytest.mark.parametrize("flow", ["loop", "pair", "director", "align"])
def test_every_stage_stands_in_one_group_or_rides_its_parent(flow: str) -> None:
    """Mutation: 'plan' dropped from the loop's Make group (its tile vanishes from the compact strip), or a stage named
    twice."""
    stages = ALL_FLOWS[flow]["stages"]
    named = [n for _, ns in groups_of(flow) for n in ns]
    assert sorted(named) == sorted(s["name"] for s in stages if not s.get("parent"))
    assert all(s["parent"] in named for s in stages if s.get("parent"))


def test_one_amber_button_a_screen() -> None:
    """The next bar draws the amber button of a job's screen, and each start form its own. Mutation: `btn primary` put
    back on a panel's button (the plan's save, the grade's save, the graph's yes)."""
    found = {n: t.count("btn primary") + t.count("' primary'") for n, t in JS.items()}
    assert {n: c for n, c in found.items() if c} == {"next": 1, "pair": 1, "director": 1, "align": 1}
    assert (WEB / "index.html").read_text().count("btn primary") == 2


def test_the_pinned_prep_is_guarded() -> None:
    """Leftover N2: a prep of loop_pin.py holds no reference size and no crop. Mutation: either guard removed."""
    assert "pr.reference!=null&&pr.reference_size?" in JS["panels"] and "(pr.crop?" in JS["panels"]


def test_the_gate_names_no_single_candidate() -> None:
    """T104: one line may cover several renders. Mutation: gateMessage prints the server's reason as it came."""
    assert "gateReason(c.unjudged_reason)" in JS["panels"] and "'no second look yet'" in JS["panels"]


def test_long_values_keep_their_whole_text() -> None:
    """T121. Mutation: the title dropped from a knob's field, or the id list printed whole."""
    assert "whole=text.length>18?' title=" in JS["inspector"] and "ids.slice(0,8)" in JS["director"]


def test_a_render_on_screen_is_fetched_once() -> None:
    """T107. Mutation: the key comparison removed from loadRender."""
    assert "if(S.render&&S.renderKey===key){renderViewer();syncInspector();return;}" in JS["viewer"]


def test_nothing_on_the_page_speaks_of_its_reader_as_he() -> None:
    """Ruling 34. Mutation: 'his words' back in a label. Comments and the state names of the records are left out."""
    for name, text in JS.items():
        code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("//"))
        assert not re.findall(r"\bhis (?:words|note|word)\b(?!')", re.sub(r"ungraded\(? by his word", "", code)), name


# ---------------------------------------------------------------- the fix round of 2026-12-26 (c_critique_final.md)


def entry_keys(src: str) -> set[str]:
    """The keys of every object a script merges into a flow's entry: the names at depth one of the literal's braces,
    strings and templates skipped."""
    keys: set[str] = set(re.findall(r"flowEntry\('\w+'\)\.(\w+)=", src))
    for m in re.finditer(r"Object\.assign\(flowEntry\('\w+'\),\{", src):
        i, depth, quote, start = m.end(), 1, "", True
        while depth:
            c = src[i]
            if quote:
                if c == "\\":
                    i += 1
                elif c == quote:
                    quote = ""
            elif c in "'\"`":
                quote = c
            elif src.startswith("//", i):
                i = src.index("\n", i)
                continue
            elif c in "{[(":
                depth += 1
            elif c in "}])":
                depth -= 1
            elif c == "," and depth == 1:
                start = True
                i += 1
                continue
            elif start and (k := re.match(r"\s*(\w+):", src[i:])):
                keys.add(k.group(1))
            if c.strip():
                start = False
            i += 1
    return keys


def test_the_comment_above_flow_ui_names_every_key_of_an_entry() -> None:
    """The main thread's ruling of 2026-12-26 (backlog T158). Mutation: a key taken out of the comment, or one added to
    a flow's entry alone, turns this red."""
    keys = set().union(*(entry_keys(t) for t in JS.values()))
    assert {"panels", "next", "stands", "runIds", "over", "side", "numbers", "shows", "graph"} <= keys, sorted(keys)
    comment = JS["core"].split("// FLOW_UI:")[1].split("const FLOW_UI={}")[0]
    assert sorted(k for k in keys if not re.search(rf"\b{k}\b", comment)) == []


def test_a_grade_form_never_saves_what_it_does_not_show() -> None:
    """Defect 1. Mutation: `data-own` off one of the director's grade fields (the redraw then puts the empty boxes back
    over the seeded picks), the check for an untouched form dropped, or a box's `prop` out of the form's key."""
    d = JS["director"]
    fields = re.findall(r'<(?:input type="checkbox"|textarea|select) class="(dg\w+)"( data-own)?', d)
    assert {n for n, _ in fields} == {"dgProp", "dgOk", "dgNote", "dgBest", "dgText"} and all(own for _, own in fields)
    assert "if(!g.touched){" in d and "Filled in from round " in d
    assert "!('own' in el.dataset)" in JS["panels"] and "d.prop" in JS["panels"].split("function formFields")[0]
    assert "best render first" in JS["pair"] and "c==='none'?' checked'" not in JS["pair"]


def test_one_name_for_each_match() -> None:
    """Finding 12. Mutation: a second name for a match back in the settings, the bar or a clip's row."""
    src = "\n".join(ln for ln in JS["align"].splitlines() if not ln.lstrip().startswith("//"))
    for old in ("re-shot'", "Just similar", "strict fit", "loose fit", "match them loosely", "fit on its surface"):
        assert old not in src, old
    assert all(n in src for n in ("'strict match'", "'loose match'", "'surface fit'"))


def test_the_bar_says_what_a_narrow_fit_rests_on_and_the_review_has_a_no() -> None:
    """Findings 3 and 4, as the main thread ruled. Mutation: the narrow row dropped (the bar then says "They line up" of
    points in one strip), a sentence that calls the fit wrong, or the way out of the review dropped."""
    row = JS["align"].split("key:'al:narrow:'")[1].split("return ")[0]
    assert "'check the rest'" in row and "passed its bar on points in one part of the picture" in row
    assert not re.search(r"wrong|bad:true", row)
    assert JS["align"].index("al:narrow") < JS["align"].index("say:'They line up.'")
    assert JS["align"].count("alNoMatchAct(v)") == 4  # its definition and the three rows of the review
    ways = JS["align"].split("function alNoMatch(v)")[1].split("\nfunction ")[0]
    assert all(w in ways for w in ("alTry(v,'loose')", "alSurface(v)", "alByHand"))


def test_what_the_browser_keeps_and_how_it_is_forgotten() -> None:
    """The ruling on review F5: five keys, and one control clears the typed paths and the "go on" answers. Mutation: a
    sixth key kept without a word, or one of the two left out of "forget these"."""
    code = "\n".join(JS.values())
    kept = set(re.findall(r"localStorage\.(?:get|set)Item\('(\w+)'", code))
    assert kept == {"studio_goon", "studio_recent", "studio_job", "studio_view"}
    assert set(re.findall(r"sessionStorage\.(?:get|set)Item\('(\w+)'", code)) == {"studio_open"}
    assert "['studio_recent','studio_goon'].forEach(k=>localStorage.removeItem(k))" in JS["home"]
    assert 'id="forget"' in (WEB / "index.html").read_text()


def test_a_new_tab_opens_the_last_job_and_a_saved_plan_its_editor() -> None:
    """The two rulings on where a visit starts. Mutation: the boot reading this tab's own memory alone, or the plan
    panel without its call."""
    assert "||{id:localStorage.getItem('studio_job')}" in JS["boot"]
    assert "peFor(S.view.job.id);peOpenSaved();" in JS["plan"]


def test_a_round_is_left_ungraded_only_after_a_question() -> None:
    """Finding 20. Mutation: a form's button wired to the request itself."""
    assert "askSkip(R,+b.dataset.round)" in JS["panels"]
    assert not re.search(r"on\(skip", JS["panels"]) and JS["panels"].count("R.skip(n)") == 1


def test_every_way_to_ask_for_a_second_look_starts_it_at_once() -> None:
    """The order of 2026-12-27: one press writes the request and starts the run, in all four flows, from the form and
    from the bar. Mutation: one flow's `ask` back on the bare request, the start left out of askLook, or the bar's
    button back to a way into the form."""
    asks = {n: JS[n].count("askLook({") for n in ("panels", "pair", "align")}
    assert asks == {"panels": 1, "pair": 1, "align": 1} and "ask:()=>LOOP_REVIEW.ask()" in JS["director"]
    assert "sendReview('/requests/skeptic'" not in "".join(t for n, t in JS.items() if n != "look")
    ask = JS["look"].split("async function askLook(body)")[1].split("\nfunction ")[0]
    assert "return startLook(lookId(q),jid);" in ask and "/stages/look/run" in ask
    assert "run:off?()=>goStage('skeptic',brief):run" in JS["look"]
    assert "lookAct(v,empty?'ask again':'ask for a second look',R.hints.ask,R.ask,R.brief)" in JS["next"]
    assert "lookAct(v,'ask for a second look','control.align_skeptic',alAsk,'#alSkBrief')" in JS["align"]


def test_an_open_request_can_be_started_from_its_own_row() -> None:
    """The bar speaks first of a round that waits for its grade, so it hides the start and the retry of a look (the
    owner's own job of 2026-12-27 stood so). Mutation: the button left out of the requests' list, or its press."""
    assert "data-look=" in JS["look"].split("function lookRequests(v)")[1].split("\n$('#panel')")[0]
    assert "busy(b,()=>startLook(b.dataset.look,S.jid))" in JS["look"]


def test_without_a_run_the_page_asks_for_a_session_and_says_why() -> None:
    """No program, or a studio started before the page was written: the old sentence with the reason. Mutation: the
    view read without its guard (an older server's page then breaks on every job), or the reason dropped."""
    look = JS["look"]
    assert "return lookStage()&&v.look?v.look.off:'This page is newer than the studio that serves it" in look
    assert "((S.reg||{}).shared||{}).look" in look and "(v.look||{}).runs||[]" in look
    assert not [n for n, t in JS.items() if n != "look" and re.search(r"\b(?:v|S\.view)\.look\b", t)]
    assert "' comes back here. '+off" in look and "'The request is written. '+off+' '+ANSWER_SAY" in look
    assert 'say "answer the studio\\\'s requests"' in JS["panels"]


def test_the_transcript_grows_beside_the_form_without_drawing_it_again() -> None:
    """Mutation: the transcript drawn by renderPanel, the age of a waiting request back in what a redraw depends on, or
    a change that came while he typed marked as drawn (the verdict then never shows)."""
    assert "headers:{Range:'bytes='+L.at+'-'}" in JS["look"] and "renderPanel" not in JS["look"]
    strip = JS["strip"]
    assert "JUDGE.map(n=>ageless(v,stageOf(n)))" in strip and "renderNext();drawLook();" in strip
    assert "!typing($('#panel')))){renderPanel();S.sig=sig;}" in strip and "\n S.sig=sig;" not in strip
    assert "||!!lookLive(v);schedulePoll(" in strip  # one poll a second while Claude works


def test_a_hint_is_titled_with_the_controls_words() -> None:
    """Finding 16. Mutation: the key back as the title, or the source shown without a press on the "?"."""
    core = JS["core"]
    assert "esc(hintTitle(btn,key))" in core and core.count("if(full)html+=hintSource(key,h)") == 1
    assert "showHint(b,true)" in core and "e.key==='Alt'&&hintAt" in core
