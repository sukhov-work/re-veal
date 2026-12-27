// inspector.js: the inspector, in three parts that fold (structure 2 of the critique of 2026-12-26): Settings (the open
// stage's main knobs, then "more settings"), Numbers (the shown render's measures) and Record (the latest record with its
// log and command, the history, the render's provenance), which opens by itself after a failure. With nothing to show the
// column closes and the panel takes its width. The run buttons are in the next bar (next.js).
'use strict';
Object.assign(S,{fold:{settings:true,numbers:true,diag:false,record:false,more:false},foldSeen:null});
function knobState(v,s){return S.knobs[v.job.id+'/'+s.name]||(S.knobs[v.job.id+'/'+s.name]={});}
// a knob's value before you touch it: the last run's, else the default; a loop's render takes the plan of its next step
// (knobNow, changes.js, is the value the next run takes: with what you changed since, from this tab or from the job's folder)
// Where the job's folder keeps changes, that value is the one the changes stand on: the last run may be a preview, which
// holds them already.
function knobBase(s,k){const v=S.view,at=workPlanRef(v,s,k);if(at!==null){const c=workPending(v).find(c=>c.target==='knob'&&c.stage==='render'&&c.key==='plan');return c?c.from:at;}if(k.type==='plan'&&v.job.flow==='loop')return loopPlanRef(v);const e=workEff(v,s.name,k.key);if(e!==undefined){const c=workPending(v).find(c=>c.target==='knob'&&c.stage===s.name&&c.key===k.key);return c?c.from:e;}const last=s.latest_knobs||{};return (k.key!=='name'&&last[k.key]!==undefined)?last[k.key]:k.default;}
function foldPart(name,title,hint,body,open,tail){return body?'<details class="fold" data-fold="'+name+'"'+(open?' open':'')+'><summary data-hint="'+esc(hint)+'"><h3>'+esc(title)+'</h3>'+(tail?'<span class="muted label">'+tail+'</span>':'')+'</summary><div class="foldbody">'+body+'</div></details>':'';}
// The inspector rebuilds by innerHTML; the focused control comes back by its data attributes (Fable review F3), and
// each knob's field carries the knob's hint key and its name (critique A2, P2 11 and 13).
function renderInspector(){if(!S.view)applyViewMode(true);if(edOn()){edSide();return;}edRecipeBack();const ins=$('#inspector'),v=S.view,s=v&&stageOf(S.stage);if(!s||JUDGE.includes(s.name)){ins.innerHTML='';inspectorOpen(false);S.insSig=inspectorSig();return;}const fk=focusKey(ins);
 const latest=s.latest?s.history.find(x=>x.id===s.latest):null;const settings=settingsHTML(v,s);
 const shows=S.render&&(flowUI().axis||AXIS_STAGES).includes(S.stage),nums=flowUI().numbers,numbers=nums?nums(s):(shows&&flowUI().measures?flowUI().measures(S.render):'');
 const record=recordBody(s)+(shows&&flowUI().record?flowUI().record(S.render):'');
 // a failure opens its record once; after you fold it, it stays folded for that run
 const bad=latest&&['failed','lost','refused'].includes(latest.state)&&S.foldSeen!==latest.id;
 ins.innerHTML=foldPart('settings','Settings','region.settings',settings,S.fold.settings)+foldPart(nums?'diag':'numbers','Numbers','region.numbers',numbers,S.fold[nums?'diag':'numbers'])+foldPart('record','Record','region.record',record,S.fold.record||bad,latest&&latest.wall_s!=null?esc(fmtS(latest.wall_s)):'');
 inspectorOpen(!!ins.innerHTML);
 wireRecord(ins,s);
 if(latest&&(S.fold.record||bad))loadRecord(latest.id);
 wireSettings(v,s,ins);
 restoreFocus(ins,fk);S.insSig=inspectorSig();}
// the settings of a stage, a flow's own rows or the knob rows: the inspector's first part, and the editor's properties
function flowSettings(s){const own=flowUI().settings;return own?own(s):null;}
function settingsHTML(v,s){const set=flowSettings(s);return set!=null?set:(s.kind==='script'&&s.name!=='page'&&s.knobs.length?knobRows(v,s):'');}
function wireSettings(v,s,root){wireKnobs(v,s,root);if(flowSettings(s)!=null&&flowUI().wireSettings)flowUI().wireSettings(s);}
// a stage's latest record and its history; the log and the command are read when the part opens
function recordBody(s){const latest=s.latest?s.history.find(x=>x.id===s.latest):null;return (latest?'<section><h3>Latest record</h3><div class="data">'+esc(latest.id)+'</div><div>'+stateChip(latest.state)+' <span class="muted">'+esc(String(latest.started).replace('T',' ').slice(0,19))+'</span>'+(latest.wall_s!=null?' <span class="data">'+esc(fmtS(latest.wall_s))+'</span>':'')+'</div>'+(latest.reason?'<div class="muted reason">'+esc(latest.reason)+'</div>':'')+'<div id="recDetail"></div></section>':'')
  +(s.history.length>1?'<section><h3>History</h3>'+s.history.slice().reverse().map(x=>'<div class="kv"><span class="data">'+esc(x.id)+'</span>'+stateChip(x.state)+'</div>').join('')+'</section>':'');}
// Your press on a part's line is kept for every stage; a part that opened by itself after a failure is not (the toggle
// event cannot tell the two apart, since it also fires for a part drawn open).
function wireRecord(root,s){root.querySelectorAll('details[data-fold]>summary').forEach(m=>{m.onclick=()=>{const d=m.parentElement,on=!d.open;S.fold[d.dataset.fold]=on;if(d.dataset.fold==='record'&&s){S.foldSeen=s.latest;if(on&&s.latest)loadRecord(s.latest);}};});
 // opened by any other means (the browser's own find, a script), the record is read too
 const rec=root.querySelector('details[data-fold="record"]');if(rec&&s&&s.latest)rec.ontoggle=()=>{const d=$('#recDetail');if(rec.open&&d&&!d.innerHTML)loadRecord(s.latest);};
 if(root.id==='panel'&&S.fold.record&&s&&s.latest)loadRecord(s.latest);}
function inspectorOpen(on){const ins=$('#inspector'),sh=document.querySelector('.shell');if(edOn())on=true;if(ins.hidden===!on&&sh.classList.contains('wide')===!on)return;ins.hidden=!on;sh.classList.toggle('wide',!on);sizeFrame();if(S.render&&$('#plots'))plots();}
// The knob rows: the stage's main ones, then the rest behind "N more settings". A knob's sentence, its default and the
// last run's value are in its hint; a changed row prints its default with a reset.
function knobRows(v,s){const main=(flowUI().main||{})[s.name],K=knobState(v,s);const changed=k=>knobChanged(v,s,k);
 const first=main?s.knobs.filter(k=>main.includes(k.key)):s.knobs,more=main?s.knobs.filter(k=>!main.includes(k.key)):[];const n=more.filter(changed).length;const row=k=>knobRow(v,s,k,K,changed(k));
 return first.map(row).join('')+(more.length?'<details class="more" data-fold="more"'+(S.fold.more?' open':'')+'><summary data-hint="control.more_settings">'+count(more.length,'more setting')+(n?', <b>'+n+' changed</b>':'')+'</summary>'+more.map(row).join('')+'</details>':'');}
const WIDE_KNOBS=['plan','render','lock_window','windows','anchors'];  // a name or a list of boxes takes the column's width (T121)
function knobRow(v,s,k,K,changed){const base=knobBase(s,k),val=knobNow(v,s,k);const id='knob_'+s.name+'_'+k.key;
 return '<div class="knob'+(WIDE_KNOBS.includes(k.key)?' wide':'')+'"><span class="key'+(changed?' changed':'')+'"><label for="'+esc(id)+'" data-hint="knob.'+esc(s.name)+'.'+esc(k.key)+'">'+saidKey(s.name+'.'+k.key,k.key)+'</label><button class="hint" data-hint="knob.'+esc(s.name)+'.'+esc(k.key)+'" data-knob=\''+esc(JSON.stringify(k))+'\' tabindex="-1" aria-label="about '+esc(calledOf(s.name+'.'+k.key)||k.key)+'">?</button></span>'+knobInput(v,s,k,val,' id="'+esc(id)+'" data-knob="'+esc(k.key)+'" data-hint="knob.'+esc(s.name)+'.'+esc(k.key)+'"')+rulingChips(s.name,k.key,val)+(k.type==='plan'&&val?planChip(v,val):'')+boxButton(s,k)
  +(changed?'<span class="def">'+(base===''||base==null?'was empty':'was '+esc(typeof base==='string'?base:JSON.stringify(base)))+' <button class="btn ghost" data-reset="'+esc(k.key)+'" data-hint="control.knob_reset" aria-label="reset '+esc(calledOf(s.name+'.'+k.key)||k.key)+'">reset</button></span>':'')+'</div>';}
// A knob's control: a box for a yes or no, a list for a closed set, a slider beside the number for a stated range
// (DESIGN.md, Inputs), else a field. A long value reads whole in its title (T121).
function knobInput(v,s,k,val,at){const text=k.type==='object'&&typeof val==='object'?JSON.stringify(val):String(val==null?'':val),whole=text.length>18?' title="'+esc(text)+'"':'';
 if(k.type==='bool')return '<input type="checkbox"'+at+(val?' checked':'')+'>';
 if(k.type==='plan')return planSelect(v,val,at);
 if(s.name==='measure'&&k.key==='render')return '<select'+at+whole+'><option value="">choose a render</option>'+v.candidates.map(c=>{const ref=c.kind+':'+c.name;return '<option value="'+esc(ref)+'"'+(val===ref?' selected':'')+'>'+esc(candLabel(c))+'</option>';}).join('')+'</select>';
 if(k.choices)return '<select'+at+whole+'>'+k.choices.map(c=>'<option value="'+esc(c)+'"'+(c===val?' selected':'')+'>'+esc(c===''?'as the tool finds it':c)+'</option>').join('')+'</select>';
 const rg=k.range||sliderOf(s.name+'.'+k.key,k.type);if(rg){const [lo,hi]=rg,step=rg[2]||(k.type==='int'?1:(hi-lo>2?0.1:0.01));return '<span class="slide"><input type="range" data-slide="'+esc(k.key)+'" data-hint="knob.'+esc(s.name)+'.'+esc(k.key)+'" min="'+lo+'" max="'+hi+'" step="'+step+'" value="'+esc(text)+'" aria-label="'+esc(calledOf(s.name+'.'+k.key)||k.key)+'" tabindex="-1"><input'+at+' inputmode="decimal" value="'+esc(text)+'"></span>';}
 const ph=k.key==='draft'?String(DRAFT_LONG):(k.key==='name'?'named for you':'');const shown=k.key==='draft'&&!(val>0)?'':text;
 return '<input'+at+' value="'+esc(shown)+'"'+whole+(ph?' placeholder="'+esc(ph)+'"':'')+(k.type==='int'||k.type==='float'?' inputmode="decimal"':'')+' spellcheck="false">';}
// a box is drawn on the picture it is read in (viewer.js drawBox), or typed as before (backlog T148)
function boxButton(s,k){if(S.view.job.flow!=='loop'||!(BOX_KNOBS[s.name]||[]).includes(k.key))return '';const off=boxOff(s.name);
 return '<button class="btn ghost boxdraw" data-box="'+esc(k.key)+'" data-hint="control.box_draw"'+(off?' disabled title="'+esc(off)+'"':'')+'>draw a box…</button>'+(off?'<span class="def">'+esc(off)+'</span>':'');}
function planSelect(v,val,at){const opt=(p,t)=>'<option value="'+esc(p.ref)+'"'+(val===p.ref?' selected':'')+'>'+esc(t)+'</option>';const lib=v.frozen_plans||[];
 return '<select'+at+' title="'+esc(val)+'"><option value="">choose a plan</option>'+(v.plans.length?'<optgroup label="saved in this job">'+v.plans.map(p=>opt(p,p.name)).join('')+'</optgroup>':'')+(lib.length?'<optgroup label="from the plan library">'+lib.map(p=>opt(p,p.name+(p.seq&&p.seq!==v.job.seq?', for '+p.seq:''))).join('')+'</optgroup>':'')+'</select>';}
// a plan written for another scene carries a chip; a saved plan is read once to know
function planChip(v,ref){const lib=(v.frozen_plans||[]).find(p=>p.ref===ref);let odd=null;if(lib)odd=lib.seq&&lib.seq!==v.job.seq?lib.seq:null;else{const p=S.plans[v.job.id+'/'+ref];if(!p)planOf(ref).then(()=>{if(!typing($('#inspector')))renderInspector();}).catch(()=>{S.plans[v.job.id+'/'+ref]={};});else odd=p.seq&&p.seq!==v.job.seq?p.seq:null;}
 return odd?'<span class="def">'+chip('written for '+odd,'bad','chip.other_scene')+'</span>':'';}
function wireKnobs(v,s,ins){const K=knobState(v,s);const read=(k,el)=>k.type==='bool'?el.checked:(k.type==='int'?parseInt(el.value||k.default,10):(k.type==='float'?parseFloat(el.value||k.default):el.value));
 const set=(k,x)=>{if(typeof x==='number'&&isNaN(x)){setMsg(mkCap(calledOf(s.name+'.'+k.key)||k.key)+' takes a number.','bad');return;}setMsg('');// a press that leaves the field ends on the button it began on: the panel is drawn once the pointer is up (sequence.js sqPost)
  if(workPlanRef(v,s,k)!==null){sqPost(()=>workPlanSet(v,x));return;}K[k.key]=x;sqPost(()=>{const p=workKnob(v,s,k);renderInspector();renderNext();return p;});};
 ins.querySelectorAll('.knob [data-knob]:not(.hint)').forEach(i=>{i.onchange=()=>{const k=s.knobs.find(k=>k.key===i.dataset.knob);set(k,read(k,i));};});
 ins.querySelectorAll('[data-slide]').forEach(r=>{const k=s.knobs.find(k=>k.key===r.dataset.slide),n=ins.querySelector('.knob [data-knob="'+k.key+'"]:not(.hint)');r.oninput=()=>{n.value=r.value;};r.onchange=()=>set(k,read(k,r));});
 ins.querySelectorAll('[data-box]').forEach(b=>{b.onclick=()=>drawBox(s.name,b.dataset.box);});
 ins.querySelectorAll('[data-reset]').forEach(b=>b.onclick=()=>{workReset(v,s,b.dataset.reset);renderInspector();renderNext();});}
// the loop's numbers of a render: the step series' numbers with their bars, and the stability
function loopMeasures(r){let mh='';const m=r.measure||{},sj=r.stalls_and_jumps||{stalls:[],jumps:[]};mh+='<section><h3>Measures '+hintBtn('measure.steps')+'</h3><table>'+[['frames',r.frames,'','measure.steps'],['seconds',r.seconds,'s',null],['canvas',(r.canvas||[]).join('×'),'px',null],['step mean',m.step_mean,'levels','measure.step_mean'],['step max',m.step_max,'levels at f '+m.step_max_at,'measure.step_max'],['seam step',m.seam_step,'levels','measure.seam_step'],['stalls',sj.stalls.length?sj.stalls.map(x=>x[0]+'–'+x[1]).join(', '):'none',sj.stalls.length?'steps':'','measure.stalls'],['jumps',sj.jumps.length?sj.jumps.join(', '):'none',sj.jumps.length?'steps':'','measure.jumps'],['generated',m.generated_frames+' ('+Math.round((m.generated_share||0)*100)+'%)','frames','measure.generated_share'],['dexp max',m.dexp_max,'','measure.dexp_max'],['faces on keys',(m.faces_keyframes||[]).join(', '),'','measure.faces_per_frame'],['RIFE s / frame',m.rife_seconds_per_frame,'s','measure.rife_seconds_per_frame'],['render',m.render_s,'s','measure.render_s']].map(x=>'<tr><td>'+esc(x[0])+(x[3]?hintBtn(x[3]):'')+'</td><td class="num">'+esc(x[1]??'—')+(x[2]?'<span class="unit">'+x[2]+'</span>':'')+'</td><td>'+verdictOf(x[0],m,r)+'</td></tr>').join('')+'</table></section>';
 if(r.stability&&r.stability.max){mh+='<section><h3>Stability '+hintBtn('measure.stability_max')+'</h3><table><tr><th>window</th><th class="num">|dx| max</th><th class="num">|dy| max</th><th class="num">corr min</th></tr>'+Object.entries(r.stability.max).map(([nm,p])=>'<tr><td>'+esc(nm)+'</td><td class="num">'+fmtPx(p.dx_max)+' <span class="unit">f '+esc(p.dx_max_at)+'</span></td><td class="num">'+fmtPx(p.dy_max)+' <span class="unit">f '+esc(p.dy_max_at)+'</span></td><td class="num">'+(p.corr_min!=null?(+p.corr_min).toFixed(3):'—')+'</td></tr>').join('')+'</table><p class="muted small">No bar is recorded. From '+esc(r.stability.record||r.stability.folder)+', ref f '+esc(r.stability.ref)+'.'+(Object.values(r.stability.max).some(p=>(p.edge_frames||[]).length)?' Some frames peaked on the search border: their offsets are bounds.':'')+'</p></section>';}
 return mh;}
// the loop's record part of a render: the md5s, the verdict on them, and the plan as it was rendered
function loopRecord(r){const m=r.measure||{};return '<section><h3>Provenance</h3><div class="data prov">mp4 md5 '+esc(m.md5_mp4||'')+hintBtn('measure.md5_mp4')+'<br>gif md5 '+esc(m.md5_gif||'')+'<br>plan sha256 '+esc(m.plan_sha256||'')+hintBtn('measure.plan_sha256')+'<br>script md5 '+esc(m.script_md5||'not stamped (older render)')+hintBtn('measure.script_md5')+'<br>RIFE '+esc(m.rife_version||'—')+hintBtn('measure.rife_version')+'</div>'+(r.verdict?'<div class="reason">'+chip(r.verdict.verdict,r.verdict.verdict==='NOT READY'?'bad':'ok')+' on md5 '+esc((r.verdict.judged_md5||'').slice(0,8))+' <span class="muted">'+esc(r.verdict.note||'')+'</span></div>':'')+'</section>'
  +'<section><h3>The plan as rendered</h3><div class="muted small">'+esc(r.gag||'')+'</div><div class="log" style="max-height:260px">'+esc(JSON.stringify(r.plan,null,1))+'</div></section>';}
// the stall and jump verdicts are the server's (views/measures.py, loops.md §6), so the axis and this table agree
function verdictOf(name,m,r){const sj=(r&&r.stalls_and_jumps)||{stalls:[],jumps:[]};if(name==='seam step')return m.seam_step<=SEAM_BAR?chip('within','ok'):chip('past bar ('+SEAM_BAR+')','bad');if(name==='step max')return sj.jumps.includes(m.step_max_at)?chip('past bar (a jump)','bad'):chip('within','ok');if(name==='stalls')return sj.stalls.length?chip('past bar','bad'):chip('within','ok');if(name==='jumps')return sj.jumps.length?chip('past bar','bad'):chip('within','ok');return '';}
async function loadRecord(rid){try{const r=await api('/api/jobs/'+encodeURIComponent(S.view.job.id)+'/stages/'+encodeURIComponent(rid));const d=$('#recDetail');if(!d)return;const files=(t,xs,sum)=>xs&&xs.length?'<div class="label muted sub">'+t+'</div><div class="data small">'+xs.map(o=>esc(o.path.split('/').slice(-1)[0])+' <span class="muted">'+esc((sum(o)||'').slice(0,8))+'</span>').join('<br>')+'</div>':'';
 d.innerHTML=(r.progress?'<div class="data sub">progress '+r.progress.i+' / '+r.progress.n+' '+esc(r.progress.phase)+'</div>':'')+(r.elapsed_s!=null?'<div class="data muted">elapsed '+esc(fmtS(r.elapsed_s))+'</div>':'')+'<div class="label muted sub">log tail</div><div class="log">'+esc(r.log_tail.join('\n'))+'</div><div class="label muted sub">command '+hintBtn('control.command')+'</div><div class="cmd">'+esc(r.command)+'</div><div class="label muted sub">script md5 <span class="data">'+esc(r.script_md5)+'</span></div>'+files('outputs',r.outputs,o=>o.md5)+files('inputs',r.inputs,o=>o.sha256||o.md5);}catch(e){const d=$('#recDetail');if(d)d.innerHTML='<div class="muted">the record cannot be read: '+esc(e.message)+'</div>';}}
flowEntry('loop').measures=loopMeasures;
flowEntry('loop').record=loopRecord;
