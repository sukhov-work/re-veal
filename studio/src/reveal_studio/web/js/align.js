// align.js: the align flow's page entries, registered in FLOW_UI.align at the end as core.js describes an entry. A before
// and an after photo are lined up, compared and saved; for a subject repainted whole there is the fit on its surface, the
// completed export, its joint measure and the second look. Everything shown is the align view's (views/align.py,
// views/finish.py): the page counts no point, reads no mask and fits nothing.
//
// One choice runs through the flow: the match (S.al: strict, loose or surface). The next run takes it, and the panels show
// its result. The fine-tune values belong to a match too: they start from that match's last finished run, never from a run
// the tool refused. The shapes are drawn with draw.js and saved whole through the annotations route, in pixels of the full
// photo.
'use strict';
S.al={};
const AL_MODES=['reshot','loose','surface'];
// one name for each match, in the settings, the bar, the switch and a clip's row (the critique of 2026-12-26, finding 12)
const AL_WORDS={
 reshot:{t:'Strict match',s:'strict',fit:'strict match',d:'The same place, photographed again. It is held to a strict bar.'},
 loose:{t:'Loose match',s:'loose',fit:'loose match',d:'Photos that only resemble each other: another person in the same spot, or two look-alikes. Wider limits.'},
 surface:{t:'Surface fit',s:'surface',fit:'surface fit',d:'A repainted surface, where little looks the same. It fits on the joints, cracks and seams inside your outline.'}};
const AL_METHODS={sift:'on fine detail',orb:'on corners',learned:'by the neural matcher','phase+ecc':'by brightness patterns','sift+sim':'on fine detail, rigid','orb+sim':'on corners, rigid','learned+sim':'by the neural matcher, rigid',surface:'on the relief'};
const AL_STYLES={wipe:'Sliding reveal',fade:'Cross-fade'};
const AL_ASPECTS={'4:5':'4:5, a post','9:16':'9:16, a story','16:9':'16:9, wide','1:1':'1:1, square',original:'as the photo'};
const AL_FRAMES={after:{t:'After keeps its frame',d:'The after photo stays as it is, credits and signatures included. Before is warped onto it.'},before:{t:'Before keeps its frame',d:'After is warped and cropped onto the before photo, and its light is matched.'}};
// the seven sliders of Reveal's own page: the knob, its word, its hint, what its value is multiplied by on screen, the unit,
// the slider's step and the digits, all on screen
const AL_TUNE=[['dx','Sideways','control.align_dx',100,'%',0.1,1],['dy','Up / down','control.align_dy',100,'%',0.1,1],['rot','Rotate','control.align_rot',1,'°',0.05,2],['scale','Size','control.align_scale',100,'%',0.1,1],['kh','Lean left / right','control.align_kh',100,'%',1,0],['kv','Lean back / forward','control.align_kv',100,'%',1,0],['exposure','Match the light','control.align_exposure',1,'%',1,0]];
Object.assign(S.fold,{tune:false,tuneReview:true});
Object.assign(RUN_SAY,{align:'Lining up the two photos',finish:'Filling in the frame',import_fixture:'Copying the pair into fixtures'});
Object.assign(RUN_NOUN,{align:'The alignment',finish:'The completed export',import_fixture:'The copy into fixtures'});

// ------------------------------------------------------------------ what the page keeps for a job, and what it reads
function alSt(v){v=v||S.view;const id=v.job.id;return S.al[id]||(S.al[id]={mode:null,tune:{},ov:{mask:false,maskOp:50,points:false,outline:true,real:false,realOp:70,filled:true,filledOp:50},done:null,view:'full',side:'left'});}
function alHeld(v,m){const r=v.align.modes[m];return !!(r&&r.metrics);}
// the match in use: the one you picked, else that of the newest result (a fit or a saved clip), else the last one tried
function alMode(v){const st=alSt(v),A=v.align;if(st.mode)return st.mode;const w=alWaits(v,'align','mode');if(w)return w.to;const used=AL_MODES.filter(m=>alHeld(v,m)).map(m=>[A.modes[m].done_record,m]).concat(A.exports.map(e=>[e.record||'',e.mode]),A.completed.map(c=>[c.record||'','surface'])).filter(([,m])=>alHeld(v,m)).sort((a,b)=>a[0]<b[0]?1:-1);
 return used.length?used[0][1]:((stageIn(v,'align')||{}).latest_knobs||{}).mode||'reshot';}
function alSubject(v){return v.align.annotations.find(a=>a.role==='subject'&&!a.stale)||null;}
function alKeeps(v){return v.align.annotations.filter(a=>a.role==='keep'&&!a.stale);}
function alInput(v,role){return v.job.inputs.find(i=>i.role===role)||{};}
function alFileUrl(v,path){return '/api/jobs/'+encodeURIComponent(v.job.id)+'/file/'+path;}
function alOriginal(v,role){const n=alInput(v,role).name||'';return v.job.fixture&&/\.(jpe?g|png)$/i.test(n)?alFileUrl(v,'fixtures/'+encodeURIComponent(n)):null;}
function alSize(v,key){const s=AL_MODES.map(m=>v.align.inliers[m]).find(Boolean);return s?s[key]:null;}
// Before whole, to draw the outline on: the picture an alignment wrote, else the fixture's own file, else the reduced picture
// the server made of a photo given by path (`photos`; none for a HEIC or a RAW one). `space` is the pixels it stands for;
// for a fixture's file without an alignment that is the file's own size, known once the browser has it
function alPhoto(v,role){const p=(v.align.photos||{})[role];return p?{url:p.path,space:[0,0].concat(p.size)}:null;}
const AL_NO_PIC='the browser shows no HEIC or RAW photo: the first alignment makes a picture of it';
function alBefore(v){const s=v.align.inliers[alMode(v)]||AL_MODES.map(m=>v.align.inliers[m]).find(Boolean);if(s&&s.picture)return {url:s.picture,space:[0,0].concat(s.size_a)};const url=alOriginal(v,'A');return url?{url,space:null}:alPhoto(v,'A');}
// After whole and unwarped, for the boxes to keep: the fixture's file, else the server's picture, else what an export on
// After's frame wrote
function alAfter(v){const size=alSize(v,'size_b'),space=size?[0,0].concat(size):null;const url=alOriginal(v,'B');if(url)return {url,space};const own=alPhoto(v,'B');if(own)return own;
 const c=v.align.completed[0];if(c)return {url:c.views[0].sources[0].path,space:c.views[0].rect};
 for(const e of v.align.exports){const f=e.frame==='after'&&e.files.find(x=>x.name==='after.png');if(f)return {url:f.url,space};}return null;}
function alDone(v){const cs=v.align.completed;return cs.find(c=>c.name===alSt(v).done)||cs.slice().sort((a,b)=>a.mtime<b.mtime?1:-1)[0]||null;}
function alChip(run){if(!run)return chip('not tried','','align.not_tried');const own={'below the bar':['bad','align.below_the_bar'],refused:['bad','align.refused'],failed:['bad','align.failed']}[run.chip];return own?chip(run.chip,own[0],own[1]):stateChip(run.chip);}
function alNum(x,d){return x==null?'—':esc(String(d==null?x:+(+x).toFixed(d)));}
function alMB(b){return (b/1e6).toFixed(b<1e6?2:1)+' MB';}
// the page after a choice that no run made: the panel, the settings and the bar again
function alDraw(){S.sig=null;renderInspector();renderPanel();renderNext();}

// ------------------------------------------------------------------ the fine-tune values
function alTuneSaved(v,m){const r=v.align.modes[m];return (r&&r.tune)||{};}
function alTuneOf(v,m){const st=alSt(v);return st.tune[m]||(st.tune[m]={});}
function alTuneNow(v,m,k){const p=alTuneOf(v,m);return k in p?p[k]:(alTuneSaved(v,m)[k]??null);}
function alTuneChanges(v,m){const p=alTuneOf(v,m),s=alTuneSaved(v,m);return Object.keys(p).filter(k=>(p[k]??null)!==(s[k]??null)).length;}
function alTuneRest(v,m,k){return k==='scale'?1:k==='exposure'?((v.align.modes[m]||{}).auto_exposure||0):0;}
function alTuneRange(v,m,k){const d=stageIn(v,'align').knobs.find(x=>x.key===k);return (d.range_by_mode||{})[m]||d.range;}
// every knob of an alignment, each of the seven sent as a value or as null, so nothing of the last run comes along unasked
function alKnobs(v,m){const o={mode:m};AL_TUNE.forEach(([k])=>{o[k]=alTuneNow(v,m,k);});return o;}
async function alStart(m,stage){const v=S.view,st=alSt(v),knobs=alKnobs(v,m);st.mode=m;drawEnd();
 const r=await api(jobUrl()+'/stages/align/run',{knobs});if(S.jid!==v.job.id)return;S.stage=stage||'align';S.sig=null;S.ask=null;st.sent={id:r.record,mode:m};setMsg('');await openJob(v.job.id,true);loadJobs();}
// the values a finished run took are its own from then on
function alSettle(v){const st=alSt(v),s=st.sent,h=s&&stageIn(v,'align').history.find(x=>x.id===s.id);if(!h||['running','cancelling'].includes(h.state))return;st.sent=null;if(h.state==='done')st.tune[s.mode]={};}

// ------------------------------------------------------------------ the pictures the viewer shows
// After stands on the left of the line and Before on its right, as in Reveal's own slider and in the clips. The previews
// at fit and in the difference, the full photos at 1:1 and 2× (ruling 40).
function alPick(s,big){return big&&s.full?s.full.path:s.path;}
function alSources(){const v=S.view;if(!v||!v.align)return [];const h=vhost();if(h==='render')return alClipSources(v);if(h==='finish')return alDoneSources(v);if(h==='skeptic')return alLookSources(v);
 const m=alMode(v),big=S.mode!=='fit'&&vstate().cmp!=='diff',of=k=>v.align.sources.find(s=>s.key===m+'.'+k),sum=v.align.inliers[m],out=[];
 if(alHeld(v,m)){const a=of('after'),b=of('before'),i=of('inliers');
  if(i&&h==='align')out.push({id:'points',side:'Before',label:'Before, whole, with the points of the fit',url:i.path,space:[0,0].concat(sum.size_a),still:'A',points:true});
  if(a)out.push({id:'after',side:h==='review'&&alTuneChanges(v,m)?'After, a preview until it runs':'After',label:'After, lined up',url:alPick(a,big),space:sum.crop,still:'A',warped:true});
  if(b)out.push({id:'before',side:'Before',label:'Before',url:alPick(b,big),space:sum.crop,still:'A'});
  if(i&&h!=='align')out.push({id:'points',side:'Before',label:'Before, whole, with the points of the fit',url:i.path,space:[0,0].concat(sum.size_a),still:'A',points:true});}
 else{const b=alBefore(v);if(b)out.push({id:'points',side:'Before',label:'Before, whole',url:b.url,space:b.space,still:'A'});}
 const w=h==='review'&&alAfter(v);if(w)out.push({id:'whole',side:'After',label:'After, whole and unmoved',url:w.url,space:w.space,still:'B'});
 if(S.shown)out.push({id:'shown',side:S.shown.label,label:S.shown.label,url:S.shown.url});return out;}
function alClipSources(v){const r=S.render,out=[];if(!r)return out;out.push({id:'frame',side:'The clip',label:'the clip, frame '+S.frame,url:r.frame_url+S.frame});
 const f=n=>(r.files||[]).find(x=>x.name===n),a=f('after.png')||f('after_aligned.jpg'),b=f('before_aligned.png')||f('before.jpg');
 if(a)out.push({id:'after',side:'After',label:'After, the saved photo',url:a.url,photo:true});if(b)out.push({id:'before',side:'Before',label:'Before, the saved photo',url:b.url,photo:true});
 if(S.shown)out.push({id:'shown',side:S.shown.label,label:S.shown.label,url:S.shown.url});return out;}
function alViewOf(c,key){return c.views.find(x=>x.key===key)||c.views[0];}
function alDoneSources(v){const c=alDone(v),out=[];if(!c){const w=alAfter(v);if(w)out.push({id:'whole',side:'After',label:'After, whole',url:w.url,space:w.space,still:'B'});return out;}
 const w=alViewOf(c,alSt(v).view),big=S.mode!=='fit'&&vstate().cmp!=='diff';[['after','After'],['before','Before']].forEach(([id,word],k)=>{out.push({id,side:word,label:word+', '+w.label.toLowerCase(),url:alPick(w.sources[k],big),space:w.rect,still:'B'});});
 if(S.shown)out.push({id:'shown',side:S.shown.label,label:S.shown.label,url:S.shown.url});return out;}
// the second look compares the exports with one another: Before of each, then After, all on After's frame
function alLookSources(v){const big=S.mode!=='fit'&&vstate().cmp!=='diff',cs=v.align.completed.slice().sort((a,b)=>b.field-a.field),out=[];cs.forEach(c=>{const s=c.views[0].sources[1];out.push({id:'b:'+c.name,side:c.name,label:'Before in '+c.name+(c.field?', field '+c.field+' px':', no field'),url:alPick(s,big),space:c.views[0].rect,still:'B'});});
 if(cs.length)out.push({id:'after',side:'After',label:'After',url:alPick(cs[0].views[0].sources[0],big),space:cs[0].views[0].rect,still:'B'});return out;}

// ------------------------------------------------------------------ what lies over the picture
const AL_GEO=new Map();  // geometry.json by its URL, which carries the file's md5: the points of a fit are fetched once
function alGeo(url){if(!url)return null;if(!AL_GEO.has(url)){AL_GEO.set(url,null);fetch(url).then(r=>r.json()).then(g=>{AL_GEO.set(url,g);if($('#cmpStack')&&S.view&&S.view.align)applyCompare();}).catch(()=>AL_GEO.delete(url));}return AL_GEO.get(url);}
function alOver(st,A,B){const v=S.view,stack=$('#cmpStack'),base=$('#frameImg');if(!v.align||!A)return;const s=alSt(v),h=vhost(),m=alMode(v);
 // a photo whose size nobody has measured yet stands for its own pixels, once it is loaded
 let space=A.space;if(!space&&A.still){if(base.naturalWidth&&base.dataset.src===A.url&&base.complete)space=[0,0,base.naturalWidth,base.naturalHeight];else base.addEventListener('load',()=>{if(S.view===v||S.view.job.id===v.job.id)applyCompare();},{once:true});}
 alPreview(v,m,A,B,h);
 const pics=[],lay=(id,url,op,cls)=>pics.push('<img class="alov '+(cls||'')+'" data-ov="'+id+'" src="'+esc(url)+'" alt="" style="opacity:'+op/100+'">');
 if(h==='review'&&s.ov.mask&&(A.id==='after'||A.id==='before')&&v.align.modes[m].mask)lay('mask',v.align.modes[m].mask,s.ov.maskOp);
 if(h==='finish'&&alDone(v)&&s.ov.filled&&A.id!=='shown')lay('filled',alViewOf(alDone(v),s.view).sources[2].path,s.ov.filledOp);
 if(h==='render'&&s.ov.real&&A.photo){const f=(S.render.files||[]).find(x=>x.kind==='mask');if(f)lay('real',f.url,s.ov.realOp,'mul');}
 let svg='';if(space&&A.still){const geo=A.still==='A'&&(A.points||s.ov.points)&&!drawing()?alGeo((v.align.modes[m]||{}).geometry):null,sub=A.still==='A'&&s.ov.outline&&!drawing('subject')?alSubject(v):null;
  if(sub)svg+='<path class="case" d="'+linePath(sub.pts,true)+'"/><path class="line" d="'+linePath(sub.pts,true)+'"/>';
  if(geo)svg+='<path class="dotcase" d="'+dotPath(geo.points_a)+'"/><path class="dot" d="'+dotPath(geo.points_a)+'"/>';
  if(A.still==='B')alKeeps(v).forEach(k=>{const d=linePath(boxPts(k.pts[0],k.pts[1]),true);svg+='<path class="case" d="'+d+'"/><path class="line keep" d="'+d+'"/>';});
  if(svg)svg='<svg class="alov alsvg" preserveAspectRatio="none" viewBox="'+space.join(' ')+'" aria-hidden="true">'+svg+'</svg>';}
 const html=pics.join('')+svg;if(stack.alOver!==html){stack.alOver=html;stack.querySelectorAll('.alov').forEach(x=>x.remove());$('#cmpDiff').insertAdjacentHTML('afterend',html);}
 // what Before lacks is marked on Before's side alone: After is real everywhere (the critique's finding 28)
 const cut=alBeforeSide(st,A,B);stack.querySelectorAll('[data-ov="filled"],[data-ov="real"]').forEach(x=>{x.style.display=cut==null?'none':'';x.style.clipPath=cut||'';});
 if(drawing()&&space&&!DRAW.on.space)DRAW.on.space=space;
 drawOver();}
function alBeforeSide(st,A,B){const a=A.id==='before',b=!!B&&B.id==='before',w=st.wipe;if(st.cmp==='wipe')return a?(b?'none':'inset(0 '+(100-w)+'% 0 0)'):b?'inset(0 0 0 '+w+'%)':null;if(st.cmp==='ab')return (st.ab==='B'?b:a)?'none':null;return a||(b&&st.cmp!=='single')?'none':null;}
// While you move a slider the photo moves with it, by the difference to the run on screen; lean and light need the run
function alPreview(v,m,A,B,h){const on=h==='review'&&alHeld(v,m)&&alTuneChanges(v,m)>0,sum=v.align.inliers[m],saved=alTuneSaved(v,m);const d=k=>(alTuneNow(v,m,k)??alTuneRest(v,m,k))-(saved[k]??alTuneRest(v,m,k));
 const move=on?'translate('+(d('dx')*sum.size_a[0]/sum.crop[2]*100).toFixed(3)+'%,'+(d('dy')*sum.size_a[1]/sum.crop[3]*100).toFixed(3)+'%) rotate('+d('rot').toFixed(3)+'deg) scale('+((alTuneNow(v,m,'scale')??1)/(saved.scale??1)).toFixed(4)+')':'';
 [['#frameImg',A],['#cmpOver',B]].forEach(([q,s])=>{const el=$(q);if(el)el.style.transform=s&&s.warped?move:'';});}

// ------------------------------------------------------------------ the drawing
// The route replaces the whole list, so a change starts from the list as it is on disk now: a drawing takes a while, and a
// box saved in another tab meanwhile would be lost with the list this page read before it.
async function alSave(change){const url=jobUrl()+'/annotations',rows=change(await api(url));const r=await api(url,{annotations:rows});S.view.align.annotations=r.annotations;return r;}
function alNewSubject(pts,space){return rows=>rows.filter(a=>a.role!=='subject').concat([{still:'A',kind:'polygon',role:'subject',pts,image:alImage(space)}]);}
async function alReload(){S.sig=null;await openJob(S.jid,true);}
function alImage(space){return {w:Math.round(space[2]),h:Math.round(space[3])};}
function alDrawSubject(){const v=S.view,b=alBefore(v);if(!b){setMsg('The before photo has no picture to draw on yet: '+AL_NO_PIC+', even a poor one.','bad');return;}
 if(S.stage!=='align')selectStage('align');if(!$('#cmpStack')){alSt(v).mode='surface';alDraw();}
 const st=vstate();st.a='points';st.cmp='single';renderViewer();
 alWhenSized(space=>{const old=alSubject(v);drawStart({key:'subject',kind:'polygon',space,pts:[],say:old?'Draw the outline again.':'Draw round the subject.',save:'save the outline',back:'[data-al="draw"]',changed:alCornerField,
  done:pts=>alSave(alNewSubject(pts,space)),after:alReload});renderViewer();});}
function alDrawKeep(){const v=S.view,w=alAfter(v);if(!w){setMsg('The after photo has no picture to draw on yet: '+AL_NO_PIC+' once you save a clip on After\'s frame.','bad');return;}
 if(!['review','finish'].includes(S.stage))selectStage('review');const st=vstate(),was={a:st.a,cmp:st.cmp},back=()=>{Object.assign(st,was);};if(S.stage==='finish')alSt(v).view='full';st.a=S.stage==='finish'&&alDone(v)?'after':'whole';st.cmp='single';renderViewer();
 alWhenSized(space=>{drawStart({key:'keep',kind:'box',space,say:'Draw a box over what no crop may cut.',save:'keep this box',back:'[data-al="keep"]',done:pts=>alSave(rows=>rows.concat([{still:'B',kind:'box',role:'keep',pts,image:alImage(space)}])),cancel:back,after:()=>{back();return alReload();}});});}
// the picture's own pixels: known from an alignment, else once the photo is loaded
function alWhenSized(fn){const A=srcOf(vstate().a),base=$('#frameImg');if(A&&A.space)return fn(A.space);if(base.complete&&base.naturalWidth)return fn([0,0,base.naturalWidth,base.naturalHeight]);base.addEventListener('load',()=>fn([0,0,base.naturalWidth,base.naturalHeight]),{once:true});}
async function alDrop(id){await alSave(rows=>rows.filter(a=>a.id!==id));await alReload();}
function alPtsText(pts){return pts.map(p=>p.map(n=>+(+n).toFixed(2)).join(',')).join('; ');}
function alPtsOf(text){const pts=text.split(';').map(s=>s.trim()).filter(Boolean).map(s=>s.split(',').map(Number));return pts.length&&pts.every(p=>p.length===2&&p.every(Number.isFinite))?pts:null;}
function alCornerField(pts){const f=$('#alCorners');if(f&&document.activeElement!==f)f.value=alPtsText(pts);}
// the corners typed as numbers: they take the place of what is drawn, or make the outline by themselves
async function alCorners(){const v=S.view,f=$('#alCorners'),pts=alPtsOf(f.value);clearErr(f);if(!pts||pts.length<3){alBad(f,'An outline needs three corners or more, as x,y; x,y; x,y in px of the full photo.');return;}
 if(drawing('subject')){drawSet(pts);return;}const b=alBefore(v),A=srcOf(vstate().a),sp=(b&&b.space)||(A&&A.space)||($('#frameImg')&&[0,0,$('#frameImg').naturalWidth,$('#frameImg').naturalHeight]);if(!sp)return;
 try{await alSave(alNewSubject(pts,sp));}catch(e){alBad($('#alCorners')||f,e.message);return;}await alReload();}
// a field that holds something wrong says so itself, under it, and keeps the focus
function alBad(f,text){clearErr(f);fieldErr(f,text);f.focus();}
// where the subject's left and right edges stand on the slider, in per cent of the picture; an edge outside it is left out
function alEdges(v){const m=alMode(v),sum=v.align.inliers[m],sub=alSubject(v);if(!sum||!sub)return [];const xs=sub.pts.map(p=>p[0]),at=x=>(x-sum.crop[0])/sum.crop[2]*100;
 return [['left',at(Math.min(...xs))],['right',at(Math.max(...xs))]].filter(([,p])=>p>1&&p<99).map(([w,p])=>({w,p:Math.round(p*10)/10}));}
function alEdgeWords(v){const e=alEdges(v),at=e.map(x=>Math.round(x.p)+' %');return e.length>1?'Its edges stand at '+at.join(' and ')+'. Do they jump at the line?':e.length?'Its '+e[0].w+' edge stands at '+at[0]+'. Does it jump at the line?':'Drag the line across it. Do its own lines jump?';}
function alToEdge(p){alSt().moved='';const go=()=>{const st=vstate();st.cmp='wipe';st.a='after';st.b='before';st.wipe=p;};if(S.stage!=='review'){S.vw.review=Object.assign(alSeed('review'),{wipe:p});selectStage('review');}else{go();renderViewer();}}

// ------------------------------------------------------------------ the panels
function alRow(label,val,unit,key){return '<tr><td>'+esc(label)+(key?hintBtn(key):'')+'</td><td class="num">'+val+(unit?'<span class="unit">'+esc(unit)+'</span>':'')+'</td></tr>';}
// a fact of a fit: the word, the number, then its unit or what it rests on
function alFact(label,val,note,key,nkey){return '<tr><td>'+esc(label)+hintBtn(key)+'</td><td class="num">'+val+'</td><td class="muted">'+esc(note||'')+(nkey?hintBtn(nkey):'')+'</td></tr>';}
// a share as a whole per cent, with one digit where it is small
function alPct(x){return alNum(100*x,x<0.1?1:0);}
// the numbers of a fit in the words of Reveal's own page; a surface fit is judged by the windows kept out of it
function alFacts(run,sum){const x=run.metrics,g=x.surface,h=(sum||{}).held_out,bar=(S.view.align.bars||{})[run.mode]||{},lit=run.params&&run.params.exposure>0,hand=run.tune&&run.tune.exposure!=null;
 return '<table class="al-facts">'+alFact('match score',alNum(x.confidence),'of 100','align.confidence')
  +(g?alFact('joints matched',alNum((g.groove_inliers||[])[0]),'on the relief','align.groove')+(h?alFact('test windows',alNum(h.within_3px),'of '+alNum(h.n)+' agree, '+alNum(100*g.held_share,1)+' %'+(bar.held_share?', bar '+alNum(100*bar.held_share)+' %':''),'align.held_out')+alFact('their error',alNum(h.rmse_px,2),'px','align.held_out'):'')
   :alFact('anchor points',alNum(x.inliers),(bar.inliers?'bar '+bar.inliers+', ':'')+(AL_METHODS[x.method]||x.method),'align.inliers','align.method'))
  +(sum&&sum.spread!=null?alFact('spread over',alPct(sum.spread),'% of the picture','align.spread'):'')
  +alFact('drift',alNum(x.rmse_px,2),'px'+(bar.rmse_px&&!g?', bar '+bar.rmse_px:''),'align.rmse_px')+alFact('changed area',alNum(x.changed_pct,1),'% of the picture','align.changed_pct')
  +(lit?alFact('light',alNum(run.params.exposure),hand?'% matched, by hand':'% matched','align.auto_exposure'):alFact('light','—','left as it was shot','align.auto_exposure'))+'</table>';}
// what the numbers mean for this pair, in a sentence
function alSays(run){const x=run.metrics,m=run.mode;if(x.passed===false)return m==='loose'?'Photos that only resemble each other rarely score high. Trust your eyes and the sliders.':m==='surface'?'Too few of the test windows agree. Draw the outline closer to the painted part, or compare the edges.':'Below the strict bar. It may still look right: compare the edges, and nudge it by hand if it does not.';
 return run.auto_exposure>0&&!(run.tune&&run.tune.exposure!=null)?'The two photos were lit differently, so the light of After was matched.':'';}
function alNotes(v,run){const sub=run.mode==='surface'&&run.outline_moved;return (sub?'<p class="al-note">'+chip('the outline has changed','info','align.outline_moved')+'</p>':'')+(run.unchanged?'<p class="al-note">'+chip('unchanged','ok','align.unchanged')+' <span class="muted small">the same two photos as the run before</span></p>':'')+(run.last_attempt?'<p class="al-note">'+chip('the last run left nothing','bad','align.last_attempt')+' <span class="muted small">'+esc(plainReason(String(run.last_attempt).replace(/^last attempt[^:]*: /,'')))+'</span></p>':'');}
// the subject: how many points sit in it, its edges on the slider, and the drawing
function alSubjectPart(v){const m=alMode(v),sum=v.align.inliers[m],sub=alSubject(v),stale=v.align.annotations.filter(a=>a.stale);const can=!!alBefore(v),on=drawing('subject');let h='<section class="al-part"><h3>Subject</h3>';
 if(sub&&sum&&sum.inside!=null)h+='<p class="al-count">'+(sum.chip&&sum.inside?chip(sum.chip,'bad','align.no_inlier_on_subject')+' '+hintBtn('align.share'):'<span class="data">'+alNum(sum.inside)+' of '+alNum(sum.points)+'</span> points inside the subject '+hintBtn('align.share')+(sum.chip?' '+chip(sum.chip,'bad','align.no_inlier_on_subject'):''))+'</p>';
 else h+='<p class="muted small">'+(sub?'The outline is drawn. '+(m==='surface'?'The surface fit reads only what is inside it.':'The points inside it are counted once the photos are lined up.'):'Draw round your subject to see how many points of the fit sit on it. The surface fit needs the outline.')+'</p>';
 if(!can)h+='<p class="muted small">'+esc(AL_NO_PIC.charAt(0).toUpperCase()+AL_NO_PIC.slice(1))+'.</p>';h+='<div class="al-acts"><button class="btn" data-al="draw" data-hint="control.align_draw_subject"'+(can&&!on?'':' disabled')+(can?'':' title="'+esc(AL_NO_PIC)+'"')+'>'+(sub?'draw it again':'draw the outline')+'</button>'+(sub?'<button class="btn ghost" data-al="drop" data-id="'+esc(sub.id)+'" data-hint="control.align_shape_remove">remove</button>':'')+'</div>';
 if(sub||on)h+='<details class="more" data-fold="corners"'+(S.fold.corners?' open':'')+'><summary data-hint="control.align_corners">its corners, in px of the photo</summary><textarea id="alCorners" class="al-corners" data-hint="control.align_corners" aria-label="the outline\'s corners, x,y; x,y in px of the full photo; Enter uses them" spellcheck="false">'+esc(alPtsText(on?DRAW.on.pts:sub.pts))+'</textarea><button class="btn" data-al="corners" data-hint="control.align_corners">use these corners</button></details>';
 return h+stale.map(a=>'<p>'+chip('drawn on another photo','bad','align.stale_shape')+' <button class="btn ghost" data-al="drop" data-id="'+esc(a.id)+'" data-hint="control.align_shape_remove">remove</button></p>').join('')+'</section>';}
function alKeepPart(v){const ks=alKeeps(v),can=!!alAfter(v);return '<section class="al-part"><h3>Boxes to keep '+hintBtn('align.keep')+'</h3>'+(ks.length?'<ul class="al-list">'+ks.map((k,i)=>{const [a,b]=k.pts;return '<li><span class="data">'+Math.abs(Math.round(b[0]-a[0]))+'×'+Math.abs(Math.round(b[1]-a[1]))+'</span><span class="unit">px</span> <span class="muted small">at '+Math.round(Math.min(a[0],b[0]))+', '+Math.round(Math.min(a[1],b[1]))+'</span><button class="btn ghost" data-al="drop" data-id="'+esc(k.id)+'" data-hint="control.align_shape_remove" aria-label="remove box '+(i+1)+'">remove</button></li>';}).join('')+'</ul>':'<p class="muted small">Mark what no crop may cut, a signature or a caption. The completed export says which view cuts it.</p>')
 +'<div class="al-acts"><button class="btn" data-al="keep" data-hint="control.align_draw_keep"'+(can&&!drawing()?'':' disabled')+(can?'':' title="'+esc(AL_NO_PIC)+' once you save a clip on After\'s frame"')+'>'+(ks.length?'mark another box':'mark a box')+'</button></div></section>';}
function alCheck(id,on,label,key,opt){return '<div class="al-over"><label><input type="checkbox" data-ov="'+id+'"'+(on?' checked':'')+' data-hint="'+key+'"> '+esc(label)+'</label>'+(opt?'<input type="range" data-op="'+opt[0]+'" min="0" max="100" value="'+opt[1]+'" data-hint="'+key+'" aria-label="how strongly it shows: '+esc(label)+'"'+(on?'':' disabled')+'>':'')+'</div>';}
function alResults(v){const held=AL_MODES.filter(m=>alHeld(v,m));return held.length>1?'<div class="seg al-seg" role="group" aria-label="which fit to look at">'+held.map(m=>'<button data-al="mode" data-mode-of="'+m+'" data-hint="control.align_result" aria-pressed="'+(alMode(v)===m)+'">'+esc(AL_WORDS[m].s)+' <span class="data">'+alNum(v.align.modes[m].metrics.confidence)+'</span></button>').join('')+'</div>':'';}
// the side column of the stages that show a still: the stage's head, its numbers, then what lies over the picture
function alSide(p){const v=S.view,s=stageOf(S.stage);if(S.stage==='review')return alSideReview(v,s,p);if(S.stage==='finish')return alSideDone(v,s,p);
 const m=alMode(v),run=v.align.modes[m];return alHead(s)+'<div class="vtitle"><h3>'+esc(AL_WORDS[m].t)+'</h3>'+(run&&run.chip===s.state?'':alChip(run))+'</div>'
  +(alHeld(v,m)?alFacts(run,v.align.inliers[m])+(alSays(run)?'<p class="muted small">'+esc(alSays(run))+'</p>':'')+alNotes(v,run):'<p class="muted small">'+esc(run&&run.chip==='refused'?plainReason(run.reason):AL_WORDS[m].d)+'</p>')
  +alSubjectPart(v)+p.zoom+(vstate().a!=='points'?'<div class="cmpctl">'+srcSelect('srcA',vstate().a,'control.cmp_a','a')+'</div>':'');}
function alSideReview(v,s,p){const m=alMode(v),run=v.align.modes[m],sum=v.align.inliers[m],o=alSt(v).ov,x=run.metrics,e=alEdges(v);
 return alHead(s)+'<div class="vtitle"><h3>'+esc(AL_WORDS[m].t)+'</h3>'+(run.chip==='done'?'':alChip(run))+'</div>'+alResults(v)+p.modes+p.ctl
  +'<section class="al-part"><h3>Over the picture</h3>'+alCheck('mask',o.mask,'what changed, '+alNum(x.changed_pct,1)+' %','control.align_mask',['maskOp',o.maskOp])+alCheck('points',o.points,'the points of the fit','control.align_map')+(sum&&sum.inside!=null?'<p class="muted small al-in"><span class="data">'+alNum(sum.inside)+' of '+alNum(sum.points)+'</span> inside the subject '+hintBtn('align.share')+'</p>':'')+(alSubject(v)?alCheck('outline',o.outline,'the subject\'s outline','control.align_outline'):'')
  +(e.length?'<div class="al-acts"><span class="muted small">its edges</span>'+e.map(q=>'<button class="btn" data-al="edge" data-p="'+q.p+'" data-hint="control.align_edge" aria-label="put the line on the subject\'s '+q.w+' edge">'+q.w+' <span class="data">'+Math.round(q.p)+' %</span></button>').join('')+'</div>':'')+'</section>'
  +'<button class="btn ghost al-tosettings" data-settings="review" data-hint="control.align_tune_fold">fine-tune by hand</button>'+alKeepPart(v);}
// the stage's name and state; the panel says the reason of a failed run itself, once and in full
function alHead(s){return stageHead(Object.assign({},s,{reason:null,knobs:alSettings(s)?s.knobs:[]}),true);}
// ---- the two photos before there is a fit
// a format the browser cannot show (HEIC, RAW) opens from the pictures an alignment wrote
function alFigure(v,role,word){const i=alInput(v,role),run=AL_MODES.map(m=>v.align.modes[m]).find(x=>x&&x.stills),b=role==='A'&&alBefore(v),made=run&&role==='B'?run.stills.preview_after:null;
 const url=(b&&b.url)||alOriginal(v,role)||(alPhoto(v,role)||{}).url||made||null;
 return '<figure>'+(url?'<img src="'+esc(url)+'" alt="'+word+'">':'<div class="al-nopic muted">This format shows once the photos are lined up.</div>')+'<figcaption><b>'+word+'</b> <span class="muted">'+(role==='A'?'the earlier photo':url===made&&made?'the later photo, lined up':'the later photo')+' · '+esc(i.name)+'</span></figcaption></figure>';}
function alPhotos(v){return '<div class="al-photos">'+alFigure(v,'A','Before')+alFigure(v,'B','After')+'</div>';}
function alAlign(){const v=S.view,m=alMode(v),run=v.align.modes[m];if(alHeld(v,m)||(m==='surface'&&alBefore(v)))return '<div id="viewerWrap"></div>';
 return (run&&run.chip==='refused'?'<div class="msg bad">'+chip('refused','bad','align.refused')+' '+esc(plainReason(run.reason))+'</div>':run&&run.chip==='failed'?'<div class="msg bad">'+chip('failed','bad','align.failed')+' '+esc(plainReason(run.reason))+'</div>':'')+alPhotos(v);}
function alReview(){const v=S.view;return alHeld(v,alMode(v))?'<div id="viewerWrap"></div>':'<p class="empty">The two photos open here one over the other once they are lined up.</p>';}
function alImport(){const v=S.view;return '<table class="al-inputs"><tr><th></th><th>file</th><th class="num">size</th><th>sha256</th></tr>'+[['A','Before'],['B','After']].map(([r,w])=>{const i=alInput(v,r);return '<tr><td>'+w+'</td><td>'+esc(i.name)+'</td><td class="num">'+(i.bytes?alMB(i.bytes):'—')+'</td><td class="data muted">'+esc((i.sha256||'').slice(0,16))+'…</td></tr>';}).join('')+'</table><p class="muted">'+(v.job.fixture?'The fixture pair '+esc(v.job.fixture)+'.':'Two photos of your own.')+' They are read where they are and never changed.</p>'+alPhotos(v);}
function alFixture(){const v=S.view,f=v.align.fixture,s=stageOf('import_fixture');if(v.job.fixture)return '<p>This pair is already in the catalogue, as <span class="data">'+esc(v.job.fixture)+'</span>.</p>'+alPhotos(v);
 if(f){const names=['before','after'].map(k=>f[k]&&(f[k].path||f[k].name||f[k])).filter(x=>typeof x==='string').map(x=>x.split('/').pop());return '<p>'+chip('copied','ok','align.fixture_copied')+' The two photos are in <span class="data">fixtures/</span> as <span class="data">'+esc(f.name)+'</span>'+(names.length?': '+esc(names.join(' and ')):'')+'.</p><p class="muted">'+(f.answered?'A session has written the catalogue\'s row.':f.request?'A Claude session fills the row below and writes it into the catalogue. The request is '+esc(f.request)+'.':'The request for the catalogue\'s row was not written.')+'</p>'+(f.request?'':'<div class="al-acts"><button class="btn" data-al="request" data-hint="control.align_fixture_request">write the request</button></div>')+(f.row?'<h3>The draft row</h3><div class="log al-row">'+esc(f.row)+'</div>':'');}
 const K=knobState(v,s);return '<div class="al-form"><label class="label" for="alFxName">name in the catalogue</label><input id="alFxName" data-alk="import_fixture.name" value="'+esc(K.name||'')+'" placeholder="match_6" data-hint="control.align_fixture_name" autocomplete="off" spellcheck="false"><button class="btn" data-al="fixture" data-hint="control.align_fixture_run">copy into fixtures</button></div><p class="muted">The group, then a number: match_6 for photos that share a scene, mismatch_8 for two that do not. A session writes the catalogue\'s row; this page only copies the photos and drafts it.</p>'+alPhotos(v);}

// ------------------------------------------------------------------ the saved clips
function alPlain(v){return v.candidates.filter(c=>c.stage==='render');}
function alExportRow(v,name){return v.align.exports.find(e=>e.name===name);}
function alExportWords(e){return [AL_STYLES[e.style]||e.style,e.aspect,alNum(e.seconds,1)+' s',AL_WORDS[e.mode]?AL_WORDS[e.mode].fit:e.mode,'on '+(e.frame==='after'?'After':'Before')+'\'s frame'].join(' · ');}
function alLink(v,e,f,label,cls){const ext=f.name.split('.').pop();return '<a class="btn'+(cls||'')+'" href="'+esc(f.url)+'" download="'+esc(v.job.seq+'_'+e.name+(f.kind==='clip'?(f.name==='transition.mp4'?'':'_'+f.name.replace(/^reveal_|\.mp4$/g,'')):'_'+f.name.replace(/\.\w+$/,''))+'.'+ext)+'" data-hint="'+(f.kind==='clip'?'control.align_save_clip':'control.align_save_photos')+'">'+esc(label)+' <span class="data muted">'+alMB(f.bytes)+'</span></a>';}
const AL_FILES={'before.jpg':'Before','after_aligned.jpg':'After, lined up','after.png':'After','before_aligned.png':'Before, lined up','after.jpg':'After','before_aligned.jpg':'Before, lined up','before_coverage.png':'where Before is real'};
function alClipList(){const v=S.view,es=alPlain(v).slice().sort((a,b)=>a.mtime<b.mtime?1:-1);
 return '<div class="vcands"><h3 class="label">Saved clips <span class="muted">'+es.length+'</span></h3><div class="cands">'+es.map(c=>{const e=alExportRow(v,c.name),sel=!!(S.cand&&S.cand.name===c.name);if(!e)return '';const clip=e.files.find(f=>f.kind==='clip'),rest=e.files.filter(f=>f.kind!=='clip');
  return '<div class="al-clip"><button class="cand" data-kind="full" data-name="'+esc(c.name)+'" data-hint="control.align_clip" aria-selected="'+sel+'"><span class="nm"><span class="label">'+esc(c.name)+'</span></span><span class="dt">'+esc(alExportWords(e))+'</span></button><div class="al-links">'+(clip?alLink(v,e,clip,'download'):'')+(sel?rest.map(f=>alLink(v,e,f,AL_FILES[f.name]||f.name,' ghost')).join(''):'')+'</div></div>';}).join('')+'</div></div>';}
function alClipOver(r){const v=S.view,o=alSt(v).ov;return (r.files||[]).some(f=>f.kind==='mask')?'<section class="al-part">'+alCheck('real',o.real,'darken where Before ends','align.coverage',['realOp',o.realOp])+'</section>':'';}
function alRender(){const v=S.view,s=stageOf('render');if(!alPlain(v).length)return (headInSide(s)?alHead(s):'')+(alHeld(v,alMode(v))?'<div class="al-photos">'+alPreviews(v)+'</div>':'<p class="empty">Line up the photos first: the clip and the saved photos are made from the fit.</p>');
 return '<div id="viewerWrap"><div class="viewer"><div class="framewrap"><div class="frame" id="frameBox"></div></div><div class="vside" id="vside">'+alHead(s)+alClipList()+'</div></div></div>';}
// what the clip will be made from, on the frame the settings name: the photo that keeps its frame as it is, and the other one
// with what happens to it (the critique of 2026-12-26, finding 11: the captions said the reverse)
function alPreviews(v){const m=alVal(stageOf('render'),'mode'),on=alVal(stageOf('render'),'frame'),of=k=>(v.align.sources.find(x=>x.key===m+'.'+k)||{}).path,whole={before:(alBefore(v)||{}).url,after:(alAfter(v)||{}).url};
 return [['before','Before'],['after','After']].map(([k,w])=>{const keeps=k===on,url=on==='after'?whole[k]||of(k):of(k),other=on==='after'?'After':'Before';return '<figure><img src="'+esc(url)+'" alt="'+w+'"><figcaption><b>'+w+'</b> <span class="muted">'+(keeps?'keeps its frame':on==='after'?'warped onto '+other+' when you save':'lined up and cropped to '+other)+'</span></figcaption></figure>';}).join('');}
// the decoded clip's change from frame to frame on the shared axis: the holds lie on the ground, the reveal is the hill
function alPlots(){const r=S.render,steps=r.steps||[],n=r.frames_available||r.frames||steps.length+1,W=plotW(),H=120,x0=40,x1=W-10,y0=22,y1=H-22,maxv=Math.max(0.01,...steps),yOf=x=>y1-(x/maxv)*(y1-y0);
 let s='<svg viewBox="0 0 '+W+' '+(H+8)+'" width="'+W+'" height="'+(H+8)+'" style="width:100%;height:auto" aria-label="the change from one frame of the clip to the next"><line x1="'+x0+'" y1="'+y1+'" x2="'+x1+'" y2="'+y1+'" stroke="'+LINE+'"/><line x1="'+x0+'" y1="'+y0+'" x2="'+x0+'" y2="'+y1+'" stroke="'+LINE+'"/>';
 [0,maxv/2,maxv].forEach(x=>{s+=svgText(x0-4,yOf(x)+4,x.toFixed(3),{anchor:'end',mono:true});});s+=svgText(x0,12,'change from frame to frame, in grey from 0 to 1');
 (r.owner_frames||[]).forEach(o=>{const x=xOf(o.frame);s+='<line x1="'+x+'" y1="'+y0+'" x2="'+x+'" y2="'+y1+'" stroke="'+FAILED+'" opacity=".7"/>';});
 s+='<polyline points="'+steps.map((x,i)=>xOf(i+0.5).toFixed(1)+','+yOf(x).toFixed(1)).join(' ')+'" fill="none" stroke="'+TEXT+'" stroke-width="1.5"/><line class="cursor" x1="'+xOf(S.frame)+'" y1="'+y0+'" x2="'+xOf(S.frame)+'" y2="'+(y1+6)+'" stroke="'+AMBER+'" stroke-width="1.5"/>';
 for(let i=0;i<n;i+=Math.max(1,Math.round(n/20)))s+=svgText(xOf(i),H+4,String(i),{anchor:'middle',fill:FAINT,mono:true});
 const p=$('#plots');p.innerHTML=s+'</svg><p class="muted label al-plotnote">Flat at both ends: the clip holds on each photo '+hintBtn('align.steps')+'</p>';p.querySelectorAll('svg').forEach(svg=>svg.onclick=e=>{const q=svg.getBoundingClientRect(),x=(e.clientX-q.left)/q.width*W;S.frame=Math.max(0,Math.min(n-1,Math.round((x-x0)/(x1-x0)*(n-1))));showFrame();});}

// ------------------------------------------------------------------ the completed export: three views of one frame
function alSideDone(v,s,p){const c=alDone(v),st=alSt(v),head=alHead(s)+(s.reason&&['failed','lost'].includes((lastRun(s)||{}).state)?'<div class="msg bad">'+esc(plainReason(s.reason))+'</div>':'');
 if(!c)return head+'<p class="muted small">Before is warped onto the whole frame of After, and the part it never showed is filled in. Mark what no crop may cut before you make it.</p>'+p.zoom+alKeepPart(v);
 const w=alViewOf(c,st.view),cs=v.align.completed,clip=w.clip&&c.files.find(f=>f.name===w.clip.name);
 // (not the class cand: the shared viewer wires that one to open a render on the frame axis)
 return head+(cs.length>1?'<div class="cands">'+cs.map(x=>'<button class="al-pick" data-al="done" data-name-of="'+esc(x.name)+'" data-hint="control.align_done" aria-selected="'+(x===c)+'"><span class="nm"><span class="label">'+esc(x.name)+'</span>'+alDoneChips(x)+'</span><span class="dt">'+(x.field?'field '+alNum(x.field)+' px, moves '+alNum(x.field_max_px,2)+' px at most':'the fit alone, no field')+'</span></button>').join('')+'</div>'
   :'<div class="vtitle"><h3>'+esc(c.name)+'</h3>'+alDoneChips(c)+'</div><p class="muted small">'+(c.field?'A field of '+alNum(c.field)+' px on top of the fit; it moves a pixel by '+alNum(c.field_max_px,2)+' px at most '+hintBtn('align.field_max'):'The fit alone, no field '+hintBtn('align.field'))+'</p>')
  +'<div class="seg al-seg" role="group" aria-label="which part of the frame">'+c.views.map(x=>'<button data-al="view" data-view-of="'+x.key+'" data-hint="'+AL_VIEW_HINT[x.key]+'" aria-pressed="'+(x===w)+'">'+esc(x.label)+'</button>').join('')+'</div>'
  +'<p class="small al-real"><span class="data">'+alNum(100*w.real_share,1)+'</span><span class="unit">%</span> of this view is real Before '+hintBtn('align.real_share')+' '+w.chips.filter(x=>x.key!=='align.cuts_keep_box').map(x=>chip(x.text,'gen',x.key)).join(' ')+(alCuts(v,w).length?' '+chip('cuts a kept box','bad','align.cuts_keep_box'):'')+'</p>'
  +p.modes+p.ctl+alCheck('filled',st.ov.filled,'show the filled-in part','control.align_filled',['filledOp',st.ov.filledOp])
  +'<div class="al-links">'+(clip?alLink(v,c,clip,'download this clip')+'<a class="btn ghost" href="'+esc(clip.url)+'" target="_blank" data-hint="control.mp4">play it</a>':'')+c.files.filter(f=>/\.jpg$/.test(f.name)||f.kind==='mask').map(f=>alLink(v,c,f,AL_FILES[f.name]||f.name,' ghost')).join('')+'</div>'+alKeepPart(v);}
// The boxes this view cuts, among those marked now: one marked after the export was made counts too, and one you took away no
// longer does (the critique's defect 6: the server's chip knows the boxes the script was given)
function alCuts(v,w){const [x,y,W,H]=w.rect;return alKeeps(v).filter(k=>{const xs=k.pts.map(p=>p[0]),ys=k.pts.map(p=>p[1]);return Math.min(...xs)<x||Math.min(...ys)<y||Math.max(...xs)>x+W||Math.max(...ys)>y+H;});}
const AL_VIEW_HINT={full:'control.align_view_full',real:'control.align_view_real','4x5':'control.align_view_4x5'};
function alDoneChips(c){return (c.verdict?chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok'):'')+c.chips.map(x=>chip(x.text,'info',x.key)).join(' ')+(c.fit_changed?chip('from an earlier fit','info','align.fit_changed'):'');}
function alFinish(){const v=S.view;if(alDone(v)||(alHeld(v,'surface')&&alAfter(v)))return '<div id="viewerWrap"></div>';return '<p class="empty">It is made from a surface fit: '+(alSubject(v)?'choose "Surface fit" on the align stage and line them up.':'draw the subject\'s outline on the align stage first.')+'</p>';}
// ---- the joint measure: each run's offsets with what the measure reads of a shift it was given
function alPx(x){return x==null?'<span class="muted">none</span>':(x>0?'+':x<0?'−':'')+Math.abs(x).toFixed(2);}
function alOff(x){return alPx(x)+(x==null?'':'<span class="unit">px</span>');}
function alMeasure(){const v=S.view,s=stageOf('measure'),head=headInSide(s)?alHead(s):'',cs=v.align.completed;if(!cs.length)return head+'<p class="empty">It reads a completed export, and this job holds none yet.</p>';
 const all=cs.filter(c=>c.measures.length);if(!all.length)return head+'<p class="empty">No joint is measured yet. It takes about 5 s and only reads the export.</p>';
 return head+all.map(c=>{const ms=c.measures.slice().reverse(),z=ms[0];return '<section class="al-measure"><h3>'+esc(c.name)+' '+alDoneChips(c)+'</h3><table><tr><th rowspan="2">run</th><th rowspan="2" class="num">strip</th><th colspan="2" class="grp">joints found '+hintBtn('align.joints')+'</th><th colspan="2" class="grp">After against Before</th><th colspan="2" class="grp">a shift of '+z.control.shift.map(x=>alPx(x)).join(', ')+' px reads '+hintBtn('align.joint_control')+'</th></tr><tr><th class="num g0">upright</th><th class="num">level</th><th class="num g0">sideways'+hintBtn('align.joint_dx')+'</th><th class="num">up or down'+hintBtn('align.joint_dy')+'</th><th class="num g0">sideways</th><th class="num">up or down</th></tr>'
   +ms.map(q=>'<tr><td class="data">'+esc(String(q.at).replace('T',' ').slice(0,19))+'</td><td class="num">'+alNum(q.strip_px)+'<span class="unit">px</span></td><td class="num g0">'+alNum(q.joints[0])+'</td><td class="num">'+alNum(q.joints[1])+'</td><td class="num g0">'+alOff(q.dx)+'</td><td class="num">'+alOff(q.dy)+'</td><td class="num g0">'+alOff(q.control.dx)+'</td><td class="num">'+alOff(q.control.dy)+'</td></tr>').join('')+'</table>'
   +'<h3>The newest run, zone by zone '+hintBtn('align.zones')+'</h3><table><tr><th>zone</th><th class="num">upright joints</th><th class="num">sideways</th><th class="num">the shift reads</th><th class="num g0">level joints</th><th class="num">up or down</th><th class="num">the shift reads</th></tr>'+z.zones.map(q=>'<tr><td>'+esc(alZone(q.zone))+'</td><td class="num">'+alNum(q.n_v)+'</td><td class="num">'+alPx(q.dx)+'</td><td class="num muted">'+alPx(q.control_dx)+'</td><td class="num g0">'+alNum(q.n_h)+'</td><td class="num">'+alPx(q.dy)+'</td><td class="num muted">'+alPx(q.control_dy)+'</td></tr>').join('')+'</table></section>';}).join('')
  +'<p class="muted">Offsets are medians in px of the before photo; positive is right and down. The measure reads the joints the field was made from, so it grades no field.</p>';}
function alZone(z){const m=/^r(\d)c(\d)$/.exec(z);if(!m)return z;const [r,c]=[['top','middle','bottom'][+m[1]],['left','centre','right'][+m[2]]];return r==='middle'&&c==='centre'?'centre':r+' '+c;}
// ---- the second look at the completed exports
function alSkeptic(){const v=S.view,cs=v.align.completed;if(!cs.length)return '<p class="muted">'+esc(stageOf('skeptic').what)+'</p>';
 return '<div class="box"><h3>Request</h3><div class="label muted">completed exports to compare</div>'+cs.map(c=>'<label class="al-check"><input type="checkbox" class="alSkc" value="'+esc(c.name)+'" data-hint="control.align_skeptic" checked> '+esc(c.name)+' <span class="muted small">'+(c.field?'field '+alNum(c.field)+' px':'no field')+'</span> '+alDoneChips(c)+'</label>').join('')+(cs.length===1&&cs[0].field?'<p class="muted small">With a second export at field 0 the look has something to compare it with.</p>':'')
  +'<label class="label muted al-brief" for="alSkBrief">what to look at, in your words</label><textarea id="alSkBrief" data-hint="control.align_skeptic" placeholder="the joints left of the face, with the field and without"></textarea>'+lookAsk('data-al="ask"','control.align_skeptic',true)+'</div>'
  +'<div class="box"><h3>Requests and answers</h3>'+lookRequests(v)+'</div>';}

// ------------------------------------------------------------------ the settings and the numbers, in the inspector
// A setting as the next run takes it: what this tab holds, then the change that waits in the job's folder, then the values below.
// The waiting change stands before them: without it the field, the bar and the next clip went back to the last run's value
// (the critique of 2026-12-27, finding 1).
function alWaits(v,stage,key){return workPending(v).find(c=>c.target==='knob'&&c.stage===stage&&c.key===key)||null;}
function alVal(s,key){const v=S.view,K=knobState(v,s),k=s.knobs.find(x=>x.key===key);if(K[key]!==undefined)return K[key];const w=alWaits(v,s.name,key);if(w)return w.to;if(s.name==='render'&&key==='mode'){const on=(v.work||{}).on&&workEff(v,'render','mode');if(on&&alHeld(v,on))return on;}if(s.name==='render'&&key==='mode')return alHeld(v,alMode(v))?alMode(v):(AL_MODES.find(m=>alHeld(v,m))||alMode(v));if(s.name==='measure'&&key==='name')return (alDone(v)||{}).name||'';if(s.name==='finish'&&key==='win45')return k.default;return knobBase(s,k);}
function alKnobsOf(s){const o={};s.knobs.forEach(k=>{o[k.key]=alVal(s,k.key);});return o;}
// A value you typed or chose is kept and drawn once the pointer is up, and a press that left the field waits for it: the panel
// was drawn anew under that press, which was lost (e_b5c_sequence_verify.md; sequence.js sqPost).
function alKeep(stage,key,x){const v=S.view;return sqPost(()=>{knobState(v,stageOf(stage))[key]=x;const kept=workSync();alSet();return kept;});}
function alField(s,key,label,hint,control,wide){const id='al_'+s.name+'_'+key;return '<div class="knob al-knob'+(wide?' wide':'')+'"><span class="key"><label for="'+id+'" data-hint="'+hint+'">'+esc(label)+'</label>'+hintBtn(hint)+'</span>'+control(' id="'+id+'" data-alk="'+s.name+'.'+key+'" data-hint="'+hint+'"')+'</div>';}
function alText(val,ph,num){return at=>'<input'+at+' value="'+esc(val==null?'':val)+'"'+(ph?' placeholder="'+esc(ph)+'"':'')+(num?' inputmode="decimal"':'')+' autocomplete="off" spellcheck="false">';}
function alSelect(val,rows){return at=>'<select'+at+'>'+rows.map(([k,t])=>'<option value="'+esc(k)+'"'+(k===val?' selected':'')+'>'+esc(t)+'</option>').join('')+'</select>';}
// a choice with a sentence under each answer, and what the answer holds so far at its end
function alRadios(name,val,rows,hint){return '<div class="al-radios" role="radiogroup" data-hint="'+hint+'" aria-label="'+esc(name[1])+'">'+rows.map(([k,t,d,tail])=>'<label class="al-radio"><input type="radio" name="'+name[0]+'" value="'+esc(k)+'"'+(k===val?' checked':'')+' data-alr="'+name[0]+'" data-hint="'+hint+'"><span class="t">'+esc(t)+'</span>'+(tail?'<span class="end">'+tail+'</span>':'')+'<span class="d muted">'+esc(d)+'</span></label>').join('')+'</div>';}
function alModeTail(v,m){const r=v.align.modes[m];if(r&&r.metrics&&r.chip==='done')return '<span class="data">'+alNum(r.metrics.confidence)+'</span><span class="unit">of 100</span>';return m==='surface'&&!r&&!alSubject(v)?'<span class="muted small">needs an outline</span>':alChip(r);}
function alSettings(s){const v=S.view;
 if(s.name==='align')return '<h3 class="al-h">How alike are the photos? '+hintBtn('control.align_mode')+'</h3>'+alRadios(['alMode','how alike the photos are'],alMode(v),AL_MODES.map(m=>[m,AL_WORDS[m].t,AL_WORDS[m].d,alModeTail(v,m)]),'control.align_mode')+alTuneFold(v,'tune');
 if(s.name==='review')return alHeld(v,alMode(v))?alTuneFold(v,'tuneReview'):'';
 if(s.name==='render'){const o=alKnobsOf(s),held=AL_MODES.filter(m=>alHeld(v,m));return (held.length>1?alField(s,'mode','match','control.align_export_mode',alSelect(o.mode,held.map(m=>[m,AL_WORDS[m].s+', '+v.align.modes[m].metrics.confidence+' of 100']))):'')
   +alField(s,'style','change','control.align_export_style',alSelect(o.style,Object.entries(AL_STYLES)))+alField(s,'aspect','shape','control.align_export_aspect',alSelect(o.aspect,Object.entries(AL_ASPECTS)))+alField(s,'seconds','length, s','control.align_export_seconds',alSlide(s,'seconds',o.seconds,0.1))
   +'<h3 class="al-h">Whose frame? '+hintBtn('control.align_export_frame')+'</h3>'+alRadios(['alFrame','the photo that keeps its frame'],o.frame,Object.entries(AL_FRAMES).map(([k,x])=>[k,x.t,x.d]),'control.align_export_frame')+alField(s,'name','name','control.align_export_name',alText(o.name,'named for you'));}
 if(s.name==='finish'){const o=alKnobsOf(s);return alField(s,'field','field, px','control.align_finish_field',alText(o.field,'0',true))+'<p class="muted small">0 is the fit alone. A field bends Before by a few px where the joints ask for it; the two wall pairs took 200. It stays ungraded until a second look.</p>'+alField(s,'win45','4:5 window','control.align_finish_win45',alText(o.win45,'the largest real one'),true)+alField(s,'name','name','control.align_finish_name',alText(o.name,'named for you'));}
 if(s.name==='measure'){const cs=v.align.completed;return cs.length?alField(s,'name','export','control.align_measure_name',alSelect(alVal(s,'name'),cs.map(c=>[c.name,c.name])),true)+alField(s,'strip','strip, px','control.align_measure_strip',alText(alVal(s,'strip'),'96',true))+'<p class="muted small">Joints that slope need a shorter strip: 32 on wall_2.</p>':'';}
 return s.name==='import_fixture'?'':null;}
function alSlide(s,key,val,step){const [lo,hi]=s.knobs.find(k=>k.key===key).range;return at=>'<span class="slide"><input type="range" data-als="'+s.name+'.'+key+'" min="'+lo+'" max="'+hi+'" step="'+step+'" value="'+esc(val)+'" tabindex="-1" aria-label="'+esc(key)+'"><input'+at+' inputmode="decimal" value="'+esc(val)+'"></span>';}
function alTuneFold(v,fold){const m=alMode(v),n=alTuneChanges(v,m),set=AL_TUNE.filter(([k])=>alTuneNow(v,m,k)!=null).length;
 return '<details class="more al-tune" data-fold="'+fold+'"'+(S.fold[fold]?' open':'')+'><summary data-hint="control.align_tune_fold">fine-tune by hand'+(n?', <b>'+n+' changed</b>':set?', '+set+' set':'')+'</summary>'
  +AL_TUNE.map(([k,t,hint,mul,unit,step,dig])=>{const now=alTuneNow(v,m,k),val=now??alTuneRest(v,m,k),[lo,hi]=alTuneRange(v,m,k),show=(x)=>+(x*mul).toFixed(dig+1);
   return '<div class="knob al-knob al-t"><span class="key'+((k in alTuneOf(v,m))&&(alTuneOf(v,m)[k]??null)!==(alTuneSaved(v,m)[k]??null)?' changed':'')+'"><label for="alT_'+k+'" data-hint="'+hint+'">'+esc(t)+'</label>'+hintBtn(hint)+'</span><span class="slide"><input type="range" data-tune="'+k+'" min="'+show(lo)+'" max="'+show(hi)+'" step="'+step+'" value="'+show(val)+'" data-hint="'+hint+'" aria-label="'+esc(t)+'" tabindex="-1"><span class="al-num"><input id="alT_'+k+'" data-tune-n="'+k+'" value="'+(+(val*mul).toFixed(dig))+'" inputmode="decimal" data-hint="'+hint+'" autocomplete="off"><span class="unit">'+unit+'</span></span></span></div>';}).join('')
  +'<div class="al-acts"><button class="btn" id="alTuneReset" data-hint="control.align_tune_reset"'+(set||n?'':' disabled')+'>reset all</button><span class="muted small">Double-click a slider to reset it. It applies when you line them up again.</span></div></details>';}
// a setting of the export also changes the two pictures that stand for the clip before one is saved
function alSet(){renderInspector();if(S.stage==='render'&&!alPlain(S.view).length)renderPanel();renderNext();}
function alWireSettings(s){const v=S.view,ins=$('#inspector'),m=alMode(v);
 ins.querySelectorAll('[data-alr]').forEach(r=>{r.onchange=()=>{if(r.dataset.alr==='alMode')alPickMode(r.value);else alKeep(s.name,'frame',r.value);};});
 const put=(path,raw)=>{const [st,key]=path.split('.'),k=stageOf(st).knobs.find(x=>x.key===key);let x=raw;if(k.type==='int'||k.type==='float'){x=raw.trim()===''?k.default:Number(raw);if(!Number.isFinite(x)){alBad(ins.querySelector('[data-alk="'+path+'"]'),'This takes a number.');return;}if(k.type==='int')x=Math.round(x);}else if(typeof x==='string')x=x.trim();setMsg('');alKeep(st,key,x);};
 ins.querySelectorAll('[data-alk]').forEach(f=>{f.onchange=()=>put(f.dataset.alk,f.value);});
 ins.querySelectorAll('[data-als]').forEach(r=>{const n=ins.querySelector('[data-alk="'+r.dataset.als+'"]');r.oninput=()=>{n.value=r.value;};r.onchange=()=>put(r.dataset.als,r.value);});
 // a slider moves the photo as you drag it; the bar and the count follow when you let go
 const T=Object.fromEntries(AL_TUNE.map(t=>[t[0],t])),set=(k,x)=>{alTuneOf(v,m)[k]=x==null?null:(k==='exposure'?Math.round(x):+(x/T[k][3]).toFixed(6));};
 const done=()=>sqPost(()=>{const kept=workSync();renderInspector();renderNext();if($('#cmpStack'))showFrame();return kept;});
 ins.querySelectorAll('[data-tune]').forEach(r=>{const k=r.dataset.tune,n=ins.querySelector('[data-tune-n="'+k+'"]');r.oninput=()=>{n.value=r.value;set(k,+r.value);if($('#cmpStack'))showFrame();};r.onchange=()=>{set(k,+r.value);done();};r.ondblclick=()=>{set(k,null);done();};});
 ins.querySelectorAll('[data-tune-n]').forEach(n=>{n.onchange=()=>{const k=n.dataset.tuneN,raw=n.value.trim(),x=Number(raw);const [lo,hi]=alTuneRange(v,m,k),mul=T[k][3];if(raw!==''&&!Number.isFinite(x)){alBad(n,T[k][1]+' takes a number.');return;}if(raw!==''&&(x<lo*mul-1e-9||x>hi*mul+1e-9)){alBad(n,T[k][1]+' goes from '+ +(lo*mul).toFixed(2)+' to '+ +(hi*mul).toFixed(2)+' '+T[k][4]+' in the '+AL_WORDS[m].fit+'.');return;}setMsg('');set(k,raw===''?null:x);done();};});
 // the field is the Tab stop: its up and down arrows step the value as the slider does, with Shift ten steps
 ins.querySelectorAll('[data-tune-n]').forEach(n=>{n.onkeydown=e=>{if(e.key!=='ArrowUp'&&e.key!=='ArrowDown')return;e.preventDefault();e.stopPropagation();const k=n.dataset.tuneN,[lo,hi]=alTuneRange(v,m,k),mul=T[k][3],x=(Number(n.value)||0)+(e.key==='ArrowUp'?1:-1)*T[k][5]*(e.shiftKey?10:1);const y=+Math.min(hi*mul,Math.max(lo*mul,x)).toFixed(2);n.value=y;ins.querySelector('[data-tune="'+k+'"]').value=y;set(k,y);renderNext();if($('#cmpStack'))showFrame();};});
 const rs=$('#alTuneReset');if(rs)rs.onclick=()=>{AL_TUNE.forEach(([k])=>{alTuneOf(v,m)[k]=null;});done();};}
function alPickMode(m){const v=S.view;alSt(v).mode=m;if(drawing())drawEnd();if(S.vw.align)S.vw.align.a='points';alDraw();}
// the numbers behind the ones the panel names: the tool's own diagnostics, each with what it can and cannot say
function alNumbers(s){const v=S.view;if(s.name==='align'||s.name==='review'){const m=alMode(v),run=v.align.modes[m];if(!alHeld(v,m))return '';const x=run.metrics,yes=b=>b==null?'—':b?'yes':'no';const p=run.params||{};
  return '<section><table class="al-diag">'+alRow('passes its bar',yes(x.passed),'','align.passed')+alRow('last polish',alNum(x.ecc_rho,3),'of 1','align.ecc_rho')+alRow('likeness around it',alNum(x.peripheral_ssim,3),'of 1','align.peripheral_ssim')+alRow('its drop at 3 px',alNum(x.sharpness,3),'of 1','align.sharpness')+alRow('no better place near',yes(x.local_max),'','align.local_max')+alRow('edges that meet',alNum(x.edge_overlap==null?null:100*x.edge_overlap,1),'%','align.edge_overlap')+alRow('light apart',alNum(x.luma_distance,3),'of 1','align.luma_distance')+alRow('smooth correction',x.residual?'used':'not used','','align.residual')+alRow('time',alNum(run.wall_s,1),'s','align.wall')
   +'</table></section><section><h3>What the run applied '+hintBtn('align.params')+'</h3><div class="data small">'+esc(AL_TUNE.map(([k,t,,mul,unit,,dig])=>t.toLowerCase()+' '+(p[k]==null?'—':+(p[k]*mul).toFixed(dig)+unit)).join(' · '))+'</div></section>';}
 if(s.name==='render'&&S.render&&S.render.stage==='render'){const r=S.render,d=r.decode||{},e=alExportRow(v,r.name)||{};return '<section><h3>The clip, decoded</h3><table class="al-diag">'+alRow('frames',alNum(d.frames),'','align.decode_frames')+alRow('size',(d.size||[]).join('×')||'—','px','align.decode_size')+alRow('rate',alNum(d.fps,2),'fps','align.decode_fps')+alRow('darkest frame',alNum(d.darkest_mean,1),'of 255','align.decode_darkest')+alRow('whose frame',e.frame==='after'?'After':'Before','','align.export_frame')+'</table></section>';}
 if(s.name==='finish'){const c=alDone(v);if(!c)return '';const d=alClips(v,c);return '<section><h3>The clips, decoded '+hintBtn('align.decode_frames')+'</h3>'+(d?'<table class="al-diag al-clips"><tr><th>view</th><th class="num">frames</th><th class="num">size</th><th class="num">darkest</th></tr>'+d.map(q=>'<tr><td>'+esc((c.views.find(x=>x.key===q.view)||{}).label||q.view)+'</td><td class="num">'+(q.frames?alNum(q.frames):chip('does not open','bad','align.clip_broken'))+'</td><td class="num">'+esc((q.size||[]).join('×')||'—')+'</td><td class="num">'+alNum(q.darkest_mean,0)+'</td></tr>').join('')+'</table>':'<p class="muted small">Counting the frames of the three clips; about 13 s the first time.</p>')+'</section>';}
 return '';}
// the decode of a completed export's three clips takes about 13 s the first time, so it arrives after the panel
const AL_CLIPS=new Map();
function alClips(v,c){const k=v.job.id+'/'+c.name+'/'+c.md5_mp4;if(!AL_CLIPS.has(k)){AL_CLIPS.set(k,null);api('/api/jobs/'+encodeURIComponent(v.job.id)+'/render/full/'+encodeURIComponent(c.name)).then(r=>{AL_CLIPS.set(k,r.clips);if(S.stage==='finish'&&S.view&&S.view.job.id===v.job.id&&!typing($('#inspector')))renderInspector();}).catch(()=>AL_CLIPS.delete(k));}return AL_CLIPS.get(k);}

// ------------------------------------------------------------------ the runs and the downloads
function alLines(v,m){const n=alTuneChanges(v,m),held=alHeld(v,m);return {id:'runStage',hint:m==='surface'?'control.align_surface':m==='loose'?'control.align_loose':'control.align_run',off:m==='surface'&&!alSubject(v)?'draw the subject\'s outline first':'',
 label:held?({reshot:'line them up again',loose:'run the loose match again',surface:'run the surface fit again'})[m]+(n?' with '+count(n,'change'):''):({reshot:'line them up',loose:'try the loose match',surface:'try the surface fit'})[m],run:()=>alStart(m,n&&held&&['review','render'].includes(S.stage)?S.stage:'align')};}
function alTry(v,m,label){return Object.assign(alLines(v,m),{id:({loose:'tryLoose',surface:'trySurface',reshot:'tryStrict'})[m],run:()=>{alTuneClear(v,m);return alStart(m);}},label?{label}:{});}
// "undo" of the bar: each value goes back to the run on screen, here and in the job's folder, or a reload would bring it back
function alTuneUndo(v,m){const t=alTuneOf(v,m),was=alTuneSaved(v,m);Object.keys(t).forEach(k=>{t[k]=was[k]??null;});alDraw();return workSync(v);}
function alTuneClear(v,m){alSt(v).tune[m]={};AL_TUNE.forEach(([k])=>{alSt(v).tune[m][k]=null;});}
// the surface fit from anywhere: with an outline it runs, without one it opens the drawing first
function alSurface(v){return alSubject(v)?alTry(v,'surface'):{id:'trySurface',label:'try the surface fit…',hint:'control.align_draw_subject',off:alBefore(v)?'':AL_NO_PIC,run:()=>{alPickMode('surface');alDrawSubject();}};}
function alSaveAll(files){files.filter(Boolean).forEach(([url,name],i)=>setTimeout(()=>{const a=document.createElement('a');a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();},i*250));setMsg(count(files.length,'file is','files are')+' on the way to your downloads folder.','ok');}
// the two photos on the frame the export's settings name: a saved clip of that frame holds them; the alignment's own stand on
// Before's, and the button says so when that is not the frame you chose (the critique's defect 2)
const AL_PAIR={after:['before_aligned.png','after.png'],before:['before.jpg','after_aligned.jpg']};
function alPhotosAct(v,m,o){const r=v.align.modes[m],on=(o||{}).frame||'before',e=o&&alMade(v,Object.assign({},o,{mode:m}),['mode','frame']),got=e&&AL_PAIR[on].map(n=>e.files.find(f=>f.name===n)),seq=v.job.seq;
 const files=got&&got.every(Boolean)?got.map((f,i)=>[f.url,seq+(i?'_after.':'_before.')+f.name.split('.').pop()]):[[r.stills.before,seq+'_before.jpg'],[r.stills.after,seq+'_after.jpg']];
 return {id:'savePhotos',label:'save the photos'+(on==='after'&&!(got&&got.every(Boolean))?' on Before\'s frame':''),hint:'control.align_save_photos',run:()=>alSaveAll(files)};}
function alSaveClip(v,e,f,label){return {id:'downloadClip',label:label||'download the clip',hint:'control.align_save_clip',run:()=>alSaveAll([[f.url,v.job.seq+'_'+e.name+'.mp4']])};}
function alFree(base,taken){return taken.includes(base)?freeName(base,taken):base;}
// the press of each step, for the bar and for a rerun from the graph: the settings the inspector shows and the next free name
const AL_RUN={render:()=>startRun('render',alKnobsOf(stageOf('render'))),finish:()=>alRunFinish(),measure:()=>alPost('measure',alKnobsOf(stageOf('measure')))};
function alActs(s){const v=S.view;if(s.name==='align'){const m=alMode(v),r=v.align.modes[m];return r&&!r.metrics&&r.chip==='refused'&&!alTuneChanges(v,m)&&m!=='surface'||m==='surface'&&!alHeld(v,m)?[]:[alLines(v,m)];}
 if(s.name==='render'){const made=alMade(v,alKnobsOf(stageOf('render')));return [{id:'runStage',label:made?'save another':'save the clip',hint:'control.align_export_run',off:!alHeld(v,alVal(s,'mode'))?'line up the photos first':made&&!alVal(s,'name')?'this clip is saved already: change a setting for another one':'',run:AL_RUN.render}];}
 if(s.name==='finish')return [{id:'runStage',label:v.align.completed.length?'make another':'fill in the frame',hint:'control.align_finish_run',off:alHeld(v,'surface')?'':'it needs a surface fit first',run:AL_RUN.finish}];
 if(s.name==='measure')return [{id:'runStage',label:s.latest?'measure again':'measure the joints',hint:'control.align_measure_run',off:v.align.completed.length?'':'it reads a completed export',run:AL_RUN.measure}];
 if(s.name==='import_fixture')return v.job.fixture||v.align.fixture?[]:[{id:'runStage',label:'copy into fixtures',hint:'control.align_fixture_run',run:alRunFixture}];
 return [];}
function alPost(name,knobs){const v=S.view;return postRun(name,knobs,()=>{delete knobState(v,stageOf(name)).name;});}
function alRunFinish(){const v=S.view,k=alKnobsOf(stageOf('finish'));if(!k.name){const base='field'+String(k.field).replace('.','p');const free=alFree(base,v.align.completed.map(c=>c.name.replace(/^finish_/,'')));if(free!==base)k.name=free;}alSt(v).done=null;return alPost('finish',k);}
function alRunFixture(){const v=S.view,s=stageOf('import_fixture'),name=(($('#alFxName')||{}).value||knobState(v,s).name||'').trim();const f=()=>$('#alFxName')||(goStage('import_fixture','#alFxName'),$('#alFxName'));if(!name){alBad(f(),'Name the pair first, as match_6.');return null;}
 // the name's own refusal stands under the field, whole; the bar would cut it
 return postRun('import_fixture',{name},null,e=>alBad(f(),plainReason(e.message)));}
function alRunKnobs(name){return name==='align'?alKnobs(S.view,alMode(S.view)):null;}
// Both exports read the last finished fit of their match, so a fine-tune value that no run holds yet is not in them. The graph
// asks about it (backlog T177), as the bar does. A completed export takes no value set by hand, so it has no press to bring it in.
function alGraphWaits(name){if(name!=='render'&&name!=='finish')return null;const v=S.view,m=name==='finish'?'surface':alVal(stageOf('render'),'mode'),n=alTuneChanges(v,m);if(!n)return null;
 return {say:count(n,'fine-tune change waits','fine-tune changes wait')+' for a run, and '+(name==='finish'?'a completed export takes none':'a clip repeats the last run')+'.',act:name==='finish'?null:Object.assign(alLines(v,m),{run:()=>alStart(m,'render')})};}

// ------------------------------------------------------------------ the next bar's rows
// The row is a function of the job view and of the facts below, which are the page's own: the match in use, the values not
// run yet, the clip the export's settings describe. What you answered with "go on" is kept by the md5 of the fitted photo, so
// a run that gives the same photo does not ask again.
// On the export the match is the one its settings name.
function alFactsOf(v,stage){const r=stageIn(v,'render'),same=S.view===v&&r,exp=same?alKnobsOf(r):null,m=stage==='render'&&exp&&alHeld(v,exp.mode)?exp.mode:alMode(v);return {m,changes:alTuneChanges(v,m),exp,meas:same?alVal(stageIn(v,'measure'),'name'):null,moved:alSt(v).moved===alEdgeKey(v)};}
function alNext(v,p){alSettle(v);return alNextRow(v,Object.assign({},p,alFactsOf(v,p.stage)));}
function alGo(stage,label,hint){return {id:'goThere',label,hint,run:()=>goStage(stage)};}
function alCompareAct(v,key,label){return {id:'nextCompare',label:label||'compare them',hint:'control.align_compare',run:()=>{if(key)goOn(key);S.vw.review=alSeed('review');if(S.stage==='review')renderViewer();else selectStage('review');}};}
// the clip that already holds what the export's settings ask for (or the ones of them that `keys` names), made from the fit on
// screen; on After's frame no light is matched, so the light of the run does not count there. Of two such clips `first` names
// the one on the picture, else the newest counts.
function alMade(v,o,keys,first){if(!o)return null;const r=v.align.modes[o.mode],same=e=>e.params&&r&&r.params&&['dx','dy','rot','scale','kh','kv'].concat(e.frame==='after'?[]:['exposure']).every(k=>e.params[k]===r.params[k]);
 const got=v.align.exports.filter(e=>(keys||['mode','style','aspect','seconds','frame']).every(k=>String(e[k])===String(o[k]))&&same(e)).sort((a,b)=>a.mtime<b.mtime?1:-1);return got.find(e=>e.name===first)||got[0]||null;}
function alClipWords(o){return AL_STYLES[o.style]+', '+(o.aspect==='original'?'the photo\'s own shape':o.aspect)+', '+(+o.seconds)+' s, on '+(o.frame==='after'?'After':'Before')+'\'s frame.';}
// "Do they match?" has a no: the ways on that this fit leaves open, amber on the first (the critique of 2026-12-26, finding 4)
function alNoMatch(v){const m=alMode(v),A=v.align,ways=[];
 if(m!=='loose')ways.push(alHeld(v,'loose')?{id:'seeLoose',label:'look at the loose match',hint:'control.align_result',run:()=>{S.ask=null;alPickMode('loose');}}:alTry(v,'loose'));
 ways.push(m==='surface'?{id:'drawSubject',label:'draw the outline again',hint:'control.align_draw_subject',run:()=>{S.ask=null;alDrawSubject();}}:Object.assign(alSurface(v),alSubject(v)?{}:{run:()=>{S.ask=null;alPickMode('surface');alDrawSubject();}}));
 ways.push({id:'byHand',label:'fine-tune by hand',hint:'control.align_tune_fold',run:alByHand});
 return {key:'al:no',stage:'review',most:4,say:'They do not match.',why:'Another way may hold better; this one stays.',act:ways[0],also:ways.slice(1).concat([Object.assign(dropAsk(),{label:'back'})])};}
function alByHand(){S.ask=null;S.fold.settings=S.fold.tuneReview=true;renderInspector();const f=$('#alT_dx');if(f){f.scrollIntoView({block:'nearest'});focusQuiet(f);}}
function alNoMatchAct(v){return {id:'noMatch',label:'they do not match…',hint:'control.align_no_match',must:true,run:()=>{S.ask=alNoMatch(v);}};}
function alNextRow(v,p){const A=v.align,m=p.m,run=A.modes[m],held=alHeld(v,m),sum=A.inliers[m],W=AL_WORDS[m];
 const busy=runningRow(v);if(busy){if(busy.stage==='render')busy.say=busy.say.replace('Rendering','Saving the clip');if(busy.stage==='measure')busy.say=busy.say.replace('Measuring','Measuring the joints');return busy;}
 const own=alOwnRow(v,p);if(own)return own;
 const bad=alBadRow(v,p);if(bad)return bad;
 // the same photo twice lines up perfectly and shows nothing
 const twin=alInput(v,'A').sha256&&alInput(v,'A').sha256===alInput(v,'B').sha256;
 if(twin&&!p.goneOn.includes('twin'))return {key:'twin',stage:'align',bad:true,say:'Before and After are the same photo.',why:'They would line up perfectly, and the clip would show nothing.',act:alOther(),also:[{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn('twin')}]};
 if(!held){
  if(m==='surface')return alSubject(v)?{key:'al:surface',stage:'align',say:'Fit on the subject\'s surface.',why:'It reads the joints, cracks and seams inside your outline. About 25 s on a large photo.',act:alTry(v,'surface')}
   :!alBefore(v)?{key:'al:nopic',stage:'align',say:'Line them up once first.',why:'The browser shows no HEIC or RAW photo; an alignment, even a poor one, makes the picture you draw on.',act:alTry(v,'reshot','line them up')}
   :{key:'al:outline',stage:'align',say:'Draw round the subject first.',why:'The surface fit reads only what is inside your outline, on the before photo.',act:{id:'drawSubject',label:'draw the outline',hint:'control.align_draw_subject',off:alBefore(v)?'':AL_NO_PIC,run:alDrawSubject}};
  return {key:'al:first:'+m,stage:'align',say:m==='loose'?'Line them up as similar photos.':'Line up the two photos.',why:'After is moved onto Before. About 5 s, half a minute for a hard pair; your photos stay as they are.',act:Object.assign(alLines(v,m),{off:''}),also:edOn()?[]:[settingsAct('align')]};}
 const x=run.metrics,at=m+(/m=(\w+)/.exec(run.stills.after||'')||[])[1],here=p.stage==='align'||p.stage==='review',photos=()=>alPhotosAct(v,m,p.exp);
 if(m==='surface'&&run.outline_moved&&here&&!p.goneOn.includes('moved:'+at))return {key:'moved:'+at,stage:'align',say:'The outline has changed since this fit.',why:'The fit and its clips keep the outline they ran with.',act:alLines(v,m),also:[{id:'goOn',label:'keep this fit',hint:'control.next_go_on',must:true,run:()=>goOn('moved:'+at)}]};
 // on the export too: the clip would be made with the values of the run before it (the critique's defect 5)
 if(p.changes&&(here||p.stage==='render'))return {key:'tune:'+m+p.stage,stage:p.stage,say:count(p.changes,'change waits','changes wait')+' for a run.',why:p.stage==='render'?'A clip repeats the last run; your change is not in it yet.':'The picture shows a move, a turn and the size at once; lean and light show after the run.',act:alLines(v,m),also:[{id:'tuneUndo',label:'undo',hint:'control.align_tune_undo',must:true,run:()=>alTuneUndo(v,m)}]};
 const seen=k=>p.goneOn.includes(k);
 if(x.passed===false&&!seen('bar:'+at)){const loose=m==='reshot'&&!A.modes.loose?alTry(v,'loose'):null,surf=m!=='surface'?alSurface(v):{id:'drawSubject',label:'draw it again',hint:'control.align_draw_subject',run:alDrawSubject},look=alCompareAct(v,'bar:'+at);
  return {key:'bar:'+at,stage:'align',bad:true,say:'The '+W.fit+' is below its bar.',why:m==='surface'?'Too few of the windows kept out of the fit agree with it.':'It may still look right; a wider match may hold better.',act:loose||look,also:[surf].concat(loose?[look]:[])};}
 const ek='edges:'+at+':'+((alSubject(v)||{}).at||'');
 if(sum&&sum.chip&&m!=='surface'&&!seen(ek)&&here){const e=alEdges(v),st=alSt(v),q=e.find(z=>z.w===st.side)||e[0];
  const look={id:'nextEdge',label:'check its edges',hint:'control.align_edge',run:()=>{alToEdge(q?q.p:50);}};
  const other=e.find(z=>z!==q)||q,away=Object.assign({},look,{label:other?'its '+other.w+' edge':'put the line on it',run:()=>{if(other)st.side=other.w;alToEdge(other?other.p:50);}});
  // "the edges hold" is your word on it, so it is the amber one only once you moved the line yourself
  const hold={id:'edgesHold',label:'the edges hold',hint:'control.align_edges_hold',must:true,run:()=>goOn(ek)},on=p.stage==='review';
  return {key:ek,stage:'align',bad:true,most:4,say:sum.inside?'Only '+sum.inside+' of '+sum.points+' points sit on the subject.':'No point of the fit sits on the subject.',why:on&&!p.moved?'Drag the line over its edges: a jump there is a shift the fit did not see.':alEdgeWords(v),
   act:on?(p.moved?hold:away):look,also:(on?[p.moved?away:hold]:[]).concat([Object.assign(alSurface(v),{must:true})])};}
 const made=alMade(v,p.exp,null,(p.clip||{}).name),any=A.exports.length>0;
 const other=p.stage==='render'&&alOtherRow(v,p,made);if(other)return other;
 if(p.stage==='render'){const clip=made&&made.files.find(f=>f.kind==='clip');
  return clip?{key:'al:made:'+made.name,stage:'render',say:'The clip is ready.',tail:made.name,why:'Change a setting to save another one beside it.',act:alSaveClip(v,made,clip),also:[alActs(stageIn(v,'render'))[0],photos()]}
   :{key:'al:save',stage:'render',say:any?'Save this one too.':'Save the clip.',why:p.exp?alClipWords(p.exp):'',act:alActs(stageIn(v,'render'))[0],also:[photos()]};}
 // a surface fit goes on to the whole frame of After, its missing part filled in; the plain clip stays beside it
 const save=alGo('render',any?'save another clip…':'save the clip…','control.align_open_export');
 if(m==='surface'&&(p.stage==='review'||!p.stage&&A.completed.length))return A.completed.length?{key:'al:done',stage:'finish',say:'The completed export is ready.',why:'Before on the whole frame of After, with its missing part filled in.',act:Object.assign(alGo('finish','look at it…','control.align_open_finish'),{id:'goFinish'}),also:[save,alNoMatchAct(v)]}
  :{key:'al:finish',stage:'review',say:'Fill in the frame, or save the clip.',why:'After keeps its whole frame; what Before lacks is filled in.',act:Object.assign(alGo('finish','fill in the frame…','control.align_open_finish'),{id:'goFinish'}),also:[save,alNoMatchAct(v)]};
 if(p.stage==='review'||(!p.stage&&any))return {key:any?'al:saved':'al:export',stage:any&&!p.stage?'render':'review',say:any?'Saved: '+count(A.exports.length,'clip')+'.':sum&&sum.narrow?'Does the rest of the picture match too?':'Do they match? Save the clip.',why:any?'Another shape, length or change goes beside '+(A.exports.length>1?'them':'it')+'.':sum&&sum.narrow?'The points span '+alPct(sum.spread)+' % of it: check other edges.':'Drag the line over the edges that should not move.',act:save,also:[photos(),alNoMatchAct(v)]};
 // a fit whose points sit in one part of the picture speaks for that part (STUDIO.md section 14; views/align.py SPREAD_FLOOR)
 if(sum&&sum.narrow)return {key:'al:narrow:'+at,stage:'align',say:'It passed its bar on points in one part of the picture.',why:'They span '+alPct(sum.spread)+' % of it: drag the line over the edges elsewhere.',act:alCompareAct(v,null,'check the rest'),also:alSubject(v)||!alBefore(v)?[]:[{id:'drawSubject',label:'draw the outline',hint:'control.align_draw_subject',run:alDrawSubject}]};
 return {key:'al:ok:'+at,stage:'align',say:'They line up.',tail:x.confidence+' of 100',why:'Drag the line between the two photos and look at the edges that should not move.',act:alCompareAct(v),also:[]};}
// A clip on the picture that the settings beside it do not describe: the bar speaks of that clip and gives its file (ruling 4 of
// the fix round; the second drive's A1, where "download the clip" gave the newest one). While a change of the export waits the
// settings come first: they are saved, or a clip holds them already and is one press away.
function alOtherRow(v,p,made){const at=p.clip&&v.align.exports.find(e=>e.name===p.clip.name),file=at&&at.files.find(f=>f.kind==='clip'),waits=workWaits(v,'render');if(!file||at===made||!made&&(waits||!p.other))return null;
 const get=alSaveClip(v,at,file),goes=!waits&&p.other&&p.other.goes,see={id:'seeMade',label:'look at it',hint:'control.align_clip',run:()=>{stopPlay();S.cand={kind:'full',name:made.name};S.frame=0;S.render=null;S.sig=null;return openJob(S.jid,true);}};
 return {key:'al:other:'+at.name+(waits?'+':''),stage:'render',quiet:true,say:'You look at '+at.name+'.',why:waits?'A clip with the settings on the right is saved already: '+made.name+'.':goes?'The settings on the right '+(made?'belong to '+made.name+'.':'are not the ones it was made with.'):'It was made from another fit of the two photos.',
  act:waits?see:goes?goFromAct():get,also:[waits||goes?get:null,!waits&&!goes?alActs(stageIn(v,'render'))[0]:null].filter(Boolean)};}
const AL_CUT_SAY='This view cuts a box you marked to keep: another view, or a 4:5 window of your own, may hold it.';
const AL_SHORT=32;  // the strip that reads joints which slope (registry/align.py, the knob `strip`)
// the rows of a stage that stands beside the main way: the copy into fixtures, the completed export, its measure, the second look
function alOwnRow(v,p){const A=v.align,c=alDone(v),s=stageIn(v,p.stage||''),last=lastRun(s);
 if(!s||!['import_fixture','finish','measure','skeptic'].includes(s.name))return null;const act=alActs(s)[0];
 if(last&&['failed','lost','refused'].includes(last.state)&&!p.goneOn.includes('fail:'+last.id))return {key:'fail:'+last.id,stage:s.name,bad:true,say:RUN_NOUN[s.name]+(last.state==='lost'?' was cut short.':' stopped.'),why:plainReason(last.reason)||'The log holds no reason.',act:Object.assign({},act,{label:'try again'}),also:[{id:'openLog',label:'read the log',hint:'control.next_log',run:()=>openFold(s.name,'record')},{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn('fail:'+last.id)}]};
 if(s.name==='import_fixture'){const f=A.fixture;if(v.job.fixture)return null;
  if(!f)return {key:'fx:name',stage:s.name,say:'Copy this pair into the catalogue.',why:'The photos go to fixtures/ under the name you give; a session writes their row.',act};
  return f.request?{key:'fx:done',stage:s.name,say:'The pair is in fixtures/ as '+f.name+'.',why:f.answered?'Its row is in the catalogue.':'A Claude session writes its row into the catalogue.',act:null,also:[]}:{key:'fx:ask',stage:s.name,say:'The catalogue\'s row was not asked for.',why:'The photos are copied; the request was not written.',act:{id:'fxAsk',label:'write the request',hint:'control.align_fixture_request',run:alAskRow}};}
 if(!alHeld(v,'surface')&&!c)return {key:'fin:none',stage:s.name,say:'A completed export needs a surface fit.',why:'It is for a subject painted over: the fit rests on the relief inside your outline.',act:alSurface(v)};
 const open=lookOpen(v),ask=lookAct(v,'ask for a second look','control.align_skeptic',alAsk,'#alSkBrief');
 if(!c)return s.name==='finish'?{key:'fin:first',stage:'finish',say:'Fill in the frame.',why:'Before is warped onto After\'s whole frame; the part it never showed is made up and marked. About 25 s.',act}:{key:'fin:make',stage:s.name,say:'Make a completed export first.',why:'The measure and the second look read one.',act:Object.assign(alGo('finish','fill in the frame…','control.align_open_finish'),{id:'goFinish'})};
 if(s.name==='measure'){const c=A.completed.find(q=>q.name===p.meas)||alDone(v),got=c.measures.length,z=got?c.measures[got-1]:null;
  // a direction without a joint reads nothing, and joints that slope need a shorter strip (the critique of 2026-12-26, 8)
  const none=z&&['upright','level'].filter((w,i)=>!z.joints[i]);if(none&&none.length)return {key:'fin:nojoint:'+c.name+got,stage:'measure',bad:true,say:'No '+none.join(' and no ')+' joints found on '+c.name+'.',why:z.strip_px>AL_SHORT?'Joints that slope need a shorter strip: '+AL_SHORT+' px found 58 and 145 on wall_2.':'Another strip length may find them, or the outline holds none.',act:z.strip_px>AL_SHORT?{id:'shortStrip',label:'measure with a strip of '+AL_SHORT+' px',hint:'control.align_measure_strip',run:()=>alPost('measure',{name:c.name,strip:AL_SHORT})}:Object.assign(alGo('finish','look at the export…','control.align_open_finish'),{id:'goFinish'})};
  return {key:'fin:measure:'+c.name+got,stage:'measure',say:got?'The joints of '+c.name+' are measured.':'Measure the joints of '+c.name+'.',why:got?(c.ungraded?'It read the joints the field was made from: ask for a second look.':'Compare it with another export, or go back to the picture.'):'It says how far the joints sit apart, and what it reads of a shift it is given.',act:got?(c.ungraded&&!open?ask:Object.assign(alGo('finish','look at the export…','control.align_open_finish'),{id:'goFinish'})):act};}
 if(open)return lookRow(v,p,open,[]);
 const w=alViewOf(c,alSt(v).view),clip=w.clip&&c.files.find(f=>f.name===w.clip.name),get=clip?Object.assign(alSaveClip(v,c,clip,'download this clip'),{id:'downloadClip'}):null,meas=Object.assign(alGo('measure','measure the joints…','control.align_measure_run'),{id:'goMeasure'});
 if(s.name==='skeptic')return c.verdict&&!A.completed.some(q=>q.ungraded)?{key:'sk:'+c.name+c.verdict.verdict,stage:s.name,say:'The second look says '+c.verdict.verdict+'.',why:c.verdict.note||'Its answer lists what it saw.',act:Object.assign(alGo('finish','look at the export…','control.align_open_finish'),{id:'goFinish'})}
  :{key:'sk:ask',stage:s.name,say:'Ask for a second look.',why:(lookOff(v)?'A Claude session':'Claude')+' compares the exports by a method of its own and gives each a verdict.',act:{id:'nextAsk',label:lookLabel(v),hint:lookHint(v,'control.align_skeptic'),run:alAsk}};
 const cuts=alCuts(v,w).length>0;
 if(c.verdict&&c.verdict.verdict==='NOT READY')return {key:'fin:no:'+c.name,stage:'finish',bad:true,say:'The second look found faults in '+c.name+'.',why:c.verdict.note||'Its answer lists them.',act:!edOn()?settingsAct('finish','change the settings'):propsOpen(v).length?cardsAct('see what to change'):lookAct(v,'ask what to change','control.align_skeptic',alAsk,'#alSkBrief'),also:[act].concat(get?[Object.assign(get,{label:'download it anyway',must:true})]:[])};
 if(c.ungraded)return {key:'fin:ungraded:'+c.name,stage:'finish',say:'The field on '+c.name+' has no grade yet.',why:cuts?AL_CUT_SAY:'The measure shares the fit\'s method; a second look does not.',act:ask,also:[get,act,meas]};
 return {key:'fin:ready:'+c.name+w.key,stage:'finish',say:c.name+' is ready.',tail:w.label,bad:cuts,why:cuts?AL_CUT_SAY:c.verdict?'The second look says '+c.verdict.verdict+'.':'The fit alone, no field on top.',act:get,also:[act,meas]};}
// A run that left nothing. The tool's refusal of a pair is an answer, and each has a way on: the other match, the surface,
// or a transition, which asks for no shared detail.
function alBadRow(v,p){const s=stageIn(v,'align'),e=stageIn(v,'render'),la=lastRun(s),le=lastRun(e),newer=le&&(!la||le.started>la.started),st=newer?e:s,last=newer?le:la;
 if(!last||!['failed','lost','refused'].includes(last.state))return null;const key='fail:'+last.id;if(p.goneOn.includes(key))return null;
 const A=v.align,mode=(st.latest_knobs||{}).mode||'reshot',word=st.last_attempt?String(st.last_attempt).split(':')[0]:st.state,any=AL_MODES.filter(m=>alHeld(v,m)),log={id:'openLog',label:'read the log',hint:'control.next_log',run:()=>openFold(st.name,'record')};
 const keep=any.length?{id:'goOn',label:'keep the '+AL_WORDS[any.includes(alMode(v))?alMode(v):any[0]].fit,hint:'control.next_go_on',must:true,run:()=>{goOn(key);if(!alHeld(v,alMode(v)))alSt(v).mode=any[0];alDraw();}}:null;
 const base={key,stage:st.name,bad:true};
 if(newer)return Object.assign(base,{say:last.state==='lost'?'The clip was cut short.':'The clip was not saved.',why:(last.state==='lost'?'The server stopped while it ran.':plainReason(last.reason)||'The log holds no reason.')+(p.changes?' '+count(p.changes,'change waits','changes wait')+' for a run first.':''),
  act:p.changes?alLines(v,p.m):Object.assign(alActs(st)[0],{label:'try again'}),also:[{id:'goOn',label:'go on',hint:'control.next_go_on',must:true,run:()=>goOn(key)},log]});
 if(last.state==='lost')return Object.assign(base,{say:'The alignment was cut short.',why:'The server stopped while it ran, and it left no result.',act:Object.assign(alLines(v,mode),{label:'run it again'}),also:[keep,log].filter(Boolean)});
 if(word!=='refused')return Object.assign(base,{say:'The alignment stopped.',why:plainReason(last.reason)||'The log holds no reason.',act:settingsAct('align','open the settings'),also:[Object.assign(alLines(v,mode),{label:'try again'}),keep||log]});
 if(mode==='surface')return Object.assign(base,{say:'The surface inside your outline gave no fit.',why:plainReason(last.reason),act:{id:'drawSubject',label:'draw it again',hint:'control.align_draw_subject',run:alDrawSubject},also:[keep||(A.modes.loose?null:alTry(v,'loose')),log].filter(Boolean)});
 if(mode==='reshot'&&!A.modes.loose)return Object.assign(base,{say:'They share too little detail. Try the loose match?',why:'The loose one takes photos that only resemble each other.',act:alTry(v,'loose'),also:[alSurface(v)].concat(keep?[keep]:[])});
 if(keep)return Object.assign(base,{say:'The '+AL_WORDS[mode].s+' match found too little detail.',why:'The '+AL_WORDS[any[0]].fit+' stands as it was.',act:Object.assign(keep,{must:false}),also:[alSurface(v)]});
 return Object.assign(base,{say:'These two photos do not line up.',why:'A transition turns one into the other without lining them up.',act:{id:'toTransition',label:'make a transition…',hint:'control.align_to_transition',run:alToTransition},also:[alSurface(v),Object.assign(alOther(),{must:true})]});}
function alOther(){return {id:'anotherPair',label:'try another pair',hint:'control.align_new_job',run:()=>{showHome(true);openAlignForm(true);}};}
async function alAskRow(){await api(jobUrl()+'/requests/import',{});await alReload();loadJobs();}
function alAsk(){return askLook({brief:fieldOr('#alSkBrief',''),candidates:checkedOr('.alSkc',S.view.align.completed.map(c=>c.name))});}
// a transition of these two photos, in a job beside this one (next.js takeWay)
function alToTransition(){return takeTechnique({flow:'pair',recipe:null});}

// ------------------------------------------------------------------ the form on the start screen
function alFormHTML(){return '<div id="alForm" class="newform" hidden><div class="field"><label class="label" for="alFixture">a pair from fixtures/</label><select id="alFixture" data-hint="control.align_pair"><option value="">two photos of your own</option></select></div>'
 +pickField('alA','before, the earlier photo','control.photo_before')+pickField('alB','after, the later photo','control.photo_after')
 +'<div class="field"><label class="label" for="alName">name <span class="muted">(empty takes the files\')</span></label><input id="alName" data-hint="control.align_job_name" autocomplete="off" spellcheck="false"></div>'
 +'<div class="acts"><button class="btn primary" id="alGo" data-hint="control.first_cut">make a first cut</button><button class="btn ghost" id="alOpen" data-hint="control.first_cut_open">only open it</button><button class="btn ghost" id="alCancel" data-hint="control.align_new_job">cancel</button></div><div id="alErr" class="formerr" role="alert"></div></div>';}
async function alFixtures(){const sel=$('#alFixture');if(!sel||sel.dataset.loaded)return;try{const fx=await api('/api/fixtures');sel.insertAdjacentHTML('beforeend',fx.map(f=>'<option value="'+esc(f.name)+'">'+esc(f.name+' · '+f.A.name+' → '+f.B.name)+'</option>').join(''));sel.dataset.loaded='1';}catch(e){$('#alErr').textContent=e.message;}}
function alFormSync(){document.querySelectorAll('#alForm .pickfield').forEach(x=>{x.hidden=!!$('#alFixture').value;});}
const AL_FIELDS={a:'#alA',b:'#alB',seq:'#alName',fixture:'#alFixture'};
function openAlignForm(empty){let f=$('#alForm');if(!f){$('#flowForms').insertAdjacentHTML('beforeend',alFormHTML());f=$('#alForm');['alA','alB'].forEach(id=>pickInto(id,[]));$('#alFixture').onchange=alFormSync;$('#alCancel').onclick=()=>closeForms(true);
  wireStart('#alGo','#alOpen',quiet=>{const fx=$('#alFixture').value,name=$('#alName').value.trim(),a=pickedPath('alA'),b=pickedPath('alB');if(!fx&&(!a||!b)){formErr($('#alErr'),a?'The after photo is not chosen yet.':'The before photo is not chosen yet.',a?'#alB':'#alA');return null;}const body=fx?{flow:'align',fixture:fx}:{flow:'align',a,b};if(name)body.seq=name;return makeJob($('#alErr'),body,fx?null:['align',[a,b]],AL_FIELDS,quiet);});}
 if(empty){['#alFixture','#alName'].forEach(q=>{$(q).value='';});['alA','alB'].forEach(id=>pickInto(id,[]));alFormSync();formErr($('#alErr'),'');}
 alFixtures();openForm('align',f,$('#alFixture').value?'#alFixture':'#alA [data-pick]');}

// ------------------------------------------------------------------ the wiring
// how each stage's viewer opens: After on the left of the line, Before on its right
const AL_SEED={align:{cmp:'single',a:'points',b:'before'},review:{cmp:'wipe',a:'after',b:'before'},finish:{cmp:'wipe',a:'after',b:'before'},render:{cmp:'single',a:'frame',b:'before'},skeptic:{cmp:'ab',a:'',b:''}};
function alSeed(h){return Object.assign({wipe:50,onion:50,ab:'A'},AL_SEED[h]);}
function alWire(){const v=S.view,p=$('#panel'),h=S.stage;wireCands(p);p.querySelectorAll('[data-show]').forEach(b=>b.onclick=()=>showInViewer(b.dataset.show,b.dataset.label));
 const hosts=['align','review','finish','skeptic'],w=$('#viewerWrap');
 // the stage's head stands in the side column, so the picture starts where the panel does
 const hd=p.querySelector(':scope > .head');if(hd){if(w&&hosts.includes(h))hd.remove();else hd.outerHTML=alHead(stageOf(h));}
 // the completed export's stage shows After alone until there is a Before to wipe it against, and the wipe from then on
 if(h==='finish'){const has=!!alDone(v);if(!S.vw.finish||S.vw.finish.has!==has)S.vw.finish=Object.assign(alSeed('finish'),has?{}:{cmp:'single',a:'whole'},{has});}
 if(!S.vw[h]&&(hosts.includes(h)||h==='render')){S.vw[h]=alSeed(h);if(h==='skeptic'){const ss=alLookSources(v);S.vw[h].a=(ss[0]||{}).id;S.vw[h].b=(ss[1]||{}).id;}}
 if(w&&hosts.includes(h))renderViewer();
 if(h==='render'){const mine=alPlain(v);if(S.cand&&!mine.some(c=>c.name===S.cand.name)){S.cand=null;S.render=null;}if(mine.length)showNewest(mine);}}
// the side column stands in the panel, and in the editor's right panel (editor.js): both take its handlers
function alOn(type,fn,capture){['#panel','#inspector'].forEach(q=>$(q).addEventListener(type,fn,capture));}
const AL_ACT={draw:()=>alDrawSubject(),keep:()=>alDrawKeep(),drop:b=>alDrop(b.dataset.id),corners:()=>alCorners(),mode:b=>alPickMode(b.dataset.modeOf),edge:b=>alToEdge(+b.dataset.p),
 view:b=>{alSt().view=b.dataset.viewOf;renderViewer();renderNext();},done:b=>{alSt().done=b.dataset.nameOf;renderViewer();renderInspector();renderNext();},fixture:()=>alRunFixture(),request:()=>alAskRow(),ask:()=>alAsk()};
const AL_SENDS=['drop','corners','fixture','request','ask'];  // the presses that wait for the server show "working…"
// a whole photo has another frame than the lined-up pair, so it is shown alone, and a compare mode goes back to the pair
const AL_ALONE=['points','whole'];
alOn('click',e=>{if(!S.view||!S.view.align||S.stage!=='review'||!e.target.closest('[data-cmp]'))return;const st=vstate();if(st.cmp!=='single'&&AL_ALONE.includes(st.a)){st.a='after';renderViewer();}});
alOn('change',e=>{if(!S.view||!S.view.align||S.stage!=='review'||e.target.id!=='srcA')return;const st=vstate();if(AL_ALONE.includes(st.a)&&st.cmp!=='single'){st.cmp='single';renderViewer();}});
alOn('click',e=>{const b=e.target.closest('[data-al]');if(!b||b.disabled)return;const act=()=>AL_ACT[b.dataset.al](b);const oops=x=>setMsg(x.message,'bad');
 if(AL_SENDS.includes(b.dataset.al))busy(b,async()=>act()).catch(oops);else{setMsg('');act();}});
// the line moved by your hand or by its keys, not put on an edge by the bar: your word on the edges is then the next step, for
// this match and this outline
function alEdgeKey(v){return alMode(v)+((alSubject(v)||{}).at||'');}
const alMoved=e=>{if(!S.view||!S.view.align||S.stage!=='review'||vstate().cmp!=='wipe')return;const st=alSt(),k=alEdgeKey(S.view);if(st.moved!==k){st.moved=k;renderNext();}};
alOn('pointerup',e=>{if(e.target.closest('#cmpStack')&&!drawing())alMoved(e);},true);
alOn('keydown',e=>{if(e.target.id==='wipeHandle'&&/^Arrow(Left|Right)$/.test(e.key))alMoved(e);if(e.target.id==='alCorners'&&e.key==='Enter'&&!e.shiftKey){e.preventDefault();const b=document.querySelector('[data-al="corners"]');if(b)busy(b,async()=>alCorners()).catch(x=>setMsg(x.message,'bad'));}},true);
// what lies over the picture: a box shows it, the slider beside it says how strongly
alOn('input',e=>{const t=e.target,o=S.view&&S.view.align&&alSt().ov;if(!o)return;if(t.dataset.op){o[t.dataset.op]=+t.value;applyCompare();}
 if(t.dataset.alk==='import_fixture.name')knobState(S.view,stageOf('import_fixture')).name=t.value;});
alOn('change',e=>{const t=e.target,o=S.view&&S.view.align&&alSt().ov;if(!o||!t.dataset.ov)return;o[t.dataset.ov]=t.checked;const st=vstate();
 // the overlay needs the photo it was measured on: the clip's frame gives way to the two photos
 if(t.checked&&t.dataset.ov==='real'&&!(srcOf(st.a)||{}).photo){st.a='after';st.b='before';st.cmp='wipe';}
 if(t.checked&&t.dataset.ov==='mask'&&!['after','before'].includes(st.a))st.a='after';
 renderViewer();});

// where a pair stands, in the words of the bar: the red first, then what is saved, then what holds
function alStands(v){const A=v.align,last=lastRun(stageIn(v,'align')),held=AL_MODES.filter(m=>alHeld(v,m)).map(m=>A.modes[m]),n=A.exports.length,k=A.completed.length;
 if(!held.length){const cut=last&&['failed','lost','refused'].includes(last.state)?Object.values(A.modes).filter(Boolean).map(r=>r.chip):[];return cut.length?(cut.includes('refused')?{t:'does not line up',c:'bad',k:'align.refused'}:{t:'the alignment stopped',c:'bad',k:'align.failed'}):{t:'not lined up yet',c:'',k:'align.not_tried'};}
 if(n||k)return {t:[n?count(n,'clip'):'',k?count(k,'completed export'):''].filter(Boolean).join(', '),c:'ok',k:'align.saved'};
 return held.some(r=>r.chip==='done')?{t:'lined up',c:'ok',k:'align.ready'}:{t:'below its bar',c:'bad',k:'align.below_the_bar'};}
Object.assign(flowEntry('align'),{
 stands:alStands,brief:s=>s.name==='render'?(alVal(s,'frame')==='after'?'After':'Before')+'\'s frame, '+(alVal(s,'aspect')==='original'?'the photo\'s shape':alVal(s,'aspect')):s.name==='align'?AL_WORDS[alMode(S.view)].s:'',
 panels:{import:alImport,import_fixture:alFixture,align:alAlign,review:alReview,render:alRender,finish:alFinish,measure:alMeasure,skeptic:alSkeptic},
 wire:alWire,sources:alSources,side:alSide,over:alOver,candList:alClipList,candActs:alClipOver,plots:alPlots,numbers:alNumbers,settings:alSettings,wireSettings:alWireSettings,runKnobs:alRunKnobs,
 newJob:openAlignForm,inputsWord:'photos',hosts:['align','review','render','finish'],axis:['render'],
 start:{order:0.5,title:'Line up a before and an after',takes:'two photos of one place, before and after',word:'before and after',paths:['alA','alB']},
 groups:[['Prepare',['import','align']],['Compare',['review']],['Save',['render','finish']],['Judge',['skeptic']]],
 // the wall stages wait for what they read, so a plain pair keeps the three groups of the core (ruling 50)
 shows:(v,n)=>n==='skeptic'?v.align.judge:n==='finish'?alHeld(v,'surface')||v.align.completed.length>0:n==='measure'?v.align.completed.length>0:true,
 next:alNext,acts:alActs,baseName:k=>(AL_WORDS[k.mode].s+'_'+k.style+'_'+k.aspect).replace(/:/g,'x'),
 graph:{hosts:['align','render'],again:AL_RUN,waits:alGraphWaits,cost:{align:'The result of the match you picked is replaced',render:'A new clip under the next free name',finish:'A new completed export under the next free name',measure:'A new measure of the export the inspector names',import_fixture:'The two photos are copied into fixtures/'}}});
