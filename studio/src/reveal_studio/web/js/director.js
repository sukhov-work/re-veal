// director.js: the director flow's page entries (builder D, phase B), registered in FLOW_UI.director at the end as
// core.js describes the entry: the panels of the import (the photos, the overlays, the element tables), Reveal's
// verdict, the resolve (the canvases with the anchors and the quad as SVG, the layers, the motion), the plan (the
// timeline in clip time, the concept's knob map, the renderer's --set table, the extra lines, the command), the render
// (the controls over the shared viewer), the skeptic (the loop's panel), the page and the grades in the picks shape;
// the new-job form with the pair picker; the viewer's sources, plots, measures and candidate rows of a director render.
// The plan, the concept and the set dict live per job in DIR, so the resolve, plan and render panels share them; a
// panel of this file redraws its own body (#dBody) without the shared panel's form snapshot, so a value set here is
// never replaced by the one typed before it.
'use strict';
const DIR={};
const D_KEY_RE=/^([A-Za-z0-9_]+(?:\.[A-Za-z0-9_]+)?)=(.*)$/;
const D_MIN_W=0.02;
function dSt(){const id=S.view.job.id;return DIR[id]||(DIR[id]={ref:null,cid:null,pv:null,loading:null,err:'',set:{},extra:'',sec:3,fps:30,tag:'',full:1920,rlong:1920,ov:{A:{elements:false,disparity:false},B:{elements:false,disparity:false}},op:70,both:true,matte:{A:null,B:null},gr:{},undo:[],redo:[],clearAsk:false});}
// the set dict's undo and redo (Cmd-Z, Shift-Cmd-Z), 300 steps as the loop's editor keeps (critique B, P2 8): a
// snapshot of the set dict and the extra lines before each change made by the timeline, the tables or the buttons
function dSnap(st){st.undo.push(JSON.stringify({set:st.set,extra:st.extra}));if(st.undo.length>300)st.undo.shift();st.redo=[];}
function dStep(st,back){const from=back?st.undo:st.redo,to=back?st.redo:st.undo;if(!from.length)return false;to.push(JSON.stringify({set:st.set,extra:st.extra}));const x=JSON.parse(from.pop());st.set=x.set;st.extra=x.extra;return true;}
function dEnc(s){return encodeURIComponent(s);}
function dHas(o,k){return Object.prototype.hasOwnProperty.call(o,k);}
const dClone=v=>v===undefined?undefined:JSON.parse(JSON.stringify(v));
function dGet(v,p){for(const k of p){if(v==null)return undefined;v=v[k];}return v;}
function dSetPath(v,p,x){if(!p.length)return x;v=dClone(v);if(v==null)v=typeof p[0]==='number'?[]:{};let o=v;for(let i=0;i<p.length-1;i++){if(o[p[i]]==null)o[p[i]]=typeof p[i+1]==='number'?[]:{};o=o[p[i]];}o[p[p.length-1]]=x;return v;}
function dEff(st,key,base){return dHas(st.set,key)?st.set[key]:base;}
function dSetKey(st,key,base,v){if(JSON.stringify(v)===JSON.stringify(base))delete st.set[key];else st.set[key]=v;}
// a value as Python's json.dumps writes it, so the command preview reads as the record's argv will
function pyJson(v){if(Array.isArray(v))return '['+v.map(pyJson).join(', ')+']';if(v&&typeof v==='object')return '{'+Object.keys(v).map(k=>JSON.stringify(k)+': '+pyJson(v[k])).join(', ')+'}';return JSON.stringify(v);}
function dSec(x){const n=+x;return Number.isInteger(n)?n.toFixed(1):String(n);}
function dRound(name){const m=/_r(\d+)$/.exec(name||'');return m?+m[1]:8;}
function dFrozen(){return (S.view.frozen_plans||[]).slice().sort((a,b)=>dRound(a.name)-dRound(b.name));}
// the newest frozen plan of the pair; a job made from two picked photos has none, so its newest saved plan
function dDefaultRef(){const fp=dFrozen();if(fp.length)return fp[fp.length-1].ref;const own=(S.view.plans||[]).slice().sort((a,b)=>String(a.at).localeCompare(String(b.at)));return own.length?own[own.length-1].ref:null;}
function dConcept(st){return st.pv?(st.pv.concepts.find(c=>c.id===st.cid)||st.pv.concepts[0]||null):null;}
function dAllSet(st){const k=dClone(st.set);(st.extra||'').split('\n').forEach(line=>{const m=D_KEY_RE.exec(line.trim());if(!m)return;try{k[m[1]]=JSON.parse(m[2]);}catch(e){k[m[1]]=m[2];}});return k;}
function dBadLines(st){return (st.extra||'').split('\n').map(x=>x.trim()).filter(x=>x&&!D_KEY_RE.test(x));}
async function dLoadPlan(st,ref){const [kind,name]=ref.split(':');const url=kind==='job'?'/api/jobs/'+dEnc(S.view.job.id)+'/director/plans/'+dEnc(name):'/api/plans/director/'+dEnc(name);const pv=await api(url);st.pv=pv;st.ref=ref;st.err='';if(!pv.concepts.find(c=>c.id===st.cid))st.cid=(pv.concepts[0]||{}).id||null;}
function dEnsurePlan(st){if(st.pv||st.loading)return;const ref=st.ref||dDefaultRef();if(!ref)return;st.loading=dLoadPlan(st,ref).then(()=>{st.loading=null;dRedraw();}).catch(e=>{st.loading=null;st.err=e.message;dRedraw();});}
// the panel's body, redrawn in place (the panel head and its message stay)
function dBody(stage,fn){return ()=>'<div id="dBody" data-stage="'+esc(stage)+'">'+fn()+'</div>';}
function dRedraw(){if(S.view&&S.view.job.flow==='director')workSync();if(edOn()){if(S.view.job.flow==='director'){renderInspector();renderNext();}return;}const b=$('#dBody');if(!b||!S.view||S.view.job.flow!=='director')return;const fn=DIR_BODIES[b.dataset.stage];if(!fn)return;const fk=focusKey(b);b.innerHTML=fn();dWire();restoreFocus(b,fk);if(D_SET.includes(S.stage)&&!typing($('#inspector')))renderInspector();renderNext();}
// the settings' command follows a keystroke in place, so the field being typed in is never rebuilt
const D_SET=['resolve','render'];
function dSyncIns(){const n=$('#dNextCmd'),s=S.view&&stageOf(S.stage);if(n&&s)n.textContent=dSentCommand(s);}
function dSentCommand(s){const st=dSt();return (s.name==='resolve'?dResolveCommand(st):dCommand(st,true))||'the plan is loading';}
function dPlanPick(st){const v=S.view;const opts=dFrozen().map(p=>({ref:p.ref,label:p.name})).concat((v.plans||[]).map(p=>({ref:p.ref,label:p.name+', saved here'})));
 return '<label class="label muted" for="dPlan">plan</label><select id="dPlan" data-hint="control.director_plan">'+opts.map(o=>'<option value="'+esc(o.ref)+'"'+(o.ref===(st.ref||dDefaultRef())?' selected':'')+'>'+esc(o.label)+'</option>').join('')+'</select>'
  +'<label class="label muted" for="dConcept">concept</label><select id="dConcept" data-hint="control.director_concept" title="'+esc(((dConcept(st)||{}).id)||'')+'">'+(st.pv?st.pv.concepts.map(c=>'<option value="'+esc(c.id)+'"'+(c.id===st.cid?' selected':'')+'>'+esc(c.id+(c.rank!=null?', the planner\'s '+(['first','second','third'][c.rank-1]||'no. '+c.rank)+' choice':''))+'</option>').join(''):'<option>…</option>')+'</select>';}
// ---------------------------------------------------------------- import: the photos, the overlays, the element tables
function dImport(){const v=S.view,dv=v.director,st=dSt();let h='';
 h+='<table><tr><th>photo '+hintBtn('director.photos')+'</th><th>file</th><th>sha256</th><th class="num">bytes</th><th class="num">elements</th><th class="num">mattes</th><th>elements without a matte</th></tr>'+['A','B'].map(s=>{const p=dv.photos[s],t=dv.tables[s]||{},m=dv.mattes[s]||{};return '<tr><td><span class="label d-side '+s.toLowerCase()+'">'+s+'</span></td><td>'+esc(p.name)+'</td><td class="data">'+esc(p.sha256.slice(0,16))+'…</td><td class="num">'+esc(p.bytes)+'</td><td class="num">'+esc(t.elements!=null?t.elements:'—')+'</td><td class="num">'+esc(m.count||0)+'</td><td class="data">'+(m.missing==null?'no layer table':(m.missing.length?dIds(m.missing):'none'))+'</td></tr>';}).join('')+'</table>';
 h+='<h3 style="margin-top:16px">Overlays '+hintBtn('control.director_overlay')+'</h3><div class="d-ovctl">'+['A','B'].map(s=>'<span class="label">'+s+'</span>'+['elements','disparity'].map(k=>'<label><input type="checkbox" class="dOv" data-side="'+s+'" data-kind="'+k+'"'+(st.ov[s][k]?' checked':'')+(k==='disparity'&&!dv.photos[s].disparity?' disabled':'')+' data-hint="control.director_overlay"> '+k+'</label>').join('')).join('')+'<label><input type="checkbox" id="dBoth"'+(st.both?' checked':'')+' data-hint="control.director_both"> both photos together</label><label class="label muted">opacity <input type="range" id="dOp" min="0" max="100" value="'+esc(st.op)+'" data-hint="control.director_opacity" aria-label="overlay opacity"></label></div>';
 h+='<div class="d-stacks">'+['A','B'].map(s=>dStack(s)).join('')+'</div>';
 h+='<div class="d-tables">'+['A','B'].map(s=>dElements(s)).join('')+dOverlap()+'</div>';
 return h;}
// a list of element ids: the first eight, the rest folded, the whole list in the title (T121)
function dIds(ids){return '<span title="'+esc(ids.join(', '))+'">'+esc(ids.slice(0,8).join(', '))+'</span>'+(ids.length>8?' <details class="ids"><summary data-hint="director.photos">'+(ids.length-8)+' more</summary>'+esc(ids.slice(8).join(', '))+'</details>':'');}
function dOvUrl(side,kind){const dv=S.view.director;return dv.overlay_url+side+'/'+kind+'.png?v='+dEnc(dv.overlay_v[side]||'');}
function dStack(side){const v=S.view,dv=v.director,st=dSt(),p=dv.photos[side];const op=st.op/100;
 // before his first marks a job by path has no layer table, so no canvas to crop to: the whole photo stands there
 const base=!dv.tables[side]?'/api/jobs/'+dEnc(v.job.id)+'/photo/'+(side==='A'?0:1)+'.jpg':p.readable?dOvUrl(side,'base'):(v.resolve?v.resolve.urls['canvas_'+side]:'');
 if(!base)return '<figure class="d-stack"><div class="empty">cv2 reads no '+esc(p.name.split('.').pop())+': resolve the plan to see canvas_'+side+'.png</div></figure>';
 const ov=k=>dv.photos[side].npz&&(k!=='disparity'||p.disparity)&&st.ov[side][k]?'<img class="ov" src="'+esc(dOvUrl(side,k))+'" alt="" style="opacity:'+op+'">':'';
 const m=st.matte[side];const mt=m!=null?'<img class="ov" src="'+esc(dOvUrl(side,'matte_'+m))+'" alt="" style="opacity:'+op+'">':'';
 return '<figure class="d-stack '+side.toLowerCase()+'"><div class="d-pic"><img src="'+esc(base)+'" alt="'+esc(side+': '+p.name)+'">'+ov('elements')+ov('disparity')+mt+'</div><figcaption>'+esc(side)+' · '+esc(p.name)+(m!=null?' · matte of element '+esc(m)+(dElementHasMatte(side,m)?'':' (no el_'+esc(m)+'.png: the hard mask, the fallback)'):'')+(p.npz?'':' · no layers.npz: no element or disparity overlay')+'</figcaption></figure>';}
function dElementHasMatte(side,id){const e=(S.view.director.elements[side]||[]).find(x=>x.id===id);return !!(e&&e.matte);}
// one Tab stop per element table (critique B, P2 9: 131 rows were 131 stops): the row last focused, else the selected
// one, else the first holds tabindex 0; up and down move the focus, Enter and Space toggle the matte
function dElTab(side,rows,sel){const t=(S.dElTab||{})[side];return rows.some(e=>e.id===t)?t:(rows.some(e=>e.id===sel)?sel:(rows[0]||{}).id);}
function dElements(side){const rows=S.view.director.elements[side]||[];const sel=dSt().matte[side];if(!rows.length)return '<div class="muted">no layer table for '+esc(side)+'</div>';const tab=dElTab(side,rows,sel);
 return '<div class="d-eltable"><h3>'+esc(side)+' · '+rows.length+' elements '+hintBtn('director.elements')+'</h3><div class="d-scroll"><table><tr><th class="num">id</th><th>label</th><th>group</th><th class="num">area</th><th class="num">depth rank</th><th class="num">disparity</th><th>matte</th></tr>'+rows.map(e=>'<tr class="d-el'+(e.id===sel?' sel':'')+'" data-side="'+side+'" data-id="'+esc(e.id)+'" tabindex="'+(e.id===tab?0:-1)+'" data-hint="control.director_element" aria-selected="'+(e.id===sel)+'" aria-label="'+esc('show the matte of '+side+' element '+e.id)+'"><td class="num">'+esc(e.id)+'</td><td>'+esc(e.label)+'</td><td>'+esc(e.group)+'</td><td class="num">'+esc(e.area_share)+'</td><td class="num">'+esc(e.depth_rank)+'</td><td class="num">'+esc(e.median_disparity)+'</td><td>'+(e.matte?'file':'<span class="muted">hard</span>')+'</td></tr>').join('')+'</table></div></div>';}
function dOverlap(){const o=S.view.director.overlap||[];return '<div class="d-eltable"><h3>Labels in both photos '+hintBtn('director.overlap')+'</h3><div class="d-scroll"><table><tr><th>label</th><th class="num">A</th><th class="num">B</th></tr>'+(o.length?o.map(x=>'<tr><td>'+esc(x.label)+'</td><td class="num">'+esc(x.A)+'</td><td class="num">'+esc(x.B)+'</td></tr>').join(''):'<tr><td colspan="3" class="muted">none</td></tr>')+'</table></div></div>';}
// ---------------------------------------------------------------- Reveal's verdict (the shared branch)
// the shared stage's run button and wording, as the pair's panel draws them (critique B, minor 6); a refusal shows
// once, in its box (minor 5)
function dVerdict(){const vd=S.view.verdict;let h='';
 if(!vd||vd.state==='none')return h+'<div class="empty">Optional: it tells whether Reveal can align the two photos '+hintBtn('director.verdict')+'. It takes 2 to 18 s.</div>';
 h+=vd.state==='refused'?'<div class="msg bad">'+chip('refused','bad')+' '+esc(plainReason(vd.reason))+hintBtn('verdict.refused')+'</div>':'<p>'+chip(vd.state,stateClass(vd.state))+(vd.reason?' <span class="muted">'+esc(vd.reason)+'</span>':'')+'</p>';
 h+='<p class="muted label">what the verdict means here '+hintBtn('director.verdict')+'</p>';if(vd.metrics)h+='<table>'+Object.entries(vd.metrics).filter(([,x])=>x==null||typeof x!=='object').map(([k,x])=>'<tr><td>'+esc(k)+'</td><td class="num">'+esc(x)+'</td></tr>').join('')+'</table>';
 return h;}
// ---------------------------------------------------------------- resolve: the canvases, the anchors, the layers
function dResolve(){const v=S.view,st=dSt(),rv=v.resolve,s=stageOf('resolve');dEnsurePlan(st);
 let h='';
 if(!rv)return '<p class="muted">Optional before a draft: it places the anchors and every layer in both photos, so you see what the plan does before a frame is drawn.</p>'+pairPhotos();
 const cam=rv.camera||{};
 h+='<p class="muted"><span class="data">'+esc(rv.record)+'</span> · '+esc(rv.plan?refWords(rv.plan):'')+' · concept <span class="data">'+esc(rv.concept)+'</span>'+hintBtn('anchors.concept')+' · canvas <span class="data">'+esc((rv.canvas||[]).join('×'))+'</span> px'+hintBtn('anchors.canvas')+' · camera <span class="data">'+esc(cam.kind)+'</span>'+hintBtn('resolve.camera')+' · <span class="data">'+esc(rv.frames)+'</span> frames'+hintBtn('anchors.frames')+'</p>';
 h+='<p class="muted">anchors.json: <span class="data">'+rv.keys.map(k=>S.reg.hints['anchors.'+k]?'<span data-hint="anchors.'+esc(k)+'">'+esc(k)+'</span>':esc(k)).join(', ')+'</span> '+hintBtn('anchors.info')+' <a href="'+esc(rv.urls.anchors)+'" target="_blank" data-hint="control.show">open</a> · <a href="'+esc(rv.urls.info)+'" target="_blank" data-hint="control.show">info.json</a></p>';
 h+='<div class="d-canvases">'+dCanvas('A',rv)+dCanvas('B',rv)+'</div>';
 h+='<h3 style="margin-top:16px">Layers '+hintBtn('resolve.layers')+'</h3><table><tr><th>name</th><th>kind</th><th>window</th><th>depth</th><th>resolved numbers</th></tr>'+(rv.layers.length?rv.layers.map(l=>'<tr><td>'+esc(l.name)+'</td><td>'+esc(l.by)+'</td><td class="data">'+esc(JSON.stringify(l.window))+'</td><td>'+esc(l.depth||'')+'</td><td class="data">'+esc(Object.entries(l).filter(([k])=>!['name','by','window','depth'].includes(k)).map(([k,x])=>k+' '+JSON.stringify(x)).join(' · ')||'—')+'</td></tr>').join(''):'<tr><td colspan="5" class="muted">none placed</td></tr>')+'</table>';
 const mo=rv.motion||{};
 h+='<h3 style="margin-top:16px">Motion</h3><p class="muted">model '+esc(mo.kind||'legacy')+(mo.edge!=null?' · edge '+esc(mo.edge):'')+(mo.overlap!=null?' · overlap '+esc(mo.overlap):'')+'</p><table><tr><th>adjusted '+hintBtn('resolve.adjusted')+'</th><th>held '+hintBtn('resolve.held')+'</th></tr><tr><td class="data">'+(mo.adjusted.length?esc(mo.adjusted.map(a=>a.name+' '+JSON.stringify(a.from)+' → '+JSON.stringify(a.to)).join('; ')):'none')+'</td><td class="data">'+(mo.held.length?esc(mo.held.map(a=>a.name+' '+a.end_from+' → '+a.end_to).join('; ')):'none')+'</td></tr></table>';
 h+='<p class="muted">front elements <span class="data">'+esc(rv.front_elements)+'</span>'+hintBtn('resolve.front_elements')+' · matte fallbacks <span class="data">'+(rv.matte_fallbacks.length?esc(rv.matte_fallbacks.join(', ')):'none')+'</span>'+hintBtn('resolve.matte_fallbacks')+' · guarded '+(rv.guard.length?esc(rv.guard.map(g=>g.name).join(', ')):'none')+hintBtn('info.guard')+' · unplaced '+(rv.unplaced.length?esc(rv.unplaced.map(u=>u.name+': '+u.why).join('; ')):'none')+hintBtn('info.unplaced')+'</p>';
 return h;}
function dCanvas(side,rv){const W=(rv.canvas||[1,1])[0],H=(rv.canvas||[1,1])[1];let svg='';const an=rv.anchors||{};const a=side==='A'?an.a0:an.b0;
 if(a&&a.centre)svg+='<circle cx="'+esc(a.centre[0])+'" cy="'+esc(a.centre[1])+'" r="'+esc(a.radius||8)+'" class="d-anchor '+side.toLowerCase()+'"><title>'+esc((side==='A'?'a0':'b0')+': centre '+JSON.stringify(a.centre)+', radius '+a.radius)+'</title></circle>';
 if(side==='B'&&rv.quad)svg+='<polygon points="'+esc(rv.quad.map(p=>p.join(',')).join(' '))+'" class="d-quad"><title>the container in B</title></polygon>';
 if(side==='A')rv.layers.forEach(l=>{if(l.centre)svg+='<circle cx="'+esc(l.centre[0])+'" cy="'+esc(l.centre[1])+'" r="'+esc(l.r||6)+'" class="d-layer"><title>'+esc(l.name)+'</title></circle>';});
 return '<figure class="d-canvas '+side.toLowerCase()+'"><div class="d-cv"><img src="'+esc(rv.urls['canvas_'+side])+'" alt="'+esc('canvas_'+side+'.png')+'"><svg viewBox="0 0 '+esc(W)+' '+esc(H)+'" preserveAspectRatio="none" aria-hidden="true">'+svg+'</svg></div><figcaption><span class="label d-side '+side.toLowerCase()+'">'+side+'</span> canvas_'+side+'.png'+hintBtn('resolve.canvas_'+side)+(side==='B'&&rv.quad?' · the quad'+hintBtn('resolve.quad'):'')+(an.a0||an.b0?' · the anchor'+hintBtn('anchors.anchors'):'')+'</figcaption></figure>';}
// ---------------------------------------------------------------- plan: the timeline, the knob map, the --set table
// the editing surface first (critique B, P2 7): the timeline, the concept's knobs, the command they make and the
// buttons over the set dict; then the renderer's --set keys and the extra lines; the planner's Idea and Risk folded
// last, each paragraph held to about 78 characters a line (the detector's line-length)
function dPlan(){const st=dSt();dEnsurePlan(st);let h='<div class="d-row">'+dPlanPick(st)+'</div>';
 if(st.err)h+='<div class="msg bad">'+esc(st.err)+'</div>';
 const c=dConcept(st);if(!c)return h+'<div class="empty">'+(st.loading?'Loading the plan…':'No director plan names this pair.')+'</div>';
 const pv=st.pv;
 h+='<p class="muted"><span class="data">'+esc(pv.path)+'</span> · sha256 <span class="data">'+esc(pv.sha256.slice(0,16))+'…</span> · relation '+esc(pv.relation||'—')+' · planner '+esc((pv.planner||{}).model||'—')+hintBtn('director.plan_identity')+'</p>';
 // the planner's idea opens in one line; its risk and the rest of it fold behind it
 h+='<details class="d-why"><summary data-hint="director.planner_notes"><b>'+esc(c.id)+'.</b> '+esc(dFirst(c.idea))+'</summary><p class="d-prose"><b>Idea.</b> '+esc(c.idea)+hintBtn('director.idea')+'</p><p class="d-prose muted"><b>Risk.</b> '+esc(c.risk)+hintBtn('director.risk')+'</p></details>';
 h+=dTimeline(st,c)+dKnobTable(st,c);
 h+='<h3 style="margin-top:16px">The next 480 draft '+hintBtn('control.director_command')+'</h3><div class="cmd" id="dCmd">'+esc(dCommand(st,true))+'</div>';
 const lr=c.last_round;
 h+='<div class="d-acts"><button class="btn" id="dLastRound" data-hint="control.director_last_round"'+(lr?'':' disabled')+'>load the last round\'s knobs</button>'+hintBtn('control.director_last_round')+(lr?'<span class="muted">'+esc(lr.from)+': <span class="data">'+esc(JSON.stringify(lr.knobs))+'</span></span>':'<span class="muted">no round render of this plan and concept</span>')
  +(st.clearAsk?'<span class="d-ask" role="group" aria-label="clear all knobs?"><span>Clear every --set key and the extra lines? Cmd-Z brings them back.</span><button class="btn" id="dClearYes" data-hint="control.director_clear">yes, clear</button><button class="btn ghost" id="dClearNo" data-hint="control.director_clear">no</button></span>':'<button class="btn ghost" id="dClear" data-hint="control.director_clear">clear all knobs</button>')+'</div>';
 // the 112 --set keys and the extra lines: closed at first, open once a key is sent, and as you left them after that
 const bad=dBadLines(st),sent=Object.keys(dAllSet(st)).length;
 h+='<details class="d-any" id="dAny"'+(st.any==null?(sent||bad.length?' open':''):(st.any?' open':''))+'><summary data-hint="control.director_set"><b>change anything</b> <span class="muted">every key the renderer reads'+(sent?', '+sent+' sent':'')+'</span></summary>';
 h+=dSetTables(st,c);
 h+='<h3 style="margin-top:16px">Extra --set lines '+hintBtn('control.director_extra')+'</h3><textarea id="dExtra" data-hint="control.director_extra" rows="3" aria-label="extra --set lines, key=JSON per line" placeholder="pane_becomes_view.matte_grow=0.05">'+esc(st.extra)+'</textarea>'+(bad.length?'<div class="msg bad">not key=JSON: '+esc(bad.join('; '))+'</div>':'');
 return h+'</details>';}
function dFirst(t){t=String(t||'');const i=t.search(/[.;:](\s|$)/);const x=i>0?t.slice(0,i):t;return x.length>110?x.slice(0,107)+'…':x+'.';}
function dBeats(c){const rows=c.beats.map(b=>({name:b.name,key:b.key,base:b.window,by:b.by,end:false,gen:!!((c.transforms.find(t=>t.name===b.name)||{}).keyframes||[]).length}));rows.push({name:'end effect · '+c.end.kind,key:'end_window',base:c.end.window,end:true,gen:false});return rows;}
function dIsSolo(st,c,n){const o=c.beats.filter(b=>b.name!==n);return o.length>0&&o.every(b=>st.set[b.name+'.skip']===true)&&!st.set[n+'.skip'];}
function dTimeline(st,c){const rows=dBeats(c);let h='<h3 style="margin-top:16px">Timeline in clip time '+hintBtn('control.director_timeline')+'</h3>';
 if(c.motion&&c.motion.kind==='continuous')h+='<p class="muted">The motion model is on: the renderer may move a beat earlier to overlap the one before; the resolve lists where.'+hintBtn('director.motion_note')+'</p>';
 h+='<div class="d-tl" id="dTl" role="group" aria-label="the beats in clip time" style="height:'+(rows.length*30+22)+'px">';
 for(let t=0;t<=10;t++)h+='<span class="d-grid" style="left:'+(t*10)+'%"></span><span class="d-tick'+(t===0?' first':(t===10?' last':''))+'" style="left:'+(t*10)+'%">'+(t/10).toFixed(1)+'</span>';
 rows.forEach((r,i)=>{const w=dEff(st,r.key,r.base);const skip=!r.end&&st.set[r.name+'.skip']===true;const ch=dHas(st.set,r.key);
  h+='<button class="d-bar'+(r.end?' end':'')+(skip?' mute':'')+(ch?' changed':'')+(r.gen?' gen':'')+((w[1]-w[0])<0.16?' narrow':'')+'" data-i="'+i+'" data-hint="control.director_timeline" aria-label="'+esc(r.name+': window '+(+w[0]).toFixed(2)+' to '+(+w[1]).toFixed(2)+'; the arrows move it, shift with the arrows its end, alt its start, page up and down by 0.1')+'" style="top:'+(i*30+2)+'px;left:'+(w[0]*100)+'%;width:'+Math.max(0.5,(w[1]-w[0])*100)+'%"><span class="d-bt"><span class="d-bl">'+esc(r.name)+'</span> <span class="data">'+(+w[0]).toFixed(2)+'–'+(+w[1]).toFixed(2)+'</span></span></button>';});
 h+='</div><div class="d-ms">'+c.beats.map(b=>'<span><span class="data">'+esc(b.name)+'</span><label><input type="checkbox" class="dMute" data-name="'+esc(b.name)+'"'+(st.set[b.name+'.skip']===true?' checked':'')+' data-hint="control.director_mute"> mute</label><label><input type="checkbox" class="dSolo" data-name="'+esc(b.name)+'"'+(dIsSolo(st,c,b.name)?' checked':'')+' data-hint="control.director_solo"> solo</label></span>').join('')+'</div>';
 return h;}
function dKnobInput(id,range,val){const isNum=Array.isArray(range)&&range.length===2&&typeof range[0]==='number'&&typeof range[1]==='number';
 if(isNum)return '<input class="dKnob" id="'+id+'" data-hint="control.director_knob" inputmode="decimal" value="'+esc(val)+'" aria-label="knob value">';
 if(Array.isArray(range)&&range.length&&range.every(x=>typeof x==='boolean'))return '<input type="checkbox" class="dKnob" id="'+id+'" data-hint="control.director_knob"'+(val?' checked':'')+' aria-label="knob value">';
 return '<input class="dKnob" id="'+id+'" data-hint="control.director_knob" value="'+esc(JSON.stringify(val))+'" aria-label="knob value as JSON">';}
function dKnobTable(st,c){if(!c.knobs.length)return '<p class="muted">The planner named no knob for this concept.</p>';
 let h='<h3 style="margin-top:16px">The knobs the planner named '+hintBtn('control.director_knob')+'</h3><table class="d-knobs"><tr><th>plan knob</th><th>--set key</th><th>range</th><th class="num">plan default</th><th>value</th><th>what</th></tr>';
 c.knobs.forEach((k,i)=>{if(k.readonly){h+='<tr class="d-ro"><td class="data">'+esc(k.name)+'</td><td>'+chip('read-only','info','director.readonly')+'</td><td class="data">'+esc(JSON.stringify(k.range))+'</td><td class="num">'+esc(JSON.stringify(k.default))+'</td><td class="muted"><span class="d-what">'+esc(k.readonly)+'</span></td><td class="muted"><span class="d-what">'+esc(k.what)+'</span></td></tr>';return;}
  const cur=dGet(dEff(st,k.set_key,k.base),k.path);const val=cur===undefined?k.default:cur;const ch=dHas(st.set,k.set_key);
  h+='<tr'+(ch?' class="d-changed"':'')+'><td class="data">'+esc(k.name)+'</td><td class="data">'+esc(k.set_key)+esc(k.path.map(x=>'['+x+']').join(''))+'</td><td class="data">'+esc(JSON.stringify(k.range))+'</td><td class="num">'+esc(JSON.stringify(k.default))+'</td><td>'+dKnobInput('dK'+i,k.range,val)+'</td><td class="muted"><span class="d-what">'+esc(k.what)+'</span></td></tr>';});
 return h+'</table>';}
function dSetTables(st,c){let h='<h3 style="margin-top:16px">The renderer\'s --set keys '+hintBtn('control.director_set')+'</h3><p class="muted">A ticked key is sent as --set k=JSON. The default shown is this concept\'s; a faint row\'s condition rules it out for this container.'+hintBtn('director.condition')+'</p>';
 h+=dRows(c.globals,st,'g');
 h+='<details'+(c.container.kind==='disc'?' open':'')+'><summary class="label" data-hint="director.set_group">the sky keys, read under a disc container ('+c.sky.length+')</summary>'+dRows(c.sky,st,'s')+'</details>';
 c.transforms.forEach((t,ti)=>{h+='<details><summary class="label" data-hint="director.set_group">'+esc(t.name)+' · '+esc(t.by)+' · '+t.rows.length+' keys'+(t.keyframes.length?' '+chip('generated','gen'):'')+'</summary>'+dRows(t.rows,st,'t'+ti)+'</details>';});
 return h;}
// a boolean value is a true or false select, so its row holds one checkbox, the send box (critique B, minor 15)
function dSetInput(id,r,v){const a=' id="'+id+'" class="dSetVal" data-set="'+esc(r.set_key)+'" data-type="'+esc(r.type)+'" data-hint="'+esc(r.hint)+'" aria-label="'+esc('value of '+r.set_key)+'"';
 if(r.type==='bool')return '<select'+a+'><option value="true"'+(v?' selected':'')+'>true</option><option value="false"'+(v?'':' selected')+'>false</option></select>';
 if(r.choices&&(r.type==='str'))return '<select'+a+'>'+r.choices.concat(r.choices.includes(v)||v==null?[]:[v]).map(o=>'<option'+(o===v?' selected':'')+'>'+esc(o)+'</option>').join('')+'</select>';
 if(r.type==='int'||r.type==='float')return '<input'+a+' inputmode="decimal" value="'+esc(v==null?'':v)+'">';
 if(r.type==='str')return '<input'+a+' value="'+esc(v==null?'':v)+'">';
 return '<input'+a+' value="'+esc(v==null?'':JSON.stringify(v))+'">';}
function dRows(rows,st,pre){let h='<table class="d-set"><tr><th>send</th><th>key</th><th>default here</th><th>value</th><th>read when</th></tr>';
 rows.forEach((r,i)=>{const id='dS_'+pre+'_'+i;const on=dHas(st.set,r.set_key);let def=r.default;if(r.follows&&dHas(st.set,r.follows))def=st.set[r.follows];
  if(r.readonly){h+='<tr class="d-ro"><td></td><td class="data">'+esc(r.set_key)+hintBtn(r.hint)+'</td><td class="data">'+esc(JSON.stringify(def))+'</td><td>'+chip('read-only','info','director.readonly')+'</td><td class="muted">'+esc(r.readonly)+'</td></tr>';return;}
  const v=on?st.set[r.set_key]:def;
  h+='<tr class="'+(r.applies===false?'d-off':'')+(on?' d-changed':'')+'"><td><input type="checkbox" class="dSetOn" data-set="'+esc(r.set_key)+'" data-row="'+id+'"'+(on?' checked':'')+' data-hint="control.director_set" aria-label="'+esc('send '+r.set_key)+'"></td><td class="data">'+esc(r.set_key)+hintBtn(r.hint)+'</td><td class="data">'+esc(JSON.stringify(def))+'</td><td>'+dSetInput(id,r,v)+'</td><td class="muted d-when">'+esc(r.when)+'</td></tr>';});
 return h+'</table>';}
function dReadSet(el){const t=el.dataset.type;if(el.type==='checkbox')return el.checked;if(t==='bool')return el.value==='true';if(t==='int'||t==='float'){const n=parseFloat(el.value);return isNaN(n)?null:n;}if(t==='str')return el.value;try{return JSON.parse(el.value);}catch(e){return el.value;}}
function dQuote(a){return a.map(x=>!/^[\w@%+=:,./-]+$/.test(x)?"'"+x.replace(/'/g,"'\\''")+"'":x).join(' ');}
function dCommand(st,draft){const v=S.view,c=dConcept(st);if(!c||!st.pv)return '';const set=dAllSet(st);const jd=v.job.root.replace(/\/run$/,'');const name=st.pv.stem+'_'+c.id+(st.tag?'-'+st.tag:'');
 const a=['.venv/bin/python','scripts/research/director_render.py',st.pv.path,(draft?jd+'/drafts/':v.job.root+'/')+name+'.part','--concept',c.id,'--max-long',String(draft?480:st.full),'--seconds',dSec(st.sec),'--fps',String(st.fps)];
 Object.keys(set).sort().forEach(k=>a.push('--set',k+'='+pyJson(set[k])));
 a.push('--progress','--layers-dir',v.job.layers_dir||'','--mattes-dir',v.job.mattes_dir||'');
 return dQuote(a);}
// the resolve's command in runner/argv_director.py's order; the folder's stamp is the record's, known when it starts
function dResolveCommand(st){const v=S.view,c=dConcept(st);if(!c||!st.pv)return '';const set=dAllSet(st);const jd=v.job.root.replace(/\/run$/,'');
 const a=['.venv/bin/python','scripts/research/director_render.py',st.pv.path,jd+'/resolve/<stamp>.part','--resolve-only','--concept',c.id,'--max-long',String(st.rlong)];
 Object.keys(set).sort().forEach(k=>a.push('--set',k+'='+pyJson(set[k])));
 a.push('--layers-dir',v.job.layers_dir||'','--mattes-dir',v.job.mattes_dir||'');
 return dQuote(a);}
function dResolveKnobs(st){const c=dConcept(st);return {plan:st.ref||dDefaultRef(),concept:c?c.id:'',max_long:st.rlong,set:dAllSet(st)};}
// The settings of the resolve and the render, in the inspector and nowhere else (2026-12-26; the critique's Inspector
// part): one store, dSt(), shared with the plan panel, and one run, the next bar's. They stood in the viewer's side column
// before, with a read-only copy here.
function dSettings(s){if(!D_SET.includes(s.name))return null;const st=dSt(),keys=Object.keys(dAllSet(st)).sort();dEnsurePlan(st);
 const f=(id,label,val,hint,unit,ph)=>'<label class="label muted" for="'+id+'">'+label+'</label><span class="d-f"><input id="'+id+'" data-hint="'+hint+'" value="'+esc(val)+'"'+(unit?' inputmode="decimal"':'')+(ph?' placeholder="'+ph+'"':'')+'>'+(unit?'<span class="unit">'+unit+'</span>':'')+'</span>';
 return '<div class="d-ctlgrid">'+dPlanPick(st)+(s.name==='resolve'?'<label class="label muted" for="dRLong">long side</label><select id="dRLong" data-hint="control.director_resolve">'+[1920,480].map(x=>'<option'+(st.rlong===x?' selected':'')+'>'+x+'</option>').join('')+'</select>'
   :f('dSec','length',st.sec,'control.director_seconds','s')+f('dFps','rate',st.fps,'control.director_fps','fps')+f('dFull','full size',st.full,'control.director_full','px')+f('dTag','tag',st.tag,'control.director_tag','','named for you'))+'</div>'
  +'<p class="muted d-setline">'+(keys.length?count(keys.length,'change')+' to the plan '+hintBtn('control.director_set')+': <span class="data">'+esc(keys.join(', '))+'</span>':'The plan as written. '+hintBtn('control.director_set'))+'</p>'
  +'<details class="more" data-fold="command"'+(S.fold.command?' open':'')+'><summary data-hint="control.director_command">the command it sends</summary><div class="label muted sub">'+(s.name==='resolve'?'the next scene check':'the next 480 draft')+' '+hintBtn('control.director_command')+'</div><div class="cmd" id="dNextCmd">'+esc(dSentCommand(s))+'</div></details>';}
function dWireSettings(){const st=dSt();dWirePick(st);[['dTag','tag'],['dSec','sec'],['dFps','fps'],['dFull','full']].forEach(([id,k])=>{const el=$('#'+id);if(el){el.oninput=()=>{st[k]=el.value;dSyncIns();};el.onchange=()=>workSync();}});
 const rl=$('#dRLong');if(rl)rl.onchange=()=>{st.rlong=parseInt(rl.value,10);dSyncIns();};}
// The runs, which the next bar starts. An empty tag takes the next free one when a render holds the plan's plain name.
function dTagFor(st,draft){if(st.tag)return st.tag;const c=dConcept(st),ref=st.ref||dDefaultRef();if(!ref)return '';const cid=c?c.id:((S.view.frozen_plans.find(p=>p.ref===ref)||{}).concepts||[])[0];const base=ref.split(':')[1]+'_'+cid,taken=S.view.candidates.filter(x=>x.kind===(draft?'draft':'full')).map(x=>x.name);if(!taken.includes(base))return '';let k=2;while(taken.includes(base+'-v'+k))k++;return 'v'+k;}
function dRun(draft){if(workWaits(S.view,'render'))return workStart('render',{draft:draft?480:0});const st=dSt(),k=dRenderKnobs(st,draft);k.name=dTagFor(st,draft);return postRun('render',k);}
function dActs(s){const st=dSt(),off=st.ref||dDefaultRef()?'':'no plan names this pair';
 if(s.name==='verdict')return [{id:'dVerdictRun',label:RUN_VERB.verdict[s.latest?1:0],hint:'control.pair_verdict_run',run:()=>postRun('verdict',{})}];
 if(s.name==='resolve')return [{id:'dResolveGo',label:RUN_VERB.resolve[s.latest?1:0],hint:'control.director_resolve',off,run:()=>postRun('resolve',dResolveKnobs(st))}];
 if(s.name==='render')return [{id:'dDraft',label:'render a 480 draft',hint:'control.director_draft',off,run:()=>dRun(true)},{id:'dFullGo',label:'render full',hint:'control.director_full',off,run:()=>dRun(false)}];
 return null;}
// a render repeated with its own record's knobs, on the shown render's row
function dCandActs(r){return r.record_knobs&&r.record_knobs.plan?'<div class="d-acts"><button class="btn ghost" id="dReRender" data-hint="control.rerun">render '+esc(r.name)+' again with its own settings</button></div>':'';}
// what the graph's "rerun from here" sends for the director's resolve and render: the same knobs (graph.js's hook)
function dRunKnobs(name){const st=dSt();if(name==='resolve')return dResolveKnobs(st);if(name==='render')return dRenderKnobs(st,true);return null;}
// ---------------------------------------------------------------- render: the shared viewer
function dRender(){const v=S.view,st=dSt();dEnsurePlan(st);
 if(!v.candidates.length)return (stageOf('render').state==='running'?'<p class="muted">'+RENDERS_HERE+'</p>':'')+pairPhotos();
 return '<div id="viewerWrap"><div class="viewer"><div class="framewrap"><div class="frame" id="frameBox"></div></div><div class="vside" id="vside">'+stageHead(stageOf('render'),true)+candList()+'</div></div></div>';}
function dWirePick(st){const pl=$('#dPlan');if(pl)pl.onchange=async()=>{dSnap(st);st.ref=pl.value;st.pv=null;st.set={};st.cid=null;try{await dLoadPlan(st,pl.value);}catch(e){st.err=e.message;}dRedraw();renderInspector();};
 const cs=$('#dConcept');if(cs)cs.onchange=()=>{dSnap(st);st.cid=cs.value;st.set={};workSync();dRedraw();renderInspector();};}
function dWireSide(){const rr=$('#dReRender');if(rr)rr.onclick=()=>busy(rr,()=>{const st=dSt(),k=dClone(S.render.record_knobs);k.name=dTagFor(st,S.render.kind==='draft');return postRun('render',k);});}
function dRenderKnobs(st,draft){const c=dConcept(st);return {plan:st.ref||dDefaultRef(),concept:c?c.id:'',name:st.tag,draft:draft?480:0,max_long:parseInt(st.full,10)||1920,seconds:parseFloat(st.sec),fps:parseInt(st.fps,10),set:dAllSet(st)};}
// ---------------------------------------------------------------- page and grades
function dPage(){const v=S.view;const full=v.candidates.filter(c=>c.kind==='full');const bad=full.filter(c=>c.unjudged||(c.verdict&&c.verdict.verdict==='NOT READY'));const n=v.rounds.length+1;const pg=stageOf('page');
 let h='<div class="cols"><div class="box"><h3>Build the page</h3>'+(full.length?'<p class="muted">'+full.length+' full render'+(full.length>1?'s':'')+': <span class="data">'+esc(full.map(c=>c.name).join(', '))+'</span></p>':'<p class="muted">no full render yet</p>')+(bad.length?gateMessage(bad):'');
 const field=(id,label,val)=>'<label class="label muted" for="'+id+'" style="display:block;margin-top:6px">'+label+'</label><input id="'+id+'" data-hint="control.director_page" style="width:100%" value="'+esc(val)+'">';
 h+='<details class="more" data-fold="words"'+(S.fold.words?' open':'')+'><summary data-hint="control.page_words">its title, key, head and what to look at</summary>'+field('dpTitle','title',v.job.seq+': round '+n)+field('dpKey','key',v.job.id+'_r'+n)+field('dpHead','head (an HTML file in the repo)','')+field('dpKeyframes','keyframes.json of the generated helpers','');
 h+='<div class="label muted" style="margin-top:8px">per clip: what to look at and the faults to expect (the skeptic\'s answers fill them on the page)</div>'+full.map(c=>'<div class="d-note"><span class="data">'+esc(c.name)+'</span><input class="dpLook" data-name="'+esc(c.name)+'" data-hint="control.director_page" aria-label="'+esc('look at, '+c.name)+'" placeholder="look at"><input class="dpFaults" data-name="'+esc(c.name)+'" data-hint="control.director_page" aria-label="'+esc('faults to expect, '+c.name)+'" placeholder="faults to expect"></div>').join('');
 h+='</details><div style="margin-top:8px"><label><input type="checkbox" id="dpOverride" data-hint="control.page_override"> build it without a second look; the page will say so</label></div><div style="margin-top:8px"><button class="btn" id="dpGo" data-hint="control.director_page"'+(full.length?'':' disabled')+'>build the page</button></div></div>';
 return h+pageFoot('control.director_page',pg.previous?' · <a href="'+esc(pg.previous)+'" target="_blank" data-hint="control.director_page">the previous page</a>':'')+'</div>';}
function dSplit(name){const i=name.lastIndexOf('_');return i<0?{stem:name,ct:''}:{stem:name.slice(0,i),ct:name.slice(i+1)};}
// The grades (critique B, P2 5; the drive's defect 6, retirement row 22): every round, newest first; a graded round
// read-only with its picks file and your words; an ungraded round's form lists the renders its page shows, pre-filled
// once from the newest picks file (the boxes, the notes and the best, never your words), as the workbench did
// (director_ui.py:1113). The picks files are fetched once per job and path. The fields are drawn from this state each time
// (`data-own`), the form says where it was filled in from, and a form nobody touched saves nothing: on 2026-12-26 it showed
// empty boxes and saved the last round's picks (the critique's defect 1).
function dPicksCache(){return S.dPicks||(S.dPicks={});}
function dPickKey(r){return S.view.job.id+'/'+r.grade.picks;}
async function dLoadPicks(){const v=S.view,rs=(v.rounds||[]).filter(r=>r.grade&&r.grade.picks),cache=dPicksCache();let fresh=false;
 for(const r of rs){const k=dPickKey(r);if(k in cache)continue;cache[k]=null;try{cache[k]=await api('/api/jobs/'+dEnc(v.job.id)+'/file/'+r.grade.picks);fresh=true;}catch(e){}}
 if(fresh&&S.view&&S.view.job.id===v.job.id&&JUDGE.includes(S.stage)&&!typing($('#panel')))renderPanel();}
function dNewestPicks(){const rs=(S.view.rounds||[]).filter(r=>r.grade&&r.grade.picks).sort((a,b)=>b.n-a.n);for(const r of rs){const x=dPicksCache()[dPickKey(r)];if(x)return Object.assign({round:r.n},x);}return null;}
function dGr(st,n){const g=st.gr[n]||(st.gr[n]={clips:{},best:{},text:'',seeded:false,touched:false});
 if(!g.seeded&&!g.touched){const x=dNewestPicks();if(x){g.seeded=true;g.from=x.round;Object.entries(x.clips||{}).forEach(([nm,c])=>{const pr=c.props||{};g.clips[nm]={acceptable:!!c.acceptable,note:c.note||'',props:{one_picture:!!pr.one_picture,transforms:!!pr.transforms,not_invented:!!pr.not_invented}};});g.best=Object.assign({},x.best||{});}}
 return g;}
function dGClip(g,name){return g.clips[name]||(g.clips[name]={acceptable:false,note:'',props:{one_picture:false,transforms:false,not_invented:false}});}
function dGrades(){const v=S.view,st=dSt();let h='';
 if(!v.rounds.length)return h+'<div class="empty">No round yet: a round opens when the review page is built.</div>';
 dLoadPicks();
 return h+'<div class="cols">'+v.rounds.slice().reverse().map(r=>dRoundBox(st,r)).join('')+'</div>';}
function dRoundBox(st,r){const v=S.view,n=r.n;let h='<div class="box"><h3>Round '+esc(n)+' '+roundChip(r)+'</h3><p class="muted">'+roundLine(r)+overrideLine(r)+'</p>';
 if(r.grade){const x=r.grade.picks?dPicksCache()[dPickKey(r)]:null;return h+'<div class="d-picks">'+pairPicksView(x)+'</div>'+(r.grade.text?'<blockquote class="d-words">'+esc(r.grade.text)+'</blockquote>':'')+'<p class="muted">saved '+esc(r.grade.at)+' on page md5 '+esc((r.grade.page_md5||'').slice(0,8))+'…'+(r.grade.picks?' · <a href="/api/jobs/'+esc(dEnc(v.job.id))+'/file/'+esc(r.grade.picks)+'" target="_blank" data-hint="control.director_grade">'+esc(r.grade.picks)+'</a>':'')+'</p></div>';}
 if(r.ungraded_by_his_word)return h+'<p class="muted">marked '+esc(r.ungraded_by_his_word.at)+'</p></div>';
 const g=dGr(st,n),marks=v.owner_frames||[];if(g.seeded&&!g.touched)h+='<p class="muted">Filled in from round '+esc(g.from)+'. Change what is different, or type your words, then save.</p>';
 r.candidates.forEach(name=>{const c=dGClip(g,name);const fr=marks.filter(o=>o&&o.name===name&&o.kind==='full').map(o=>o.frame);
  h+='<div class="d-clip"><h3><span class="data">'+esc(name)+'</span></h3><div class="d-props">'+[['one_picture','one picture'],['transforms','content transforms'],['not_invented','nothing invented']].map(([k,l])=>'<label><input type="checkbox" class="dgProp" data-own data-round="'+n+'" data-name="'+esc(name)+'" data-prop="'+k+'"'+(c.props[k]?' checked':'')+' data-hint="control.director_grade"> '+l+'</label>').join('')+'<label><input type="checkbox" class="dgOk" data-own data-round="'+n+'" data-name="'+esc(name)+'"'+(c.acceptable?' checked':'')+' data-hint="control.director_grade"> acceptable as-is</label>'+(fr.length?'<span class="muted">marked frames <span class="data">'+esc(fr.join(', '))+'</span></span>':'')+'</div><textarea class="dgNote" data-own data-round="'+n+'" data-name="'+esc(name)+'" data-hint="control.director_grade" rows="2" aria-label="'+esc('your note on '+name)+'" placeholder="what is wrong, what should happen instead, which knob">'+esc(c.note)+'</textarea></div>';});
 const stems=[...new Set(r.candidates.map(nm=>dSplit(nm).stem))];
 h+=stems.map(sm=>'<p><label class="label muted">best for <span class="data">'+esc(sm)+'</span> <select class="dgBest" data-own data-round="'+n+'" data-stem="'+esc(sm)+'" data-hint="control.director_best"><option value="none">none</option>'+r.candidates.filter(nm=>dSplit(nm).stem===sm).map(nm=>{const ct=dSplit(nm).ct;return '<option value="'+esc(ct)+'"'+(g.best[sm]===ct?' selected':'')+'>'+esc(ct)+'</option>';}).join('')+'</select></label>'+hintBtn('control.director_best')+'</p>').join('');
 return h+'<div class="label muted">your words, kept as you type them</div><textarea class="dgText" data-own data-round="'+n+'" data-hint="control.director_grade" aria-label="'+esc('your words for round '+n)+'">'+esc(g.text)+'</textarea><div class="pair-acts"><button class="btn dgSave" data-round="'+n+'" data-hint="control.director_grade">save your grade</button><button class="btn ghost dgSkip" data-round="'+n+'" data-hint="control.director_grade_skip">leave it ungraded</button></div></div>';}
// the picks of round n: its own renders only, so a draft the page never showed is never graded
function dPicks(st,n){const v=S.view,r=v.rounds.find(x=>x.n===n),g=dGr(st,n),clips={},marks=v.owner_frames||[],by={};v.candidates.forEach(c=>{if(c.kind==='full')by[c.name]=c;});
 r.candidates.forEach(name=>{const c=dGClip(g,name);const fr=marks.filter(o=>o&&o.name===name&&o.kind==='full').map(o=>o.frame);const x={acceptable:!!c.acceptable,note:c.note||'',props:{one_picture:!!c.props.one_picture,transforms:!!c.props.transforms,not_invented:!!c.props.not_invented},draft:false};if(by[name]&&by[name].record)x.render=by[name].record;if(fr.length)x.frames=fr;clips[name]=x;});
 const best={};[...new Set(r.candidates.map(nm=>dSplit(nm).stem))].forEach(sm=>{best[sm]=g.best[sm]||'none';});
 return {round:n,picks:{date:new Date().toISOString(),page:(stageOf('page').latest_knobs||{}).key||(v.job.id+'_r'+n),best,clips},text:g.text};}
// ---------------------------------------------------------------- the wiring of every panel of this file
// the --set rows, in the plan panel and in the editor's properties
function dWireSet(p){const st=dSt();
 p.querySelectorAll('.dSetOn').forEach(el=>el.onchange=()=>{dSnap(st);const key=el.dataset.set;if(!el.checked){delete st.set[key];}else{const val=$('#'+el.dataset.row);const x=val?dReadSet(val):null;st.set[key]=x;}dRedraw();});
 p.querySelectorAll('.dSetVal').forEach(el=>el.onchange=()=>{dSnap(st);st.set[el.dataset.set]=dReadSet(el);dRedraw();});}
function dWire(){const v=S.view,st=dSt();const p=$('#panel');
 if(S.stage==='plan')dWirePick(st);const any=$('#dAny');if(any)any.ontoggle=()=>{st.any=any.open;};
 // import
 p.querySelectorAll('.dOv').forEach(b=>b.onchange=()=>{const sides=st.both?['A','B']:[b.dataset.side];sides.forEach(s=>{st.ov[s][b.dataset.kind]=b.checked;});dRedraw();});
 const bo=$('#dBoth');if(bo)bo.onchange=()=>{st.both=bo.checked;};
 const op=$('#dOp');if(op)op.oninput=()=>{st.op=+op.value;p.querySelectorAll('.d-stack img.ov').forEach(i=>{i.style.opacity=String(st.op/100);});};
 p.querySelectorAll('.d-el').forEach(tr=>{const go=()=>{const s=tr.dataset.side,id=+tr.dataset.id;st.matte[s]=st.matte[s]===id?null:id;dRedraw();};tr.onclick=go;
  tr.onfocus=()=>{(S.dElTab||(S.dElTab={}))[tr.dataset.side]=+tr.dataset.id;tr.closest('table').querySelectorAll('.d-el').forEach(x=>{x.tabIndex=x===tr?0:-1;});};
  tr.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();go();return;}if(e.key!=='ArrowDown'&&e.key!=='ArrowUp')return;e.preventDefault();const nx=e.key==='ArrowDown'?tr.nextElementSibling:tr.previousElementSibling;if(nx&&nx.classList.contains('d-el')){nx.focus();nx.scrollIntoView({block:'nearest'});}};});
 // plan: every change of the set dict takes an undo step first
 const c=dConcept(st);
 p.querySelectorAll('.d-bar').forEach(b=>{b.onpointerdown=dDragStart;b.onkeydown=e=>dBarKey(e,b);});
 p.querySelectorAll('.dMute').forEach(b=>b.onchange=()=>{dSnap(st);const k=b.dataset.name+'.skip';if(b.checked)st.set[k]=true;else delete st.set[k];dRedraw();});
 p.querySelectorAll('.dSolo').forEach(b=>b.onchange=()=>{dSnap(st);c.beats.forEach(x=>{if(b.checked&&x.name!==b.dataset.name)st.set[x.name+'.skip']=true;else delete st.set[x.name+'.skip'];});dRedraw();});
 dWireSet(p);
 p.querySelectorAll('.dKnob').forEach(el=>el.onchange=()=>{const k=c.knobs[+el.id.slice(2)];let x;if(el.type==='checkbox')x=el.checked;else if(el.getAttribute('inputmode')==='decimal'){x=parseFloat(el.value);if(isNaN(x))x=k.default;}else{try{x=JSON.parse(el.value);}catch(e){x=el.value;}}dSnap(st);dSetKey(st,k.set_key,k.base,dSetPath(dEff(st,k.set_key,k.base),k.path,x));dRedraw();});
 const ex=$('#dExtra');if(ex){ex.onfocus=()=>{ex.dataset.was=st.extra;};ex.oninput=()=>{st.extra=ex.value;const cm=$('#dCmd');if(cm)cm.textContent=dCommand(st,true);};ex.onchange=()=>{const now=st.extra;st.extra=ex.dataset.was||'';dSnap(st);st.extra=now;dRedraw();};}
 const lr=$('#dLastRound');if(lr)lr.onclick=()=>{const l=c&&c.last_round;if(!l)return;dSnap(st);Object.entries(l.knobs||{}).forEach(([k,x])=>{st.set[k]=x;});setMsg('loaded '+Object.keys(l.knobs||{}).length+' knobs from '+l.from,'ok');dRedraw();};
 // "clear all knobs" asks first, in the row: "no" holds the focus, Escape answers no (critique B, P2 8)
 const cl=$('#dClear');if(cl)cl.onclick=()=>{st.clearAsk=true;dRedraw();const no=$('#dClearNo');if(no)focusQuiet(no);};
 const cy=$('#dClearYes'),cn=$('#dClearNo');const answer=yes=>{st.clearAsk=false;if(yes){dSnap(st);st.set={};st.extra='';setMsg('every --set key and the extra lines cleared; Cmd-Z brings them back','ok');}dRedraw();const b=$('#dClear');if(b)focusQuiet(b);};
 if(cy)cy.onclick=()=>answer(true);if(cn)cn.onclick=()=>answer(false);[cy,cn].forEach(x=>{if(x)x.onkeydown=e=>{if(e.key==='Escape'){e.preventDefault();answer(false);}};});
 // render
 if(renderHosts().includes(S.stage)){wireCands(p);if(!S.vw.render)S.vw.render={cmp:'single',a:'frame',b:'last',wipe:50,onion:50,ab:'A'};showNewest();}
 // skeptic (the loop's panel and its request button), page and grades: the same calls as the next bar's
 wireReview(D_REVIEW,'#skGo','#dpGo','.dgSave','.dgSkip');
 // grades: one form per ungraded round, over that round's own renders
 const g=b=>{const x=dGr(st,+b.dataset.round);x.touched=true;return x;};
 p.querySelectorAll('.dgProp').forEach(b=>b.onchange=()=>{dGClip(g(b),b.dataset.name).props[b.dataset.prop]=b.checked;});
 p.querySelectorAll('.dgOk').forEach(b=>b.onchange=()=>{dGClip(g(b),b.dataset.name).acceptable=b.checked;});
 p.querySelectorAll('.dgNote').forEach(b=>b.oninput=()=>{dGClip(g(b),b.dataset.name).note=b.value;});
 p.querySelectorAll('.dgBest').forEach(b=>b.onchange=()=>{g(b).best[b.dataset.stem]=b.value;});
 p.querySelectorAll('.dgText').forEach(b=>b.oninput=()=>{g(b).text=b.value;});}
const D_REVIEW={hints:{ask:'control.request_skeptic',build:'control.director_page',override:'control.page_override',save:'control.director_grade',skip:'control.director_grade_skip'},brief:'#skBrief',words:n=>'.dgText[data-round="'+n+'"]',restart:'plan',fix:'change the plan',
 ask:()=>LOOP_REVIEW.ask(),
 build:without=>{const v=S.view,notes={};document.querySelectorAll('.dpLook,.dpFaults').forEach(i=>{const x=i.value.trim();if(!x)return;const n=notes[i.dataset.name]||(notes[i.dataset.name]={});n[i.classList.contains('dpLook')?'look':'faults']=x;});
  return sendReview('/page',{title:fieldOr('#dpTitle',pageTitle()),key:fieldOr('#dpKey',v.job.id+'_r'+(v.rounds.length+1)),head:fieldOr('#dpHead',''),keyframes:fieldOr('#dpKeyframes',''),notes,override:without||!!($('#dpOverride')||{}).checked},builtSays);},
 again:v=>({say:'Change the plan, then look at a draft.',act:dActs(stageIn(v,'render'))[0]}),
 save:async n=>{const g=dGr(dSt(),n);if(!g.touched){setMsg(g.seeded?'These are your picks of round '+g.from+'. Change one or type your words, then save.':'Tick a box, choose the best or type your words first.','bad');const el=document.querySelector('.dgText[data-round="'+n+'"]');if(el)el.focus();return null;}return sendReview('/picks',dPicks(dSt(),n),()=>'Round '+n+' is graded: the picks file is saved, with your words as you typed them.');},
 skip:n=>sendReview('/picks',{round:n,ungraded_by_his_word:true},()=>skippedSays(n))};
// a job made from two picked photos starts without a plan: his marks make the first one, by rule (jobs/marks_plan.py)
function dNoPlan(v){const m=v.director.painted.marked;return {key:'noplan',stage:'plan',say:m?'Make the first plan from your marks.':'Mark what becomes what on the two photos.',why:m?'It is made by rule. When your marks do not decide one, it says why.':'Paint most of photo A and the window it should sit in on photo B, in one colour. Two suns or lamps work too.',act:dMarksAct(v)};}
function dMarksAct(v){return {id:'dFromMarks',label:'make a plan from your marks',hint:'control.director_from_marks',off:v.director.painted.marked?'':'you have marked nothing yet',run:dFromMarks};}
async function dFromMarks(){const id=S.view.job.id,r=await api('/api/jobs/'+dEnc(id)+'/director/plan_from_marks',{});if(!S.view||S.view.job.id!==id)return;
 const st=dSt();dSnap(st);st.set={};st.pv=null;st.cid=null;st.ref=r.ref;S.sig=null;await openJob(id,true);
 setMsg([r.why].concat(r.notes,[r.words],r.left.map(x=>'Not in the plan: '+x.name+', '+x.why+'.')).join(' '));}
// single frames of the clip as it is set now, without a draft: [{frame, url, made}] (POST director/frames; runner/preview.py).
// The server reads the stored changes, so a caller waits for its change to be saved first. A question a newer one overtook
// rejects with extra.superseded, which a caller drops.
async function dPreviewFrames(frames){return (await api('/api/jobs/'+dEnc(S.view.job.id)+'/director/frames',{frames})).frames;}
// the next bar's rows: a draft first (the scene check beside it), the full render, then the review rows (next.js)
function dNext(v,p){const now=runningRow(v)||failedRow(v,p);if(now)return now;const s=stageIn(v,'render'),[draft,full]=dActs(s);
 if(!v.frozen_plans.length&&!v.plans.length)return dNoPlan(v);
 const c=dConcept(dSt()),cid=c?c.id:((v.frozen_plans[v.frozen_plans.length-1]||{}).concepts||[''])[0];
 if(!v.candidates.length)return {key:'draft',stage:'render',say:'Look at a quick draft'+(cid?' of '+cid:'')+'.',why:c?dFirst(c.idea):'A draft is small and stays off the review page.',act:draft,also:dActs(stageIn(v,'resolve'))};
 if(draftWaits(v)||!v.candidates.some(x=>x.kind==='full'))return {key:'full',stage:'render',say:'The draft is ready.',why:FULL_WHY,act:full,also:[{id:'editPlan',label:'change the plan',hint:'control.next_fix',run:()=>goStage('plan')}]};
 return reviewRow(v,p);}
// the timeline's drag: the middle moves the window, within 6 px of an end resizes it; rounded to 0.01, at least 0.02
// wide, inside 0 to 1 (director_ui.py:1042-1059); on release the window becomes <name>.window or end_window
let dDrag=null;
function dDragStart(e){const b=e.currentTarget;const st=dSt(),c=dConcept(st);if(!c)return;const r=dBeats(c)[+b.dataset.i];const w=dEff(st,r.key,r.base).map(Number);const rect=b.getBoundingClientRect();const x=e.clientX-rect.left;
 dDrag={r,w0:w,x0:e.clientX,W:$('#dTl').getBoundingClientRect().width,mode:x<6?'l':(x>rect.width-6?'r':'m'),el:b,cur:null};b.setPointerCapture(e.pointerId);b.onpointermove=dDragMove;b.onpointerup=dDragEnd;b.onpointercancel=b.onlostpointercapture=dDragCancel;e.preventDefault();}
// a cancelled pointer or a lost capture ends the drag where it started: the bar never follows a mouse with no button
// held (critique B, minor 2); after a release the capture's loss finds no drag and does nothing
function dDragCancel(){if(!dDrag)return;dDrag=null;dRedraw();}
function dClampWin(mode,w0,dx){let [a,b]=w0;const len=b-a;if(mode==='m'){a=Math.min(Math.max(0,a+dx),1-len);b=a+len;}else if(mode==='l'){a=Math.min(Math.max(0,a+dx),b-D_MIN_W);}else{b=Math.max(Math.min(1,b+dx),a+D_MIN_W);}return [Math.round(a*100)/100,Math.round(b*100)/100];}
function dDragMove(e){if(!dDrag)return;const w=dClampWin(dDrag.mode,dDrag.w0,(e.clientX-dDrag.x0)/dDrag.W);dDrag.cur=w;dDrag.el.style.left=(w[0]*100)+'%';dDrag.el.style.width=((w[1]-w[0])*100)+'%';dDrag.el.querySelector('.data').textContent=w[0].toFixed(2)+'–'+w[1].toFixed(2);}
function dDragEnd(){if(!dDrag)return;const d=dDrag;dDrag=null;if(d.cur){const st=dSt();dSnap(st);dSetKey(st,d.r.key,d.r.base,d.cur);}dRedraw();}
// the keyboard (critique B, P2 8): the arrows move a bar by 0.01, shift with the arrows its end, alt with the arrows
// its start, page up and page down the whole window by 0.1; each move is one undo step
const D_BAR_KEYS={ArrowLeft:-0.01,ArrowRight:0.01,PageDown:-0.1,PageUp:0.1};
function dBarKey(e,b){const dx=D_BAR_KEYS[e.key];if(dx===undefined||e.metaKey||e.ctrlKey)return;e.preventDefault();e.stopPropagation();const st=dSt(),c=dConcept(st);const r=dBeats(c)[+b.dataset.i];const w=dEff(st,r.key,r.base).map(Number);
 const mode=e.key.startsWith('Page')?'m':(e.shiftKey?'r':(e.altKey?'l':'m'));const nw=dClampWin(mode,w,dx);if(nw[0]===w[0]&&nw[1]===w[1])return;dSnap(st);dSetKey(st,r.key,r.base,nw);S.dFocusBar=+b.dataset.i;dRedraw();const nb=$('#dTl .d-bar[data-i="'+S.dFocusBar+'"]');if(nb)focusQuiet(nb);}
// Cmd-Z and Shift-Cmd-Z (Ctrl on another system) undo and redo a change of the set dict on the plan panel; a text field
// keeps its own undo for the text typed in it
document.addEventListener('keydown',e=>{if(!S.view||S.view.job.flow!=='director'||S.stage!=='plan'||!(e.metaKey||e.ctrlKey)||e.altKey||e.key.toLowerCase()!=='z')return;if(e.target.matches('input:not([type=checkbox]),textarea,select'))return;
 e.preventDefault();const st=dSt();if(dStep(st,!e.shiftKey)){setMsg((e.shiftKey?'redone':'undone')+': the set dict holds '+Object.keys(dAllSet(st)).length+' keys','ok');const fk=focusKey($('#dBody'));dRedraw();if(fk)restoreFocus($('#dBody'),fk);}});
// ---------------------------------------------------------------- the viewer's entries for a director render
function dSources(){const v=S.view,out=[];if(!v)return out;const r=S.render;
 if(r&&vhost()==='render'){const n=r.frames_available||r.frames||0;const t=(r.frames_tags||[])[S.frame]||{};out.push({id:'frame',label:'frame f '+S.frame+' of '+candLabel(r),url:r.frame_url+S.frame,gen:!!t.generated});if(n){out.push({id:'first',label:'frame 0: A exactly',url:r.frame_url+0});out.push({id:'last',label:'frame '+(n-1)+': B exactly',url:r.frame_url+(n-1)});}}
 const rv=v.resolve;if(rv){out.push({id:'canvasA',label:'canvas_A.png of the resolve',url:rv.urls.canvas_A});out.push({id:'canvasB',label:'canvas_B.png of the resolve',url:rv.urls.canvas_B});}
 if(S.shown)out.push({id:'shown',label:'shown: '+S.shown.label,url:S.shown.url});
 return out;}
function dCandRow(c){const sel=!!(S.cand&&S.cand.kind===c.kind&&S.cand.name===c.name);
 return '<button class="cand" data-kind="'+c.kind+'" data-name="'+esc(c.name)+'" data-hint="control.candidate" aria-selected="'+sel+'"><span class="nm"><span class="label">'+esc(c.name)+'</span>'+(c.kind==='draft'?chip('draft '+c.draft,'info'):(c.unjudged?chip('no second look yet','info','chip.unjudged'):chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok')))+'</span><span class="dt">'+esc(c.frames)+' f · '+esc(c.seconds)+' s · motion '+esc(c.motion_median_px!=null?c.motion_median_px:'—')+' px · B first f '+esc(c.b_inside_first!=null?c.b_inside_first:'—')+(c.generated_share?' · '+Math.round(c.generated_share*100)+'% generated':'')+' · '+esc((c.md5_mp4||'').slice(0,8))+'</span></button>';}
// one plot on the shared axis: the points at their own frame index (a pairwise series between frame j and j + 1). The
// title, the unit and the plot's one "?" sit on a line above it, and the tick labels hold at most five characters, so
// none is cut left of the axis (critique B, P2 1 and minor 10; the drive's defect 5: "100.00 %" read ".00 %")
function dTick(v){const a=Math.abs(v);return a===0?'0':a>=100?v.toFixed(0):a>=10?v.toFixed(1):a>=1?v.toFixed(2):v.toFixed(3);}
function dPlot(title,unit,hint,pts,o){const W=plotW(),H=96,x0=40,x1=W-10,y0=8,y1=H-20;const r=S.render;const n=r.frames_available||r.frames||1;const k=o.scale||1;
 const vals=pts.map(p=>p[1]*k);const maxv=Math.max(o.bar?o.bar*k*1.25:0,...vals,1e-9);const yOf=v=>y1-(v/maxv)*(y1-y0);const xp=p=>xOf(o.pairwise?p[0]+0.5:p[0]);
 let s='<div class="d-plot"><div class="d-ptitle label">'+esc(title)+(unit?' <span class="muted">('+esc(unit)+')</span>':'')+hintBtn(hint)+'</div><svg viewBox="0 0 '+W+' '+(H+18)+'" width="'+W+'" height="'+(H+18)+'" style="width:100%;height:auto" aria-label="'+esc(title)+'"><line x1="'+x0+'" y1="'+y1+'" x2="'+x1+'" y2="'+y1+'" stroke="'+LINE+'"/><line x1="'+x0+'" y1="'+y0+'" x2="'+x0+'" y2="'+y1+'" stroke="'+LINE+'"/>';
 [0,maxv/2,maxv].forEach(v=>{s+=svgText(x0-4,yOf(v)+4,dTick(v),{anchor:'end',mono:true});});
 (o.bands||[]).forEach(i=>{const xa=xOf(i),xb=xOf(i+1);s+='<rect x="'+xa.toFixed(1)+'" y="'+y0+'" width="'+Math.max(1,xb-xa).toFixed(1)+'" height="'+(y1-y0)+'" fill="'+FAILED+'" opacity=".22"><title>'+esc(o.bandTitle||'')+' '+i+'</title></rect>';});
 (o.ticks||[]).forEach(i=>{const x=xOf(i+0.5).toFixed(1);s+='<line x1="'+x+'" y1="'+y0+'" x2="'+x+'" y2="'+(y1+8)+'" stroke="'+FAILED+'" stroke-width="2"><title>'+esc(o.tickTitle||'')+' '+i+'</title></line>';});
 if(o.bar!=null){const y=yOf(o.bar*k).toFixed(1);s+='<line x1="'+x0+'" y1="'+y+'" x2="'+x1+'" y2="'+y+'" stroke="'+FAILED+'" stroke-dasharray="4 4"/>'+svgText(x1,+y-3,o.barText,{anchor:'end',fill:FAILED});}
 (o.marks||[]).forEach(m=>{const x=xOf(m.at).toFixed(1);s+='<line x1="'+x+'" y1="'+y0+'" x2="'+x+'" y2="'+y1+'" stroke="'+m.col+'" stroke-width="1.5" stroke-dasharray="'+(m.dash||'')+'"><title>'+esc(m.title)+'</title></line>'+(+x>W*0.7?svgText(+x-3,y0+10,m.label,{fill:m.col,anchor:'end'}):svgText(+x+3,y0+10,m.label,{fill:m.col}));});
 (r.frames_tags||[]).forEach(t=>{if(t.generated){const xa=xOf(t.i-0.5),xb=xOf(t.i+0.5);s+='<rect x="'+xa.toFixed(1)+'" y="'+(y1+3)+'" width="'+(xb-xa).toFixed(1)+'" height="5" fill="'+GEN+'" opacity=".8"/>';}});
 (r.owner_frames||[]).forEach(f=>{const x=xOf(f.frame).toFixed(1);s+='<line x1="'+x+'" y1="'+y0+'" x2="'+x+'" y2="'+y1+'" stroke="'+FAILED+'" opacity=".7"><title>marked: '+esc(f.note||'')+'</title></line>';});
 if(pts.length)s+='<polyline points="'+pts.map(p=>xp(p).toFixed(1)+','+yOf(p[1]*k).toFixed(1)).join(' ')+'" fill="none" stroke="'+TEXT+'" stroke-width="1.5"/>';
 s+='<line class="cursor" x1="'+xOf(S.frame)+'" y1="'+y0+'" x2="'+xOf(S.frame)+'" y2="'+(y1+8)+'" stroke="'+AMBER+'" stroke-width="1.5"/>';
 for(let i=0;i<n;i+=Math.max(1,Math.round(n/18)))s+=svgText(xOf(i),H+14,String(i),{anchor:'middle',fill:FAINT,mono:true});
 return s+'</svg></div>';}
function dPlots(){const r=S.render;const p=$('#plots');if(!r||!p||!r.series)return;const s=r.series;
 const beats=(r.frames_tags||[]).find(t=>t.beats&&t.beats.length);const first=r.series.b_inside.first;
 let h=dPlot('motion_px: the mean flow between frames; pauses (band) and jumps (tick) by the renderer\'s rule','px','info.motion_px',s.motion_px.points,{pairwise:true,bands:s.motion_px.pauses,bandTitle:'pause at entry',ticks:s.motion_px.jumps.map(j=>j-0.5),tickTitle:'jump at entry'});
 h+=dPlot('steps decoded from the mp4: the mean absolute difference between frames','levels','info.steps_decoded',s.steps.points,{pairwise:true});
 h+=dPlot('b_inside: the share of A\'s region where B shows','%','info.b_inside',s.b_inside.points,{scale:100,marks:[first!=null?{at:first,col:FAILED,label:'first above 1 %: f '+first,title:'b_inside_first'}:null,beats?{at:beats.i,col:MUTED,dash:'3 3',label:'first beat',title:'the first frame of a beat'}:null].filter(Boolean)});
 h+=dPlot('residual_edges: edges in neither photo, share of pixels','%','info.residual_edges',s.residual_edges.points,{scale:100,bar:s.residual_edges.bar,barText:'0.2 % bar (rule 5)'});
 if(s.halo)h+=dPlot('halo: the largest step round the luminary','levels','info.halo_step_max',s.halo.points.map(q=>[q[0],q[1]]),{});
 h+='<p class="muted label" style="margin:4px 0 0 40px">generated frames (violet): the frames a keyframe chain draws carry model-made pixels</p>';
 p.innerHTML=h;p.querySelectorAll('svg').forEach(svg=>svg.onclick=e=>{const rect=svg.getBoundingClientRect();const W=plotW();const x=(e.clientX-rect.left)/rect.width*W;const n=r.frames_available||r.frames||1;const i=Math.round((x-40)/(W-50)*(n-1));S.frame=Math.max(0,Math.min(n-1,i));showFrame();});}
function dShare(x){return x==null?'—':(+x).toString()+' ('+(100*x).toFixed(2)+' %)';}
function dMeasures(r){const ms=r.measures||[];
 // two rows per measure in the 320 px inspector: the key and the value, then the verdict and the bar's sentence under
// them, so nothing is cut (critique B, P2 1; the drive's defect 4: the table ran 351 px and "past bar" read "pa")
let h='<section><h3>Measures '+hintBtn('info.residual_edge_max')+'</h3><table class="d-meas">'+ms.map(m=>{const list=Array.isArray(m.value);const val=list?(m.value.length?m.value.map(x=>typeof x==='object'?x.name+': '+x.why:x).join(', '):'none'):(m.value==null?'—':(/share/.test(m.unit)?dShare(m.value):m.value));const unit=list||m.value==null||/share/.test(m.unit)?'':m.unit,long=list&&val.length>16;
  const verdict=m.bar&&m.past!=null?(m.past?chip('past bar','bad'):chip('within','ok')):'';const under=verdict||m.bar||long;
  return '<tr class="'+(under?'d-m1':'')+'"><td>'+esc(m.key)+hintBtn(m.hint)+'</td><td class="num">'+esc(long?m.value.length:val)+(unit?'<span class="unit">'+esc(unit)+'</span>':'')+'</td></tr>'+(under?'<tr class="d-m2"><td colspan="2">'+(long?'<span class="data small">'+esc(val)+'</span>':'')+verdict+(m.bar?' <span class="muted">'+esc(m.bar.text)+'</span>':'')+'</td></tr>':'');}).join('')+'</table></section>';
 return h;}
function dRecord(r){const pv=r.provenance||{};let h='<section><h3>Provenance</h3><div class="data" style="font-size:.75rem;word-break:break-all">renderer md5 '+esc(pv.renderer_md5||'')+hintBtn('info.renderer_md5')+'<br>record script md5 '+esc(pv.script_md5||'—')+'<br>transitions md5 '+esc(pv.transitions_md5||'')+hintBtn('info.transitions_md5')+'<br>plan '+esc(pv.plan||'')+'<br>plan sha256 '+esc(pv.plan_sha256||'')+hintBtn('info.plan_sha256')+'<br>mp4 md5 '+esc(r.md5_mp4||'')+'</div></section>';
 h+='<section><h3>Knobs of this render '+hintBtn('info.knobs')+'</h3><div class="data" style="font-size:.75rem;word-break:break-all">'+esc(JSON.stringify(r.knobs||{}))+'</div>'+((r.generated_layers||[]).length?'<p>'+chip('generated','gen')+' <span class="muted">'+esc(r.generated_layers.map(g=>g.name+': '+g.keyframes.join(', ')).join('; '))+'</span></p>':'')+'</section>';
 return h;}
// ---------------------------------------------------------------- the new-job form: a pair a plan names
// its own form under #flowForms, so the pair's form there survives it, and closeForms() first (critique B, minor 1)
async function dNewJob(){let f=$('#dNewForm');
 if(!f){$('#flowForms').insertAdjacentHTML('beforeend','<div id="dNewForm" class="newform" hidden><div class="field wide"><label class="label" for="dPair">a photo pair with a plan</label><select id="dPair" data-hint="control.director_pair"><option value="">loading…</option></select><div id="dPairInfo" class="muted small"></div></div><div class="field"><span class="label">or photo A of your own '+hintBtn('control.director_photos')+'</span><div id="dPa" tabindex="-1"></div></div><div class="field"><span class="label">and photo B</span><div id="dPb" tabindex="-1"></div></div><div class="acts"><button class="btn primary" id="dNewGo" data-hint="control.first_cut">make a first cut</button><button class="btn ghost" id="dNewCancel" data-hint="control.director_new_job">cancel</button></div><div id="dNewErr" class="formerr" role="alert"></div></div>');
  f=$('#dNewForm');$('#dNewCancel').onclick=()=>closeForms(true);
  [['#dPa','photo A','prompt.photo_a'],['#dPb','photo B','prompt.photo_b']].forEach(([q,w,prompt])=>drawPicked($(q),[],{kind:'photo',prompt,label:'choose '+w+'…',aria:w,onpick:()=>clearErr($(q))}));
  // two photos of his own win over the pair in the list; one alone is refused at the field that is empty
  const go=$('#dNewGo');go.onclick=()=>busy(go,()=>{const a=$('#dPa').picked[0]||'',b=$('#dPb').picked[0]||'';return makeJob($('#dNewErr'),a||b?{flow:'director',a,b}:{flow:'director',pair:$('#dPair').value},null,{fixture:'#dPair',a:'#dPa',b:'#dPb'});});}
 openForm('director',f,'#dPair');const sel=$('#dPair');if(sel.dataset.loaded)return;
 let pairs=[];try{pairs=await api('/api/pairs');}catch(e){$('#dNewErr').textContent=e.message;return;}
 const ph=p=>p.photos?['A','B'].map(s=>{const x=p.photos[s];return s+' '+x.file+(x.layers?' · '+x.elements+' elements, '+x.mattes+' mattes':' · no layer table');}).join('; '):(p.missing||'photos missing');
 sel.innerHTML=pairs.map(p=>'<option value="'+esc(p.pair)+'">'+esc(p.pair)+' · '+p.plans.length+' plan'+(p.plans.length===1?'':'s')+'</option>').join('');sel.dataset.loaded='1';
 const info=()=>{const p=pairs.find(x=>x.pair===sel.value);$('#dPairInfo').textContent=p?ph(p)+'; plans '+p.plans.join(', '):'';};sel.onchange=info;info();}
const DIR_BODIES={import:dImport,verdict:dVerdict,resolve:dResolve,plan:dPlan,render:dRender};
Object.assign(flowEntry('director'),{
 panels:Object.assign(Object.fromEntries(Object.entries(DIR_BODIES).map(([k,f])=>[k,dBody(k,f)])),{skeptic:panelSkeptic,page:dPage,grades:dGrades}),
 wire:dWire,sources:dSources,candRow:dCandRow,plots:dPlots,measures:dMeasures,record:dRecord,newJob:dNewJob,inputsWord:'photos',hosts:['render'],
 start:{order:3,title:'Direct a planned clip',takes:'a photo pair with a plan, or two photos you mark',word:'directed clip'},
 groups:[['Prepare',['import','resolve']],['Make',['plan','render']],['Judge',['skeptic','page','grades']]],next:dNext,acts:dActs,review:D_REVIEW,
 settings:dSettings,wireSettings:dWireSettings,runKnobs:dRunKnobs,candActs:dCandActs,wireSide:dWireSide,
 graph:{hosts:['render'],cost:{resolve:'A new folder under resolve/; nothing goes stale',render:'A new 480 draft under the tag the render panel holds',verdict:'The verdict folder is replaced'}}});
