import re,glob,json,sys,html as H
from lxml import html
def val(s):
    m={'I':1,'V':5,'X':10,'L':50};t=0
    for i,c in enumerate(s):
        v=m[c]; t+= -v if i+1<len(s) and m[s[i+1]]>v else v
    return t
files=sorted(glob.glob(sys.argv[1]+'/OPS/c[0-9]*_*.xhtml'),key=lambda f:int(re.search(r'/c(\d+)_',f).group(1)))
files=[f for f in files if not re.search(r'/c0_',f)]
SKIP=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else []
files=[f for f in files if not any(x in f for x in SKIP)]
k=0;notes={};out=['<html><head><meta charset="utf-8"><title>x</title></head><body>']
def inline(e):
    s=html.tostring(e,encoding='unicode',with_tail=False)
    s=re.sub(r'<span[^>]*typeof="mw:DisplaySpace"[^>]*>.*?</span>',' ',s,flags=re.S)
    s=re.sub(r'<span class="sc">(.*?)</span>',r'\1',s,flags=re.S)
    s=re.sub(r'<span class="[^"]*pagenum[^"]*"[^>]*>\s*</span>','',s)
    s=re.sub(r'<span[^>]*>\s*</span>','',s)
    s=re.sub(r'<span[^>]*>(.*?)</span>',r'\1',s,flags=re.S)
    s=re.sub(r'</?a( [^>]*)?>','',s);s=re.sub(r'<(/?)b>','',s)
    s=re.sub(r'<(div|p)[^>]*>','',s);s=re.sub(r'</(div|p)>','',s)
    s=re.sub(r'\s*<br\s*/?>\s*','<br/>',s)
    s=re.sub(r'<(?!/?(i|em|br)\b)[^>]+>','',s)
    s=re.sub(r'<(/?)em>',r'<\1i>',s)
    s=re.sub(r'[ \t\r\n]+',' ',s).strip()
    s=re.sub(r'^(<br/>\s*)+','',s); s=re.sub(r'(\s*<br/>)+$','',s)
    return s
for f in files:
    t=html.parse(f).getroot()
    cs=t.xpath('//div[contains(@class,"prp-pages-output")]') or t.xpath('//div[contains(@class,"testi")]')
    if not cs: print('NO PRP',f); continue
    c=cs[0]
    # notes
    refs=c.xpath('.//sup[contains(@class,"mw-ref")]')
    lis={li.get('id'):li for li in t.xpath('//ol[contains(@class,"references")]/li')}
    for r in refs:
        a=r.xpath('.//a/@href')[0].lstrip('#')
        li=lis[a]
        k+=1
        rt=li.xpath('.//span[contains(@class,"reference-text")]')[0]
        notes[str(k)]=inline(rt)
        mk=html.fromstring('<span>@@N%d@@</span>'%k); mk.tail=r.tail
        r.getparent().replace(r,mk)
    cur=[]
    def flush():
        pass
    ttl=re.sub(r'\s+',' ',t.xpath('string(//title)')).strip()
    mt=re.match(r'^(\d+|[IVXLC]+)\.\s+(.*)$',ttl) or re.match(r'^(?:CAPITOLO|Capitolo)\s+([IVXLC]+)\s*[-–—:]\s*(.*)$',ttl)
    if mt: out.append('<h3>%s|%s</h3>'%(mt.group(1),mt.group(2).rstrip('.')))
    elif re.match(r'^Capitolo\s+[IVXLC0-9]+$',ttl): out.append('<h3>%s</h3>'%ttl.split()[-1])
    else: out.append('<h3>%s</h3>'%ttl)
    hd=ttl.split()[-1] if ttl else ''
    ttlbare=mt.group(2).rstrip('.') if mt else ttl
    for dv in list(c.xpath('.//div[contains(@class,"block")]')):
        tl=re.sub(r'\s+',' ',dv.tail or '').strip()
        if tl:
            np_=html.fromstring('<p>\u00a7Q\u00a7'+tl.replace('&','&amp;').replace('<','&lt;')+'</p>'); dv.tail=''
            dv.addnext(np_)
    for e in c.iterdescendants():
        if e.tag=='hr': out.append('<p>* * *</p>')
        elif e.tag=='p':
            if any(a.tag=='div' and ('poem' in (a.get('class') or '') or 'centertext' in (a.get('class') or '')) for a in e.iterancestors()): continue
            s_=inline(e)
            plain=re.sub(r'<[^>]+>','',s_).strip()
            if not plain or plain.rstrip('.')==hd.rstrip('.') or plain.rstrip('.')==ttl.rstrip('.'): continue
            out.append('<p>'+s_+'</p>')
        elif e.tag=='div':
            cl=e.get('class') or ''
            if 'poem' in cl:
                ls=[inline(p) for p in e.iter('p')]
                out.append('<p>\u00a7V\u00a7'+'<br/>'.join(x for x in ls if x)+'</p>')
            elif 'centertext' in cl:
                s_=inline(e); plain=re.sub(r'<[^>]+>','',s_).strip()
                if plain and plain.rstrip('.')!=hd.rstrip('.') and plain.rstrip('.')!=ttl.rstrip('.') and not plain.startswith('§') and not plain.upper().startswith('CAPITOLO') and ttlbare not in plain and not re.match(r'^[IVXLC]+\.?$',plain): out.append('<p>\u00a7C\u00a7'+s_+'</p>')
out.append('</body></html>')
open('dl/pg.html','w',encoding='utf8').write('\n'.join(out))
json.dump(notes,open('notes.json','w'),ensure_ascii=False)
print(k)
