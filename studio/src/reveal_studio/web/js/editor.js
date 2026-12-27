// editor.js: the editor, the view a job opens on (2026-12-27; the design note's section 7): the picture with the comparator,
// the timeline docked under it (timeline.js), and one panel on the right with two tabs, the properties and the director. It
// holds what you change and see; the tables, the records, the review page and the grades stay in the strip view.
//
// It adds no second copy of anything. The picture is the shared viewer inside #panel, the right panel is #inspector, and the
// forms are the plan editor's, the knob rows' and each flow's own. So there is one #viewerWrap, one #pe and one focus rule,
// and a form changed for the strip view is changed here. S.stage is always a stage the editor holds (edStage).
'use strict';
Object.assign(S,{edTab:'properties',tables:S.tables||null});
Object.assign(S.fold,{work:false,wholePlan:false,edPicture:true});
// the steps the editor holds; any other one opens in the strip view (strip.js selectStage)
const ED_TAKES=['registration','relation','plan','render','align','review','finish','skeptic'];
function edTakes(name){return ED_TAKES.includes(name);}
function edStage(v,want){const has=n=>v.stages.some(s=>s.name===n);if(v.job.flow==='align')return ['align','review','render','finish'].includes(want)?want:has('review')&&AL_MODES.some(m=>alHeld(v,m))?'review':'align';
 if(want==='registration'&&has(want)||v.job.flow==='loop'&&!v.prep&&!v.candidates.length)return 'registration';return want==='relation'&&has(want)?want:'render';}
// the stage whose viewer holds the picture, or null while there are only the photos
function edPicStage(v){const s=S.stage,clips=v.candidates.length>0;if(v.job.flow==='align')return s==='render'&&!alPlain(v).length?null:s;if(s==='render'&&clips)return 'render';
 if(v.job.flow==='loop')return v.prep?'registration':null;return v.job.flow==='pair'&&pairRel().exists?'relation':null;}
// a first cut that stopped with a question and has no clip: neither a setting nor a bar stands for anything yet (next.js)
function edStopped(v){return typeof cutAsks==='function'&&!!cutAsks(v);}
function edPlanFlow(){return ['loop','director','sequence'].includes(S.view.job.flow);}
function edSay(key){return ((S.reg.hints||{})[key]||{}).what||'';}
function edSeed(h){const f=S.view.job.flow;if(f==='align')return alSeed(AL_SEED[h]?h:'review');return Object.assign({wipe:50,onion:50,ab:'A'},h==='render'?{cmp:'single',a:'frame',b:f==='pair'?'k1':f==='director'?'last':'k0'}:{cmp:'single',a:'k0',b:'k1'});}

// ------------------------------------------------------------------ going to a step, inside the editor and out of it
function edGo(name){S.msg=null;S.ask=null;S.focusLater=null;setMsg('');S.stage=edStage(S.view,name);S.edTab=name==='skeptic'?'director':'properties';if(name!=='skeptic')TL.sel=null;renderPanel();renderInspector();renderNext();tlDraw();keepOpen();}
function edLeave(){S.viewMode='strip';S.stage='';applyViewMode();}
// the bar's "settings" opens the step's settings in the properties; its "read the log" is the strip view's
function edFold(stage,part){if(part!=='settings'||!edTakes(stage)){edLeave();return false;}if(S.stage!==stage||TL.sel||S.edTab!=='properties')edGo(stage);const f=document.querySelector('#inspector .ed-body input:not([type=range]),#inspector .ed-body select');focusQuiet(f);return true;}
function edTab(t){S.edTab=t;renderInspector();}

// ------------------------------------------------------------------ the picture
// what renderPanel (panels.js) draws for the open step while the editor is on
function edPanel(){const v=S.view,p=$('#panel'),ps=edPicStage(v),key=['ed',v.job.id,S.stage,ps].join(':');S.panelStage=key;
 if(v.job.flow==='align'){const same=p.dataset.ed===key&&$('#viewerWrap');if(!same){p.innerHTML=ps?'<div id="viewerWrap"></div>':'';p.dataset.ed=key;}if(!ps||ps!=='render'&&!alHeldOrPic(v,ps)){p.innerHTML='<div class="ed-photos">'+flowUI().panels[S.stage]()+'</div>';p.dataset.ed='';return;}flowUI().wire();return;}
 if(!ps){const words=v.job.flow==='loop'?null:PAIR_WORDS;p.innerHTML='<div class="ed-photos">'+(stageOf('render').state==='running'?'<p class="muted">'+RENDERS_HERE+'</p>':'')+photoFigures(v,words)+'</div>';p.dataset.ed='';return;}
 if(p.dataset.ed!==key||!$('#viewerWrap')){p.innerHTML='<div id="viewerWrap"></div>';p.dataset.ed=key;}
 if(ps==='render')showNewest();else renderViewer();}
function alHeldOrPic(v,ps){return ps==='align'?alHeld(v,alMode(v))||alMode(v)==='surface'&&!!alBefore(v):ps==='finish'?!!alDone(v)||alHeld(v,'surface')&&!!alAfter(v):alHeld(v,alMode(v));}
// ---- the takes: what the picture can show, as a row of pictures under it, newest first: every clip of the job, each named by what
// changed since the take before it, then the photos as lined up. The server says which one you kept and which is a preview
// (views/job.py); a preview leaves when a newer one comes, unless you kept it. The row keeps its height, so the picture does too.
function tkPhotos(v){const f=v.job.flow;return f==='loop'&&v.prep?[['registration','the stills, lined up']]:f==='pair'&&pairRel().exists?[['relation','the two photos']]:f==='align'?[['align','the fit on Before'],['review','before and after']].concat(alDone(v)?[['finish','the completed export']]:[]):[];}
function tkClips(v){return (v.job.flow==='align'?alPlain(v):v.candidates).slice().sort((a,b)=>a.mtime<b.mtime?1:-1);}
function tkWords(c){return !Array.isArray(c.what)?candLabel(c):c.what.length?mkCap(c.what.join(', ')):pvLook(c)?'A look':'The first take';}
function tkKind(c){const s=c.seconds||(c.frames&&c.fps?c.frames/c.fps:0);return [pvLook(c)?'preview':c.kind==='full'?'full size':'draft',s?(+(+s).toFixed(2))+' s':'',c.verdict?c.verdict.verdict:''].filter(Boolean).join(' · ');}
function tkShown(){const v=S.view;return viewStage()==='render'&&S.cand?S.cand.kind+':'+S.cand.name:'';}
function tkDraw(){const el=$('#edTakes'),v=S.view;if(!el||!v)return;if(edOn())clipSeen(v);const cs=edOn()?tkClips(v):[],ph=edOn()?tkPhotos(v):[],on=tkShown(),at=viewStage();el.hidden=!cs.length;if(!cs.length){el.tkHTML='';el.innerHTML='';return;}
 const cur=cs.find(c=>c.kind+':'+c.name===on),first=cur||cs[0],html='<div class="tk-row" role="group" aria-label="the takes of this job">'+cs.map(c=>{const id=c.kind+':'+c.name,u=c.thumb!==undefined?c.thumb:'/api/jobs/'+encodeURIComponent(v.job.id)+'/thumb/render/'+c.kind+'/'+encodeURIComponent(c.name);
   return '<button class="take'+(pvLook(c)?' look':'')+'" data-take="'+esc(id)+'" aria-pressed="'+(id===on)+'" tabindex="'+(c===first?0:-1)+'" data-hint="control.ed_take" title="'+esc(c.name)+'" aria-label="'+esc((c.kept?'kept: ':'')+tkWords(c)+', '+tkKind(c)+', '+c.name)+'">'+(u?'<img src="'+esc(u)+'" alt="" loading="lazy" draggable="false">':'<span class="tk-no"></span>')+'<span class="tk-t"><span class="tk-w">'+(c.kept?'<span class="tk-star" aria-hidden="true">★</span> ':'')+esc(tkWords(c))+'</span><span class="tk-k">'+esc(tkKind(c))+'</span></span></button>';}).join('')
  +ph.map(([s,t])=>'<button class="take word" data-take-stage="'+s+'" aria-pressed="'+(at===s)+'" tabindex="-1" data-hint="control.ed_take">'+esc(t)+'</button>').join('')+'</div><div class="tk-end">'+(cur?edKeep(cur):'')+'</div>';
 if(el.tkHTML!==html){const fk=focusKey(el),row=el.querySelector('.tk-row'),left=row?row.scrollLeft:0;el.tkHTML=html;el.innerHTML=html;el.querySelector('.tk-row').scrollLeft=left;restoreFocus(el,fk);}
 // the take on screen comes into view once, when it changed; after that the row stands where you left it
 const r=el.querySelector('.tk-row'),p=el.tkOn!==on&&r.clientWidth&&r.querySelector('[aria-pressed="true"]');if(!on)el.tkOn='';if(p){el.tkOn=on;const x=p.offsetLeft-r.offsetLeft;if(x<r.scrollLeft||x+p.offsetWidth>r.scrollLeft+r.clientWidth)r.scrollLeft=x-20;}}
function tkGo(b){TL.sel=null;TL.range=null;if(b.dataset.takeStage){edGo(b.dataset.takeStage);tkDraw();return;}const [k,...n]=b.dataset.take.split(':');stopPlay();if(S.vw.render&&S.vw.render.cmp==='single')S.vw.render.a='frame';S.cand={kind:k,name:n.join(':')};S.frame=0;edGo('render');tkDraw();}
$('#edTakes').addEventListener('click',e=>{const t=e.target.closest('.take'),k=e.target.closest('#edKeep');if(t)tkGo(t);else if(k)busy(k,()=>edKeepIt(k)).catch(x=>setMsg(plainReason(x.message),'bad'));});
// one Tab stop; the arrows go from take to take, and Enter shows one
$('#edTakes').addEventListener('keydown',e=>{const t=e.target.closest('.take'),d={ArrowRight:1,ArrowLeft:-1}[e.key];if(!t||!d)return;e.preventDefault();e.stopPropagation();const all=[...document.querySelectorAll('#edTakes .take')],n=all[all.indexOf(t)+d];if(n){all.forEach(x=>{x.tabIndex=x===n?0:-1;});focusQuiet(n);n.scrollIntoView({block:'nearest',inline:'nearest'});}});
// one press keeps the clip on screen, a preview too: it is a take from then on (jobs/grades.py keep_clip)
function edKeep(c){return c.kept?'<span class="tk-kept">★ kept</span>':'<button class="btn" id="edKeep" data-hint="control.keep_clip" data-kind="'+esc(c.kind)+'" data-name="'+esc(c.name)+'">keep this one</button>';}
async function edKeepIt(b){const c={kind:b.dataset.kind,name:b.dataset.name};if(typeof keepClip==='function')await keepClip(c);else{await api(jobUrl()+'/keep',c);setMsg('Kept.','ok');await openJob(S.jid,true);loadJobs();}tkDraw();}
function edNoTime(v){return v.job.flow==='loop'?(v.prep?'The timeline opens with the first plan.':'The timeline opens once the stills are lined up.'):v.job.flow==='align'?'The timeline opens with the first clip.':'The timeline opens with the first draft.';}
// a bar chosen while there is no clip: the picture shows the still it rests on
function edShowItem(it){const pt=(it.select||{}).pointer;if(tlClip()||S.view.job.flow!=='loop'||!pt||!PE.plan||!$('#cmpStack'))return;const st=getAt(PE.plan,pt)||{},k=st.key??st.to;if(typeof k==='number'){const s=vstate();s.a='k'+k;renderViewer();}}

// ------------------------------------------------------------------ the right panel
// Between a press on another job and its answer the view is still the old job's and no step is open: whatever comes late
// (a timeline, a working state, a plan) draws nothing then, and openJob draws the new job.
function edSide(){mkSync();if(S.view.job.id!==S.jid||!S.stage)return;const ins=$('#inspector'),v=S.view,at=ins.scrollTop,fk=focusKey(ins),dir=S.edTab==='director'&&!!stageOf('skeptic');inspectorOpen(true);edRecipeBack();
 // a flow without a second look has no director's tab, and one whose changes the timeline shows has no previews
 ins.innerHTML=(stageOf('skeptic')?'<div class="ed-tabs">'+seg([['properties','properties','control.ed_tab_properties'],['director','director'+(propsOpen(v).length?' · '+propsOpen(v).length:''),'control.ed_tab_director']],S.edTab,'data-edtab','the right panel')+'</div>':'')+(dir||mkOn()||flowUI().props||edStopped(v)?'':pvBar(v))+edBroken(v)+'<div id="edWork">'+workBox(v)+'</div><div class="ed-body">'+(dir?edDirector(v):edProps(v))+'</div>';
 ins.querySelectorAll('[data-edtab]').forEach(b=>b.onclick=()=>edTab(b.dataset.edtab));
 edRecipePut(v);if(!dir)edWireProps(v,ins);restoreFocus(ins,fk);ins.scrollTop=at;if(dir)drawLook();S.insSig=inspectorSig();}
// a file of the job that could not be read: the job opens all the same, and says which one (the job view's `broken`)
function edBroken(v){return (v.broken||[]).map(b=>'<p class="ed-off">'+chip('cannot be read','bad','chip.ed_broken')+' <span class="small"><b>'+esc(b.what)+'</b>: '+esc(plainReason(b.why))+'</span></p>').join('');}
// the list of changes alone, while a field under your hand keeps the rest of the panel as it is
function edWorkDraw(){const b=$('#edWork');if(b)b.innerHTML=workBox(S.view);}
function edHead(t,sub,key){return '<div class="ed-title"><h2>'+esc(t)+(key?hintBtn(key):'')+'</h2>'+(sub?'<span class="muted small">'+esc(sub)+'</span>':'')+'</div>';}
function edProps(v){if(mkOn())return mkProps();if(edStopped(v))return edHead('no clip yet')+'<p class="muted small">'+esc(edSay('editor.stopped'))+'</p>'+edRecipe(v);const it=tlSel(),flow=v.job.flow;if(flowUI().props)return flowUI().props(v,it);if(!it)return edWhole(v);
 if(it.track==='marks')return edMark(v,it);
 if(it.kind==='photo')return edHead(it.label,it.sub)+'<p class="muted small">The clip '+(it.a?'ends':'starts')+' on this photo, whole. It has no settings of its own.</p>';
 const sel=it.select||{},off=edOther();
 if(flow==='director')return edHead(tlName(it),String(it.sub||'').replace(/_/g,' '))+(off||edBeat(v,sel));
 if(sel.pointer)return edHead(it.label,it.sub,'region.plan_form')+(off||tlOps(it)+edPlanForm(v,sel));
 return edHead(it.label,it.sub)+off+settingsHTML(v,stageOf('render'));}
// an older clip: its bars are its own, and nothing on them can be changed until it is the one you edit
function edOther(){const go=((TL.model||{}).source||{}).go_on;return tlBaseDiffers()?'<p class="muted small">'+(edPlanFlow()?'You edit another plan or other settings':'You edit other settings')+' than the ones this clip was made from.'+(go?'':' No run of this job made it, so it can only be looked at.')+'</p>'+(go?'<div class="ed-acts"><button class="btn" data-tl="base" data-hint="control.tl_base">edit this clip</button></div>':''):'';}
// the settings of one bar of a loop, drawn by the plan editor's own rows
function edPlanForm(v,sel){if(!workOnBase(v))return edOwnPlan();const o=getAt(PE.plan,sel.pointer);if(!o)return '<p class="muted small">This part is not in the plan any more.</p>';PE.hits=planHits(PE.plan);const m=/^\/(timeline|effects)\/(\d+)$/.exec(sel.pointer);if(m)PE.sel={k:m[1]==='effects'?'fx':'step',i:+m[2]};return '<div id="pe">'+peFields(o,sel.pointer,sel.groups&&sel.groups.length?sel.groups:stepGroups(o))+'</div>';}
function edOwnPlan(){return PE.own?'<p class="muted small">The plan panel holds a plan you loaded there and did not save. Save it, or go back to this job\'s plan.</p><div class="ed-acts"><button class="btn" data-ed="plan" data-hint="control.next_fix">open the plan panel</button><button class="btn ghost" data-ed="reload" data-hint="control.ed_plan_back">back to this job\'s plan</button></div>':'<p class="muted small">Reading the plan…</p>';}
// the director's rows of one beat or of the end effect: the same rows as its --set table
function edBeat(v,sel){const st=dSt();dEnsurePlan(st);const c=dConcept(st);if(!c)return '<p class="muted small">'+(st.err?esc(st.err):'Reading the plan…')+'</p>';const rows=c.globals.concat(c.sky,c.transforms.flatMap(t=>t.rows)).filter(r=>(sel.keys||[]).includes(r.set_key)),it=tlSel()||{},e=it.edit||{},own=r=>e.start&&/(^|[._])window$/.test(r.set_key)&&e.start.change.key.startsWith(r.set_key+'[')||/\.skip$/.test(r.set_key),rest=rows.filter(r=>!own(r));return rows.length?edBeatTop(st,rows,e)+(rest.length?dRows(rest,st,'ed'):''):'<p class="muted small">The renderer reads no setting for this part.</p>';}
// The two ends of a beat as frames, and the switch that leaves it out: both post what the timeline's handles post
function edBeatTop(st,rows,e){const at=h=>Math.round(h.value*h.frames_per_unit),f=(id,h)=>'<input id="'+id+'" class="ed-frame" data-hint="'+esc((rows.find(r=>h.change.key.startsWith(r.set_key+'['))||{hint:'region.timeline'}).hint)+'" inputmode="numeric" value="'+at(h)+'" aria-label="'+(id==='edFrom'?'its first frame':'its last frame')+'" autocomplete="off">',skip=rows.find(r=>/\.skip$/.test(r.set_key)),on=skip&&(dHas(st.set,skip.set_key)?st.set[skip.set_key]:skip.default)===true;
 return '<div class="ed-beat">'+(e.start&&e.end?'<span>from frame</span>'+f('edFrom',e.start)+'<span>to</span>'+f('edTo',e.end):'')+(skip?'<label><input type="checkbox" id="edSkip" data-skip="'+esc(skip.set_key)+'" data-hint="'+esc(skip.hint)+'"'+(on?' checked':'')+'> leave this beat out</label>':'')+'</div>';}
function edWireBeat(it){const e=it.edit||{};[['#edFrom',e.start],['#edTo',e.end]].forEach(([q,h])=>{const n=$(q);if(!n||!h)return;n.onchange=()=>{const x=Number(n.value.trim());if(n.value.trim()===''||!Number.isFinite(x)){n.value=Math.round(h.value*h.frames_per_unit);return;}const to=+Math.min(h.max,Math.max(h.min,x/h.frames_per_unit)).toFixed(4);n.value=n.defaultValue=String(Math.round(to*h.frames_per_unit));if(!wkSame(to,h.value))sqPost(()=>tlSend([tlChange(h,to)]));};});
 const k=$('#edSkip');if(k)k.onchange=()=>{const key=k.dataset.skip,now=((wk().view||{}).effective||{}).set||{};sqPost(()=>workPost([{target:'set',stage:'render',key,from:now[key]??workSetBase(key)??null,to:k.checked}],{loud:true}));};}
// What the clip was made with, and the other recipes. next.js draws the line into #nextRecipe, which stands in the bar until there
// is a clip. From then on it stands here, with nothing chosen: the bar over the picture keeps one height, and the picture has the
// 43 to 61 px the line took. The node itself moves, so its buttons and its focus are the ones next.js made.
function edRecipe(v){return v.candidates.length?'<div class="ed-recipe" id="edRecipe"></div>':'';}
function edRecipeBack(){const r=$('#nextRecipe');if(r&&!$('#next').contains(r))$('#next').insertBefore(r,$('#nextBar'));}
function edRecipePut(v){const r=$('#nextRecipe'),to=$('#edRecipe');document.querySelector('.shell').classList.toggle('hasclip',v.candidates.length>0);if(r&&to)to.append(r);}
// nothing chosen: the whole clip
function edWhole(v){const s=stageOf(S.stage),flow=v.job.flow,say=TL.model&&tlItems().length&&flow!=='align'?'<p class="muted small">Press a bar on the timeline for its own settings.</p>':'';
 if(flow==='align')return edHead(s.title)+edRecipe(v)+edFlowPart(v)+settingsHTML(v,s);
 if(S.stage!=='render')return edHead(s.title,s.wall_s!=null?fmtS(s.wall_s):'','stage.'+s.name)+edRecipe(v)+(settingsHTML(v,s)||'<p class="muted small">'+esc(s.what)+'</p>');
 const plan=flow==='loop'&&workOnBase(v)?'<div id="pe"><div class="pe-faster ed-faster"><label class="label" for="peFaster">the whole loop</label><input id="peFaster" data-pf="faster" data-name="pe:faster" data-hint="control.plan_faster" inputmode="decimal" value="'+esc(PE.faster)+'"><span class="unit">% faster</span><button class="btn" data-pa="faster" data-pf="btn:faster" data-hint="control.plan_faster">apply</button></div><details class="more" data-fold="wholePlan"'+(S.fold.wholePlan?' open':'')+'><summary data-hint="region.plan_form">the whole plan: its sizes and limits</summary>'+peFields(PE.plan,'',['plan'])+'</details></div>':flow==='loop'&&PE.own?edOwnPlan():'';
 return edHead('the whole clip')+edRecipe(v)+edOther()+say+settingsHTML(v,s)+(plan?(PE.hits=planHits(PE.plan||{}),plan):'');}
// the align flow's side column: what lies over the picture, the outline and the boxes to keep; its controls of the comparator
// stand over the picture
function edFlowPart(v){const s=S.stage;if(!flowUI().side||s==='render')return s==='render'?(S.render&&flowUI().candActs?flowUI().candActs(S.render):''):'';if(s==='review'&&!alHeld(v,alMode(v)))return '';
 return '<details class="fold" data-fold="edPicture"'+(S.fold.edPicture?' open':'')+'><summary data-hint="region.ed_picture"><h3>On the picture</h3></summary><div class="foldbody ed-flow">'+flowUI().side({zoom:'',modes:'',ctl:''})+'</div></details>';}
function edMark(v,it){if(it.kind==='painted')return mkPainted(it);if(it.kind==='generated')return edHead('a generated still','at frame '+it.a)+(it.thumb?'<img class="ed-thumb" src="'+esc(it.thumb)+'" alt="">':'')+'<p class="small">'+esc(it.label)+'</p><p class="muted small">The plan names it; a model drew it.</p>';
 const f=tlFrameOf(it);return edHead('a fault you noted','at frame '+f+', '+tlTime(f))+'<label class="label muted" for="markText">what you see at this frame</label><input id="markText" class="ed-note" data-hint="control.mark_frame" value="'+esc(it.label||'')+'" data-v="'+esc(it.label||'')+'" autocomplete="off"><div class="ed-acts"><button class="btn ghost" data-ed="unmark" data-hint="control.unmark_frame">take it off</button></div>';}

function edWireProps(v,ins){if(mkOn()){mkWire(ins);return;}const it=tlSel();if(flowUI().wireProps&&(it||{}).track!=='marks'){flowUI().wireProps(v,it,ins);return;}if(!it||it.track==='clips'&&['pair','align'].includes(v.job.flow)){const s=stageOf(it?'render':S.stage);if(settingsHTML(v,s))wireSettings(v,s,ins);wireRecord(ins,s);}
 if(it&&v.job.flow==='director'&&it.track!=='marks')dWireSet(ins);const n=$('#markText');if(n){n.onchange=()=>{tlGo(tlFrameOf(it));tlMark(n.value).then(()=>{});};}
 if(it&&v.job.flow==='director'&&it.track!=='marks')edWireBeat(it);edSliders(ins);edPlaces(ins);edWas(ins);edTidy(ins);edActsOn(ins);edRoom(ins);}
// What the plan does not set stands behind one line, so the first screen of a bar is what it holds: its length, its kind, its
// ease and whatever else was written for it. A field you have to fill in, or changed, is never put away.
const ED_FIRST=['to','key','hold','n','method','ease','margin','z','amp'];
function edTidy(root){if(S.view.job.flow==='director'){edTidySet(root);return;}const pe=root.querySelector('#pe');if(!pe||!tlSel())return;const rest=[...pe.children].filter(r=>r.matches('.pe-row:not(.missing):not(.was)')&&!r.querySelector('[data-pa="clear"]')&&!r.querySelector('.pe-in:checked')&&!ED_FIRST.includes(r.dataset.key)&&!r.matches('.needed'));if(rest.length<3)return;
 const d=document.createElement('details');d.className='more';d.dataset.fold='planRest';d.open=!!S.fold.planRest;d.innerHTML='<summary data-hint="control.more_settings">'+count(rest.length,'more setting')+', not set</summary>';pe.append(d);d.append(...rest);}
// the director's rows: the beat's name leaves each key, and the settings that have a range or a change stand first
function edTidySet(root){const t=root.querySelector('table.d-set'),it=tlSel();if(!t||!it)return;const rest=[];t.querySelectorAll('tr').forEach(r=>{const k=r.children[1],key=(r.querySelector('[data-set]')||{dataset:{}}).dataset.set||'';const say=calledOf((r.querySelector('.hint')||{dataset:{}}).dataset.hint||'');if(k&&k.firstChild&&k.firstChild.nodeType===3){const own=k.firstChild.textContent.replace(it.label+'.','');k.firstChild.replaceWith(Object.assign(document.createElement('span'),{className:say?'said':'',textContent:say||own}));k.firstChild.dataset.key=own;}const def=r.children[2];if(def&&/^(null|"")$/.test(def.textContent))def.textContent='not set';r.querySelectorAll('select.dSetVal[data-type="bool"] option').forEach(o=>{o.textContent=o.value==='true'?'yes':'no';});
  if(r.querySelector('td')&&!r.querySelector('.slide,.dSetOn:checked')&&!/(window|skip|kind)$/.test(key))rest.push(r);});if(rest.length<3)return;
 const d=document.createElement('details');d.className='more';d.dataset.fold='planRest';d.open=!!S.fold.planRest;d.innerHTML='<summary data-hint="control.more_settings">'+count(rest.length,'more setting')+'</summary><table class="d-set"><tbody><tr></tr></tbody></table>';t.after(d);d.querySelector('tbody').append(...rest);}
// ---- a number whose range is known is a slider beside its field (registry/ranges.py)
function sliderOf(key,type){const r=edOn()&&(type==='int'||type==='float')&&S.tables&&(S.tables.ranges||{})[key];return r?[r.min,r.max,r.step]:null;}
const ED_FIELDS={dSec:'render.seconds',dFps:'render.fps',dFull:'render.max_long',dPlan:'render.plan',dConcept:'render.concept'};
function edKeyOf(el){if(!el)return null;if(ED_FIELDS[el.id])return ED_FIELDS[el.id];if(el.dataset.path)return el.dataset.path;if(el.dataset.set)return el.dataset.hint;if(el.dataset.alk)return el.dataset.alk;const m=/^knob\.(.+)$/.exec(el.dataset.hint||'');if(m)return m[1];return el.dataset.tuneN?'align.'+el.dataset.tuneN:null;}
function edSliders(root){root.querySelectorAll('.pe-in:not(.pe-num):not([type=checkbox]),.dSetVal,#dSec,#dFps').forEach(n=>{if(n.tagName!=='INPUT')return;const r=((S.tables||{}).ranges||{})[edKeyOf(n)];if(!r||n.closest('.slide'))return;const val=n.value.trim()===''?Number(n.placeholder):Number(n.value);if(!Number.isFinite(val))return;
  const w=document.createElement('span');w.className='slide';n.before(w);w.append(n);w.insertAdjacentHTML('afterbegin','<input type="range" class="ed-slide" min="'+r.min+'" max="'+r.max+'" step="'+r.step+'" value="'+val+'" tabindex="-1" data-hint="'+esc(n.dataset.hint||'')+'" aria-label="'+esc(n.getAttribute('aria-label')||n.id)+'">');
  const s=w.firstChild;s.oninput=()=>{n.value=s.value;edFocus(n);};s.onchange=()=>{n.value=s.value;n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));};});}
// ---- the value before your change, beside a setting of the plan; a step that moved has none
function edWas(root){if(!PE.plan||!PE.base||S.view.job.flow!=='loop')return;const base=JSON.parse(PE.base),same=k=>((base[k]||[]).length===((PE.plan[k]||[]).length));const seen=new Set();
 root.querySelectorAll('#pe .pe-row [data-ptr]').forEach(el=>{const p=el.dataset.ptr,row=el.closest('.pe-row');if(seen.has(p)||!row)return;seen.add(p);const m=/^\/(timeline|effects)\//.exec(p);if(m&&!same(m[1]))return;const a=getAt(base,p),b=getAt(PE.plan,p);if(wkSame(a,b))return;row.classList.add('was');
  row.querySelector('.pe-d').insertAdjacentHTML('beforebegin','<div class="ed-was"><span class="data">was '+esc(a===undefined?'not set':workVal(a))+'</span> <button class="btn ghost" data-ed="back" data-back="'+esc(p)+'" data-hint="control.knob_reset" aria-label="put back '+esc(p.split('/').pop())+'">reset</button></div>');});}

// ------------------------------------------------------------------ a setting and its place on the picture
// The row of `affects` for the setting under the focus: its items on the timeline, its box or its point on the picture. The
// numbers are the plan's, so what is drawn is what the next run reads.
function edFocus(el){const key=edKeyOf(el),a=key&&S.tables&&(S.tables.affects||{})[key];const was=JSON.stringify(TL.lit);TL.lit=a?{items:a.items||[],region:a.region,shows:a.shows,ptr:el.dataset.ptr||'',units:edUnits(el)}:null;if(JSON.stringify(TL.lit)===was&&!(a&&el.dataset.ptr))return;tlLight();if($('#cmpStack'))applyCompare();}
// Beside a setting stands what it acts on, but only where that is less than the whole clip or the chosen bar: a box or a point it
// reads, the transitions, the end. A setting that cannot act on this clip is dim and says why in the same place (`acts`).
const ED_ON={leg:'the transitions',chain:'the transitions',effect:'the end of the clip'};
function edActWord(a,el){const kinds=a.items||[];if(!a.shows)return '';
 if(Array.isArray(a.region)){const own=el.dataset.path,e=own&&peSchema().entries.find(x=>x.path===own.replace(/[^.]+$/,a.region[0]));return a.region.length===2||e&&e.type==='point'?'the point on the picture':'the box on the picture';}
 return tlSel()||kinds.length>2||kinds.includes('hold')||kinds.includes('beat')?'':ED_ON[kinds[0]]||'';}
// a setting's answer from the server: whether it acts on the clip as it is set now, and why not
function edActs(key){const a=((S.tables||{}).affects||{})[key];return a&&a.acts&&a.acts.ok===false?a.acts.why||'':'';}
function edActsOn(root){const rows=(S.tables||{}).affects||{};root.querySelectorAll('.ed-body input,.ed-body select,.ed-body textarea').forEach(el=>{const key=edKeyOf(el),a=key&&rows[key],off=a?edActs(key):'',w=a&&(off||edActWord(a,el));if(!w)return;
  const pe=el.closest('.pe-row'),tr=el.closest('table.d-set tr'),kn=el.closest('.knob'),lab=!pe&&!tr&&!kn&&el.id&&root.querySelector('label[for="'+CSS.escape(el.id)+'"]'),host=pe?pe.querySelector('.pe-k'):tr?tr.children[1]:kn?kn.querySelector('.key'):lab;
  if(off)(pe||tr||kn||el).classList.add('idle');if(host&&!host.querySelector('.ed-on'))host.insertAdjacentHTML('beforeend','<span class="ed-on'+(off?' why':'')+'"'+(off?'':' data-hint="region.acts_on"')+'>'+esc(w)+'</span>');});}
// Where the panel has room to spare, the settings behind "more" stand open; a fold you closed by hand stays closed.
function edRoom(ins){S.foldHand=S.foldHand||{};ins.querySelectorAll('.ed-body details.more[data-fold]').forEach(d=>{const f=d.dataset.fold;if(d.open||S.foldHand[f]||f==='command')return;d.dataset.auto='1';d.open=true;if(ins.scrollHeight>ins.clientHeight){d.open=false;delete d.dataset.auto;}});}
function edUnits(el){const e=el.dataset.path&&peSchema().entries.find(x=>x.path===el.dataset.path);return e&&(e.type==='box'||e.type==='point')?e.units:null;}
// the pixels a plan's box is read in, as the picture on screen shows them: the canvas, less the plan's own centre crop
function edSpace(px){const v=S.view,c=(v.prep||{}).canvas||[1,1],A=srcOf(vstate().a),k=A&&A.id==='frame'&&PE.plan&&+PE.plan.crop>0?+PE.plan.crop:1,W=px?c[0]:10000,H=px?c[1]:10000;return [W*(1-k)/2,H*(1-k)/2,W*k,H*k];}
function edIsCanvas(A){return !!A&&(A.id==='frame'||/^k\d+$/.test(A.id));}
function edOver(A){const stack=$('#cmpStack');if(!stack)return;const L=TL.lit;let svg='';stack.classList.toggle('whole',!!L&&L.region==='frame');
 if(L&&Array.isArray(L.region)&&L.ptr&&PE.plan&&edIsCanvas(A)){const at=L.ptr.replace(/\/[^/]+$/,''),px=L.units==='prep-canvas px'||/\/objects\/\d+$/.test(at),k=px?1:10000,vals=L.region.map(n=>getAt(PE.plan,at+'/'+n)),sp=edSpace(px);
  if(L.region.length===2&&vals.every(x=>typeof x==='number'))svg=edDot(vals[0]*k,vals[1]*k,sp);
  else if(Array.isArray(vals[0])&&vals[0].length===4&&vals[0].every(x=>typeof x==='number')){const b=vals[0].map(x=>x*k),d=linePath(boxPts([b[0],b[1]],[b[2],b[3]]),true);svg='<path class="case" d="'+d+'"/><path class="line" d="'+d+'"/>';}
  else if(Array.isArray(vals[0])&&vals[0].length===2)svg=edDot(vals[0][0]*k,vals[0][1]*k,sp);
  if(svg)svg='<svg class="edov alsvg" preserveAspectRatio="none" viewBox="'+sp.join(' ')+'" aria-hidden="true">'+svg+'</svg>';}
 if((stack.edOver||'')!==svg){stack.edOver=svg;stack.querySelectorAll('.edov').forEach(x=>x.remove());if(svg)$('#cmpDiff').insertAdjacentHTML('afterend',svg);}}
function edDot(x,y,sp){const d='M'+x+' '+sp[1]+'V'+(sp[1]+sp[3])+'M'+sp[0]+' '+y+'H'+(sp[0]+sp[2]);return '<path class="case" d="'+d+'"/><path class="line" d="'+d+'"/>';}
// a box or a point of the plan is drawn on the picture, beside its numbers
function edPlaces(root){root.querySelectorAll('#pe .pe-nums').forEach(n=>{const el=n.querySelector('.pe-num'),e=peSchema().entries.find(x=>x.path===el.dataset.path);if(!e||!['canvas fractions','prep-canvas px'].includes(e.units))return;const can=!!$('#cmpStack')&&edIsCanvas(srcOf(vstate().a));
  n.insertAdjacentHTML('afterend','<button class="btn ghost ed-place" data-ed="place" data-ptr="'+esc(el.dataset.ptr)+'" data-path="'+esc(e.path)+'" data-hint="control.ed_place"'+(can?'':' disabled title="show the clip or a lined-up still first"')+'>'+(e.type==='box'?'draw it on the picture':'press it on the picture')+'</button>');});
 // two numbers that make one point (a breath's centre) take one press
 const cx=root.querySelector('#pe [data-ptr$="/cx"]'),cy=root.querySelector('#pe [data-ptr$="/cy"]');if(cx&&cy)cy.closest('.pe-row').insertAdjacentHTML('beforeend','<div class="pe-v ed-placerow"><button class="btn ghost ed-place" data-ed="place" data-ptr="'+esc(cx.dataset.ptr)+'" data-pair="'+esc(cy.dataset.ptr)+'" data-hint="control.ed_place">press the centre on the picture</button></div>');}
function edPlace(b){const p=b.dataset.ptr,e=b.dataset.path?peSchema().entries.find(x=>x.path===b.dataset.path):null,px=!!e&&e.units==='prep-canvas px',k=px?1:10000,sp=edSpace(px),st=vstate(),back='[data-ed="place"][data-ptr="'+CSS.escape(p)+'"]',r4=x=>+(x/k).toFixed(4);stopPlay();if(st.cmp!=='single'){st.cmp='single';renderViewer();}
 const put=vals=>{const next=peClone(PE.plan);vals.forEach(([q,x])=>setAt(next,q,x));peCommit(next);};
 if(e&&e.type==='box'){drawStart({key:'edbox',kind:'box',space:sp,hint:'control.box_save',save:'use this box',back,say:e.key==='box'?'Draw the box.':'Draw the '+e.key.replace(/_/g,' ')+'.',why:'Drag over it, or press two opposite corners.',done:pts=>{const xs=pts.map(q=>q[0]).sort((x,y)=>x-y),ys=pts.map(q=>q[1]).sort((x,y)=>x-y);put([[p,[r4(xs[0]),r4(ys[0]),r4(xs[1]),r4(ys[1])]]]);},after:()=>{renderNext();}});return;}
 // a point is one press: a crosshair over the picture until then
 const stack=$('#cmpStack');stack.classList.add('pointing');const end=()=>{stack.classList.remove('pointing');stack.removeEventListener('pointerdown',take,true);document.removeEventListener('keydown',esc_,true);if(S.ask&&S.ask.key==='edpoint')S.ask=null;renderNext();const f=document.querySelector(back);if(f)focusQuiet(f);};
 const take=ev=>{ev.preventDefault();ev.stopPropagation();const q=stack.getBoundingClientRect(),x=r4(sp[0]+(ev.clientX-q.left)/q.width*sp[2]),y=r4(sp[1]+(ev.clientY-q.top)/q.height*sp[3]);put(b.dataset.pair?[[p,x],[b.dataset.pair,y]]:[[p,[x,y]]]);end();},esc_=ev=>{if(ev.key==='Escape'){ev.preventDefault();ev.stopPropagation();end();}};
 stack.addEventListener('pointerdown',take,true);document.addEventListener('keydown',esc_,true);S.ask={key:'edpoint',say:'Press the point on the picture.',why:'Its two numbers stay in the field, where you can type them too.',act:null,also:[{id:'pointCancel',label:'cancel',hint:'control.align_draw_cancel',must:true,run:end}]};renderNext();}

// ------------------------------------------------------------------ the director's tab: your words, what Claude says, what it did
function edBrief(){return ((flowUI().review||{}).brief||'#alSkBrief').slice(1);}
// (look.js draws it: the words, the presses under them, what Claude said and the proposals)
function edDirector(v){return lookTab(v,edBrief());}

// ------------------------------------------------------------------ the right panel's own presses, and those of the parts it borrows
const ED_ACT={discard:()=>workDrop(null),drop:b=>workDrop([workPending()[+b.dataset.i]]),unhold:()=>workUndo(),requests:()=>{edLeave();selectStage('skeptic');},plan:()=>{edLeave();selectStage('plan');},
 reload:()=>{PE.own=false;PE.plan=null;wk().plan=null;workTake(S.jid,wk().view);},unmark:()=>{const it=tlSel();tlGo(tlFrameOf(it));return tlMark();},place:b=>edPlace(b),
 back:b=>{const p=b.dataset.back,was=getAt(JSON.parse(PE.base),p),next=peClone(PE.plan);if(was===undefined)delAt(next,p);else setAt(next,p,was);peCommit(next);}};
$('#inspector').addEventListener('click',e=>{const b=e.target.closest('[data-ed]');if(!b||b.disabled||!edOn())return;e.preventDefault();e.stopPropagation();const fn=ED_ACT[b.dataset.ed];if(['discard','drop','unmark'].includes(b.dataset.ed))busy(b,async()=>fn(b)).catch(x=>setMsg(plainReason(x.message),'bad'));else fn(b);});
// the second look's own buttons stand in the tab too, and its panel's handlers listen on #panel
$('#inspector').addEventListener('click',e=>{const b=e.target.closest('[data-look]');if(b)busy(b,()=>startLook(b.dataset.look,S.jid));});
$('#inspector').addEventListener('change',e=>{if(e.target.id==='lookModel')S.lookModel=e.target.value;});
$('#inspector').addEventListener('input',e=>{if(e.target.matches('.ed-words'))S.edWords=e.target.value;});
$('#inspector').addEventListener('toggle',e=>{const f=e.target.dataset&&e.target.dataset.fold;if(edOn()&&f&&f!=='record'&&!e.target.dataset.auto)S.fold[f]=e.target.open;},true);
$('#inspector').addEventListener('click',e=>{const m=e.target.closest('summary'),d=m&&m.parentElement;if(d&&d.dataset.fold&&!e.target.closest('button')){(S.foldHand=S.foldHand||{})[d.dataset.fold]=true;S.fold[d.dataset.fold]=!d.open;}},true);
// another method takes other keys, so the server writes the step anew instead of leaving the old ones in it
$('#inspector').addEventListener('change',e=>{const t=e.target,m=edOn()&&/^\/timeline\/(\d+)\/method$/.exec(t.dataset.ptr||''),it=m&&tlSel();if(!it||!(it.edit||{}).set_method)return;e.stopPropagation();tlOp('set_method',it.id,{method:t.value===''?'rife':JSON.parse(t.value)});},true);
$('#inspector').addEventListener('focusin',e=>{if(edOn())edFocus(e.target);});
$('#inspector').addEventListener('focusout',e=>{if(!edOn())return;setTimeout(()=>{if(!$('#inspector').contains(document.activeElement)&&TL.lit&&!drawing()){TL.lit=null;tlLight();if($('#cmpStack'))applyCompare();}},0);});

// the keys list of the start screen
$('#keys').insertAdjacentHTML('beforeend','<h3>The editor</h3><table>'+[['← →','the playhead, one frame; with Shift, ten'],['Space','plays or pauses, on a bar too'],['↑ ↓','from bar to bar on the timeline'],['[  ]','the chosen bar one frame shorter or longer'],['Delete','takes the chosen point, bar or fault away'],['double press','on the line of the chosen leg: a point that sets its pace'],['Tab','from the chosen leg to the points of its pace; the arrows move one, with Shift five times as far'],['⌘Z  ⇧⌘Z','takes your last change back, and brings it again'],['Esc','lets go of the chosen point, then of the bar']].map(([k,d])=>'<tr><td class="data">'+esc(k)+'</td><td>'+esc(d)+'</td></tr>').join('')+'</table>');
