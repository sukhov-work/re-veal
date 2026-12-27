// marks.js: painting on the photos (2026-12-27; the design note's section 8). A mode of the editor: its own pictures lie over
// the viewer's, since a mark is counted in the pixels of the whole photo and the viewer shows canvases and crops. #mkWrap
// (index.html) holds the tools, one line that answers each stroke, and the pictures; the right panel's properties hold the
// list of marks and what they would set; the next bar holds the one amber button (S.ask, as a drawing's does).
//
// The server owns every region and every rule: a stroke goes there as points with a radius (server/routes_marks.py), and its
// answer's outline and mask take the stroke's place. Strokes are sent one after the other (MK.queue), so a second stroke of a
// colour finds the mark the first one made. One colour on one picture is one mark; the same colour on the other photo is its
// partner. The mode is off until you press "paint marks", and it is not kept over a reload; the marks are.
'use strict';
const MK={on:false,jid:null};
const MK_NEW={doc:null,err:'',tool:'brush',colour:'red',take:'auto',width:.024,view:'photos',pair:[0,1],solo:null,hot:null,ring:null,live:null,queue:[],busy:false,say:null,undo:[],last:null,set:null,setNo:0,bar:null,tl:null,fsize:{},gone:{},big:null};
const MK_TOOLS=[['brush','brush','control.mk_brush'],['not','not this','control.mk_not'],['click','click','control.mk_click'],['box','box','control.mk_box'],['polygon','outline','control.mk_polygon'],['whole','whole photo','control.mk_whole'],['erase','eraser','control.mk_erase']];
// what a stroke stands for: the thing under it, what grows from it, or itself (select_region.py's engines)
const MK_TAKES=[['auto','the thing','control.mk_take_thing'],['grabcut','near the stroke','control.mk_take_near'],['exact','only the paint','control.mk_take_paint']];
const MK_WIDTH=[.004,.16],MK_LARGE=.25;   // the brush's width and a region called large, as shares of the photo
function mkOn(){return MK.on&&edOn()&&S.view.job.id===MK.jid;}
// a sentence of registry/hints_marks.py with its words filled in
function mkT(key,words){const h=((S.reg||{}).hints||{})['marks.page_'+key];return String(h?h.what:key).replace(/\{(\w+)\}/g,(m,k)=>words&&words[k]!=null?words[k]:m);}
const mkCap=t=>t.charAt(0).toUpperCase()+t.slice(1);
const mkPct=x=>x>0&&x<.0005?'under 0.1 %':x<.0995?+(100*x).toFixed(1)+' %':Math.round(100*x)+' %';
function mkUrl(rest){return '/api/jobs/'+encodeURIComponent(MK.jid)+'/marks'+(rest||'');}

// ------------------------------------------------------------------ the pictures you paint on
function mkKey(on){return on.kind==='photo'?'photo:'+on.index:[on.kind,on.name,on.frame].join(':');}
function mkName(on){const f=S.view.job.flow;return on.kind!=='photo'?'frame '+on.frame:f==='align'?['Before','After'][on.index]:f==='loop'?'still '+on.index:'photo '+(on.role||'AB'[on.index]);}
// a frame of a preview takes no mark: the preview leaves when a newer one comes, and the mark with it
function mkClip(){return S.render&&S.cand&&!pvLook(S.cand)&&S.view.candidates.some(c=>c.kind===S.cand.kind&&c.name===S.cand.name)?S.render:null;}
// the photos on screen, or the one frame: {key, on, url, size, crop}. A photo the studio cannot read has no size, and one that
// has left its folder (an older run's) has no picture: both take no mark, and the place of the picture says why
function mkPhotos(){return ((MK.doc||{}).photos||[]).map(p=>({key:mkKey(p.on),on:p.on,url:p.size&&!MK.gone[p.on.index]?'/api/jobs/'+encodeURIComponent(MK.jid)+'/photo/'+p.on.index+'.jpg':null,size:p.size,crop:p.crop}));}
function mkPics(){const r=mkClip();if(MK.view==='frame'&&r){const on={kind:S.cand.kind,name:S.cand.name,frame:S.frame};return [{key:mkKey(on),on,url:r.frame_url+S.frame,size:MK.fsize[r.md5_mp4]||null,crop:null}];}
 const all=mkPhotos(),two=all.length>2?MK.pair.map(i=>all[i]).filter(Boolean):all;return MK.solo!=null&&two.some(p=>p.on.index===MK.solo)?two.filter(p=>p.on.index===MK.solo):two;}
function mkPic(key){return mkPics().find(p=>p.key===key)||null;}
function mkMarks(key){return ((MK.doc||{}).marks||[]).filter(m=>!key||mkKey(m.on)===key);}
function mkAt(key,colour){return mkMarks(key).find(m=>m.colour===colour)||null;}
function mkHex(c){return (((MK.doc||{}).palette||[]).find(p=>p.id===c)||{hex:'#f4f4f2'}).hex;}
function mkNo(c){return ((MK.doc||{}).palette||[]).findIndex(p=>p.id===c)+1;}
// two neighbouring stills of a loop of more than two, the last one going back to the first
function mkSteps(){const n=mkPhotos().length;return n>2?Array.from({length:n},(x,i)=>[i,(i+1)%n]):[];}

// ------------------------------------------------------------------ into the mode and out of it
async function mkOpen(view){const v=S.view;if(!v)return;if(!edOn())setViewMode('editor');stopPlay();if(drawing())drawCancel();if(MK.jid!==v.job.id)Object.assign(MK,structuredClone(MK_NEW),{jid:v.job.id});
 MK.on=true;TL.sel=null;S.edTab='properties';if(view)MK.view=view;MK.say=null;MK.big=null;MK.bar=null;setMsg('');mkSync();mkDraw();renderInspector();await mkLoad();if(!mkOn())return;
 if(!mkPhotos().some(p=>p.url)&&mkClip())MK.view='frame';mkFirstColour();mkDraw();renderInspector();mkRead();const s=document.querySelector('#mkWrap [data-mk-tool="'+MK.tool+'"]');if(s)focusQuiet(s);}
// the tools open on a colour whose thing still waits for its other photo, else on the first one that is free
function mkFirstColour(){if(MK.last||!mkMarks().length)return;const pal=MK.doc.palette.map(c=>c.id),used=c=>mkMarks().some(m=>m.on.kind==='photo'&&m.colour===c),was=MK.colour;
 MK.colour=pal.find(c=>{MK.colour=c;return used(c)&&mkOpenEnd();})||pal.find(c=>!used(c))||was;}
async function mkLoad(){const jid=MK.jid;MK.err='';try{const got=await api(mkUrl());if(MK.jid===jid)MK.doc=got;}catch(e){if(MK.jid===jid)MK.err=e.message==='no such route'?mkT('old_server'):plainReason(e.message);}}
function mkLeave(){if(drawing('mark'))drawCancel();MK.on=false;MK.live=null;MK.hot=null;if(S.ask&&S.ask.mk)S.ask=null;mkSync();if(S.view&&edOn()){renderInspector();sizeFrame();tlDraw();showFrame();}renderNext();focusQuiet($('#mkOpen'));}
// The page's marks of the mode: called when it opens, when it closes and each time the right panel is drawn, so another job or
// another view never keeps the painting tools on screen.
function mkSync(){const on=mkOn();document.querySelector('.shell').classList.toggle('marking',on);$('#mkOpen').setAttribute('aria-pressed',String(on));if(!on&&S.ask&&S.ask.mk)S.ask=null;}

// ------------------------------------------------------------------ drawing: the tools, the answer line, the pictures
function mkDraw(){if(!mkOn())return;const w=$('#mkWrap');if(!$('#mkPics'))w.innerHTML='<div class="mk-bar" id="mkBar" role="toolbar" aria-label="the tools for painting marks"></div><div class="mk-say" id="mkSay" role="status"></div><div class="mk-pics" id="mkPics"></div>';mkBar();mkSay();mkFigures();mkAsk();}
function mkBar(){const b=$('#mkBar');if(!b||!mkOn())return;const fk=focusKey(b),pal=(MK.doc||{}).palette||[],steps=mkSteps();
 b.innerHTML=seg(MK_TOOLS,MK.tool,'data-mk-tool','tools')
  +'<span class="mk-colours" role="group" aria-label="colours">'+pal.map((c,i)=>'<button class="mk-sw" data-mk-colour="'+c.id+'" style="--c:'+c.hex+'" aria-pressed="'+(c.id===MK.colour)+'" aria-label="'+c.id+'" title="'+c.id+'" data-hint="control.mk_colour">'+(i+1)+'</button>').join('')+'</span>'
  +'<span class="mk-take"><span class="label muted">it takes</span>'+seg(MK_TAKES,MK.take,'data-mk-take','what a stroke takes')+'</span>'
  +'<label class="mk-size"><span class="label muted">width</span><input type="range" id="mkSize" min="0" max="100" step="1" value="'+Math.round(mkSlide())+'" data-hint="control.mk_size" aria-label="the width of the brush"><span class="data" id="mkSizeNo">'+mkPct(MK.width)+'</span></label>'
  +(mkPhotos().length&&mkClip()?seg([['photos',S.view.job.flow==='loop'?'the stills':'the photos','control.mk_view'],['frame','this frame','control.mk_view']],MK.view,'data-mk-view','what you paint on'):'')
  +(MK.view==='photos'&&steps.length?steps.length>8?'<select id="mkStep" data-hint="control.mk_step" aria-label="the two stills you paint on">'+steps.map(s=>'<option value="'+s+'"'+(String(s)===String(MK.pair)?' selected':'')+'>'+s.join(' → ')+'</option>').join('')+'</select>':seg(steps.map(s=>[String(s),s.join(' → '),'control.mk_step']),String(MK.pair),'data-mk-step','the two stills you paint on'):'')
  +'<span class="mk-acts"><button class="btn ghost" data-mk="undo" data-hint="control.mk_undo"'+(MK.undo.length?'':' disabled')+'>undo</button></span>';
 restoreFocus(b,fk);}
// the slider runs evenly over the sizes a hand tells apart: from thin to wide by a factor of forty
function mkSlide(){const [a,b]=MK_WIDTH;return 100*Math.log(MK.width/a)/Math.log(b/a);}
function mkSetWidth(w){MK.width=Math.min(MK_WIDTH[1],Math.max(MK_WIDTH[0],w));const n=$('#mkSizeNo'),s=$('#mkSize');if(n)n.textContent=mkPct(MK.width);if(s)s.value=Math.round(mkSlide());mkShapes();}
function mkSay(){const el=$('#mkSay');if(!el)return;const s=MK.err?{bad:true,text:MK.err}:MK.queue.length?{text:mkT('working')}:MK.say;el.className='mk-say'+(s&&s.bad?' bad':'');el.innerHTML=s?(s.bad?chip('no region','bad','chip.mark_refused')+' ':'')+(s.colour?'<span class="mk-dot" style="--c:'+mkHex(s.colour)+'"></span>':'')+esc(s.text)+(s.more?' <span class="muted">'+esc(s.more)+'</span>':'')+(MK.big&&s===MK.say?' <button class="btn" data-mk="near" data-hint="control.mk_near">near the stroke</button> <button class="btn ghost" data-mk="right" data-hint="control.mk_right">it is right</button>':''):'';mkLayout();}  // a reason of two lines takes them from the pictures
function mkFigures(){const box=$('#mkPics');if(!box)return;const ps=mkPics(),all=mkPhotos();
 if(!MK.doc){box.innerHTML='';box.dataset.sig='';return;}
 if(!ps.length){box.innerHTML='<p class="muted">'+esc(mkT(mkClip()?'no_photos':'empty'))+'</p>';box.dataset.sig='';return;}
 const sig=ps.map(p=>p.key.replace(/:\d+$/,p.on.kind==='photo'?'$&':'')).join('|');
 // the same pictures: only what lies over them, and a frame's own picture
 if(box.dataset.sig!==sig){box.dataset.sig=sig;const many=MK.view==='photos'&&(all.length>1);
  box.innerHTML=ps.map(p=>'<figure class="mk-fig"><figcaption><b data-mk-name></b> <span class="muted">'+esc(p.on.kind==='photo'?p.on.name:'of '+p.on.name)+'</span>'+(many?'<button class="btn ghost" data-mk="solo" data-i="'+p.on.index+'" data-hint="control.mk_solo">'+(MK.solo===p.on.index?'show both':'show it larger')+'</button>':'')+'</figcaption>'
   +(p.url&&(p.size||p.on.kind!=='photo')?'<div class="mk-stack" tabindex="0" role="application"><img alt="" draggable="false"><div class="mk-fills"></div><svg class="mk-svg" preserveAspectRatio="none" aria-hidden="true"></svg><div class="mk-tags"></div></div>':'<p class="muted mk-none">'+esc(mkT(p.size?'gone':'no_photo'))+'</p>')+'</figure>').join('');}
 box.querySelectorAll('.mk-fig').forEach((f,i)=>{const p=ps[i],st=f.querySelector('.mk-stack');f.querySelector('[data-mk-name]').textContent=mkCap(mkName(p.on));if(!st)return;st.dataset.mkOn=p.key;st.setAttribute('aria-label','paint on '+mkName(p.on)+'; with the outline or the box tool, Enter starts a shape');
  const im=st.querySelector('img');if(im.dataset.src!==p.url){im.dataset.src=p.url;im.src=p.url;im.onload=()=>{const r=mkClip();if(p.on.kind!=='photo'&&r&&im.naturalWidth){MK.fsize[r.md5_mp4]=[im.naturalWidth,im.naturalHeight];}mkLayout();mkShapes();};im.onerror=()=>{if(p.on.kind!=='photo'||MK.gone[p.on.index])return;MK.gone[p.on.index]=true;if(!mkPhotos().some(q=>q.url)&&mkClip())MK.view='frame';box.dataset.sig='';mkDraw();};}});
 mkLayout();mkShapes();}
// Side by side or one over the other, whichever shows the photos larger in the room the window leaves.
function mkLayout(){const box=$('#mkPics');if(!box||!mkOn())return;const figs=[...box.querySelectorAll('.mk-fig')],ps=mkPics(),W=box.clientWidth,H=box.clientHeight,cap=26,gap=12,n=figs.length;if(!n||!W)return;
 const ar=ps.map((p,i)=>{const im=figs[i]&&figs[i].querySelector('img'),s=p.size||(im&&im.naturalWidth?[im.naturalWidth,im.naturalHeight]:null);return s?s[0]/s[1]:1.4;}),sum=ar.reduce((a,x)=>a+x,0),inv=ar.reduce((a,x)=>a+1/x,0);
 const h=Math.min(H-cap,(W-gap*(n-1))/sum),w=Math.min(W,(H-n*cap-gap*(n-1))/inv),col=w>0&&w*w*inv>h*h*sum;box.classList.toggle('col',col);
 figs.forEach((f,i)=>{const st=f.querySelector('.mk-stack'),x=Math.max(60,Math.floor(col?w:h*ar[i])),y=Math.max(40,Math.floor(col?w/ar[i]:h));f.style.width=x+'px';if(st){st.style.width=x+'px';st.style.height=y+'px';}});}
// what lies over each picture: the part no render shows, the regions, the strokes on their way, the brush's own size
function mkShapes(){if(!mkOn())return;document.querySelectorAll('#mkPics .mk-stack').forEach(st=>{const p=mkPic(st.dataset.mkOn);if(!p)return;const size=p.size||[1,1],[w,h]=size,ms=mkMarks(p.key),svg=st.querySelector('.mk-svg');svg.setAttribute('viewBox','0 0 '+w+' '+h);
  let s=p.crop?'<path class="mk-out" fill-rule="evenodd" d="M0 0H'+w+'V'+h+'H0Z'+linePath(p.crop,true)+'"/>':'';
  ms.forEach(m=>{const d=[m.outline].concat(m.parts||[]).map(q=>linePath(q,true)).join('');s+='<g class="'+(m.id===MK.hot?'hot':'')+(m.stale?' stale':'')+'" style="--c:'+mkHex(m.colour)+'"><path class="mk-fillpath" d="'+d+'"/><path class="case" d="'+d+'"/><path class="line" d="'+d+'"/></g>';});
  MK.queue.concat(MK.live?[MK.live]:[]).filter(q=>q.key===p.key&&q.stroke).forEach(q=>{s+=mkStroke(q,q!==MK.live);});
  if(MK.ring&&MK.ring.key===p.key&&['brush','not'].includes(MK.tool))s+='<circle class="mk-ring" cx="'+MK.ring.p[0]+'" cy="'+MK.ring.p[1]+'" r="'+mkRadius(p)+'"/>';
  svg.innerHTML=s;
  // the mask itself, holes included, where the browser can paint through a grey picture; else the outline's own fill (marks.css)
  const fills=ms.map(m=>'<div class="mk-fill'+(m.id===MK.hot?' hot':'')+'" style="--c:'+mkHex(m.colour)+';--m:url('+esc(mkUrl('/'+m.id+'/mask.png?r='+m.rev+'&at='+encodeURIComponent(m.at)))+')"></div>').join(''),fb=st.querySelector('.mk-fills');if(fb.mkHtml!==fills){fb.mkHtml=fills;fb.innerHTML=fills;}
  // the number and your word stand over the region, not on it; a region that reaches the photo's top holds them itself
  let tags=ms.map(m=>{const over=m.bbox[1]>.07*h;return '<span class="mk-tag'+(over?' over':'')+'" style="--c:'+mkHex(m.colour)+';left:'+Math.min(92,Math.max(8,100*m.points.centroid[0]/w)).toFixed(2)+'%;top:'+(100*(over?m.bbox[1]:m.points.centroid[1])/h).toFixed(2)+'%">'+mkNo(m.colour)+(m.label?' '+esc(m.label):'')+'</span>';}).join(''),tb=st.querySelector('.mk-tags');tags+=mkOutWord(p,w,h);if(tb.mkHtml!==tags){tb.mkHtml=tags;tb.innerHTML=tags;}
  st.dataset.tool=MK.tool;});if(drawing('mark'))drawOver();}
// the dark strips of a photo are the part the clip cuts off: the widest one says so
function mkOutWord(p,w,h){if(!p.crop||!p.crop.length)return '';const xs=p.crop.map(q=>q[0]),ys=p.crop.map(q=>q[1]),x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys),[share,x,y]=[[x0/w,x0/2,h/2],[1-x1/w,(x1+w)/2,h/2],[y0/h,w/2,y0/2],[1-y1/h,w/2,(y1+h)/2]].sort((a,b)=>b[0]-a[0])[0];
 return share>.02?'<span class="mk-outword'+(x<x0||x>x1?' side':'')+'" style="left:'+(100*x/w).toFixed(1)+'%;top:'+(100*y/h).toFixed(1)+'%">outside the clip\'s frame</span>':'';}
function mkStroke(q,sent){const t=q.stroke,c=' style="--c:'+mkHex(q.colour)+'"',cls='mk-paint'+(t.not?' not':'')+(sent?' sent':'');if(q.tool==='whole')return '';
 if(q.tool==='box')return '<path class="'+cls+' shape"'+c+' d="'+linePath(boxPts(t.pts[0],t.pts[1]),true)+'"/>';if(q.tool==='polygon')return '<path class="'+cls+' shape"'+c+' d="'+linePath(t.pts,true)+'"/>';
 return '<path class="'+cls+'"'+c+' stroke-width="'+2*t.r+'" d="'+(t.pts.length>1?linePath(t.pts,false):dotPath(t.pts))+'"/>';}
// a frame of the clip under the playhead: the viewer calls it on each frame it shows (viewer.js showFrame)
function mkFrame(){if(!mkOn()||MK.view!=='frame')return;MK.ring=null;mkFigures();}

// ------------------------------------------------------------------ the pointer
function mkRadius(p){return Math.max(1,Math.max(...p.size)*MK.width/2);}
function mkPoint(e,st,p){const r=st.getBoundingClientRect(),f=(v,n)=>+Math.min(n,Math.max(0,v*n)).toFixed(1);return [f((e.clientX-r.left)/r.width,p.size[0]),f((e.clientY-r.top)/r.height,p.size[1])];}
function mkInside([x,y],q){let on=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const [a,b]=q[i],[c,d]=q[j];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)on=!on;}return on;}
// the mark under a point: the smallest one, since a window may stand in a marked wall
function mkHit(key,pt){return mkMarks(key).filter(m=>[m.outline].concat(m.parts||[]).some(q=>mkInside(pt,q))).sort((a,b)=>a.area_share-b.area_share)[0]||null;}
function mkHot(id){if(MK.hot===id)return;MK.hot=id;mkShapes();mkLight();}
function mkLight(){const m=mkMarks().find(x=>x.id===MK.hot),g=m&&mkGroup(m);document.querySelectorAll('#inspector [data-mk-row]').forEach(li=>li.classList.toggle('hot',!!g&&li.dataset.mkRow===g));}
function mkDown(e){const st=e.target.closest('.mk-stack');if(!st||e.button||!mkOn()||drawing())return;const p=mkPic(st.dataset.mkOn);if(!p||!p.size)return;const pt=mkPoint(e,st,p),tool=MK.tool;
 if(tool==='erase'){const m=mkHit(p.key,pt);if(m)mkErase([m]);return;}
 if(tool==='whole'){mkSend(p,'whole',{});return;}
 if(tool==='click'){mkSend(p,'click',{pts:[pt],r:Math.max(2,+(.004*Math.max(...p.size)).toFixed(1)),not:e.altKey});return;}
 if(tool==='polygon'){mkShape(p,'polygon',[pt.map(Math.round)]);return;}
 const box=tool==='box',not=!box&&(tool==='not'||e.altKey);if(not&&!mkAt(p.key,MK.colour)){mkRefuse(mkT('no_mark',{colour:MK.colour,photo:mkName(p.on)}));return;}
 MK.live={key:p.key,tool:box?'box':'brush',colour:MK.colour,stroke:box?{pts:[pt,pt]}:{pts:[pt],r:+mkRadius(p).toFixed(1),not}};st.setPointerCapture(e.pointerId);
 const near=box?0:Math.max(.12*MK.live.stroke.r,1.5*p.size[0]/st.clientWidth);
 st.onpointermove=ev=>{const l=MK.live;if(!l)return;if(box)l.stroke.pts[1]=mkPoint(ev,st,p);else (ev.getCoalescedEvents?ev.getCoalescedEvents():[ev]).concat([ev]).forEach(c=>{const q=mkPoint(c,st,p),z=l.stroke.pts[l.stroke.pts.length-1];if(Math.hypot(q[0]-z[0],q[1]-z[1])>=near)l.stroke.pts.push(q);});MK.ring={key:p.key,p:mkPoint(ev,st,p)};mkShapes();};
 const end=send=>{st.onpointermove=st.onpointerup=st.onpointercancel=st.onlostpointercapture=null;const l=MK.live;MK.live=null;if(!l)return;
  // a box smaller than a slip of the hand is no box
  const k=p.size[0]/st.clientWidth,small=box&&(Math.abs(l.stroke.pts[0][0]-l.stroke.pts[1][0])<4*k||Math.abs(l.stroke.pts[0][1]-l.stroke.pts[1][1])<4*k);if(send&&!small)mkSend(p,l.tool,l.stroke);else mkShapes();};
 st.onpointerup=()=>end(true);st.onpointercancel=st.onlostpointercapture=()=>end(false);mkShapes();}
function mkMove(e){if(!mkOn()||MK.live||drawing())return;const st=e.target.closest&&e.target.closest('.mk-stack'),p=st&&mkPic(st.dataset.mkOn);if(!p||!p.size){if(MK.ring){MK.ring=null;mkShapes();}mkHot(null);return;}const pt=mkPoint(e,st,p),m=mkHit(p.key,pt);MK.ring={key:p.key,p:pt};if(MK.hot!==(m?m.id:null))mkHot(m?m.id:null);else mkShapes();}
// an outline, and a box from the keyboard, are the drawing tool's (draw.js): its save, undo and cancel stand in the next bar
function mkShape(p,kind,pts){const key=p.key;drawStart({key:'mark',kind,space:[0,0].concat(p.size),stack:'#mkPics .mk-stack[data-mk-on="'+CSS.escape(key)+'"]',pts,hint:kind==='box'?'control.mk_box':'control.mk_polygon',save:kind==='box'?'mark this box':'mark this outline',say:'Draw '+(kind==='box'?'a box':'the outline')+' on '+mkName(p.on)+'.',
  back:'#mkPics .mk-stack[data-mk-on="'+CSS.escape(key)+'"]',done:q=>{mkSend(p,kind,{pts:q});},after:()=>{mkAsk();},cancel:()=>{mkAsk();}});}

// ------------------------------------------------------------------ to the server and back
// Every request that changes a mark takes its turn, so the last answer to arrive is the newest list.
let mkChain=Promise.resolve();
function mkTurn(fn){const p=mkChain.then(fn);mkChain=p.catch(()=>{});return p;}
function mkRefuse(text){MK.say={bad:true,text:mkCap(text).replace(/\.?$/,'.')};mkSay();}
function mkSend(p,tool,stroke){MK.queue.push({jid:MK.jid,key:p.key,on:p.on,size:p.size,colour:MK.colour,tool,stroke,take:MK.take});mkSay();mkShapes();mkPump();}
// The meaning a new mark starts with, where the server's own ("becomes", or that of the same colour elsewhere) is not the one
function mkMeaning(q){if(q.on.kind!=='photo')return 'look here';if(S.view.job.flow!=='align')return null;return q.on.index?'do not cut':mkMarks('photo:0').some(m=>m.meaning==='the subject')?null:'the subject';}
// one request at a time: what the queue holds waits, dimmed on the picture
async function mkPump(){if(MK.busy)return;MK.busy=true;try{while(MK.queue.length){const q=MK.queue[0];await mkTurn(()=>mkPost(q));if(MK.queue[0]===q)MK.queue.shift();mkSay();mkFigures();mkBar();}}finally{MK.busy=false;}
 if(mkOn()){if(!typing($('#inspector')))renderInspector();mkRead();}}
async function mkPost(q){const m=mkAt(q.key,q.colour),free=['brush','click'].includes(q.tool);let body;
 // the engine goes with a stroke of the brush or a click; a drawn shape is taken as drawn
 if(q.redo)body={mark:q.redo,strokes:[],engine:q.take};
 else body=Object.assign(m?{mark:m.id}:{on:q.on,colour:q.colour},{size:q.size,tool:q.tool},q.tool==='whole'?{}:{strokes:[q.stroke]},free?{engine:q.take}:{},!m&&mkMeaning(q)?{meaning:mkMeaning(q)}:{});
 const before=m?structuredClone(m):null;
 try{const got=await api('/api/jobs/'+encodeURIComponent(q.jid)+'/marks',body);if(MK.jid!==q.jid)return;MK.doc.marks=got.marks;MK.undo.push({key:q.key,colour:q.colour,kind:q.redo?'take':m?'add':'new',before});MK.last=got.mark.id;MK.big=got.too_much||got.mark.too_much?{id:got.mark.id,colour:got.mark.colour}:null;MK.say=mkTook(got.mark,q);if(q.on&&q.on.kind!=='photo')tlLoad(true);}
 catch(e){if(MK.jid!==q.jid)return;mkRefuse(plainReason(e.message));if((e.extra||{}).mark)await mkLoad();}}
// the answer in words: what was taken, how much of the photo that is, and the next step when it is not what you meant
function mkTook(m,q){const by=m.made_by,names=[...new Set((by.elements||[]).map(x=>x.label).filter(Boolean))],what=by.engine==='elements'?(names.length?'the '+names.join(' and the '):'the thing under the stroke'):by.engine==='exact'?(q.tool==='whole'?'the whole photo':['box','polygon'].includes(q.tool)?'what you drew':'the paint alone'):by.engine==='flood'?'the pixels like the one you pressed':'what is near the stroke';
 const more=MK.big?mkT('too_much'):q.tool==='whole'||by.engine==='exact'?'':by.engine==='elements'&&m.area_share>MK_LARGE?mkT('large'):mkT('fix');
 return {colour:m.colour,text:mkT('took',{colour:mkCap(m.colour),what,share:mkPct(m.area_share),photo:mkName(m.on)}),more};}
// the mark you worked on last; after a reload, the newest one of the chosen colour on screen
function mkLast(){const ms=mkMarks();return ms.find(x=>x.id===MK.last)||ms.filter(x=>x.colour===MK.colour&&mkPic(mkKey(x.on))).sort((a,b)=>a.at<b.at?1:-1)[0]||null;}
// "it takes": the choice stands for the next stroke, and the mark you made last is made again by it at once
function mkTake(take){MK.take=take;const m=mkLast();mkBar();if(m&&m.made_by.asked!==take&&m.strokes.some(s=>['brush','click'].includes(s.tool))&&mkPic(mkKey(m.on))){MK.queue.push({jid:MK.jid,key:mkKey(m.on),on:m.on,colour:m.colour,tool:'brush',redo:m.id,take});mkSay();mkPump();}}
async function mkErase(ms){if(MK.big&&ms.some(m=>m.id===MK.big.id))MK.big=null;await mkTurn(async()=>{for(const m of ms){try{const got=await api(mkUrl('/'+m.id+'/remove'),{});MK.doc.marks=got.marks;MK.undo.push({key:mkKey(m.on),colour:m.colour,kind:'erase',before:structuredClone(m)});MK.say={text:mkT('erased',{colour:m.colour,photo:mkName(m.on)})};if(m.on.kind!=='photo')tlLoad(true);}catch(e){mkRefuse(plainReason(e.message));}}});
 MK.hot=null;mkSay();mkFigures();mkBar();renderInspector();mkRead();}
// One step back: a stroke leaves its mark (which keeps its id), a new mark goes, an erased one is painted again from its
// strokes, a change of what the stroke takes is made again as it was.
async function mkUndo(){MK.big=null;let frame=false;await mkTurn(async()=>{const u=MK.undo.pop();if(!u)return;const m=mkAt(u.key,u.colour);let say={text:mkT('undone')};frame=!u.key.startsWith('photo');
 try{let got=null;if(u.kind==='new')got=m&&await api(mkUrl('/'+m.id+'/remove'),{});
  else if(u.kind==='add')got=m&&await api(mkUrl(),{mark:m.id,drop_last:true,engine:u.before.made_by.asked});
  else if(u.kind==='take')got=m&&await api(mkUrl(),{mark:m.id,strokes:[],engine:u.before.made_by.asked});
  else{const b=u.before;got=await api(mkUrl(),{on:b.on,size:[b.image.w,b.image.h],colour:b.colour,label:b.label,meaning:b.meaning,strokes:b.strokes,engine:b.made_by.asked});say={text:mkT('back')};}
  if(got)MK.doc.marks=got.marks;}catch(e){say={bad:true,text:plainReason(e.message)};}
 MK.say=say;});mkSay();mkFigures();mkBar();renderInspector();mkRead();if(frame)tlLoad(true);}
async function mkEdit(ms,change){await mkTurn(async()=>{for(const m of ms){try{const got=await api(mkUrl('/'+m.id),change);MK.doc.marks=got.marks;if(m.on.kind!=='photo')tlLoad(true);}catch(e){mkRefuse(plainReason(e.message));break;}}});
 mkShapes();if(!typing($('#inspector')))renderInspector();mkRead();}

// ------------------------------------------------------------------ the right panel: one row a thing, and what the marks set
// A colour is one thing on every photo that holds it. In a before and after the two photos are not linked by colour, and a
// frame's mark is a note on that frame: each of those has its own row.
function mkGroup(m){return m.on.kind==='photo'&&S.view.job.flow!=='align'?m.colour:m.colour+'@'+mkKey(m.on);}
function mkGroups(){const by=new Map();mkMarks().forEach(m=>{const g=mkGroup(m);if(!by.has(g))by.set(g,[]);by.get(g).push(m);});return [...by];}
// the panel's own state follows a bar chosen on the timeline: the two stills it goes between, or a painted frame
function mkFollow(){const it=tlSel();if(!it){MK.tl=null;return;}if(TL.sel===MK.tl)return;MK.tl=TL.sel;if(it.track==='marks'&&mkClip()){MK.view='frame';mkDraw();return;}
 const pt=(it.select||{}).pointer,st=S.view.job.flow==='loop'&&PE.plan&&/^\/timeline\/(\d+)$/.exec(pt||'');if(!st)return;const i=+st[1],row=PE.plan.timeline[i]||{},prev=PE.plan.timeline[i-1]||{},to=row.to??row.key,from='to' in row?prev.to??prev.key:to,n=mkPhotos().length;
 if(typeof to!=='number'||to>=n)return;MK.view='photos';MK.solo=null;if(n>2)MK.pair=from!==to&&typeof from==='number'?[from,to]:[to,(to+1)%n];mkDraw();}
function mkProps(){mkFollow();const gs=mkGroups();
 return '<div class="ed-title"><h2>Marks'+hintBtn('region.mk_list')+'</h2></div>'+(gs.length?'<ul class="mk-list">'+gs.map(mkRowOf).join('')+'</ul>':'<p class="muted small">'+esc(!MK.doc?MK.err:MK.view==='frame'?mkT('frame'):S.view.job.flow==='align'?mkT('align'):mkT('first')+' '+mkT('first_why'))+'</p>')+(gs.length?mkSets():'');}
function mkRowOf([g,ms]){const a=ms[0],no=mkNo(a.colour),found=ms.flatMap(m=>m.made_by.elements||[]).map(x=>x.label).find(Boolean);
 return '<li data-mk-row="'+esc(g)+'"><button class="mk-sw" data-mk="pick" data-g="'+esc(g)+'" style="--c:'+mkHex(a.colour)+'" data-hint="control.mk_pick" aria-label="go on with '+a.colour+'">'+no+'</button>'
  +'<input class="mk-label" data-mk-label="'+esc(g)+'" value="'+esc(a.label)+'" data-v="'+esc(a.label)+'" placeholder="'+esc(found||'what it is')+'" maxlength="200" data-hint="control.mk_label" aria-label="your word for the '+a.colour+' mark" autocomplete="off">'
  +'<button class="btn ghost" data-mk="drop" data-g="'+esc(g)+'" data-hint="control.mk_remove" aria-label="remove the '+a.colour+' mark">remove</button>'
  +'<select data-mk-meaning="'+esc(g)+'" data-hint="control.mk_meaning" aria-label="what the '+a.colour+' mark means">'+mkMeanings(a)+'</select>'
  +'<span class="mk-where muted">'+ms.map(m=>esc(mkName(m.on))+' <span class="data">'+mkPct(m.area_share)+'</span>'+(m.stale?' '+chip('old photo','bad','chip.mark_stale'):'')).join(' · ')+'</span>'+mkInPlan(ms)+'</li>';}
// what the plan made from the marks did with this thing (jobs/marks_plan.py `rule`), in a directed clip
function mkInPlan(ms){const r=S.view.job.flow==='director'&&(dSt().pv||{}).rule;if(!r)return '';const has=id=>ms.some(m=>m.id===id),left=(r.left||[]).find(x=>has(x.mark));return left||(r.used||[]).some(has)?'<p class="mk-plan muted small">'+esc(left?mkT('left_out')+' '+mkCap(left.why)+'.':mkT('in_plan'))+'</p>':'';}
function mkMeanings(m){const f=S.view.job.flow,all=(MK.doc||{}).meanings||[],o=x=>'<option value="'+esc(x.id)+'"'+(x.id===m.meaning?' selected':'')+'>'+esc(x.id)+'</option>',first=x=>x.flows.includes(f)||f==='pair'&&x.flows.includes('director')||!x.flows.length;
 return all.filter(first).map(o).join('')+'<optgroup label="this kind of job sets nothing from these">'+all.filter(x=>!first(x)).map(o).join('')+'</optgroup>';}
// "what it is called on the page: from → to", with the server's reason under it, then the notes on what sets nothing
function mkSets(){const s=MK.set;if(!s)return '<section class="mk-set"><h3>What they set'+hintBtn('region.mk_set')+'</h3><p class="muted small">'+esc(mkT('reading'))+'</p></section>';const why=new Set(s.changes.map(c=>c.why)),rows=s.changes.map(c=>{const w=mkWords(c);return '<li><span class="ed-what">'+esc(w.what)+'</span> <span class="data"><span class="muted">'+esc(w.from)+' →</span> '+esc(w.to)+'</span><p class="muted small">'+esc(c.why||'')+'</p></li>';});
 if(s.annotations)rows.push('<li><span class="ed-what">what is drawn on the photos</span> <span class="data"><span class="muted">'+count(((S.view.align||{}).annotations||[]).length,'shape')+' →</span> '+count(s.annotations.length,'shape')+'</span></li>');
 const notes=[...new Set(s.notes.filter(n=>!why.has(n.text)).map(n=>n.text))];return '<section class="mk-set"><h3>What they set'+hintBtn('region.mk_set')+'</h3>'+(rows.length?'<ul>'+rows.join('')+'</ul>':'')+notes.map(t=>'<p class="muted small">'+esc(t)+'</p>').join('')+'</section>';}
function mkWords(c){const key=c.key||String(c.path||'').split('/').pop(),w=workWords(c);
 const n=(x,...one)=>x?count(x,...one):'none';
 if(key==='lock_window')return {what:w.what,from:n(boxesOf(c.from).length,'box','boxes'),to:n(boxesOf(c.to).length,'box','boxes')};
 if(key==='through')return {what:w.what,from:c.from?workVal(c.from):'not set',to:Array.isArray(c.to)&&!c.to.length?'straight across':workVal(c.to)};return w;}
function mkWire(ins){ins.querySelectorAll('[data-mk-label]').forEach(i=>{i.onchange=()=>mkEdit(mkOf(i.dataset.mkLabel),{label:i.value.trim()});});ins.querySelectorAll('[data-mk-meaning]').forEach(i=>{i.onchange=()=>mkEdit(mkOf(i.dataset.mkMeaning),{meaning:i.value});});
 ins.querySelectorAll('[data-mk-row]').forEach(li=>{li.onpointerenter=()=>mkShapesHot(mkOf(li.dataset.mkRow).map(x=>x.id));li.onpointerleave=()=>mkShapesHot([]);});mkLight();mkAsk();}
function mkOf(g){return (mkGroups().find(([k])=>k===g)||[g,[]])[1];}
// a row under the pointer lights its region on every picture that holds it
function mkShapesHot(ids){document.querySelectorAll('#mkPics .mk-stack').forEach(st=>{mkMarks(st.dataset.mkOn).forEach((m,i)=>{const on=ids.includes(m.id),g=st.querySelectorAll('.mk-svg g')[i],f=st.querySelectorAll('.mk-fill')[i];if(g)g.classList.toggle('hot',on);if(f)f.classList.toggle('hot',on);});});}

// ------------------------------------------------------------------ what the marks would set, and the bar
// read again after every change of the marks; an answer a newer question overtook is dropped
async function mkRead(){const n=++MK.setNo,jid=MK.jid;if(!mkMarks().length){MK.set=null;mkAsk();return;}let got;try{got=await api(mkUrl('/changes'));}catch(e){got={changes:[],notes:[{text:plainReason(e.message),marks:[]}],annotations:null};}
 if(n!==MK.setNo||MK.jid!==jid||!mkOn())return;MK.set=got;MK.bar=null;if(!typing($('#inspector')))renderInspector();mkAsk();}
function mkSetCount(){const s=MK.set;return s?s.changes.length+(s.annotations?1:0):0;}
// a morph has nothing to follow between two scenes, nor for a photo marked whole (the server's note says so)
function mkApart(v){return v.job.flow==='pair'&&(((v.relation||{}).report||{}).class==='B'||!!MK.set&&MK.set.notes.some(n=>n.text===(S.reg.hints['marks.whole_pair']||{}).what));}
// the colour painted last, when it stands on one photo of two and says that it becomes something
function mkOpenEnd(){const m=mkLast();if(!m||m.on.kind!=='photo'||m.meaning!=='becomes'||MK.view!=='photos')return null;const all=mkPhotos(),two=all.length>2?MK.pair.map(i=>all[i]):all;if(two.length!==2||!two.some(p=>p.key===mkKey(m.on)))return null;const other=two.find(p=>p.key!==mkKey(m.on));return other&&!mkAt(other.key,m.colour)?{m,other}:null;}
function mkBarRow(){const v=S.view,f=v.job.flow,n=mkSetCount(),any=mkMarks().some(m=>m.on.kind==='photo'),frame=MK.view==='frame',open=mkOpenEnd(),apart=mkApart(v),dir=f==='director';
 const done={id:'mkLeave',label:'done',hint:'control.mk_done',must:true,run:mkLeave},dead=n&&!MK.set.annotations?mkDead(MK.set.changes):'',use=n?{id:'mkUse',label:'use the marks',hint:'control.mk_use',off:dead,run:mkUse}:null,direct={id:'mkDirect',label:dir&&v.plans.length?'make the clip again from these marks':'make a directed clip'+(dir||apart?' from these marks':''),hint:'control.mk_direct',run:mkDirect};
// a region far larger than its stroke is answered first: nothing is set from it until you say that it is right
 if(MK.big&&any&&!MK.queue.length)return {mk:true,key:'mk:big:'+MK.big.id,say:mkT('big',{colour:MK.big.colour}),why:mkT('big_why'),act:Object.assign({},dir||apart?direct:use||direct,{off:mkT('big_why')}),also:[done]};
 const act=!any?null:dir||apart?direct:use,also=(any&&f==='pair'?[apart?use:direct]:[]).concat([done]).filter(Boolean),row=(key,say,why)=>({mk:true,key:'mk:'+key+n,say,why,act,also});
 // marks that decide no plan by rule can still be the director's: the same way on as after a first cut that stopped (next.js)
 if(MK.bar){const way=MK.bar.undecided?WAYS.director(v):null;return Object.assign(row('own',MK.bar.say,MK.bar.why),{bad:true},way?{also:[Object.assign({},way,{run:()=>{mkLeave();return way.run();}})].concat(also.filter(a=>a.id!=='mkDirect'))}:{});}
 if(frame)return row('frame',mkT(mkMarks((mkPics()[0]||{}).key).length?'framed':'frame'),mkT('frame_why'));
 if(!any)return f==='align'?row('first',mkT('align'),''):row('first',mkT('first'),mkT('first_why'));
 if(open)return row('other:'+open.m.colour,mkT('other',{colour:mkCap(open.m.colour),here:mkName(open.m.on),there:mkName(open.other.on)}),mkT('other_why'));
 if(dir)return row('dir',mkT('director'),'');if(apart)return row('apart',mkT(((v.relation||{}).report||{}).class==='B'?'direct':'goes_in'),mkT('direct_why'));
 if(!MK.set)return row('read',mkT('reading'),'');const note=(MK.set.notes.find(x=>!x.used)||{}).text||'';
 if(dead)return row('dead',mkT('dead'),dead);
 return n?row('use',mkT('use',{n:count(n,'setting')}),(MK.set.changes[0]||{}).why||''):MK.set.notes.some(x=>x.used)?row('held',mkT('held'),note):row('none',mkT('nothing'),note);}
// why none of these changes can act on the clip as it is set now, by the server's own answer (editor.js edActs); '' when one can
function mkDead(cs){const why=cs.map(pvWhy);return why.length&&why.every(Boolean)?why[0]:'';}
// a drawing, or another question of the page, keeps the bar until it is answered
function mkAsk(){if(!mkOn()||S.ask&&!S.ask.mk||S.flight)return;S.ask=mkBarRow();renderNext();}
async function mkUse(){const v=S.view,jid=v.job.id;await workSync(v);const s=await api(mkUrl('/changes'));
 if(s.annotations){const r=await api(jobUrl()+'/annotations',{annotations:s.annotations});if(S.view.align)S.view.align.annotations=r.annotations;}
 if(s.changes.length)workStored(jid,await api(jobUrl()+'/work/changes',{changes:s.changes,by:'marks'}));if(S.jid!==jid)return;
 mkLeave();if(v.job.flow==='align'){const m=s.changes.find(c=>c.key==='mode');if(m)alPickMode(m.to);await alReload();}setMsg(mkT('stored'),'ok');}

// ------------------------------------------------------------------ a directed clip of the same two photos
// The clip lives in a job of its own flow. From a pair's job the change of technique opens one for the same photos and takes
// the marks along (jobs/siblings.py); a job it opened before is used again. You stay here until the marks have decided a plan.
async function mkDirect(){const v=S.view,here=v.job.id;MK.bar=null;const say=k=>{MK.say=k?{text:mkT(k)}:null;mkSay();};let to=here,kept='';
 try{say('plan');if(v.job.flow!=='director'){const t=(await api(jobUrl()+'/work/changes',{changes:[{target:'technique',to:{flow:'director'}}],by:'marks'})).technique;to=t.job;kept=[t.marks.kept?mkT('kept'):''].concat(t.marks.left).filter(Boolean).join(' ');}
  const url='/api/jobs/'+encodeURIComponent(to)+'/director/';await api(url+'tables',{});const r=await api(url+'plan_from_marks',{});if(S.jid!==here)return;await mkRender(to,r,kept);}
 catch(e){if(S.jid!==here)return;say(null);const no=(e.extra||{}).undecided,why=mkCap(plainReason(e.message)).replace(/\.?$/,'.');MK.bar={undecided:!!no,say:no?mkT('undecided'):why,why:no?mkT('undecided_how'):''};if(no||kept)MK.say={text:[no?why:'',kept].filter(Boolean).join(' ')};mkSay();S.flight=null;S.ask=null;mkAsk();}}
async function mkRender(jid,r,kept){MK.on=false;S.ask=null;mkSync();await loadJobs();if(S.jid===jid)await openJob(jid,true);else await openJob(jid);if(S.jid!==jid)return;
 const st=dSt();Object.assign(st,{set:{},cid:null});await dLoadPlan(st,r.ref);if(S.jid!==jid)return;await dRun(true);setMsg([r.why].concat(kept||[],r.notes||[],(r.left||[]).map(x=>'Not in the plan: '+x.name+', '+x.why+'.')).join(' '),'ok');}

// ------------------------------------------------------------------ the presses and the keys
const MK_ACT={near:()=>mkTake('grabcut'),right:()=>{MK.big=null;MK.say=null;mkSay();mkAsk();},undo:()=>mkUndo(),solo:b=>{MK.solo=MK.solo===+b.dataset.i?null:+b.dataset.i;$('#mkPics').dataset.sig='';mkDraw();},pick:b=>{const m=mkOf(b.dataset.g)[0];if(m)mkColour(m.colour);},drop:b=>mkErase(mkOf(b.dataset.g))};
function mkTool(t){if(drawing('mark'))drawCancel();MK.tool=t;mkBar();mkShapes();}
function mkColour(c){if(drawing('mark'))drawCancel();MK.colour=c;MK.last=null;MK.bar=null;mkBar();mkShapes();mkAsk();}
function mkView(set){if(drawing('mark'))drawCancel();Object.assign(MK,set,{solo:null,ring:null,hot:null,bar:null});mkDraw();}
$('#mkOpen').onclick=()=>{if(mkOn())mkLeave();else mkOpen();};
// another view of the job closes the tools first, so the bar and the panel are that view's own
document.querySelector('.viewtoggle').addEventListener('click',()=>{if(mkOn())mkLeave();},true);
$('#mkWrap').addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.disabled)return;const d=b.dataset;if(d.mkTool)mkTool(d.mkTool);else if(d.mkColour)mkColour(d.mkColour);else if(d.mkTake)mkTake(d.mkTake);else if(d.mkView)mkView({view:d.mkView});else if(d.mkStep)mkView({pair:d.mkStep.split(',').map(Number)});else if(d.mk)busy(b,async()=>MK_ACT[d.mk](b));});
$('#mkWrap').addEventListener('input',e=>{if(e.target.id!=='mkSize')return;const [a,b]=MK_WIDTH;MK.width=a*Math.pow(b/a,e.target.value/100);$('#mkSizeNo').textContent=mkPct(MK.width);});
$('#mkWrap').addEventListener('change',e=>{if(e.target.id==='mkStep')mkView({pair:e.target.value.split(',').map(Number)});});
// a photo shows its focus ring when the Tab key brought you there, not after a stroke and a key: amber on a photo is the shape
// being drawn
$('#mkWrap').addEventListener('keyup',e=>{const st=e.target.closest('.mk-stack');if(st&&e.key==='Tab')st.classList.add('tabbed');});$('#mkWrap').addEventListener('focusout',e=>{e.target.classList.remove('tabbed');});
$('#mkWrap').addEventListener('pointerdown',e=>{const st=e.target.closest('.mk-stack');if(st)st.classList.remove('tabbed');});
$('#mkWrap').addEventListener('pointerdown',mkDown);$('#mkWrap').addEventListener('pointermove',mkMove);$('#mkWrap').addEventListener('pointerleave',mkMove);
$('#inspector').addEventListener('click',e=>{const b=e.target.closest('[data-mk]');if(b&&!b.disabled&&mkOn())busy(b,async()=>MK_ACT[b.dataset.mk](b));});
new ResizeObserver(()=>mkLayout()).observe($('#mkWrap'));
// The keys of the mode go before the timeline's, which trims a bar by [ and ]: this listener stands on the window.
// A key is known by its letter, or by its place on a keyboard that writes another script.
const MK_KEYS={b:'brush',n:'not',v:'click',e:'erase',KeyB:'brush',KeyN:'not',KeyV:'click',KeyE:'erase'};
window.addEventListener('keydown',e=>{const t=e.target,field=t.matches&&t.matches('textarea,select,input:not([type=range])');
 // a painted frame chosen on the timeline goes with Delete, in the mode or out of it
 if(edOn()&&!field&&(e.key==='Delete'||e.key==='Backspace')&&!drawing()&&(tlSel()||{}).kind==='painted'){mkStop(e);mkDrop(tlSel().mark);return;}
 if(!mkOn()||e.altKey||$('#keys').matches(':popover-open'))return;
 if(field){if(e.key==='Escape'){mkStop(e);t.blur();}else if(e.key==='Enter'&&t.matches('.mk-label')){mkStop(e);t.blur();}return;}
 if(drawing()){if(e.key==='Escape'&&!t.closest('#drawSvg')){mkStop(e);drawCancel();}return;}
 if((e.metaKey||e.ctrlKey)&&(e.code==='KeyZ'||e.key.toLowerCase()==='z')){mkStop(e);if(!e.shiftKey)mkUndo();return;}if(e.metaKey||e.ctrlKey)return;
 const c=/^[1-8]$/.test(e.key)&&((MK.doc||{}).palette||[])[+e.key-1],st=t.closest&&t.closest('.mk-stack');
 if(e.key==='Escape')mkLeave();else if(MK_KEYS[e.key]||MK_KEYS[e.code])mkTool(MK_KEYS[e.key]||MK_KEYS[e.code]);else if(c)mkColour(c.id);else if(e.key==='['||e.code==='BracketLeft')mkSetWidth(MK.width/1.25);else if(e.key===']'||e.code==='BracketRight')mkSetWidth(MK.width*1.25);
 else if(e.key==='Enter'&&st&&['polygon','box','whole'].includes(MK.tool)){const p=mkPic(st.dataset.mkOn);if(!p||!p.size)return;if(MK.tool==='whole')mkSend(p,'whole',{});else mkShape(p,MK.tool,[]);}
 else if(e.key!=='Delete'&&e.key!=='Backspace')return;mkStop(e);},true);  // Delete is the timeline's, for a bar that is chosen
function mkStop(e){e.preventDefault();e.stopImmediatePropagation();}
// a mark taken off by its id, from the timeline or its properties
async function mkDrop(id){try{await api(jobUrl()+'/marks/'+id+'/remove',{});TL.sel=null;if(MK.jid===S.jid&&MK.doc)await mkLoad();}catch(e){setMsg(plainReason(e.message),'bad');}await tlLoad(true);renderInspector();if(mkOn())mkDraw();}
// a painted frame in the properties of the editor, outside the mode (editor.js edMark)
function mkPainted(it){return edHead('a painted mark','at frame '+it.a+', '+tlTime(it.a))+'<p class="small">'+esc(it.label||'no word yet')+'</p><div class="ed-acts"><button class="btn" data-mk-frame="open" data-hint="control.marks_open">open it</button><button class="btn ghost" data-mk-frame="'+esc(it.mark)+'" data-hint="control.mk_remove">remove</button></div>';}
$('#inspector').addEventListener('click',e=>{const b=e.target.closest('[data-mk-frame]');if(!b)return;const it=tlSel();if(b.dataset.mkFrame!=='open'){mkDrop(b.dataset.mkFrame);return;}if(it)tlGo(tlFrameOf(it));mkOpen('frame');});
$('#keys').insertAdjacentHTML('beforeend','<h3>Painting marks</h3><table>'+[['B','the brush; with Option held it cuts'],['N','“not this”: cuts from the chosen colour\'s region'],['V','selects with a click'],['E','the eraser: takes a mark off'],['1 – 8','the colours'],['[  ]','a thinner or a wider brush'],['⌘Z','takes the last stroke back'],['Enter','on a photo, starts an outline or a box, or marks the whole photo'],['Esc','closes the tools; the marks stay']].map(([k,d])=>'<tr><td class="data">'+esc(k)+'</td><td>'+esc(d)+'</td></tr>').join('')+'</table>');
