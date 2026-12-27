// changes.js: what you changed and no run holds yet (2026-12-27; jobs/work.py, jobs/changes.py). The job's folder keeps each
// change, so a reload finds it, and the server says what the next run takes (`effective`). The page never merges by itself.
//
// A form writes its value where it always did: the plan editor's copy (PE), a stage's knobs (S.knobs), the director's --set
// table (DIR), the align flow's fine-tune (S.al). workSync compares that with what the server last said and posts the
// difference, one request at a time. So one function covers a form, a drag, an undo and the JSON tab, and `from` is always
// the value the server holds.
//
// Three things can stop a change from being kept, and each is said on the page: the server is older than this page (the tab
// keeps it, as before), the server refuses it (it stays in the field with the reason, and is posted again with the next edit),
// or someone else changed the value meanwhile (the page reads the new one and posts once more).
'use strict';
S.work={};
// per job: the server's answer, why it has none, what it refused, the lists of changes this tab can go back to and forward to,
// the request under way
function wkOf(jid){return S.work[jid]||(S.work[jid]={view:null,off:'',held:null,hist:[],ahead:[],busy:false,again:false,key:null,plan:null});}
function wk(v){return wkOf((v||S.view).job.id);}
const wkSame=(a,b)=>JSON.stringify(a??null)===JSON.stringify(b??null);
// a run's name and its draft size belong to one press, and a loop's plan is the base the changes stand on
const WORK_NOT=['name','draft'];
function workKeeps(v,stage,key){return !WORK_NOT.includes(key)&&!(v.job.flow==='loop'&&key==='plan')&&stage!=='page';}
function workEff(v,stage,key){const e=(wk(v).view||{}).effective,k=e&&(e.knobs||{})[stage];return k&&workKeeps(v,stage,key)?k[key]:undefined;}
function workPending(v){return ((wk(v||S.view).view||{}).pending)||[];}

// ------------------------------------------------------------------ a knob's value, as the next run takes it
// In the editor a loop's plan is a setting like any other: the plan the timeline draws, and a choice of another one is a
// change that waits. The strip view keeps its own rule: there the choice belongs to the next render alone.
function workPlanRef(v,s,k){return k.type==='plan'&&s.name==='render'&&v.job.flow==='loop'&&edOn()&&workOn(v.job.id)?(wk(v).view.base||{}).plan||'':null;}
function workPlanSet(v,ref){return workPost([{target:'knob',stage:'render',key:'plan',from:(wk(v).view.base||{}).plan||'',to:ref}],{loud:true});}
function knobNow(v,s,k){const at=workPlanRef(v,s,k);if(at!==null)return at;const K=knobState(v,s);if(K[k.key]!==undefined)return K[k.key];const e=workEff(v,s.name,k.key);return e!==undefined?e:knobBase(s,k);}
function knobChanged(v,s,k){return !wkSame(knobNow(v,s,k),knobBase(s,k));}
function workKnob(v,s,k){return workKeeps(v,s.name,k.key)?workSync(v):Promise.resolve();}
function workReset(v,s,key){const c=workPending(v).find(c=>c.target==='knob'&&c.stage===s.name&&c.key===key);delete knobState(v,s)[key];if(c)workDrop([c]);}

// ------------------------------------------------------------------ reading the working state
async function workLoad(v,force){const W=wk(v),jid=v.job.id,key=JSON.stringify([v.work||null,v.stages.map(s=>s.latest),v.plans.length]);if(!force&&(W.key===key||W.off&&!v.work))return;W.key=key;
 try{workTake(jid,await api('/api/jobs/'+encodeURIComponent(jid)+'/work'));}
 catch(e){W.off=e.message==='no such route'?'The studio that serves this page is older than the page: start it again to keep your changes.':plainReason(e.message);if(S.view&&S.view.job.id===jid&&edOn()&&!insBusy())renderInspector();}}
// The server's new answer. What this tab holds beyond the last one (an edit under way, a refused one) stays; everything else
// follows the server.
function workTake(jid,got){const W=wkOf(jid),was=W.view;W.view=got;W.off='';const v=S.view;if(!v||v.job.id!==jid)return;
 v.stages.forEach(s=>{const K=S.knobs[jid+'/'+s.name];if(K)Object.keys(K).forEach(k=>{if(workKeeps(v,s.name,k)&&wkSame(K[k],workEff(v,s.name,k)))delete K[k];});});
 const f=WORK_FLOW[v.job.flow];if(f&&f.take)f.take(v,got,was);workDraw();}
function workDraw(){const v=S.view;if(!v)return;if(edOn()){if(insBusy())edWorkDraw();else renderInspector();tlLoad();}else{if(!typing($('#inspector')))renderInspector();if(S.stage==='plan'&&$('#pe')&&!typing($('#pe')))peRender();}renderNext();}

// ------------------------------------------------------------------ what this tab holds beyond the server
// The changed places of two plans as JSON pointers. A list that gained, lost or swapped an element is one change of the whole
// list: a pointer into it would name another element after the first one moved.
function planChanges(a,b,ptr,out){ptr=ptr||'';out=out||[];
 if(isObj(a)&&isObj(b)){new Set(Object.keys(a).concat(Object.keys(b))).forEach(k=>{if(!ptr&&k==='provenance')return;const p=ptr+'/'+k;if(!(k in b))out.push([p,a[k],null]);else if(!(k in a))out.push([p,null,b[k]]);else planChanges(a[k],b[k],p,out);});return out;}
 if(Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.length&&a.every((x,i)=>isObj(x)&&isObj(b[i])&&('to' in x)===('to' in b[i])&&x.kind===b[i].kind)){a.forEach((x,i)=>planChanges(x,b[i],ptr+'/'+i,out));return out;}
 if(!wkSame(a,b))out.push([ptr,a,b]);return out;}
function workDiff(v){const out=[];v.stages.forEach(s=>{const K=S.knobs[v.job.id+'/'+s.name]||{};s.knobs.forEach(k=>{if(K[k.key]===undefined||!workKeeps(v,s.name,k.key))return;const e=workEff(v,s.name,k.key),from=e!==undefined?e:knobBase(s,k);if(!wkSame(K[k.key],from))out.push({target:'knob',stage:s.name,key:k.key,from:from===undefined?null:from,to:K[k.key]});});});
 const f=WORK_FLOW[v.job.flow];return out.concat(f&&f.diff?f.diff(v):[]);}

// ------------------------------------------------------------------ writing
function workSync(v){v=v||S.view;const W=wk(v);if(W.off||!W.view){if(!W.off)W.again=true;return Promise.resolve();}const cs=workDiff(v);if(!cs.length){if(W.held){W.held=null;workDraw();}return Promise.resolve();}return workPost(cs);}
// One request at a time: what changed while one was out goes with the next. `undo`: a step back, which adds none of its own.
function workStep(W){W.hist.push((W.view||{}).pending||[]);W.ahead=[];if(W.hist.length>300)W.hist.shift();}
async function workPost(cs,o){o=o||{};const v=S.view,jid=v.job.id,W=wkOf(jid);if(W.busy){W.again=true;return false;}W.busy=true;let ok=false;
 try{const got=await api('/api/jobs/'+encodeURIComponent(jid)+'/work/changes',{changes:cs,by:'owner'});W.held=null;ok=true;if(!o.undo)workStep(W);workTake(jid,got);if(!o.quiet)pvAsk(o.undo?[]:cs);}
 catch(e){if(e.message==='no such route')W.off='The studio that serves this page is older than the page: start it again to keep your changes.';
  // the value moved under this tab (another tab, a run that started): the change stands on the present one, once. A 409
  // that names no present value is another matter (another plan while changes of this one wait), and is said as it is
  else if(!o.again&&(((e.extra||{}).refused)||[]).some(r=>r.code===409&&'present' in r)){W.busy=false;const now=new Map(e.extra.refused.filter(r=>r.code===409&&'present' in r).map(r=>[r.index,r.present]));return workPost(cs.map((c,i)=>now.has(i)?Object.assign({},c,{from:now.get(i)??null}):c),Object.assign({},o,{again:true}));}
  else{const bad=((e.extra||{}).refused)||[];W.held={text:bad.length?bad.map(r=>plainReason(r.reason)).join(' '):plainReason(e.message),n:cs.length,cs,bad};}
  if(S.view&&S.view.job.id===jid){if(o.loud||!edOn())setMsg('Not kept: '+plainReason(e.message),'bad');workDraw();}}
 finally{W.busy=false;}
 if(W.again&&S.view&&S.view.job.id===jid){W.again=false;workSync(S.view);}return ok;}
// Changes the server made and kept by itself (an edit of the structure): one step back for this tab too.
function workStored(jid,got,cs){if(!got)return;const W=wkOf(jid);W.held=null;workStep(W);workTake(jid,got);if(cs&&cs.length)pvAsk(cs);}
// taking changes back: some of them by their row's id, or all
async function workDrop(cs){const v=S.view,jid=v.job.id,W=wkOf(jid);W.held=null;const f=WORK_FLOW[v.job.flow];
 v.stages.forEach(s=>{const K=S.knobs[jid+'/'+s.name];if(K)Object.keys(K).forEach(k=>{if(workKeeps(v,s.name,k)&&(!cs||cs.some(c=>c.target==='knob'&&c.stage===s.name&&c.key===k)))delete K[k];});});
 if(f&&f.drop)f.drop(v);
 try{workTake(jid,await api('/api/jobs/'+encodeURIComponent(jid)+'/work/discard',cs?{keys:cs.map(c=>c.id)}:{all:true}));pvAsk([]);return true;}catch(e){setMsg(plainReason(e.message),'bad');return false;}}
// Cmd-Z: the change under way that the server refused, then the list of changes as it stood one step before; in a tab that made
// none, the newest change on disk. A step is the whole list, so going back leaves no pair of changes that cancel each other.
async function workUndo(){const v=S.view,W=wk(v);setMsg('');if(W.held){W.held=null;const f=WORK_FLOW[v.job.flow];if(f&&f.drop)f.drop(v);workDraw();return;}
 const now=workPending(v);if(W.hist.length){const to=W.hist.pop();if(await workRestore(to))W.ahead.push(now);}else if(now.length)await workDrop([now[now.length-1]]);}
async function workRedo(){const W=wk(),now=workPending();if(!W.ahead.length)return;const to=W.ahead.pop();if(await workRestore(to))W.hist.push(now);}
// the list of changes made to be `to` again: what is new or different leaves, and what is missing is posted from the present value
function workAt(c){const v=S.view;if(c.target==='plan')return getAt(wk(v).plan||{},c.path)??null;if(c.target==='set')return (((wk(v).view||{}).effective||{}).set||{})[c.key]??null;return workEff(v,c.stage,c.key)??null;}
async function workRestore(to){const same=c=>to.some(t=>t.id===c.id&&wkSame(t.to,c.to)),off=workPending().filter(c=>!same(c));if(off.length&&!await workDrop(off))return false;
 const have=new Set(workPending().map(c=>c.id)),back=to.filter(t=>!have.has(t.id)).map(({target,stage,path,key,to:x})=>Object.assign({target,to:x},stage?{stage}:{},path!==undefined?{path}:{},key!==undefined?{key}:{})).map(c=>Object.assign(c,{from:workAt(c)}));return !back.length||workPost(back,{undo:true,loud:true});}

// ------------------------------------------------------------------ per flow: where its forms keep a value
const WORK_FLOW={
 loop:{take:workPlanTake,diff:v=>{const W=wk(v);return workOnBase(v)&&W.plan?planChanges(W.plan,PE.plan).map(([path,from,to])=>({target:'plan',path,from,to})):[];},
  drop:v=>{const W=wk(v);if(workOnBase(v)&&W.plan)workPutPlan(W.plan,true);}},
 director:{take:(v,got,was)=>{const st=dSt(),W=wk(v),e=got.effective||{},k=(e.knobs||{}).render||{};if(!was||!workSetDiff(v,was).length)st.set=dClone(e.set||{});
   Object.keys(WORK_DIR).forEach(q=>{if(k[q]!=null&&(!W.dir||wkSame(workDirNow(st)[q],W.dir[q]))&&!wkSame(workDirNow(st)[q],k[q]))workDirPut(st,q,k[q]);});W.dir=Object.fromEntries(Object.keys(WORK_DIR).map(q=>[q,k[q]??null]));},
  diff:v=>workSetDiff(v,wk(v).view).concat(workDirKnobs(v)),drop:v=>{const W=wk(v),st=dSt(),e=(W.view||{}).effective||{};st.set=dClone(e.set||{});Object.keys(W.dir||{}).forEach(q=>{if(W.dir[q]!=null)workDirPut(st,q,W.dir[q]);});}},
 // the fine-tune belongs to a match, and the job's folder holds one set of values: those of the match the last run took. The
 // values of another match stay in this tab until you line up with it.
 align:{take:v=>{const m=alMode(v),t=alTuneOf(v,m);if(workTunes(v,m))workPending(v).forEach(c=>{if(c.stage==='align'&&AL_TUNE.some(a=>a[0]===c.key))t[c.key]=c.to;});},
  diff:v=>{const m=alMode(v),t=alTuneOf(v,m);return workTunes(v,m)?Object.keys(t).map(k=>({target:'knob',stage:'align',key:k,from:workEff(v,'align',k)??null,to:t[k]??null})).filter(c=>!wkSame(c.from,c.to)):[];},drop:v=>{alSt(v).tune={};}}};
function workTunes(v,m){const e=workEff(v,'align','mode');return e===undefined||e===m;}
// the loop: the plan editor holds the job's base with the changes, or another plan you loaded there, which stays a plan to save
function workOn(jid){const W=S.work[jid];return !!(W&&W.view&&!W.off);}
function workIsBase(v,ref){return workOn(v.job.id)&&((wk(v).view.base||{}).plan||'')===ref;}
function workOnBase(v){const W=wk(v);return !!(W.view&&PE.jid===v.job.id&&PE.plan&&!PE.own&&PE.from===((W.view.base||{}).plan||''));}
// the plan panel's own undo goes on over what the server answers: the same plan is no step, another one is one more
function workPutPlan(plan,go){const p=peClone(plan);delete p.provenance;const j=JSON.stringify(p);if(go&&wkSame(p,PE.plan))return;PE.plan=p;PE.hist=go?PE.hist.slice(0,PE.cur+1).concat(j):[j];PE.cur=PE.hist.length-1;PE.json=null;PE.jsonErr='';peFixSel();}
function workPlanTake(v,got,was){peFor(v.job.id);const W=wk(v),ref=(got.base||{}).plan||'',eff=(got.effective||{}).plan;if(!eff)return;const mine=workOnBase(v)||PE.from===ref,edited=mine&&PE.plan&&W.plan&&planChanges(W.plan,PE.plan).length>0;
 W.plan=peClone(eff);if(PE.own&&PE.plan&&PE.from!==ref)return;
 if(edited)return;
 const go=mine&&!!PE.plan,words=PE.words;if(!go){PE.own=false;pePut(ref,eff,ref?nextPlan(ref.split(':')[1]):freePlan(v.job.seq));PE.words=words;}
 workPutPlan(eff,go);PE.opened=true;
 if(ref)planOf(ref).then(p=>{if(PE.jid!==v.job.id||PE.from!==ref)return;const b=peClone(p);delete b.provenance;PE.base=JSON.stringify(b);if(edOn()?!insBusy():S.stage==='plan'&&!typing($('#pe')))edOn()?renderInspector():peRender();}).catch(()=>{});}
// the director: its --set table, and the knobs of its render, which its own settings hold under these names
function workSetBase(key){const c=dConcept(dSt()),r=c&&c.globals.concat(c.sky,c.transforms.flatMap(t=>t.rows)).find(r=>r.set_key===key);return r?r.default:null;}
function workSetDiff(v,from){const e=((from||{}).effective||{}).set||{},now=dAllSet(dSt());return [...new Set(Object.keys(e).concat(Object.keys(now)))].filter(k=>!wkSame(e[k],now[k])).map(k=>({target:'set',stage:'render',key:k,from:e[k]??workSetBase(k)??null,to:now[k]??null})).filter(c=>!wkSame(c.from,c.to));}
const WORK_DIR={plan:'ref',concept:'cid',seconds:'sec',fps:'fps',max_long:'full'};
function workDirNow(st){return {plan:st.ref,concept:st.cid,seconds:parseFloat(st.sec),fps:parseInt(st.fps,10),max_long:parseInt(st.full,10)};}
function workDirPut(st,q,x){st[WORK_DIR[q]]=x;if(q==='plan')st.pv=null;}
// An empty concept is the plan's first one (registry/director.py), and the form always names it: that is no change.
// Where the base is that empty text, going back to the first concept takes the change back in place of adding one.
function workDirKnobs(v){const st=dSt(),now=workDirNow(st),was=(workPending(v).find(c=>c.target==='knob'&&c.stage==='render'&&c.key==='concept')||{}).from,first=(((st.pv||{}).concepts||[])[0]||{}).id;return Object.keys(now).filter(q=>now[q]!=null&&now[q]===now[q]&&(st.pv||q!=='plan'&&q!=='concept')).map(key=>({target:'knob',stage:'render',key,from:workEff(v,'render',key)??null,to:key==='concept'&&was===''&&now[key]===first?'':now[key]})).filter(c=>c.from!=null&&!wkSame(c.from,c.to)&&!(c.key==='concept'&&c.from===''&&c.to===first));}

// ------------------------------------------------------------------ the changes in words
function workVal(x){if(x==null)return 'none';if(typeof x==='boolean')return x?'yes':'no';if(Array.isArray(x)&&x.some(isObj))return count(x.length,'part');if(isObj(x))return count(Object.keys(x).length,'setting');const t=typeof x==='string'?saidChoice(x):JSON.stringify(x);return t.length>28?t.slice(0,27)+'…':t;}
const WORK_KEYS={n:'length',hold:'length',curve:'pace'};  // a loop's plan counts both in frames
// a setting's name in the list of changes: the registry's (core.js calledOf), else the script's key
function workSetHint(key){const c=dConcept(dSt()),r=c&&c.globals.concat(c.sky,c.transforms.flatMap(t=>t.rows)).find(r=>r.set_key===key);return r?r.hint:'';}
function workPlanWord(plan,ptr){const k=ptr.split('/').filter(x=>!/^\d+$/.test(x)).pop(),e=peEntryAt(plan,ptr);return e&&calledOf(e.path)||WORK_KEYS[k]||k.replace(/_/g,' ');}
// matched points are counted; the ones that only hold the border in place are not (jobs/marks_changes.py _held)
function workPoints(x){const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);if(x==null||x===''||Array.isArray(x)&&!x.length)return 'none';
 const n=typeof x==='string'?x.split(/:\s(?=[^:]*$)/).pop().split(';').filter(t=>t.trim()).filter(t=>{const [a,b]=t.split(/\s*(?:>|=)\s*/);return !b||a.trim()!==b.trim();}).length:(Array.isArray(x)?x:[]).reduce((s,e)=>{const ps=e&&e.pairs||(Array.isArray(e)&&Array.isArray(e[0])&&Array.isArray(e[0][0])?e:null);return s+(ps?ps.filter(p=>!same(p[0],p[1])).length:Array.isArray(e)&&!same(e[0],e[1])?1:0);},0);return count(n,'matched point');}
// a whole list replaced (an edit of the structure): how many parts there are now, else that they moved, else what differs first
function workList(c){const one=c.path==='/effects'?'effect':'part',a=c.from||[],b=c.to||[],key=x=>JSON.stringify(x);if(a.length!==b.length)return {what:'the '+one+'s of the clip',from:count(a.length,one),to:count(b.length,one)};
 if(wkSame(a.map(key).sort(),b.map(key).sort()))return {what:'the order of the '+one+'s',from:'as it was',to:'moved'};const d=planChanges(a,b)[0]||['',null,null],m=/^\/(\d+)\/?(.*)$/.exec(d[0]);if(!m)return {what:'the '+one+'s of the clip',from:'as they were',to:'changed'};
 return {what:(c.path==='/effects'?b[+m[1]].kind:tlStepWords({timeline:b},+m[1]))+(m[2]?', '+workPlanWord({[c.path.slice(1)]:b},c.path+d[0]):''),from:workVal(d[1]),to:workVal(d[2])};}
// a whole plan put in place of the one before it: whose it is, by its title (a recipe's is the one the bar names)
function workWhole(c){const t=(c.by==='recipe'&&((S.choice||{}).now||{}).title)||(c.to||{}).title||'',who={recipe:'from the recipe',director:'the director\'s',marks:'from your marks'}[c.by]||'another one';return {what:'the whole plan',from:'as it was',to:(who+(t?' '+t:'')).slice(0,60)};}
// where a change sits: the bar's own words for a step, the setting's key, and the two values
function workWords(c){const own=flowUI().words&&flowUI().words(c);if(own)return own;const at=/^\/(timeline|effects)\/(\d+)\/(.+)$/.exec(c.path||'');let what=c.key||'';
 if(c.target==='plan'){if(at){const eff=((wk().view||{}).effective||{}).plan||{},x=(eff[at[1]]||[])[+at[2]]||{};what=(at[1]==='effects'?x.kind||'effect '+at[2]:tlStepWords(eff,+at[2]))+', '+workPlanWord(eff,c.path);}else if(/^\/(timeline|effects)$/.test(c.path))return workList(c);else if(!c.path)return workWhole(c);else what=workPlanWord(((wk().view||{}).effective||{}).plan||{},c.path);}
 else if(c.target==='knob'&&c.stage==='align'){const t=AL_TUNE.find(t=>t[0]===c.key);if(t){const say=x=>x==null?'not set':+(x*t[3]).toFixed(2)+' '+t[4];return {what:t[1],from:say(c.from),to:say(c.to)};}what=calledOf('align.'+c.key)||what;}
 else if(c.target==='knob')what=calledOf(c.stage+'.'+c.key)||what;
 else if(c.target==='set'){const h=workSetHint(c.key),beat=/^(\w+)\.\w+$/.exec(c.key||'');what=calledOf(h)?(beat&&beat[1]!=='sky'?beat[1].replace(/_/g,' ')+', ':'')+calledOf(h):what;}
 if(/(^|[/.])(leg_)?anchors$/.test(c.path||c.key||''))return {what,from:workPoints(c.from),to:workPoints(c.to)};
 // a beat's window is dragged by its ends, so it is named by them
 const win=c.target==='set'&&/^(?:(\w+)\.window|end_window)\[([01])\]$/.exec(c.key||'');if(win)what=(win[1]?win[1].replace(/_/g,' '):'the end effect')+(win[2]==='1'?', its end':', its start');
 // in the frames of the timeline, as the beat's own two fields say it
 if(win&&TL.jid===S.view.job.id&&(TL.model||{}).frames){const at=x=>x==null?'not set':'frame '+Math.round(x*(TL.model.frames-1));return {what,from:at(c.from),to:at(c.to)};}
 const say=x=>/\/curve$/.test(c.path||'')?(x==null?'its ease':Array.isArray(x)?count(x.length,'point'):workVal(x)):c.key==='concept'&&x===''?'the first':c.key==='plan'?String(x||'none').split(':').pop():x===''?'none':workVal(x);return {what,from:say(c.from),to:say(c.to)};}
// whether this tab holds a change the server knows nothing of (it is older than the page, or does not answer)
function workLocal(v){return v.stages.some(s=>s.knobs.some(k=>workKeeps(v,s.name,k.key)&&knobChanged(v,s,k)))||(v.job.flow==='loop'&&PE.jid===v.job.id&&!!PE.plan&&planDiff(JSON.parse(PE.base),PE.plan).length>0)||(v.job.flow==='director'&&Object.keys(dAllSet(dSt())).length>0);}
// Whether a redraw of the right panel would take something from under your hand: a value typed and not sent, an open list, a
// slider that is held. A slider let go, a box, a list that was answered and a press come back with their focus.
let pickOpen=null;  // the list that was pressed and has not answered yet
$('#inspector').addEventListener('pointerdown',e=>{pickOpen=e.target.closest('select');});
$('#inspector').addEventListener('keydown',e=>{if(e.target.matches('select')&&!e.metaKey&&!e.ctrlKey&&e.key!=='Tab')pickOpen=e.key==='Escape'?null:e.target;});
['change','focusout'].forEach(t=>$('#inspector').addEventListener(t,()=>{pickOpen=null;},true));
function insBusy(){const a=document.activeElement;if(!typing($('#inspector')))return false;if(a.matches('[type=range],[type=checkbox],[type=radio]'))return peDown;return a.matches('select')?a===pickOpen:a.value!==a.defaultValue;}
// the row at the top of the right panel: how many, each with its two values, and the ways back
function workBox(v){const W=wk(v),ps=workPending(v),h=W.held;let out='';
 if(W.off&&workLocal(v))out+='<p class="ed-off">'+chip('kept in this tab only','bad','chip.tab_only')+' <span class="muted small">'+esc(W.off)+'</span></p>';
 if(h)out+='<p class="ed-off">'+chip(count(h.n,'change')+' refused','bad','chip.change_refused')+' <span class="small">'+esc(h.text)+'</span> <button class="btn ghost" data-ed="unhold" data-hint="control.work_undo">take it back</button></p>';
 if(ps.length)out+='<details class="ed-work" data-fold="work"'+(S.fold.work||ps.some(c=>c.failed)?' open':'')+'><summary data-hint="region.work"><b>'+count(ps.length,'unsaved change')+'</b><button class="btn ghost" data-ed="discard" data-hint="control.work_discard">discard</button></summary><ul>'
  +ps.map((c,i)=>{const w=workWords(c);return '<li><span class="ed-what">'+esc(w.what)+'</span><span class="data"><span class="muted">'+esc(w.from)+' →</span> '+esc(w.to)+'</span>'+(c.failed?'<span class="ed-fail">'+chip(c.failed.state==='cancelled'?'you stopped its render':'its render failed','bad','chip.ed_failed')+(c.failed.state==='cancelled'?'':' '+esc(plainReason(c.failed.reason)))+'</span>':'')+'<button class="btn ghost" data-ed="drop" data-i="'+i+'" data-hint="control.work_drop" aria-label="'+esc('take back '+w.what)+'">undo</button></li>';}).join('')+'</ul></details>';
 return out;}

// ------------------------------------------------------------------ the run that takes them, and the bar's rows
function workWaits(v,stage){const ps=workPending(v);return !wk(v).off&&ps.some(c=>c.target==='plan'?stage==='render':c.stage===stage);}
// a stage started with what the job's folder holds: a plan with changes is saved under a free name first, by the server
async function workRun(stage,o){const v=S.view,jid=v.job.id;await workSync(v);const W=wk(v);if(W.held)throw new Error(W.held.text);
 const r=await api('/api/jobs/'+encodeURIComponent(jid)+'/work/render',Object.assign({stage},o));W.hist=[];W.ahead=[];if(!o.steps)pvDone();return r;}
// The press on "render a draft" while changes wait. `over` holds what the press itself says, the draft's size and the steps of
// a part. A name is sent only when you typed one: the run may read a plan the server saves for it, whose name the page does
// not know yet, and the server finds a free one (runner/choosers.py free_run_name).
async function workStart(stage,over,s){const v=S.view,o=Object.assign({},over);s=s||stageOf(stage);if(o.name===undefined)o.name=v.job.flow==='director'?dSt().tag:knobsOf(s).name;if(!o.name)delete o.name;let r;
 try{r=await workRun(stage,o);}catch(e){setMsg(plainReason(e.message),'bad');return null;}delete knobState(v,s).name;return runStarted(v,stage,r);}
// the row of the next bar while changes wait: it stands before a flow's own row, but a run under way speaks first
function workRow(v,row){const W=wk(v);if(W.held&&v.job.flow!=='align'&&!(row&&/^running/.test(row.key)))return {key:'held:'+W.held.text,stage:'render',bad:true,say:count(W.held.n,'change is','changes are')+' not kept yet.',why:W.held.text,act:null,also:[{id:'workHeld',label:'take it back',hint:'control.work_undo',must:true,run:()=>workUndo()}]};
 // a plan loaded in the plan panel and changed there speaks first: only its own save keeps it
 if(row&&row.key==='unsaved'||!['loop','pair','director','sequence'].includes(v.job.flow)||!workWaits(v,'render')||(row&&/^running/.test(row.key)))return row;const n=workPending(v).length,s=stageIn(v,'render'),acts=ownActs(Object.assign({},s,{state:'done'})),w=workWords(workPending(v)[n-1]);
 // a preview holds them already, and they still wait: the full size takes them, or you take them back
 if(pvHolds()&&pvSame()){const why=pvWhy(workPending(v)[n-1]);return {key:'same:'+S.cand.name,quiet:true,stage:'render',say:edSay('preview.same'),why:(n>1?'The last one: ':'')+w.what+', '+w.from+' → '+w.to+'.'+(why?' '+why:''),act:{id:'workLast',label:'take it back',hint:'control.work_drop',run:()=>workDrop([workPending()[n-1]])},also:n>1?[acts[1]]:[]};}
 if(pvHolds())return {key:'look:'+S.cand.name,quiet:true,stage:'render',say:'The preview holds your '+count(n,'change')+'.',why:'Render the full size with '+(n>1?'them':'it')+', keep this small clip, or take '+(n>1?'them':'it')+' back.',act:acts[1],also:[{id:'workDiscard',label:'discard',hint:'control.work_discard',run:()=>workDrop(null)}]};
 return {key:'work:'+n+JSON.stringify(workPending(v)[n-1]),stage:'render',say:v.candidates.length?'Changed since the last clip: '+count(n,'change')+'.':count(n,'change')+' to the first plan.',why:(n>1?'The last one: ':'')+w.what+', '+w.from+' → '+w.to+'.',act:acts[0],also:[acts[1],{id:'workDiscard',label:'discard',hint:'control.work_discard',run:()=>workDrop(null)}]};}

// ------------------------------------------------------------------ a chain of stages the server runs after one press
function chainOf(v){return v.chain&&v.chain.steps?v.chain:null;}
const CHAIN_WORDS={first_cut:['Making a first cut','The first cut'],improve:['Improving the clip','The director\'s rounds']};
const STEP_WORDS={waiting:['waits','chip.step_waiting'],running:['running','chip.step_running'],done:['done','chip.step_done'],skipped:['skipped','chip.step_skipped'],failed:['stopped','chip.step_failed']};
function chainRow(v,row){const c=chainOf(v);if(!c)return row;const i=Math.min(c.cursor||0,c.steps.length-1),st=c.steps[i]||{},[say,noun]=CHAIN_WORDS[v.job.flow+':'+c.kind]||CHAIN_WORDS[c.kind]||['Running the steps','The steps'];
 if(c.state==='running')return {key:'running:chain:'+c.id+i,stage:st.stage,say:say+': step '+(i+1)+' of '+c.steps.length+'.',tail:row&&/^running/.test(row.key)?row.tail:'',why:'It goes on when you leave this page.',progress:(i+((row&&row.progress)||0))/c.steps.length,chain:c,also:[{id:'chainStop',label:'stop',hint:'control.chain_stop',must:true,run:async()=>{await api(jobUrl()+'/chain/cancel',{});await openJob(S.jid,true);}}]};
 // a chain that ended well and says why (the clip is ready, a cap is reached): its reason, over the flow's own next step
 if(c.state==='done'&&c.stopped&&!pageFacts(v).goneOn.includes('chain:'+c.id)&&!(row&&/^running/.test(row.key))&&!workWaits(v,'render')&&!v.stages.some(s=>s.history.some(h=>h.started>c.ended)))
  return Object.assign({},row||{},{key:'chainend:'+c.id,stage:(row||st).stage,say:noun+(c.kind==='improve'?' are done.':' is done.'),why:plainReason(c.stopped),also:((row||{}).also||[]).concat([{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn('chain:'+c.id)}])});
 // the changes of a sequence wait until its last step, so with one waiting a transition that failed before it was never said
 const told=v.job.flow==='sequence'&&c.state==='failed';
 if(c.state==='done'||pageFacts(v).goneOn.includes('chain:'+c.id)||row&&/^running/.test(row.key)||workWaits(v,'render')&&!told)return row;
 return Object.assign({},row||{},{key:'chain:'+c.id,stage:(row||st).stage,bad:c.state==='failed',say:c.state==='cancelled'?'You stopped it at step '+(i+1)+' of '+c.steps.length+'.':noun+' stopped at step '+(i+1)+' of '+c.steps.length+'.',why:plainReason(c.stopped)||'The job\'s record holds no reason.',chain:c,also:((row||{}).also||[]).concat([{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn('chain:'+c.id)}])});}
// its steps with their notes, under the bar's sentence
function drawSteps(r){const el=$('#nextSteps'),c=r.chain;el.hidden=!c;const html=c?c.steps.map(s=>'<li class="'+esc(s.state)+'"><span class="label">'+esc((stageOf(s.stage)||(S.reg.shared||{})[s.stage]||{title:s.stage}).title)+'</span> '+chip((STEP_WORDS[s.state]||[s.state])[0],stateClass(s.state),(STEP_WORDS[s.state]||[])[1])+(s.note?' <span class="muted">'+esc(s.note)+'</span>':'')+'</li>').join(''):'';if(el.innerHTML!==html)el.innerHTML=html;}
