// node shot.js in.html out.png W H  -> prints bbox json of .title,.author,.sub,.pub
const { chromium } = require('playwright');
(async()=>{const [,,inp,out,W,H]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:1});
await p.goto('file://'+inp,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
const bb=await p.evaluate(()=>[...document.querySelectorAll('.title,.author,.sub,.pub,[data-chk]')].map(e=>{const q=e.getBoundingClientRect();return [e.className||e.dataset.chk,Math.round(q.left),Math.round(q.top),Math.round(q.right),Math.round(q.bottom)]}));
console.log(JSON.stringify(bb));await p.screenshot({path:out});await b.close();})();
