// Usage: node render.js <html> <outdir> [times...] -> stage frames at each time (1080x1920), safe zone shown with SAFE=1
const {chromium}=require('playwright');const path=require('path');
(async()=>{const [html,out,...ts]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+path.resolve(html)+(process.env.SAFE?'#safe':''));
for(const t of ts){await p.evaluate(x=>{t=x;render()},+t);
 await p.evaluate(()=>{const w=document.getElementById('wrap');w.style.padding=0;document.getElementById('panel').style.display='none';const v=document.getElementById('view');v.style.maxWidth='none';const s=document.getElementById('stage');s.style.transform='none';});
 await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
 await p.locator('#stage').screenshot({path:`${out}/f_${t}.png`});}
await b.close();})();
