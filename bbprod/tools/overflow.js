// node overflow.js DIR file1.xhtml file2.xhtml ...  -> JSON list of overflow findings
const { chromium } = require('playwright');
(async()=>{const [,,dir,...files]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:400,height:800}});
const out=[];
for(const f of files){await p.goto('file://'+dir+'/'+f);await p.evaluate(()=>document.fonts.ready);
 for(const w of [378,393,400]){await p.setViewportSize({width:w,height:800});
  for(const s of [100,150,200]){
   const r=await p.evaluate((s)=>{let st=document.getElementById('__qa');if(!st){st=document.createElement('style');st.id='__qa';document.head.appendChild(st);}
     st.textContent=`html{font-size:${s}% !important}`;document.body.offsetHeight;
     const de=document.documentElement;const W=de.clientWidth;
     if(de.scrollWidth<=W+1)return null;
     const bad=[];for(const e of document.body.querySelectorAll('*')){const q=e.getBoundingClientRect();if(q.right>W+1&&q.width>0){bad.push(e.tagName.toLowerCase()+(e.className?'.'+String(e.className).split(' ').join('.'):'')+' '+Math.round(q.right)+' '+(e.textContent||'').trim().slice(0,40));if(bad.length>4)break;}}
     return {sw:de.scrollWidth,W,bad};},s);
   if(r)out.push({f,w,s,...r});}}}
console.log(JSON.stringify(out,null,0));await b.close();})();
