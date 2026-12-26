// panels.js: the stage panels and wirePanel (the plan panel is plan.js).
'use strict';
// What a panel's rebuild keeps of its fields. A field's key holds everything that tells it from its neighbours: three boxes
// of one clip shared a key, so a tick on one of them vanished. A field with `data-own` is drawn from its flow's own state
// each time (the director's grades), and what stood in it before would only cover that (the critique of 2026-12-26, defect 1).
function formKey(el){const d=el.dataset,own=[d.name,d.round,d.knob,d.prop,d.k,d.stem].filter(Boolean);return el.id||el.className+'|'+(own.length?own.join('|'):el.value);}
function formFields(root){return root?[...root.querySelectorAll('input,textarea,select')].filter(el=>!('own' in el.dataset)):[];}
const isTick=el=>el.type==='checkbox'||el.type==='radio';
function snapForms(root){const m={};formFields(root).forEach(el=>{m[formKey(el)]=isTick(el)?el.checked:el.value;});return m;}
// an emptied field comes back empty too: the title he cleared stays cleared (critique B, minor 8)
function restoreForms(root,m){formFields(root).forEach(el=>{const k=formKey(el);if(!(k in m))return;if(isTick(el))el.checked=m[k];else if(el.type!=='range'&&m[k]!==undefined)el.value=m[k];});}
// The panel rebuilds by innerHTML: the typed values come back by restoreForms, and the focused element by its data
// attributes (Fable review F3); an element the async viewer draws later gets the focus when it appears. The skeptic, the
// page and the grades are three parts of one panel (2026-12-26), so a move between them opens a part and rebuilds nothing.
const JUDGE=['skeptic','page','grades'];
function panelKey(n){return JUDGE.includes(n)?'judge':n;}
function renderPanel(){const s=stageOf(S.stage);const p=$('#panel');if(!s){p.innerHTML='<div class="empty">This job\'s flow has no stage yet.</div>';S.panelStage=null;return;}const key=panelKey(S.stage),same=S.panelStage===key;const fk=same?focusKey(p):null;const keep=same?snapForms(p):{};S.panelStage=key;
 const panel=flowUI().panels[s.name];p.innerHTML=key==='judge'?judgePanel():(headInSide(s)?'':stageHead(s))+(panel?panel():plainPanel(s));restoreForms(p,keep);wirePanel();if(key==='judge')wireJudge();setMsg((S.msg||{}).text||'',(S.msg||{}).cls);
 if(fk&&!restoreFocus(p,fk))S.focusLater={k:fk,until:Date.now()+5000};}
// The judge panel: the clips on the left, or the review page as built; on the right the three parts, the open stage's
// part open and the others one line each with where they stand. The clip a grade is about is on screen beside its form.
function judgePanel(){const v=S.view,ui=flowUI(),any=v.candidates.length>0,page=v.page.exists&&S.jview==='page';
 const left=page?'<div class="vhead jvhead">'+judgeSwitch()+'</div><iframe class="jpage" title="the review page" src="'+esc(v.page.url)+'"></iframe>':(any?'<div id="viewerWrap"></div>':'<div class="empty">Nothing to judge yet. A full render goes here first.</div>');
 return '<div class="judge"><div class="jleft">'+left+'</div><div class="jside">'+JUDGE.filter(n=>stageOf(n)).map(n=>{const s=stageOf(n),draw=ui.panels[n];return '<details class="jpart" data-part="'+n+'"'+(n===S.stage?' open':'')+'><summary data-hint="stage.'+n+'"><h2>'+esc(s.title)+'</h2> '+(s.stale?chip(staleWord(s.stale_after),'info','chip.stale'):wordChip(tileWord(s)))+(detailWords(s)?' <span class="muted small" title="'+esc(s.detail)+'">'+esc(detailWords(s))+'</span>':'')+'</summary><div class="jbody">'+(draw?draw():plainPanel(s))+(s.latest?pageRecord(s):'')+'</div></details>';}).join('')+'</div></div>';}
// what the left side shows: the clips, or the review page once one is built
function judgeSwitch(){return S.view.page.exists?seg([['clip','clips','control.judge_clips'],['page','review page','control.judge_page']],S.jview==='page'?'page':'clip','data-jview','what to look at'):'';}
// the page stage's record, which the inspector shows for every other stage: here it folds under the page's own part
function pageRecord(s){return '<details class="more" data-fold="record"'+(S.fold.record?' open':'')+'><summary data-hint="region.record">record</summary>'+recordBody(s)+'</details>';}
function openPart(name){document.querySelectorAll('#panel .jpart').forEach(d=>{d.open=d.dataset.part===name;});const d=document.querySelector('#panel .jpart[data-part="'+name+'"]');if(d)d.scrollIntoView({block:'nearest'});}
function wireJudge(){const p=$('#panel');p.onclick=e=>{const b=e.target.closest('[data-jview]');if(b&&S.jview!==b.dataset.jview){S.jview=b.dataset.jview;renderPanel();}};
 // a press on a part's line opens it as its tile does; a press on the open one folds it
 p.querySelectorAll('.jpart>summary').forEach(m=>{m.onclick=e=>{const d=m.parentElement;if(e.target.closest('.hint')||d.open)return;e.preventDefault();selectStage(d.dataset.part);};});
 wireRecord(p,stageOf('page'));}
// The stage's head: its name, its state in a word, what it holds and how long it took. A render's stands in the side
// column, so the frame starts where the panel does.
// a part you folded or opened stays so when the panel is drawn again (the toggle event does not bubble, so it is caught)
$('#panel').addEventListener('toggle',e=>{const f=e.target.dataset&&e.target.dataset.fold;if(f&&f!=='record')S.fold[f]=e.target.open;},true);
function headInSide(s){return AXIS_STAGES.includes(s.name)&&S.view.candidates.length>0;}
function stageHead(s,side){const w=tileWord(s);return '<div class="head"><h2>'+esc(s.title)+' '+hintBtn('stage.'+s.name)+'</h2>'+(s.stale?chip(staleWord(s.stale_after),'info','chip.stale'):wordChip(w))+(s.detail&&!side?'<span class="muted headdetail" title="'+esc(s.detail)+'">'+esc(detailWords(s))+'</span>':'')+(s.wall_s!=null&&!side?'<span class="muted data">'+esc(fmtS(s.wall_s))+'</span>':'')+(s.kind==='script'&&s.name!=='page'&&(s.knobs.length||(flowUI().settings||(()=>null))(s))?'<button class="btn ghost tosettings" data-settings="'+esc(s.name)+'" data-hint="control.next_settings">settings'+(flowUI().brief&&flowUI().brief(s)?': '+esc(flowUI().brief(s)):'')+'</button>':'')+(s.reason&&s.name!=='verdict'?'<span class="muted" title="'+esc(s.reason)+'">'+esc(plainReason(s.reason))+'</span>':'')+'</div>';}
// A run's reason in the page's words: without the tool's "FAILED:" or an exception's class name, a long path by its last
// part; the record in the inspector keeps the line as the log has it.
// under 1280 px the settings sit below the panel; the head's button goes to them there (shell.css shows it)
$('#panel').addEventListener('click',e=>{const b=e.target.closest('[data-settings]');if(b)openFold(b.dataset.settings,'settings');});
function plainReason(r){return String(r||'').replace(/^FAILED:\s*/,'').replace(/^[\w.]*(?:Error|Exception): (?=[^'"])/,'').replace(/(?:[\w.-]+)?(?:\/[^\/\s]+){3,}\/([^\/\s]+)/g,'$1');}
// a stage's detail in plain words where the script's own are keys (the critique's word table); the raw text is its title
function detailWords(s){const d=String(s.detail||'');if(s.state==='none')return '';
 if(s.name==='registration'&&S.view.prep&&S.view.prep.frames.every(f=>!f.method))return S.view.prep.n+' stills pinned by hand · '+(S.view.prep.canvas||[]).join('×');
 if(s.name==='registration')return d.replace(/\bk(\d+) identity\b(; )?/g,'').replace(/^ · /,'').replace(/\bk(\d+) sift\+magsac( \+ lock)? (\d+) inl\./g,(m,k,l,x)=>'still '+k+' fitted'+(l?' and locked':'')+', '+x+' matched points');
 if(s.name==='relation'&&S.view.relation)return d.replace(/^class (\w) at \d+ px/,(m,c)=>'class '+c+', '+classWords(c)).replace(/(\d+) inliers/,'$1 matched points');
 if(s.name==='readers')return d.replace(/^Lab>14 (.*)$/,(m,x)=>x.split(', ').map(y=>Math.round(parseFloat(y))+' %').join(', ')+' of the picture changed');
 if(s.name==='probe'){const m=/^rife dexp ([\d. /]+)(.*)$/.exec(d);return m?'ghosting up to '+Math.round(100*Math.max(...m[1].split('/').map(Number)))+' % (RIFE) '+m[2]:d;}
 if(s.name==='skeptic')return s.state==='waiting'?d.replace(/^\S+ · /,''):'';
 return d.replace(/; unjudged: .*$/,'').replace(/(\d+) frozen( plans?)?( plans available)?/,'$1 in the plan library').replace('frozen plans available','the plan library holds others').replace(/^md5 \w+… · /,'').replace(/^(round \d+): ungraded( by his word)?$/,'$1');}
// A stage's own sentence opens from the "?" beside its name. It is written for whoever knows the scripts, and it stood as
// the first paragraph of three first screens (the critique of 2026-12-26, finding 13); the bar says what to do, and the
// photos show what it is done to.
const SHOWN_PHOTO=/\.(jpe?g|png|webp|bmp|tiff?)$/i;
function photoUrl(v,i){return v.job.adopted||!SHOWN_PHOTO.test(((v.job.inputs[i]||{}).name)||'')?null:'/api/jobs/'+encodeURIComponent(v.job.id)+'/photo/'+i+'.jpg';}
function photoFigures(v,words){return '<div class="photos">'+v.job.inputs.slice(0,10).map((i,k)=>{const u=photoUrl(v,k),w=words?words[k]:'still '+k;return '<figure>'+(u?'<img src="'+esc(u)+'" alt="'+esc(w)+'">':'<div class="nopic muted">This format shows after the first run.</div>')+'<figcaption><b>'+esc(w)+'</b> <span class="muted">'+esc(i.name)+'</span></figcaption></figure>';}).join('')+'</div>';}
// a stage whose flow registers no panel for it: its sentence (the inspector holds its knobs, record and command)
function plainPanel(s){return '<p class="muted">'+esc(s.what)+'</p>';}
// the registration, readers and probe panels: the tables beside the viewer when the window is wide, else under it
function hostGrid(main){return '<div class="hostgrid"><div class="hostmain">'+main+'</div><div class="hostview" id="viewerWrap"></div></div>';}
function panelImport(){const v=S.view;const ws=stageOf('import').warnings||[];return (ws.length?'<p>'+ws.map(w=>chip(w.text,'info',w.key)).join(' ')+'</p>':'')+'<table><tr><th>#</th><th>still</th><th>sha256</th><th>bytes</th><th>native</th></tr>'+v.job.inputs.map((i,k)=>'<tr><td class="num">'+k+'</td><td>'+esc(i.name)+'</td><td class="data">'+esc(i.sha256.slice(0,16))+'…</td><td class="num">'+i.bytes+'</td><td class="num">'+(i.native?i.native.join('×'):'—')+'</td></tr>').join('')+'</table><p class="muted">Read from '+esc(v.job.source_folder||v.job.adopted_from||'')+(v.job.adopted?'':', linked under raw/'+esc(v.job.seq)+'/ in capture order')+'. '+(v.job.adopted?'Adopted: the prep and the renders are read in place; the studio\'s records live in '+esc(v.job.id)+'.':'')+'</p>';}
function panelRegistration(){const v=S.view,pr=v.prep;let h='';if(!pr)return v.job.adopted?'<p class="empty">An older run folder without its line-up.</p>':photoFigures(v);const left=notLinedUp(v);
 h+='<div class="stills">'+pr.frames.map(f=>'<figure><img src="/api/jobs/'+esc(v.job.id)+'/thumb/still/'+f.i+'" alt="k'+f.i+'"><figcaption>k'+f.i+' · '+(left.includes(f.i)?chip('not lined up','bad','chip.not_lined_up'):esc(f.method))+(f.inliers?' · '+f.inliers+' inliers':'')+(f.cc?' · cc '+f.cc:'')+'</figcaption></figure>').join('')+'</div>';
 h+='<table style="margin-top:12px"><tr><th>still</th><th>method '+hintBtn('prep.method')+'</th><th>inliers '+hintBtn('prep.inliers')+'</th><th>matches</th><th>scale '+hintBtn('prep.scale_to_canvas')+'</th><th>lock shift (px) '+hintBtn('prep.lock')+'</th><th>windows: offset before the lock, correlation</th></tr>'+pr.frames.map(f=>'<tr><td>k'+f.i+'</td><td>'+esc(f.method)+(left.includes(f.i)?' '+chip('not lined up','bad','chip.not_lined_up'):'')+'</td><td class="num">'+(f.inliers??'—')+'</td><td class="num">'+(f.matches??'—')+'</td><td class="num">'+(f.scale_to_canvas??'—')+'</td><td class="num">'+(f.lock?esc(f.lock.shift_px.join(', ')):'—')+'</td><td class="data">'+(f.lock?f.lock.windows.map((w,k)=>'['+w.join(',')+'] ('+f.lock.offsets_px[k].join(', ')+') r '+f.lock.corr[k]).join('<br>'):'—')+'</td></tr>').join('')+'</table>';
 // a prep that loop_pin.py wrote names no reference frame, no crop and no fit settings: each part prints only when the
 // file holds it (leftover N2: the panel called join on null and drew nothing)
 h+='<p class="muted prepline">'+[pr.reference!=null&&pr.reference_size?'canvas: frame '+pr.reference+' ('+pr.reference_size.join('×')+')'+(pr.crop?', the common crop ['+pr.crop.join(', ')+']':'')+' → '+(pr.canvas||[]).join('×')+' '+hintBtn('prep.canvas'):(pr.canvas?'canvas '+pr.canvas.join('×')+' '+hintBtn('prep.canvas'):''),pr.long!=null?'long edge '+pr.long:'',pr.cuts?'cuts ['+pr.cuts.join(', ')+']':'',pr.bg_depth!=null?'far-field gate '+pr.bg_depth:'',pr.min_inliers!=null?'inlier floor '+pr.min_inliers:'','depth maps: '+(pr.depth_maps.length?pr.depth_maps.join(', '):'none'),'lock windows: '+esc(pr.lock_window||'none')].filter(Boolean).join(' · ')+'</p>';
 h+=fitsTable(pr);
 return hostGrid(h);}
function sgn(x){return x==null?'—':(x>0?'+':x<0?'−':'')+Math.abs(x).toFixed(2);}
function fitsTable(pr){const fs=pr.fits;let h='';
 if(!fs)return '<p class="muted">No named windows were measured: type them in the setting "windows" (name:x0,y0,x1,y1;… in frame-0 px before the crop) and line the stills up again '+hintBtn('prep.windows')+'</p>';
 h+='<h3 style="margin-top:16px">Windows under each fit '+hintBtn('prep.fits')+'</h3>';
 fs.frames.forEach(f=>{h+='<div class="label muted">k'+f.i+' · '+esc(f.method||'')+' · lock shift <span class="data">'+(f.lock_shift?f.lock_shift.map(sgn).join(', ')+'</span> px':'none</span>')+' '+hintBtn('prep.lock')+'</div>';
  h+='<table class="fits"><tr><th rowspan="2">window '+hintBtn('prep.windows')+'</th><th rowspan="2">box, frame-0 px</th>'+f.fits.map(x=>'<th colspan="3" class="fit">'+esc(x)+'</th>').join('')+'</tr><tr>'+f.fits.map(()=>'<th class="num g0">dx <span class="unit">px</span></th><th class="num">dy <span class="unit">px</span></th><th class="num">corr</th>').join('')+'</tr>';
  f.rows.forEach(r=>{h+='<tr><td>'+esc(r.name)+'</td><td class="data">'+esc((r.box||[]).join(','))+'</td>'+f.fits.map(x=>{const c=r.cells[x];if(!c)return '<td class="num muted g0">—</td><td class="num muted">—</td><td class="num muted">—</td>';return '<td class="num g0">'+sgn(c.dx)+(c.edge?chip('edge','bad'):'')+'</td><td class="num">'+sgn(c.dy)+'</td><td class="num">'+(c.corr!=null?(+c.corr).toFixed(3):'—')+'</td>';}).join('')+'</tr>';});
  h+='<tr class="largest"><td colspan="2">largest offset '+hintBtn('prep.largest_offset')+'</td>'+f.fits.map(x=>{const l=f.largest[x];return '<td class="num g0" colspan="3">'+(l?(+l.px).toFixed(2)+'<span class="unit">px</span> <span class="muted">'+esc(l.name)+'</span>'+(l.edge?chip('edge','bad'):''):'—')+'</td>';}).join('')+'</tr></table>';});
 if(fs.unmeasured.length)h+='<p class="muted">Not measured (a cut, or a frame the prep left alone): '+fs.unmeasured.map(i=>'k'+i).join(', ')+'</p>';
 if(pr.windows_jpg)h+='<div class="fitsfoot"><button class="btn ghost" data-show="'+esc(pr.windows_jpg)+'" data-label="windows.jpg" data-hint="control.show">show windows.jpg</button>'+hintBtn('prep.windows_jpg')+'</div>';
 return h;}
function panelReaders(){const v=S.view,rd=v.readers,s=stageOf('readers');let h='';
 // a later registration moved the prep, and the readers' folder inside it, aside: the panel names where (critique A2, P2 4)
 if(s.stale)h+='<div class="msg">Out of date: the readers ran on the stills as they were lined up before'+(s.moved_to?', and their outputs moved with it to <span class="data">'+esc(s.moved_to)+'</span>':' (moved to in/'+esc(v.job.seq)+'_prev_…)')+'; read them again.</div>';
 if(!v.script_flags.readers)h+='<div class="msg">loop_seq.py has no readers command yet (its --help does not list it): the stage waits for it.</div>';
 if(!rd)return h+(s.latest&&!s.moved_to?'<div class="empty">These stills have no readings yet.</div>':'');
 h+='<table><tr><th>still</th><th>size</th><th>faces '+hintBtn('readers.faces')+'</th><th>grey mean</th><th>clipped high / low (px)</th><th>focus '+hintBtn('readers.laplacian_var')+'</th><th>depth min / mean / max</th></tr>'+(rd.stills||[]).map(s=>'<tr><td>'+esc(s.still)+'</td><td class="num">'+(s.size||[]).join('×')+'</td><td class="num">'+(s.faces||[]).length+'</td><td class="num">'+s.mean_level+'</td><td class="num">'+s.clipped_high_px+' / '+s.clipped_low_px+'</td><td class="num">'+s.laplacian_var+'</td><td class="num">'+(s.depth_stats?[s.depth_stats.min,s.depth_stats.mean,s.depth_stats.max].join(' / '):'—')+'</td></tr>').join('')+'</table>';
 h+='<table style="margin-top:12px"><tr><th>pair</th><th>Lab above 14 '+hintBtn('readers.lab_above_14')+'</th><th>Lab above 30</th></tr>'+(rd.pairs||[]).map(p=>'<tr><td>k'+p.a+' → k'+p.b+'</td><td class="num">'+(p.lab_above_14*100).toFixed(1)+'<span class="unit">%</span></td><td class="num">'+(p.lab_above_30*100).toFixed(1)+'<span class="unit">%</span></td></tr>').join('')+'</table>';
 h+='<div class="stills" style="margin-top:12px">'+(rd.stills||[]).map(s=>'<figure><img src="/api/jobs/'+esc(v.job.id)+'/file/in/'+esc(v.job.seq)+'/readers/'+esc((s.depth||'').replace('.npy','.jpg'))+'" alt="depth of '+esc(s.still)+'"><figcaption>depth of '+esc(s.still)+'</figcaption></figure>').join('')+'</div>';
 return hostGrid(h);}
function pct(x){return x==null?'—':(100*x).toFixed(2)+'<span class="unit">%</span>';}
function fmtLv(x){return x==null?'—':(+x).toFixed(2)+'<span class="unit">levels</span>';}
function panelProbe(){const v=S.view,pv=v.probe,s=stageOf('probe');let h='';
 if(s.stale)h+='<div class="msg">Out of date: the probe read the stills as they were lined up before (moved to in/'+esc(v.job.seq)+'_prev_…).</div>';
 if(!pv)return h+'<div class="empty">It takes about 3 s for one pair of stills at 960 px.</div>';
 h+='<p class="muted"><span class="data">'+esc((pv.size||[]).join('×'))+'</span> px at a long edge of <span class="data">'+esc(pv.long)+'</span> px'+(pv.rife_version?' · RIFE '+esc(pv.rife_version):'')+' · <span class="data">'+esc(pv.seconds)+'</span> s '+hintBtn('control.probe')+'</p>';
 if(pv.rife_skipped)h+='<div style="margin:8px 0">'+chip('rife skipped','bad')+' <span class="muted">'+esc(pv.rife_skipped)+'</span></div>';
 pv.pairs.forEach((p,pi)=>{const ts=(p.methods[0]&&p.methods[0].frames.map(f=>f.t))||pv.t||[];
  // the first pair is open; each one after it folds, since a pair takes about 4,260 px of height (T106)
  h+='<details class="probepair"'+(pi?'':' open')+'><summary data-hint="control.probe"><h3>k'+p.a+' → k'+p.b+' <span class="muted label">the change matte covers '+pct(p.matte_share)+' of the frame · '+p.faces+' face box'+(p.faces===1?'':'es')+'</span></h3></summary>';
  h+='<table class="dexp"><tr><th rowspan="2">method</th><th class="grp" colspan="'+ts.length+'">double exposure inside the change matte '+hintBtn('measure.probe_dexp')+'</th><th class="grp" colspan="'+ts.length+'">over the whole frame</th><th class="grp" colspan="2">step at t 0.5 '+hintBtn('measure.probe_step')+'</th></tr><tr>'+ts.map((t,k)=>'<th class="num'+(k?'':' g0')+'">t '+t+'</th>').join('')+ts.map((t,k)=>'<th class="num'+(k?'':' g0')+'">t '+t+'</th>').join('')+'<th class="num g0">to k'+p.a+'</th><th class="num">to k'+p.b+'</th></tr>';
  p.methods.forEach(m=>{const mid=m.frames.find(f=>f.t===0.5)||m.frames[Math.floor(m.frames.length/2)]||{};h+='<tr><td>'+esc(m.method)+(m.flow?' <span class="muted data">'+esc(m.flow)+'</span>':'')+'</td>'+m.frames.map((f,k)=>'<td class="num'+(k?'':' g0')+'">'+pct(f.dexp)+'</td>').join('')+m.frames.map((f,k)=>'<td class="num'+(k?'':' g0')+'">'+pct(f.dexp_frame)+'</td>').join('')+'<td class="num g0">'+fmtLv(mid.step_a)+'</td><td class="num">'+fmtLv(mid.step_b)+'</td></tr>';});
  // RIFE draws its in-betweens: the strip and the crops at t carry the violet mark (critique A2, P2 7)
  h+='</table><div class="probestrips">'+p.methods.map(m=>'<figure'+(m.method==='rife'?' class="gen"':'')+'><img src="'+esc(m.strip)+'" alt="'+esc(m.method)+' in-betweens of k'+p.a+' and k'+p.b+'"><figcaption>'+esc(m.method)+' · t '+m.frames.map(f=>f.t).join(' · ')+(m.method==='rife'?' '+chip('generated','gen'):'')+hintBtn('measure.probe_strips')+'<button class="btn ghost" data-show="'+esc(m.strip)+'" data-label="'+esc('probe '+m.method+' k'+p.a+'–k'+p.b)+'" data-hint="control.show">show</button></figcaption></figure>').join('')+'</div>';
  if(p.crops.length)h+='<h3 style="margin-top:12px">Face crops at 1:1 '+hintBtn('measure.probe_crops')+'</h3><div class="croprows">'+p.crops.map(c=>{const gen=c.method==='rife';const cells=[[c.a,'k'+p.a,false]].concat(c.mid.map((u,k)=>[u,'t '+(ts[k]!=null?ts[k]:''),gen])).concat([[c.b,'k'+p.b,false]]);return '<div class="croprow"><span class="lbl">face '+c.face+' · '+esc(c.method)+(gen?' '+chip('generated','gen'):'')+'</span>'+cells.map(([u,l,g])=>u?'<figure'+(g?' class="gen"':'')+'><img src="'+esc(u)+'" alt="'+esc(l)+'"><figcaption>'+esc(l)+'</figcaption></figure>':'').join('')+'</div>';}).join('')+'</div>';
  else h+='<p class="muted">YuNet found no face at this long edge: no crops.</p>';
  h+='</details>';});
 return hostGrid(h);}
function candLabel(c){return c.name+(c.kind==='draft'?' (draft '+c.draft+')':'');}
// The renders as a list beside the frame (the viewer's side column), so the frame takes the height the row of render
// tiles took (critique A2, P1 (a)); a row: the name and its verdict chip, then frames, seconds, steps, md5.
function candRow(c){const sel=!!(S.cand&&S.cand.kind===c.kind&&S.cand.name===c.name);
 return '<button class="cand" data-kind="'+c.kind+'" data-name="'+esc(c.name)+'" data-hint="control.candidate" aria-selected="'+sel+'"><span class="nm"><span class="label">'+esc(c.name)+'</span>'+(c.kind==='draft'?chip('draft '+c.draft,'info'):(c.unjudged?chip('no second look yet','info','chip.unjudged'):chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok')))+'</span><span class="dt">'+c.frames+' f · '+c.seconds+' s · step max '+c.step_max+' · seam '+c.seam_step+(c.generated_share?' · '+Math.round(c.generated_share*100)+'% generated':'')+' · '+esc((c.md5_mp4||'').slice(0,8))+'</span></button>';}
function candList(){const v=S.view;const full=v.candidates.filter(c=>c.kind==='full'),drafts=v.candidates.filter(c=>c.kind==='draft');
 const row=flowUI().candRow||plainCandRow;
 return '<div class="vcands"><h3 class="label">Renders <span class="muted">'+full.length+' full'+hintBtn('chip.unjudged')+' · '+drafts.length+' draft'+(drafts.length===1?'':'s')+hintBtn('chip.draft')+'</span></h3><div class="cands">'+full.concat(drafts).map(c=>row(c)).join('')+'</div></div>';}
// a render's row for a flow that registers none: the name and its chip, then frames, seconds and the md5
function plainCandRow(c){const sel=!!(S.cand&&S.cand.kind===c.kind&&S.cand.name===c.name);
 return '<button class="cand" data-kind="'+c.kind+'" data-name="'+esc(c.name)+'" data-hint="control.candidate" aria-selected="'+sel+'"><span class="nm"><span class="label">'+esc(c.name)+'</span>'+(c.kind==='draft'?chip('draft '+c.draft,'info'):(c.unjudged?chip('no second look yet','info','chip.unjudged'):chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok')))+'</span><span class="dt">'+c.frames+' f · '+c.seconds+' s · '+esc((c.md5_mp4||'').slice(0,8))+'</span></button>';}
function wireCands(root){(root||document).querySelectorAll('.cand').forEach(b=>b.onclick=()=>selectCand(b.dataset.kind,b.dataset.name));}
const RENDERS_HERE='The clip opens here when it is done.';
// the viewer's frame and side column before the render is fetched: the list, so another render can be picked
function panelRender(){const v=S.view;if(!v.candidates.length)return '<div class="empty">'+(stageOf('render').state==='running'?RENDERS_HERE:v.prep?(v.plans.length?'No render yet. The settings hold the plan; the bar above renders it.':'No render yet, and no plan in this job: make one first, or choose one from the plan library in the settings.'):'Nothing to render yet: the stills are not lined up.')+'</div>';
 return '<div id="viewerWrap"><div class="viewer"><div class="framewrap"><div class="frame" id="frameBox"></div></div><div class="vside" id="vside">'+stageHead(stageOf(S.stage),true)+candList()+'</div></div></div>';}
function panelSkeptic(){const v=S.view;const reqs=v.requests.filter(r=>r.kind==='skeptic');const full=v.candidates.filter(c=>c.kind==='full');let h='';
 h+='<div class="cols"><div class="box"><h3>Request</h3><div class="label muted">candidates</div>'+(full.length?full.map(c=>'<label style="display:block"><input type="checkbox" class="skc" value="'+esc(c.name)+'" data-hint="control.request_skeptic" checked> '+esc(c.name)+' <span class="data muted">'+esc((c.md5_mp4||'').slice(0,8))+'</span> '+(c.unjudged?chip('no second look yet','info','chip.unjudged'):chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok'))+'</label>').join(''):'<p class="muted">no full render yet</p>')+'<label class="label muted" for="skBrief" style="display:block;margin-top:8px">what to look at, in your words</label><textarea id="skBrief" data-hint="control.request_skeptic" placeholder="'+esc(flowUI().skepticPlaceholder||'')+'"></textarea><div style="margin-top:8px"><button class="btn" id="skGo" data-hint="control.request_skeptic"'+(full.length?'':' disabled')+'>send the request</button></div></div>';
 h+='<div><h3>Requests and answers</h3>'+(reqs.length?reqs.map(r=>'<div class="req"><div><span class="data">'+esc(r.name)+'</span> '+(r.answered?chip('answered','ok'):chip('waiting '+fmtAge(r.age_s),'run'))+'</div><div class="muted">'+esc(r.brief)+'</div><div class="data muted">'+esc(r.candidates.join(', '))+'</div>'+(r.answer?'<div><a href="/api/jobs/'+esc(v.job.id)+'/file/'+esc(r.answer.split('/').slice(-2).join('/'))+'" target="_blank" data-hint="control.request_skeptic">the answer</a></div>':'')+'</div>').join(''):'<p class="muted">No request yet. Nothing runs by itself: '+ANSWER_HOW+'.</p>');
 const vd=stageOf('skeptic').verdicts||{};const names=Object.keys(vd);if(names.length)h+='<h3 style="margin-top:12px">Verdicts</h3><table><tr><th>candidate</th><th>verdict</th><th>judged md5</th><th>note</th><th>from</th></tr>'+names.map(n=>'<tr><td>'+esc(n)+'</td><td>'+chip(vd[n].verdict,vd[n].verdict==='NOT READY'?'bad':'ok')+'</td><td class="data">'+esc((vd[n].judged_md5||'').slice(0,8))+'</td><td>'+esc(vd[n].note||'')+'</td><td class="data">'+esc(vd[n].from)+'</td></tr>').join('')+'</table>';
 h+='</div></div>';return h;}
// the review gate's refusal, the candidates grouped by reason (critique A2, minor 2: one line per reason, not one per
// candidate; the message is capped at 75ch in studio.css)
// the gate's reason in the page's words; it names no single candidate, since one line may cover several (T104)
function gateReason(r){r=r||'unjudged';return r.startsWith('no skeptic verdict for this candidate')?r.replace('no skeptic verdict for this candidate','no second look yet'):r;}
function gateMessage(bad){const by=new Map();bad.forEach(c=>{const r=c.unjudged?gateReason(c.unjudged_reason):'NOT READY';if(!by.has(r))by.set(r,[]);by.get(r).push(c.name);});
 return '<div class="msg gate">'+[...by].map(([r,ns])=>'<span class="data">'+esc(ns.join(', '))+'</span>: '+esc(r)+'.').join(' ')+' The page waits for a second look, or build it without one below; it then says so.</div>';}
function panelPage(){const v=S.view;const full=v.candidates.filter(c=>c.kind==='full');const bad=pageListed(full).filter(c=>c.unjudged||(c.verdict&&c.verdict.verdict==='NOT READY'));let h='';
 h+='<div class="cols"><div class="box"><h3>Build the page</h3>'+(full.length?variantsControl(full):'<p class="muted">no full render of '+esc(v.job.seq)+' yet</p>')+(bad.length?gateMessage(bad):'')+'<details class="more" data-fold="words"'+(S.fold.words?' open':'')+'><summary data-hint="control.page_words">its title, intro, footer and notes</summary><label class="label muted" for="pgTitle" style="display:block">title</label><input id="pgTitle" data-hint="control.page" style="width:100%" value="'+esc(v.job.seq+': round '+(v.rounds.length+1))+'"><label class="label muted" for="pgIntro" style="display:block;margin-top:6px">intro</label><input id="pgIntro" data-hint="control.page" style="width:100%"><label class="label muted" for="pgFooter" style="display:block;margin-top:6px">footer</label><input id="pgFooter" data-hint="control.page_footer" style="width:100%"><div class="label muted" style="margin-top:6px">notes per candidate (what to look at)</div>'+full.map(c=>'<div style="display:flex;gap:6px;margin-top:4px;align-items:center"><span class="data" style="width:60px">'+esc(c.name)+'</span><input class="pgNote" data-name="'+esc(c.name)+'" data-hint="control.page" aria-label="'+esc('note for '+c.name)+'" style="flex:1"></div>').join('')+'</details><div style="margin-top:8px"><label><input type="checkbox" id="pgOverride" data-hint="control.page_override"> build it without a second look; the page will say so</label></div><div style="margin-top:8px"><button class="btn" id="pgGo" data-hint="control.page"'+(full.length?'':' disabled')+'>build the page</button></div></div>';
 return h+pageFoot('control.page')+'</div>';}
// the page as built: a link to it in its own tab, and its md5; the panel's left side shows it beside the forms
function pageFoot(hint,more){const v=S.view;return v.page.exists?'<p class="pagefoot"><a href="'+esc(v.page.url)+'" target="_blank" data-hint="'+esc(hint)+'">open the review page</a> <span class="data muted" title="'+esc(v.page.md5)+'">md5 '+esc(v.page.md5.slice(0,8))+'</span>'+(more||'')+'</p>':'';}
// a round's line: when its page was built, the clips on it, and the page's md5
function roundLine(r){return esc(String(r.at).replace('T',' ').slice(0,16))+' · '+esc(r.candidates.join(', '))+' · <span class="data" title="'+esc(r.page_md5)+'">page md5 '+esc(String(r.page_md5||'').slice(0,8))+'</span>';}
// the record keeps the override as the server wrote it, where the page's reader is still "he" (backlog T155)
function overrideLine(r){return r.override?'<br>'+esc(String(r.override).replace(/built on \w+ word with/,'built without a second look at')):'';}
function roundChip(r){return stateChip(r.grade?'graded':(r.ungraded_by_his_word?'ungraded by his word':'ungraded'));}
function panelGrades(){const v=S.view;let h='';if(!v.rounds.length)return h+'<div class="empty">No round yet: a round opens when the review page is built.</div>';
 h+='<div class="cols">'+v.rounds.slice().reverse().map(r=>'<div class="box"><h3>Round '+r.n+' '+roundChip(r)+'</h3><p class="muted">'+roundLine(r)+overrideLine(r)+(r.note?'<br>'+esc(r.note):'')+'</p>'+(r.grade?'<blockquote style="margin:0;border-left:2px solid var(--line-strong);padding-left:12px;white-space:pre-wrap">'+esc(r.grade.text)+'</blockquote><p class="muted">saved '+esc(r.grade.at)+' on page md5 '+esc(r.grade.page_md5.slice(0,8))+'…</p>':(r.ungraded_by_his_word?'<p class="muted">marked '+esc(r.ungraded_by_his_word.at)+(r.ungraded_by_his_word.words?': '+esc(r.ungraded_by_his_word.words):'')+'</p>':'<div class="label muted">your words, kept as you type them</div><textarea class="grText" data-round="'+r.n+'" data-hint="control.grade" aria-label="'+esc('your words for round '+r.n)+'"></textarea><div style="margin-top:8px;display:flex;gap:8px"><button class="btn grSave" data-round="'+r.n+'" data-hint="control.grade">save your grade</button><button class="btn ghost grSkip" data-round="'+r.n+'" data-hint="control.grade_skip">leave it ungraded</button></div>'))+'</div>').join('')+'</div>';return h;}
// after a panel is drawn: the flow's own wiring, else the candidates and the "show" buttons
function wirePanel(){const w=flowUI().wire;if(w){w();return;}wireCands($('#panel'));document.querySelectorAll('#panel [data-show]').forEach(b=>b.onclick=()=>showInViewer(b.dataset.show,b.dataset.label));}
function wireLoop(){const v=S.view;
 wireCands($('#panel'));
 if(['registration','readers','probe'].includes(S.stage))renderViewer();
 document.querySelectorAll('#panel [data-show]').forEach(b=>b.onclick=()=>showInViewer(b.dataset.show,b.dataset.label));
 if(renderHosts().includes(S.stage))showNewest(v.candidates.filter(c=>c.kind==='full'));
 wireReview(LOOP_REVIEW,'#skGo','#pgGo','.grSave','.grSkip');}
// the render a panel opens on: the one shown before, else the newest of `first`, else the newest of all, which is the
// draft while the next bar says that a draft is ready
function showNewest(first){const v=S.view;if(S.cand){loadRender();return;}if(!v.candidates.length)return;const draft=(nextRow(v)||{}).key==='full';const c=(first&&first.length&&!draft?first:v.candidates).slice().sort((a,b)=>a.mtime<b.mtime?1:-1)[0];selectCand(c.kind,c.name);}
// The request, the page and the grade of a flow, called by the form's own button and by the next bar's amber one: a field
// that is not on screen takes its default, so "build the page without it" is one press from any stage (ruling 33).
function wireReview(R,ask,build,save,skip){const p=$('#panel'),on=(q,fn)=>p.querySelectorAll(q).forEach(b=>{b.onclick=()=>busy(b,()=>fn(b).catch(e=>setMsg(e.message,'bad')));});
 on(ask,()=>R.ask());on(build,()=>R.build(false));on(save,b=>R.save(+b.dataset.round));p.querySelectorAll(skip).forEach(b=>{b.onclick=()=>askSkip(R,+b.dataset.round);});}
// a round left without a grade takes none after that, so the bar asks once (the critique of 2026-12-26, finding 20)
function askSkip(R,n){setMsg('');S.ask={key:'skip:'+n,stage:'grades',say:'Leave round '+n+' without a grade?',why:'This page cannot grade it after that. The next round may then start.',act:{id:'skipNo',label:'go back to the form',hint:'control.next_not_now',run:()=>{S.ask=null;goStage('grades',R.words(n));}},also:[{id:'skipYes',label:'leave it ungraded',hint:R.hints.skip,must:true,run:async()=>{await R.skip(n);S.ask=null;}}]};renderNext();focusQuiet($('#skipNo'));}
function fieldOr(id,other){const el=$(id);return el?el.value:other;}
function checkedOr(q,other){const all=[...document.querySelectorAll(q)];return all.length?all.filter(c=>c.checked).map(c=>c.value):other;}
function unjudgedNames(){const full=S.view.candidates.filter(c=>c.kind==='full'),un=full.filter(c=>c.unjudged);return (un.length?un:full).map(c=>c.name);}
function pageTitle(){return S.view.job.seq+': round '+(S.view.rounds.length+1);}
async function sendReview(path,body,done){const jid=S.jid;const r=await api('/api/jobs/'+encodeURIComponent(jid)+path,body);if(S.jid===jid){setMsg(done?done(r):'','ok');await openJob(jid,true);}loadJobs();return r;}
const ANSWER_HOW='in a Claude session, say "answer the studio\'s requests"';
function askedSays(){return 'The request is written. Nothing runs by itself: '+ANSWER_HOW+'.';}
function skippedSays(n){return 'Round '+n+' was left ungraded. No words were saved.';}
function builtSays(r){return r.override?'The review page is built without a second look, and it says so.':'';}
const LOOP_REVIEW={hints:{ask:'control.request_skeptic',build:'control.page',override:'control.page_override',save:'control.grade',skip:'control.grade_skip'},brief:'#skBrief',words:n=>'.grText[data-round="'+n+'"]',restart:'plan',fix:'change the plan',
 ask:()=>sendReview('/requests/skeptic',{brief:fieldOr('#skBrief',''),candidates:checkedOr('.skc',unjudgedNames())},askedSays),
 build:without=>{const notes={};document.querySelectorAll('.pgNote').forEach(i=>{if(i.value.trim())notes[i.dataset.name]=i.value.trim();});return sendReview('/page',{title:fieldOr('#pgTitle',pageTitle()),intro:fieldOr('#pgIntro',''),footer:fieldOr('#pgFooter',''),notes,override:without||!!($('#pgOverride')||{}).checked,variants:pageVariants()},builtSays);},
 again:v=>PE.jid===v.job.id&&PE.plan?{say:'Change the plan, then save it as a new one.'}:{say:'Start from the plan you graded.',act:{id:'editPlan',label:'open the plan',hint:'control.next_fix',run:()=>openPlanAt(loopPlanRef(v),'')}},
 save:async n=>{const q='.grText[data-round="'+n+'"]',text=fieldOr(q,'');if(!text.trim()){setMsg('Type your words first, or leave the round ungraded.','bad');const el=document.querySelector(q);if(el)el.focus();return null;}return sendReview('/picks',{round:n,text},()=>'Round '+n+' is graded; your words are saved as you typed them.');},
 skip:n=>sendReview('/picks',{round:n,ungraded_by_his_word:true},()=>skippedSays(n))};
Object.assign(flowEntry('loop').panels,{import:panelImport,registration:panelRegistration,readers:panelReaders,probe:panelProbe,render:panelRender,skeptic:panelSkeptic,page:panelPage,grades:panelGrades});
// the skeptic's brief field shows the loop's own example; another flow names its own or none (critique B, minor 3)
Object.assign(flowEntry('loop'),{wire:wireLoop,candRow:candRow,review:LOOP_REVIEW,skepticPlaceholder:"the left mouth at mid-leg; the ring's top arc; the couch texture under the breath"});
