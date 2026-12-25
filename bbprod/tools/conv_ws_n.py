# usage: python3 conv_ws.py dl/te.html dl/pg.html  -> pg-like html (h3 "R|Title"), parts in parts.json (name,start index)
import sys,re,json
from lxml import html
src,out=sys.argv[1:3]
c=html.parse(src).getroot().xpath('//div[@class="prp-pages-output"]')[0]
for i,r in enumerate(c.xpath('.//sup[@class="reference"]'),1):
    r.getparent().replace(r,html.fromstring('<span>@@N%d@@</span>'%i)) if False else None
    p=r.getparent(); tail=r.tail or ''; prev=r.getprevious()
    mk='@@N%d@@'%i
    if prev is not None: prev.tail=(prev.tail or '')+mk+tail
    else: p.text=(p.text or '')+mk+tail
    p.remove(r)
for bad in c.xpath('.//div[contains(@class,"ws-noexport")]|.//div[@id="headertemplate"]|.//div[@id="ws-data"]|.//span[contains(@class,"pagenum")]|.//sup[@class="reference"]|.//div[contains(@class,"tableItem")]'):
    if bad.getparent() is not None: bad.drop_tree()
def clean(e):
    s=html.tostring(e,encoding='unicode')
    s=re.sub(r'<sup[^>]*>(.*?)</sup>',r'\1',s)
    s=re.sub(r'<span class="sc">(.*?)</span>',r'\1',s)
    s=re.sub(r'<span[^>]*>(.*?)</span>',r'\1',s,flags=re.S)
    s=re.sub(r'</?a( [^>]*)?>','',s); s=re.sub(r'<(/?)b>','',s)
    s=re.sub(r'\s*<br\s*/?>\s*',' ',s).replace('‌','')
    s=re.sub(r'^<p[^>]*>|</p>\s*$','',s.strip())
    return re.sub(r'\s+',' ',s).strip()
o=['<html><head><meta charset="utf-8"><title>x</title></head><body>'];parts=[];n=0
for e in list(c.iter()):
    if e.tag=='h2':
        t=re.sub(r'\s+',' ',e.text_content()).strip()
        if 'TABLE' in t.upper(): break
        parts.append((t.capitalize(),n+1))
    elif e.tag=='h3':
        t=re.sub(r'\s+',' ',e.text_content()).strip()
        m=re.match(r'^([IVXL]+)\.?\s*[—-]?\s*(.*)$',t)
        if m: 
            n+=1;ti=m.group(2).strip()
            if ti.endswith('.'): ti=ti[:-1]
            o.append(f'<h3>{m.group(1)}|{ti}</h3>' if ti else f'<h3>{m.group(1)}</h3>')
        else: o.append(f'<h3>{t}</h3>')
    elif e.tag=='p' and e.getparent().tag=='div' and not e.xpath('ancestor::div[contains(@style,"float")]'):
        s=clean(e)
        if re.sub(r'<[^>]+>','',s).strip(): o.append('<p>'+s+'</p>')
    elif e.tag=='hr': o.append('<p>* * *</p>')
o.append('</body></html>')
open(out,'w',encoding='utf8').write('\n'.join(o)); json.dump(parts,open('parts.json','w'),ensure_ascii=False)
print(n,parts)
