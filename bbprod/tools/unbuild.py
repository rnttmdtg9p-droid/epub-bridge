# unbuild.py EPUBDIR OUTSRC : reconstruct BB src/ tree from a built BB EPUB
import sys,os,re,json,shutil
from lxml import etree
E,O=sys.argv[1],sys.argv[2]
T=os.path.join(E,'OEBPS/text'); os.makedirs(O+'/text',exist_ok=True); os.makedirs(O+'/images',exist_ok=True); os.makedirs(O+'/css',exist_ok=True)
for f in sorted(os.listdir(T)):
    if f.startswith('bb-'): continue
    s=open(os.path.join(T,f),encoding='utf-8').read()
    s=re.sub(r'<link [^>]*/>','',s)
    s=s.replace(' class="source-text bb-chapter-document"','').replace(' class="chapter bb-reference-opening"','')
    def hd(m):
        h=m.group(1)
        num=re.search(r'<strong class="bb-chapter-number">(.*?)</strong>',h)
        tit=re.search(r'<span class="bb-chapter-title[^"]*">(.*?)</span></h1>',h,re.S)
        t=tit.group(1) if tit else ''
        if num:
            r='<hgroup><h2 epub:type="ordinal z3998:roman">%s</h2>'%num.group(1)
            if t: r+='<p epub:type="title">%s</p>'%t
            return r+'</hgroup>'
        return '<h2>%s</h2>'%t
    s=re.sub(r'<header class="bb-opening-page">(.*?)</header>',hd,s,flags=re.S)
    s=re.sub(r'<span class="bb-dropcap-box"><span class="bb-dropcap">(.*?)</span></span>',r'\1',s)
    s=s.replace('<p class="article-lead">','<p>')
    s=re.sub(r'<p class="article-lead ([^"]*)">',r'<p class="\1">',s)
    open(os.path.join(O,'text',f),'w',encoding='utf-8').write(s)
for f in os.listdir(E+'/OEBPS/images'):
    if f in ('bb-logo.png','cover.jpg','jamie-leigh.jpg','portrait.jpg'): continue
    shutil.copy(E+'/OEBPS/images/'+f,O+'/images/'+f)
C=E+'/OEBPS/css/'
shutil.copy(C+'src-core.css',O+'/css/core.css'); shutil.copy(C+'src-local.css',O+'/css/local.css')
opf=open(E+'/OEBPS/content.opf',encoding='utf-8').read()
man=dict(re.findall(r'<item [^>]*id="([^"]+)"[^>]*href="([^"]+)"',opf)); man.update({a:b for b,a in re.findall(r'<item [^>]*href="([^"]+)"[^>]*id="([^"]+)"',opf)})
sp=[os.path.basename(man[i]) for i in re.findall(r'<itemref idref="([^"]+)"',opf)]
sp=[x for x in sp if not x.startswith('bb-')]
json.dump(sp,open(O+'/spine.json','w'),indent=1,ensure_ascii=False)
nav=etree.parse(E+'/OEBPS/nav.xhtml'); ns={'h':'http://www.w3.org/1999/xhtml'}
def walk(ol):
    out=[]
    for li in ol.findall('h:li',ns):
        a=li.find('h:a',ns); h=a.get('href').split('#')[0]
        if os.path.basename(h).startswith('bb-'): continue
        sub=li.find('h:ol',ns)
        out.append({'t':''.join(a.itertext()),'h':h,'c':walk(sub) if sub is not None else []})
    return out
toc=nav.xpath('//h:nav[@epub:type="toc"]/h:ol',namespaces={**ns,'epub':'http://www.idpf.org/2007/ops'})[0]
json.dump(walk(toc),open(O+'/toc.json','w'),indent=1,ensure_ascii=False)
print(len(sp),'spine')
