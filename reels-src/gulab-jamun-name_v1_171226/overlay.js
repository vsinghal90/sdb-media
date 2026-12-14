// Usage: node overlay.js <html> <outdir> <total> -> o_%04d.png text-only frames at 30 fps (transparent)
const {chromium}=require('playwright');const path=require('path');
(async()=>{const [html,out,T]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(html));
await p.evaluate(()=>{const w=document.getElementById('wrap');w.style.padding=0;document.getElementById('panel').style.display='none';const v=document.getElementById('view');v.style.maxWidth='none';const s=document.getElementById('stage');s.style.transform='none';s.style.background='transparent';document.body.style.background='transparent';document.documentElement.style.background='transparent';
 const st=document.createElement('style');st.textContent='.vid{visibility:hidden!important}';document.head.appendChild(st);window.showClip=()=>{};});
await p.evaluate(()=>document.fonts.ready);
const n=Math.round(+T*30);const el=p.locator('#stage');
for(let i=0;i<n;i++){await p.evaluate(x=>{t=x;render()},i/30);
 await el.screenshot({path:`${out}/o_${String(i+1).padStart(4,'0')}.png`,omitBackground:true});}
await b.close();})();
