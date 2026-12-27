// timeline.js: the editor's timeline, drawn from the model the server builds (views/timeline.py, GET …/timeline): the clips,
// the effects, the marks and the step series on one axis of frames, with a playhead that is the viewer's frame.
//
// Frame i takes the place [i, i + 1) on the axis, so an item from `a` to `b` is as wide as its frames are many, and a step
// between two frames stands on the line between them. A drag changes nothing until the button comes up; then one change goes
// to the job's folder (changes.js) and the model is read again. An edit of the structure asks the server for the new plan
// (POST …/timeline/op), so no rule about steps lives here.
//
// Every place is a share of the axis, so a zoom only widens the strip that scrolls. The labels stand outside it.
'use strict';
const TL={jid:null,key:null,model:null,off:'',zoom:1,sel:null,drag:null,nudge:null,lit:null,busy:false,cp:null,bend:null,range:null};
const TL_ROOM=1.05;   // the axis ends a little before the lane does, so the last item's end can be dragged outwards
const TL_GRAB=7;      // px at an item's end that take a retime; the rest of it takes a move
function tlUrl(v){const c=S.cand;return '/api/jobs/'+encodeURIComponent(v.job.id)+'/timeline'+(c?'?kind='+c.kind+'&name='+encodeURIComponent(c.name):'');}
function tlTrack(id){return TL.model?TL.model.tracks.find(t=>t.id===id)||null:null;}
function tlItems(){return TL.model?TL.model.tracks.flatMap(t=>(t.items||[]).map(i=>Object.assign({track:t.id},i))):[];}
function tlItem(id){return tlItems().find(i=>i.id===id)||null;}
function tlSel(){return tlItem(TL.sel);}
// the model is read again when the shown clip, the pending changes or the job's records moved, never while a bar is dragged
async function tlLoad(force){const v=S.view;if(!v||TL.drag||TL.nudge)return;tkDraw();const W=wk(v),key=JSON.stringify([v.job.id,S.cand,S.cand&&renderKey(S.cand),(W.view||{}).pending,(W.view||{}).base,v.stages.map(s=>s.latest+s.state),v.plans.length]);
 if(TL.jid!==v.job.id)Object.assign(TL,{jid:v.job.id,model:null,sel:null,zoom:1,off:'',key:null,range:null});if(!force&&TL.key===key){if(TL.drawn!==tlSig())tlDraw();return;}TL.key=key;
 let got=null,off='';try{got=await api(tlUrl(v));}catch(e){off=e.message==='no such route'?'The studio that serves this page is older than the page: start it again to see the timeline.':plainReason(e.message);}
 if(TL.key!==key||!S.view||S.view.job.id!==v.job.id||TL.drag)return;TL.model=got||(off?null:TL.model);TL.off=off;if(got&&got.tables)S.tables=got.tables;if(TL.sel&&!tlSel())TL.sel=null;
 // an undo may take the chosen point away, or put others in its place: the number then names another point
 const it=tlSel(),pts=it&&it.curve?JSON.stringify(it.curve.points):'';if(TL.cpts!==pts&&!TL.bend)TL.cp=null;TL.cpts=pts;
 tlDraw();if(tlClip()&&$('#cmpStack'))showFrame();if(!insBusy())renderInspector();renderNext();}

// ------------------------------------------------------------------ the axis
function tlN(){return Math.max(1,(TL.model||{}).frames||0,tlClip());}
function tlAxis(){return tlN()*TL_ROOM;}
function tlPc(f){return (100*f/tlAxis()).toFixed(4)+'%';}
function tlClip(){return S.render&&S.cand?(S.render.frames_available||S.render.frames||0):0;}
function tlFps(){return (TL.model||{}).fps||(S.render||{}).fps||25;}
function tlTime(f){return (f/tlFps()).toFixed(2)+' s';}
function tlStale(){return !!((TL.model||{}).source||{}).stale;}
// Where the shown frame stands. The clip's own frames are the axis, unless changes wait: the plan then has other lengths, and
// the frame keeps its place inside its step.
// A clip of one part alone stands where that part does: its frame k is the timeline's frame k + `offset`.
function tlOff(){const p=((TL.model||{}).source||{}).part;return p?p.offset||0:0;}
function tlIsPart(){return !!((TL.model||{}).source||{}).part;}
function tlHeadAt(at){const f=at??S.frame;if(!tlStale()||tlIsPart())return f+tlOff()+.5;const tags=S.render.frames_tags||[],st=(tags[f]||{}).step,items=(tlTrack('clips')||{items:[]}).items,it=st!=null&&items[st];
 if(it&&tags.length&&(tlStepsOf(tags)===items.length)){const a=tags.findIndex(t=>t.step===st),n=tags.filter(t=>t.step===st).length;return it.a+(f-a+.5)/n*(it.b-it.a);}return (f+.5)/Math.max(1,tlClip())*((TL.model||{}).frames||1);}
// A mark stands on a frame of the clip. While a length change waits its place on the axis is another number, so what a press
// does to it is told by the mark's own frame, never by its place.
function tlFrameOf(i){return i.frame!=null?i.frame:i.kind==='mark'?+i.id.slice(1):i.kind==='painted'?i.a-tlOff():tlFrameAt(i.a+.5);}
function tlStepsOf(tags){return Math.max(...tags.map(t=>t.step??-1))+1;}
// a place on the axis back to a frame of the clip
function tlFrameAt(x){const n=tlClip();if(!n)return 0;if(!tlStale()||tlIsPart())return Math.max(0,Math.min(n-1,Math.floor(x)-tlOff()));const tags=S.render.frames_tags||[],items=(tlTrack('clips')||{items:[]}).items,i=items.findIndex(t=>x>=t.a&&x<t.b);
 if(i>=0&&tags.length&&tlStepsOf(tags)===items.length){const a=tags.findIndex(t=>t.step===i),k=tags.filter(t=>t.step===i).length;if(k)return a+Math.min(k-1,Math.floor((x-items[i].a)/(items[i].b-items[i].a)*k));}
 return Math.max(0,Math.min(n-1,Math.floor(x/((TL.model||{}).frames||1)*n)));}

// ------------------------------------------------------------------ drawing
function tlStepWords(plan,i){const st=(plan.timeline||[])[i];if(!st)return 'step '+i;if(!('to' in st))return 'still '+st.key;let from='?';for(let k=i-1;k>=0;k--){const p=plan.timeline[k];from='to' in p?p.to:p.key;break;}return 'still '+from+' → '+st.to;}
// the frames a model drew: from the clip's own tags, or by the method when the plan has moved on
function tlGen(it){if(it.track!=='clips'||it.kind==='camera')return false;const pt=(it.select||{}).pointer;if(pt&&PE.plan&&PE.jid===TL.jid&&!tlBaseDiffers()){const st=getAt(PE.plan,pt);return !!(st&&'to' in st&&GEN_METHODS.includes(st.method||'rife'));}
 const tags=((S.render||{}).frames_tags||[]).slice(it.a,it.b);return tags.length>0&&tags.filter(t=>t.generated).length>tags.length/2;}
function tlBaseDiffers(){return !!((TL.model||{}).source||{}).base_differs;}
// the clip arrives after the model, or before it: the region is drawn again when either did
function tlSig(){return JSON.stringify([TL.key,!!TL.model,TL.off,S.render&&S.render.name,S.render&&S.render.md5_mp4]);}
function tlDraw(){const el=$('#edTime'),v=S.view;if(!el||!v||!edOn())return;TL_H=tlHeights();TL.drawn=tlSig();const fk=focusKey(el),sc=$('#tlScroll'),left=sc?sc.scrollLeft:0;
 // beside a first cut that stopped with a question there is no clip, and the bar of one nobody made would say there is
 if(!(TL.model||{}).frames&&!tlClip()||edStopped(v)){el.innerHTML='<div class="tl-none muted">'+(TL.off?chip('no timeline','bad','chip.no_timeline')+' '+esc(TL.off):TL.key?esc(edNoTime(v)):'')+'</div>';return;}
 el.innerHTML=tlBar(v)+'<div class="tl-body"><div class="tl-names">'+tlRows().map(r=>'<div class="tl-name" style="height:'+r.h+'px"><span class="label" data-hint="'+r.hint+'">'+esc(r.name)+'</span></div>').join('')+'</div><div class="tl-scroll" id="tlScroll"><div class="tl-in" id="tlIn" style="width:'+(100*TL.zoom)+'%">'
  +tlRows().map(r=>'<div class="tl-lane '+r.id+(r.dim?' dim':'')+'" data-track="'+r.id+'" style="height:'+r.h+'px">'+r.html+'</div>').join('')+'<div class="tl-range" id="tlRange" hidden></div>'+(tlClip()?'<div class="tl-head" id="tlPlay"></div>':'')+'</div></div></div>'+(TL.off?'<div class="tl-none muted">'+chip('no timeline','bad','chip.no_timeline')+' '+esc(TL.off)+'</div>':'');
 tlWire(el);const s2=$('#tlScroll');if(s2)s2.scrollLeft=left;tlHead();tlShade();tlCps();restoreFocus(el,fk);tlLight();sizeFrame();}
// what is wrong with the clip on screen, said on the picture: your changes are not in it, or it came from another plan
function tlTags(){return pvChip()+(pvFrameNow()?chip('your change, this frame alone','info','chip.preview_frame'):tlStale()?chip('changed since this render','info','chip.changed_since'):tlBaseDiffers()?chip(edPlanFlow()?'made from another plan':'made with other settings','info','chip.other_base'):tlIsPart()?chip('this part alone','info','chip.part'):pvLook(S.cand)?chip('preview','info','chip.preview'):'');}
const TL_FAULT='note a fault',TL_NAMES={marks:'faults',step:'movement'};  // the header's tool paints marks; this one notes what is wrong at a frame
function tlBar(v){const n=tlClip(),m=TL.model,N=m?m.frames:n;
 return '<div class="tl-bar">'+(n?'<button class="btn" id="play" data-hint="control.play">'+(S.playing?'pause':'play')+'</button><span class="data" id="frameNo"></span>':'')
  +'<span class="muted label tl-len"><span class="data">'+(n?'of ':'')+N+' f · '+esc((N/tlFps()).toFixed(2))+' s</span>'+hintBtn('region.timeline')+'</span>'
  +'<span class="tl-ops">'+tlAdds()+'</span>'+(n?'<button class="btn ghost" id="markBtn" data-hint="control.mark_frame">'+TL_FAULT+'</button>':'')
  +seg([['fit','fit','control.tl_zoom'],['out','−','control.tl_zoom'],['in','+','control.tl_zoom']],TL.zoom===1?'fit':'','data-zoom','zoom of the timeline')+'</div>';}
// The structure's buttons: what adds a bar stands over the timeline; what changes the chosen one stands under its name in the
// properties, so a choice never moves the picture. The model says what an item may take.
function tlOpBtn(op,label,hint,on){return ((TL.model||{}).ops||[]).includes(op)&&on?'<button class="btn" data-op="'+op+'" data-hint="'+hint+'">'+label+'</button>':'';}
function tlAdds(){return tlOpBtn('add_hold','+ hold','control.tl_add_hold',true).replace(' data-hint',' data-args=\'{"frames":12}\' data-hint')+tlOpBtn('add_leg','+ transition','control.tl_add_leg',true)+(flowUI().adds&&!tlBaseDiffers()?flowUI().adds():'');}
// A step of a loop can always be asked to go: where the clip cannot do without it, the server says why
function tlCanAsk(it){return (TL.model||{}).flow==='loop'&&it.track==='clips';}
function tlOps(it){const e=it.edit||{},h=tlOpBtn('split','split','control.tl_split',e.split)+tlOpBtn('duplicate','duplicate','control.tl_duplicate',e.duplicate)+tlOpBtn('remove','remove','control.tl_remove',e.remove||tlCanAsk(it))+(tlAlone(it)?'<button class="btn" data-tl="part" data-hint="control.tl_part">render this part</button>':'');return (h?'<div class="ed-acts">'+h+'</div>':'')+tlPace(it);}
// One leg alone gives the same pixels as in the whole clip, less the plan's effects, which run over all of it. A leg that
// reads the frames before it cannot stand alone.
function tlAlone(it){const pt=(it.select||{}).pointer||'',plan=PE.jid===TL.jid&&PE.plan;if(it.track!=='clips'||!/^\/timeline\/\d+$/.test(pt)||!plan||tlBaseDiffers())return false;const st=getAt(plan,pt);return !!(st&&'to' in st)&&!['rewind','cut'].includes(st.method);}
let TL_H={ruler:20,clips:48,beat:24,effect:19,marks:21,step:58};
// a tall window gives the rows more height: the picture has more than it needs there
function tlHeights(){const k=innerHeight>=1300?1.75:innerHeight>=1000?1.3:1,x=n=>Math.round(n*k);return {ruler:20,clips:x(48),beat:x(24),effect:k>1?22:19,marks:21,step:x(58)};}
function tlRows(){const m=TL.model,rows=[{id:'ruler',name:'frames',hint:'region.timeline',h:TL_H.ruler,html:tlRuler()}];if(!m)return rows;const lay=tlLayout();
 m.tracks.forEach(t=>{const its=(t.items||[]).map(i=>Object.assign({track:t.id},i,lay[i.id]||{}));
  if(t.id==='clips'){const L=Math.max(1,t.lanes||1),h=L>1||m.flow==='director'?TL_H.beat:TL_H.clips;rows.push({id:'clips',name:t.title,hint:m.flow==='loop'?'plan.timeline':'region.tl_clips',h:L*h+4,html:its.map(i=>tlBarOf(i,2+(i.lane||0)*h,h-2)).join('')+'<span id="tlCps"></span>'});}
  else if(t.id==='effects'){if(its.length)rows.push({id:'effects',name:t.title,hint:m.flow==='loop'?'plan.effects':'region.tl_effects',h:its.length*TL_H.effect+3,html:its.map((i,k)=>tlBarOf(i,2+k*TL_H.effect,TL_H.effect-2)).join('')});}
  else if(t.id==='marks')rows.push({id:'marks',name:TL_NAMES[t.title]||t.title,hint:'region.tl_marks',h:TL_H.marks,html:its.map(tlMarkOf).join('')});
  else if(t.series)rows.push({id:'measure',name:TL_NAMES[t.title]||t.title,hint:'region.tl_measure',h:TL_H.step,dim:tlStale(),html:t.series.length?tlSeries(t):'<span class="tl-unit">measured on the first clip</span>'});});return rows;}
function tlRuler(){const n=tlN(),wide=(($('#edTime')||{}).clientWidth||800)*TL.zoom/n,every=[1,2,5,10,20,25,50,100,200,500].find(k=>k*wide>=38)||1000;let s='';for(let i=0;i<n;i+=every)s+='<span class="tl-tick data" style="left:'+tlPc(i)+'">'+i+'</span>';
 const c=tlClip();return s+(c?'<input type="range" id="scrub"'+(tlIsPart()?' style="left:'+tlPc(tlOff())+';width:'+tlPc(c)+'"':'')+' min="0" max="'+(c-1)+'" step="1" value="'+S.frame+'" data-hint="control.scrub" aria-label="the frame on screen">':'');}
function tlBarOf(i,top,h){const e=i.edit||{},on=i.id===TL.sel,n=i.b-i.a,cap=i.kind==='photo',drags=!!(e.length||e.end||e.start||e.move);
 if(cap)return '<button class="tl-cap '+(i.a?'end':'start')+'" data-item="'+esc(i.id)+'" data-hint="region.tl_clips" aria-label="'+esc(i.label)+'" tabindex="-1" style="top:'+(top+4)+'px;height:'+(h-8)+'px;'+(i.a?'left:'+tlPc(i.a):'left:0')+'">'+(i.thumb?'<img src="'+esc(i.thumb)+'" alt="'+esc(i.label)+'" draggable="false">':esc(i.label))+'</button>';
 // as many pictures as leave room for the name and the length
 const wide=n/tlAxis()*tlWide(),film=tlFilm(i,h,wide),room=wide-(i.kind==='transition'&&(TL.model||{}).flow==='pair'?104:10),pics=film?film:((i.thumbs&&i.thumbs.length?i.thumbs:i.thumb?[i.thumb]:[]).slice(0,Math.max(0,Math.min(6,Math.floor((wide-84)/38))))).map(u=>'<img src="'+esc(u)+'" alt="" draggable="false">').join('');
 return '<button class="tl-it '+esc(i.kind||'')+(tlGen(i)?' gen':'')+(e.length||e.end?' tail':'')+(e.start?' lead':'')+(i.curve?' pace':'')+(film?' film':'')+(room<36?' bare':room<96?' slim':'')+(drags?'':' fixed')+'" data-item="'+esc(i.id)+'" data-hint="'+(i.track==='effects'?'region.tl_effects':'region.tl_clips')+'" aria-pressed="'+on+'" tabindex="'+(tlStop(i)?0:-1)+'" title="'+esc(i.label+(i.sub?' · '+i.sub:''))+'" aria-label="'+esc(i.label+(i.sub?', '+i.sub:'')+', frames '+i.a+' to '+Math.max(i.a,i.b-1))+'" style="top:'+top+'px;height:'+h+'px;left:'+tlPc(i.a)+';width:'+tlPc(n)+'">'
  +pics+(i.curve?'<span class="tl-cv">'+tlCurveHTML(i)+'</span>':'')+'<span class="tl-t"><span class="tl-l">'+esc(tlName(i))+'</span> <span class="data tl-n">'+(i.est?'≈':'')+n+' f</span></span></button>';}
function tlWide(){const s=$('#tlScroll');return (s?s.clientWidth:Math.max(200,(($('#edTime')||{}).clientWidth||800)-72))*TL.zoom;}
// The clip's own frames fill its bars, as many as stand side by side, each one the frame at that place. Where the clip on
// screen has no frame (one leg alone was rendered), the bar keeps the pictures of its stills.
const TL_FILM=14;
function tlFilm(i,h,wide){const r=S.render,n=tlClip(),c=(r||{}).canvas||((r||{}).report||{}).canvas||[];if(!n||i.track!=='clips'||i.kind==='camera'||i.b<=i.a||wide<12)return '';if(tlIsPart()&&(i.b<=tlOff()||i.a>=tlOff()+n))return '';
 const k=Math.min(TL_FILM,i.b-i.a,Math.max(1,Math.round(wide/((h-2)*(c.length===2?c[0]/c[1]:1)))));return '<span class="tl-film">'+Array.from({length:Math.max(1,Math.floor(k))},(x,j)=>'<img src="'+esc(r.frame_url+tlFrameAt(i.a+(j+.5)/Math.max(1,Math.floor(k))*(i.b-i.a)))+'" alt="" loading="lazy" draggable="false">').join('')+'</span>';}
function tlName(i){return String(i.label||'').replace(/_/g,' ');}
// one Tab stop per track: the selected item, else the first
function tlStop(i){const t=tlTrack(i.track),its=(t.items||[]).filter(x=>x.kind!=='photo');return its.some(x=>x.id===TL.sel)?i.id===TL.sel:i.id===(its[0]||{}).id;}
function tlMarkOf(i){const on=i.id===TL.sel;return '<button class="tl-mark '+esc(i.kind||'mark')+'" data-item="'+esc(i.id)+'" data-hint="region.tl_marks" aria-pressed="'+on+'" tabindex="'+(tlStop(i)?0:-1)+'" title="'+esc('f '+tlFrameOf(i)+(i.label?' · '+i.label:''))+'" aria-label="'+esc((i.kind==='generated'?'a generated still at frame ':'a fault at frame ')+tlFrameOf(i)+(i.label?': '+i.label:''))+'" style="left:'+tlPc(i.a+.5)+'"></button>';}
// a bar that was crossed is a fault and stands in red; one that was kept is a quiet line, and one far over the series is not drawn
function tlPast(l,ss,flags){return /^stall/.test(l.label)?(flags||[]).some(f=>f.kind==='stall'):ss.some(x=>x>l.y);}
// The step series: a value per pair of frames, on the line between them; its bars dashed, a stall a band, a jump a line.
function tlSeries(t){const n=tlAxis(),H=TL_H.step-4,ss=t.series||[],peak=Math.max(1e-6,...ss.map(x=>x||0)),lines=(t.lines||[]).filter(l=>l.y!=null&&/bar$/.test(l.label)&&l.y<=2*peak).map(l=>Object.assign({past:tlPast(l,ss,t.flags)},l)),top=Math.max(peak,...lines.map(l=>l.y))*1.12,y=x=>(H-(x||0)/top*(H-10)).toFixed(2),x=k=>t.pairwise===false?k+.5:k+1;
 // the line belongs to the clip that was measured: with changes waiting it is drawn over the plan's own length, dimmed
 const own=t.frames||tlClip()||n,scale=tlStale()&&!tlIsPart()&&TL.model.frames?TL.model.frames/own:1,off=t.offset||0,X=k=>(x(k)*scale+off).toFixed(3);let s='<svg viewBox="0 0 '+n.toFixed(3)+' '+H+'" preserveAspectRatio="none" role="img" aria-label="'+esc('the '+t.title+' series'+(t.unit?', '+t.unit:''))+'">';
 (t.flags||[]).forEach(f=>{const a=x(f.frame)*scale-scale+off,b=(x(f.to!=null?f.to:f.frame))*scale+off;s+=f.kind==='jump'?'<line class="jump" x1="'+X(f.frame)+'" x2="'+X(f.frame)+'" y1="0" y2="'+H+'"><title>a jump at frame '+f.frame+'</title></line>':'<rect class="stall" x="'+a.toFixed(3)+'" y="0" width="'+(b-a).toFixed(3)+'" height="'+H+'"><title>a stall from frame '+f.frame+(f.to!=null?' to '+f.to:'')+'</title></rect>';});
 lines.forEach(l=>{s+='<line class="bar'+(l.past?' past':'')+'" x1="0" x2="'+n.toFixed(3)+'" y1="'+y(l.y)+'" y2="'+y(l.y)+'"/>';});
 s+='<polyline class="v" points="'+ss.map((v,k)=>X(k)+','+y(v)).join(' ')+'"/></svg>';
 return s+lines.map(l=>'<span class="tl-line'+(l.past?' past':'')+'" style="top:'+Math.max(0,+y(l.y)-14)+'px">'+esc((/^stall/.test(l.label)?'it stalls under ':'too much over ')+(+l.y))+'</span>').join('')+'<span class="tl-unit" title="'+esc(t.unit||'')+'">'+esc((+top/1.12).toFixed(top<2?3:1))+'</span>';}
// the playhead: called on each frame shown, so it moves two things and draws nothing
function tlHead(){const h=$('#tlPlay'),n=tlClip();if(!n)return;if(h)h.style.left=tlPc(tlHeadAt());const no=$('#frameNo');if(no)no.textContent='f '+S.frame+' · '+tlTime(S.frame);
 const sc=$('#scrub');if(sc&&+sc.value!==S.frame)sc.value=S.frame;const mb=$('#markBtn');if(mb&&!mb.dataset.busy){const on=(S.render.owner_frames||[]).some(o=>o.frame===S.frame);mb.textContent=on?'take the fault off':TL_FAULT;const look=pvLook(S.cand);mb.dataset.hint=look?'control.mark_off':on?'control.unmark_frame':'control.mark_frame';mb.setAttribute('aria-disabled',String(look));}
 // while it plays in a zoomed strip, the playhead stays in view
 const s=$('#tlScroll');if(s&&h&&TL.zoom>1&&S.playing){const x=h.offsetLeft;if(x<s.scrollLeft||x>s.scrollLeft+s.clientWidth-20)s.scrollLeft=x-40;}}
// The frames a proposal speaks of, shaded over every row until you press elsewhere on the timeline
function tlShade(){const el=$('#tlRange'),r=TL.range,c=S.cand;if(!el)return;const on=!!r&&!!c&&(!r.clip||r.clip.kind===c.kind&&r.clip.name===c.name)&&tlClip()>0;el.hidden=!on;if(!on)return;const a=tlHeadAt(r.a)-.5,b=tlHeadAt(Math.min(r.b,tlClip()-1))+.5;el.style.left=tlPc(a);el.style.width=tlPc(b-a);}
document.addEventListener('click',e=>{const b=e.target.closest('[data-prop="frames"]'),p=b&&propsOf(S.view).find(p=>p.id===b.closest('.prop').dataset.pid);if(p&&p.frames){TL.range={a:p.frames[0],b:p.frames[1]??p.frames[0],clip:p.clip};tlShade();}},true);
function tlGo(f){S.frame=Math.max(0,Math.min(tlClip()-1,f));showFrame();}

// ------------------------------------------------------------------ choosing
function tlPick(id,quiet){if(id!==TL.sel)TL.cp=null;TL.sel=id;tlBend();const it=tlSel();document.querySelectorAll('#edTime [data-item]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.item===id)));
 document.querySelectorAll('#edTime .tl-it,#edTime .tl-mark').forEach(b=>{const x=tlItem(b.dataset.item);if(x)b.tabIndex=tlStop(x)?0:-1;});edTab('properties');if(it&&!quiet)edShowItem(it);}

// ------------------------------------------------------------------ dragging
// Where every item stands while one is dragged: a loop's later steps move along, and what spans the whole clip grows with it.
function tlLayout(){const d=TL.drag&&TL.drag.now!=null?TL.drag:TL.nudge,m=TL.model,out={};if(!d||!m)return out;const it=tlItem(d.id),k=tlFrames(d.h,d.now)-tlFrames(d.h,d.h.value);
 if(d.end==='body'){const a=it.a+tlShift(d);out[it.id]={a,b:a+(it.b-it.a)};return out;}
 if(d.end==='start'){out[it.id]={a:it.a+k,b:it.b};return out;}out[it.id]={a:it.a,b:Math.max(it.a,it.b+k)};if(d.end==='end')return out;
 tlItems().forEach(x=>{if(x.id===it.id)return;if(x.track===it.track&&x.a>=it.b)out[x.id]={a:x.a+k,b:x.b+k};else if(x.track==='effects'&&x.b===m.frames)out[x.id]={a:x.a,b:x.b+k};});return out;}
function tlFrames(h,val){return Math.round((+val||0)*(h.frames_per_unit||1)*1000)/1000;}
function tlShift(d){return tlFrames(d.h,d.now)-tlFrames(d.h,d.h.value);}
function tlRound(h,x){const st=h.step||1,lo=h.min??-Infinity,hi=h.max??Infinity;return +Math.min(hi,Math.max(lo,Math.round(x/st)*st)).toFixed(4);}
function tlPaint(){const lay=tlLayout();document.querySelectorAll('#edTime [data-item]').forEach(b=>{const i=tlItem(b.dataset.item),p=i&&lay[i.id];if(!i||b.matches('.tl-mark'))return;const a=p?p.a:i.a,e=p?p.b:i.b;if(b.matches('.tl-cap')){if(i.a)b.style.left=tlPc(e);return;}b.style.left=tlPc(a);b.style.width=tlPc(e-a);const n=b.querySelector('.tl-n');if(n)n.textContent=Math.round(e-a)+' f';});tlCps();}
// the bubble beside the pointer: the new length in frames and in seconds, and by how much it moved
function tlSay(d,x,y){let b=$('#tlTip');if(!b){document.body.insertAdjacentHTML('beforeend','<div id="tlTip" class="tl-tip" role="status"></div>');b=$('#tlTip');}
 const it=tlItem(d.id),lay=tlLayout()[it.id]||it,n=Math.round(lay.b-lay.a),was=it.b-it.a,k=n-was;b.innerHTML=d.end==='move'?esc(d.to==null?'drop it between two others':'put it '+(d.to>d.at?'after':'before')+' '+(tlItems().find(q=>q.id==='t'+d.to)||{label:''}).label):d.end==='body'?'<span class="data">'+Math.round(lay.a)+' – '+Math.round(lay.b)+' f · '+esc(tlTime(lay.a))+'</span>':'<span class="data">'+n+' f · '+esc(tlTime(n))+'</span>'+(k?' <span class="data muted">'+(k>0?'+':'−')+Math.abs(k)+'</span>':'');
 if(x!=null){b.style.left=Math.min(innerWidth-190,x+12)+'px';b.style.top=(y-36)+'px';}}
function tlTip(html,x,y){let b=$('#tlTip');if(!b){document.body.insertAdjacentHTML('beforeend','<div id="tlTip" class="tl-tip" role="status"></div>');b=$('#tlTip');}b.innerHTML=html;b.style.left=Math.min(innerWidth-230,x+12)+'px';b.style.top=(y-36)+'px';}
function tlQuiet(){const b=$('#tlTip');if(b)b.remove();document.querySelectorAll('.tl-drop').forEach(x=>x.remove());}
function tlDown(e){if(e.button)return;const cp=e.target.closest('[data-cp]'),own=cp&&tlSelBar();if(own){focusQuiet(cp);tlBendDown(own,tlSel(),+cp.dataset.cp,e);return;}const lane=e.target.closest('.tl-lane'),b=e.target.closest('[data-item]');if(!lane||e.target.id==='scrub')return;if(TL.range){TL.range=null;tlShade();}const box=$('#tlIn').getBoundingClientRect(),at=ev=>(ev.clientX-box.left)/box.width*tlAxis();
 // a press on the free part of a lane moves the playhead and lets go of the selection; held down, it scrubs
 if(!b){if(TL.sel)tlPick(null);const go=ev=>tlGo(tlFrameAt(at(ev)));if(tlClip())go(e);lane.setPointerCapture(e.pointerId);lane.onpointermove=ev=>{if(tlClip())go(ev);};lane.onpointerup=lane.onpointercancel=lane.onlostpointercapture=()=>{lane.onpointermove=null;};e.preventDefault();return;}
 const it=tlItem(b.dataset.item),ed=it.edit||{},r=b.getBoundingClientRect(),x=e.clientX-r.left,x0=e.clientX;focusQuiet(b);
 // a point of the chosen leg's pace comes before its ends and its middle
 const near=tlPointAt(b,it,e);if(near){tlBendDown(b,it,near,e);return;}if(TL.cp!=null){TL.cp=null;tlBend();}
 const end=x>r.width-TL_GRAB&&(ed.length||ed.end)?(ed.length?'length':'end'):x<TL_GRAB&&ed.start?'start':ed.start&&ed.end?'body':ed.move?'move':null,h=end==='length'?ed.length:end==='end'?ed.end:end==='start'||end==='body'?ed.start:null;
 let live=false;b.setPointerCapture(e.pointerId);e.preventDefault();
 b.onpointermove=ev=>{if(!live){if(!end||Math.abs(ev.clientX-x0)<4)return;live=true;TL.drag={id:it.id,end,h,now:h?h.value:null,at:+(it.id.slice(1)),to:null};b.classList.add('held');document.body.classList.add('tl-dragging');}
  const d=TL.drag;if(!d)return;const k=(ev.clientX-x0)/box.width*tlAxis();
  if(d.end==='move')tlDropAt(d,at(ev));else{let now=d.h.value+k/(d.h.frames_per_unit||1);if(d.end==='body'){const w=ed.end.value-ed.start.value;now=Math.min((ed.end.max??1)-w,Math.max(ed.start.min??0,now));}else if(d.end==='start'&&ed.end)now=Math.min(now,ed.end.value-(d.h.step||.01));else if(d.end==='end'&&ed.start)now=Math.max(now,ed.start.value+(d.h.step||.01));d.now=tlRound(d.h,now);tlPaint();}
  tlSay(d,ev.clientX,ev.clientY);};
 const done=drop=>{b.onpointermove=b.onpointerup=b.onpointercancel=b.onlostpointercapture=null;b.classList.remove('held');document.body.classList.remove('tl-dragging');tlQuiet();const d=TL.drag;
  if(!live){if(drop){if(tlClip())tlGo(it.track==='marks'?tlFrameOf(it):tlFrameAt(Math.min(it.b-.5,Math.max(it.a,at(e)))));tlPick(it.id);}return;}
  if(!drop||!d){TL.drag=null;tlDraw();return;}tlDrop(d,it,ed);};
 b.onpointerup=()=>done(true);b.onpointercancel=b.onlostpointercapture=()=>done(false);}
// the step a dragged one would stand beside: a line shows the place
function tlDropAt(d,x){const its=tlTrack('clips').items,i=its.findIndex(t=>x<(t.a+t.b)/2),to=i<0?its.length:i;document.querySelectorAll('.tl-drop').forEach(q=>q.remove());const near=to===d.at||to===d.at+1;d.to=near?null:(to>d.at?to-1:to);if(near)return;
 const f=to<its.length?its[to].a:its[its.length-1].b;document.querySelector('.tl-lane.clips').insertAdjacentHTML('beforeend','<span class="tl-drop" style="left:'+tlPc(f)+'"></span>');}
async function tlDrop(d,it,ed){TL.sel=it.id;
 if(d.end==='move'){TL.drag=null;if(d.to==null){tlDraw();return;}const dir=d.to>d.at?'right':'left';await tlOp('move',it.id,{dir},Math.abs(d.to-d.at));return;}
 if(wkSame(d.now,d.h.value)){TL.drag=null;tlDraw();return;}
 const cs=[tlChange(d.h,d.now)];if(d.end==='body')cs.push(tlChange(ed.end,tlRound(ed.end,ed.end.value+(d.now-d.h.value))));await tlSend(cs);}
function tlChange(h,to){return Object.assign({},h.change,{to});}
// The bar keeps the length it was given until the server's model has it. A refusal puts it back and says why.
async function tlSend(cs,quiet){const ok=await tlKeep(cs,quiet);TL.drag=TL.nudge=null;if(!ok)tlDraw();await tlLoad(true);edTab('properties');return ok;}
async function tlKeep(cs,quiet){const W=wk();if(W.off){setMsg('Not kept: '+W.off,'bad');return false;}const ok=await workPost(cs,{loud:true,quiet});if(!ok&&W.held)W.held=null;return ok;}
// `[` and `]`: the selected item one frame shorter or longer; the presses of one moment make one change
let tlTimer=0;
function tlTrim(d){const it=tlSel(),ed=it&&it.edit,h=ed&&(ed.length||ed.end);if(!h||TL.drag||tlBaseDiffers())return;// a clip's own frames are whole, whatever the rate of the joined clip
 const per=h.unit==='frames'?1:h.frames_per_unit||1,from=TL.nudge?TL.nudge.now:h.value,now=+Math.min(Math.max(h.max??1e9,h.value),Math.max(h.min??0,(Math.round(from*per)+d)/per)).toFixed(4);if(now===from)return;// three presses give 2.1 s, not 2.0999
 TL.nudge={id:it.id,end:ed.length?'length':'end',h,now};tlPaint();const b=document.querySelector('#edTime [data-item="'+CSS.escape(it.id)+'"]'),r=b.getBoundingClientRect();tlSay(TL.nudge,r.right,r.top);clearTimeout(tlTimer);tlTimer=setTimeout(async()=>{const n=TL.nudge;tlQuiet();if(n)await tlSend([tlChange(n.h,n.now)]);},450);}

// ------------------------------------------------------------------ the pace of a leg, drawn in its bar
// A line from the leg's first frame to its last, and from "nothing has changed" at the bottom to "all of it" at the top: the
// plan's `curve`, else the leg's ease with as few even points as keep within 0.025 of it. The chosen leg shows its points. What
// you see is what one change posts, so the first edit of an ease keeps the rest of the leg as it was.
const TL_POINT=9;  // px within which a press takes a point, and a double press the line
function tlThin(ps){const n=ps.length-1,ok=k=>n%k===0&&ps.every((p,i)=>{const a=i-i%k,b=Math.min(n,a+k);return Math.abs(p[1]-tlOnLine(ps[a],ps[b],p[0]))<=.025;});let k=n;while(k>1&&!ok(k))k--;return ps.filter((p,i)=>i%k===0);}
function tlOnLine(a,b,u){return a[1]+(b[1]-a[1])*(u-a[0])/((b[0]-a[0])||1);}
function tlPoints(it){return TL.bend&&TL.bend.id===it.id?TL.bend.pts:it.curve.points||tlThin(it.curve.ease_points);}
function tlCurveHTML(it){const ps=tlPoints(it),at=ps.map(p=>(100*p[0]).toFixed(2)+','+(100-100*p[1]).toFixed(2)).join(' ');
 return '<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true"><polyline class="case" points="'+at+'"/><polyline class="line" points="'+at+'"/></svg>';}
function tlSelBar(){return TL.sel&&document.querySelector('#edTime [data-item="'+CSS.escape(TL.sel)+'"]');}
// The points of the chosen leg stand beside its bar, not in it: each is a button of its own, so Tab reaches it. They are moved
// in place, so the one that holds the focus keeps it.
function tlCps(){const box=$('#tlCps'),it=tlSel(),b=tlSelBar();if(!box)return;const ps=it&&b&&it.curve&&it.curve.change?tlPoints(it).slice(1,-1):[];if(box.children.length!==ps.length)box.innerHTML=ps.map((p,k)=>'<button class="tl-cp" data-cp="'+(k+1)+'" data-hint="region.tl_curve"></button>').join('');if(!ps.length)return;
 const top=parseFloat(b.style.top)+7,h=parseFloat(b.style.height)-14,n=it.b-it.a,lay=tlLayout()[it.id]||it;ps.forEach((p,k)=>{const el=box.children[k];el.style.left=tlPc(lay.a+p[0]*(lay.b-lay.a));el.style.top=(top+(1-p[1])*h).toFixed(1)+'px';el.classList.toggle('on',TL.cp===k+1);el.setAttribute('aria-label','point '+(k+1)+' of '+ps.length+', frame '+Math.max(1,Math.round(p[0]*n))+' of '+n+', '+Math.round(100*p[1])+' %; the arrows move it, Delete takes it away');});}
// One press of an arrow is one frame or 2 %, with Shift five times that; the presses of one moment make one change
let tlBendTimer=0;
function tlBendKey(k,dx,dy,big){const it=tlSel();if(!it||!it.curve||!it.curve.change)return;const ps=tlPoints(it).map(p=>p.slice()),n=it.b-it.a,r2=x=>Math.round(x*100)/100,m=big?5:1,lo=ps[k-1],hi=ps[k+1],el=$('#tlCps').children[k-1];if(!hi)return;
 if(dx)ps[k][0]=Math.min(r2(hi[0]-.01),Math.max(r2(lo[0]+.01),r2(ps[k][0]+dx*m*Math.max(.01,1/n))));if(dy)ps[k][1]=Math.min(hi[1],Math.max(lo[1],r2(ps[k][1]+dy*m*.02)));
 TL.cp=k;TL.bend={id:it.id,pts:ps};tlBend();const r=el.getBoundingClientRect();tlTip('<span class="data">frame '+Math.max(1,Math.round(ps[k][0]*n))+' of '+n+' · '+Math.round(100*ps[k][1])+' %</span>',r.right,r.top);
 clearTimeout(tlBendTimer);tlBendTimer=setTimeout(()=>{tlQuiet();if(TL.bend&&TL.bend.pts===ps)tlBendSend(it,ps);},450);}
// the lines alone are drawn again: a choice and a point under the pointer never rebuild a bar
function tlBend(){document.querySelectorAll('#edTime .tl-cv').forEach(c=>{const it=tlItem(c.parentElement.dataset.item);if(it&&it.curve)c.innerHTML=tlCurveHTML(it);});tlCps();}
function tlPlace(b,e){const r=b.querySelector('.tl-cv').getBoundingClientRect();return {r,u:(e.clientX-r.left)/r.width,t:1-(e.clientY-r.top)/r.height};}
// the point under a press on the chosen leg, by its number; 0, an end that never moves, is none
function tlPointAt(b,it,e){if(!it.curve||!it.curve.change||it.id!==TL.sel)return 0;const {r,u,t}=tlPlace(b,e);let k=0,near=TL_POINT;tlPoints(it).slice(1,-1).forEach((p,i)=>{const d=Math.hypot((p[0]-u)*r.width,(p[1]-t)*r.height);if(d<near){near=d;k=i+1;}});return k;}
function tlBendDown(b,it,k,e){const ps=tlPoints(it).map(p=>p.slice()),was=JSON.stringify(ps),{r}=tlPlace(b,e),x0=e.clientX,y0=e.clientY,r2=x=>Math.round(x*100)/100;let live=false;TL.cp=k;TL.bend={id:it.id,pts:ps};tlBend();b.setPointerCapture(e.pointerId);e.preventDefault();
 b.onpointermove=ev=>{if(!live){if(Math.hypot(ev.clientX-x0,ev.clientY-y0)<3)return;live=true;TL.drag={id:it.id,end:'curve'};}
  const lo=ps[k-1],hi=ps[k+1],u=Math.min(r2(hi[0]-.01),Math.max(r2(lo[0]+.01),r2((ev.clientX-r.left)/r.width))),t=Math.min(hi[1],Math.max(lo[1],r2(1-(ev.clientY-r.top)/r.height)));ps[k]=[u,t];tlBend();
  tlTip('<span class="data">frame '+Math.max(1,Math.round(u*(it.b-it.a)))+' of '+(it.b-it.a)+' · '+Math.round(100*t)+' %</span>'+(t===lo[1]||t===hi[1]?' <span class="muted">it rests here</span>':''),ev.clientX,ev.clientY);};
 const done=drop=>{b.onpointermove=b.onpointerup=b.onpointercancel=b.onlostpointercapture=null;tlQuiet();if(live&&drop&&JSON.stringify(ps)!==was){tlBendSend(it,ps);return;}TL.drag=TL.bend=null;tlBend();};
 b.onpointerup=()=>done(true);b.onpointercancel=b.onlostpointercapture=()=>done(false);}
// one change holds the whole list, without the two ends, which every curve has
async function tlBendSend(it,ps,quiet){TL.bend={id:it.id,pts:ps};await tlSend([Object.assign({},it.curve.change,{to:ps.slice(1,-1)})],quiet);TL.bend=null;tlBend();}
// a double press on the line sets a point there. Your own points keep their pace until you move the new one, so nothing is
// rendered; an ease becomes points here, up to 0.025 off it, and that is shown
function tlBendAdd(e){const it=tlSel(),b=it&&it.curve&&it.curve.change&&document.querySelector('#edTime [data-item="'+CSS.escape(it.id)+'"]');if(!b)return;const {r,u,t}=tlPlace(b,e);if(u<0||u>1)return;
 const ps=tlPoints(it).map(p=>p.slice()),k=ps.findIndex(p=>p[0]>u),x=Math.round(u*100)/100;if(k<1||x<ps[k-1][0]+.01||x>ps[k][0]-.01)return;const y=tlOnLine(ps[k-1],ps[k],x);if(Math.abs(y-t)*r.height>TL_POINT+3)return;
 ps.splice(k,0,[x,Math.round(y*1000)/1000]);TL.cp=k;tlBendSend(it,ps,!!it.curve.points);}
function tlBendCut(it){const ps=tlPoints(it).map(p=>p.slice());ps.splice(TL.cp,1);TL.cp=null;return tlBendSend(it,ps);}
function tlEase(it){TL.cp=null;return tlSend([Object.assign({},it.curve.change,{to:null})]);}
// the pace in words, over the chosen leg's settings
function tlPace(it){const c=it.curve;return c?'<div class="ed-acts ed-pace"><span class="small">the pace: <b>'+(c.points?'your points':'its ease')+'</b></span>'+hintBtn('region.tl_curve')+(c.points&&c.change?'<button class="btn" data-tl="ease" data-hint="control.tl_ease">back to the ease</button>':'')+'</div>':'';}

// ------------------------------------------------------------------ the structure
// The server computes the new plan and keeps it as one change, so a refusal is a sentence and nothing moves. `times`
// repeats a move, one place a time, as the op takes it.
async function tlOp(op,item,args,times){const v=S.view,m=op==='set_method'&&(/\d+$/.exec(((tlItem(item)||{}).select||{}).pointer||'')||[])[0];if(TL.busy)return;TL.busy=true;try{for(let i=0;i<(times||1);i++){const r=await api(jobUrl()+'/timeline/op',{op,item:item||null,args:args||{}});// another method is one leg's change, though the whole list is what is kept: that leg can be shown alone
  workStored(v.job.id,r.work,m?[{target:'plan',path:'/timeline/'+m+'/method',from:(((r.changes[0]||{}).from||[])[+m]||{}).method||'rife',to:args.method}]:r.changes);if(S.view!==v&&S.jid!==v.job.id)return;item=r.item;TL.sel=r.item;setMsg(r.note||'','ok');}}
 catch(e){setMsg(plainReason(e.message),'bad');}finally{TL.busy=false;TL.drag=null;}await tlLoad(true);edTab('properties');}
// one leg of the plan as its own small clip
async function tlPart(){const it=tlSel(),i=+(/\d+$/.exec(it.select.pointer)||[])[0];await workStart('render',{draft:DRAFT_LONG,steps:[i]});}
async function tlBase(){const v=S.view,c=S.cand;try{workTake(v.job.id,await api(jobUrl()+'/work/base',{kind:c.kind,name:c.name}));}catch(e){setMsg(plainReason(e.message),'bad');}await tlLoad(true);}
// a mark on the shown frame, or off it; its words are written in the properties
async function tlMark(note){const b=$('#markBtn'),c=S.cand,f=S.frame;if(!S.render||!c||!b)return;// a preview leaves when a newer one comes, and its marks with it
 if(pvLook(c)){setMsg(edSay('control.mark_off'),'bad');return;}
 await busy(b,async()=>{const off=note===undefined&&(S.render.owner_frames||[]).some(o=>o.frame===f);try{await api(jobUrl()+(off?'/frames/unmark':'/frames/mark'),Object.assign({kind:c.kind,name:c.name,frame:f},off?{}:{note:note||''}));S.renderKey=null;await loadRender();S.frame=f;await tlLoad(true);const m=((tlTrack('marks')||{}).items||[]).find(i=>i.kind==='mark'&&tlFrameOf(i)===f);tlPick(off||!m?null:m.id,true);}catch(e){setMsg(e.message,'bad');}});tlHead();}

// ------------------------------------------------------------------ wiring
function tlWire(el){const p=$('#play');if(p)p.onclick=togglePlay;const sc=$('#scrub');if(sc)sc.oninput=()=>tlGo(+sc.value);const mb=$('#markBtn');if(mb)mb.onclick=()=>tlMark();
 el.querySelectorAll('[data-zoom]').forEach(b=>b.onclick=()=>tlZoom(b.dataset.zoom));const body=el.querySelector('#tlIn');if(body){body.onpointerdown=tlDown;body.ondblclick=tlBendAdd;}}
function tlZoom(k){const s=$('#tlScroll'),h=$('#tlPlay'),at=h?h.offsetLeft-s.scrollLeft:0;TL.zoom=k==='fit'?1:Math.max(1,Math.min(16,TL.zoom*(k==='in'?1.6:1/1.6)));if(TL.zoom<1.05)TL.zoom=1;tlDraw();const s2=$('#tlScroll'),h2=$('#tlPlay');if(h2)s2.scrollLeft=h2.offsetLeft-at;}
['#edTime','#inspector'].forEach(q=>$(q).addEventListener('click',e=>{const b=e.target.closest('[data-op],[data-tl]');if(!b||b.disabled)return;const it=tlSel();
 busy(b,async()=>b.dataset.op?tlOp(b.dataset.op,it?it.id:null,b.dataset.args?JSON.parse(b.dataset.args):b.dataset.op==='split'?tlSplitAt(it):{}):b.dataset.tl==='base'?tlBase():b.dataset.tl==='ease'?tlEase(it):tlPart()).catch(x=>setMsg(plainReason(x.message),'bad'));}));
// a split cuts where the playhead stands, when it stands inside the item
function tlSplitAt(it){const x=tlClip()?tlHeadAt():-1,k=Math.floor(x-it.a);return k>0&&k<it.b-it.a?{at:k}:{};}
// The keys of the editor. The arrows are the playhead's on every item (boot.js), so up and down go from item to item.
document.addEventListener('keydown',e=>{if(!edOn()||e.altKey)return;const t=e.target,field=t.matches('textarea,select,input:not([type=checkbox]):not([type=radio]):not([type=range])');
 if((e.metaKey||e.ctrlKey)&&(e.code==='KeyZ'||e.key.toLowerCase()==='z')){if(field&&!t.matches('select')&&t.value!==(t.dataset.v||t.defaultValue||''))return;if(drawing())return;e.preventDefault();if(e.shiftKey)workRedo();else workUndo();return;}
 if(e.metaKey||e.ctrlKey||field)return;const on=t.closest&&t.closest('#edTime [data-item]');
 if(e.key==='['||e.key===']'||e.code==='BracketLeft'||e.code==='BracketRight'){e.preventDefault();tlTrim(e.key===']'||e.code==='BracketRight'?1:-1);return;}
 // a point of the pace that holds the focus: the arrows are its own, not the playhead's
 const cp=t.closest&&t.closest('[data-cp]'),way={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,1],ArrowDown:[0,-1]}[e.key];if(cp&&way){e.preventDefault();e.stopPropagation();tlBendKey(+cp.dataset.cp,way[0],way[1],e.shiftKey);return;}
 if(cp&&(e.key==='Delete'||e.key==='Backspace'||e.key==='Escape')){e.preventDefault();e.stopPropagation();const b=tlSelBar();clearTimeout(tlBendTimer);tlQuiet();if(e.key!=='Escape'){TL.cp=+cp.dataset.cp;tlBendCut(tlSel());}if(b)focusQuiet(b);return;}
 if((e.key==='Delete'||e.key==='Backspace')&&TL.sel&&!drawing()){const it=tlSel();if(TL.cp!=null&&it&&it.curve&&it.curve.change){e.preventDefault();tlBendCut(it);return;}if(it&&it.track==='marks'&&it.kind!=='generated'){e.preventDefault();tlGo(tlFrameOf(it));tlMark();}else if(it&&((it.edit||{}).remove||tlCanAsk(it))&&((TL.model||{}).ops||[]).includes('remove')){e.preventDefault();tlOp('remove',it.id);}return;}
 if(e.key==='Escape'&&TL.sel&&!drawing()&&!$('#keys').matches(':popover-open')){if(TL.cp!=null){TL.cp=null;tlBend();}else tlPick(null);return;}
 if(on&&e.key===' '){e.preventDefault();e.stopPropagation();togglePlay();return;}
 if(on&&e.key==='Enter'){e.preventDefault();tlPick(on.dataset.item);return;}
 if(on&&(e.key==='ArrowUp'||e.key==='ArrowDown')){e.preventDefault();const all=[...document.querySelectorAll('#edTime .tl-it,#edTime .tl-mark')],n=all[all.indexOf(on)+(e.key==='ArrowDown'?1:-1)];if(n){tlPick(n.dataset.item);focusQuiet(document.querySelector('#edTime [data-item="'+CSS.escape(n.dataset.item)+'"]'));}}},true);
window.addEventListener('resize',()=>{if(edOn()&&!TL.drag)tlDraw();});

// ------------------------------------------------------------------ what a setting acts on
// a setting under the focus marks its items (F3's table, `affects`); the box or the point it names is edOver's, on the picture
function tlLight(){const kinds=(TL.lit||{}).items||[],sel=TL.sel;document.querySelectorAll('#edTime [data-item]').forEach(b=>{const i=tlItem(b.dataset.item);b.classList.toggle('lit',!!i&&(sel?i.id===sel&&kinds.length>0:kinds.includes(i.kind)));});
 const m=document.querySelector('#edTime .tl-lane.measure');if(m)m.classList.toggle('lit',(TL.lit||{}).shows==='measure');}
