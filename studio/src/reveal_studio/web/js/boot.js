// boot.js: the boot: the registry, the rail, the job this tab had open, the last one opened, or the start screen; the frame
// keys.
'use strict';
// The frame keys while a render's viewer is on screen: left and right (or , and .) step one frame, shift ten; m marks
// the frame. Space plays only from the picture, the scrubber or no control: a focused button keeps Space as its own
// press (critique A2, P2 1). A key with Cmd, Ctrl or Alt is the browser's or the editor's.
document.addEventListener('keydown',e=>{if(!S.render||!$('#scrub')||e.metaKey||e.ctrlKey||e.altKey)return;const t=e.target;if(t.matches('input,textarea,select')&&t.id!=='scrub')return;
 const n=S.render.frames_available||S.render.frames;const d=e.shiftKey?10:1;
 if(e.key==='ArrowRight'||e.key==='.'){S.frame=Math.min(n-1,S.frame+d);showFrame();e.preventDefault();}
 else if(e.key==='ArrowLeft'||e.key===','){S.frame=Math.max(0,S.frame-d);showFrame();e.preventDefault();}
 else if(e.key===' '){if(t!==document.body&&t.id!=='scrub'&&!t.closest('#frameBox'))return;togglePlay();e.preventDefault();}
 else if(e.key==='m'){markFrame();}});
// boot: the registry and the jobs, then the job this tab had open on its stage, else the last job opened in this browser on
// its next step ("studio reopens last job is ok", 2026-11-04). A tab left on the start screen stays there on a reload.
(async()=>{try{S.reg=await api('/api/registry');$('#ver').textContent='127.0.0.1:'+S.reg.port;$('#ver').title=S.reg.ui_version;applyViewMode();await loadJobs();}catch(e){showHome(true);serverGone();return;}
 loadModels().catch(()=>{});let o=null,own=false;try{const t=JSON.parse(sessionStorage.getItem('studio_open')||'null');own=!!(t&&t.id);o=t||{id:localStorage.getItem('studio_job')};}catch(e){}
 // a job you put away is in no list, and this tab still has it open
 if(o&&(own||S.jobs.some(j=>j.id===o.id)))goJob(o.id,o.stage);else showHome(true);})();
