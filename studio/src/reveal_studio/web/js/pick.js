// pick.js: a photo, a clip or a folder through this Mac's file dialog, which the server opens on a press (server/pick.py):
// a browser gives a page no path of a file it picked. Two functions: pickPath asks, drawPicked draws what was picked.
'use strict';
S.pickIds={};
// kind: 'photo', 'folder', 'clip' or 'photo_or_clip'. opts: {btn: the pressed button, multiple, prompt: a 'prompt.…' key of
// registry/hints_pick.py}. Resolves with the full paths, or [] after a cancel; rejects with the server's sentence (and
// `extra.typed` where no program opens a dialog). A second press on the same button sends nothing.
async function pickPath(kind,opts){const o=opts||{};
 // the id of each path opens its small picture on the start screen (home.js pickPics); a path itself opens nothing
 const ask=async()=>{const r=await api('/api/pick',{kind,multiple:!!o.multiple,prompt_key:o.prompt||null});r.paths.forEach((p,i)=>{S.pickIds[p]=(r.ids||[])[i];});return r.paths;};
 if(!o.btn)return ask();
 return (await busy(o.btn,()=>{o.btn.textContent='the file dialog is open';return ask();}))||[];}
const pickLeaf=p=>String(p).replace(/\/+$/,'').split('/').pop()||String(p);
function pickSay(paths){return paths.length>1?paths.length+' files: '+pickLeaf(paths[0])+' … '+pickLeaf(paths[paths.length-1]):pickLeaf(paths[0]);}
// Draws the pick into `host` (an empty element of a form) and keeps it there as `host.picked`, a list of full paths: a
// button before the first pick, then the short name with the full path in its title and a "change" button. opts: {kind,
// multiple, prompt, label: the first button's words, aria: what is picked, for the "change" button, onpick: paths =>
// nothing, called after a new pick}. A cancel changes nothing. Where no program opens a dialog, the server says so on the
// first press: that field turns into a typed one, and so does every field drawn after it. No other case shows one.
function drawPicked(host,paths,opts){const o=opts||{},label=o.label||'choose…',ps=(paths||[]).filter(Boolean),all=ps.join('\n');host.picked=ps;
 const set=got=>{host.picked=got;if(o.onpick)o.onpick(got);};
 if(S.noDialog){host.innerHTML='<span class="muted">'+esc(S.noDialog)+'</span>'+(o.multiple?'<textarea rows="4" ':'<input ')+'class="pick-typed" data-hint="control.pick_typed" aria-label="'+esc(o.aria||label)+'" autocomplete="off" spellcheck="false">'+(o.multiple?'</textarea>':'');
  const el=host.querySelector('.pick-typed');el.value=all;el.oninput=()=>set(el.value.split('\n').map(x=>x.trim()).filter(Boolean));return;}
 host.innerHTML=ps.length?'<span class="data" title="'+esc(all)+'">'+esc(pickSay(ps))+'</span> <button type="button" class="btn ghost" data-pick data-hint="control.pick_change" data-detail="'+esc(all)+'" aria-label="change '+esc(o.aria||pickSay(ps))+'">change</button>'
  :'<button type="button" class="btn" data-pick data-hint="control.pick">'+esc(label)+'</button>';
 const b=host.querySelector('[data-pick]');
 b.onclick=async()=>{host.querySelectorAll('.fielderr').forEach(x=>x.remove());let got;
  try{got=await pickPath(o.kind,{btn:b,multiple:o.multiple,prompt:o.prompt});}
  catch(e){if(e.extra&&e.extra.typed){S.noDialog=e.message;drawPicked(host,ps,o);host.querySelector('.pick-typed').focus();return;}
   host.insertAdjacentHTML('beforeend','<span class="fielderr" role="alert">'+esc(e.message)+'</span>');return;}
  if(!got.length)return;drawPicked(host,got,o);focusQuiet(host.querySelector('[data-pick]'));set(got);};}
