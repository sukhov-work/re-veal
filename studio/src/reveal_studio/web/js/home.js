// home.js: the start screen: one tile per flow with its form under the row, and every scene with where it stands. It shows
// when no job was ever opened here, and from the wordmark or "new…" in the rail. The keys list is here too.
'use strict';
Object.assign(S,{homeFlow:null,thumbs:{}});
// going to the start screen closes the open job: the poll, the player and every global key read the state cleared here
function showHome(on){const was=$('#home').hidden;$('#home').hidden=!on;$('#job').hidden=on;if(!on)return;
 stopPlay();Object.assign(S,{jid:null,view:null,stage:null,cand:null,render:null,ask:null,msg:null,focusLater:null,panelStage:null,insSig:null});try{sessionStorage.setItem('studio_open','{"home":true}');}catch(e){}
 document.title='Reveal studio';$('#panel').innerHTML='';renderInspector();markOpenJob();drawHome();schedulePoll(null,was?1500:5000);}
function drawHome(){drawNewJobs();drawHomeJobs();drawKept();}
// what this browser keeps beside the job folders: the paths you used and the rows you answered with "go on" (the owner's
// ruling of 2026-12-26); one press clears both
function drawKept(){let any=false;try{any=['studio_recent','studio_goon'].some(k=>Object.values(JSON.parse(localStorage.getItem(k)||'{}')).some(x=>x.length));}catch(e){}$('#kept').hidden=!any;}
$('#forget').onclick=()=>{try{['studio_recent','studio_goon'].forEach(k=>localStorage.removeItem(k));}catch(e){}drawRecent();drawKept();focusQuiet(document.querySelector('#newJobs [data-flow]'));};
// one tile per enabled flow that registers newJob, in the order its `start` names (an align flow's comes first); drawn
// once the registry is in. The loop's keeps its id, #btnNew, and another flow's is #btnNew_<flow>
function startFlows(){return Object.keys((S.reg||{}).flows||{}).filter(f=>FLOW_UI[f]&&FLOW_UI[f].newJob).sort((a,b)=>((FLOW_UI[a].start||{}).order||9)-((FLOW_UI[b].start||{}).order||9));}
function drawNewJobs(){const box=$('#newJobs');if(!box||!S.reg)return;const fk=focusKey(box);
 box.classList.toggle('nopics',!S.jobs.some(j=>j.last_render!=='none'));
 box.innerHTML=startFlows().map(f=>{const s=FLOW_UI[f].start||{title:'New '+f+' job',takes:''},loop=f==='loop';
  return '<button class="start" id="'+(loop?'btnNew':'btnNew_'+esc(f))+'" data-flow="'+esc(f)+'" data-hint="'+(loop?'control.new_job':esc('control.'+f+'_new_job'))+'" aria-expanded="'+(S.homeFlow===f)+'"><span class="thumb empty" data-tile="'+esc(f)+'">no clip yet</span><span class="t">'+esc(s.title)+'</span><span class="muted">'+esc(s.takes)+'</span></button>';}).join('');
 box.querySelectorAll('[data-flow]').forEach(b=>b.onclick=()=>FLOW_UI[b.dataset.flow].newJob());restoreFocus(box,fk);tilePictures();}
// the last clip of each kind on its tile, from the newest of its jobs that holds one
async function tilePictures(){const gs=jobGroups(S.jobs);for(const f of startFlows()){const js=gs.flatMap(g=>g.jobs).filter(j=>j.flow===f).filter(j=>j.last_render!=='none').slice(0,3);for(const j of js){const t=(await jobThumbs(j)).render;if(!t)continue;const el=document.querySelector('[data-tile="'+f+'"]');if(el){el.classList.remove('empty');el.innerHTML='<img src="'+esc(t)+'" alt="">';}break;}}}
// a job's pictures as its own view names them (the server knows which thumbnails exist), read once per state of the job
async function jobThumbs(j){const k=standsKey(j);if(!S.thumbs[k])S.thumbs[k]=api('/api/jobs/'+encodeURIComponent(j.id)).then(v=>{keepStands(j,v);const t=n=>(v.stages.find(s=>s.name===n)||{}).thumb;return {render:t('render')||t('finish'),any:t('render')||t('finish')||t('import')};}).catch(()=>({}));return S.thumbs[k];}

// ------------------------------------------------------------------ the forms, one open at a time
function openForm(flow,form,focus){closeForms();S.homeFlow=flow;form.hidden=false;document.querySelectorAll('#newJobs [data-flow]').forEach(b=>b.setAttribute('aria-expanded',String(b.dataset.flow===flow)));drawRecent();focusQuiet($(focus));}
function closeForms(back){const f=S.homeFlow;S.homeFlow=null;document.querySelectorAll('#newForm,#adoptForm,#flowForms > *').forEach(x=>{x.hidden=true;});document.querySelectorAll('#newJobs [data-flow]').forEach(b=>b.setAttribute('aria-expanded','false'));
 if(back&&f){const b=document.querySelector('#newJobs [data-flow="'+f+'"]');if(b)b.focus();}}
// a new job: the paths are kept for next time, and the first cut starts at once. `quiet` opens the job with nothing running;
// an older run folder has its clips already
async function makeJob(err,body,recent,fields,quiet){formErr(err,'');try{const r=await api('/api/jobs',body);if(recent)keepRecent(recent[0],recent[1]);closeForms();const why=quiet||body.adopt?'':await startCut(r.id);await loadJobs();await openJob(r.id);if(why)setMsg('The first cut did not start: '+why,'bad');focusQuiet($('#nextSay'));}catch(e){formErr(err,e.message,fields&&e.extra&&fields[e.extra.field]);}}
// the two buttons of a new-job form: the amber one makes a first cut, the other opens the job alone (`make` takes which)
function wireStart(go,open,make){$(go).onclick=()=>busy($(go),()=>make(false));$(open).onclick=()=>busy($(open),()=>make(true));}

// ------------------------------------------------------------------ a photo or a folder of a form, through the file dialog
// Each field by its id: what the dialog takes and says, and the words of its button. No form has a field for a path: where no
// program opens a dialog, pick.js turns the field into a typed one and says why
const PICKS={newFolder:{kind:'folder',prompt:'prompt.photo_folder',label:'choose the folder…',aria:'the folder of photos'},adoptRoot:{kind:'folder',prompt:'prompt.run_folder',label:'choose the run folder…',aria:'the run folder',after:adoptSets},
 pairA:{kind:'photo',prompt:'prompt.photo_a',label:'choose photo A…',aria:'photo A'},pairB:{kind:'photo',prompt:'prompt.photo_b',label:'choose photo B…',aria:'photo B'},
 alA:{kind:'photo',prompt:'prompt.before',label:'choose the before photo…',aria:'the before photo'},alB:{kind:'photo',prompt:'prompt.after',label:'choose the after photo…',aria:'the after photo'}};
function pickField(id,title,hint){return '<div class="field pickfield" data-pick-of="'+id+'"><span class="label">'+title+hintBtn(hint)+'</span><div class="picked" id="'+id+'" tabindex="-1"></div><div class="picks" id="'+id+'Pics"></div></div>';}
function pickInto(id,paths){const host=$('#'+id),o=PICKS[id];drawPicked(host,paths,Object.assign({},o,{onpick:got=>{clearErr(host);pickPics(id,got[0]);if(o.after)o.after(got[0]);}}));pickPics(id,host.picked[0]);}
function pickedPath(id){return (($('#'+id)||{}).picked||[])[0]||'';}
// the small pictures of what was picked: a photo, or the stills of a folder in the order the job takes them. A path used before
// came from no dialog of this server, so it shows its name alone
async function pickPics(id,path){const box=$('#'+id+'Pics'),key=path&&S.pickIds[path];box.innerHTML='';box.dataset.of=path||'';if(!key)return null;let got;try{got=await api('/api/picked/'+key);}catch(e){return null;}if(box.dataset.of!==path)return null;
 box.innerHTML=got.stills.map(s=>s.url?'<img src="'+esc(s.url)+'" alt="'+esc(s.name)+'" title="'+esc(s.name)+'">':'<span class="nopic muted small">'+esc(s.name)+' shows after the first run</span>').join('')+(PICKS[id].kind==='folder'&&got.count?'<span class="muted small">'+count(got.count,'photo')+'</span>':'');
 return got;}
// the photo sets of an older run folder: one is taken by itself, of several you choose. Where no dialog opens, the folder is
// typed and has no id to read its sets by, so the set's name is typed too
async function adoptSets(path){if($('#adoptRoot .pick-typed')){if($('#adoptSeq').matches('select'))$('#adoptSeq').outerHTML='<input id="adoptSeq" data-hint="control.run_sequence" autocomplete="off" spellcheck="false">';return;}const key=S.pickIds[path];let sets=[];try{sets=key?(await api('/api/picked/'+key)).sequences:[];}catch(e){}const f=$('#adoptSeq');f.innerHTML=sets.map(s=>'<option>'+esc(s)+'</option>').join('');f.disabled=sets.length<2;}
// what a form refuses stands under the field it is about, which takes the failed colour and the focus (DESIGN.md, Inputs); a
// refusal that names no field stands under the form
function formErr(err,text,q){const f=err.closest('.newform'),el=q&&$(q);f.querySelectorAll('[aria-invalid]').forEach(clearErr);err.textContent=el?'':text||'';if(el&&text){fieldErr(el,text);el.focus();}}
function fieldErr(el,text){el.setAttribute('aria-invalid','true');el.setAttribute('aria-describedby',el.id+'Err');const row=el.closest('.knob');(row||el).insertAdjacentHTML(row?'beforeend':'afterend','<span class="fielderr" role="alert" id="'+el.id+'Err">'+esc(text.charAt(0).toUpperCase()+text.slice(1))+'</span>');}
function clearErr(el){el.removeAttribute('aria-invalid');el.removeAttribute('aria-describedby');const e=$('#'+el.id+'Err');if(e)e.remove();}
$('#forms').addEventListener('input',e=>{if(e.target.matches('[aria-invalid]'))clearErr(e.target);});
$('#forms').addEventListener('keydown',e=>{e.stopPropagation();if(e.key!=='Enter'||!e.target.matches('input'))return;const f=e.target.closest('#newForm,#adoptForm,#flowForms > *');const b=f&&f.querySelector('.btn.primary');if(b){e.preventDefault();b.click();}});
// the paths used before, newest first, five per flow; a press fills the form
function recents(){try{return JSON.parse(localStorage.getItem('studio_recent')||'{}');}catch(e){return {};}}
function keepRecent(flow,v){if(!v||(Array.isArray(v)&&!v[0]))return;const m=recents(),s=JSON.stringify(v);m[flow]=[v].concat((m[flow]||[]).filter(x=>JSON.stringify(x)!==s)).slice(0,5);try{localStorage.setItem('studio_recent',JSON.stringify(m));}catch(e){}drawKept();}
function drawRecent(){const box=$('#recent'),f=S.homeFlow,rs=(recents()[f]||[]);box.hidden=!f||!rs.length||!$('#adoptForm').hidden;if(box.hidden)return;const leaf=p=>String(p).replace(/\/+$/,'').split('/').pop();
 box.innerHTML='<span class="label muted">used before</span>'+rs.map((r,i)=>'<button class="btn ghost" data-recent="'+i+'" data-hint="control.recent" data-detail="'+esc([].concat(r).join(' → '))+'">'+esc([].concat(r).map(leaf).join(' → '))+'</button>').join('');
 box.querySelectorAll('[data-recent]').forEach(b=>b.onclick=()=>{const r=[].concat(rs[+b.dataset.recent]);const ids=f==='loop'?['newFolder']:((FLOW_UI[f].start||{}).paths||[]);ids.forEach((id,i)=>{const o=PICKS[id];if($('#'+id)){clearErr($('#'+id));pickInto(id,o.multiple?r:[r[i]]);if(o.multiple)o.after();}});const go=document.querySelector('#forms .newform:not([hidden]) .btn.primary');if(go)go.focus();});}

// ------------------------------------------------------------------ every scene, newest first, with where it stands
function drawHomeJobs(){const box=$('#resume');if(!box||$('#home').hidden)return;const gs=jobGroups(S.jobs);const sig=JSON.stringify([gs,S.openGroups]);if(sig===S.homeSig)return;S.homeSig=sig;const fk=focusKey(box);
 $('#resumeBox').hidden=!gs.length;if(!gs.length)return;
 const row=(j,g,first)=>{const more=g.rest.length,open=!!S.openGroups[g.key];return '<tr'+(first?'':' class="sub"')+'><td class="pic">'+(first?'<span class="thumb empty" data-pic="'+esc(j.id)+'"></span>':'')+'</td><td><button class="linkish" data-open="'+esc(j.id)+'" data-hint="control.home_open" data-detail="'+esc(j.id)+'">'+esc(j.seq)+'</button></td><td class="muted">'+esc(flowWord(j.flow))+'</td><td class="data muted">'+esc(jobDay(j))+'</td><td><span data-stands="'+esc(j.id)+'">'+jobStands(j)+'</span>'+(j.running.length?' '+chip('running','run'):'')+'</td><td>'+(first&&more?'<button class="btn ghost" data-more="'+esc(g.key)+'" data-hint="control.job_group" aria-expanded="'+open+'">'+(open?'hide ':'')+count(more,'earlier job')+'</button>':'')+'</td></tr>';};
 box.innerHTML='<tr><th></th><th>name</th><th>what</th><th>started</th><th>where it stands</th><th></th></tr>'+gs.map(g=>g.tops.map((j,i)=>row(j,g,!i)).join('')+(S.openGroups[g.key]?g.rest.map(j=>row(j,g,false)).join(''):'')).join('');
 restoreFocus(box,fk);rowPictures(gs);}
async function rowPictures(gs){for(const g of gs.slice(0,24)){const t=(await jobThumbs(g.jobs[0])).any;const el=document.querySelector('[data-pic="'+CSS.escape(g.jobs[0].id)+'"]');if(el&&t){el.classList.remove('empty');el.innerHTML='<img src="'+esc(t)+'" alt="">';}}}
$('#resume').addEventListener('click',e=>{const m=e.target.closest('[data-more]');if(m){S.openGroups[m.dataset.more]=!S.openGroups[m.dataset.more];S.homeSig=null;drawHomeJobs();return;}
 const b=e.target.closest('[data-open]')||(e.target.closest('tr')||document.createElement('i')).querySelector('[data-open]');if(b&&!e.target.closest('.hint'))goJob(b.dataset.open).then(()=>focusQuiet($('#nextSay')));});

// ------------------------------------------------------------------ the keys, every binding of the page in one list
const KEYS=[
 ['Anywhere',[['Tab','the next control; its hint opens'],['Option','while a hint is open: its key and its source, as a press on "?" shows them'],['?','this list']]],
 ['The jobs, the strip, the graph',[['↑ ↓','the job above or below; in the strip and the graph, a branch and back'],['← →','the stage beside'],['Enter','opens it (Space too, on a stage)'],['Esc','answers no when the graph or the plan asks']]],
 ['A clip on screen',[['Space','play or pause'],['← → or , .','one frame; with Shift, ten'],['m','marks the frame as a fault, with your note; on a marked frame, takes the mark off'],['a','in A/B, the other side'],['← → on the wipe','moves the split 1 %; with Shift, 10 %']]],
 ['The loop\'s plan',[['← → Home End','from bar to bar'],['↓','from the bars to the effects'],['Enter','in "% faster", applies it'],['⌘Z  ⇧⌘Z','undo, redo']]],
 ['The director\'s plan',[['← →','moves a beat by 0.01; with Shift its end, with Alt its start'],['Page Up, Page Down','moves it by 0.1'],['⌘Z  ⇧⌘Z','undo, redo']]],
 ['The element tables',[['↑ ↓','from row to row'],['Enter, Space','shows or hides the matte']]]];
$('#keys').innerHTML='<h2>Keys</h2>'+KEYS.map(([t,rows])=>'<h3>'+esc(t)+'</h3><table>'+rows.map(([k,d])=>'<tr><td class="data">'+esc(k)+'</td><td>'+esc(d)+'</td></tr>').join('')+'</table>').join('');
document.addEventListener('keydown',e=>{if(e.key!=='?'||e.metaKey||e.ctrlKey||e.altKey||e.target.matches('input:not([type=checkbox]):not([type=range]):not([type=radio]),textarea,select'))return;e.preventDefault();$('#keys').togglePopover();});
