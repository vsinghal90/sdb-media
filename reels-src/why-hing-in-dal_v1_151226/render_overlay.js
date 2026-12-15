// Usage: node render_overlay_v3.js <html> <outdir> -> transparent text overlay frames at 30 fps (videos hidden)
const {chromium}=require('playwright');const path=require('path');
(async()=>{const [html,out]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(html));
await p.evaluate(()=>{const w=document.getElementById('wrap');w.style.padding=0;document.getElementById('panel').style.display='none';document.querySelectorAll('.vid').forEach(v=>{v.pause();v.remove()});const v=document.getElementById('view');v.style.maxWidth='none';const s=document.getElementById('stage');s.style.transform='none';s.style.background='transparent';document.body.style.background='transparent';document.documentElement.style.background='transparent';window.showClip=()=>{};});
await p.evaluate(()=>document.fonts.ready);
const N=Math.round(+process.env.TOT*30);
for(let i=0;i<N;i++){await p.evaluate(x=>{t=x;render()},i/30);
 await p.locator('#stage').screenshot({path:`${out}/o_${String(i).padStart(4,'0')}.png`,omitBackground:true});}
await b.close();})();
