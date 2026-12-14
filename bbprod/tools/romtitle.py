# romtitle.py : h2 "ROMAN|Title" -> hgroup in src/text/cap-*.xhtml and toc "ROMAN. Title"
import re,glob,json
for f in sorted(glob.glob('src/text/cap-*.xhtml')):
    s=open(f,encoding='utf-8').read()
    m=re.search(r'<h2>([IVXLC0-9]+)\|(.*?)</h2>',s)
    if not m: continue
    r,t=m.group(1),m.group(2).strip()
    s=s.replace(m.group(0),'<hgroup><h2 epub:type="ordinal z3998:roman">%s</h2><p epub:type="title">%s</p></hgroup>'%(r,t))
    s=re.sub(r'<title>.*?</title>','<title>%s. %s</title>'%(r,t),s,1)
    open(f,'w',encoding='utf-8').write(s)
toc=json.load(open('src/toc.json'))
for e in toc:
    if '|' in e['t']:
        r,t=e['t'].split('|',1); e['t']='%s. %s'%(r,t.strip())
json.dump(toc,open('src/toc.json','w'),ensure_ascii=False,indent=1)
