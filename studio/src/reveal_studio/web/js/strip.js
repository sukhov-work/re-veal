// strip.js: the job: openJob (the poll's re-render rules, the landing stage), the stage strip in its two sizes, and the
// switch between them and the graph. The compact strip (the default since 2026-12-26, ruling 31) is one row of tiles in
// the flow's groups; an optional stage is a segment inside its parent's tile. The large strip is the row of 96 px
// thumbnails before it, a branch stage (the probe, a measure, a verdict) as a short tile under its parent.
'use strict';
const VIEW_MODES=['strip','large','graph'];
S.viewMode=(()=>{try{const m=localStorage.getItem('studio_view');return VIEW_MODES.includes(m)?m:'strip';}catch(e){return 'strip';}})();
// the job; a job opened anew lands on the stage its next step names (next.js), so its first amber button is runnable
async function openJob(id,keep,stage){if(!keep){S.jid=id;S.stage=stage||null;S.cand=null;S.render=null;S.frame=0;S.msg=null;S.ask=null;S.sig=null;S.vw={};S.shown=null;S.jview='clip';S.panelStage=null;stopPlay();}
 const got=await api('/api/jobs/'+encodeURIComponent(id));
 // the answer for a job the page has left since (a poll's, or a click's overtaken by another click) is dropped: it would
 // draw that job under the open one's id and re-arm the poll for it, stopping the open job's (the phase B drive's defect 1)
 if(S.jid!==id)return;
 S.view=got;const v=S.view;showHome(false);if(keep)followRun(v);keepStands(S.jobs.find(j=>j.id===id),v);
 $('#title').textContent=v.job.seq;$('#subtitle').textContent=[flowWord(v.job.flow),stillCount(v)+' '+(flowUI().inputsWord||'inputs'),v.job.id].join(' · ')+(v.job.adopted?' · adopted from '+v.job.root:'');
 if(!v.stages.find(s=>s.name===S.stage))S.stage=landingStage(v);
 // the open job comes back after a reload of this tab, on this stage, and in a new tab on its next step (boot.js)
 try{localStorage.setItem('studio_job',id);sessionStorage.setItem('studio_open',JSON.stringify({id,stage:S.stage}));}catch(e){}
 markOpenJob();renderStrip();renderGraph();
 // a poll re-renders the panel and the inspector only when their data changed and nothing in them has the focus (typed text is never wiped);
 // the render's viewer also follows the measure stage, whose runs it plots
 // (the render's measures reach the inspector through loadRender's syncInspector, after the render is fetched: T97)
 const st=stageOf(S.stage);const also=(S.stage==='render'||S.stage==='measure')?stageOf('measure'):null;const sig=JSON.stringify([JUDGE.includes(S.stage)?JUDGE.map(n=>ageless(v,stageOf(n))):st,also,v.candidates.length,v.requests.length,v.rounds.length,v.plans.length,v.page.md5,lookRuns(v).map(r=>[r.id,r.state])]);
 if(!keep||((S.sig===null||sig!==S.insDrawn)&&!typing($('#inspector')))){renderInspector();S.insDrawn=sig;}
 // a change that came while you typed is drawn once you leave the field: a verdict is never lost to it
 if(!keep||(sig!==S.sig&&!typing($('#panel')))){renderPanel();S.sig=sig;}
 renderNext();drawLook();
 const live=v.stages.some(s=>s.state==='running')||!!lookLive(v);schedulePoll(id,live?1000:5000);}
function selectStage(name){const judge=JUDGE.includes(name)&&S.panelStage==='judge';S.stage=name;S.msg=null;S.ask=null;S.focusLater=null;S.gConfirm=null;setMsg('');renderStrip();renderGraph();renderInspector();if(judge)openPart(name);else renderPanel();renderNext();
 try{sessionStorage.setItem('studio_open',JSON.stringify({id:S.jid,stage:name}));}catch(e){}}
// a waiting request's tile holds its age in seconds: the panel follows it by the minute, or a poll would draw the clip and
// the forms again each time
function ageless(v,s){const m=s&&s.name==='skeptic'&&/ (\d+) s old$/.exec(s.detail||'');return m?Object.assign({},s,{detail:lookLive(v)?'':Math.floor(m[1]/60)}):s;}
function flowWord(f){return ((FLOW_UI[f]||{}).start||{}).word||f;}
// A tile's word and colour: a still that no fit held reads "not lined up" in the failed colour (the check of friction 5:
// the registration's own state is done), a result an earlier stage has overtaken reads "out of date".
function tileWord(s){const look=lookTile(S.view,s);if(look)return look;const left=s.name==='registration'&&s.state==='done'&&!s.stale?notLinedUp(S.view):[];
 if(left.length)return {t:left.length===1?'still '+left[0]+' not lined up':left.length+' stills not lined up',c:'bad',k:'chip.not_lined_up'};
 if(s.stale)return {t:stateWord('stale'),c:'info',k:'chip.stale'};
 const prog=s.progress?' '+s.progress.i+'/'+s.progress.n:'';
 return {t:(s.state==='none'&&s.optional?'optional':stateWord(s.state))+prog,c:stateClass(s.state),k:s.chip_key||chipKey(s.state)};}
function tileClass(s){const look=lookTile(S.view,s)||{};return ['stage',s.branch?'branch':'',(s.state==='failed'||s.state==='refused'||s.state==='lost'||look.c==='bad'&&look.k!=='chip.cancelled')?'failed':'',s.state==='running'||look.c==='run'?'running':''].filter(Boolean).join(' ');}
function tileDetail(s){return [s.detail,s.wall_s!=null?fmtS(s.wall_s):'',s.unchanged_from?'unchanged from '+s.unchanged_from:''].filter(Boolean).join(' · ');}
function tileAttrs(s,w){return ' role="tab" tabindex="0" data-stage="'+esc(s.name)+'"'+(s.parent?' data-parent="'+esc(s.parent)+'"':'')+' data-hint="stage.'+esc(s.name)+'" aria-selected="'+(s.name===S.stage)+'" aria-label="'+esc(s.title+', '+w.t+(s.generated?', generated content':''))+'"';}
function wordChip(w){return '<span class="chip '+w.c+'" data-hint="'+esc(w.k)+'">'+esc(w.t)+'</span>';}
// the compact strip: a tile per stage, 44 px tall; the detail and the wall time are in the tile's hint and the panel's head
function compactSeg(s){const w=tileWord(s);return '<div class="'+tileClass(s)+(s.parent?' kid':'')+'"'+tileAttrs(s,w)+' data-detail="'+esc(tileDetail(s))+'">'+(s.thumb&&!s.parent?'<img src="'+esc(s.thumb)+'" alt="">':'')+'<span class="c"><span class="label">'+esc(s.title)+(s.generated?'<span class="tick"></span>':'')+'</span>'+wordChip(w)+'</span></div>';}
// the stages a flow has a use for in this job: its `shows` leaves out what waits for another result (an align job's second
// look before a completed export exists), except the stage that is open
function shownStages(v){const on=flowUI().shows;return on?v.stages.filter(s=>s.name===S.stage||s.latest||on(v,s.name)):v.stages;}
function stageGroups(v){const ss=shownStages(v),gs=flowUI().groups||[['Stages',ss.filter(s=>!s.parent).map(s=>s.name)]];return gs.map(([t,ns])=>[t,ns.map(n=>ss.find(s=>s.name===n)).filter(Boolean)]).filter(([,xs])=>xs.length);}
function compactStrip(v){return stageGroups(v).map(([t,ss])=>'<div class="sgroup" style="--n:'+ss.length+'"><span class="label sgname">'+esc(t)+'</span><div class="sgrow">'+ss.map(s=>'<div class="tile">'+[s].concat(shownStages(v).filter(k=>k.parent===s.name)).map(compactSeg).join('')+'</div>').join('')+'</div></div>').join('');}
// the large strip: the thumbnail, the name, the detail, the wall time and the chip; a branch stage under its parent
function stripTile(s,row,col){const w=tileWord(s);
 return '<div class="'+tileClass(s)+'" style="grid-row:'+row+';grid-column:'+col+'"'+tileAttrs(s,w)+'>'+(s.generated?'<span class="tick"></span>':'')+(s.branch?'':'<div class="thumb'+(s.thumb?'':' empty')+'">'+(s.thumb?'<img src="'+esc(s.thumb)+'" alt="">':'')+'</div>')+'<div class="nm"><span class="label">'+esc(s.title)+'</span>'+hintBtn('stage.'+s.name)+'</div><div class="dt" title="'+esc(s.detail)+'">'+esc(s.detail||'')+'</div><div class="ft"><span class="data muted">'+(s.wall_s!=null?esc(fmtS(s.wall_s)):(s.state==='running'&&s.progress?'':'—'))+'</span>'+wordChip(w)+'</div></div>';}
function largeStrip(v,strip){const all=shownStages(v),main=all.filter(s=>!s.branch),col={},rows={};main.forEach((s,i)=>{col[s.name]=i+1;});strip.style.gridTemplateColumns='repeat('+main.length+',minmax(0,1fr))';
 return main.map(s=>stripTile(s,1,col[s.name])).join('')+all.filter(s=>s.branch).map(s=>{const c=col[s.parent]||1;rows[c]=(rows[c]||1)+1;return stripTile(s,rows[c],c);}).join('');}
function renderStrip(){const v=S.view,big=S.viewMode==='large';const ssig=JSON.stringify(shownStages(v).map(s=>[s.name,tileWord(s).t,s.detail,s.wall_s,s.thumb,s.generated,s.unchanged_from]))+'|'+S.stage+'|'+big+'|'+v.job.id;if(ssig===S.stripSig)return;S.stripSig=ssig;v.stages.forEach(x=>stageHint(x.name));const fk=focusKey($('#strip'));
 const strip=$('#strip');strip.className=big?'strip large':'strip';strip.style.gridTemplateColumns='';strip.innerHTML=big?largeStrip(v,strip):compactStrip(v);
 const tiles=[...strip.querySelectorAll('.stage')];const at=n=>tiles.find(x=>x.dataset.stage===n);
 // a key on a tile, or on the "?" inside it, stays the strip's: the arrows never step the scrubber (critique A2, minor 9)
 tiles.forEach(b=>{b.onclick=e=>{if(e.target.closest('.hint'))return;selectStage(b.dataset.stage);};b.onkeydown=e=>{e.stopPropagation();if(e.target.closest('.hint'))return;let t=null;
  const row=big?tiles.filter(x=>x.classList.contains('branch')===b.classList.contains('branch')):tiles;
  if(e.key==='ArrowRight'||e.key==='ArrowLeft')t=row[row.indexOf(b)+(e.key==='ArrowRight'?1:-1)];
  if(e.key==='ArrowDown'){const kids=v.stages.filter(s=>s.parent===b.dataset.stage);const k=kids.find(s=>s.branch)||kids[0];t=k&&at(k.name);}
  if(e.key==='ArrowUp'&&b.dataset.parent)t=at(b.dataset.parent);
  if(t){t.focus();e.preventDefault();}
  if(e.key==='Enter'||e.key===' '){b.click();e.preventDefault();}};});
 restoreFocus(strip,fk);}
function stageHint(name){const s=S.view.stages.find(x=>x.name===name);if(s&&S.reg)S.reg.hints['stage.'+name]={what:s.what,stage:name,source:s.backend||'the studio'};
 // where a run can start, the second look's tile says what that run does
 if(s&&S.reg&&name==='skeptic'&&!lookOff(S.view))Object.assign(S.reg.hints['stage.skeptic'],{what:lookStage().what,source:lookStage().backend});}
function stageOf(name){return S.view.stages.find(s=>s.name===name);}
// the compact strip, the large strip or the graph: the same stages, the same selection; the panel and the inspector follow
function setViewMode(m){S.viewMode=m;try{localStorage.setItem('studio_view',m)}catch(e){}applyViewMode();}
function applyViewMode(){const g=S.viewMode==='graph';$('#stripwrap').hidden=g;$('#graphwrap').hidden=!g;[['#viewStrip','strip'],['#viewLarge','large'],['#viewGraph','graph']].forEach(([q,m])=>$(q).setAttribute('aria-pressed',String(S.viewMode===m)));
 if(!S.view)return;if(g){S.graphSig=null;renderGraph();}else renderStrip();sizeFrame();}
$('#viewStrip').onclick=()=>setViewMode('strip');$('#viewLarge').onclick=()=>setViewMode('large');$('#viewGraph').onclick=()=>setViewMode('graph');
