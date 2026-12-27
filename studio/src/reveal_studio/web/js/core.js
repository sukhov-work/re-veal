// core.js: S, api, esc, the format helpers, chips and their words, the hints popover, the focus across a rebuild,
// setMsg and the poll scheduler.
'use strict';
const $=s=>document.querySelector(s);
const esc=s=>String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const S={reg:null,jobs:[],jid:null,view:null,stage:null,cand:null,render:null,frame:0,playing:null,knobs:{},msg:null,mode:'fit',timer:null};
// FLOW_UI: what the page draws per flow, registered by each flow's scripts at load (the loop's by rail.js, panels.js,
// plan.js, viewer.js, inspector.js, graph.js and next.js; pair.js, director.js and align.js for theirs). Every key an entry
// may hold, by where it shows (tests/test_page.py compares this list with the entries):
//  the job      panels: {stage: fn => the panel's HTML}; wire: fn after a panel is drawn; inputsWord: the inputs' word in
//               the head; groups: [[label, [stage…]]…], the strip's groups, where a stage with a parent rides its parent's
//               tile and every other stage stands in one group; shows: (view, stage) => whether the strip has a use for it yet
//  the start    newJob: fn opening the flow's form; start: {order, title, takes, word, paths}, its tile, its word in the rail
//               and the ids of the fields that "used before" fills; stands: view => {t, c, k} | null, where a job stands
//  the bar      next: (view, page) => {key, stage, say, why, act, also, most, quiet}, a pure function of the job view and of
//               what pageFacts() read from the page (next.js); `quiet` leaves the open stage's own runs out; acts: stage => [{id, label, hint, run, off}], the open stage's own
//               buttons; runIds: {stage: [id, hint]}, a run button's id and hint; baseName: a run's knobs => the name the
//               script gives a render when the name is empty; review: the flow's request, page and grade calls
//  the settings main: {stage: [knob…]}, the knobs before "more settings"; settings: stage => HTML in place of the knob rows,
//               with wireSettings: stage => nothing; brief: stage => the settings in a few words, for the head's button on a
//               narrow window; runKnobs: stage => the knobs a rerun from the graph sends
//  the viewer   hosts: the stages whose panel holds the viewer; axis: those of them that show a render on the frame axis (the
//               render and the measure when absent); sources: fn => the pictures; side: parts => a still's side column; over:
//               (state, A, B) => nothing, what lies over the picture; wireSide: fn after a render's side column is drawn;
//               plots: fn drawing the axis plots; candRow: render => its row; candList: fn => the list in their place;
//               candActs: render => what stands under it
//  the editor   props: (view, the chosen bar or null) => the right panel's properties in place of the shared ones, with
//               wireProps: (view, bar, panel) => nothing; adds: fn => what stands over the timeline beside its own buttons;
//               words: change => {what, from, to} | null, a waiting change in words; figures: view => the inputs as pictures
//               while there is no clip
//  the numbers  measures: render => its measures; numbers: stage => the Numbers part of any stage; record: render => its
//               provenance; skepticPlaceholder: the example in the second look's brief field
//  the graph    graph: {hosts: the stages whose node can show a picture, cost: {stage: what a rerun costs}, again: {stage: the
//               flow's own press for it}, waits: stage => {say, act} | null, a value of yours that a rerun would leave out}
const FLOW_UI={};
function flowEntry(f){return FLOW_UI[f]||(FLOW_UI[f]={panels:{}});}
function flowUI(){return (S.view&&FLOW_UI[S.view.job.flow])||{panels:{}};}
function fmtS(s){return s==null?'—':(s<60?s.toFixed(1)+' s':Math.floor(s/60)+' min '+Math.round(s%60)+' s');}
function fmtAge(s){return s>=3600?Math.floor(s/3600)+' h '+Math.floor(s%3600/60)+' min':s>=60?Math.floor(s/60)+' min':s+' s';}
function stateClass(st){return ({done:'ok',saved:'ok',graded:'ok',answered:'ok',running:'run',cancelling:'run',waiting:'run',failed:'bad',refused:'bad',lost:'bad',cancelled:'bad',ungraded:'info','ungraded by his word':'info',stale:'info'})[st]||'';}
// The display word of a state (ruling 34): the state itself stays in the record and in the chip's hint key.
const STATE_WORDS={none:'not yet',stale:'out of date',lost:'cut short',ungraded:'not graded yet','ungraded by his word':'left ungraded','answered (0 verdicts)':'answered, no verdict','not run':'not yet'};
function stateWord(st){return STATE_WORDS[st]||st;}
function stateChip(st,tail,key){return chip(stateWord(st)+(tail||''),stateClass(st),key||chipKey(st));}
// Why a stage's result is out of date, by the stage that ran after it.
const STALE_WHY={registration:'the stills were lined up again',render:'a newer full render exists',relation:'the relation was read again',resolve:'the scene was checked again'};
function staleWord(after){return 'out of date: '+(STALE_WHY[after]||after+' ran again');}
// The "?" opens its hint on hover or click; it is not a Tab stop, since every control carries its own key and its
// keyboard focus opens the same hint (critique A2, P2 11).
function hintBtn(key){return '<button class="hint" data-hint="'+esc(key)+'" tabindex="-1" aria-label="about '+esc(key)+'">?</button>';}
// A chip's hint key: the key a value chip names (a frame tag, a method, a frame number), else "chip." and the text's
// state word: a parenthesis and a progress fraction dropped, and a leading state word kept alone ("draft 480",
// "stale after registration", "round 1 graded", "waiting 3 min", "generated t 0.5"); Fable review F2.
const CHIP_WORDS=['stale','draft','round','waiting','running','generated'];
function chipKey(text){const t=String(text).replace(/ \(.*$/,'').replace(/ \d+\/\d+.*$/,'').trim();const w=t.split(' ')[0];return 'chip.'+(CHIP_WORDS.includes(w)?w:t);}
function chip(text,cls,key){const k=key||chipKey(text);const has=S.reg&&S.reg.hints[k];return '<span class="chip '+(cls||'')+'"'+(has?' data-hint="'+esc(k)+'"':'')+'>'+esc(text)+'</span>';}
async function api(path,body,method){let r;try{r=await fetch(path,body?{method:method||'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}:{});}catch(e){throw new Error('the studio server at 127.0.0.1:'+location.port+' does not answer: start it again with reveal-studio serve');}
 const t=await r.text();let j;try{j=JSON.parse(t)}catch(e){if(r.ok){console.error(path,e);throw new Error('the studio\'s answer could not be read');}j={error:t.slice(0,200)}}if(!r.ok){const e=new Error(j.error||('HTTP '+r.status));e.extra=j;throw e;}return j;}
// Whether a text field, a select or a checkbox inside el holds the focus: the poll then leaves el as it is.
function typing(el){const a=document.activeElement;return !!(el&&a&&el.contains(a)&&a.matches('input,textarea,select'));}
// The focus across a rebuild by innerHTML (Fable review F3): the focused element's identity inside root (its id, else
// its tag, first class and data attributes, and its place among the matches), and its restore on the rebuilt element.
const FOCUS_SKIP=['data-v','data-src','data-busy','data-detail'];
function focusKey(root){const a=document.activeElement;if(!root||!a||a===document.body||!root.contains(a))return null;
 if(a.id)return {sel:'#'+CSS.escape(a.id),i:0};
 const sel=a.tagName.toLowerCase()+(a.classList.length?'.'+CSS.escape(a.classList[0]):'')+[...a.attributes].filter(x=>x.name.startsWith('data-')&&!FOCUS_SKIP.includes(x.name)).map(x=>'['+x.name+'="'+CSS.escape(x.value)+'"]').join('');
 return {sel,i:Math.max(0,[...root.querySelectorAll(sel)].indexOf(a))};}
function restoreFocus(root,k){if(!k||!root)return false;const all=root.querySelectorAll(k.sel);const el=all[k.i]||all[0];if(!el)return false;focusQuiet(el);return true;}
// A focus the page puts back after a rebuild opens no hint: a hint follows the owner's own moves (Tab, the arrows).
let quietFocus=false;
function focusQuiet(el){if(!el||document.activeElement===el)return;quietFocus=true;try{el.focus({preventScroll:true});}finally{quietFocus=false;}}
// A button inert while its request runs (DESIGN.md Buttons, Loading; critique B, P2 3; backlog T106): "working…" in
// place of its label until the request settles, and a second press sends nothing. It keeps the keyboard focus (a
// disabled button would drop it); its label comes back when it is still on the page, since a rebuild draws a new one.
async function busy(btn,fn){if(!btn||btn.dataset.busy)return;const t=btn.textContent;btn.dataset.busy='1';btn.setAttribute('aria-busy','true');btn.textContent='working…';
 try{return await fn();}finally{if(btn.isConnected){btn.textContent=t;delete btn.dataset.busy;btn.removeAttribute('aria-busy');}}}
// One message line under the next bar, outside every region a poll redraws; the frame beside it takes its new height. `chips`
// is HTML after the sentence (a run's warnings, plan.js runChips); a redraw that sets the same sentence keeps them.
function setMsg(text,cls,chips){const same=!!S.msg&&S.msg.text===text;if(chips===undefined&&same&&text)chips=S.msg.chips;S.msg={text,cls,chips:chips||'',at:same?S.msg.at:Date.now()};const m=$('#msg');if(!m)return;const was=m.hidden;m.className='msg '+(cls||'');m.textContent=text;if(chips)m.insertAdjacentHTML('beforeend',' '+chips);m.hidden=!text;if(was!==m.hidden)sizeFrame();}
// hints: one popover, from the registry's table. Its title is the control's own words; the key, the stage that reads it and
// the source are the session's, so they show with a press on the "?" or with Option held (the critique of 2026-12-26, 16).
const pop=$('#pop');
let hintAt=null;
function hintTitle(btn,key){const own=e=>{const c=e.cloneNode(true);c.querySelectorAll('.hint,.data,.unit,.chip,svg,select,input,textarea,table').forEach(x=>x.remove());return c.textContent.trim().replace(/\s+/g,' ');};
 const short=t=>t&&t.length<=64?t:'';let t='';
 if(btn.matches('.hint')){const p=btn.previousElementSibling;t=(p&&!p.matches('.hint')&&short(own(p)))||short(own(btn.parentElement));}
 else if(btn.dataset.stage&&S.view&&stageOf(btn.dataset.stage))t=stageOf(btn.dataset.stage).title;
 else if(btn.matches('.chip'))t=btn.textContent.trim();
 else if(btn.matches('input,select,textarea')){const l=btn.id&&document.querySelector('label[for="'+CSS.escape(btn.id)+'"]');t=short(l?own(l):'')||btn.getAttribute('aria-label')||short(btn.closest('label')?own(btn.closest('label')):'')||btn.placeholder;}
 else t=short(own(btn))||btn.getAttribute('aria-label');
 return short(t)||key.split('.').pop().replace(/_/g,' ');}
function hintSource(key,h){return '<div class="meta key">'+[esc(key),h&&h.stage?'read by the '+esc(h.stage)+' stage':'',h&&h.source?'from '+esc(h.source):''].filter(Boolean).join(' · ')+'</div>';}
// A setting in words, by the key of its range and its row of `affects` ("render.seconds", "timeline[*].n", "set.tr.window"): the
// registry's `called`. Empty while the server knows none; the label is then the bare key.
function calledOf(key){const t=(S.reg||{}).called||{},f=S.view&&t[S.view.job.flow];return key&&f&&f[key]||'';}
// the label of a setting: its name, with the script's key behind it while Option is held
// a value of a list in words, where it is the script's own name (registry/called.py CHOICES), else the value itself
function saidChoice(x){return calledOf('choice.'+x)||x;}
function saidKey(key,bare){const t=calledOf(key);return '<span class="'+(t?'said':'')+'" data-key="'+esc(bare)+'">'+esc(t||bare)+'</span>';}
document.addEventListener('keydown',e=>{if(e.key==='Alt')document.body.classList.add('showkeys');},true);
['keyup','blur'].forEach(t=>window.addEventListener(t,()=>document.body.classList.remove('showkeys')));
// a stage knob's row: the JSON a "?" carries, else the knob of the stage the key names (a knob's own field)
function knobOf(btn,key){const d=btn.dataset.knob;if(d&&d.charAt(0)==='{')return JSON.parse(d);const m=/^knob\.([^.]+)\.(.+)$/.exec(key||'');if(!m||!S.view)return null;const s=S.view.stages.find(x=>x.name===m[1]);return (s&&s.knobs.find(k=>k.key===m[2]))||null;}
// the value a stage's last run took for a knob, for the knob's hint (a row prints it only while the value is changed)
function lastOf(key){const m=/^knob\.([^.]+)\.(.+)$/.exec(key||'');const s=m&&S.view&&S.view.stages.find(x=>x.name===m[1]);return s&&s.latest_knobs&&m[2]!=='name'?s.latest_knobs[m[2]]:undefined;}
function showHint(btn,full){hintAt=btn;const key=btn.dataset.hint;const h=(S.reg&&S.reg.hints[key])||null;const stageKnob=knobOf(btn,key);let html='';
 if(stageKnob){const said=calledOf(key.replace(/^knob\./,''));html='<div class="k">'+(said?esc(said)+' <span class="data muted">'+esc(stageKnob.key)+'</span>':esc(stageKnob.key))+(full&&stageKnob.flag?' <span class="muted">('+esc(stageKnob.flag)+')</span>':'')+'</div>'+esc(stageKnob.what)+'<div class="meta">default <code>'+esc(JSON.stringify(stageKnob.default))+'</code>'+(lastOf(key)!==undefined?' · last run <code>'+esc(JSON.stringify(lastOf(key)))+'</code>':'')+(stageKnob.range?' · range <code>'+esc(JSON.stringify(stageKnob.range))+'</code>':'')+(full?' · type '+esc(stageKnob.type):'')+'</div>'+(full?hintSource(key):'');}
 else if(h){html='<div class="k">'+esc(hintTitle(btn,key))+'</div>'+esc(h.what);const meta=[];if(h.default!==undefined)meta.push('default <code>'+esc(JSON.stringify(h.default))+'</code>');if(h.range)meta.push('range <code>'+esc(JSON.stringify(h.range))+'</code>');if(btn.dataset.detail)html+='<div class="meta data">'+esc(btn.dataset.detail)+'</div>';if(meta.length)html+='<div class="meta">'+meta.join(' · ')+'</div>';if(full)html+=hintSource(key,h);}
 else html='<div class="k">'+esc(key)+'</div><span class="muted">no hint recorded for this key (a gap: add it to the hints table in registry/hints.py)</span>';
 pop.innerHTML=html;pop.style.display='block';const r=btn.getBoundingClientRect();let x=r.left,y=r.bottom+6;if(x+430>innerWidth)x=innerWidth-430;
 // never over the tools: under the whole row a control stands in, and beside the right panel for one of its settings
 const row=btn.closest('.mk-bar,.ed-cmp,.tl-bar,#nextActs,.ed-tabs,.takes'),side=btn.closest('.shell.editor #inspector'),edge=document.querySelector('.shell.editor #inspector'),low=btn.closest('.takes,.shell.editor #edTime');if(row)y=row.getBoundingClientRect().bottom+6;if(edge&&!side)x=Math.max(6,Math.min(x,edge.getBoundingClientRect().left-10-pop.offsetWidth));
 if(low)y=Math.min(...['#edTakes','#edTime'].map(q=>$(q).getBoundingClientRect()).filter(q=>q.height).map(q=>q.top))-pop.offsetHeight-6;  // over the picture's foot
 if(side){const s=side.getBoundingClientRect(),t=document.querySelector('.shell.marking #mkBar')||$('.ed-cmp');x=s.left-pop.offsetWidth-10;y=Math.max(r.top,t?t.getBoundingClientRect().bottom+6:0);}
 if(y+pop.offsetHeight>innerHeight)y=Math.max(6,(row?row.getBoundingClientRect().top:side?innerHeight:r.top)-pop.offsetHeight-6);pop.style.left=x+'px';pop.style.top=y+'px';}
function hideHint(){hintAt=null;pop.style.display='none';}
// A "?" or a chip opens its hint at once on hover; a control opens it after 600 ms of hover, or at once on
// keyboard focus; a key other than Tab hides it, so a scrubber or a field in use is not covered.
let hoverT=0,pressedAt=null,pressedT=0,still=null;
// For 2 s after a press no hint opens, and none for a control that the page drew under a pointer that stands still: a hint
// covered the tools he needed next, and named the button that had taken the place of the one he pressed (critique, 21).
document.addEventListener('mousemove',e=>{still={x:e.clientX,y:e.clientY};},true);
function hintOff(e){return Date.now()-pressedT<2000||!!e&&!!still&&still.x===e.clientX&&still.y===e.clientY;}
document.addEventListener('mouseover',e=>{const b=e.target.closest('.hint,[data-hint]');clearTimeout(hoverT);// a hint would cover the timeline under a pointer that is always over a bar: there it opens from the keyboard and the labels
 if(!b||b.closest('.tl-lane')||hintOff(e)||(pressedAt&&pressedAt.x===e.clientX&&pressedAt.y===e.clientY))return;pressedAt=null;if(b.matches('.hint,.chip')||!b.matches('button,input,select,textarea,a,label,summary,[tabindex]'))showHint(b);else hoverT=setTimeout(()=>{if(b.isConnected)showHint(b);},600);});
document.addEventListener('mouseout',e=>{if(e.target.closest('.hint,[data-hint]')){clearTimeout(hoverT);hideHint();}});
// a press on a control closes its hint and stops the one that hover had started: it covered the form the press opened
// (critique of 2026-12-26, friction 13); and a control that lands under a pointer that has not moved since opens none
document.addEventListener('pointerdown',e=>{clearTimeout(hoverT);pressedAt={x:e.clientX,y:e.clientY};pressedT=e.target.closest('.hint')?0:Date.now();if(!e.target.closest('.hint'))hideHint();},true);
document.addEventListener('focusin',e=>{if(quietFocus||hintOff())return;const b=e.target.closest('.hint,[data-hint]');if(b&&b.matches(':focus-visible'))showHint(b);});
document.addEventListener('focusout',e=>{if(e.target.closest('.hint,[data-hint]'))hideHint();});
document.addEventListener('keydown',e=>{if(e.key==='Alt'&&hintAt){showHint(hintAt,true);return;}if(e.key!=='Tab'&&e.key!=='Shift')hideHint();},true);
document.addEventListener('click',e=>{const b=e.target.closest('.hint');if(b){e.preventDefault();showHint(b,true);}});
// The poll of the open job, or of the start screen (id null): one timer, so the one a click left behind never answers.
function schedulePoll(id,ms){clearTimeout(S.timer);S.timer=setTimeout(async()=>{if(S.jid!==id)return;try{if(id)await openJob(id,true);await loadJobs();if(!id&&S.jid===null)schedulePoll(null,5000);}catch(e){serverGone();schedulePoll(id,5000);}},ms);}
// a server that does not answer is named in the rail's Running list, which shows for it even when no task runs
function serverGone(){const t=$('#tasks');if(!t)return;$('#runBox').hidden=false;t.innerHTML='<li class="kv">'+chip('server unreachable, retrying','bad','chip.server unreachable')+'</li>';}
