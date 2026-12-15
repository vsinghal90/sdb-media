// Usage: node cut/frames.js <html> <outdir> t1 t2 ... -> 540x960 frame checks (video seeked + text layer)
const {chromium}=require('playwright');const path=require('path');
(async()=>{const [html,out,...ts]=process.argv.slice(2);const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1500,height:1000}});await p.goto('file://'+path.resolve(html));
await p.evaluate(()=>document.fonts.ready);
for(const x of ts){await p.evaluate(x=>{t=+x;render()},x);await p.waitForTimeout(400);
 await p.evaluate(()=>new Promise(r=>{const v=[...document.querySelectorAll('.vid')].find(v=>v.style.display=='block');if(!v)return r();if(v.readyState>=2&&!v.seeking)return r();v.addEventListener('seeked',()=>r(),{once:true});setTimeout(r,1500)}));
 await p.locator('#stage').screenshot({path:`${out}/f_${x}.jpg`,quality:70,scale:'css'});}
await b.close();})();
