// look.js: the second look as a run of Claude on this laptop (2026-12-27; views/look.py, scripts/research/second_look.py).
// One press writes the request and starts the run. The bar then says the transcript's last line, with a cancel, and the
// judge panel shows the transcript as it grows. The request file stays the second way: where no run can start, the page
// asks for a session as it did before, and says why.
//
// Below the look stands what it says to change (jobs/proposals.py, views/proposals.py): a card per proposal, with a press
// that applies it and renders the draft; the editor's "director" tab; a run that plans the first clip; and the rounds.
'use strict';
Object.assign(S,{lookModel:'',lookLog:{rid:null,at:0,lines:[],busy:false},props:{jid:null,stamp:null,view:null,busy:null},lookCaps:{usd:1,looks:2}});
function lookStage(){return ((S.reg||{}).shared||{}).look||null;}
// why no run can start here, or '' when one can; a studio started before this page was written knows no such run
function lookOff(v){return lookStage()&&v.look?v.look.off:'This page is newer than the studio that serves it: start the studio again.';}
function lookRuns(v){return (v.look||{}).runs||[];}
function lookIsLive(r){return r.state==='running'||r.state==='cancelling';}
function lookLive(v){return lookRuns(v).find(lookIsLive)||null;}
// the run whose transcript the panel holds: the one that works, else the newest
function lookShown(v){return lookLive(v)||lookRuns(v)[lookRuns(v).length-1]||null;}
function lookId(q){return q.name.replace(/\.json$/,'');}
function lookOf(v,q){return lookRuns(v).find(r=>r.request===lookId(q))||null;}
function lookIsPlan(r){return r.kind==='plan';}
function lookClips(v,r){const q=v.requests.find(x=>lookId(x)===r.request);return q?q.candidates.join(', '):'the clips';}
// the newest request that still waits for an answer
function lookOpen(v){return v.requests.filter(q=>q.kind==='skeptic'&&!q.answered&&!q.superseded).pop()||null;}
function lookName(m){return String(m||'').replace(/^claude-(\w)(\w*)-(\d+)-(\d+)$/,(x,a,b,c,d)=>a.toUpperCase()+b+' '+c+'.'+d);}
function lookKnob(){return ((lookStage()||{}).knobs||[]).find(k=>k.key==='model')||{choices:[],default:''};}
function lookModel(){return S.lookModel||lookKnob().default;}
function lookTime(r){return lookIsLive(r)?fmtElapsed(Math.max(0,(Date.now()-Date.parse(r.started))/1000)):fmtS(r.wall_s>=59.5?Math.round(r.wall_s):r.wall_s);}

// ------------------------------------------------------------------ asking
// money stands on every button that starts Claude (the ruling of 2026-12-27)
function lookPaid(label){return label+', '+lookUsd()+' at most';}
function lookLabel(v){return lookOff(v)?'send the request':lookPaid('ask for a second look');}
function lookHint(v,own){return lookOff(v)?own:'control.look_ask';}
// a flow's own request body: written, then looked at; the message of a request nothing can look at says who answers it
async function askLook(body){const off=lookOff(S.view),jid=S.jid;if(off)return sendReview('/requests/skeptic',body,()=>'The request is written. '+off+' '+ANSWER_SAY);
 const q=await api('/api/jobs/'+encodeURIComponent(jid)+'/requests/skeptic',Object.assign({caps:{usd:S.lookCaps.usd}},body));return startLook(lookId(q),jid);}
async function startLook(request,jid){let no=null;try{await api('/api/jobs/'+encodeURIComponent(jid)+'/stages/look/run',{knobs:{request,model:lookModel(),usd:S.lookCaps.usd}});}catch(e){no=e;}
 if(S.jid===jid){if(edOn())S.edTab='director';S.stage='skeptic';S.ask=null;S.sig=null;setMsg(no?'Claude did not start: '+plainReason(no.message):'',no?'bad':'ok');await openJob(jid,true);}loadJobs();}
// the end of a request form: the model and the button, or why the request will wait
function lookAsk(at,own,ready){const v=S.view,off=lookOff(v),live=!!lookLive(v),k=lookKnob();
 return (off?'<p class="muted small lookoff">Claude cannot start from here. '+esc(off)+' A request then waits: '+ANSWER_HOW+'.</p>':'')+'<div class="lookask"><button class="btn" '+at+' data-hint="'+lookHint(v,own)+'"'+(live?' disabled title="Claude is looking already"':ready?'':' disabled')+'>'+lookLabel(v)+'</button>'
  +(off?'':'<label class="label muted" for="lookModel">with</label><select id="lookModel" data-hint="control.look_model">'+k.choices.map(m=>'<option value="'+esc(m)+'"'+(m===lookModel()?' selected':'')+'>'+esc(lookName(m))+'</option>').join('')+'</select>')+'</div>';}
$('#panel').addEventListener('change',e=>{if(e.target.id==='lookModel')S.lookModel=e.target.value;});
// the requests of a job, each with where it stands: a start or another try for an open one, since the bar speaks of a
// round that waits for its grade first; and what Claude wrote for the answered ones
function lookRequests(v){const reqs=v.requests.filter(q=>q.kind==='skeptic'),several=v.candidates.filter(c=>c.kind==='full').length>1,file=p=>'/api/jobs/'+encodeURIComponent(v.job.id)+'/file/answers/'+encodeURIComponent(p).replace(/%2F/g,'/');
 if(!reqs.length)return '<p class="muted">No request yet.'+(lookOff(v)?' Nothing runs by itself: '+ANSWER_HOW+'.':'')+'</p>';
 return reqs.slice().reverse().map(q=>{const r=lookOf(v,q),st=q.answered?chip('answered','ok'):r&&(lookIsLive(r)||!q.superseded)?stateChip(r.state):q.superseded?chip('replaced'):chip('waiting '+fmtAge(q.age_s),'run');
  return '<div class="req"><div><span class="data">'+esc(q.name)+'</span> '+st+'</div>'+(q.brief?'<div class="muted">'+esc(q.brief)+'</div>':'')+(several?'<div class="muted small">about '+esc(q.candidates.join(', '))+'</div>':'')+(q.answered?'<div class="lookfiles">'+(r&&r.state==='done'?'<a href="'+esc(file(lookId(q)+'/report.md'))+'" target="_blank" data-hint="control.look_report">the report</a> ':'')+'<a href="'+esc(file(q.name))+'" target="_blank" data-hint="chip.answered">the answer</a></div>':lookOff(v)||lookLive(v)||q.superseded?'':'<div class="lookfiles"><button class="btn" data-look="'+esc(lookId(q))+'" data-hint="control.look_again">'+lookPaid(r?'try again':'start it now')+'</button></div>')+'</div>';}).join('');}
$('#panel').addEventListener('click',e=>{const b=e.target.closest('[data-look]');if(b)busy(b,()=>startLook(b.dataset.look,S.jid));});

// ------------------------------------------------------------------ where it stands: the tile and the bar
// the skeptic's tile while a run works on its request, or after one stopped; null when the tile's own word stands
function lookTile(v,s){if(s.name!=='skeptic')return null;const live=lookLive(v);if(live)return {t:stateWord(live.state)+(live.progress?' '+live.progress.i+'/'+live.progress.n:''),c:'run',k:'chip.running'};
 const q=lookOpen(v),r=q&&lookOf(v,q);return r&&r.state!=='done'?{t:stateWord(r.state),c:stateClass(r.state),k:'chip.'+r.state}:null;}
function lookRunning(v){const r=lookLive(v),p=r.progress;
 return {key:'running:'+r.id,stage:'skeptic',quiet:edOn(),say:(r.state==='cancelling'?'Stopping: ':'')+(lookIsPlan(r)?'Claude is planning the clip.':'Claude is looking at '+lookClips(v,r)+'.'),tail:[p&&p.n?p.i+' of '+p.n:'',lookTime(r)].filter(Boolean).join(' · '),why:r.line||'It keeps running when you leave this page.',progress:p&&p.n?p.i/p.n:null,also:[{id:'cancelStage',label:'cancel',hint:'control.cancel',must:true,run:()=>cancelRun(r.id)}]};}
// the row of a request without an answer: a run that stopped, a run to start, or the sentence for a session
function lookRow(v,p,q,also){const r=lookOf(v,q),off=lookOff(v),names=q.candidates.join(', '),again=label=>({id:'nextAsk',label:lookPaid(label),hint:'control.look_again',run:()=>startLook(lookId(q),S.jid)});
 const read=p.stage==='skeptic'?[]:[{id:'openLook',label:'read what it did',hint:'region.look',run:()=>goStage('skeptic','#lookLog')}];
 if(off)return {key:'wait:'+q.name,stage:'skeptic',say:'Waiting for Claude.',tail:fmtAge(q.age_s),why:ANSWER_SAY+' The verdict on '+names+' comes back here. '+off,act:null,also};
 if(r&&r.state==='cancelled')return {key:'look:'+r.id,stage:'skeptic',say:'You stopped the second look at '+names+'.',why:'It gave no verdict.',act:again('look again'),also};
 if(r&&r.state!=='done')return {key:'look:'+r.id,stage:'skeptic',bad:true,say:r.state==='lost'?'The second look was cut short.':'The second look stopped.',why:r.state==='lost'?'The studio stopped while Claude worked.':plainReason(r.reason)||'The log holds no reason.',act:again('try again'),also:also.concat(read)};
 return {key:'look:'+q.name,stage:'skeptic',say:'The second look at '+names+' has not started.',why:'You asked for it '+fmtAge(q.age_s)+' ago. Claude can look now, on this laptop.',act:again('start it now'),also};}
// the button that asks from any stage: one press where a run can start, else the way to the words, whose button sends the
// request (the form of the strip view, or the director's tab: drawDirect)
function lookAct(v,label,own,run,brief){const off=lookOff(v);return {id:'nextAsk',label:off?label+'…':lookPaid(label),hint:lookHint(v,own),run:off?()=>goStage('skeptic',brief):run};}

// ------------------------------------------------------------------ the transcript
// it stands above the request's form while Claude works and after a run that stopped, and folds once there is a verdict
function lookBox(v){const r=lookShown(v);if(!r)return '';const live=lookIsLive(r),key=live?'look':r.state==='done'?'lookDone':'lookStopped',open=S.fold[key]!==undefined?S.fold[key]:r.state!=='done';
 return '<details class="look" data-fold="'+key+'"'+(open?' open':'')+'><summary data-hint="region.look"><h3>'+(live?'What Claude does':'What Claude did')+'</h3> <span class="data muted" id="lookTime"></span></summary><div class="log looklog" id="lookLog" role="region" tabindex="0" aria-label="what Claude says and does, line by line"></div></details>';}
// When the log has grown, a poll asks for what follows the last whole line it holds and adds the new lines in place. Nothing else in the
// panel is drawn again for them, so a brief you type beside it stays as it is.
function drawLook(){followRounds();drawProps();propsLoad();return drawLog();}
// each round's draft opens on the picture when it is done, as the clip of a run you started does (next.js followRun)
function followRounds(){const c=S.view&&chainOf(S.view);if(!c||c.kind==='first_cut'||c.state!=='running')return;const r=c.steps.filter(s=>s.stage==='render'&&s.record).pop();if(r&&S.roundSeen!==r.record){S.roundSeen=r.record;S.follow={jid:S.view.job.id,rid:r.record};}}
async function drawLog(){const v=S.view,r=v&&$('#lookLog')?lookShown(v):null;if(!r)return;if(S.lookLog.rid!==r.id)S.lookLog={rid:r.id,at:0,lines:[],busy:false};const L=S.lookLog;
 paintLook();$('#lookTime').textContent=lookName(r.model)+' · '+lookTime(r);if(L.busy||L.at>=r.log_bytes)return;L.busy=true;
 try{const q=await fetch('/api/jobs/'+encodeURIComponent(v.job.id)+'/file/stages/'+encodeURIComponent(r.id)+'/log.txt',{headers:{Range:'bytes='+L.at+'-'}});
  if(q.ok){const b=new Uint8Array(await q.arrayBuffer()),n=b.lastIndexOf(10)+1;L.at+=n;L.lines.push(...new TextDecoder().decode(b.subarray(0,n)).split('\n').filter(x=>x.trim()&&!x.startsWith('PROGRESS ')));}
 }catch(e){}finally{L.busy=false;}
 if(S.lookLog===L)paintLook();}
// what the second look says of each clip: the verdict and its note, above the form that asks for the next one
function lookVerdicts(v){const vd=(stageOf('skeptic')||{}).verdicts||{},names=Object.keys(vd);if(!names.length)return '';
 return '<div class="verdicts">'+names.map(n=>{const c=v.candidates.find(x=>x.kind==='full'&&x.name===n),old=c&&vd[n].judged_md5!==c.md5_mp4;
  return '<div class="verdict"><div title="'+esc('judged md5 '+(vd[n].judged_md5||'').slice(0,8)+', from '+vd[n].from)+'"><b>'+esc(n)+'</b> '+chip(vd[n].verdict,vd[n].verdict==='NOT READY'?'bad':'ok')+(old?' <span class="muted small">on an earlier render of it</span>':'')+'</div>'+(vd[n].note?'<p>'+esc(vd[n].note)+'</p>':'')+'</div>';}).join('')+'</div>';}
// the newest line stays in view, unless you scrolled up to read
function paintLook(){const el=$('#lookLog'),L=S.lookLog;if(!el)return;if(el.dataset.rid!==L.rid){el.dataset.rid=L.rid;el.dataset.n=0;el.textContent='';}
 const have=+el.dataset.n,low=!have||el.scrollHeight-el.scrollTop-el.clientHeight<40;if(have===L.lines.length)return;
 L.lines.slice(have).forEach(x=>{const d=document.createElement('div'),step=x.startsWith('> '),bad=x.startsWith('FAILED: ');d.className=step?'step':bad?'stopped':'';d.textContent=step?x.slice(2):bad?'It stopped: '+x.slice(8):x;el.append(d);});
 el.dataset.n=L.lines.length;if(low)el.scrollTop=el.scrollHeight;}

// ------------------------------------------------------------------ the proposals: what to change, a card each
// Read again when the job says that one may have changed (`look.stamp`): an answer came, a setting moved, a clip was made.
function propsOf(v){return S.props.view&&S.props.jid===v.job.id?S.props.view.proposals:[];}
// those of the clip on screen, with the plans that speak of no clip; in a before and after every one of them
function propsHere(v,c){c=c||lookClip(v);return propsOf(v).filter(p=>!p.clip||!c||v.job.flow==='align'||p.clip.kind===c.kind&&p.clip.name===c.name);}
function propsOpen(v){return propsHere(v).filter(p=>p.state==='open');}
function propsTake(jid,got){if(S.view&&S.view.job.id===jid){S.props={jid,stamp:null,view:got,busy:null};drawProps();}}
async function propsLoad(){const v=S.view,P=S.props;if(!v||!v.look||v.look.stamp===undefined)return;const jid=v.job.id,stamp=v.look.stamp;if(P.jid===jid&&P.stamp===stamp||P.busy===jid+stamp)return;P.busy=jid+stamp;let got;
 try{got=await api('/api/jobs/'+encodeURIComponent(jid)+'/proposals');}catch(e){if(S.props.busy===jid+stamp)S.props={jid,stamp,view:null,busy:null};return;}
 if(!S.view||S.view.job.id!==jid)return;const n=propsOpen(v).length;S.props={jid,stamp,view:got,busy:null};if(edOn()&&n!==propsOpen(v).length&&!typing($('#inspector')))renderInspector();renderNext();}  // the bar leads to the cards, and draws them
const PROP_CHIP={applied:['applied','ok','chip.prop_applied'],refused:['cannot be applied','bad','chip.prop_refused'],stale:['out of date','','chip.prop_stale'],dismissed:['put away','','chip.prop_dismissed']};
function propSource(p){const c=p.clip;return (p.source==='rule'?'measured on ':p.clip?'Claude, on ':'Claude, from your photos')+(c?c.name+(c.kind==='draft'?' (draft)':''):'');}
function propTurn(p){const c=p.changes.find(c=>c.target==='technique');return c?c.to:null;}
function propRow(w){return '<li><span'+(w.hint?' data-hint="'+esc(w.hint)+'"':'')+'>'+esc(w.what)+'</span><span class="data">'+(w.from?'<span class="muted">'+esc(w.from)+' →</span> ':'')+esc(w.to)+'</span></li>';}
// The buttons of an open proposal. The first card holds the screen's amber button, since applying it is what comes next.
function propActs(p,first){const live=!!lookLive(S.view)||(chainOf(S.view)||{}).state==='running',off=live?' disabled title="a run is under way"':'',turn=propTurn(p),b=(act,label,hint,cls)=>'<button class="btn'+(cls||'')+'" data-prop="'+act+'" data-hint="'+hint+'"'+off+'>'+esc(label)+'</button>',main=first?' primary':'',steps=(p.render||{}).steps;
 if(turn&&turn.flow!==S.view.job.flow)return b('turn',turn.flow==='director'?'open it and let Claude plan it, '+lookUsd()+' at most':'open it and make a first cut','control.prop_turn',main)+b('apply','open it only','control.prop_open_only')+b('dismiss','dismiss','control.prop_dismiss',' ghost');
 return b('render',S.view.job.flow==='align'?'apply and run it':steps&&steps.length===1?'apply and render step '+steps[0]:'apply and render a draft','control.prop_render',main)+b('apply','apply only','control.prop_apply')+b('dismiss','dismiss','control.prop_dismiss',' ghost');}
function propCard(p,first){const [word,cls,key]=PROP_CHIP[p.state]||[],why=p.state==='open'?'':p.reason,fr=p.frames,bad=new Map(p.refused.map(r=>[r.index,r.reason])),waits=p.state==='applied'&&!p.record&&!p.opened;
 return '<article class="prop '+esc(p.state)+'" data-pid="'+esc(p.id)+'"><h4>'+esc(p.title||'A proposal without a title')+(word?' '+chip(word,cls,key):'')+'</h4>'+(p.why?'<p>'+esc(p.why)+'</p>':'')+'<ul>'+p.words.map((w,i)=>propRow(w)+(bad.has(i)&&p.state==='refused'&&p.refused.length>1?'<li class="propno">'+esc(plainReason(bad.get(i)))+'</li>':'')).join('')+'</ul>'
  +(why?'<p class="'+(p.state==='refused'?'propno':'muted')+'">'+esc(plainReason(why).replace(/^./,c=>c.toUpperCase()))+'.</p>':'')+(waits?'<p class="muted small">Its changes wait for a render.</p>':'')+(p.expect&&p.state==='open'?'<p class="muted small">'+esc(p.expect)+'</p>':'')
  +'<div class="propfoot">'+(fr?'<button class="btn ghost" data-prop="frames" data-hint="control.prop_frames">'+(fr[0]===fr[1]?'frame '+fr[0]:'frames '+fr[0]+' to '+fr[1])+'</button>':'')+(p.opened&&p.opened!==S.view.job.id?'<button class="btn ghost" data-prop="opened" data-hint="control.prop_opened">open that job</button>':'')+'<span class="muted small" data-hint="'+(p.source==='rule'?'region.prop_rule':'region.prop_claude')+'">'+esc(propSource(p))+'</span></div>'
  +(p.state==='open'?'<div class="propacts">'+propActs(p,first)+'</div>':'')+'</article>';}
// The cards of the clip on screen: the newest answer's and what the rules say, but for the ones you put away. The open ones of
// another clip fold under that clip's name (the critique of 2026-12-27, finding 14), and everything older behind one line.
function propCards(v){const all=propsOf(v),here=propsHere(v),newest=(here.find(p=>p.source==='director')||{}).request,now=here.filter(p=>p.state!=='dismissed'&&(p.source==='rule'?p.state==='open':p.request===newest)),of=new Map();
 all.filter(p=>!here.includes(p)&&p.state==='open').forEach(p=>{const k=p.clip.name+(p.clip.kind==='draft'?' (draft)':'');of.set(k,(of.get(k)||[]).concat(p));});
 const rest=all.filter(p=>!now.includes(p)&&![...of.values()].some(xs=>xs.includes(p))),open=now.filter(p=>p.state==='open')[0],left=((S.props.view||{}).last||{}).left_out;
 now.sort((a,b)=>(a.state!=='open')-(b.state!=='open'));if(!all.length)return '';
 return (now.length?'<h3 class="proph">What to change '+hintBtn('region.proposals')+'</h3>'+now.map(p=>propCard(p,edOn()&&p===open)).join(''):'')+(left?'<p class="muted small">Claude wrote '+count(left,'more proposal')+' than the page takes.</p>':'')
  +[...of].map(([k,xs])=>'<details class="more" data-fold="'+esc('props:'+k)+'"'+(S.fold['props:'+k]?' open':'')+'><summary data-hint="region.prop_other">'+esc(count(xs.length,'proposal')+' for '+k)+'</summary>'+xs.map(p=>propCard(p,false)).join('')+'</details>').join('')
  +(rest.length?'<details class="more" data-fold="propsOld"'+(S.fold.propsOld?' open':'')+'><summary data-hint="region.prop_earlier">'+count(rest.length,'earlier proposal')+'</summary>'+rest.map(p=>propCard(p,false)).join('')+'</details>':'');}
function drawProps(){const v=S.view;if(!v)return;const html=propCards(v);document.querySelectorAll('[data-props]').forEach(el=>{if(el.propsHTML===html)return;const fk=focusKey(el);el.propsHTML=html;el.innerHTML=html;restoreFocus(el,fk);});drawDirect();}

// ------------------------------------------------------------------ what a press on a card does
const PROP_ACT={
 async render(p){return propApply(p,true);},async apply(p){return propApply(p,false);},
 async dismiss(p){propsTake(S.jid,await api(jobUrl()+'/proposals/'+encodeURIComponent(p.id)+'/dismiss',{}));},
 async turn(p){const to=propTurn(p),words=S.edWords||((S.view.requests.find(q=>lookId(q)===p.request)||{}).brief)||'',got=await propApply(p,false);if(!got||!got.technique||S.jid!==got.technique.job)return;
  if(to.flow==='director')return lookPlan(words);const why=await startCut(S.jid);await openJob(S.jid,true);if(why)setMsg('The first cut did not start: '+why,'bad');},
 async opened(p){return openJob(p.opened);},
 // the playhead goes to the first frame where the fault shows, on the clip the proposal speaks of
 frames(p){const c=p.clip,at=p.frames[0];stopPlay();if(c&&!(S.cand&&S.cand.kind===c.kind&&S.cand.name===c.name)&&S.view.candidates.some(x=>x.kind===c.kind&&x.name===c.name)){S.cand={kind:c.kind,name:c.name};S.frame=at;S.render=null;return loadRender();}S.frame=at;showFrame();}};
async function propApply(p,render){const v=S.view,jid=v.job.id;await workSync(v);const got=await api(jobUrl()+'/proposals/'+encodeURIComponent(p.id)+'/apply',{render}),t=got.technique,run=got.run;propsTake(jid,got);if(S.jid!==jid)return got;
 if(t&&t.job!==jid){S.choice=null;await loadJobs();await openJob(t.job);return got;}
 workStored(jid,got.work);if(run&&run.record)await runStarted(v,'render',{record:run.record,warnings:[]});else await openJob(jid,true);
 if(edOn()){S.edTab='director';renderInspector();}
 if(got.not_started)setMsg('It is applied, and no run started: '+plainReason(got.not_started),'bad');else if(run&&run.note)setMsg(plainReason(run.note),'');loadJobs();return got;}
document.addEventListener('click',e=>{const b=e.target.closest('[data-prop]');if(!b||b.disabled)return;const id=b.closest('.prop').dataset.pid,p=propsOf(S.view).find(p=>p.id===id);if(!p)return;e.preventDefault();e.stopPropagation();busy(b,async()=>PROP_ACT[b.dataset.prop](p)).catch(x=>{setMsg(plainReason(x.message),'bad');S.props.stamp=null;propsLoad();});});

// ------------------------------------------------------------------ the director's tab of the editor
function lookUsd(){return '$'+S.lookCaps.usd.toFixed(2);}
function lookClip(v){return S.cand&&v.candidates.find(x=>x.kind===S.cand.kind&&x.name===S.cand.name)||null;}
// without a clip the director plans one; a loop has to be lined up first, since the plan is drawn on the lined-up stills
function lookPlans(v){return v.job.flow!=='align'&&!v.candidates.length;}
function lookNot(v){if(lookPlans(v))return v.job.flow==='loop'&&!v.prep?'Line the stills up first: the plan is drawn on them.':'';if(v.job.flow==='align')return v.align.completed.length?'':'Claude compares completed exports, and this job has none yet.';const c=lookClip(v);return !c?'Choose a clip first.':((v.work||{}).looks||[]).includes(c.kind+':'+c.name)?'This shows one step or one setting alone. Choose a whole clip first.':'';}
function lookTab(v,id){const c=lookClip(v),align=v.job.flow==='align',plan=lookPlans(v),keep=$('#'+id)?$('#'+id).value:S.edWords||'',off=lookOff(v);
 return '<h2 class="vh">the director</h2><div class="ed-ask"><label class="label" for="'+id+'">'+(plan?'what the clip should do':'what you want of '+(align?'the completed exports':c?esc(candLabel(c)):'the clip'))+', in your words</label><textarea id="'+id+'" class="ed-words" data-hint="'+(align?'control.align_skeptic':'control.look_brief')+'" placeholder="'+esc(plan?'the crowd on the first photo becomes the people on the sofas':flowUI().skepticPlaceholder||'the hand jumps between the two photos; slow it down')+'">'+esc(keep)+'</textarea>'
  +(off?'<p class="muted small lookoff">Claude cannot start from here. '+esc(off)+'</p>':'')+'<div id="lookDirect"></div></div>'+(lookLive(v)?lookBox(v):'')+lookSaid(v)+'<div data-props></div>'+(lookLive(v)?'':lookBox(v))
  +(lookRuns(v).length||v.requests.some(q=>q.kind==='skeptic')?'<p class="muted small"><button class="btn ghost" data-ed="requests" data-hint="control.ed_requests">every request and its answer</button></p>':'');}
// The presses under the words. "direct it" is the amber one while no proposal of this clip is open; it says what the run may
// cost. Where no program can start, the same button sends the request, so your words are not lost (the drive's F6).
function drawDirect(){const el=$('#lookDirect'),v=S.view;if(!el||!v)return;const live=!!lookLive(v)||(chainOf(v)||{}).state==='running',not=lookNot(v),plan=lookPlans(v),sends=!!lookOff(v)&&!plan,off=!!lookOff(v)||live||!!not,amber=(sends?!live&&!not:!off)&&!propsHere(v).some(p=>p.state==='open'),k=lookKnob(),cap=(id,vals,now,say,hint)=>'<select id="'+id+'" data-hint="'+hint+'" aria-label="'+esc(say)+'">'+vals.map(x=>'<option value="'+x+'"'+(x===now?' selected':'')+'>'+(id==='lookUsd'?'$'+x.toFixed(2)+' a look':count(x,'look'))+'</option>').join('')+'</select>';
 const html='<div class="lookask"><button class="btn'+(amber?' primary':'')+'" data-direct="go" data-hint="'+(sends?'control.look_send':plan?'control.look_plan':'control.look_direct')+'"'+((sends?live||not:off)?' disabled':'')+'>'+(sends?'send the request':'direct it, '+lookUsd()+' at most')+'</button><select id="lookModel" data-hint="control.look_model" aria-label="the model">'+k.choices.map(m=>'<option value="'+esc(m)+'"'+(m===lookModel()?' selected':'')+'>'+esc(lookName(m))+'</option>').join('')+'</select></div>'
  +(not?'<p class="muted small">'+esc(not)+'</p>':'')
  +(plan||v.job.flow==='align'?'':'<div class="lookask"><button class="btn" data-direct="improve" data-hint="control.look_improve"'+(off?' disabled':'')+'>let it improve the clip by itself: '+count(S.lookCaps.looks,'look')+', '+lookUsd()+' each at most</button></div>')
  +'<div class="lookcaps">'+cap('lookUsd',[.5,1,2,3],S.lookCaps.usd,'the most one look may cost','control.look_usd')+(plan||v.job.flow==='align'?'':cap('lookLooks',[1,2,3,4],S.lookCaps.looks,'how many looks the rounds may take','control.look_looks')+'<button class="btn ghost" data-direct="plan" data-hint="control.look_again_plan"'+(lookOff(v)||live?' disabled':'')+'>'+lookPaid('plan it anew')+'</button>')+'</div>';
 if(el.directHTML===html||typing(el))return;const fk=focusKey(el);el.directHTML=html;el.innerHTML=html;restoreFocus(el,fk);}
// what the last run said of the clip on screen, or of the clip it planned, and what it cost
function lookSaid(v){const c=lookClip(v),last=((S.props.jid===v.job.id&&S.props.view)||{}).last,mine=c&&c.verdict,ran=last&&(mine?mine.from===last.request+'.json':!c)?last:null;if(v.job.flow==='align')return lookVerdicts(v);if(!mine&&!(ran&&ran.note))return '';const r=ran&&lookRuns(v).find(r=>r.request===ran.request),cost=ran&&ran.cost;
 return '<div class="verdicts"><div class="verdict">'+(mine?'<div><b>'+esc(c.name)+'</b> '+chip(mine.verdict,mine.verdict==='NOT READY'?'bad':'ok')+'</div>':'')+'<p>'+esc(mine?mine.note:ran.note)+'</p>'+(cost?'<p class="muted small">'+(r&&r.wall_s!=null?lookTime(r)+', ':'')+(cost.usd!=null?'$'+cost.usd.toFixed(2)+' at list price':'')+(r&&r.state==='done'?' <a href="/api/jobs/'+encodeURIComponent(v.job.id)+'/file/answers/'+encodeURIComponent(ran.request)+'/report.md" target="_blank" data-hint="control.look_report">the report</a>':'')+'</p>':'')+'</div></div>';}
async function directIt(){const v=S.view;if(lookPlans(v))return lookPlan();if(v.job.flow==='align')return alAsk();const c=lookClip(v),body={brief:fieldOr('#'+edBrief(),''),candidates:[(c.kind==='draft'?'draft:':'')+c.name]};if(v.job.flow==='pair')body.crops=[pairCrops(c)];S.edWords=body.brief;return askLook(body);}
// The director plans the open job's clip and shows its plan as a proposal. The next bar's "let the director plan it" calls
// this too (next.js WAYS), so it opens the tab itself. `words` come along from another job; else the field has them.
async function lookPlan(words){const v=S.view,jid=S.jid,off=lookOff(v),field=$('#'+edBrief()),brief=typeof words==='string'?words:fieldOr('#'+edBrief(),S.edWords||'');if(field)field.value=brief;if(off){setMsg('Claude cannot start from here. '+off,'bad');return;}if(!edOn())setViewMode('editor');S.edWords=brief;await workSync(v);
 let q;try{q=await api('/api/jobs/'+encodeURIComponent(jid)+'/requests/plan',{brief,caps:{usd:S.lookCaps.usd}});}catch(e){if(S.jid===jid){S.edTab='director';renderInspector();setMsg('Claude did not start: '+plainReason(e.message),'bad');}return;}
 return startLook(lookId(q),jid);}
async function improveIt(){const v=S.view,jid=S.jid,c=lookClip(v),brief=fieldOr('#'+edBrief(),'');S.edWords=brief;await workSync(v);await api(jobUrl()+'/chain',{kind:'improve',caps:{looks:S.lookCaps.looks,usd:S.lookCaps.usd},brief,model:lookModel(),clip:c?{kind:c.kind,name:c.name}:null});if(S.jid!==jid)return;S.edTab='director';S.ask=null;await openJob(jid,true);loadJobs();}
document.addEventListener('click',e=>{const b=e.target.closest('[data-direct]');if(!b||b.disabled)return;const go={go:directIt,plan:lookPlan,improve:improveIt}[b.dataset.direct];busy(b,async()=>go()).catch(x=>setMsg(plainReason(x.message),'bad'));});
document.addEventListener('change',e=>{if(e.target.id==='lookUsd')S.lookCaps.usd=+e.target.value;else if(e.target.id==='lookLooks')S.lookCaps.looks=+e.target.value;else return;e.target.blur();drawProps();});
