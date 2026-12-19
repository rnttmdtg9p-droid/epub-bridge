// node leadlines.js DIR f1.xhtml ... -> JSON [{f,sec,lines,cap,first}] for every BB opening lead,
// measured at 393 CSS px viewport, 100% text, with any drop cap removed (LEAD line-count rule).
const { chromium } = require('playwright');
(async()=>{const [,,dir,...files]=process.argv;const b=await chromium.launch();const p=await b.newPage({viewport:{width:393,height:852}});
const out=[];
for(const f of files){await p.goto('file://'+dir+'/'+f);await p.evaluate(()=>document.fonts.ready);
 const r=await p.evaluate(()=>{const res=[];
  for(const h of document.querySelectorAll('header.bb-opening-page')){
   let lead=null;
   for(let c=h.nextElementSibling;c;c=c.nextElementSibling){
     if(c.tagName.toLowerCase()==='section')break;
     if(c.tagName.toLowerCase()==='blockquote'&&/letter/.test(c.getAttribute('epub:type')||'')){
       const q=[...c.children].find(q=>q.tagName.toLowerCase()==='p'&&!/salutation|dateline|epigraph|signature/.test((q.className||'')+' '+(q.getAttribute('epub:type')||'')));
       if(!q)break; lead=q;break;}
     if(c.tagName.toLowerCase()!=='p')continue;
     const cls=(c.className||'')+' '+(c.getAttribute('epub:type')||'');
     if(/bb-chapter-argument|stage-direction|dateline|epigraph|salutation/.test(cls))continue;
     lead=c;break;}
   if(!lead){continue;}
   const cl=lead.cloneNode(true);
   for(const bx of cl.querySelectorAll('.bb-dropcap-box')){bx.replaceWith(document.createTextNode(bx.textContent));}
   cl.classList.remove('article-lead');cl.style.textIndent='0';
   lead.parentNode.insertBefore(cl,lead);
   const lh=parseFloat(getComputedStyle(cl).lineHeight)||parseFloat(getComputedStyle(cl).fontSize)*1.5;
   const lines=Math.round(cl.getBoundingClientRect().height/lh);
   cl.remove();
   const sec=h.closest('section,article');
   res.push({sec:sec?sec.id:'',lines,cap:!!lead.querySelector('.bb-dropcap-box'),first:(lead.textContent.trim()[0]||''),cls:lead.className||'',et:lead.getAttribute('epub:type')||''});}
  return res;});
 for(const x of r)out.push({f,...x});}
console.log(JSON.stringify(out));await b.close();})();
