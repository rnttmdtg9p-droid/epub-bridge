# trpost_it.py SRC : after trfr_it: lang attrs, <title>, toc.json titles from translated headings, prose <br/> -> space
import sys,os,re,json,html
S=sys.argv[1]; T=S+'/text'; VERSE='--verse' in sys.argv
open(S+'/lang','w').write('it-IT')
def strip(x): return html.unescape(re.sub(r'<[^>]+>','',x)).strip()
titles={}
for f in os.listdir(T):
    p=f'{T}/{f}'; x=open(p,encoding='utf-8').read()
    x=x.replace('lang="fr-FR"','lang="it-IT"').replace('xml:lang="fr-FR"','xml:lang="it-IT"')
    def fixp(m):
        inner=re.sub(r'^\s*(<br/>\s*)+','',m.group(2))
        if VERSE and '<br/>' in inner: return '<p class="bb-verse">'+inner+'</p>'
        return '<p>'+re.sub(r'\s*<br/>\s*',' ',inner)+'</p>'
    x=re.sub(r'(<p>)(.*?)(</p>)',fixp,x,flags=re.S)
    m=re.search(r'<hgroup><h2[^>]*>(.*?)</h2>(?:<p epub:type="title">(.*?)</p>)?</hgroup>',x,re.S)
    if m: t=strip(m.group(1))+('. '+strip(m.group(2)) if m.group(2) else '')
    else:
        m=re.search(r'<h2[^>]*>(.*?)</h2>',x,re.S); t=strip(m.group(1)) if m else None
    if t:
        titles[f]=t; x=re.sub(r'<title>.*?</title>','<title>'+html.escape(t,quote=False)+'</title>',x,count=1,flags=re.S)
    open(p,'w',encoding='utf-8').write(x)
toc=json.load(open(S+'/toc.json'))
def w(l):
    for e in l:
        f=os.path.basename(e['h'].split('#')[0])
        if f in titles: e['t']=titles[f]
        w(e['c'])
w(toc); json.dump(toc,open(S+'/toc.json','w'),indent=1,ensure_ascii=False)
print(len(titles),'titles')
