// next.js: the next bar (STUDIO.md §3, "the next sensible action is the one primary button"; structure 2 of the critique
// of 2026-12-26). One line under the strip, on every stage: what is next and why, the screen's only amber button, and two
// or three buttons beside it, the open stage's own runs first, so a rerun is one press away. Each flow registers
// next(view, page), a pure function that gives the row; this file draws it, runs it, and holds what the flows share: the
// running and the failed row, the review rows, the runs of every stage, and the three checks (a still no fit held, a plan
// with an empty required field, a plan written for another scene). The loop's own rows are at the end.
'use strict';
Object.assign(S,{ask:null,flight:null,nextActs:[],okPlans:new Set()});
const DRAFT_LONG=480;  // the draft's long edge when the draft knob holds none: GUIDE.md's, and the director's draft
const RUN_SAY={registration:'Lining up the stills',readers:'Reading the stills',probe:'Trying the in-betweens',render:'Rendering',measure:'Measuring',page:'Building the review page',relation:'Reading how the photos relate',verdict:'Reveal is aligning the photos',resolve:'Checking the scene'};
const RUN_VERB={registration:['line them up','line them up again'],readers:['read the stills','read the stills again'],probe:['try the in-betweens','try the in-betweens again'],measure:['measure it','measure again'],relation:['read the relation','read the relation again'],verdict:['run Reveal\'s verdict','run the verdict again'],resolve:['check the scene','check the scene again']};
const RUN_NOUN={registration:'The line-up',readers:'The readers',probe:'The probe',render:'The render',measure:'The measure',page:'The page',relation:'The relation',verdict:'The verdict',resolve:'The scene check'};
function jobUrl(){return '/api/jobs/'+encodeURIComponent(S.view.job.id);}
function stillCount(v){return v.job.inputs.length||((v.prep||{}).n||0);}  // an older run folder lists no inputs, its prep counts them
function count(n,one,many){return n+' '+(n===1?one:(many||one+'s'));}

// ------------------------------------------------------------------ what the page knows beside the job view
// "go on" answers a row for good: its key is kept per job, so the bar does not say the same thing on the next visit
function goneOn(jid){try{return (JSON.parse(localStorage.getItem('studio_goon')||'{}'))[jid]||[];}catch(e){return [];}}
function goOn(key){try{const m=JSON.parse(localStorage.getItem('studio_goon')||'{}');const live=new Set(S.jobs.map(j=>j.id));Object.keys(m).forEach(k=>{if(!live.has(k))delete m[k];});(m[S.jid]=m[S.jid]||[]).push(key);localStorage.setItem('studio_goon',JSON.stringify(m));}catch(e){}}
function pageFacts(v){v=v||S.view;return {stage:S.stage,goneOn:goneOn(v.job.id),unsaved:typeof peUnsaved==='function'?peUnsaved(v.job.id):0,plan:v.job.flow==='loop'?loopPlanRef(v):null};}
function nextRow(v){const f=(FLOW_UI[v.job.flow]||{}).next;return f?f(v,pageFacts(v)):null;}
// a job opens on the stage its next step names, so the first amber button there can run
function landingStage(v){const r=nextRow(v);const has=n=>v.stages.some(s=>s.name===n);return r&&has(r.stage)?r.stage:(has('render')?'render':(v.stages[0]||{}).name);}

// ------------------------------------------------------------------ the rows every flow shares
function stageIn(v,name){return v.stages.find(s=>s.name===name)||null;}
function lastRun(s){return s&&s.history.length?s.history[s.history.length-1]:null;}
// the open stage's run when it runs, else the first in the flow's order: cancel always stops the run the bar names
function runningRow(v){const live=v.stages.filter(x=>x.state==='running'||x.state==='cancelling'),look=lookLive(v),s=live.find(x=>x.name===S.stage)||(look&&JUDGE.includes(S.stage)?null:live[0]);if(!s)return look?lookRunning(v):null;const r=lastRun(s),p=s.progress;const secs=r?Math.max(0,(Date.now()-Date.parse(r.started))/1000):null;
 return {key:'running:'+s.latest,stage:s.name,say:(s.state==='cancelling'?'Stopping: ':'')+(RUN_SAY[s.name]||s.title)+(live.length>1?', and '+count(live.length-1,'more run'):''),tail:[p&&p.n?p.i+' of '+p.n+(p.phase?' '+p.phase:''):'',secs!=null?fmtElapsed(secs):''].filter(Boolean).join(' · '),why:'It keeps running when you leave this page.',progress:p&&p.n?p.i/p.n:null,also:[{id:'cancelStage',label:'cancel',hint:'control.cancel',must:true,run:()=>cancelRun(s.latest)}]};}
// The newest run of the flow's own stages (an optional one's failure is said on its stage, not here); a run you cancelled
// is no failure, and a refused verdict is an answer.
function failedRow(v,p,plain){let s=null,r=null;v.stages.forEach(x=>{const h=x.kind==='script'&&!x.optional?lastRun(x):null;if(h&&(!r||h.started>r.started)){s=x;r=h;}});
 if(!r||!['failed','lost','refused'].includes(r.state)||p.goneOn.includes('fail:'+r.id))return null;
 const again=Object.assign(sameRun(s),{label:'try again',hint:'control.rerun'}),log={id:'openLog',label:'read the log',hint:'control.next_log',run:()=>openFold(s.name,'record')};
 const keeps=s.name==='registration'?!!v.prep:v.candidates.length>0;const on=keeps?[{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn('fail:'+r.id)}]:[];
 const base={key:'fail:'+r.id,stage:s.name,bad:true};
 if(r.state==='lost')return Object.assign(base,{say:RUN_NOUN[s.name]+' was cut short.',why:'The server stopped while it ran, and it left no result.',act:Object.assign(again,{label:'run it again'}),also:on.concat([log])});
 const own=plain&&plain(s,r);if(own)return Object.assign(base,own,{also:[again,log]});
 return Object.assign(base,{say:RUN_NOUN[s.name]+' stopped.',why:plainReason(r.reason)||'The log holds no reason.',act:settingsAct(s.name,'open the settings'),also:[again].concat(on.length?on:[log])});}
function settingsAct(stage,label){return {id:'openSettings',label:label||'settings',hint:'control.next_settings',run:()=>openFold(stage,'settings')};}
// The review rows: a round that waits for its grade, an open request, full renders no round shows yet (a second look,
// then the page), and a graded round. A render a round's page shows is decided, with a verdict or by your override.
function reviewRow(v,p){const R=(FLOW_UI[v.job.flow]||{}).review;if(!R)return null;const last=v.rounds[v.rounds.length-1];const wait=last&&!last.grade&&!last.ungraded_by_his_word;
 // "leave it ungraded" stays in the round's own form: a press here from any stage would close a round by accident
 const pageLink=v.page.exists?[{id:'openPage',label:'open the page',hint:R.hints.build,href:v.page.url}]:[];
 if(wait)return {key:'grade:'+last.n,stage:'grades',say:'Grade round '+last.n+'.',why:count(last.candidates.length,'clip')+': '+last.candidates.join(', ')+'.',act:p.stage==='grades'?{id:'nextGrade',label:'save your grade',hint:R.hints.save,run:()=>R.save(last.n)}:{id:'nextGrade',label:'grade round '+last.n+'…',hint:R.hints.save,run:()=>goStage('grades',R.words(last.n))},also:pageLink};
 const shown=new Set(v.rounds.flatMap(r=>r.candidates));const fresh=v.candidates.filter(c=>c.kind==='full'&&!shown.has(c.name));
 const without={id:'pageNow',label:'build the page without it',hint:R.hints.override,must:true,run:()=>R.build(true)};
 const open=lookOpen(v);
 if(open)return lookRow(v,p,open,fresh.length?[without]:[]);
 if(fresh.length){const names=fresh.map(c=>c.name).join(', '),un=fresh.filter(c=>c.unjudged),no=fresh.filter(c=>!c.unjudged&&c.verdict&&c.verdict.verdict==='NOT READY');
  const build=p.stage==='page'?{id:'nextPage',label:'build the page',hint:R.hints.build,run:()=>R.build(false)}:{id:'nextPage',label:'build the page…',hint:R.hints.build,run:()=>goStage('page')};
  if(un.length){const empty=v.requests.some(r=>r.kind==='skeptic'&&r.answered&&un.some(c=>r.candidates.includes(c.name)));
   return {key:'ask:'+names,stage:'skeptic',say:empty?'The second look gave no verdict.':'Ask for a second look at '+un.map(c=>c.name).join(', ')+'.',why:lookOff(v)?'A Claude session checks the frames before you do.':'Claude checks the frames before you do, here and now.',act:lookOff(v)&&p.stage==='skeptic'?{id:'nextAsk',label:'send the request',hint:R.hints.ask,run:R.ask}:lookAct(v,empty?'ask again':'ask for a second look',R.hints.ask,R.ask,R.brief),also:[without].concat(lookWords(v,p,R.brief))};}
  if(no.length===fresh.length)return {key:'notready:'+names,stage:'skeptic',say:'The second look found faults in '+names+'.',why:(no[0].verdict||{}).note||'Its answer lists them.',act:{id:'nextFix',label:R.fix,hint:'control.next_fix',run:()=>goStage(R.restart)},also:[Object.assign({},without,{label:'build the page anyway'})]};
  return {key:'page:'+names,stage:'page',say:'Build the review page.',why:fresh.length===1&&fresh[0].verdict?'The second look says '+fresh[0].verdict.verdict+'. '+(fresh[0].verdict.note||''):'It lists '+count(v.candidates.filter(c=>c.kind==='full').length,'full render')+'; the form says which ones and in what order.',act:build,also:[{id:'nextFix',label:'render another',hint:'control.next_fix',run:()=>goStage(R.restart)}]};}
 // a graded round: the next one starts from your words, on the stage where the clip is changed, with that stage's own step
 if(last){const words=last.grade&&last.grade.text?'Your words on round '+last.n+': '+last.grade.text:last.grade?'The next round starts from what you marked.':'No words were saved with it.';
  if(p.stage===R.restart)return Object.assign({key:'again:'+last.n,stage:R.restart,why:words,also:pageLink},R.again(v));
  return {key:'graded:'+last.n,stage:'grades',say:'Round '+last.n+(last.grade?' is graded.':' was left ungraded.'),why:words,act:{id:'nextRound',label:'start round '+(last.n+1),hint:'control.next_round',run:()=>goStage(R.restart)},also:pageLink};}
 return null;}

const ANSWER_SAY=ANSWER_HOW.charAt(0).toUpperCase()+ANSWER_HOW.slice(1)+'.';
const FULL_WHY='Play it, then render the full size: that one goes on the review page.';
// a draft made since the last round was graded: the next round is under way, and its full render comes next
function draftWaits(v){const last=v.rounds[v.rounds.length-1],c=newestClip(v);return !!(last&&(last.grade||last.ungraded_by_his_word)&&c&&c.kind==='draft'&&c.mtime>String(last.at).slice(0,19));}

// ------------------------------------------------------------------ the runs, which the bar starts
function changesOf(s){const K=knobState(S.view,s);return s.knobs.filter(k=>K[k.key]!==undefined&&JSON.stringify(K[k.key])!==JSON.stringify(knobBase(s,k))).length;}
function knobsOf(s){const K=knobState(S.view,s),o={};s.knobs.forEach(k=>{o[k.key]=K[k.key]!==undefined?K[k.key]:knobBase(s,k);});return o;}
// the open stage's own buttons: a flow's `acts`, else one run button per script stage and two for a render
function ownActs(s){if(!s||s.kind!=='script'||s.name==='page'||s.state==='running')return [];const own=flowUI().acts;const a=own?own(s):null;if(a)return a;return s.name==='render'?[draftAct(s),fullAct(s)]:[runAct(s)];}
// the button that repeats a stage's last run: for a render, the draft or the full one, as the last run was
function sameRun(s){const a=ownActs(Object.assign({},s,{state:'done'}));return (s.name==='render'&&!((s.latest_knobs||{}).draft>0)?a[1]:a[0])||{};}
function runAct(s){const ids=(flowUI().runIds||{})[s.name]||['runStage','control.rerun'];const [first,again]=RUN_VERB[s.name]||['run '+s.title,'run '+s.title+' again'];const n=changesOf(s);
 return {id:ids[0],label:(s.latest?again:first)+(n?' with '+count(n,'change'):''),hint:ids[1],off:S.view.job.flow!=='loop'?'':(s.name!=='registration'&&!S.view.prep?'line up the stills first':(s.name==='registration'&&S.view.job.adopted?'an older run folder is read as it is':'')),run:()=>startRun(s.name)};}
function draftLong(s){const k=knobsOf(s).draft;return k>0?k:DRAFT_LONG;}
function renderOff(){const v=S.view;return v.job.flow!=='loop'?'':(!v.prep?'line up the stills first':(!loopPlanRef(v)&&!knobState(v,stageOf('render')).plan?'make a plan first':''));}
function draftAct(s){return {id:'runDraft',label:'render a '+draftLong(s)+' draft',hint:'control.render_draft',off:renderOff(),run:()=>startRun('render',{draft:draftLong(s)})};}
function fullAct(s){return {id:'runStage',label:'render full',hint:'control.render',off:renderOff(),run:()=>startRun('render',{draft:0})};}
// A render's name when the field is empty: the script's own default, or the next free one when a render holds it, since
// a finished render is never overwritten and the server would refuse the press.
function freeName(base,taken){let n=base,k=1;while(taken.includes(n))n=base+'_'+(++k);return n;}
function renderName(k){if(k.name)return k.name;const v=S.view,kind=k.draft>0?'draft':'full',taken=v.candidates.filter(c=>c.kind===kind).map(c=>c.name);
 const base=flowUI().baseName?flowUI().baseName(k):'';return base&&taken.includes(base)?freeName(base,taken):'';}
async function startRun(name,over){const v=S.view,s=stageOf(name);const knobs=Object.assign(knobsOf(s),over||{});
 if(name==='render'){if(v.job.flow==='loop'&&!await planReady(knobs.plan,()=>startRun(name,over)))return;knobs.name=renderName(knobs);}
 return postRun(name,knobs,()=>{delete knobState(v,s).name;});}
async function postRun(name,knobs,done,refused){const v=S.view;let r;
 try{r=await api('/api/jobs/'+encodeURIComponent(v.job.id)+'/stages/'+encodeURIComponent(name)+'/run',{knobs});}
 catch(e){if(refused){refused(e);return null;}setMsg(e.extra&&e.extra.round?'Round '+e.extra.round+' waits for your grade: save your words, or leave it ungraded, before the next full render.':plainReason(e.message),'bad');return null;}
 if(done)done();if(S.jid!==v.job.id)return r;if(name==='render')S.follow={jid:v.job.id,rid:r.record};S.stage=name;S.sig=null;S.ask=null;setMsg(r.warnings&&r.warnings.length?'started'+runWarnings(r.warnings):'','ok');await openJob(v.job.id,true);loadJobs();return r;}
// the clip a run you started has made opens in the viewer when it is done, in place of the one shown before it
function followRun(v){const f=S.follow;if(!f||f.jid!==v.job.id)return;const h=(stageIn(v,'render')||{history:[]}).history.find(x=>x.id===f.rid);if(!h||h.state==='running'||h.state==='cancelling')return;S.follow=null;const c=h.state==='done'&&newestClip(v);if(c){stopPlay();S.cand={kind:c.kind,name:c.name};S.frame=0;S.render=null;S.sig=null;}}
function newestClip(v){return v.candidates.slice().sort((a,b)=>a.mtime<b.mtime?1:-1)[0]||null;}
async function cancelRun(rid){await api(jobUrl()+'/stages/'+rid+'/cancel',{});await openJob(S.jid,true);loadJobs();}

// ------------------------------------------------------------------ the checks
function notLinedUp(v){return ((v.prep&&v.prep.frames)||[]).filter(f=>/^identity/.test(f.method||'')).map(f=>f.i);}
function planStep(where){const m=/^\/(timeline|effects)\/(\d+)/.exec(where);return m?{k:m[1]==='effects'?'fx':'step',i:+m[2]}:{k:'plan'};}
// the required fields a plan leaves empty, by the schema the editor's forms are drawn from (peRow marks the same ones)
function planMissing(plan){const out=[];const walk=(o,ptr,groups,noun)=>{const seen=new Set();peEntriesOf(groups).forEach(e=>{if(seen.has(e.key))return;seen.add(e.key);const has=isObj(o)&&o[e.key]!==undefined&&o[e.key]!==null;const p=ptr+'/'+e.key;
  if(e.type==='list'&&e.item&&e.item.includes('.')){const items=has&&Array.isArray(o[e.key])?o[e.key]:[];if(e.required&&!items.length)out.push({ptr:p,key:e.key,noun});items.forEach((it,i)=>walk(it,p+'/'+i,[e.item],peGroupTitle(e.item)+' of '+noun));return;}
  if(e.required&&!has)out.push({ptr:p,key:e.key,noun});});};
 (plan.timeline||[]).forEach((st,i)=>walk(st,'/timeline/'+i,stepGroups(st),'step '+i));(plan.effects||[]).forEach((e,i)=>walk(e,'/effects/'+i,['effect.'+e.kind,'effect'],'the '+e.kind));return out;}
function missingSays(m){return m[0].noun.charAt(0).toUpperCase()+m[0].noun.slice(1)+' needs '+(/^[aeiou]/.test(m[0].key)?'an ':'a ')+m[0].key+'.'+(m.length>1?' '+count(m.length-1,'more field is','more fields are')+' empty.':'');}
// what a plan says about another scene: its seq is not this job's, or a step names a still this job does not have
function planStranger(plan){const v=S.view,n=stillCount(v);const far=[];(plan.timeline||[]).forEach(st=>{[st.key,st.to].concat(st.through||[]).forEach(k=>{if(typeof k==='number'&&k>=n&&!far.includes(k))far.push(k);});});
 if(far.length)return {say:'This plan uses still '+far.join(', ')+'; this job has '+count(n,'still')+'.',why:'The render stops at the first still it cannot find.'};
 return plan.seq&&plan.seq!==v.job.seq?{say:'This plan was written for '+plan.seq+'.',why:'Its holds, boxes and depth values fit that scene, not '+v.job.seq+'.'}:null;}
S.plans={};  // the plans read for the checks, by job and reference: a saved plan never changes under its name
async function planOf(ref){const v=S.view,[kind,name]=ref.split(':');const k=(kind==='job'?v.job.id+'/':'')+ref;if(!S.plans[k])S.plans[k]=await api(kind==='job'?'/api/jobs/'+encodeURIComponent(v.job.id)+'/plans/'+encodeURIComponent(name):'/api/plans/frozen/'+encodeURIComponent(name));return S.plans[k];}
// Before a loop render: an empty required field stops it with a way to the field; another scene's plan asks once.
async function planReady(ref,again){if(!ref){setMsg('Choose a plan first.','bad');return false;}let plan;try{plan=await planOf(ref);}catch(e){setMsg(e.message,'bad');return false;}
 const jid=S.jid,name=ref.split(':')[1],miss=planMissing(plan);
 if(miss.length){S.ask={key:'miss:'+ref,bad:true,say:missingSays(miss),why:'The plan '+name+' cannot render without it.',act:{id:'openField',label:'open the field',hint:'control.next_field',run:()=>openPlanAt(ref,miss[0].ptr)},also:[dropAsk()]};return false;}
 const odd=planStranger(plan);if(!odd||S.okPlans.has(jid+ref))return true;
 S.ask={key:'odd:'+ref,say:odd.say,why:odd.why,act:{id:'pickPlan',label:'choose another plan',hint:'control.plan_load',run:()=>goStage('plan','#peFrom')},also:[{id:'renderAnyway',label:'render it anyway',hint:'control.next_anyway',run:()=>{S.okPlans.add(jid+ref);S.ask=null;return again();}},dropAsk()]};return false;}
function dropAsk(){return {id:'dropAsk',label:'not now',hint:'control.next_not_now',run:()=>{S.ask=null;}};}

// ------------------------------------------------------------------ going there
function goStage(name,focus){if(S.stage!==name)selectStage(name);const el=focus&&document.querySelector(focus);if(el){el.scrollIntoView({block:'nearest'});focusQuiet(el);}}
// a part of the inspector opened for the bar: its first field takes the focus, or the part itself scrolls into view
function openFold(stage,part){S.fold[part]=true;if(S.stage!==stage)selectStage(stage);else renderInspector();const d=document.querySelector('[data-fold="'+part+'"]');if(!d)return;if(!d.open)d.open=true;if(part==='record'&&JUDGE.includes(stage)&&stageOf(stage).latest)loadRecord(stageOf(stage).latest);d.scrollIntoView({block:'nearest'});const f=d.querySelector(part==='settings'?'input,select':'summary');focusQuiet(f);}

// ------------------------------------------------------------------ drawing the bar
function barRow(){const v=S.view,own=ownActs(stageOf(S.stage));const r=S.ask||nextRow(v)||{key:'none',stage:S.stage,say:stageOf(S.stage)?stageOf(S.stage).title:'',why:''};
 const btns=[];const add=(a,amber)=>{if(a&&!btns.some(b=>b.id===a.id))btns.push(Object.assign({},a,{amber}));};
 add(r.act,true);if(!S.ask)own.forEach(a=>add(a,false));(r.also||[]).forEach(a=>add(a,false));
 // three buttons at most; a row's "go on", "cancel" or "build the page without it" stays, as a fourth beside a render's two,
 // and a row that asks for a way on may hold four
 const most=r.most||(btns.some(b=>b.must)&&own.length>1?4:3);while(btns.length>most){let i=btns.length-1;while(i>=0&&(btns[i].must||btns[i].amber))i--;if(i<0)break;btns.splice(i,1);}
 return {r,btns};}
// The bar redraws its text and its buttons apart, so a running count never rebuilds a button under the pointer; nothing is
// redrawn while a press runs, so "working…" and the focus stay. A screen reader hears the row's sentence when the row
// changes and a render's progress by quarters, never each second.
function renderNext(){const box=$('#next');if(!box||!S.view||S.flight)return;const {r,btns}=barRow();
 // what a press just did stays until the job moves on; an error stays until the next press
 if(r.key!==S.nextKey){S.nextKey=r.key;if(S.msg&&S.msg.text&&S.msg.cls!=='bad'&&Date.now()-S.msg.at>4000)setMsg('');}
 const tsig=[r.key,r.say,r.tail,r.why,r.progress].join('|'),bsig=JSON.stringify(btns.map(b=>[b.id,b.label,b.off,b.amber,b.href]));
 if(tsig!==S.nextText){S.nextText=tsig;$('#nextSay').innerHTML='<b>'+esc(r.say)+'</b>'+(r.tail?' <span class="data">'+esc(r.tail)+'</span>':'');$('#nextSay').title=r.say;const w=$('#nextWhy');w.textContent=r.why||'';w.title=r.why||'';box.classList.toggle('bad',!!r.bad);box.classList.toggle('run',r.key.startsWith('running'));const bar=$('#nextBar');bar.hidden=r.progress==null;if(r.progress!=null)bar.value=r.progress;
  const live=r.key+(r.progress!=null?Math.floor(r.progress*4):'');if(live!==S.nextLive){S.nextLive=live;$('#nextLive').textContent=r.say+(r.progress!=null&&r.progress>=0.25?' '+Math.floor(r.progress*4)*25+' %':'');}}
 S.nextActs=btns;if(bsig===S.nextBtns)return;S.nextBtns=bsig;const acts=$('#nextActs'),fk=focusKey(acts);
 acts.innerHTML=btns.map((b,i)=>b.href?'<a class="btn" id="'+esc(b.id)+'" href="'+esc(b.href)+'" target="_blank" data-hint="'+esc(b.hint)+'">'+esc(b.label)+'</a>':'<button class="btn'+(b.amber?' primary':'')+'" id="'+esc(b.id)+'" data-next="'+i+'" data-hint="'+esc(b.hint)+'"'+(b.off?' disabled title="'+esc(b.off)+'"':'')+'>'+esc(b.label)+'</button>').join('');
 if(fk&&!restoreFocus(acts,fk))focusQuiet($('#nextSay'));}
async function pressNext(btn){const act=S.nextActs[+btn.dataset.next];if(!act||S.flight)return;S.flight=act.id;setMsg('');
 try{await busy(btn,async()=>act.run());}catch(e){setMsg(e.message,'bad');}finally{S.flight=null;if(S.view){renderNext();if(document.activeElement===document.body)focusQuiet($('#'+act.id)||$('#nextSay'));}}}
$('#nextActs').addEventListener('click',e=>{const b=e.target.closest('[data-next]');if(b)pressNext(b);});

// ------------------------------------------------------------------ the loop's rows
// the plan the next render takes: the newest saved plan until a render has read it, then the last run's, else the newest
function newestPlan(v){return v.plans.slice().sort((a,b)=>String(a.at)<String(b.at)?1:-1)[0]||null;}
function planTried(v,p){const read=((v.graph.ports.plan||{}).out||[]).some(x=>x.path===p.path);return read&&v.candidates.some(c=>c.mtime>=String(p.at).slice(0,19));}
function loopPlanRef(v){const p=newestPlan(v),last=((stageIn(v,'render')||{}).latest_knobs||{}).plan;if(p&&!planTried(v,p))return p.ref;return last&&v.plans.concat(v.frozen_plans).some(x=>x.ref===last)?last:(p?p.ref:'');}
function loopFailure(s,r){const m=/^KeyError: '?([\w.]+)'?/.exec(r.reason||'');const ref=(s.latest_knobs||{}).plan;if(s.name!=='render'||!m||!ref)return null;
 return {say:'The plan '+ref.split(':')[1]+' has no '+m[1]+'.',why:'The render needs it and stopped after '+fmtS(r.wall_s)+'.',act:{id:'openField',label:'open the field',hint:'control.next_field',run:async()=>{const miss=planMissing(await planOf(ref));await openPlanAt(ref,miss.length?miss[0].ptr:'');}}};}
const SEAM_BAR=3;  // grey levels between the last frame and the first (loops.md §6), as the inspector's table reads it
// where a loop stands when its row cannot say it: a still that no fit held, until you answered it, or a draft past its bar
function loopStands(v){const left=notLinedUp(v);if(left.length&&v.prep&&!goneOn(v.job.id).includes('identity:'+v.prep.date))return {t:left.length===1?'still '+left[0]+' not lined up':left.length+' stills not lined up',c:'bad',k:'chip.not_lined_up'};
 return seamDraft(v)?{t:'the draft jumps',c:'bad',k:'measure.seam_step'}:null;}
// the newest clip when it is a draft that jumps where the loop starts over, and no full render came after its plan
function seamDraft(v){const c=newestClip(v),plan=newestPlan(v),since=plan?v.candidates.filter(x=>x.mtime>=String(plan.at).slice(0,19)):v.candidates;return c&&c.kind==='draft'&&c.seam_step>SEAM_BAR&&(draftWaits(v)||!since.some(x=>x.kind==='full'))?c:null;}
function loopNext(v,p){const st=n=>stageIn(v,n),n=stillCount(v);const busy=runningRow(v)||failedRow(v,p,loopFailure);if(busy)return busy;
 if(!v.prep)return {key:'lineup',stage:'registration',say:'Line up the '+n+' stills.',why:'Each one is fitted onto the same view, so only what changed moves.',act:runAct(st('registration')),also:[settingsAct('registration')]};
 const left=notLinedUp(v),lk='identity:'+v.prep.date;
 if(left.length&&!p.goneOn.includes(lk))return {key:lk,stage:'registration',bad:true,say:(left.length===1?'Still '+left[0]+' was not lined up; it is used as it is.':'Stills '+left.join(', ')+' were not lined up; they are used as they are.'),why:'No fit held, so a shift between the photos will show in the loop.',act:{id:'nextCompare',label:'compare them',hint:'control.next_compare',run:()=>{S.vw.registration={cmp:'wipe',a:'k'+(v.prep.reference||0),b:'k'+left[0],wipe:50,onion:50,ab:'A'};S.stage==='registration'?renderViewer():selectStage('registration');}},also:[settingsAct('registration','change the settings'),{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn(lk)}]};
 if(p.unsaved)return {key:'unsaved',stage:'plan',say:count(p.unsaved,'change is','changes are')+' not saved.',why:'A render reads a saved plan only.',act:{id:'nextSave',label:'save as a new plan',hint:'control.save_plan',run:()=>{peFor(S.jid);return peSave();}},also:[{id:'nextUndo',label:'undo',hint:'control.plan_undo',run:()=>{peFor(S.jid);peUndo();}}]};
 if(!v.plans.length&&!v.candidates.length)return {key:'plan',stage:'plan',say:'Make a first plan for these '+n+' stills.',why:n===2?'Holds of 12 frames with 8 in-betweens each way: a start to change.':'One motion through every still, back to the first: a start to change.',act:{id:'starterGo',label:'make a first plan',hint:'control.starter_plan',run:makeStarter},also:[{id:'pickPlan',label:'start from another plan',hint:'control.plan_load',run:()=>goStage('plan','#peFrom')}]};
 const plan=newestPlan(v),since=plan?v.candidates.filter(c=>c.mtime>=String(plan.at).slice(0,19)):v.candidates,r=st('render');
 if(plan&&!planTried(v,plan))return {key:'draft:'+plan.name,stage:'render',say:'Look at a quick draft of '+String(p.plan).split(':')[1]+'.',why:'A draft is small and stays off the review page.',act:draftAct(r),also:[fullAct(r)]};
 const last=v.rounds[v.rounds.length-1],open=last&&!last.grade&&!last.ungraded_by_his_word;
 // a draft that jumps where the loop starts over is named with its measure, and the plan is changed before a full render
 const dr=!open&&seamDraft(v);if(dr)return {key:'seam:'+dr.name+dr.mtime,stage:'render',bad:true,say:'The draft '+dr.name+' jumps where it starts over.',why:'Its last frame and its first are '+(+dr.seam_step).toFixed(1)+' grey levels apart; the bar is '+SEAM_BAR+'.',act:{id:'editPlan',label:'edit the plan',hint:'control.next_fix',run:()=>goStage('plan')},also:[fullAct(r)]};
 if(!open&&(draftWaits(v)||since.length&&!since.some(c=>c.kind==='full')||!v.candidates.some(c=>c.kind==='full')))return {key:'full',stage:'render',say:'The draft is ready.',why:FULL_WHY,act:fullAct(r),also:[{id:'editPlan',label:'edit the plan',hint:'control.next_fix',run:()=>goStage('plan')}]};
 return reviewRow(v,p);}
Object.assign(flowEntry('loop'),{next:loopNext,stands:loopStands,baseName:k=>String(k.plan||'').split(':')[1]||'',groups:[['Prepare',['import','registration']],['Make',['plan','render']],['Judge',['skeptic','page','grades']]],
 main:{registration:['ref','lock_window','depth_maps'],probe:['pairs'],render:['plan'],measure:['render','windows']}});
