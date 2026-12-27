// rail.js: the rail, in the order of the work: "new…", the running tasks, the requests that wait for Claude, the jobs
// grouped by scene with their filter, then the models and the keys at the foot; the loop's new-job form and the form
// that opens an older run folder, which stand on the start screen (home.js).
'use strict';
Object.assign(S,{openGroups:{},filter:'',jobTab:null,stands:{}});
// One group per scene, over every flow, since a change of technique opens a job of another flow on the same photos under the
// same name (2026-12-27). `tops` holds the newest job of each flow, the newest first; the group with the newest job is on top.
// The rail and the start screen draw the same groups; GET /api/jobs holds every field.
function jobStamp(j){return String(j.created||'');}
function jobGroups(jobs){const by=new Map();jobs.filter(j=>!j.joint_of).sort((a,b)=>jobStamp(a)<jobStamp(b)?1:-1).forEach(j=>{const k=j.seq;if(!by.has(k))by.set(k,{key:k,seq:j.seq,jobs:[],tops:[],rest:[]});const g=by.get(k);(g.tops.some(x=>x.flow===j.flow)?g.rest:g.tops).push(j);g.jobs.push(j);});return [...by.values()];}
function jobDay(j){return jobStamp(j).slice(0,16).replace('T',' ');}
// Where a job stands. GET /api/jobs says nothing of an alignment or of a still that would not line up, so the rail read "no
// render yet" for a refused pair and a calm count beside a red bar (the critique of 2026-12-26, 18; T149). A flow's `stands`
// reads the words from the job's own view, as the bar does; they are kept by the row's state, so a poll asks for nothing twice.
function standsKey(j){return [j.id,j.last_render,j.last_attempt,j.candidates,j.unjudged,j.round,j.graded,j.running.length].join('|');}
function keepStands(j,v){const f=j&&(FLOW_UI[v.job.flow]||{}).stands;if(!f)return;const k=standsKey(j),s=f(v)||{};if(JSON.stringify(S.stands[k])===JSON.stringify(s))return;S.stands[k]=s;document.querySelectorAll('[data-stands="'+CSS.escape(j.id)+'"]').forEach(x=>{x.innerHTML=jobStands(j);});}
// one job after the other, and only the rows on the screen: the rail draws first and corrects itself
let standsRun=false;
async function readStands(){if(standsRun)return;standsRun=true;try{for(const x of [...document.querySelectorAll('#jobs [data-stands]')]){const j=S.jobs.find(q=>q.id===x.dataset.stands);if(j&&(FLOW_UI[j.flow]||{}).stands&&!S.stands[standsKey(j)])await jobThumbs(j);}}finally{standsRun=false;}}
// in a chip with a word: the flow's own word, else its round, else its renders, else its last render's state
function jobStands(j){const own=S.stands[standsKey(j)];if(own&&own.t)return chip(own.t,own.c,own.k);if(j.round)return chip('round '+j.round+(j.graded?' graded':(j.ungraded_by_his_word?' left ungraded':' waits for your grade')),j.graded?'ok':'info','chip.round');
 if(j.candidates)return chip(count(j.candidates,'render')+(j.unjudged?(j.unjudged===j.candidates?', no second look yet':', '+j.unjudged+' without a second look'):''),j.unjudged?'info':'ok','chip.candidates');
 return j.last_render==='none'?chip('no render yet','','chip.none'):(j.last_render==='done'?chip('drafts only','','chip.draft'):stateChip(j.last_render));}
function jobRow(j){return '<li class="job" data-id="'+esc(j.id)+'" data-hint="region.rail" data-detail="'+esc(j.id+(j.source?' · from '+j.source:''))+'" tabindex="-1" aria-current="'+(j.id===S.jid)+'"><div class="name">'+esc(j.seq)+' <span class="muted">'+esc(flowWord(j.flow))+'</span></div><div class="meta">'+esc(jobDay(j))+(j.source&&j.source!==j.seq?' · '+esc(j.source):'')+'</div><div class="stands"><span data-stands="'+esc(j.id)+'">'+jobStands(j)+'</span>'+(j.last_attempt?' '+chip('last run '+stateWord(j.last_attempt),stateClass(j.last_attempt),'chip.'+j.last_attempt):'')+(j.adopted?' '+chip('adopted'):'')+'</div></li>';}
function matchJob(j,q){return !q||(j.seq+' '+flowWord(j.flow)+' '+(j.source||'')+' '+j.id).toLowerCase().includes(q);}
async function loadJobs(){const was=S.jobs;S.jobs=await api('/api/jobs');
 // a run that ended changed what its job holds, while the row reads as it did before the run
 was.filter(j=>j.running.length).forEach(j=>{const now=S.jobs.find(x=>x.id===j.id);if(now&&!now.running.length)[S.stands,S.thumbs].forEach(m=>{delete m[standsKey(now)];});});
 if(S.view&&S.view.job.id===S.jid)keepStands(S.jobs.find(j=>j.id===S.jid),S.view);drawJobs();drawTasks();const reqs=await api('/api/requests');drawRequests(reqs);drawHomeJobs();}
function drawJobs(){const ul=$('#jobs'),q=S.filter.trim().toLowerCase();const sig=JSON.stringify([S.jobs,S.jid,q,S.openGroups]);if(sig===S.jobsSig)return;S.jobsSig=sig;const fk=focusKey(ul);
 const gs=jobGroups(S.jobs.filter(j=>matchJob(j,q)));
 ul.innerHTML=gs.length?gs.map(g=>{const open=S.openGroups[g.key]!==undefined?S.openGroups[g.key]:g.rest.some(j=>j.id===S.jid)||!!q;const more=g.rest.length;
  return g.tops.map(jobRow).join('')+(more?'<li class="jobmore" data-group="'+esc(g.key)+'" data-hint="control.job_group" tabindex="-1" role="button" aria-expanded="'+open+'">'+(open?'hide ':'')+count(more,'earlier job')+'</li>'+(open?g.rest.map(jobRow).join(''):''):'');}).join(''):'<li class="muted railnote">'+(S.jobs.length?'no job matches "'+esc(S.filter)+'"':'no jobs yet')+'</li>';
 $('#jobCount').textContent=S.jobs.length?String(S.jobs.length):'';$('#jobFilter').hidden=S.jobs.length<8&&!q;
 wireJobs(ul);if(fk)restoreFocus(ul,fk);readStands();}
// the list is one Tab stop: the open job, else the last one opened, else the first; the arrows move, Enter opens
function wireJobs(ul){const rows=[...ul.querySelectorAll('.job,.jobmore')];if(!rows.length)return;let last=null;try{last=localStorage.getItem('studio_job');}catch(e){}
 const tab=rows.find(x=>x.dataset.id&&x.dataset.id===S.jobTab)||rows.find(x=>x.dataset.id===S.jid)||rows.find(x=>x.dataset.id===last)||rows[0];tab.tabIndex=0;
 const to=x=>{if(!x)return;rows.forEach(r=>{r.tabIndex=-1;});x.tabIndex=0;S.jobTab=x.dataset.id||null;x.focus();x.scrollIntoView({block:'nearest'});};
 const go=x=>x.dataset.id?goJob(x.dataset.id):toggleGroup(x.dataset.group,x.getAttribute('aria-expanded')!=='true');
 rows.forEach((x,i)=>{x.onclick=()=>go(x);x.onkeydown=e=>{e.stopPropagation();const k=e.key;if(k==='Enter'||k===' '){e.preventDefault();go(x);}else if(k==='ArrowDown'||k==='ArrowUp'){e.preventDefault();to(rows[i+(k==='ArrowDown'?1:-1)]);}else if(k==='Home'||k==='End'){e.preventDefault();to(rows[k==='Home'?0:rows.length-1]);}};});}
// a job that cannot be read (its folder is gone, the server is down) leaves you on the start screen, not between two jobs
async function goJob(id,stage){try{await openJob(id,false,stage);}catch(e){showHome(true);if(/does not answer/.test(e.message))serverGone();}}
function toggleGroup(key,open){S.openGroups[key]=open;drawJobs();}
// the open job's row, marked and in view; a poll does not scroll the rail under the pointer
function markOpenJob(){const was=S.shownJob;S.shownJob=S.jid;S.jobsSig=null;drawJobs();if(was===S.jid)return;const li=document.querySelector('#jobs .job[aria-current="true"]');if(li)li.scrollIntoView({block:'nearest'});}
// a running record as "render · a2 · 12/50 · 38 s" (critique A2, P2 8); a press opens its job. The two lists above the
// jobs show only while they hold something, so the jobs never move down for "idle"
function drawTasks(){const run=[];S.jobs.forEach(j=>j.running.forEach(r=>run.push({job:j,rec:r})));$('#runBox').hidden=!run.length;
 $('#tasks').innerHTML=run.map(({job,rec})=>'<li class="kv"><button class="linkish data" data-open="'+esc(job.id)+'" data-stage="'+esc(rec.stage==='look'?'skeptic':rec.stage)+'" data-hint="control.rail_task" data-detail="'+esc(job.seq+' · '+job.id+' · '+rec.id)+'">'+esc([job.id===S.jid?null:job.seq,rec.stage==='look'?'second look':rec.stage,rec.name,rec.progress?rec.progress.i+'/'+rec.progress.n:null,rec.elapsed_s!=null?fmtElapsed(rec.elapsed_s):null].filter(x=>x!=null&&x!=='').join(' · '))+'</button>'+chip('running','run')+'</li>').join('');}
// a request that a run works on stands under Running, not here
function drawRequests(all){const reqs=all.filter(r=>!r.looking);$('#reqBox').hidden=!reqs.length;$('#reqs').innerHTML=reqs.map(r=>{const job=r.job||String(r.file||'').split('/').slice(-3)[0];return '<li class="kv"><button class="linkish data" data-open="'+esc(job)+'" data-stage="'+esc(r.kind||'skeptic')+'" data-hint="control.rail_task" data-detail="'+esc(r.file)+'">'+esc(r.name)+'</button>'+chip('waiting '+fmtAge(r.age_s),'run')+'</li>';}).join('');}
['#tasks','#reqs'].forEach(q=>$(q).addEventListener('click',e=>{const b=e.target.closest('[data-open]');if(b)goJob(b.dataset.open,b.dataset.stage);}));
function fmtElapsed(s){return s<60?Math.round(s)+' s':fmtS(s);}
async function loadModels(){const ms=await api('/api/models');const bad=ms.filter(m=>!m.ready);$('#modelsSay').innerHTML=bad.length?chip(bad.length+' of '+ms.length+' missing','bad','chip.model_missing'):'<span class="muted">'+ms.length+' of '+ms.length+' models ready</span>';$('#modelsBox').open=bad.length>0;
 $('#models').innerHTML=ms.map(m=>'<li class="kv"><span>'+esc(m.name)+'</span>'+chip(m.ready?'ready, offline':'missing',m.ready?'ok':'bad',m.ready?'chip.model_ready':'chip.model_missing')+'</li>').join('');}
$('#jobFilter').oninput=e=>{S.filter=e.target.value;drawJobs();};
$('#jobFilter').onkeydown=e=>{e.stopPropagation();if(e.key==='ArrowDown'){e.preventDefault();const li=document.querySelector('#jobs [tabindex="0"]');if(li)li.focus();}if(e.key==='Escape'&&S.filter){e.target.value='';S.filter='';drawJobs();}};
$('#railNew').onclick=()=>showHome(true);$('#homeLink').onclick=()=>showHome(true);
// the loop's two forms; every opener closes the other forms first (critique B, minor 1)
function openLoopForm(){if(!$('#newFolder').picked)pickInto('newFolder',[]);openForm('loop',$('#newForm'),'#newFolder [data-pick]');}
$('#newCancel').onclick=()=>closeForms(true);
$('#btnAdopt').onclick=()=>{if(!$('#adoptRoot').picked)pickInto('adoptRoot',[]);openForm('loop',$('#adoptForm'),'#adoptRoot [data-pick]');};
$('#adoptCancel').onclick=()=>openLoopForm();
function loopFormGo(quiet){const folder=pickedPath('newFolder');if(!folder){formErr($('#newErr'),'The folder of photos is not chosen yet.','#newFolder');return null;}return makeJob($('#newErr'),{flow:'loop',folder,seq:$('#newSeq').value.trim()||undefined},['loop',folder],{folder:'#newFolder',seq:'#newSeq'},quiet);}
$('#newGo').onclick=()=>busy($('#newGo'),()=>loopFormGo(false));$('#newOpen').onclick=()=>busy($('#newOpen'),()=>loopFormGo(true));
$('#adoptGo').onclick=()=>busy($('#adoptGo'),()=>{const adopt=pickedPath('adoptRoot'),seq=$('#adoptSeq').value;if(!adopt||!seq){formErr($('#adoptErr'),adopt?'This folder holds no lined-up photo set (in/<name>/prep.json).':'The run folder is not chosen yet.','#adoptRoot');return null;}return makeJob($('#adoptErr'),{flow:'loop',adopt,seq});});
Object.assign(flowEntry('loop'),{newJob:openLoopForm,inputsWord:'stills',start:{order:1,title:'Make a loop',takes:'2 to 10 photos of one scene, from a folder',word:'loop'}});
