// sequence.js: the sequence flow on the page (2026-12-27): its form on the start screen (photos and clips through the file
// dialog, in the order it gives them), its row in the next bar, the right panel of the editor for an item, for a joint and
// for the whole clip, the panels of the strip view, and the way from a joint into the job that makes its transition and
// back. The server holds the rules (jobs/sequence.py, runner/joints.py): the page posts a change or starts a chain.
//
// A joint's transition is made in a job of its own, which is a pair or a directed clip like any other. So nothing here
// draws a second editor for it: "edit this transition" opens that job, and its head then says which sequence it is of.
'use strict';
function sqOf(v){return (v&&v.sequence)||null;}
function sqItem(id){return ((sqOf(S.view)||{}).items||[]).find(i=>i.id===id)||null;}
function sqJoint(id){return ((sqOf(S.view)||{}).joints||[]).find(j=>j.id===id)||null;}
function sqSay(key){return (((S.reg||{}).hints||{})[key]||{}).what||'';}
function sqBetween(j){return j.between.map(id=>(sqItem(id)||{}).name||id).join(' and ');}
const SQ_KIND={photo:'photo',clip:'clip'};
// what a transition is, in words: the look of a pair's clip by its setting, or a directed clip
const SQ_LOOK={morph:'a morph',dissolve:'a dissolve','flow-dissolve':'a dissolve along the motion','snap-morph':'a quick morph',iris:'an iris',wipe:'a wipe',luma:'a fade by brightness'};
function sqLook(c){return c.flow==='director'?'a directed clip':SQ_LOOK[c.preset]||'a transition';}
function sqSize(c){return c.size?c.size.join(' × ')+' at '+(+(+c.fps).toFixed(3))+' frames a second':'not known yet';}

// ------------------------------------------------------------------ the form on the start screen
PICKS.sqFiles={kind:'photo_or_clip',multiple:true,prompt:'prompt.sequence',label:'choose the photos and clips…',aria:'the photos and clips',after:sqPicked};
// The dialog gives several files in the order of their names, so each row has its two arrows: the first cut then makes the
// transitions between the right neighbours
function sqPicked(){const ps=$('#sqFiles').picked||[],b=(i,d,t)=>'<button type="button" class="btn ghost" data-sqm="'+i+','+d+'" data-hint="control.sq_order" aria-label="'+(d<0?'earlier':'later')+': '+esc(pickLeaf(ps[i]))+'"'+(i+d<0||i+d>=ps.length?' disabled':'')+'>'+t+'</button>';
 $('#sqList').innerHTML=ps.map((p,i)=>'<li><span class="data">'+(i+1)+'</span><span class="sq-name" title="'+esc(p)+'">'+esc(pickLeaf(p))+'</span>'+(ps.length>1?b(i,-1,'↑')+b(i,1,'↓'):'')+'</li>').join('');
 $('#sqList').querySelectorAll('[data-sqm]').forEach(x=>x.onclick=()=>{const [i,d]=x.dataset.sqm.split(',').map(Number),to=ps.slice();[to[i],to[i+d]]=[to[i+d],to[i]];pickInto('sqFiles',to);sqPicked();const again=document.querySelector('[data-sqm="'+(i+d)+','+d+'"]:not([disabled])')||document.querySelector('[data-sqm="'+(i+d)+','+(-d)+'"]');if(again)focusQuiet(again);});}
function sqFormHTML(){return '<div id="sqForm" class="newform" hidden>'+pickField('sqFiles','the photos and clips, in their order','control.sq_files')
 +'<div class="field"><label class="label" for="sqName">name <span class="muted">(empty takes the first file\'s)</span></label><input id="sqName" data-hint="control.sq_name" autocomplete="off" spellcheck="false"></div><ol id="sqList" class="sq-list small"></ol>'
 +'<div class="acts"><button class="btn primary" id="sqGo" data-hint="control.first_cut">make a first cut</button><button class="btn ghost" id="sqOpenJob" data-hint="control.first_cut_open">only open it</button><button class="btn ghost" id="sqCancel" data-hint="control.sequence_new_job">cancel</button></div><div id="sqErr" class="formerr" role="alert"></div></div>';}
function openSqForm(){let f=$('#sqForm');if(!f){$('#flowForms').insertAdjacentHTML('beforeend',sqFormHTML());f=$('#sqForm');pickInto('sqFiles',[]);$('#sqCancel').onclick=()=>closeForms(true);
  wireStart('#sqGo','#sqOpenJob',quiet=>{const files=$('#sqFiles').picked||[],name=$('#sqName').value.trim();if(files.length<2){formErr($('#sqErr'),files.length?'A sequence needs two files or more.':'The photos and clips are not chosen yet.','#sqFiles');return null;}
   const body={flow:'sequence',files};if(name)body.seq=name;return makeJob($('#sqErr'),body,['sequence',files],{files:'#sqFiles',seq:'#sqName'},quiet);});}
 openForm('sequence',f,'#sqFiles [data-pick]');}

// ------------------------------------------------------------------ the two presses: a draft, the full size
// Both are chains on the server: the transitions that are missing are made first, and what is made already is passed over
async function sqMake(kind){const jid=S.jid;await workSync();let why='';try{await api('/api/jobs/'+encodeURIComponent(jid)+'/chain',{kind});}catch(e){why=plainReason(e.message);}
 if(S.jid!==jid)return;S.choice=null;S.cutJob=why?null:jid;S.ask=null;await openJob(jid,true);loadJobs();if(why)setMsg('Nothing was started: '+why,'bad');}
function sqActs(){return [{id:'runDraft',label:'render a '+DRAFT_LONG+' draft',hint:'control.sq_draft',run:()=>sqMake('first_cut')},{id:'runStage',label:'render full',hint:'control.sq_full',run:()=>sqMake('full')}];}
Object.assign(RUN_SAY,{read:'Reading the files',stills:'Writing the frames at the joints'});
Object.assign(RUN_NOUN,{read:'The reading of the files',stills:'The writing of the frames'});
Object.assign(CHAIN_WORDS,{'sequence:first_cut':['Making the draft','The draft'],'sequence:full':['Joining it at full size','The full size']});
function sqOpenAct(j,label){return {id:'sqOpen',label:label||'open that transition',hint:'control.sq_open',run:()=>sqGoJoint(j.id)};}

// ------------------------------------------------------------------ the next bar's rows (a pure function of the view)
function sqNext(v,p){const s=sqOf(v),[draft,full]=sqActs();if(!s)return null;
 const runs=v.stages.some(x=>x.kind==='script'&&(x.state==='running'||x.state==='cancelling')),now=runs?runningRow(v):failedRow(v,p);if(now)return now;
 const making=s.joints.find(j=>j.state==='making');if(making)return {key:'joint:making:'+making.id,stage:'render',say:'The transition between '+sqBetween(making)+' is being made.',why:'It is made in its own job. This page follows it.',act:null,also:[sqOpenAct(making,'open that job')]};
 const bad=s.items.find(i=>i.error);if(bad)return {key:'bad:'+bad.id,stage:'render',bad:true,say:bad.name+' cannot be used.',why:bad.error.replace(/\.?$/,'.'),act:{id:'sqTakeOut',label:'take it out',hint:'control.sq_remove',run:()=>tlOp('remove',bad.id)},also:[]};
 const shape='The joined clip is '+sqSize(s.canvas)+': '+s.canvas.why+'.';
 if(!v.candidates.length)return {key:'first',stage:'render',say:'Make a first cut of '+count(s.items.length,'item')+' and '+count(s.joints.length,'transition')+'.',why:s.canvas.size?shape:'It reads the files, makes each transition and joins everything as a small clip.',act:cutAct('make a first cut'),also:[]};
 const late=s.behind.map(sqJoint).filter(Boolean);
 if(late.length)return {key:'behind:'+s.behind.join(),stage:'render',say:(late.length>1?count(late.length,'transition')+' changed':'The transition between '+sqBetween(late[0])+' changed')+' since this clip.',why:'The next draft takes '+(late.length>1?'them':'it')+'.',act:draft,also:[full]};
 const short=s.joints.find(j=>j.state==='short');if(short)return {key:'short:'+short.key+short.asked,stage:'render',bad:true,say:'A transition does not take '+short.asked+' s yet.',why:'It stands between '+sqBetween(short)+'. '+short.why,act:draft,also:[full,sqOpenAct(short)]};
 // a joint without a transition is named with its reason until he answers it: the clip holds a plain cut nobody asked for
 const none=s.joints.find(j=>j.state==='none'&&!p.goneOn.includes('none:'+j.key));
 if(none)return {key:'none:'+none.key,stage:'render',asks:true,most:4,say:'A plain cut stands between '+sqBetween(none)+'.',why:none.why,act:none.job?sqOpenAct(none):null,also:[full,{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn('none:'+none.key)}]};
 const made=barClip(v,p);
 // a full join that holds a transition at draft size is no full render of this draft yet
 const small=s.joints.find(j=>j.state==='draft');
 if(p.other||made.kind==='draft')return withWhy(clipRow(v,Object.assign({},p,{notWhole:!!small}),draft,full),p.other?'':'Change what you want on the timeline. '+shape);
 // the full join takes a transition's draft when its full size could not be made (runner/joints.py)
 if(small)return {key:'small:'+made.name,stage:'render',bad:true,say:'The full clip holds a transition at draft size.',why:'It stands between '+sqBetween(small)+'. Its full size was not made: open it for the reason, or render the full size again.',act:full,also:[sqOpenAct(small)]};
 return withWhy(clipRow(v,p,draft,full),shape);}
function withWhy(row,more){return row&&more?Object.assign(row,{why:row.why+' '+more}):row;}
function sqStands(v){const s=sqOf(v);if(!s||!v.candidates.length)return null;const cut=s.joints.filter(j=>j.state==='none').length;
 return cut?{t:count(cut,'joint')+' without a transition',c:'info',k:'joint.none'}:v.candidates.some(c=>c.kind==='full')?null:{t:'a draft of '+count(s.items.length,'item'),c:'',k:'chip.draft'};}

// ------------------------------------------------------------------ the editor's right panel
function sqPic(it,big){return it.picture?'<img class="'+(big?'ed-thumb':'sq-pic')+'" src="'+esc(it.picture)+'" alt="">':'';}
function sqNotes(keys){return keys.map(k=>'<p class="muted small sq-note">'+esc(sqSay(k))+'</p>').join('');}
// one number with its slider; `h` is the timeline's own handle, so a drag of the bar and this field post the same change
function sqField(id,label,hint,h,unit,tail){return '<div class="sq-row"><label class="label" for="'+id+'">'+label+hintBtn(hint)+'</label><span class="slide"><input type="range" class="ed-slide" data-sqs="'+id+'" min="'+h.min+'" max="'+h.max+'" step="'+(h.step||1)+'" value="'+h.value+'" tabindex="-1" data-hint="'+hint+'" aria-label="'+esc(label)+'"><input id="'+id+'" data-sqh="'+id+'" data-hint="'+hint+'" inputmode="decimal" value="'+esc(h.value)+'" autocomplete="off"></span><span class="unit muted small">'+unit+'</span>'+(tail||'')+'</div>';}
// a setting he changed shows what it was and the way back, as the other flows' settings do
function sqWas(path,words){const c=workPending().find(c=>c.target==='plan'&&c.path===path);return c?'<div class="ed-was"><span class="data">was '+esc(words(c.from))+'</span> <button class="btn ghost" data-sq="back" data-id="'+esc(c.id)+'" data-hint="control.knob_reset">reset</button></div>':'';}
function sqMoves(it){const ms=(it.edit||{}).moves||[],b=(d,t)=>'<button class="btn" data-op="move" data-args=\'{"dir":"'+d+'"}\' data-hint="control.sq_move"'+(ms.includes(d)?'':' disabled')+'>'+t+'</button>';
 return '<div class="ed-acts">'+b('left','← earlier')+b('right','later →')+((it.edit||{}).remove?'<button class="btn" data-op="remove" data-hint="control.sq_remove">take it out</button>':'')+'</div>';}
function sqProps(v,it){const s=sqOf(v);if(!s)return '<p class="muted small">This job holds no sequence.</p>';if(!it)return sqWhole(v,s);if(it.track==='marks')return edMark(v,it);
 const sel=it.select||{},off=edOther(),j=sel.item&&sqJoint(sel.item),x=sel.item&&sqItem(sel.item);if(j)return sqJointProps(j,it,off);if(!x)return edHead(it.label,it.sub)+off;
 const i=sqPlace(x.id),e=it.edit||{};let h=edHead(x.name,it.sub,'region.sq_item')+sqPic(x,true);
 if(x.error)return h+'<p class="ed-off">'+chip('cannot be used','bad','chip.sq_unreadable')+' <span class="small">'+esc(x.error)+'</span></p>'+sqMoves(it);if(off)return h+off;
 if(x.kind==='photo'&&e.length)h+=sqField('sqHold','it stands for','control.sq_hold',e.length,'seconds, '+(it.b-it.a)+' frames',sqWas('/items/'+i+'/hold_s',a=>(a==null?2:a)+' s'));
 if(x.kind==='clip'&&e.start)h+=sqField('sqIn','it starts at frame','control.sq_in',e.start,sqAt(e.start.value,x),sqWas('/items/'+i+'/in',a=>a==null?'0':a))+sqField('sqOut','it ends before frame','control.sq_out',e.end,sqAt(e.end.value,x),sqWas('/items/'+i+'/out',a=>a==null?'its end':a))
  +(e.start.value>0||e.end.value<x.frames?'<div class="ed-acts"><button class="btn ghost" data-sq="whole" data-i="'+i+'" data-hint="control.sq_whole">show the whole clip</button></div>':'');
 return h+sqMoves(it)+sqNotes(x.notes||[]);}
function sqAt(f,x){return (f/x.fps).toFixed(2)+' s of '+(x.frames/x.fps).toFixed(2)+' s';}
// where the joint stands is the timeline's to say: the job's own view is read again a moment later
function sqJointProps(j,it,off){const c=j.clip,e=it.edit||{},cut=it.asked===0,moved=['new','moved'].includes(it.state);let h=edHead('between '+sqBetween(j),'','region.sq_joint');
 h+='<p class="small">'+(c&&!cut&&!moved?'<b>'+esc(sqLook(c).replace(/^./,m=>m.toUpperCase()))+'</b>, '+(+c.seconds)+' s'+(c.kept?', the clip you kept':'')+'. ':'')+(it.state==='draft'||it.state==='ready'?'':esc(it.why))+'</p>';if(off)return h+off;
 h+='<div class="ed-acts">'+(j.job&&!moved?'<button class="btn" data-sq="open" data-id="'+esc(j.id)+'" data-hint="control.sq_open">edit this transition</button>':'')+(cut?'<button class="btn" data-sq="uncut" data-id="'+esc(j.id)+'" data-hint="control.sq_uncut">put a transition here</button>':it.state==='none'?'':'<button class="btn ghost" data-sq="cut" data-id="'+esc(j.id)+'" data-hint="control.sq_cut">a plain cut here</button>')+(it.state==='short'?'<button class="btn ghost" data-sq="uncut" data-id="'+esc(j.id)+'" data-hint="control.sq_keep_length">keep the old length</button>':'')+'</div>';
 if(e.length)h+=sqField('sqSec','it takes','control.sq_seconds',e.length,'seconds',sqWas('/joints/'+j.id,a=>a==null?'its own length':a===0?'a plain cut':a+' s'));
 return h+(cut||it.state==='none'?'':sqNotes(['note.motion']));}
function sqWhole(v,s){const c=s.canvas,at=(wk(v).view||{base:{}}).base.plan,pick='<select id="sqLike" data-hint="control.sq_like"><option value="">'+(s.items.some(i=>i.kind==='clip')?'the first clip':'the first photo')+'</option>'+s.items.map((i,k)=>'<option value="'+esc(i.id)+'"'+(c.like===i.id?' selected':'')+'>'+(k+1)+' · '+esc(i.name)+'</option>').join('')+'</select>';
 return edHead('the whole sequence')+edRecipe(v)+edOther()+'<p class="muted small">Press a bar on the timeline for what you can change about it.</p>'
  +'<div class="sq-row"><label class="label" for="sqLike">its shape and rate are of'+hintBtn('control.sq_like')+'</label>'+pick+'<span class="muted small">'+esc(sqSize(c))+': '+esc(c.why)+'.</span>'+sqWas('/canvas/like',a=>a?(sqItem(a)||{}).name||a:'the rule')+'</div>'
  +(v.plans.length>1?'<div class="sq-row"><label class="label" for="sqVersion">its version'+hintBtn('control.sq_version')+'</label><select id="sqVersion" data-hint="control.sq_version">'+v.plans.slice().reverse().map(p=>'<option value="'+esc(p.ref)+'"'+(p.ref===at?' selected':'')+'>'+esc(p.name)+'</option>').join('')+'</select></div>':'')
  +settingsHTML(v,stageOf('render'))+sqNotes(['note.motion'].concat([...new Set(s.items.flatMap(i=>i.notes||[]))].filter(k=>k==='note.sound')));}
// A press that leaves a changed field: the browser tells the field before it tells the button. The change drew the panel and
// the bar again under a press that lasted (from 40 ms), so the button was gone when it ended; a shorter press came while the
// change was on its way, and one request goes at a time (changes.js workPost), so it was dropped. So a change waits until
// the pointer is up, and a press waits until the change is kept. A refused change stops the press: its reason stands.
const SQP={down:false,held:null,out:null};
function sqPost(fn){if(SQP.down){const was=SQP.held;SQP.held=was?async()=>await was()!==false&&fn():fn;return null;}const jid=S.jid,run=(SQP.out||Promise.resolve(true)).then(async()=>{while(S.jid===jid&&wkOf(jid).busy)await new Promise(r=>setTimeout(r,20));return S.jid===jid?fn():false;}).catch(e=>{setMsg(plainReason(e.message),'bad');return false;});
 SQP.out=run;run.finally(()=>{if(SQP.out===run)SQP.out=null;});return run;}
function sqUp(){SQP.down=false;if(SQP.held)setTimeout(()=>{const f=SQP.held;SQP.held=null;if(f)sqPost(f);},0);}
document.addEventListener('pointerdown',e=>{SQP.down=!e.target.closest('select');},true);  // a menu keeps the pointer's end to itself
['pointerup','pointercancel','keydown'].forEach(t=>document.addEventListener(t,sqUp,true));
document.addEventListener('click',e=>{const b=(SQP.held||SQP.out)&&e.target.closest('button');if(!b)return;const f=SQP.held,at=sqSelf(b);SQP.held=null;e.preventDefault();e.stopImmediatePropagation();
 (f?sqPost(f):SQP.out).then(ok=>{const n=ok!==false&&document.querySelector(at);if(n&&!n.disabled)n.click();});},true);
// the same button after a redraw: its id, else what it is for
function sqSelf(b){return b.id?'#'+CSS.escape(b.id):'button'+[...b.attributes].filter(x=>x.name.startsWith('data-')&&!FOCUS_SKIP.includes(x.name)).map(x=>'['+x.name+'="'+CSS.escape(x.value)+'"]').join('');}
function sqWire(v,it,ins){const e=(it&&it.edit)||{},H={sqHold:e.length,sqIn:e.start,sqOut:e.end,sqSec:e.length};
 ins.querySelectorAll('[data-sqh]').forEach(n=>{const h=H[n.id],sl=ins.querySelector('[data-sqs="'+n.id+'"]');if(!h)return;const send=()=>{const x=Number(n.value.trim().replace(',','.'));if(n.value.trim()===''||!Number.isFinite(x)){n.value=h.value;return;}if(!wkSame(x,h.value))sqPost(()=>tlSend([tlChange(h,x)]));};n.onchange=send;sl.oninput=()=>{n.value=sl.value;};sl.onchange=()=>{n.value=sl.value;send();};});
 const like=$('#sqLike');if(like)like.onchange=()=>sqPost(()=>workPost([{target:'plan',path:'/canvas/like',from:((wk(v).plan||(wk(v).view.effective||{}).plan||{}).canvas||{}).like||null,to:like.value||null}],{loud:true}).then(async ok=>{await openJob(S.jid,true);return ok;}));
 const ver=$('#sqVersion');if(ver)ver.onchange=()=>sqPost(()=>workPost([{target:'knob',stage:'render',key:'plan',from:wk(v).view.base.plan||'',to:ver.value}],{loud:true}));
 if(!it)wireSettings(v,stageOf('render'),ins);}

// The setting of the join: its quality. A name and a size belong to a press, and the version has a list of its own.
function sqSettings(s){const v=S.view;return s.name==='render'?s.knobs.filter(k=>k.key==='crf').map(k=>knobRow(v,s,k,knobState(v,s),knobChanged(v,s,k))).join(''):null;}

// ------------------------------------------------------------------ adding, opening a joint, coming back
function sqAdds(){return '<button class="btn" data-sq="add" data-hint="control.sq_add">+ photo or clip…</button>';}
async function sqAdd(b){const v=S.view,jid=v.job.id,after=TL.sel,files=await pickPath('photo_or_clip',{btn:b,multiple:true,prompt:'prompt.sequence'});if(!files.length||S.jid!==jid)return;await workSync(v);
 const got=await api(jobUrl()+'/sequence/add',{files,after});workStored(jid,got.work,got.changes);TL.sel=got.item;await openJob(jid,true);await tlLoad(true);edTab('properties');}
// the joint's own job, or the directed one beside it that holds the clip
function sqGoJoint(id){const j=sqJoint(id);if(!j)return null;return goJob((j.clip||{}).job||j.job).then(()=>focusQuiet($('#sqBack')));}
function sqGoBack(){const of=(S.view||{job:{}}).job.joint_of;if(!of)return null;return goJob(of.job).then(async()=>{if(!edOn())return;await tlLoad(true);if(tlItem(of.joint))tlPick(of.joint,true);});}
const SQ_DO={add:sqAdd,open:b=>sqGoJoint(b.dataset.id),cut:b=>sqAsk(b.dataset.id,0),uncut:b=>sqAsk(b.dataset.id,null),back:b=>workDrop(workPending().filter(c=>c.id===b.dataset.id)),
 whole:b=>{const i=b.dataset.i,raw=((wk().view.effective||{}).plan||{}).items[+i]||{};return sqPost(()=>tlSend(['in','out'].filter(k=>raw[k]!=null).map(k=>({target:'plan',path:'/items/'+i+'/'+k,from:raw[k],to:null}))));}};
function sqAsk(id,to){return sqPost(()=>tlSend([{target:'plan',path:'/joints/'+id,from:tlItem(id).asked??null,to}]));}
['#edTime','#inspector'].forEach(q=>$(q).addEventListener('click',e=>{const b=e.target.closest('[data-sq]');if(!b||b.disabled)return;const act=SQ_DO[b.dataset.sq];// the file dialog holds the button by itself (pick.js)
 (b.dataset.sq==='add'?act(b):busy(b,async()=>act(b))).catch(x=>setMsg(plainReason(x.message),'bad'));}));
$('#sqBack').onclick=()=>sqGoBack();
// The job's head, each time a job is drawn (strip.js openJob): the way back from a joint's job, and no marks on a sequence,
// since they belong to the two frames of one transition. A transition that changed in its own job moves no run of this one,
// so the timeline is asked again here.
function sqHead(v){const of=v.job.joint_of,b=$('#sqBack');b.hidden=!of;$('#mkOpen').hidden=v.job.flow==='sequence';// what the last job's change had to wait for is not this job's to say
 if(S.sqJob!==v.job.id){S.sqJob=v.job.id;if(!PV.busy)PV.st=null;}
 const sig=v.job.id+JSON.stringify(((sqOf(v)||{}).joints||[]).map(j=>[j.state,j.key,(j.clip||{}).md5]))+JSON.stringify(((sqOf(v)||{}).items||[]).map(i=>[i.n,i.picture]));if(S.sqSig!==sig){S.sqSig=sig;if(TL.jid===v.job.id)TL.key=null;if(v.job.flow==='sequence')S.sig=null;}}

// The plan with the waiting changes, which an undo reads the present values from. The job's own view says what stands beside
// a joint, and an idle page asks for it every 5 s: until then a bar that a move had put there showed no settings. So a change
// asks for it at once.
WORK_FLOW.sequence={take:(v,got)=>{const W=wk(v),was=W.plan;W.plan=(got.effective||{}).plan||null;if(was&&!wkSame(was,W.plan))setTimeout(()=>{if(S.jid===v.job.id)openJob(v.job.id,true).catch(()=>{});},0);}};
// where an item stands in the list now: a path of a change counts the plan's items, not the view's of a moment ago
function sqPlace(id){return ((wk().plan||{}).items||[]).findIndex(i=>i.id===id);}

// ------------------------------------------------------------------ a change in words
function sqWords(c){if(S.view.job.flow!=='sequence')return null;if(c.target==='knob'&&c.key==='plan')return {what:'the version of the sequence',from:String(c.from||'').split(':').pop(),to:String(c.to||'').split(':').pop()};if(c.target!=='plan')return null;const it=/^\/items\/(\d+)\/(\w+)$/.exec(c.path),jt=/^\/joints\/(.+)$/.exec(c.path);
 if(it){const x=(((wk().view||{}).effective||{}).plan||{}).items[+it[1]]||{},name=pickLeaf(x.path||'');
  return it[2]==='hold_s'?{what:name+', how long it stands',from:(c.from??2)+' s',to:(c.to??2)+' s'}:{what:name+(it[2]==='in'?', its start':', its end'),from:c.from==null?(it[2]==='in'?'0':'the clip\'s'):'frame '+c.from,to:c.to==null?(it[2]==='in'?'0':'the clip\'s'):'frame '+c.to};}
 if(jt){const j=sqJoint(jt[1]),say=x=>x==null?'its own length':x===0?'a plain cut':x+' s';return {what:'between '+(j?sqBetween(j):jt[1]),from:say(c.from),to:say(c.to)};}
 if(c.path==='/items'){const a=c.from||[],b=c.to||[],names=xs=>xs.map(i=>pickLeaf(i.path));return a.length!==b.length?{what:'the items of the sequence',from:count(a.length,'item'),to:count(b.length,'item')}:{what:'the order of the items',from:names(a).join(', ').slice(0,40),to:names(b).join(', ').slice(0,40)};}
 if(c.path==='/canvas/like')return {what:'whose shape the clip takes',from:(sqItem(c.from)||{name:'the rule'}).name,to:(sqItem(c.to)||{name:'the rule'}).name};return null;}

// ------------------------------------------------------------------ the pictures, the strip view's panels, the numbers
function sqFigures(v){const s=sqOf(v);return '<div class="photos sq-figs">'+((s||{}).items||[]).slice(0,10).map((i,k)=>{const n=v.job.inputs.findIndex(x=>x.path===i.path&&x.sha256===i.sha256),u=i.picture||photoUrl(v,n);return '<figure>'+(u?'<img src="'+esc(u)+'" alt="'+esc(i.name)+'">':'<div class="nopic muted">A clip shows once the files are read.</div>')+'<figcaption><b>'+(k+1)+' · '+SQ_KIND[i.kind]+'</b> <span class="muted">'+esc(i.name)+'</span></figcaption></figure>';}).join('')+'</div>';}
function sqSources(){const out=[];if(S.render&&vhost()==='render'){const r=S.render,n=r.frames_available||r.frames||1;out.push({id:'frame',label:'frame f '+S.frame+' of '+candLabel(r),url:r.frame_url+S.frame,gen:false},{id:'k0',label:'the first frame',url:r.frame_url+0},{id:'k1',label:'the last frame',url:r.frame_url+(n-1)});}if(S.shown)out.push({id:'shown',label:'shown: '+S.shown.label,url:S.shown.url});return out;}
function sqItemsTable(s){return '<table><tr><th>#</th><th>item</th><th>what</th><th class="num">size</th><th class="num">frames</th><th class="num">a second</th><th>shown</th></tr>'+s.items.map((i,k)=>'<tr><td class="num">'+(k+1)+'</td><td>'+esc(i.name)+'</td><td>'+SQ_KIND[i.kind]+'</td><td class="num">'+(i.size?i.size.join('×'):'—')+'</td><td class="num">'+(i.frames??'—')+'</td><td class="num">'+(i.fps??'—')+'</td><td>'+(i.error?chip('cannot be used','bad','chip.sq_unreadable')+' '+esc(i.error):i.kind==='photo'?i.hold_s+' s':i.out==null?'—':'frames '+i.in+' to '+(i.out-1))+'</td></tr>').join('')+'</table>'+sqNotes([...new Set(s.items.flatMap(i=>i.notes||[]))]);}
function sqImport(){const v=S.view,s=sqOf(v);return sqFigures(v)+'<p class="muted">They are read where they are and never changed.</p>'+(s?sqItemsTable(s):'');}
function sqRead(){const s=sqOf(S.view);return s?sqItemsTable(s):'';}
function sqStills(){const v=S.view,s=sqOf(v);if(!s)return '';const f=(j,k)=>{const x=sqItem(j.between[k==='a'?0:1])||{};return '<figure>'+(j.stills?'<img src="/api/jobs/'+encodeURIComponent(v.job.id)+'/file/'+esc(j.stills[k])+'" alt="">':'<div class="nopic muted">not written yet</div>')+'<figcaption>'+(x.kind==='photo'?'':k==='a'?'the last frame shown of ':'the first frame shown of ')+esc(x.name)+'</figcaption></figure>';};
 return s.joints.map(j=>'<div class="sq-pair">'+f(j,'a')+f(j,'b')+'</div>').join('')||'<p class="muted">One item has no joint.</p>';}
function sqJointsPanel(){const s=sqOf(S.view);if(!s)return '';return '<table><tr><th>between</th><th>the transition</th><th class="num">frames</th><th>where it stands</th><th></th></tr>'+s.joints.map(j=>'<tr><td>'+esc(sqBetween(j))+'</td><td>'+(j.clip?esc(sqLook(j.clip)+', '+j.clip.seconds+' s, '+j.clip.name):'—')+'</td><td class="num">'+(j.est?'≈':'')+j.n+'</td><td>'+esc(j.why)+'</td><td>'+(j.job?'<button class="btn ghost" data-sqgo="'+esc(j.id)+'" data-hint="control.sq_open">edit this transition</button>':'')+'</td></tr>').join('')+'</table>'+sqNotes(['note.motion']);}
function sqRender(){const v=S.view,s=stageOf('render');if(!v.candidates.length)return (s.state==='running'?'<p class="muted">'+RENDERS_HERE+'</p>':'')+sqFigures(v);return '<div id="viewerWrap"><div class="viewer"><div class="framewrap"><div class="frame" id="frameBox"></div></div><div class="vside" id="vside">'+stageHead(s,true)+candList()+'</div></div></div>';}
$('#panel').addEventListener('click',e=>{const b=e.target.closest('[data-sqgo]');if(b)busy(b,async()=>sqGoJoint(b.dataset.sqgo)).catch(x=>setMsg(plainReason(x.message),'bad'));});
function sqCand(c){const sel=!!(S.cand&&S.cand.kind===c.kind&&S.cand.name===c.name),cuts=(c.cuts||[]).length;return '<button class="cand" data-kind="'+c.kind+'" data-name="'+esc(c.name)+'" data-hint="control.candidate" aria-selected="'+sel+'"><span class="nm"><span class="label">'+esc(c.name)+'</span>'+(c.kind==='draft'?chip('draft '+c.draft,'info'):'')+'</span><span class="dt">'+c.frames+' f · '+c.seconds+' s · '+(c.canvas||[]).join('×')+(cuts?' · '+count(cuts,'plain cut'):'')+' · '+esc((c.md5_mp4||'').slice(0,8))+'</span></button>';}
function sqMeasures(r){const J=r.join||{},names=new Map(((sqOf(S.view)||{}).items||[]).map(i=>[i.id,i.name]));return '<section><h3>Parts '+hintBtn('region.sq_parts')+'</h3><table style="width:100%">'+(J.parts||[]).map(p=>'<tr><td>'+esc(p.kind==='joint'?'transition':names.get(p.id)||p.id)+'</td><td class="num">'+p.first+' – '+p.last+'</td><td class="num">'+p.frames+' f</td></tr>').join('')+'</table><p class="muted label">'+J.counted+' frames counted, '+J.frames+' in the parts'+((J.cuts||[]).length?'; '+count(J.cuts.length,'plain cut'):'')+'. No sound.</p></section>';}
function sqWirePanel(){const p=$('#panel');wireCands(p);if(S.stage==='render'&&!S.vw.render)S.vw.render={cmp:'single',a:'frame',b:'k1',wipe:50,onion:50,ab:'A'};if(S.stage==='render')showNewest(S.view.candidates.filter(c=>c.kind==='full'));}
function sqPlots(){const r=S.render,p=$('#plots');if(!p||!r)return;const st=r.steps||[],W=plotW(),H=96,y1=H-18,top=Math.max(.05,...st),y=x=>(y1-x/top*(y1-12)).toFixed(1);p.innerHTML='<svg viewBox="0 0 '+W+' '+H+'" width="'+W+'" height="'+H+'" style="width:100%;height:auto" aria-label="the change from frame to frame of the joined clip">'+svgText(40,10,'step, in grey from 0 to 1')+'<polyline points="'+st.map((x,i)=>xOf(i+.5).toFixed(1)+','+y(x)).join(' ')+'" fill="none" stroke="'+TEXT+'" stroke-width="1.5"/><line class="cursor" x1="'+xOf(S.frame)+'" y1="12" x2="'+xOf(S.frame)+'" y2="'+y1+'" stroke="'+AMBER+'" stroke-width="1.5"/></svg>';}

Object.assign(flowEntry('sequence'),{panels:{import:sqImport,read:sqRead,stills:sqStills,joints:sqJointsPanel,render:sqRender},wire:sqWirePanel,newJob:openSqForm,inputsWord:'files',
 start:{order:4,title:'Join photos and clips',takes:'two or more, with a transition between neighbours',word:'sequence',paths:['sqFiles']},
 groups:[['Prepare',['import','read','stills']],['Make',['joints','render']]],next:sqNext,stands:sqStands,acts:s=>s.name==='render'?sqActs():[sqActs()[0]],
 hosts:['render'],axis:['render'],sources:sqSources,plots:sqPlots,candRow:sqCand,measures:sqMeasures,figures:sqFigures,settings:sqSettings,
 props:sqProps,wireProps:sqWire,adds:sqAdds,words:sqWords});
