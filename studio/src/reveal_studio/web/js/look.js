// look.js: the second look as a run of Claude on this laptop (2026-12-27; views/look.py, scripts/research/second_look.py).
// One press writes the request and starts the run. The bar then says the transcript's last line, with a cancel, and the
// judge panel shows the transcript as it grows. The request file stays the second way: where no run can start, the page
// asks for a session as it did before, and says why.
'use strict';
Object.assign(S,{lookModel:'',lookLog:{rid:null,at:0,lines:[],busy:false}});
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
function lookClips(v,r){const q=v.requests.find(x=>lookId(x)===r.request);return q?q.candidates.join(', '):'the clips';}
// the newest request that still waits for an answer
function lookOpen(v){return v.requests.filter(q=>q.kind==='skeptic'&&!q.answered&&!q.superseded).pop()||null;}
function lookName(m){return String(m||'').replace(/^claude-(\w)(\w*)-(\d+)-(\d+)$/,(x,a,b,c,d)=>a.toUpperCase()+b+' '+c+'.'+d);}
function lookKnob(){return ((lookStage()||{}).knobs||[]).find(k=>k.key==='model')||{choices:[],default:''};}
function lookModel(){return S.lookModel||lookKnob().default;}
function lookTime(r){return lookIsLive(r)?fmtElapsed(Math.max(0,(Date.now()-Date.parse(r.started))/1000)):fmtS(r.wall_s);}

// ------------------------------------------------------------------ asking
function lookLabel(v){return lookOff(v)?'send the request':'ask for a second look';}
function lookHint(v,own){return lookOff(v)?own:'control.look_ask';}
// a flow's own request body: written, then looked at; the message of a request nothing can look at says who answers it
async function askLook(body){const off=lookOff(S.view),jid=S.jid;if(off)return sendReview('/requests/skeptic',body,()=>'The request is written. '+off+' '+ANSWER_SAY);
 const q=await api('/api/jobs/'+encodeURIComponent(jid)+'/requests/skeptic',body);return startLook(lookId(q),jid);}
async function startLook(request,jid){let no=null;try{await api('/api/jobs/'+encodeURIComponent(jid)+'/stages/look/run',{knobs:{request,model:lookModel()}});}catch(e){no=e;}
 if(S.jid===jid){S.stage='skeptic';S.ask=null;S.sig=null;setMsg(no?'Claude did not start: '+plainReason(no.message):'',no?'bad':'ok');await openJob(jid,true);}loadJobs();}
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
  return '<div class="req"><div><span class="data">'+esc(q.name)+'</span> '+st+'</div>'+(q.brief?'<div class="muted">'+esc(q.brief)+'</div>':'')+(several?'<div class="muted small">about '+esc(q.candidates.join(', '))+'</div>':'')+(q.answered?'<div class="lookfiles">'+(r&&r.state==='done'?'<a href="'+esc(file(lookId(q)+'/report.md'))+'" target="_blank" data-hint="control.look_report">the report</a> ':'')+'<a href="'+esc(file(q.name))+'" target="_blank" data-hint="chip.answered">the answer</a></div>':lookOff(v)||lookLive(v)||q.superseded?'':'<div class="lookfiles"><button class="btn" data-look="'+esc(lookId(q))+'" data-hint="control.look_again">'+(r?'try again':'start it now')+'</button></div>')+'</div>';}).join('');}
$('#panel').addEventListener('click',e=>{const b=e.target.closest('[data-look]');if(b)busy(b,()=>startLook(b.dataset.look,S.jid));});

// ------------------------------------------------------------------ where it stands: the tile and the bar
// the skeptic's tile while a run works on its request, or after one stopped; null when the tile's own word stands
function lookTile(v,s){if(s.name!=='skeptic')return null;const live=lookLive(v);if(live)return {t:stateWord(live.state)+(live.progress?' '+live.progress.i+'/'+live.progress.n:''),c:'run',k:'chip.running'};
 const q=lookOpen(v),r=q&&lookOf(v,q);return r&&r.state!=='done'?{t:stateWord(r.state),c:stateClass(r.state),k:'chip.'+r.state}:null;}
function lookRunning(v){const r=lookLive(v),p=r.progress;
 return {key:'running:'+r.id,stage:'skeptic',say:(r.state==='cancelling'?'Stopping: ':'')+'Claude is looking at '+lookClips(v,r)+'.',tail:[p&&p.n?p.i+' of '+p.n:'',lookTime(r)].filter(Boolean).join(' · '),why:r.line||'It keeps running when you leave this page.',progress:p&&p.n?p.i/p.n:null,also:[{id:'cancelStage',label:'cancel',hint:'control.cancel',must:true,run:()=>cancelRun(r.id)}]};}
// the row of a request without an answer: a run that stopped, a run to start, or the sentence for a session
function lookRow(v,p,q,also){const r=lookOf(v,q),off=lookOff(v),names=q.candidates.join(', '),again=label=>({id:'nextAsk',label,hint:'control.look_again',run:()=>startLook(lookId(q),S.jid)});
 const read=p.stage==='skeptic'?[]:[{id:'openLook',label:'read what it did',hint:'region.look',run:()=>goStage('skeptic','#lookLog')}];
 if(off)return {key:'wait:'+q.name,stage:'skeptic',say:'Waiting for Claude.',tail:fmtAge(q.age_s),why:ANSWER_SAY+' The verdict on '+names+' comes back here. '+off,act:null,also};
 if(r&&r.state==='cancelled')return {key:'look:'+r.id,stage:'skeptic',say:'You stopped the second look at '+names+'.',why:'It gave no verdict.',act:again('look again'),also};
 if(r&&r.state!=='done')return {key:'look:'+r.id,stage:'skeptic',bad:true,say:r.state==='lost'?'The second look was cut short.':'The second look stopped.',why:r.state==='lost'?'The studio stopped while Claude worked.':plainReason(r.reason)||'The log holds no reason.',act:again('try again'),also:also.concat(read)};
 return {key:'look:'+q.name,stage:'skeptic',say:'The second look at '+names+' has not started.',why:'You asked for it '+fmtAge(q.age_s)+' ago. Claude can look now, on this laptop.',act:again('start it now'),also};}
// the button that asks from any stage: one press where a run can start, else the way to the form
function lookAct(v,label,own,run,brief){const off=lookOff(v);return {id:'nextAsk',label:off?label+'…':label,hint:lookHint(v,own),run:off?()=>goStage('skeptic',brief):run};}
function lookWords(v,p,brief){return lookOff(v)||p.stage==='skeptic'?[]:[{id:'askWords',label:'say what to look at…',hint:'control.look_words',run:()=>goStage('skeptic',brief)}];}

// ------------------------------------------------------------------ the transcript
// it stands above the request's form while Claude works and after a run that stopped, and folds once there is a verdict
function lookBox(v){const r=lookShown(v);if(!r)return '';const live=lookIsLive(r),key=live?'look':r.state==='done'?'lookDone':'lookStopped',open=S.fold[key]!==undefined?S.fold[key]:r.state!=='done';
 return '<details class="look" data-fold="'+key+'"'+(open?' open':'')+'><summary data-hint="region.look"><h3>'+(live?'What Claude does':'What Claude did')+'</h3> <span class="data muted" id="lookTime"></span></summary><div class="log looklog" id="lookLog" role="region" tabindex="0" aria-label="what Claude says and does, line by line"></div></details>';}
// When the log has grown, a poll asks for what follows the last whole line it holds and adds the new lines in place. Nothing else in the
// panel is drawn again for them, so a brief you type beside it stays as it is.
async function drawLook(){const v=S.view,r=v&&$('#lookLog')?lookShown(v):null;if(!r)return;if(S.lookLog.rid!==r.id)S.lookLog={rid:r.id,at:0,lines:[],busy:false};const L=S.lookLog;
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
