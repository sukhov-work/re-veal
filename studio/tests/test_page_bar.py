"""The next bar, the flows' settings, the rail and the director's tab, as the fix round of 2026-12-27 evening left them
(`e_critique.md`, `e_acceptance.md` and `_followups.md` of that day). The page's source is read as text, as in
test_page.py; each assertion names the mutation that turns it red."""

from __future__ import annotations

import re

from reveal_studio.registry.flows import ALL_FLOWS
from reveal_studio.registry.hints import HINTS
from reveal_studio.registry.recipes import RECIPES

from .test_page import HERE, JS, WEB, body_of

HTML = (WEB / "index.html").read_text()


def test_a_setting_of_a_before_and_after_is_the_waiting_one() -> None:
    """The critique's finding 1: the frame, the length and the shape went back to the last run's, on the field, in the
    bar and in the clip. Mutations: the waiting change left out of alVal, or read after the special values of the match
    and of the 4:5 window, which would hide it."""
    val = body_of("align", "alVal")
    assert "const w=alWaits(v,s.name,key);if(w)return w.to;" in val
    assert val.index("K[key]!==undefined") < val.index("alWaits(") < val.index("alHeld(") < val.index("knobBase(")
    assert val.index("alWaits(") < val.index("'win45'")
    assert "workPending(v).find(" in body_of("align", "alWaits")
    assert "alWaits(v,'align','mode')" in body_of("align", "alMode")


def test_a_press_that_leaves_a_field_waits_for_it_in_every_flow() -> None:
    """e_b5c_sequence_verify.md: the change drew the panel again under the press, so no click reached the button.
    Mutations: a value posted while the pointer is down, or a redraw that does not say whether the change was kept."""
    assert "return sqPost(()=>{" in body_of("align", "alKeep") and "return kept;" in body_of("align", "alKeep")
    wire = body_of("align", "alWireSettings")
    assert "alKeep(st,key,x)" in wire and "alKeep(s.name,'frame',r.value)" in wire and "done=()=>sqPost(" in wire
    assert "sqPost(()=>workSync())" in body_of("director", "dWireSettings")
    assert "sqPost(()=>{" in body_of("director", "dWireSet") and "return dRedraw();" in body_of("director", "dWireSet")
    assert body_of("director", "dRedraw").count("return kept;") == 4


def test_the_bar_speaks_of_the_clip_on_screen() -> None:
    """Finding 2: "render full" rendered another clip than the one on the picture. Mutations: the clip on screen left
    out of the page's facts, the server's `base_differs` unread, or the flow's own row back in place of clipRow."""
    facts = body_of("next", "pageFacts")
    assert "clip:onPicture()&&S.jid===v.job.id?S.cand:null" in facts and "other:otherBase(v)" in facts
    assert "s.base_differs" in body_of("next", "otherBase") and "r.name===S.cand.name" in body_of("next", "otherBase")
    row = body_of("next", "clipRow")
    go = body_of("next", "goFromAct")
    assert "'go on from this clip'" in go and "await tlBase()" in go and "goFromAct()" in row
    assert "'render '+x+' full'" in row
    assert row.index("if(p.other)") < row.index("say:'The draft is ready.'")
    for script, name in (("next", "loopNext"), ("pair", "pairNext"), ("director", "dNext"), ("sequence", "sqNext")):
        assert "clipRow(v,p," in body_of(script, name), name


def test_the_bar_speaks_of_the_clip_on_the_picture_in_a_before_and_after_too() -> None:
    """The second drive's A1: "download the clip" gave the newest clip while an older one stood on the picture. Every
    flow, in the editor and in the strip view. Mutations: the row left out of alNextRow, the file taken from the clip
    the settings match, the strip view's clip left out of the page's facts or its bar not drawn again, or going on from
    a loose match's clip with the strict one in the settings."""
    row = body_of("align", "alNextRow")
    assert "alOtherRow(v,p,made);if(other)return other;" in row
    assert row.index("alOtherRow(v,p,made)") < row.index("key:'al:made:'")
    assert "alMade(v,p.exp,null,(p.clip||{}).name)" in row
    other = body_of("align", "alOtherRow")
    assert "find(e=>e.name===p.clip.name)" in other and "get=alSaveClip(v,at,file)" in other
    assert "goes?goFromAct():get" in other and "waits?see:" in other
    assert "['render','measure'].includes(S.stage)" in body_of("next", "onPicture")
    assert "c.apart&&!workWaits(v,'render')" in body_of("next", "otherBase")
    assert "if(edOn())tlLoad();else renderNext();" in body_of("viewer", "loadRender")  # another clip, another bar
    val = body_of("align", "alVal")
    assert "(v.work||{}).on&&workEff(v,'render','mode')" in val


def test_the_bar_names_the_clip_the_settings_belong_to() -> None:
    """The second drive's A2 and A5: the bar guessed the newest take, named a clip whose settings stood nowhere, and
    offered "render full" beside a draft that was rendered full. Mutations: the guess back in place of the server's
    `from`, a preview on the picture called by another clip's name, or the full render matched by the draft's name."""
    assert "const at=(v.work||{}).from||" in body_of("next", "baseClip")
    row = body_of("next", "clipRow")
    assert "const at=seenClip(v,p)||c" in row and "'You look at a preview.'" in row and "fileAct(at)" in row
    assert "const whole=c.full&&!p.notWhole&&" in row and "x.name===c.full" in row
    assert "{notWhole:!!small}" in body_of("sequence", "sqNext")  # a join that holds a transition at draft size


def test_a_finished_clip_offers_its_file() -> None:
    """Finding 3 and the ruling after it: the file, "keep this one", the director with his price; no page and no grade
    in the bar. The strip view keeps those with their own buttons. Mutations: a grade or a page back in the bar, the
    file behind the paid press, or a button of the strip's forms taken out."""
    row = body_of("next", "clipRow")
    last = row[row.rindex("return row('file'") :]
    assert "act:fileAct(c),also:[keep,ask]" in last and "act:cards||ask" in row
    assert "r.mp4_url" in body_of("next", "fileAct") and "detail:c.name" in body_of("next", "fileAct")
    assert "data-detail=" in body_of("next", "renderNext")
    assert not re.search(r"grade round|build the (review )?page|start round|nextGrade|pageNow", JS["next"])
    for script, buttons in (
        ("panels", ('id="pgGo"', "grSave", "grSkip", 'id="skGo"')),
        ("pair", ('id="pairPgGo"', "pairGrSave", "pairGrSkip", 'id="pairSkGo"')),
        ("director", ('id="dpGo"', "dgSave", "dgSkip")),
    ):
        assert all(b in JS[script] for b in buttons), script


def test_money_stands_on_every_press_that_starts_claude() -> None:
    """The ruling of the fix round. Mutation: one of the presses without the present cap in its words."""
    look = JS["look"]
    assert "' at most'" in body_of("look", "lookPaid") and "lookUsd()" in body_of("look", "lookPaid")
    assert "lookPaid('ask for a second look')" in look and "lookPaid('plan it anew')" in look
    assert "lookPaid(r?'try again':'start it now')" in look and "label:lookPaid(label)" in body_of("look", "lookRow")
    assert "off?label+'…':lookPaid(label)" in body_of("look", "lookAct")
    assert "label+', '+lookUsd()+' at most'" in body_of("next", "directAct")
    assert "a look at most" in body_of("next", "pausedRow")


def test_without_a_program_the_words_still_go_out() -> None:
    """The drive's F6: the tab's buttons were all off, and the words could not be sent. Mutation: the button off with
    the others, or its label left at the paid one."""
    direct = body_of("look", "drawDirect")
    assert "sends=!!lookOff(v)&&!plan" in direct and "(sends?live||not:off)?' disabled':''" in direct
    assert "sends?'send the request':" in direct


def test_a_stop_is_silent_once_something_newer_stands_there() -> None:
    """Finding 5 and the drive's F4. Mutations: a newer clip that does not count, or a later run of the failed step."""
    over = body_of("next", "chainOver")
    assert "ownClips(v).some(x=>String(x.mtime)>since)" in over and "h.state==='done'" in over
    assert "c.state==='cancelled'&&ownClips(v).length>0" in over  # he pressed "stop" himself
    assert "c&&(chainOver(v,c)||row&&/^other:/.test(row.key))?row:chainRow(v,row)" in body_of("next", "nextRow")
    assert "!chainOver(v,c)" in body_of("next", "cutAsks")


def test_paused_rounds_go_on_by_a_press_alone() -> None:
    """Ruling 1: a restart never resumes a paid step. Mutations: the row out of the bar, or a resume without a press."""
    row = body_of("next", "pausedRow")
    assert "c.state!=='paused'" in row and "'/chain/resume'" in row and "'/chain/cancel'" in row
    assert "".join(JS.values()).count("/chain/resume") == 1 and "run:async()=>{await api(jobUrl()+'/chain/" in row


def test_a_technique_that_needs_marks_opens_them_here() -> None:
    """Finding 4 and the drive's F10: a chip opened a second job, which asked again, or was refused. Mutations: the
    marks opened after the sibling, or a recipe that needs marks without its sentence."""
    take = body_of("next", "takeTechnique")
    assert "needs=(to.missing||[]).includes('marks')" in take and "await mkOpen('photos')" in take
    assert take.index("mkOpen('photos')") < take.index("await loadJobs();await openJob(t.job)")
    for r in RECIPES:
        if "marks" in r["needs"]:
            assert f"need.{r['id']}" in HINTS, r["id"]
    row = body_of("next", "markRow")
    assert "hintWhat('need.'+x.recipe)" in row and "'let the director plan it from these marks'" in row
    assert "'make it that way'" in row and "missing:[]" in row  # once the marks stand, its own press makes it
    assert "markRow(v,S.ask)" in body_of("next", "barRow") and "mkAsk();renderNext();" in body_of("next", "pressNext")
    assert "undecided" in JS["marks"] and "mk:true" in JS["marks"]  # what markRow reads


def test_marks_that_no_rule_can_plan_go_to_the_director_at_once() -> None:
    """The sun and the galaxy of the critique's walk: "make a directed clip" was offered, then refused. The rules plan
    two recipes (jobs/marks_plan.py); the other two that need marks lead to the director's press. Mutations: the branch
    out of markRow, a recipe without a rule named as one that has it, or the press without its price."""
    row = body_of("next", "markRow")
    assert "!MARK_RULES.includes(x.recipe)&&/^mk:(apart|dir)/.test(r.key)" in row
    assert "label:wayDirect('let the director plan it from these marks')" in row and "hintWhat('need.director')" in row
    ruled = set(re.findall(r"'(\w+)'", JS["next"].split("const MARK_RULES=[")[1].split("]")[0]))
    plan = (HERE.parent / "src/reveal_studio/jobs/marks_plan.py").read_text()
    marked = {r["id"] for r in RECIPES if r["flow"] == "director" and "marks" in r["needs"]}
    assert (
        ruled < marked
        and all(f'"{r}"' in plan for r in ruled)
        and marked - ruled
        == {
            "light_into_far_light",
            "subject_becomes_subject",
        }
    )


def test_the_recipe_line_prints_what_was_measured_and_asks_the_rest() -> None:
    """Ruling 7. Mutations: the question left out, or the fixed clause printed where the server measured nothing."""
    words = body_of("next", "fitWords")
    assert "(x.measured||[]).join('; ')||(x.measured?'':x.why)" in words and "x.asks" in words
    assert "workPending(v).length" in body_of("next", "choiceKey")  # a discarded recipe goes at once (the drive's F11)
    draw = body_of("next", "drawRecipe")
    assert "v.candidates.length>0||" in draw  # the line stays while a preview renders, so the picture keeps its place


def test_a_card_that_was_applied_is_named_in_the_bar() -> None:
    """Finding 13: a measured card was called a recipe. Mutation: the card's title unread."""
    row = body_of("next", "cutRow")
    assert "also:(row.also||[]).filter(a=>a.id==='workDiscard')" in row  # a recipe that lines up anew can be taken back
    assert "card+' is applied.'" in row and row.index("own=card?") < row.index("x.by==='recipe'")
    assert "ps.find(x=>x.failed)" in row and "plainReason(bad.reason)" in row


def test_a_plan_of_the_director_comes_before_the_marks() -> None:
    """The drive's F7. Mutation: the row after the one that asks for marks."""
    row = body_of("next", "cutRow")
    assert "'The director has planned the clip.'" in row and row.index("planned:") < row.index("asks:true")


def test_the_cards_are_those_of_the_clip_on_screen() -> None:
    """Finding 14. Mutations: the cards of another clip among the open ones, or that clip's name off the fold."""
    here = body_of("look", "propsHere")
    assert "p.clip.kind===c.kind&&p.clip.name===c.name" in here
    cards = body_of("look", "propCards")
    assert "here=propsHere(v)" in cards and "' for '+k" in cards and "now=here.filter(" in cards
    assert "propsHere(v).filter(p=>p.state==='open')" in body_of("look", "propsOpen")


def test_a_box_that_sends_nothing_cannot_be_ticked() -> None:
    """The drive's F12: the tick went off again without a word. Mutation: the box open while its value is the plan's."""
    assert "' disabled title=\"Change the value first: the box then ticks itself.\"'" in body_of("director", "dRows")


def test_one_list_of_jobs_with_pictures_and_put_away() -> None:
    """Finding 11 and ruling 8. Mutations: the second list back on the start screen, the kept scenes among the others, a
    row without its button, or the jobs put away mixed into the list."""
    assert 'id="resume"' not in HTML and 'id="jobsAway"' in HTML
    parts = body_of("rail", "jobSections")
    assert "g.jobs.some(j=>j.kept)" in parts and "i<5||g.jobs.some(j=>j.id===S.jid)" in parts
    assert parts.index("['kept',kept]") < parts.index("'newest'") < parts.index("['older',")
    row = body_of("rail", "jobRow")
    assert "j.thumb" in row and "'bring back':'put away'" in row and "j.hidden===undefined?''" in row
    assert "'/hide',{hidden}" in body_of("rail", "putAway") and "'/api/jobs?all=1'" in body_of("rail", "loadJobs")
    assert "waits for your grade" not in JS["rail"] and "no second look yet" not in JS["rail"]


def test_a_job_that_does_not_open_says_why() -> None:
    """The drive's F9: the page went back to the start screen without a word. Mutations: an answer that cannot be read
    taken for a job, or the reason kept to itself."""
    assert "if(r.ok){console.error(path,e);throw new Error(" in body_of("core", "api")
    assert "homeSay('The job '+id+' did not open: '" in body_of("rail", "goJob") and 'id="homeSay"' in HTML
    assert "v.broken" in body_of("next", "brokenRow")


def test_a_new_job_starts_without_the_last_ones_name() -> None:
    """Finding 24. Mutation: the field left as it was."""
    assert "$(fields.seq);if(seq)seq.value='';" in body_of("home", "makeJob")


def test_no_sentence_says_that_a_render_waits_for_a_grade() -> None:
    """Decision 5 of the editor's design note let a full render start while a round has no grade. Mutation: one of the
    seven sentences put back."""
    said = [h["what"] for h in HINTS.values()] + [s["what"] for f in ALL_FLOWS.values() for s in f["stages"]]
    late = re.compile(r"(render|round)[^.]*\b(waits for|may (then )?start|can start)\b", re.I)
    assert [t for t in said if late.search(t) and re.search(r"grade|round", t)] == []
    assert not re.search(r"before the next full render|next round may then start", "".join(JS.values()))


def test_the_settings_of_a_pair_are_said_in_plain_words() -> None:
    """Finding 7: the hints quoted the command line. Mutation: one of the old sentences back."""
    render = next(s for s in ALL_FLOWS["pair"]["stages"] if s["name"] == "render")
    for k in render["knobs"]:
        old = re.search(r"--\w|\bCLI\b|\.py\b|\.json\b|clamp|<\w+>|class B", k["what"])
        assert k["what"][0].isupper() and not old, k
    assert "couch" not in "".join(JS.values())  # an example that fits any loop (finding 26)


# ---------------------------------------------------------------- the leftovers of phase C (2026-12-27, night)


def test_a_rerun_from_the_graph_asks_about_a_fine_tune_that_waits() -> None:
    """Backlog T177: the graph saved a clip without the value typed on the review, and its question did not say so.
    Mutations: the waiting value left out of the question or of what a redraw depends on, a "yes" that runs although
    the question no longer holds, the press that brings the value in, or the graph's own knobs back in place of the
    flow's press (it then saved the match of the last clip, and a completed export under a name that was taken)."""
    ask = body_of("graph", "gConfirmHTML")
    assert "const w=gWaits(s.name)" in ask and "S.gSaid=w?w.say:''" in ask and 'data-act="first"' in ask
    assert "'rerun without it'" in ask and "S.gConfirm&&gWaits(S.gConfirm)" in body_of("graph", "renderGraph")
    wire = body_of("graph", "wireGraph")
    assert "yes&&((gWaits(name)||{}).say||'')!==S.gSaid" in wire and "busy(act,()=>w.act.run())" in wire
    assert "again?again():knobs?postRun(name,knobs):startRun(name)" in body_of("graph", "graphRerun")
    waits = body_of("align", "alGraphWaits")
    assert "alTuneChanges(v,m)" in waits and "alStart(m,'render')" in waits
    assert "alVal(stageOf('render'),'mode')" in waits  # the match the clip is made of, not the one on screen
    assert "again:AL_RUN,waits:alGraphWaits" in JS["align"]
    assert "render:()=>startRun('render',alKnobsOf(stageOf('render'))),finish:()=>alRunFinish()" in JS["align"]


def test_no_other_press_saves_a_clip_without_the_fine_tune_that_waits() -> None:
    """Found on the way to T177. Mutations: "try again" after an export that stopped, which saved the old values; or
    "undo" that clears the tab alone, so that the next reload brings the value back."""
    bad = body_of("align", "alBadRow")
    assert "act:p.changes?alLines(v,p.m):Object.assign(alActs(st)[0],{label:'try again'})" in bad
    undo = body_of("align", "alTuneUndo")
    assert "t[k]=was[k]??null" in undo and "return workSync(v);" in undo
    assert "id:'tuneUndo'" in JS["align"] and "run:()=>alTuneUndo(v,m)" in JS["align"]


def test_a_long_sentence_of_the_bar_is_read_without_a_hover_and_moves_nothing() -> None:
    """Backlog T178: one line each, cut, and the whole on hover alone. Mutations: the height not held while the text
    runs on (the picture moves), the clip's name or the rest gone without a button in its place, the rest inside the
    bar and not in a layer over the page, or no new measure when the room changes."""
    fit, css = body_of("next", "fitNext"), (WEB / "css" / "shell.css").read_text()
    assert "el.style.height=Math.max(35,el.getBoundingClientRect().height)+'px'" in fit
    assert fit.index("el.style.height=Math") < fit.index("classList.add('flow')") < fit.index("more.hidden=false;")
    assert "el.classList.add('tight');put(true);if(cut())put(false);" in fit  # no name leaves without its "…"
    assert "fitNext();const live=" in body_of("next", "renderNext")
    assert "new ResizeObserver(" in JS["next"] and "S.nextOpen&&e.key==='Escape'" in JS["next"]
    assert re.search(r'<button class="btn ghost nextmore" id="nextMore" data-hint="control.next_more"', HTML)
    assert HTML.index('id="nextMore"') < HTML.index('id="nextSay"')  # a float: the text runs round it
    assert re.search(r"\.nextall\{position:absolute;[^}]*top:100%", css)
    assert ".nextsay.flow{overflow:hidden" in css


def test_the_page_speaks_to_its_reader() -> None:
    """Backlog T155. Mutations: "his words" back in a stage's sentence, the override line that names somebody else, or
    a model's name in the sentence of the second look (the look moved to the next model, and the sentence did not)."""
    he = re.compile(r"\b(he|him|his)\b", re.I)
    stages = [s for f in ALL_FLOWS.values() for s in f["stages"]]
    said = [s["what"] for s in stages] + [k["what"] for s in stages for k in s["knobs"]]
    said += [h["what"] for h in HINTS.values()]
    assert [t for t in said if he.search(t) and "his matte" not in t] == []  # the matte is a man's on the photo
    assert not [t for t in said if re.search(r"\b(Opus|Sonnet|Haiku|Fable) \d", t)]
    page = (HERE.parent / "src" / "reveal_studio" / "views" / "page.py").read_text()
    assert "built on your word with" in page
