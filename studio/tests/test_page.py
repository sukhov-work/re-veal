"""The page's source read as text (no test runs JavaScript): what the structure of 2026-12-26 promises and a later
edit could drop without an id going missing. Each assertion names the mutation that turns it red."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from reveal_studio.registry.affects import ITEM_KINDS
from reveal_studio.registry.flows import ALL_FLOWS
from reveal_studio.registry.hints import HINTS as PLAN_HINTS
from reveal_studio.registry.hints_editor import HINTS as EDITOR_HINTS
from reveal_studio.registry.hints_marks import HINTS as MARKS_HINTS
from reveal_studio.registry.schema import PLAN_SCHEMA
from reveal_studio.server.routes_preview import WAITS

HERE = Path(__file__).resolve().parent
WEB = next(p for p in (HERE.parent / "src" / "reveal_studio" / "web", HERE / "web") if p.is_dir())
JS = {p.stem: p.read_text() for p in (WEB / "js").glob("*.js")}


def groups_of(flow: str) -> list[tuple[str, list[str]]]:
    """The groups a flow registers on the page: the first `groups:[…]` in the script that names the flow's entry."""
    src = JS["next"] if flow == "loop" else JS[flow]
    m = re.search(r"groups:(\[\[.*?\]\]\])", src)
    assert m, f"{flow} registers no groups"
    return [(g[0], g[1]) for g in json.loads(m.group(1).replace("'", '"'))]


@pytest.mark.parametrize("flow", ["loop", "pair", "director", "align", "sequence"])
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
    want = {"next": 1, "look": 2, "pair": 1, "director": 1, "align": 1, "sequence": 1}
    assert {n: c for n, c in found.items() if c} == want
    assert (WEB / "index.html").read_text().count("btn primary") == 2


def test_the_directors_tab_takes_the_amber_button_from_the_bar() -> None:
    """While the tab is open it holds the one amber button: "apply and render a draft" on the first open proposal, else
    "direct it"; the bar's keeps its place and is drawn plain (the main thread's ruling, 2026-12-27). Mutation: both of
    the tab's buttons amber at once, a card of the Judge panel amber, or the rule out of look.css."""
    look = JS["look"]
    assert "&&!propsHere(v).some(p=>p.state==='open')" in body_of("look", "drawDirect")
    assert "propCard(p,edOn()&&p===open)" in look and look.count("propCard(p,false)") == 2
    css = (WEB / "css" / "look.css").read_text()
    assert "body:has(#inspector .btn.primary) #next .btn.primary{background:var(--raised)" in css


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
    sixth key kept without a word, or one of the two left out of "forget these". Since 2026-12-27 the view and the
    folded rail share `studio_screen`; the key before it, `studio_view`, is dropped and never read."""
    code = "\n".join(JS.values())
    kept = set(re.findall(r"localStorage\.(?:get|set)Item\('(\w+)'", code))
    assert kept == {"studio_goon", "studio_recent", "studio_job", "studio_screen"}
    assert "localStorage.removeItem('studio_view')" in JS["strip"]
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
    button back to a way into the words while a run can start."""
    asks = {n: JS[n].count("askLook({") for n in ("panels", "pair", "align")}
    assert asks == {"panels": 1, "pair": 1, "align": 1} and "ask:()=>LOOP_REVIEW.ask()" in JS["director"]
    assert "sendReview('/requests/skeptic'" not in "".join(t for n, t in JS.items() if n != "look")
    ask = JS["look"].split("async function askLook(body)")[1].split("\nfunction ")[0]
    assert "return startLook(lookId(q),jid);" in ask and "/stages/look/run" in ask
    assert "run:off?()=>goStage('skeptic',brief):run" in JS["look"]
    act = body_of("next", "directAct")
    assert "off?()=>goStage('skeptic',flowUI().review.brief):()=>{" in act and "return directIt();" in act
    assert "lookAct(v,'ask for a second look','control.align_skeptic',alAsk,'#alSkBrief')" in JS["align"]


def test_a_proposal_is_applied_with_one_press_and_shown_where_you_look() -> None:
    """The cards stand in the editor's tab and in the Judge panel, drawn by one function. Mutation: one of the two hosts
    dropped, a refused card without its reason, or a press that applies on a job the page has left."""
    look, act = JS["look"], body_of("look", "propApply")
    assert "data-props" in body_of("look", "lookTab") and "'<div data-props></div>'" in JS["panels"]
    assert "function edDirector(v){return lookTab(v,edBrief());}" in JS["editor"]
    assert "p.state==='open'?'':p.reason" in body_of("look", "propCard")
    assert "'/apply',{render})" in act and "if(S.jid!==jid)return got;" in act and "got.not_started" in act
    assert (
        "P.stamp===stamp" in look
        and "function drawLook(){followRounds();drawProps();propsLoad();return drawLog();}" in look
    )


def test_what_a_run_may_cost_stands_on_its_button_and_goes_with_the_press() -> None:
    """Decision 7: the caps he sees. Mutation: the amount left out of a button's words, or a press that sends none (the
    server's default then holds, whatever the button said)."""
    look, direct = JS["look"], body_of("look", "drawDirect")
    assert "direct it, '+lookUsd()+' at most" in direct
    assert "by itself: '+count(S.lookCaps.looks,'look')+', '+lookUsd()+' each at most" in direct
    assert "usd:S.lookCaps.usd" in body_of("look", "startLook") and "caps:{usd:S.lookCaps.usd}" in look
    assert "caps:{looks:S.lookCaps.looks,usd:S.lookCaps.usd}" in body_of("look", "improveIt")
    assert "/requests/plan" in body_of("look", "lookPlan")  # next.js calls it by this name (WAYS)
    assert "typeof words==='string'?words:" in body_of("look", "lookPlan") and "return lookPlan(words);" in look
    assert "(v.work||{}).looks||[]" in body_of("look", "lookNot")  # a preview or a part is no clip to judge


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


# ---------------------------------------------------------------- the editor (2026-12-27; the design note, section 7)


def body_of(script: str, name: str) -> str:
    """The source of one function, up to the next one that starts a line."""
    m = re.search(
        rf"^(?:async )?function {name}\(.*?(?=^(?:async )?function |^const |^let |\Z)", JS[script], re.M | re.S
    )
    assert m, f"{script}.js has no function {name}"
    return m.group(0)


def test_a_job_opens_in_the_editor_and_the_strip_stays_one_press_away() -> None:
    """Decision 1. Mutation: 'strip' back as the first view, or a button of the four left out of the page."""
    strip, html = JS["strip"], (WEB / "index.html").read_text()
    assert "const VIEW_MODES=['editor','strip','large','graph'];" in strip
    assert "view:VIEW_MODES.includes(m.view)?m.view:'editor'" in strip
    assert all(f'id="{b}"' in html for b in ("viewEditor", "viewStrip", "viewLarge", "viewGraph"))


def test_the_editor_holds_no_second_viewer_and_no_second_form() -> None:
    """The viewer, the plan's rows and the comparator are found by id, so a second copy answers in place of the first.
    Mutation: a #frameBox drawn by the editor itself, or renderPanel drawing the stage's panel under the picture."""
    editor = JS["editor"]
    assert "function renderPanel(){if(edOn()){edPanel();return;}" in JS["panels"] and "renderPanel=" not in editor
    assert 'id="frameBox"' not in editor + JS["timeline"] and 'id="plots"' not in editor + JS["timeline"]
    assert "peFields(" in editor and "settingsHTML(v" in editor and "dRows(rest,st" in editor
    assert "function peInput" not in editor and "function knobRow" not in editor


def test_every_step_is_the_editors_or_opens_in_the_strip() -> None:
    """Nothing is lost (decision 1): a step the editor does not hold leaves for the strip view. Mutation: the branch out
    of selectStage (the bar's "grade round 1" then draws the grades nowhere), or a stage misspelt in ED_TAKES."""
    m = re.search(r"const ED_TAKES=(\[[^\]]*\]);", JS["editor"])
    assert m
    takes = set(json.loads(m.group(1).replace("'", '"')))
    stages = {s["name"] for f in ALL_FLOWS.values() for s in f["stages"]}
    assert takes <= stages and {"render", "plan", "registration", "align", "review"} <= takes
    assert stages - takes >= {"page", "grades", "import"}
    assert "if(edOn()){if(edTakes(name)){edGo(name);return;}S.viewMode='strip';applyViewMode();}" in JS["strip"]


def test_every_edit_of_a_value_is_kept_in_the_jobs_folder() -> None:
    """Decision 3. Each place where a form changes a value calls workSync. Mutation: the call taken out of one of them
    (a reload then loses that edit)."""
    plan = JS["plan"]
    assert "PE.jsonErr='';peSoon();sqPost(()=>workSync());return true;}" in plan
    assert plan.count("setMsg('');workSync();peRender();}") == 2  # undo and redo
    assert (
        "K[k.key]=x;sqPost(()=>{const p=workKnob(v,s,k);" in JS["inspector"]
        and "workReset(v,s,b.dataset.reset)" in JS["inspector"]
    )
    assert "const kept=S.view&&S.view.job.flow==='director'?workSync():null;" in body_of("director", "dRedraw")
    assert JS["align"].count("const kept=workSync();") == 2 and JS["align"].count("workSync()") == 2
    assert "if(key)workSync();back();" in JS["viewer"]


def test_a_reload_reads_the_changes_and_an_older_server_is_named() -> None:
    """Mutation: the working state not read when a job opens, or a 404 of an older studio left without its sentence."""
    assert "applyViewMode(true);workLoad(v);" in JS["strip"]
    changes = JS["changes"]
    assert changes.count("e.message==='no such route'") == 2 and "kept in this tab only" in changes
    assert "edOn()" not in body_of("changes", "workDiff")  # the strip view's edits are kept too


def test_opening_a_director_job_changes_nothing() -> None:
    """The registry's empty concept is the plan's first, which the page always names (the drive of 2026-12-27: a job
    made by a chain opened with "1 change"). Mutation: the comparison without the plan's first concept."""
    assert "&&!(c.key==='concept'&&c.from===''&&c.to===first)" in body_of("changes", "workDirKnobs")
    render = next(s for s in ALL_FLOWS["director"]["stages"] if s["name"] == "render")
    assert next(k for k in render["knobs"] if k["key"] == "concept")["default"] == ""


def test_a_drag_posts_once_when_the_button_comes_up() -> None:
    """Mutation: a request sent while the pointer moves, or the model read again under a bar that is held."""
    down = body_of("timeline", "tlDown")
    move = down.split("b.onpointermove=ev=>{if(!live)")[1].split("const done=drop=>")[0]
    assert not re.search(r"api\(|tlSend|tlOp|workPost|tlLoad", move) and "tlPaint();" in move and "tlSay(" in move
    assert "if(!drop||!d){TL.drag=null;tlDraw();return;}tlDrop(d,it,ed);" in down
    assert "if(!v||TL.drag||TL.nudge)return;" in body_of("timeline", "tlLoad")


def test_a_clip_without_your_changes_says_so() -> None:
    """Mutation: the chip off the picture, the measure track at full strength, or the bar's row left to the flow."""
    assert "chip('changed since this render','info','chip.changed_since')" in body_of("timeline", "tlTags")
    assert "dim:tlStale()" in JS["timeline"] and "(edOn()?tlTags():'')" in JS["viewer"]
    row = body_of("next", "nextRow")
    assert "row=workRow(v,f?f(v,p):null)" in row and "chainRow(v,row)" in row
    assert "id:'workDiscard',label:'discard'" in body_of("changes", "workRow")


def test_the_editors_keys_are_in_the_keys_list() -> None:
    """Mutation: a key of the timeline with no row in the list, or a row whose key does nothing."""
    rows = JS["editor"].split("<h3>The editor</h3>")[1]
    keys = JS["timeline"].split("// The keys of the editor.")[1]
    for shown, code in (("[  ]", "e.key==='['"), ("Delete", "e.key==='Delete'"), ("⌘Z", "'KeyZ'"), ("Esc", "'Escape'")):
        assert shown in rows and code in keys, shown
    assert "['← →','the playhead" in rows
    assert 'id="scrub"' in JS["timeline"]  # boot.js steps frames only beside a #scrub


def test_a_run_chain_lists_its_steps_and_can_be_stopped() -> None:
    """Section 4. Mutation: the reason of a stopped chain dropped, or the open stage's runs offered beside "stop"."""
    row = body_of("changes", "chainRow")
    assert "'/chain/cancel'" in row and "plainReason(c.stopped)" in row
    assert 'id="nextSteps"' in (WEB / "index.html").read_text()
    assert "if(!S.ask&&!r.asks&&!r.quiet&&!(r.chain&&r.chain.state==='running'))own.forEach" in JS["next"]


def test_a_warning_without_a_path_is_a_chip() -> None:
    """Builder F1's rows {text, key} (decision 5). Mutation: the filter out of runWarnings ("undefined = undefined")."""
    assert "(all||[]).filter(w=>w.path)" in JS["plan"] and "filter(w=>!w.path&&w.text)" in JS["plan"]
    assert "runChips(r.warnings)" in JS["next"] and "insertAdjacentHTML('beforeend',' '+chips)" in JS["core"]


def test_every_hint_of_the_editor_has_a_control() -> None:
    """Mutation: a control renamed or dropped while its sentence stays in registry/hints_editor.py."""
    page = "\n".join(JS.values()) + (WEB / "index.html").read_text()
    assert [k for k in EDITOR_HINTS if k not in page] == []


# ---------------------------------------------------------------- the start screen and the first cut (2026-12-27)

FORMS = (WEB / "index.html").read_text().split('id="forms"')[1].split('class="muted homenote"')[0] + "".join(
    body_of(s, f) for s, f in (("pair", "pairFormHTML"), ("align", "alFormHTML"), ("director", "dNewJob"))
)


def test_no_form_has_a_field_for_a_path() -> None:
    """The owner's order of 2026-12-27 (backlog T179): "all file and folder picking should be done via files dialog
    modals , not by inserting raw paths in browser". The one typed field is pick.js's, where no program opens a dialog.
    Mutations: an <input> back in a form, or a body that reads a path out of a field."""
    assert set(re.findall(r'<input id="(\w+)"', FORMS)) == {"newSeq", "pairName", "alName"}  # a name each
    page = "\n".join(JS.values()) + (WEB / "index.html").read_text()
    assert not re.search(r'placeholder="[^"]*/', page)
    assert 'class="pick-typed"' in JS["pick"] and "if(S.noDialog){host.innerHTML=" in JS["pick"]
    assert page.count('pick-typed"') == 1 and not re.search(r"\b(?:folder|adopt|a|b)[:=]\$\('#\w+'\)\.value", page)
    for field in ("newFolder", "adoptRoot", "pairA", "pairB", "alA", "alB"):
        assert re.search(rf"\b{field}:\{{kind:'(?:photo|folder)',prompt:'prompt\.", JS["home"]), field
        assert f"pickedPath('{field}')" in page, field
    assert "drawPicked($(q),[],{kind:'photo',prompt" in JS["director"]  # the director's two fields draw their own


def test_the_plan_form_has_no_field_for_a_path() -> None:
    """`in`, the prep folder, is the one path of the plan's grammar, and the studio sets it on every render, so a typed
    value had no effect. The JSON tab keeps it. Mutations: the row back in the form, or the key out of the known ones
    too (it then comes back under "other keys")."""
    entries = [e for e in PLAN_SCHEMA if "repo-relative" in str(PLAN_HINTS[e["hint"]]["what"])]
    assert [e["path"] for e in entries] == ["in"]
    fields = body_of("plan", "peFields")
    assert "let h=es.filter(e=>e.path!=='in').map(e=>peRow(e,obj,ptr))" in fields
    assert "const known=new Set(es.map(e=>e.key));" in fields


def test_a_new_job_starts_its_first_cut_from_every_form() -> None:
    """One amber button per form. Mutations: the chain not started by makeJob, started on an adopted run folder, or a
    form's amber button with other words; the way to open a job with nothing running dropped."""
    make = body_of("home", "makeJob")
    assert "quiet||body.adopt?'':await startCut(r.id)" in make and make.index("startCut") < make.index("openJob")
    assert "/chain',{kind:'first_cut'}" in body_of("next", "startCut")
    page = FORMS
    assert page.count('data-hint="control.first_cut">make a first cut</button>') == 4
    assert page.count('data-hint="control.first_cut_open">only open it</button>') == 3


def test_a_stop_offers_its_ways_on_and_no_preset() -> None:
    """Two photos without shared geometry: the row under the stop would offer "render a 480 draft". Mutations: the
    flow's own act kept, the director's way without its price, or a way of runner/first_cut.py that the page does not
    know."""
    row = body_of("next", "cutRow")
    assert "!r.asks&&" in body_of("next", "barRow")
    # a run that failed names no way on: it stays a fault, with the bar's failed colour and "try again"
    assert row.count("asks:true") == 2 and "if(ways.length)return" in row and "{wide:true}" in row
    assert "act:ways.length&&!ways[0].off?ways[0]:cutAct('try it again')" in row
    assert "row.act" not in row.split("key:'cut:narrow:'")[0]
    ways = JS["next"].split("const WAYS={")[1].split("function hintWhat")[0]
    assert "label:wayDirect('let the director plan it')" in ways
    assert "+lookUsd()+' at most'" in body_of("next", "wayDirect")
    source = (HERE.parent / "src/reveal_studio/runner/first_cut.py").read_text()
    source += (HERE.parent / "src/reveal_studio/runner/choosers.py").read_text()
    named = set(re.findall(r'"(\w+)"', " ".join(re.findall(r"ways=\(([^)]*)\)", source))))
    assert named == {"marks", "director", "transition", "outline", "recipe"} == set(re.findall(r"^ (\w+):", ways, re.M))


def test_a_first_cut_does_not_skip_the_question_of_a_narrow_fit() -> None:
    """wall_2 on 2026-12-27: the strict match passed on points over 3 % of the picture, beside the painted subject, and
    the chain ran past the question. Mutations: the row dropped, asked of every fit, or one that calls the fit wrong."""
    row = body_of("next", "cutRow").split("key:'cut:narrow:'")
    assert "if(sum&&sum.narrow)return" in row[0] and "!alSubject(v)" in row[0] and "goneOn.includes('narrow:'" in row[0]
    assert "act:WAYS.outline(v),also:[row.act," in row[1] and not re.search(
        r"wrong|bad:true", row[1].split("filter(")[0]
    )


def test_the_bar_never_speaks_of_a_preview_or_a_part() -> None:
    """Asked by builder BW: a loop whose last run was one leg read "the draft jumps". Mutations: newestClip back in
    draftWaits or seamDraft, the looks left in `since`, or "keep this one" shut on a preview again."""
    assert "((S.view.work||{}).looks||[])" in JS["live"] and "(v.work||{}).looks||[]" in body_of("next", "ownClips")
    assert "newestClip(Object.assign({},v,{candidates:ownClips(v)}))" in body_of("next", "newestOwn")
    for name in ("draftWaits", "seamDraft"):
        assert "newestOwn(v)" in body_of("next", name) and "newestClip(" not in body_of("next", name)
    assert "own.filter(" in body_of("next", "seamDraft") and "dr===seamDraft(v)" in body_of("next", "loopNext")
    assert "const own=ownClips(v)," in body_of("next", "barClip")  # the clip on screen, and never a look at one setting
    assert "newestClip(v)" in body_of("next", "followRun")  # a part you asked for still opens when it is done
    keep = body_of("editor", "edKeep")  # one press keeps a preview too, and it is a take from then on (2026-12-27)
    assert "disabled" not in keep and "c.kept?" in keep and "((S.view.work||{}).looks||[])" in JS["live"]


def test_the_clip_of_a_first_cut_opens_when_it_is_made() -> None:
    """The drive of 2026-12-27: a loop's bar said "play it" over the lined-up stills. Mutation: the stage left where it
    stood, or the clip looked for before the chain has ended."""
    follow = body_of("next", "followCut")
    assert "c.state==='running')return;" in follow and "stage:'render',cand:" in follow
    assert "function followRun(v){followCut(v);" in JS["next"] and "S.cutJob=S.view.job.id" in body_of(
        "next", "renderNext"
    )


def test_the_recipe_stands_in_the_bar_with_its_reason() -> None:
    """Mutations: the numbers or his grade left out of the line, a chip that changes something without a request, or the
    choice read once and kept after a run."""
    draw = body_of("next", "drawRecipe")
    assert "esc(n.title)" in draw and "esc(fitWords(n))" in draw and "esc(n.says)" in draw and "n.caution" in draw
    assert 'id="nextRecipe"' in (WEB / "index.html").read_text()
    assert "v.candidates.length" in body_of("next", "choiceKey") and "c.id+c.state" in body_of("next", "choiceKey")
    take = body_of("next", "takeTechnique")
    assert "target:'technique'" in take and "/work/changes" in take and "openJob(t.job)" in take


def test_one_scene_holds_the_jobs_of_every_flow() -> None:
    """A change of technique opens a job of another flow on the same photos. Mutation: the flow back in the group's key
    (the two jobs then stand under two scenes), or the newest job of a flow hidden behind "earlier jobs"."""
    group = body_of("rail", "jobGroups")
    assert "const k=j.seq;" in group and "g.tops.some(x=>x.flow===j.flow)&&!j.kept?g.rest:g.tops" in group
    assert "g.tops.map(jobRow)" in JS["rail"]


# ---------------------------------------------------------------- painting marks (2026-12-27)


def test_the_painting_tools_are_mounted_in_the_editor() -> None:
    """marks.js draws nothing until another script calls it. Mutation: one of these calls dropped by a later edit: the
    tools then stay over another job's picture, the list of marks never shows, the painted frame stands still under a
    moving playhead, or an outline is drawn over the hidden viewer."""
    editor, html = JS["editor"], (WEB / "index.html").read_text()
    assert "function edSide(){mkSync();" in editor and "function edProps(v){if(mkOn())return mkProps();" in editor
    assert "function edWireProps(v,ins){if(mkOn()){mkWire(ins);return;}" in editor
    assert "if(it.kind==='painted')return mkPainted(it);" in body_of("editor", "edMark")
    assert "if(edOn()){tlHead();mkFrame();}" in body_of("viewer", "showFrame")
    assert "(o&&o.stack)||'#cmpStack'" in body_of("draw", "drawOver")
    assert 'id="mkOpen"' in html and 'id="mkWrap"' in html


def test_painting_is_off_until_it_is_asked_for() -> None:
    """Mutation: the mode on at load, or another view of the job left with the painting row in its bar."""
    marks = JS["marks"]
    assert "const MK={on:false,jid:null};" in marks and marks.count("MK.on=true") == 1
    assert "function mkOn(){return MK.on&&edOn()&&S.view.job.id===MK.jid;}" in marks
    assert "querySelector('.viewtoggle').addEventListener('click',()=>{if(mkOn())mkLeave();},true)" in marks


def test_a_stroke_goes_out_in_the_photos_own_pixels_one_after_the_other() -> None:
    """Mutation: the size left out of the body (points of the picture on screen then pass for the photo's), a point
    taken from the page instead of the photo's box, a second request sent while one is out (two strokes of one colour
    then make two marks and the second is refused), or a stroke on a frame without its meaning."""
    marks = JS["marks"]
    assert "{size:q.size,tool:q.tool}" in body_of("marks", "mkPost")
    assert "p.size[0]" in body_of("marks", "mkPoint") and "getBoundingClientRect" in body_of("marks", "mkPoint")
    assert "if(MK.busy)return;" in body_of("marks", "mkPump")
    for name in ("mkPump", "mkErase", "mkUndo", "mkEdit"):
        assert "mkTurn(" in body_of("marks", name), name
    assert "if(q.on.kind!=='photo')return 'look here';" in marks


def test_what_a_stroke_takes_is_a_choice_and_is_said() -> None:
    """The integrator's cabinet: the default took the whole building. Mutation: one of the three choices dropped, the
    last mark not made again by the new one, or the share left out of the answer."""
    takes = re.search(r"const MK_TAKES=(.*);", JS["marks"])
    assert takes and re.findall(r"\['(\w+)','([^']+)'", takes.group(1)) == [
        ("auto", "the thing"),
        ("grabcut", "near the stroke"),
        ("exact", "only the paint"),
    ]
    assert "redo:m.id" in body_of("marks", "mkTake") and "engine:q.take" in body_of("marks", "mkPost")
    took = body_of("marks", "mkTook")
    assert "share:mkPct(m.area_share)" in took and "mkT('large')" in took and "mkT('fix')" in took


def test_an_undo_keeps_the_marks_id() -> None:
    """The id is the thing's number in a director's layer table. Mutation: the undo of a second stroke written as a
    removal and a new mark."""
    undo = body_of("marks", "mkUndo")
    assert "u.kind==='add')got=m&&await api(mkUrl(),{mark:m.id,drop_last:true" in undo


def test_the_marks_reach_the_settings_through_the_one_path() -> None:
    """Mutation: the page writing the settings itself, the outline of a before and after left out, or an edit under way
    not sent before."""
    use = body_of("marks", "mkUse")
    assert "await workSync(v)" in use and "'/work/changes',{changes:s.changes,by:'marks'}" in use
    assert use.index("'/annotations'") < use.index("'/work/changes'")  # the contract's order (jobs/marks_changes.py)
    direct = body_of("marks", "mkDirect")
    assert "{target:'technique',to:{flow:'director'}}" in direct and "'plan_from_marks'" in direct
    assert "MK.bar.undecided?WAYS.director(v)" in body_of("marks", "mkBarRow")  # no dead end when no rule fits


def test_the_painting_keys_are_in_the_keys_list() -> None:
    """Mutation: a key without its row, or the listener on the document, where the timeline trims a bar by [ and ]
    first."""
    marks = JS["marks"]
    rows = marks.split("<h3>Painting marks</h3>")[1]
    for shown in ("['B',", "['N',", "['V',", "['E',", "['1 – 8',", "['[  ]',", "['⌘Z',", "['Enter',", "['Esc',"):
        assert shown in rows, shown
    assert "const MK_KEYS={b:'brush',n:'not',v:'click',e:'erase'," in marks
    assert "window.addEventListener('keydown',e=>{" in marks and "document.addEventListener('keydown'" not in marks


def test_every_hint_of_the_painting_tools_has_a_control() -> None:
    """Mutation: a control renamed or dropped while its sentence stays in registry/hints_marks.py."""
    mine = [k for k in MARKS_HINTS if k.startswith(("control.", "region.", "chip."))]
    page = JS["marks"] + (WEB / "index.html").read_text()
    assert len(mine) > 20 and [k for k in mine if k not in page] == []


# ---------------------------------------------------------------- the previews and the pace of a leg (2026-12-27)


def test_a_change_that_was_kept_asks_for_one_look_at_a_time() -> None:
    """Mutation: the call taken out of workPost (a setting shows nothing until he renders), a look started beside the
    one that runs, or a change that never started left in the queue behind a newer one."""
    post = body_of("changes", "workPost")
    assert "workTake(jid,got);if(!o.quiet)pvAsk(o.undo?[]:cs);" in post
    assert "pvAsk([]);return true;" in body_of("changes", "workDrop")
    go, ask = body_of("live", "pvGo"), body_of("live", "pvAsk")
    assert "if(!q||PV.busy)return;PV.next=null;" in go and "if(W.busy||W.again){PV.next=q;" in go
    assert "PV.next={jid:S.jid,rows};" in ask and "clearTimeout(PV.timer);PV.timer=setTimeout(pvGo,PV_WAIT);" in ask
    assert "api(" not in ask  # nothing is asked before the wait is over


def test_a_reason_to_wait_is_said_in_the_registrys_words() -> None:
    """Mutation: a reason the server gives left out of the page's list (the tab then says nothing)."""
    m = re.search(r"const PV_SAYS=\{([^}]*)\};", JS["live"])
    assert m
    said = dict(x.replace("'", "").split(":") for x in m.group(1).split(","))
    assert set(said) == set(WAITS) and all(k in EDITOR_HINTS for k in said.values())


def test_a_loops_plan_is_a_setting_of_the_editor() -> None:
    """The list moved nothing on the timeline, and a reload lost the choice. Mutation: the branch out of the field's
    change, or the choice kept as a tab's knob in the strip view too, whose next render takes it."""
    assert "if(workPlanRef(v,s,k)!==null){sqPost(()=>workPlanSet(v,x));return;}K[k.key]=x;" in body_of(
        "inspector", "wireKnobs"
    )
    assert "edOn()&&workOn(v.job.id)" in body_of("changes", "workPlanRef")
    assert "key:'plan'" in body_of("changes", "workPlanSet")


def test_a_refusal_without_a_present_value_is_not_tried_again() -> None:
    """Another plan is refused while changes of this one wait; the second try answered "is … now, not null". Mutation:
    the check for `present` out of workPost."""
    assert body_of("changes", "workPost").count("r.code===409&&'present' in r") == 2


def test_the_right_panel_follows_a_list_that_was_answered() -> None:
    """A list keeps the focus after its answer, and the panel stood still until it lost it. Mutation: every list that
    holds the focus counted as open, or Cmd-Z left to a list, which has nothing to undo."""
    assert "return a.matches('select')?a===pickOpen:a.value!==a.defaultValue;" in body_of("changes", "insBusy")
    assert "if(field&&!t.matches('select')&&" in JS["timeline"]


def test_a_chosen_point_is_let_go_when_the_points_change() -> None:
    """After Cmd-Z the number named another point, and Delete took that one. Mutation: the comparison out of tlLoad; or
    the double press on an ease left without a preview, though the pace moves a little."""
    assert "if(TL.cpts!==pts&&!TL.bend)TL.cp=null;TL.cpts=pts;" in body_of("timeline", "tlLoad")
    assert "tlBendSend(it,ps,!!it.curve.points);" in body_of("timeline", "tlBendAdd")


def test_a_look_shows_its_own_frames() -> None:
    """With source A left on a still, a leg that played alone showed that still. Mutation: pvState back to a reset on a
    comparison alone, or "single" leaving the source that was chosen for one."""
    assert "else Object.assign(st,{cmp:'single',a:'frame'," in body_of("live", "pvState")
    assert "if(edOn()&&st.cmp==='single'&&vhost()==='render')st.a='frame';" in body_of("viewer", "wireViewer")


def test_a_late_answer_draws_nothing_between_two_jobs() -> None:
    """Between a press on another job and its answer the view is the old job's and no step is open: 21 exceptions in 80
    fast switches. Mutation: the guard out of edSide, or behind its first drawing."""
    side = body_of("editor", "edSide")
    guard = "if(S.view.job.id!==S.jid||!S.stage)return;"
    assert guard in side and side.index(guard) < side.index("ins.innerHTML=")


def test_a_whole_plan_or_list_is_said_in_words() -> None:
    """A recipe stores one change of the whole plan (`path` ""). Mutation: the branch out of workWords (the list then
    prints the plan's JSON), or a list that was absent before left to the JSON."""
    words = body_of("changes", "workWords")
    assert r"if(/^\/(timeline|effects)$/.test(c.path))return workList(c);" in words
    assert "if(!c.path)return workWhole(c);" in words and "from the recipe" in body_of("changes", "workWhole")
    assert "a=c.from||[],b=c.to||[]" in body_of("changes", "workList")


def test_a_job_never_opens_on_a_preview() -> None:
    """A preview and a part are looks, not clips he asked for. Mutation: the filter out of showNewest, or a look drawn
    as a take in the row under the picture."""
    newest = body_of("panels", "showNewest")
    assert "own=v.candidates.filter(c=>!pvLook(c))" in newest and "c.kind+':'+c.name===on" in newest
    assert "(pvLook(c)?' look':'')" in body_of("editor", "tkDraw")
    assert "pvLook(c)?'preview':" in body_of("editor", "tkKind")
    assert "preview" not in re.sub(r"//.*", "", body_of("live", "pvLook"))  # told by the job's view, never by a name


def test_the_value_before_a_change_is_the_bases_own() -> None:
    """The last run may be a preview, which holds the change already. Mutation: knobBase back on `latest_knobs` alone
    (the row then reads "was 2.6" beside 2.6)."""
    base = body_of("inspector", "knobBase")
    assert "return c?c.from:e;" in base and base.index("workEff(") < base.index("s.latest_knobs")


def test_the_page_makes_up_no_name_for_a_run() -> None:
    """The integrator's row 6: a draft of a changed plan got the old plan's name. Mutation: renderName or dTagFor back
    in workStart."""
    start = body_of("changes", "workStart")
    assert "renderName(" not in start and "dTagFor(" not in start and "if(!o.name)delete o.name;" in start


def test_a_concept_there_and_back_leaves_no_change() -> None:
    """The integrator's row 7. Mutation: the present concept's id posted where the base holds the empty text."""
    assert "key==='concept'&&was===''&&now[key]===first?'':now[key]" in body_of("changes", "workDirKnobs")


def test_a_chain_that_ends_well_says_why() -> None:
    """The integrator's row 8. Mutation: the row for a done chain back behind the flow's own."""
    row = body_of("changes", "chainRow")
    assert row.index("c.state==='done'&&c.stopped") < row.index("if(c.state==='done'||")


def test_a_point_of_the_pace_comes_before_the_bar() -> None:
    """Mutation: the press on a point read after the ends of the bar (it then retimes the leg), Delete taking the leg
    away while a point is chosen, or one point posted in place of the whole list."""
    down = body_of("timeline", "tlDown")
    assert down.index("tlPointAt(b,it,e)") < down.index("const end=x>r.width-TL_GRAB")
    keys = JS["timeline"].split("// The keys of the editor.")[1]
    assert keys.index("tlBendCut(it)") < keys.index("tlOp('remove',it.id)")
    assert "{to:ps.slice(1,-1)}" in body_of("timeline", "tlBendSend") and "{to:null}" in body_of("timeline", "tlEase")
    assert not re.search(r"api\(|tlSend|workPost", body_of("timeline", "tlBendDown").split("const done=")[0])


def test_every_setting_says_what_it_acts_on() -> None:
    """A place is named only where it is less than the whole clip: "the whole clip" stood 13 times on one screen (the
    critique, 7). A setting that cannot act says why there (ruling 6). Mutations: the call out of the properties, a kind
    of bar misspelt in the page's words, "the whole clip" back beside a setting, or the server's reason not read."""
    assert "edActsOn(ins);" in body_of("editor", "edWireProps")
    m = re.search(r"const ED_ON=\{([^}]*)\};", JS["editor"])
    assert m
    kinds = {x.split(":")[0] for x in m.group(1).split(",")}
    assert kinds <= set(ITEM_KINDS) and {"leg", "chain", "effect"} == kinds
    assert "the whole clip" not in body_of("editor", "edActWord")
    assert "a.acts.ok===false" in body_of("editor", "edActs") and "classList.add('idle')" in body_of(
        "editor", "edActsOn"
    )


# ---------------------------------------------------------------- the fix round of the editor (2026-12-27, evening)


def test_a_mark_is_known_by_the_clips_own_frame() -> None:
    """The drive's F1: with a length change waiting, a note and a removal went to another frame. Mutation: one of the
    callers back on the mark's place on the timeline (`tlFrameAt(it.a+.5)`)."""
    assert "tlFrameAt(it.a" not in JS["editor"] + JS["marks"]
    assert JS["timeline"].count("tlFrameAt(i.a+.5)") == 1  # tlFrameOf's own
    assert JS["editor"].count("tlFrameOf(it)") == 3  # the head, the note, "take it off"
    keys = JS["timeline"].split("// The keys of the editor.")[1]
    assert "tlGo(tlFrameOf(it));tlMark();" in keys and "tlFrameOf(i)===f" in body_of("timeline", "tlMark")


def test_a_preview_takes_no_mark() -> None:
    """The drive's F2: the preview leaves, and the mark with it. Mutation: the check out of tlMark (the key M then marks
    it), or the painting tools let loose on a preview's frame."""
    mark = body_of("timeline", "tlMark")
    assert mark.index("if(pvLook(c)){") < mark.index("/frames/mark")
    assert "!pvLook(S.cand)" in body_of("marks", "mkClip")


def test_a_step_that_cannot_go_is_refused_in_words() -> None:
    """The drive's F9: the server refuses a leg from a still to itself. Mutation: Delete asked only where the model says
    that a step may go (it then does nothing, without a word)."""
    assert "((it.edit||{}).remove||tlCanAsk(it))" in JS["timeline"]
    assert "e.remove||tlCanAsk(it)" in body_of("timeline", "tlOps")


def test_no_setting_is_labelled_by_the_scripts_key() -> None:
    """Ruling 5: the name of registry/called.py stands on the page, the key in the hint and behind Option. Mutation: a
    row that prints its key, or the list of unsaved changes back on `c.key`."""
    row, plan = body_of("inspector", "knobRow"), JS["plan"]
    assert "saidKey(s.name+'.'+k.key,k.key)+'</label>" in row and "esc(k.key)+'</label>" not in row
    assert plan.count("saidKey(e.path,e.key)") == 3 and ">'+esc(e.key)+'" not in plan
    assert "calledOf((r.querySelector('.hint')" in body_of("editor", "edTidySet")
    words = body_of("changes", "workWords")
    assert "calledOf(c.stage+'.'+c.key)||what" in words and "workSetHint(c.key)" in words
    assert "workPlanWord(eff,c.path)" in words
    assert "S.reg||{}).called" in body_of("core", "calledOf") and "loop_seq.py" not in body_of("plan", "peDef")


def test_a_preview_that_changed_nothing_says_so() -> None:
    """Ruling 6. Mutation: the bar's row for an equal clip dropped (it then offers the full size of nothing), or its
    amber button back on a render."""
    row = body_of("changes", "workRow").split("if(pvHolds()&&pvSame())")[1].split("if(pvHolds())return")[0]
    assert "edSay('preview.same')" in row and "act:{id:'workLast'" in row
    assert "c.same===true" in body_of("live", "pvSame")


def test_a_new_clip_plays_once_and_the_picture_stays() -> None:
    """The critique, 8 and 9. Mutations: the clip left on its first frame, a second pass, the picture's box built anew
    for a preview (it shrinks until the new frame has loaded), or the preview's line back in the row over it."""
    assert "if(fresh&&!S.quiet)playNew();" in body_of("viewer", "loadRender")
    once = body_of("viewer", "playOnce")
    assert "if(i>=n-1){S.onStop=null;stopPlay();done();return;}" in once and "%n" not in once
    assert "vstate().ab='A'" in body_of("live", "pvPlay") and "was.fps" in body_of("live", "pvPlay")
    view = body_of("viewer", "renderViewer")
    assert "if(box&&w.querySelector(':scope>.ed-cmp')){" in view and "if(h!==undefined)w.innerHTML=h;" in view
    assert "(pv||st.cmp==='single'&&axis?'':ctl)" in view
    css = (WEB / "css" / "editor.css").read_text()
    assert ".editor #msg{position:absolute" in css and ".ed-over{position:absolute" in css
    # the recipe's line leaves the bar with the first clip, and each panel with nothing chosen has its place
    assert "hasclip #next>#nextRecipe{display:none}" in css and body_of("editor", "edWhole").count("edRecipe(v)") == 3


def test_the_takes_are_pictures_and_the_kept_one_has_its_star() -> None:
    """Ruling 9 and the critique, 10. Mutation: the list of names back over the picture, a take without its picture, or
    the star left out."""
    row = body_of("editor", "tkDraw")
    assert (
        "<img src=" in row
        and '(c.kept?\'<span class="tk-star"' in row
        and "tkWords(c)" in row
        and "edClip" not in JS["viewer"]
    )
    assert "c.what.join(', ')" in body_of("editor", "tkWords")
    assert 'id="edTakes"' in (WEB / "index.html").read_text()


def test_a_bar_is_filled_with_the_clips_frames() -> None:
    """The critique, 12, 23 and 17. Mutations: the frames taken from the plan's numbers while a change waits, all of
    them fetched at once, or a red line for a bar that nothing crossed."""
    film = body_of("timeline", "tlFilm")
    assert "r.frame_url+tlFrameAt(" in film and 'loading="lazy"' in film and "TL_FILM" in film
    assert "(l.past?' past':'')" in body_of("timeline", "tlSeries")
    css = (WEB / "css" / "timeline.css").read_text()
    assert (
        ".tl-it.transition.tail::after{opacity:1}" in css and ".tl-lane.measure .bar.past{stroke:var(--failed)}" in css
    )


def test_a_region_far_larger_than_its_stroke_is_answered_first() -> None:
    """The critique, 15. Mutation: the amber button left on, or the way back to the stroke left out of the line."""
    row = body_of("marks", "mkBarRow")
    assert row.index("if(MK.big&&any") < row.index("const act=!any?") and "{off:mkT('big_why')}" in row
    assert 'data-mk="near"' in body_of("marks", "mkSay")
    assert "near:()=>mkTake('grabcut')" in JS["marks"] and "off:dead" in row
    assert "MK.say=null;MK.big=null;" in body_of("marks", "mkOpen")  # the question goes with the line that answers it


def test_no_hint_opens_right_after_a_press_or_over_the_tools() -> None:
    """The critique, 21. Mutations: the wait of 2 s dropped, a hint for a control drawn under a pointer that stands
    still, or a hint set right under a button that stands over another row of tools."""
    core = JS["core"]
    assert "Date.now()-pressedT<2000" in body_of("core", "hintOff") and core.count("hintOff(") == 3
    assert "still.x===e.clientX" in body_of("core", "hintOff")
    assert "btn.closest('.mk-bar,.ed-cmp,.tl-bar,#nextActs,.ed-tabs,.takes')" in body_of("core", "showHint")


def test_the_points_of_the_pace_have_their_keys() -> None:
    """Follow-up 19. Mutations: the points back inside the bar's button (Tab never reaches them), or the arrows of a
    point left to the playhead."""
    assert '<button class="tl-cp" data-cp="' in body_of("timeline", "tlCps") and "tl-cp" not in body_of(
        "timeline", "tlCurveHTML"
    )
    keys = JS["timeline"].split("// The keys of the editor.")[1]
    assert "tlBendKey(+cp.dataset.cp,way[0],way[1],e.shiftKey)" in keys and keys.index("tlBendKey(") < keys.index(
        "if(on&&e.key===' ')"
    )
    assert "['Tab','from the chosen leg to the points of its pace" in JS["editor"]


# ---------------------------------------------------------------- the sequence flow (2026-12-27)


def test_a_sequence_starts_from_files_he_picks_and_shows_their_order() -> None:
    """Mutation: the dialog that takes one file, a field for a path, or the list of names left out."""
    sq = JS["sequence"]
    pick = sq.split("PICKS.sqFiles=")[1].split(";")[0]
    assert "kind:'photo_or_clip',multiple:true" in pick and "after:sqPicked" in pick
    form = body_of("sequence", "sqFormHTML")
    assert "pickField('sqFiles'" in form and 'id="sqList"' in form and form.count("<input") == 1  # the name alone
    assert "o.multiple?r:[r[i]]" in JS["home"]  # "used before" fills in every file again


def test_both_presses_of_a_sequence_start_its_chain() -> None:
    """A bare render would join what is there. Mutation: either press sent to `work/render`."""
    acts = body_of("sequence", "sqActs")
    assert "sqMake('first_cut')" in acts and "sqMake('full')" in acts and "startRun(" not in JS["sequence"]
    assert "'/chain',{kind}" in body_of("sequence", "sqMake") and "await workSync();" in body_of("sequence", "sqMake")
    assert "'pair','director','sequence'].includes(v.job.flow)" in body_of("changes", "workRow")


def test_a_joint_leads_to_its_job_and_that_job_back() -> None:
    """Mutation: the way back drawn for every job, or a joint's job left in the rail."""
    assert 'id="sqBack"' in (WEB / "index.html").read_text() and "b.hidden=!of" in body_of("sequence", "sqHead")
    assert "sqHead(v);" in body_of("strip", "openJob") and "goJob(of.job)" in body_of("sequence", "sqGoBack")
    assert "jobs.filter(j=>!j.joint_of)" in body_of("rail", "jobGroups")
    assert "(j.clip||{}).job||j.job" in body_of("sequence", "sqGoJoint")


def test_the_panel_of_an_item_posts_the_timelines_own_change() -> None:
    """One change for a drag, a slider and a typed number. Mutation: a path written by the page for a trim or a hold, or
    the seconds of a frame count (`[` then asks for 0.8 of a frame)."""
    wire = body_of("sequence", "sqWire")
    assert "tlSend([tlChange(h,x)])" in wire and "sqHold:e.length,sqIn:e.start,sqOut:e.end,sqSec:e.length" in wire
    assert "h.unit==='frames'?1:h.frames_per_unit||1" in body_of("timeline", "tlTrim")
    assert "if(flowUI().props)return flowUI().props(v,it);" in body_of("editor", "edProps")


def test_a_press_that_leaves_a_changed_field_is_not_lost() -> None:
    """He types a length and presses "a plain cut here" or "render a 480 draft". The field's change drew the panel again
    under the press (from 40 ms), or was on its way when the press came: 9 of 9 presses were dropped in a real browser,
    2026-12-27. No test runs the page, so this holds the three parts. Mutations: the change sent while the pointer is
    down, a press that does not wait for it, or a refused change that lets the press go on."""
    sq = JS["sequence"]
    post = body_of("sequence", "sqPost")
    assert "if(SQP.down){" in post and "wkOf(jid).busy" in post  # one request at a time (changes.js workPost)
    assert "sqPost(()=>tlSend([tlChange(h,x)]))" in body_of("sequence", "sqWire")
    assert "sqPost(()=>tlSend([{target:'plan',path:'/joints/'+id" in body_of("sequence", "sqAsk")
    assert "const b=(SQP.held||SQP.out)&&e.target.closest('button');if(!b)return;" in sq
    assert "e.stopImmediatePropagation();" in sq and "ok!==false&&document.querySelector(at)" in sq
    assert "return ok;}" in body_of("timeline", "tlSend")


def test_a_change_of_the_sequence_asks_for_the_job_again_at_once() -> None:
    """The timeline had the new order at once and the job's view after up to 5 s, so the joint that a move had made
    showed no settings, and "show the whole clip" counted the items of the old order. Mutations: the view left to the
    poll, or an item's place read from it."""
    take = JS["sequence"].split("WORK_FLOW.sequence=")[1].split("\n")[0]
    assert "if(was&&!wkSame(was,W.plan))" in take and "openJob(v.job.id,true)" in take
    assert "const i=sqPlace(x.id)" in body_of("sequence", "sqProps")
    assert "(wk().plan||{}).items" in body_of("sequence", "sqPlace")


def test_a_length_that_was_not_made_is_said_in_the_bar() -> None:
    """The server keeps the transition as it was (state `short`). Mutation: the row left out, so the bar says that the
    draft is ready."""
    row = body_of("sequence", "sqNext")
    assert "s.joints.find(j=>j.state==='short')" in row and row.index("'short'") < row.index("clipRow(")


def test_a_failed_draft_of_a_sequence_is_said_while_changes_wait() -> None:
    """A sequence takes its changes with the last step, so they still wait when a transition fails before it. Mutation:
    the row that speaks of the waiting change alone (the reason then stands in no place of the page)."""
    row = body_of("changes", "chainRow")
    assert "const told=v.job.flow==='sequence'&&c.state==='failed';" in row
    assert "workWaits(v,'render')&&!told)return row;" in row


def test_the_page_says_what_a_join_leaves_out() -> None:
    """The brief: motion that stops at a joint, sound, uneven times and HDR are said where he meets them. Mutation: the
    notes left out of an item or a joint, or a note the server names and the page has no sentence for."""
    assert {"note.sound", "note.hdr", "note.uneven", "note.damaged", "note.untried", "note.raw", "note.motion"} <= set(
        PLAN_HINTS
    )
    assert "sqNotes(['note.motion'])" in body_of("sequence", "sqJointProps")
    assert "sqNotes(x.notes||[])" in body_of("sequence", "sqProps")
