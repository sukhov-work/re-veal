// pair.js: the pair flow's page entries (builder P, phase B), registered in FLOW_UI.pair at the end as core.js describes
// an entry: the panels of the import, the relation, Reveal's verdict, the render, the skeptic, the page and the grades;
// the new-job form in the rail (a fixture pair or two paths); the candidate row; the viewer's sources; the plots on the
// shared axis (the decoded step series with the report's flicker numbers); the inspector's measures. The shared
// helpers are core.js's, panels.js's (candList, gateMessage, hostGrid, wireCands), plan.js's (the page's variants)
// and viewer.js's (renderViewer, xOf, plotW, svgText and the plot colours).
'use strict';
function pairBase(){return '/api/jobs/'+encodeURIComponent(S.view.job.id);}
function pairRel(){return (S.view&&S.view.relation)||{exists:false,state:'none'};}
function pairVer(){return (S.view&&S.view.verdict)||{state:'none'};}
function pairNum(x,d){if(x==null)return '—';if(typeof x!=='number')return esc(x);return esc(String(+x.toFixed(d==null?4:d)));}
function pairInputs(){const by={};(S.view.job.inputs||[]).forEach(i=>{by[i.role]=i;});return by;}
// one row of a facts table: the label with its hint, the value, the unit
function pairRow(label,val,unit,key){return '<tr><td>'+esc(label)+(key?hintBtn(key):'')+'</td><td class="num">'+val+(unit?'<span class="unit">'+esc(unit)+'</span>':'')+'</td></tr>';}
// the quality basket with its bars: within, past bar, or no bar recorded
function pairBasket(rows){return '<table class="pair-basket"><tr><th>measure</th><th class="num">value</th><th>bar</th><th>reading</th></tr>'+(rows||[]).map(b=>'<tr><td>'+esc(b.label)+hintBtn(b.hint)+'</td><td class="num">'+pairNum(b.value)+(b.unit?'<span class="unit">'+esc(b.unit)+'</span>':'')+'</td><td class="data muted">'+esc(b.bar||'—')+'</td><td>'+(b.verdict?chip(b.verdict,b.verdict==='within'?'ok':'bad'):chip('no bar','info','report.no_bar'))+'</td></tr>').join('')+'</table>';}
// the inspector's narrow column: the measure, the value and the reading; the bars named once under the table
function pairBasketCompact(rows){const barred=(rows||[]).filter(b=>b.bar);return '<table class="pair-basket" style="width:100%">'+(rows||[]).map(b=>'<tr><td>'+esc(b.label)+hintBtn(b.hint)+'</td><td class="num">'+pairNum(b.value)+'</td><td>'+(b.verdict?chip(b.verdict,b.verdict==='within'?'ok':'bad'):chip('no bar','info','report.no_bar'))+'</td></tr>').join('')+'</table><p class="muted label">Bars: '+barred.map(b=>esc(b.label)+' '+esc(b.bar)+(b.unit?' ('+esc(b.unit)+')':'')).join('; ')+'; the rest have none recorded.</p>';}
function pairFigure(url,cap,label){return '<figure><img src="'+esc(url)+'" alt="'+esc(cap)+'"><figcaption>'+esc(cap)+(label?' <button class="btn ghost" data-show="'+esc(url)+'" data-label="'+esc(label)+'" data-hint="control.pair_show">show</button>':'')+'</figcaption></figure>';}

// ------------------------------------------------------------------ the panels
function pairImport(){const v=S.view,r=pairRel(),by=pairInputs();let h='';
 h+='<table><tr><th>photo</th><th>file</th><th>sha256</th><th class="num">bytes</th><th>link</th></tr>'+['A','B'].map(k=>{const i=by[k]||{};return '<tr><td>'+k+(k==='A'?', the start':', the finish')+'</td><td>'+esc(i.name)+'</td><td class="data">'+esc((i.sha256||'').slice(0,16))+'…</td><td class="num">'+esc(i.bytes)+'</td><td class="data muted">'+esc(i.link)+'</td></tr>';}).join('')+'</table>';
 h+='<p class="muted">'+(v.job.fixture?'The fixture pair '+esc(v.job.fixture)+' from fixtures/.':'Two photos given by path.')+' They are read where they are and never changed.</p>';
 if(r.exists)h+='<div class="pair-ab">'+pairFigure(r.a_url,'A · frame 0 of the relation')+pairFigure(r.b_url,'B · frame '+(r.n_frames-1)+' of the relation')+'</div><p class="muted">The cover-cropped canvas at '+r.long+' px '+hintBtn('relation.frames')+'</p>';
 else h+=pairPhotos();
 return h;}
// the two photos themselves, before anything has run on them
const PAIR_WORDS=['photo A, the start','photo B, the finish'];
function pairPhotos(){return photoFigures(S.view,PAIR_WORDS);}
function classWords(c){return c==='A'?'one scene: it morphs':c==='B'?'two scenes: it pans':'';}
function pairRelation(){const r=pairRel(),s=stageOf('relation');let h='';
 if(!r.exists)return (s.state==='running'||!s.reason?'':'<div class="msg bad">'+esc(plainReason(s.reason))+'</div>')+pairPhotos();
 const p=r.report||{},pan=p.pan_fraction;let m='<div class="pair-facts">'+chip('class '+p.class+' at '+r.long+' px','info','relation.class_at_480')+' <span class="muted">'+esc(classWords(p.class))+'</span>'+(r.differs&&r.differs.length?' '+chip('class differs: '+r.differs.map(c=>c.name).join(', '),'bad','relation.class_differs'):'')+'</div>';
 m+='<table class="pair-table">'+pairRow('method',esc(p.method),'','report.method')+pairRow('inliers',pairNum(p.sparse_inliers),'','report.sparse_inliers')+pairRow('median displacement',pairNum(p.median_disp_px,2),'px','report.median_disp_px')+pairRow('certainty',pairNum(p.mean_certainty,3),'','report.mean_certainty')+(pan?pairRow('pan A / B',pan.map(x=>pairNum(x,2)).join(' / '),'','report.pan_fraction'):'')+pairRow('canvas',esc((p.canvas||[]).join('×')),'px','report.canvas')+pairRow('frames',pairNum(p.n_frames)+' at '+pairNum((p.spec||{}).fps),'fps','report.n_frames')+pairRow('wall time',esc(fmtS(r.wall_s)),'','relation.wall')+pairRow('report total',pairNum(p.total_s,2),'s','report.timing')+'</table>';
 m+='<div class="pair-strip">'+pairFigure(r.strip_url,'strip.jpg, the first tile A and the last B',"the relation's strip").replace('</figcaption>',hintBtn('relation.strip')+'</figcaption>')+'</div>';
 m+='<p class="data muted">mp4 md5 '+esc(r.md5_mp4||'')+' · strip md5 '+esc(r.md5_strip||'')+hintBtn('relation.md5')+(r.unchanged_from?' '+chip('unchanged from '+r.unchanged_from,'ok','relation.md5'):'')+'</p>';
 m+='<h3>Quality basket '+hintBtn('report.basket')+'</h3>'+pairBasket(r.bars);
 if(s.last_attempt)m+='<p class="muted">'+esc(s.reason||'')+'</p>';
 return h+hostGrid(m);}
function pairVerdict(){const x=pairVer(),s=stageOf('verdict');let h='';
 if(x.state==='none')return h+'<p class="muted">Optional: it tells whether Reveal can align the two photos. It takes 2 to 18 s.</p>'+pairPhotos();
 if(x.state==='running')h+='<div class="empty">Reveal aligns B onto A.</div>';
 else if(x.state==='refused')h+='<div class="msg bad">'+chip('refused','bad')+' '+esc(plainReason(x.reason))+hintBtn('verdict.refused')+'</div>';  // once, in its box (critique B, minor 5)
 else if(x.state!=='done')h+='<div class="msg bad">'+chip(x.state,stateClass(x.state))+' '+esc(x.reason||'')+'</div>';
 if(x.metrics){const mm=x.metrics;h+=(x.done_record!==x.record?'<p class="muted">From the earlier record '+esc(x.done_record)+'.</p>':'')+'<table class="pair-table">'+pairRow('method',esc(mm.method),'','verdict.method')+pairRow('inliers',pairNum(mm.inliers),'','verdict.inliers')+pairRow('rmse',pairNum(mm.rmse_px,2),'px','verdict.rmse_px')+pairRow('confidence',pairNum(mm.confidence),'of 100','verdict.confidence')+'<tr><td>passed'+hintBtn('verdict.passed')+'</td><td>'+chip(mm.passed?'passed':'below the strict bars',mm.passed?'ok':'bad','verdict.passed')+'</td></tr></table>';
  const st=x.stills||{};if(st.before||st.after_aligned)h+='<div class="pair-ab">'+(st.before?pairFigure(st.before,'before.jpg, A'):'')+(st.after_aligned?pairFigure(st.after_aligned,'after_aligned.jpg, B warped onto A'):'')+'</div><p class="muted">Full resolution '+hintBtn('verdict.stills')+'</p>';}
 return h;}
function pairRender(){const v=S.view,s=stageOf('render');const warn=(s.warnings||[]).map(w=>'<p>'+chip(w.text,'bad',w.key)+'</p>').join('');
 if(!v.candidates.length)return (s.state==='running'?'<p class="muted">'+RENDERS_HERE+'</p>':'')+pairPhotos();
 return warn+'<div id="viewerWrap"><div class="viewer"><div class="framewrap"><div class="frame" id="frameBox"></div></div><div class="vside" id="vside">'+stageHead(s,true)+candList()+'</div></div></div>';}
// the crops a pair's skeptic takes (TRANSITIONS.md §12.13): the frames beside the endpoints, the mid frame, and the two
// endpoint steps behind the edge ratio
function pairCrops(c){const n=c.frames||0;return {candidate:c.name,md5_mp4:c.md5_mp4,frames:[1,n-2,Math.floor((n-1)/2)],pairs:[[0,1],[n-2,n-1]],look_for:'double exposure, invented content, and on class B a moved frame\'s edge inside the canvas'};}
function pairSkeptic(){const v=S.view;const reqs=v.requests.filter(r=>r.kind==='skeptic');const full=v.candidates.filter(c=>c.kind==='full');let h='';
 h+='<div class="cols pair-cols"><div class="box"><h3>Request</h3><div class="label muted">full renders and their crops</div>'+(full.length?full.map(c=>{const k=pairCrops(c);return '<label class="pair-check"><input type="checkbox" class="pairSkc" value="'+esc(c.name)+'" data-hint="control.pair_skeptic" checked> '+esc(c.name)+' <span class="data muted">'+esc((c.md5_mp4||'').slice(0,8))+' · frames '+k.frames.join(', ')+' · steps '+k.pairs.map(p=>p.join('→')).join(', ')+'</span> '+(c.unjudged?chip('no second look yet','info','chip.unjudged'):chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok'))+'</label>';}).join(''):'<p class="muted">no full render yet</p>')+'<label class="label muted" for="pairSkBrief">what to look at, in your words</label><textarea id="pairSkBrief" data-hint="control.pair_skeptic" placeholder="the lounge group at the mid frame; the bar\'s edge on class B"></textarea><div class="pair-acts"><button class="btn" id="pairSkGo" data-hint="control.pair_skeptic"'+(full.length?'':' disabled')+'>send the request</button></div></div>';
 h+='<div><h3>Requests and answers</h3>'+(reqs.length?reqs.map(r=>'<div class="req"><div><span class="data">'+esc(r.name)+'</span> '+(r.answered?chip('answered','ok'):chip('waiting '+fmtAge(r.age_s),'run'))+'</div><div class="muted">'+esc(r.brief)+'</div><div class="data muted">'+esc(r.candidates.join(', '))+'</div></div>').join(''):'<p class="muted">No request yet. Nothing runs by itself: '+ANSWER_HOW+'.</p>');
 const vd=stageOf('skeptic').verdicts||{};const names=Object.keys(vd);if(names.length)h+='<h3>Verdicts</h3><table><tr><th>render</th><th>verdict</th><th>judged md5</th><th>note</th></tr>'+names.map(n=>'<tr><td>'+esc(n)+'</td><td>'+chip(vd[n].verdict,vd[n].verdict==='NOT READY'?'bad':'ok')+'</td><td class="data">'+esc((vd[n].judged_md5||'').slice(0,8))+'</td><td>'+esc(vd[n].note||'')+'</td></tr>').join('')+'</table>';
 return h+'</div></div>';}
function pairPage(){const v=S.view;const full=v.candidates.filter(c=>c.kind==='full');const bad=full.length?pageListed(full).filter(c=>c.unjudged||(c.verdict&&c.verdict.verdict==='NOT READY')):[];let h='';
 h+='<div class="cols pair-cols"><div class="box"><h3>Build the page</h3>'+(full.length?variantsControl(full):'<p class="muted">no full render of '+esc(v.job.seq)+' yet</p>')+(bad.length?gateMessage(bad):'');
 h+='<details class="more" data-fold="words"'+(S.fold.words?' open':'')+'><summary data-hint="control.page_words">its title, intro, footer and notes</summary><label class="label muted" for="pairPgTitle">title</label><input id="pairPgTitle" data-hint="control.pair_page" value="'+esc(v.job.seq+': round '+(v.rounds.length+1))+'"><label class="label muted" for="pairPgIntro">intro</label><input id="pairPgIntro" data-hint="control.pair_page"><label class="label muted" for="pairPgFooter">footer</label><input id="pairPgFooter" data-hint="control.pair_page">';
 h+='<div class="label muted">a note under each render (what to look at)</div>'+full.map(c=>'<div class="pair-note"><span class="data">'+esc(c.name)+'</span><input class="pairPgNote" data-name="'+esc(c.name)+'" data-hint="control.pair_page_note" aria-label="'+esc('note for '+c.name)+'"></div>').join('');
 h+='</details><label class="pair-check"><input type="checkbox" id="pairPgOverride" data-hint="control.pair_page_override"> build it without a second look; the page will say so</label><div class="pair-acts"><button class="btn" id="pairPgGo" data-hint="control.pair_page"'+(full.length?'':' disabled')+'>build the page</button></div></div>';
 return h+pageFoot('control.pair_page')+'</div>';}
function pairPicksView(p){if(!p)return '';const clips=Object.entries(p.clips||{});return '<p>best: <span class="data">'+esc(Object.values(p.best||{}).join(', ')||'—')+'</span></p>'+(clips.length?'<table><tr><th>render</th><th>acceptable</th><th>one picture</th><th>transforms</th><th>nothing invented</th><th>note</th></tr>'+clips.map(([n,c])=>'<tr><td class="data">'+esc(n)+'</td>'+[c.acceptable,c.props.one_picture,c.props.transforms,c.props.not_invented].map(x=>'<td>'+(x?'yes':'no')+'</td>').join('')+'<td>'+esc(c.note)+'</td></tr>').join('')+'</table>':'');}
function pairGradeForm(r){const n=r.n;return '<div class="label muted">best render '+hintBtn('control.pair_best')+'</div><div class="pair-best">'+r.candidates.concat(['none']).map(c=>'<label><input type="radio" name="pairBest_'+n+'" class="pairBest" value="'+esc(c)+'" data-name="'+esc(n+':'+c)+'" data-hint="control.pair_best"> '+esc(c==='none'?'none usable':c)+'</label>').join('')+'</div>'
 +r.candidates.map(c=>{const k=n+':'+c;return '<fieldset class="pair-clip"><legend class="data">'+esc(c)+'</legend><label><input type="checkbox" class="pairAcc" data-name="'+esc(k)+'" data-hint="control.pair_acceptable"> acceptable</label><label><input type="checkbox" class="pairProp" data-k="one_picture" data-name="'+esc(k+':one_picture')+'" data-hint="control.pair_one_picture"> one picture</label><label><input type="checkbox" class="pairProp" data-k="transforms" data-name="'+esc(k+':transforms')+'" data-hint="control.pair_transforms"> content transforms</label><label><input type="checkbox" class="pairProp" data-k="not_invented" data-name="'+esc(k+':not_invented')+'" data-hint="control.pair_not_invented"> nothing invented</label><input class="pairClipNote" data-name="'+esc(k)+'" data-hint="control.pair_clip_note" aria-label="'+esc('your note on '+c)+'" placeholder="your note"></fieldset>';}).join('')
 +'<label class="label muted" for="pairWords_'+n+'">your words, kept as you type them</label><textarea id="pairWords_'+n+'" class="pairWords" data-round="'+n+'" data-hint="control.pair_words"></textarea><div class="pair-acts"><button class="btn pairGrSave" data-round="'+n+'" data-hint="control.pair_grade_save">save your grade</button><button class="btn ghost pairGrSkip" data-round="'+n+'" data-hint="control.pair_grade_skip">leave it ungraded</button></div>';}
function pairGrades(){const v=S.view;let h='';if(!v.rounds.length)return h+'<div class="empty">No round yet: a round opens when the review page is built.</div>';
 const picks=(S.pairPicks||{});
 h+='<div class="cols pair-cols">'+v.rounds.slice().reverse().map(r=>'<div class="box"><h3>Round '+r.n+' '+roundChip(r)+'</h3><p class="muted">'+roundLine(r)+overrideLine(r)+'</p>'
  +(r.grade?pairPicksView(r.grade.picks?picks[pairPickKey(r)]:null)+(r.grade.text?'<blockquote class="pair-words">'+esc(r.grade.text)+'</blockquote>':'')+'<p class="muted">saved '+esc(r.grade.at)+(r.grade.picks?' · '+esc(r.grade.picks):'')+'</p>':(r.ungraded_by_his_word?'<p class="muted">marked '+esc(r.ungraded_by_his_word.at)+'</p>':pairGradeForm(r)))+'</div>').join('')+'</div>';return h;}

// ------------------------------------------------------------------ the candidate row, the sources, the plots, the measures
function pairCandRow(c){const sel=!!(S.cand&&S.cand.kind===c.kind&&S.cand.name===c.name);const rc=(pairRel().report||{}).class;const edge=((c.quality||{}).flicker||{}).edge_ratio;
 return '<button class="cand" data-kind="'+c.kind+'" data-name="'+esc(c.name)+'" data-hint="control.candidate" aria-selected="'+sel+'"><span class="nm"><span class="label">'+esc(c.name)+'</span>'+(c.kind==='draft'?chip('draft '+c.draft,'info'):(c.unjudged?chip('no second look yet','info','chip.unjudged'):chip(c.verdict.verdict,c.verdict.verdict==='NOT READY'?'bad':'ok')))+(rc&&c.class&&c.class!==rc?chip('class '+c.class,'bad','relation.class_differs'):'')+'</span><span class="dt">class '+esc(c.class)+' · '+esc(c.method)+' · '+pairNum(c.median_disp_px,2)+' px · edge '+pairNum(edge,3)+' · '+esc(c.preset||'')+' · '+c.frames+' f · '+esc((c.md5_mp4||'').slice(0,8))+'</span></button>';}
function pairSources(){const v=S.view,out=[];if(!v)return out;const r=pairRel();
 if(vhost()==='render'&&S.render){const R=S.render,n=R.frames_available||R.frames||1;out.push({id:'frame',label:'frame f '+S.frame+' of '+candLabel(R),url:R.frame_url+S.frame,gen:false});
  out.push({id:'k0',label:'frame 0 of '+candLabel(R)+', photo A',url:R.frame_url+'0'});out.push({id:'k1',label:'frame '+(n-1)+' of '+candLabel(R)+', photo B',url:R.frame_url+(n-1)});out.push({id:'strip',label:'strip.jpg of '+candLabel(R),url:R.strip_url});
  if(r.exists){out.push({id:'ra',label:'frame 0 of the relation, photo A',url:r.a_url});out.push({id:'rb',label:'the relation\'s last frame, photo B',url:r.b_url});}}
 else if(r.exists){out.push({id:'k0',label:'frame 0 of the relation, photo A at '+r.long+' px',url:r.a_url});out.push({id:'k1',label:'frame '+(r.n_frames-1)+' of the relation, photo B',url:r.b_url});out.push({id:'strip',label:'the relation\'s strip.jpg',url:r.strip_url});}
 if(S.shown)out.push({id:'shown',label:'shown: '+S.shown.label,url:S.shown.url});
 return out;}
// the decoded step series on the shared axis: one value per step at x = i + 0.5, the 0.12 bar of the largest step, and
// the report's flicker mean and max (measured before the encode) as lines; the two endpoint steps the edge ratio reads
// are marked
function pairPlots(){const r=S.render;const steps=r.steps||[];const fl=r.flicker||{};const n=r.frames_available||r.frames||steps.length+1;const W=plotW(),H=120,x0=40,x1=W-10,y0=22,y1=H-22;
 const maxv=Math.max(0.13,...steps,fl.max||0);const yOf=x=>y1-(x/maxv)*(y1-y0);
 let s='<svg viewBox="0 0 '+W+' '+(H+48)+'" width="'+W+'" height="'+(H+48)+'" style="width:100%;height:auto" aria-label="the decoded step series with the report\'s flicker numbers">';
 s+='<line x1="'+x0+'" y1="'+y1+'" x2="'+x1+'" y2="'+y1+'" stroke="'+LINE+'"/><line x1="'+x0+'" y1="'+y0+'" x2="'+x0+'" y2="'+y1+'" stroke="'+LINE+'"/>';
 [0,maxv/2,maxv].forEach(x=>{s+=svgText(x0-4,yOf(x)+4,x.toFixed(3),{anchor:'end',mono:true});});
 s+=svgText(x0,12,'decoded step, in grey from 0 to 1, after the encode');
 s+='<line x1="'+x0+'" y1="'+yOf(0.12)+'" x2="'+x1+'" y2="'+yOf(0.12)+'" stroke="'+FAILED+'" stroke-dasharray="4 4" opacity=".8"/>'+svgText(x1,yOf(0.12)-3,'0.12 flicker max bar',{anchor:'end',fill:FAILED});
 if(fl.mean!=null)s+='<line x1="'+x0+'" y1="'+yOf(fl.mean)+'" x2="'+x1+'" y2="'+yOf(fl.mean)+'" stroke="'+MUTED+'" stroke-dasharray="1 3"><title>the report\'s flicker mean '+fl.mean+'</title></line>';
 if(fl.max!=null)s+='<line x1="'+x0+'" y1="'+yOf(fl.max)+'" x2="'+x1+'" y2="'+yOf(fl.max)+'" stroke="'+MUTED+'" stroke-dasharray="6 3"><title>the report\'s flicker max '+fl.max+'</title></line>';
 if(steps.length)[0,steps.length-1].forEach(i=>{const x=xOf(i+0.5).toFixed(1);s+='<line x1="'+x+'" y1="'+(y1+2)+'" x2="'+x+'" y2="'+(y1+12)+'" stroke="'+MUTED+'" stroke-width="2"><title>an endpoint step the edge ratio reads: f '+i+' to f '+(i+1)+'</title></line>';});
 (r.owner_frames||[]).forEach(o=>{const x=xOf(o.frame);s+='<line x1="'+x+'" y1="'+y0+'" x2="'+x+'" y2="'+y1+'" stroke="'+FAILED+'" opacity=".7"/>';});
 s+='<polyline points="'+steps.map((x,i)=>xOf(i+0.5).toFixed(1)+','+yOf(x).toFixed(1)).join(' ')+'" fill="none" stroke="'+TEXT+'" stroke-width="1.5"/>';
 s+='<line class="cursor" x1="'+xOf(S.frame)+'" y1="'+y0+'" x2="'+xOf(S.frame)+'" y2="'+(y1+12)+'" stroke="'+AMBER+'" stroke-width="1.5"/>';
 for(let i=0;i<n;i+=Math.max(1,Math.round(n/20)))s+=svgText(xOf(i),H+24,String(i),{anchor:'middle',fill:FAINT,mono:true});
 s+=svgText(x0,H+44,'report, before the encode: mean '+pairNum(fl.mean)+' dotted · max '+pairNum(fl.max)+' dashed · spikiness '+pairNum(fl.spikiness,3)+' · edge ratio '+pairNum(fl.edge_ratio,3)+' (bar 1.5)');
 s+='</svg><p class="muted label pair-plotnote">The ticks under the axis mark the two endpoint steps the edge ratio reads '+hintBtn('report.steps')+'</p>';const p=$('#plots');p.innerHTML=s;
 p.querySelectorAll('svg').forEach(svg=>svg.onclick=e=>{const rect=svg.getBoundingClientRect();const x=(e.clientX-rect.left)/rect.width*W;const i=Math.round((x-x0)/(x1-x0)*(n-1));S.frame=Math.max(0,Math.min(n-1,i));showFrame();});}
function pairMeasures(r){const p=r.report||{},sp=p.spec||{};let h='<section><h3>Report '+hintBtn('report.class')+'</h3><table style="width:100%">'+pairRow('class',esc(p.class)+(r.class_differs?' '+chip('the relation read '+r.relation_class,'bad','relation.class_differs'):''),'','report.class')+pairRow('method',esc(p.method),'','report.method')+pairRow('inliers',pairNum(p.sparse_inliers),'','report.sparse_inliers')+pairRow('sparse rmse',pairNum(p.sparse_rmse,2),p.sparse_rmse==null?'':'px','report.sparse_rmse')+pairRow('median displacement',pairNum(p.median_disp_px,2),'px','report.median_disp_px')+pairRow('certainty',pairNum(p.mean_certainty,3),'','report.mean_certainty')
 +(p.pan_fraction?pairRow('pan A / B',p.pan_fraction.map(x=>pairNum(x,2)).join(' / '),'','report.pan_fraction'):'')+(p.camera?pairRow('camera',esc(p.camera)+' · zoom '+pairNum(p.zoom,3),'','report.camera'):'')+pairRow('canvas',esc((p.canvas||[]).join('×'))+' '+esc(p.canvas_policy||''),'px','report.canvas')+pairRow('frames',pairNum(p.n_frames)+' · '+pairNum(sp.seconds,3)+' s at '+pairNum(sp.fps),'fps','report.n_frames')+pairRow('preset',esc(r.preset||'—')+' · style '+esc(sp.style||''),'','report.preset')+pairRow('timing',pairNum(p.correspondence_s,2)+' / '+pairNum(p.render_s,2)+' / '+pairNum(p.total_s,2),'s','report.timing')+'</table></section>';
 h+='<section><h3>Quality basket '+hintBtn('report.basket')+'</h3>'+pairBasketCompact(r.bars)+'</section>';
 h+='<section><h3>Decoded mp4 '+hintBtn('report.steps')+'</h3><table style="width:100%">'+(r.decode||[]).map(c=>'<tr><td>'+esc(c.key)+hintBtn(c.hint)+'</td><td class="num">'+esc(Array.isArray(c.value)?c.value.join('×'):c.value)+'</td><td class="data muted">'+esc(c.bar)+'</td><td>'+chip(c.verdict,c.verdict==='within'?'ok':'bad')+'</td></tr>').join('')+'</table></section>';
 return h;}
function pairRecord(r){const p=r.report||{};let h='<section><h3>Provenance</h3><div class="data pair-prov">mp4 md5 '+esc(r.md5_mp4||'')+hintBtn('report.md5_mp4')+'<br>record '+esc(r.record||'—')+'<br>transitions.py '+esc(p.tool_version||'')+'</div>'+(r.verdict?'<div>'+chip(r.verdict.verdict,r.verdict.verdict==='NOT READY'?'bad':'ok')+' on md5 '+esc((r.verdict.judged_md5||'').slice(0,8))+' <span class="muted">'+esc(r.verdict.note||'')+'</span></div>':'')+'</section>';
 return h;}

// ------------------------------------------------------------------ the new-job form on the start screen
function pairFormHTML(){return '<div id="pairForm" class="newform" hidden><div class="field"><label class="label" for="pairFixture">a pair from fixtures/</label><select id="pairFixture" data-hint="control.pair_fixture"><option value="">two photos by path</option></select></div>'
 +'<div class="field wide"><label class="label" for="pairA">photo A, the start</label><input id="pairA" data-hint="control.pair_photo_a" placeholder="/Users/…/before.jpg" autocomplete="off" spellcheck="false"></div>'
 +'<div class="field wide"><label class="label" for="pairB">photo B, the finish</label><input id="pairB" data-hint="control.pair_photo_b" placeholder="/Users/…/after.jpg" autocomplete="off" spellcheck="false"></div>'
 +'<div class="field"><label class="label" for="pairName">name <span class="muted">(empty takes the files\')</span></label><input id="pairName" data-hint="control.pair_name" autocomplete="off" spellcheck="false"></div>'
 +'<div class="acts"><button class="btn primary" id="pairGo" data-hint="control.pair_create">start the transition</button><button class="btn ghost" id="pairCancel" data-hint="control.pair_new_job">cancel</button></div><div id="pairErr" class="formerr" role="alert"></div></div>';}
async function pairFixtures(){const sel=$('#pairFixture');if(!sel||sel.dataset.loaded)return;try{const fx=await api('/api/fixtures');sel.insertAdjacentHTML('beforeend',fx.map(f=>'<option value="'+esc(f.name)+'">'+esc(f.name+' · '+f.A.name+' → '+f.B.name)+'</option>').join(''));sel.dataset.loaded='1';}catch(e){$('#pairErr').textContent=e.message;}}
function pairFormSync(){const fx=$('#pairFixture').value;['#pairA','#pairB'].forEach(q=>{$(q).disabled=!!fx;});}
function openPairForm(){let f=$('#pairForm');if(!f){$('#flowForms').insertAdjacentHTML('beforeend',pairFormHTML());f=$('#pairForm');
  $('#pairFixture').onchange=pairFormSync;$('#pairCancel').onclick=()=>closeForms(true);
  $('#pairGo').onclick=()=>busy($('#pairGo'),()=>{const fx=$('#pairFixture').value,name=$('#pairName').value.trim(),a=$('#pairA').value.trim(),b=$('#pairB').value.trim();if(!fx&&(!a||!b)){formErr($('#pairErr'),a?'Photo B, the finish, is missing.':'Photo A, the start, is missing.',a?'#pairB':'#pairA');return null;}const body=fx?{flow:'pair',fixture:fx}:{flow:'pair',a,b};if(name)body.seq=name;return makeJob($('#pairErr'),body,fx?null:['pair',[a,b]],{a:'#pairA',b:'#pairB',seq:'#pairName'});});}
 pairFixtures();openForm('pair',f,$('#pairFixture').value?'#pairFixture':'#pairA');}

// ------------------------------------------------------------------ the wiring after a panel is drawn
// the picks file of each graded round, fetched once per job and file (S.pairPicks keys them by job id and path)
function pairPickKey(r){return S.view.job.id+'/'+r.grade.picks;}
async function pairLoadPicks(){const rs=(S.view.rounds||[]).filter(r=>r.grade&&r.grade.picks);S.pairPicks=S.pairPicks||{};let fresh=false;for(const r of rs){const k=pairPickKey(r);if(k in S.pairPicks)continue;try{S.pairPicks[k]=await api(pairBase()+'/file/'+r.grade.picks);fresh=true;}catch(e){S.pairPicks[k]=null;}}if(fresh&&JUDGE.includes(S.stage)&&!typing($('#panel')))renderPanel();}
function pairPicksOf(n){const v=S.view;const r=v.rounds.find(x=>x.n===n);const q=s=>document.querySelector(s);const best=(q('input[name="pairBest_'+n+'"]:checked')||{}).value||'';const clips={};
 r.candidates.forEach(c=>{const k=n+':'+c;const box=x=>!!(q('.pairProp[data-name="'+CSS.escape(k+':'+x)+'"]')||{}).checked;clips[c]={acceptable:!!(q('.pairAcc[data-name="'+CSS.escape(k)+'"]')||{}).checked,note:((q('.pairClipNote[data-name="'+CSS.escape(k)+'"]')||{}).value||'').trim(),props:{one_picture:box('one_picture'),transforms:box('transforms'),not_invented:box('not_invented')}};});
 const best_={};best_[v.job.seq]=best;return {date:new Date().toISOString(),page:v.job.id+' round '+n,best:best_,clips};}
function wirePair(){const v=S.view,p=$('#panel');wireCands(p);p.querySelectorAll('[data-show]').forEach(b=>b.onclick=()=>showInViewer(b.dataset.show,b.dataset.label));
 if(S.stage==='relation')renderViewer();
 // source B starts at the render's last frame, photo B, so a wipe at f 0 compares A with B (critique B, minor 7)
 if(S.stage==='render'&&!S.vw.render)S.vw.render={cmp:'single',a:'frame',b:'k1',wipe:50,onion:50,ab:'A'};
 if(renderHosts().includes(S.stage))showNewest(v.candidates.filter(c=>c.kind==='full'));
 if(JUDGE.includes(S.stage))pairLoadPicks();
 wireReview(PAIR_REVIEW,'#pairSkGo','#pairPgGo','.pairGrSave','.pairGrSkip');}
const PAIR_REVIEW={hints:{ask:'control.pair_skeptic',build:'control.pair_page',override:'control.pair_page_override',save:'control.pair_grade_save',skip:'control.pair_grade_skip'},brief:'#pairSkBrief',words:n=>'#pairWords_'+n,restart:'render',fix:'change the settings',
 ask:()=>{const names=checkedOr('.pairSkc',unjudgedNames());const crops=S.view.candidates.filter(c=>c.kind==='full'&&names.includes(c.name)).map(pairCrops);return sendReview('/requests/skeptic',{brief:fieldOr('#pairSkBrief',''),candidates:names,crops},askedSays);},
 build:without=>{const notes={};document.querySelectorAll('.pairPgNote').forEach(i=>{if(i.value.trim())notes[i.dataset.name]=i.value.trim();});return sendReview('/page',{title:fieldOr('#pairPgTitle',pageTitle()),intro:fieldOr('#pairPgIntro',''),footer:fieldOr('#pairPgFooter',''),notes,override:without||!!($('#pairPgOverride')||{}).checked,variants:pageVariants()},builtSays);},
 again:v=>({say:'Change a setting, then look at a draft.',act:draftAct(stageIn(v,'render'))}),
 // no answer is filled in for you: a round is graded once you chose the best render, or said that none is usable
 save:async n=>{const p=pairPicksOf(n);if(!Object.values(p.best)[0]){setMsg('Choose the best render first, or "none usable".','bad');const el=document.querySelector('input[name="pairBest_'+n+'"]');if(el)el.focus();return null;}return sendReview('/picks',{round:n,picks:p,text:fieldOr('#pairWords_'+n,'')},()=>'Round '+n+' is graded; your words are saved as you typed them.');},
 skip:n=>sendReview('/picks',{round:n,ungraded_by_his_word:true},()=>skippedSays(n))};
// ------------------------------------------------------------------ the next bar's rows: the relation, a draft, the full
// render, then the review rows every flow shares (next.js)
function pairNext(v,p){const st=n=>stageIn(v,n),rel=v.relation||{},r=st('render');const now=runningRow(v)||failedRow(v,p);if(now)return now;
 if(!rel.exists&&!v.candidates.length)return {key:'relation',stage:'relation',say:'Read how the two photos relate.',why:'About 2 s. It says if the clip will morph or pan.',act:runAct(st('relation')),also:[draftAct(r)]};
 const cls=(rel.report||{}).class;if(!v.candidates.length)return {key:'draft',stage:'render',say:'Look at a quick draft.',why:cls?'Class '+cls+', '+classWords(cls)+'. A draft is small and stays off the review page.':'A draft is small and stays off the review page.',act:draftAct(r),also:[fullAct(r)]};
 if(draftWaits(v)||!v.candidates.some(c=>c.kind==='full'))return {key:'full',stage:'render',say:'The draft is ready.',why:FULL_WHY,act:fullAct(r),also:[settingsAct('render','change the settings')]};
 return reviewRow(v,p);}

Object.assign(flowEntry('pair'),{
 panels:{import:pairImport,relation:pairRelation,verdict:pairVerdict,render:pairRender,skeptic:pairSkeptic,page:pairPage,grades:pairGrades},
 wire:wirePair,sources:pairSources,candRow:pairCandRow,plots:pairPlots,measures:pairMeasures,record:pairRecord,newJob:openPairForm,inputsWord:'photos',
 start:{order:2,title:'Turn one photo into another',takes:'two photos, of one scene or of two',word:'transition',paths:['pairA','pairB']},
 groups:[['Prepare',['import','relation']],['Make',['render']],['Judge',['skeptic','page','grades']]],next:pairNext,review:PAIR_REVIEW,baseName:k=>(k.preset||'morph')+'_'+String(+k.seconds).replace('.','p')+'s',
 runIds:{relation:['pairRelRun','control.pair_relation_run'],verdict:['pairVerdictRun','control.pair_verdict_run']},main:{render:['preset','seconds']},
 hosts:['relation','render'],
 graph:{hosts:['relation','render'],cost:{relation:'The relation folder is replaced',verdict:'The verdict folder is replaced',render:'A new render under the name the inspector holds'}}});
