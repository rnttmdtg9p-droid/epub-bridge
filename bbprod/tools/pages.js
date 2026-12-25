// node pages.js OUTDIR file1.xhtml[@anchor] ... -> p0.png, p1.png ... (600x900)
const { chromium } = require('playwright');
(async()=>{const [,,out,...fs]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:600,height:900}});
for(const [i,f] of fs.entries()){const [file,anchor]=f.split('@');await p.goto('file://'+file);await p.waitForTimeout(300);
 if(anchor){await p.evaluate(a=>{const e=document.getElementById(a);if(e)e.scrollIntoView();},anchor);}
 await p.screenshot({path:`${out}/p${i}.png`});}
await b.close();})();
