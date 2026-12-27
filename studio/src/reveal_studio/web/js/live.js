// live.js: a changed setting shows its effect by itself (the editor's switch "live", on by default; 2026-12-27). Once the
// job's folder holds the change (changes.js), the server says what a look at it is (POST …/work/preview, server/
// routes_preview.py): a draft of a pair, the changed leg of a loop alone, two frames of a directed clip, or a sentence that
// says why only your press can show it. The align flow has none: its fine-tune moves the picture in the page.
//
// One look at a time. A change waits PV_WAIT ms; a newer one in that time, or while a look runs, takes its place, and what
// never started is never rendered. What came out stands beside the clip that was on screen, at the same place of the clip.
'use strict';
const PV={next:null,timer:0,busy:false,st:null,cmp:null,home:null};
const PV_WAIT=400;
const PV_SAYS={whole:'preview.whole',length:'preview.length',parts:'preview.parts',several:'preview.several',alone:'preview.alone',step:'preview.step',busy:'preview.busy'};
// the switch is kept with the rest of the screen (strip.js, studio_screen)
S.screen.live=(()=>{try{return JSON.parse(localStorage.getItem('studio_screen')||'{}').live!==false;}catch(e){return true;}})();
function pvCan(v){return !!v&&v.job.flow!=='align';}
function pvOn(){return edOn()&&S.screen.live&&pvCan(S.view);}
function pvSet(on){S.screen.live=on;keepScreen();if(!on){clearTimeout(PV.timer);PV.next=null;if(!PV.busy)PV.st=null;}pvDraw();}
// a clip that is only a look: a preview, or a part (jobs/work.py `looks`)
function pvLook(c){return !!c&&((S.view.work||{}).looks||[]).includes(c.kind+':'+c.name);}
// a run you asked for takes the changes: what was said about the last one is over
function pvDone(){clearTimeout(PV.timer);PV.next=null;if(!PV.busy)PV.st=null;PV.cmp=null;pvDraw();}
function pvId(c){return c.target==='plan'?'plan:'+c.path:c.target+':'+c.stage+'.'+c.key;}

// ------------------------------------------------------------------ asking for a look
// `cs`: the changes just stored; none after a change was taken back. Two changes of one value keep the first `from`, since
// that is what the clip on screen holds.
function pvAsk(cs){if(!pvOn())return;const old=PV.next&&PV.next.jid===S.jid?PV.next.rows:[],rows=cs.length?old.filter(r=>!cs.some(c=>pvId(c)===pvId(r))):[];
 cs.forEach(c=>{const o=old.find(r=>pvId(r)===pvId(c));rows.push(o?Object.assign({},c,{from:o.from}):c);});PV.next={jid:S.jid,rows};if(!PV.busy)PV.st={k:'soon'};pvDraw();clearTimeout(PV.timer);PV.timer=setTimeout(pvGo,PV_WAIT);}
async function pvGo(){const q=PV.next;if(!q||PV.busy)return;PV.next=null;const v=S.view;if(!pvOn()||S.jid!==q.jid){PV.st=null;return;}
 // the server renders what it has stored: a change under way goes first, and a refused one shows nothing
 const W=wk(v);if(W.busy||W.again){PV.next=q;PV.timer=setTimeout(pvGo,150);return;}if(W.held||W.off){PV.st=null;pvDraw();return;}
 // a clip you asked for holds none of the changes that wait, so what comes differs from it by all of them
 PV.busy=true;const words=(q.rows.length&&v.job.flow!=='loop'&&S.cand&&!pvLook(S.cand)?workPending(v).filter(c=>c.target==='plan'||c.stage==='render'):q.rows).map(c=>workWords(c)),was=pvShot();if(S.cand&&!pvLook(S.cand))PV.home={jid:q.jid,cand:S.cand};PV.st={k:'runs'};pvDraw();
 try{PV.st=await pvLookAt(q,v,words,was)||null;}
 catch(e){PV.st=(e.extra||{}).superseded?null:{k:'bad',t:plainReason(e.message)};}
 finally{PV.busy=false;}
 if(S.jid!==q.jid)return;pvDraw();if(PV.next){clearTimeout(PV.timer);PV.timer=setTimeout(pvGo,PV_WAIT);}}
// the clip on screen as the "before" of what comes: its frames' address and how many it has
function pvShot(){const r=S.render,c=S.cand;return r&&c&&vhost()==='render'?{kind:c.kind,name:c.name,url:r.frame_url,n:tlClip(),fps:r.fps||25,label:candLabel(r),at:tlClip()>1?S.frame/(tlClip()-1):0}:null;}
async function pvLookAt(q,v,words,was){const flow=v.job.flow,back=!q.rows.length;
 if(back&&(flow==='loop'||!workWaits(v,'render')&&flow==='director')){await pvHome();return null;}
 // the first and the last frame are the photos themselves, which no setting moves: the look is taken in the middle then
 if(was&&!back&&(was.at<=0||was.at>=1))was.at=.5;
 const r=await api(jobUrl()+'/work/preview',{keys:q.rows.map(pvId),at:was?was.at:.5});if(S.jid!==q.jid)return null;
 if(r.what==='wait')return {k:'wait',key:PV_SAYS[r.why]};
 if(r.what==='frames'){if(!was)return {k:'wait',key:PV_SAYS.whole};const a=await api(jobUrl()+'/director/frames',{frames:r.frames.map(f=>f.frame)});if(S.jid!==q.jid||!pvStill(was))return null;pvFrames(r,a.frames,words,was);return a.same===true?{k:'same',key:'preview.same'}:null;}
 if(r.record){await openJob(q.jid,true);const rec=await pvEnd(q.jid,r.record);if(rec.state!=='done')return rec.state==='cancelled'?null:{k:'bad',t:plainReason(rec.reason)||'The log holds no reason.'};if(S.jid!==q.jid)return null;await openJob(q.jid,true);}
 if(was&&!pvStill(was))return {k:'wait',key:'preview.ready'};
 await pvShow(r,words,was,back);return pvSame()?{k:'same',key:'preview.same'}:null;}
// The clip on screen is a preview that came out byte for byte as the clip before it (the server compares them, `same`), and why
// the last setting could not act, when the server knows it
function pvSame(){const c=S.cand&&S.view.candidates.find(c=>c.kind===S.cand.kind&&c.name===S.cand.name);return !!c&&c.same===true;}
function pvWhy(c){return !c?'':edActs(c.target==='plan'?((e=>e&&e.path)(peEntryAt(PE.plan||{},c.path||''))||''):c.target==='set'?workSetHint(c.key):c.stage+'.'+c.key);}
// whether the clip that was on screen still is: you may have gone to another one meanwhile
function pvStill(was){return !!S.cand&&S.cand.kind===was.kind&&S.cand.name===was.name&&edOn();}
async function pvEnd(jid,rid){for(;;){const rec=await api('/api/jobs/'+encodeURIComponent(jid)+'/stages/'+encodeURIComponent(rid));if(rec.state!=='running'&&rec.state!=='cancelling')return rec;await new Promise(r=>setTimeout(r,250));}}

// ------------------------------------------------------------------ showing it
async function pvOpen(cand,at){stopPlay();S.quiet=true;S.cand={kind:cand.kind,name:cand.name};S.render=null;S.renderKey=null;S.frame=0;if(S.stage!=='render'){S.stage='render';S.edTab='properties';}
 if(!$('#viewerWrap')||$('#panel').dataset.ed!==['ed',S.view.job.id,'render','render'].join(':'))renderPanel();try{await loadRender();}finally{S.quiet=false;}if(!S.render)return false;S.frame=Math.round((at||0)*Math.max(0,tlClip()-1));return true;}
async function pvShow(r,words,was,back){PV.cmp=null;if(!await pvOpen(r.clip,was?was.at:0))return;const part=!!r.steps,same=was&&was.kind===r.clip.kind&&was.name===r.clip.name;
 if(part||was&&!same&&!back)PV.cmp={k:part?'part':'clips',jid:S.jid,clip:r.clip,words,was,left:r.left_out||[]};
 pvState(part||!PV.cmp?null:'ab');renderViewer();if(part){if(!S.playing)togglePlay();return;}if(PV.cmp&&!pvSame())pvPlay(was);}  // it plays on its own: a newer change does not wait for it
// A new clip plays once by itself. After a change of the length the clip before it plays first, in its own time, since two
// frames side by side show no length; then the picture rests where it stood.
async function pvPlay(was){const c=PV.cmp,r=S.render,n=tlClip(),at=S.frame,go=()=>PV.cmp===c&&S.render===r&&pvShown();if(edStill()||!go())return;const long=was.n!==n;if(long){vstate().ab='A';await warm(was.url,was.n);if(!go())return;await playOnce({n:was.n,fps:was.fps,on:i=>{PV.old=i;S.frame=Math.min(n-1,Math.round(i/Math.max(1,was.n-1)*(n-1)));}});PV.old=null;if(!go()||S.held)return;vstate().ab='B';applyCompare();}
 await warm(r.frame_url,n);if(!go())return;await playOnce();if(go()&&!S.held){S.frame=at;showFrame();}}
// two frames of a directed clip: the clip on screen stays, and at those frames its picture has your change
function pvFrames(r,got,words,was){const at={},n=Math.max(1,r.n-1);r.frames.forEach(f=>{const g=got.find(x=>x.frame===f.frame);if(g)at[Math.round(f.frame/n*(was.n-1))]={url:g.url,of:f.of,frame:f.frame};});stopPlay();
 PV.cmp={k:'frames',jid:S.jid,clip:{kind:was.kind,name:was.name},words,was,at};pvState('ab');const first=Object.keys(at).map(Number);if(!first.includes(S.frame))S.frame=first[0]??S.frame;renderViewer();}
// the comparator while a look is on screen: "before" is A and "now" is B
function pvState(cmp){const st=vstate(),seed=edSeed('render');if(cmp)Object.assign(st,{cmp,a:'pvwas',b:'frame',ab:'B'});else Object.assign(st,{cmp:'single',a:'frame',b:seed.b,ab:'A'});}
function pvShown(){const c=PV.cmp;return !!c&&c.jid===S.jid&&edOn()&&!!S.render&&!!S.cand&&vhost()==='render'&&S.cand.kind===c.clip.kind&&S.cand.name===c.clip.name;}
// another clip was chosen: what stood beside the one before it goes
function pvTidy(){if(vhost()!=='render'||pvShown())return;PV.cmp=null;const st=vstate();if([st.a,st.b].includes('pvwas'))pvState(null);}
function pvClose(){PV.cmp=null;pvState(null);renderViewer();}
// back to the clip that was on screen before the looks, else the newest one you asked for
async function pvHome(){const h=PV.home,own=S.view.candidates.filter(c=>!pvLook(c)).sort((a,b)=>a.mtime<b.mtime?1:-1),to=h&&h.jid===S.jid&&own.find(c=>c.kind===h.cand.kind&&c.name===h.cand.name)||own[0];PV.cmp=null;if(pvLook(S.cand)&&to){if(await pvOpen(to,0)){pvState(null);renderViewer();}return;}if($('#cmpStack')&&S.render){pvState(null);renderViewer();}}
function pvWasFrame(){const c=PV.cmp,n=tlClip();return PV.old!=null?PV.old:c.k==='frames'?S.frame:Math.round(S.frame/Math.max(1,n-1)*(c.was.n-1));}
// the comparator's sources with the look among them (viewer.js sources)
function pvSources(out){if(!pvShown()||PV.cmp.k==='part')return out;const c=PV.cmp,f=out.find(s=>s.id==='frame'),i=pvWasFrame(),now=c.k==='frames'?c.at[S.frame]:null;if(!f)return out;
 out.push({id:'pvwas',label:'before: frame f '+i+' of '+c.was.label,url:c.was.url+i,gen:f.gen,side:c.k==='frames'&&!now?'the clip':'before'});f.side=c.k==='frames'&&!now?'the clip':'now';if(now)f.url=now.url;return out;}
function pvFrameNow(){return pvShown()&&PV.cmp.k==='frames'&&!!PV.cmp.at[S.frame];}

// ------------------------------------------------------------------ what it says
const PV_OF={playhead:'the playhead',middle:'the middle of the bar',start:'the start of the bar',end:'the end of the bar'};
function pvWords(ws){return (ws.length>2?'<span class="muted small">'+(ws.length-2)+' earlier and</span> ':'')+ws.slice(-2).map(w=>'<span class="ed-pvwhat"><b>'+esc(w.what)+'</b> <span class="data"><span class="muted">'+esc(w.from)+' →</span> '+esc(w.to)+'</span></span>').join(' ');}
// the line over the picture: the changed setting, the two sides, and the way out
function pvLine(st){const c=PV.cmp;let h='<span class="ed-pv">'+(pvSame()?'<b>'+esc(edSay('preview.same'))+'</b> ':'')+pvWords(c.words);
 if(c.k==='part')return h+'<span class="muted small">'+(c.left.length?'without the '+esc(c.left.join(' and the ')):'this part alone')+'</span><button class="btn" data-pv="home" data-hint="control.preview_home">the whole clip</button></span>';
 if(st.cmp==='ab')h+=seg([['A','before','control.preview_sides'],['B','now','control.preview_sides']],st.ab,'data-pvab','the clip before your change, and now');
 if(c.k==='frames')h+='<span class="seg" role="group" aria-label="the frames rendered">'+Object.entries(c.at).map(([f,x])=>'<button data-pvf="'+f+'" data-hint="control.preview_frame" aria-pressed="'+(+f===S.frame)+'" title="'+esc(PV_OF[x.of]||'')+'">f '+f+'</button>').join('')+'</span>';
 return h+'<button class="btn ghost" data-pv="close" data-hint="control.preview_close">close</button></span>';}
function pvSync(st){document.querySelectorAll('[data-pvab]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.pvab===st.ab)));document.querySelectorAll('[data-pvf]').forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.pvf===S.frame)));}
function pvChip(){const k=(PV.st||{}).k;return k==='soon'?chip('a preview starts','run','chip.preview'):k==='runs'?chip('a preview renders','run','chip.preview'):'';}
// the switch and one sentence, at the top of the properties
function pvBar(v){return pvCan(v)?'<div class="ed-live"><label data-hint="control.ed_live"><input type="checkbox" id="edLive" data-hint="control.ed_live"'+(S.screen.live?' checked':'')+'> live</label><span id="edLiveSay" class="small" role="status">'+pvSay()+'</span></div>':'';}
function pvSay(){const s=PV.st;if(!s)return '';if(s.k==='wait'||s.k==='same')return '<span class="muted">'+esc(((S.reg.hints||{})[s.key]||{}).what||'')+'</span>';return s.k==='bad'?chip('no preview','bad','chip.no_preview')+' '+esc(s.t):pvChip();}
function pvDraw(){const e=$('#edLiveSay');if(e){const h=pvSay();if(e.innerHTML!==h)e.innerHTML=h;}const b=$('#edLive');if(b)b.checked=S.screen.live;if($('#cmpStack')&&S.render)showFrame();}
// the clip on screen is a preview that holds every change that waits: the bar offers the full size (changes.js workRow)
function pvHolds(){const s=(TL.model||{}).source||{},r=s.render;return edOn()&&!!r&&!!S.cand&&r.name===S.cand.name&&r.kind===S.cand.kind&&!s.stale&&!s.base_differs&&!s.part&&pvLook(S.cand);}

$('#inspector').addEventListener('change',e=>{if(e.target.id==='edLive')pvSet(e.target.checked);});
$('#panel').addEventListener('click',e=>{const b=e.target.closest('[data-pv],[data-pvab],[data-pvf]');if(!b||!edOn())return;if(b.dataset.pvab){vstate().ab=b.dataset.pvab;applyCompare();}else if(b.dataset.pvf)tlGo(+b.dataset.pvf);else if(b.dataset.pv==='home')busy(b,pvHome);else pvClose();});
