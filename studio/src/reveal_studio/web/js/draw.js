// draw.js: the drawing tool on the viewer's picture (c_design.md, ruling 41): one shape at a time, a polygon or a box. It
// knows no flow: whoever starts it names the pixels the picture stands for, and gets the corners back in those pixels.
//   drawStart({key, kind: 'polygon' | 'box', space: [x, y, w, h], pts, say, why, save, hint, back, stack, done(pts), after(),
//              cancel(), changed(pts)})
// `stack` is the selector of the box the shape lies over; without it that is the viewer's own, #cmpStack.
// `back` is the selector of the control that gets the focus when the drawing ends. `space` is the rectangle, in the pixels the caller wants back, that the picture on screen covers: a photo reduced by a
// scale, or a crop with its corner. The tool lies over #cmpStack, so it follows the picture at fit, 1:1 and 2×, and its
// flow calls drawOver() from its `over` (core.js) each time the viewer draws.
// The mouse: a press sets a corner, a press on a corner drags it, a press on the first corner (or a double click) closes a
// polygon; a box is one drag, or two presses. The keys: the arrows move the crosshair 1 %, with Shift 10 %, with Alt one
// pixel; Enter sets a corner, Backspace takes the last one back, Escape gives up. Saving, undo and cancel are in the next
// bar (S.ask), so the screen keeps one amber button, and leaving the stage drops the shape.
'use strict';
const DRAW={on:null,cur:null,drag:null};
const DRAW_NEAR=10;  // px on the screen within which a press takes the corner that is there
// a drawing lives as long as its row in the bar: a change of stage or of job takes both away
function drawing(key){return !!DRAW.on&&!!(S.ask&&S.ask.draw)&&(!key||DRAW.on.key===key);}
function drawStart(o){DRAW.on=Object.assign({},o,{pts:(o.pts||[]).map(p=>p.slice())});DRAW.cur=[o.space[0]+o.space[2]/2,o.space[1]+o.space[3]/2];DRAW.drag=null;drawAsk();drawOver();renderNext();const s=$('#drawSvg');if(s)focusQuiet(s);}
function drawEnd(){const o=DRAW.on;DRAW.on=null;DRAW.drag=null;if(S.ask&&S.ask.draw)S.ask=null;const s=$('#drawSvg');if(s)s.remove();return o;}
function drawNeed(){return DRAW.on.kind==='box'?2:3;}
function drawReady(){const o=DRAW.on;if(!o||o.pts.length<drawNeed())return false;const xs=o.pts.map(p=>p[0]),ys=o.pts.map(p=>p[1]);return Math.max(...xs)-Math.min(...xs)>=1&&Math.max(...ys)-Math.min(...ys)>=1;}
// the bar's row while a shape is drawn; `draw` marks it, so only the tool's own row is taken away with it
function drawAsk(){const o=DRAW.on,n=o.pts.length,ready=drawReady(),box=o.kind==='box';
 S.ask={draw:true,key:'draw:'+o.key+':'+n,say:o.say,tail:box?'':count(n,'corner'),why:o.why||(box?'Drag over it, or press two opposite corners.':ready?'Press the first corner to close it, drag a corner to move it.':'Press each corner in turn; three at least.'),
  act:{id:'drawSave',label:o.save||'save the outline',hint:o.hint||'control.align_draw_save',off:ready?'':(box?'draw the box first':'set three corners first'),run:drawSave},
  also:[{id:'drawUndo',label:'undo the last corner',hint:'control.align_draw_undo',off:n?'':'no corner yet',run:drawUndo},{id:'drawCancel',label:'cancel',hint:'control.align_draw_cancel',must:true,run:drawCancel}]};}
function drawChanged(){drawAsk();drawOver();renderNext();if(DRAW.on&&DRAW.on.changed)DRAW.on.changed(DRAW.on.pts);}
// a refused shape stays on the picture, so it can be put right; a saved one leaves it before the flow draws the job again
async function drawSave(){if(!drawReady())return;const o=DRAW.on;await o.done(o.pts.map(p=>p.slice()));if(DRAW.on===o)drawEnd();if(o.after)await o.after();drawBack(o);}
// the focus goes back to the control that opened the drawing
function drawBack(o){const b=o&&o.back&&document.querySelector(o.back);if(b)focusQuiet(b);}
function drawUndo(){if(!DRAW.on)return;DRAW.on.pts.pop();drawChanged();const s=$('#drawSvg');if(s)focusQuiet(s);}
function drawCancel(){const o=drawEnd();if(o&&o.cancel)o.cancel();if($('#cmpStack'))renderViewer();renderNext();drawBack(o);}
// the corners given as numbers (a field beside the picture): what is typed replaces what is drawn
function drawSet(pts){if(!DRAW.on)return;const [x,y,w,h]=DRAW.on.space;DRAW.on.pts=pts.map(p=>[Math.min(x+w,Math.max(x,p[0])),Math.min(y+h,Math.max(y,p[1]))]);drawChanged();}

// ------------------------------------------------------------------ the shape over the picture
// dots and corners are lines of no length with a round cap, so they keep their size at every zoom
function dotPath(pts){return pts.map(p=>'M'+p[0]+' '+p[1]+'h0').join('');}
function linePath(pts,close){return pts.length?'M'+pts.map(p=>p[0]+' '+p[1]).join('L')+(close?'Z':''):'';}
function boxPts(a,b){return [[a[0],a[1]],[b[0],a[1]],[b[0],b[1]],[a[0],b[1]]];}
function drawOver(){if(DRAW.on&&!(S.ask&&S.ask.draw))DRAW.on=null;  // the stage or the job was left: the shape goes with it
 const o=DRAW.on,stack=$((o&&o.stack)||'#cmpStack');let s=$('#drawSvg');if(!stack||!o){if(s)s.remove();return;}
 if(!s){stack.insertAdjacentHTML('beforeend','<svg id="drawSvg" class="drawsvg" preserveAspectRatio="none" tabindex="0" role="application" data-hint="control.align_canvas"></svg>');s=$('#drawSvg');drawWire(s);}
 s.setAttribute('viewBox',o.space.join(' '));s.setAttribute('aria-label',(o.kind==='box'?'draw a box':'draw an outline')+': the arrows move the crosshair, Enter sets a corner, Backspace takes the last one back, Escape gives up');
 const box=o.kind==='box',c=DRAW.cur,pts=o.pts,open=box?pts.length===1:pts.length>0&&!DRAW.drag;const [x,y,w,h]=o.space;
 const shape=box?(pts.length?linePath(boxPts(pts[0],pts[1]||c),true):''):linePath(pts,pts.length>2);
 const next=!box&&open?linePath([pts[pts.length-1],c],false):'';
 s.innerHTML=(shape?'<path class="case" d="'+shape+'"/><path class="shape" d="'+shape+'"/>':'')+(next?'<path class="next" d="'+next+'"/>':'')
  +'<path class="cross" d="M'+c[0]+' '+y+'V'+(y+h)+'M'+x+' '+c[1]+'H'+(x+w)+'"/><path class="dotcase" d="'+dotPath(pts)+'"/><path class="dot" d="'+dotPath(pts)+'"/>'+(!box&&pts.length>2?'<path class="first" d="'+dotPath(pts.slice(0,1))+'"/>':'');}
function drawAt(e){const [x,y,w,h]=DRAW.on.space,r=$('#drawSvg').getBoundingClientRect();const f=(v,a,n)=>Math.min(a+n,Math.max(a,v));
 return [Math.round(f(x+(e.clientX-r.left)/r.width*w,x,w)),Math.round(f(y+(e.clientY-r.top)/r.height*h,y,h))];}
function drawNear(e){const [x,y,w,h]=DRAW.on.space,r=$('#drawSvg').getBoundingClientRect();return DRAW.on.pts.findIndex(p=>Math.hypot(r.left+(p[0]-x)/w*r.width-e.clientX,r.top+(p[1]-y)/h*r.height-e.clientY)<DRAW_NEAR);}
function drawPut(p){const o=DRAW.on,last=o.pts[o.pts.length-1];if(last&&last[0]===p[0]&&last[1]===p[1])return;
 if(o.kind==='box'&&o.pts.length>=2)o.pts=[p];else o.pts.push(p);drawChanged();}
function drawWire(s){
 s.onpointerdown=e=>{if(!DRAW.on||e.button)return;e.preventDefault();e.stopPropagation();focusQuiet(s);s.setPointerCapture(e.pointerId);const o=DRAW.on,i=drawNear(e),p=drawAt(e);DRAW.cur=p;
  if(i>=0){DRAW.drag={i,at:[e.clientX,e.clientY],moved:false};return;}
  drawPut(p);DRAW.drag={i:o.pts.length-1,at:[e.clientX,e.clientY],moved:false,fresh:true};};
 s.onpointermove=e=>{if(!DRAW.on)return;const g=DRAW.drag;DRAW.cur=drawAt(e);
  if(g&&(g.moved||Math.hypot(e.clientX-g.at[0],e.clientY-g.at[1])>4)){g.moved=true;const o=DRAW.on;
   // a box is drawn by one drag: the press set a corner, and the opposite one follows the pointer
   if(o.kind==='box'&&g.fresh&&o.pts.length<2){o.pts.push(DRAW.cur);g.i=1;}else o.pts[g.i]=DRAW.cur;}
  drawOver();};
 s.onpointerup=s.onpointercancel=()=>{const g=DRAW.drag;DRAW.drag=null;if(!DRAW.on||!g)return;
  if(!g.fresh&&!g.moved&&g.i===0&&DRAW.on.kind==='polygon'&&drawReady()){pressDraw();return;}drawChanged();};
 s.ondblclick=e=>{e.preventDefault();if(DRAW.on&&DRAW.on.kind==='polygon'&&drawReady())pressDraw();};
 s.onkeydown=e=>{if(!DRAW.on)return;const [x,y,w,h]=DRAW.on.space,c=DRAW.cur;const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
  if(d){const k=e.shiftKey?0.1:0.01;DRAW.cur=[Math.round(Math.min(x+w,Math.max(x,c[0]+d[0]*(e.altKey?1:k*w)))),Math.round(Math.min(y+h,Math.max(y,c[1]+d[1]*(e.altKey?1:k*h))))];drawOver();drawInView();}
  else if(e.key==='Enter'||e.key===' '){const f=DRAW.on.pts[0];if(DRAW.on.kind==='polygon'&&drawReady()&&f[0]===c[0]&&f[1]===c[1])pressDraw();else drawPut(DRAW.cur.slice());}
  else if(e.key==='Backspace'||(e.key==='z'&&(e.metaKey||e.ctrlKey)))drawUndo();
  else if(e.key==='Escape')drawCancel();
  // the shape is saved in the bar, 26 stops back in the page's order: from a shape that is ready, Tab goes there (finding 31)
  else if(e.key==='Tab'&&!e.shiftKey&&drawReady()&&$('#drawSave'))$('#drawSave').focus();
  else return;
  e.preventDefault();e.stopPropagation();};}
// closing the shape on the picture is the same press as the bar's amber button, "working…" and errors included
function pressDraw(){const b=$('#drawSave');if(b&&!b.disabled)pressNext(b);}
// at 1:1 and 2× the crosshair can leave the box: the box follows it
function drawInView(){const fb=$('#frameBox'),s=$('#drawSvg');if(!fb||!s||S.mode==='fit')return;const [x,y,w,h]=DRAW.on.space,r=s.getBoundingClientRect(),b=fb.getBoundingClientRect();const px=r.left+(DRAW.cur[0]-x)/w*r.width,py=r.top+(DRAW.cur[1]-y)/h*r.height;
 if(px<b.left+40||px>b.right-40)fb.scrollLeft+=px-(b.left+b.width/2);if(py<b.top+40||py>b.bottom-40)fb.scrollTop+=py-(b.top+b.height/2);}
$('#keys').insertAdjacentHTML('beforeend','<h3>Drawing on a photo</h3><table>'+[['← → ↑ ↓','moves the crosshair 1 %; with Shift 10 %, with Alt one pixel'],['Enter','sets a corner; on the first one, closes the outline'],['Backspace  ⌘Z','takes the last corner back'],['Tab','from a shape that is ready, to its save button'],['Esc','gives up; the shape saved before stays']].map(([k,d])=>'<tr><td class="data">'+esc(k)+'</td><td>'+esc(d)+'</td></tr>').join('')+'</table>');
