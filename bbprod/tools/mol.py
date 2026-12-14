#!/usr/bin/env python3
"""mol.py cfg.json -- Chasles Molière (PG Œuvres complètes) play -> src/ (run in book dir)
cfg: {"file","a","b" (1-based line range of the play incl. notice),"title","premiere","cast":[[role,actor],..],"setting",
      "epitre_title" (opt), "acts":["Acte premier",..]}"""
import re, json, sys, html
from lxml import html as LH
C=json.load(open(sys.argv[1]))
L=open(C['file'],encoding='utf-8').read().split('\n')
full='\n'.join(L)
raw='\n'.join(L[C['a']-1:C['b']])
# notes
NOTES={}
def note_text(i):
    m=re.search(r'<p><a href="#FNanchor_%s" id="Footnote_%s"[^>]*><span class="label">\[[^\]]*\]</span></a>(.*?)</p>\s*(?=<p><a href="#FNanchor|</div>|<hr|<h)'%(i,i),full,re.S)
    if not m:
        m=re.search(r'id="Footnote_%s"[^>]*>.*?</a>(.*?)</p>'%i,full,re.S)
    return m.group(1)
def fn(m):
    i=m.group(1); NOTES[i]=None; return '@@N%s@@'%i
raw=re.sub(r'<a class="fnanchor[^"]*" href="#Footnote_(\d+)" id="FNanchor_\d+">\[\d+\]</a>',fn,raw)
raw=re.sub(r'<span class="pagenum">.*?</span>','',raw,flags=re.S)
raw=re.sub(r'<span class="pagenum"[^>]*>\d*</span>','',raw)
raw=re.sub(r'<ins class="correction"[^>]*>(.*?)</ins>',r'\1',raw,flags=re.S)
raw=re.sub(r'<p>\s*</p>','',raw)
for a,b in C.get('fix',[]): raw=raw.replace(a,b)
def cl(s):
    s=html.unescape(s)
    s=re.sub(r'<br\s*/?>',' ',s); s=re.sub(r'</?(a|span|b|u)\b[^>]*>','',s)
    s=re.sub(r'<em>','<i>',s).replace('</em>','</i>')
    s=re.sub(r'<i [^>]*>','<i>',s)
    s=re.sub(r'\s+',' ',s).strip()
    s=s.replace('&','&amp;')
    s=re.sub(r"(?<=[^<>\s])'|'(?=\w)","’",s)  # apostrophes
    s=s.replace('--',' — ')
    return s
for i in list(NOTES):
    t=note_text(i); NOTES[i]='<p>'+cl(t)
json.dump(NOTES,open('notes.json','w'),ensure_ascii=False,indent=0)
doc=LH.fromstring('<div>'+raw+'</div>')
def inner(e,keepnote=True):
    s=LH.tostring(e,encoding='unicode',with_tail=False)
    s=re.sub(r'^<[^>]+>','',s); s=re.sub(r'</[a-z0-9]+>\s*$','',s)
    if keepnote: s=re.sub(r'<span class="note">(.*?)</span>',lambda m:'\x01'+m.group(1)+'\x02',s,flags=re.S)
    s=re.sub(r'<span class="smcap">(.*?)</span>',lambda m:'\x03'+m.group(1)+'\x04',s,flags=re.S)
    s=cl(s)
    return s
SMALL={'de','du','des','la','le','les','et','à','d’','l’'}
def namecase(s):
    out=[]
    for i,w in enumerate(s.split(' ')):
        lw=w.lower()
        if i>0 and lw in SMALL: out.append(lw); continue
        out.append('-'.join(p[:1]+p[1:].lower() for p in w.split('-')))
    r=' '.join(out)
    r=re.sub(r"(L|D)’([a-zéè])",lambda m:m.group(1)+'’'+m.group(2).upper(),r)
    r=re.sub(r"^(Un|Une|Deux|Trois|Le|La|Les) (\w)",lambda m:m.group(1)+' '+m.group(2).lower(),r)
    return r
def caps2name(s):
    return re.sub(r"[A-ZÉÈÊÀÂÎÏÔÛÜËÇŒÆ’][A-ZÉÈÊÀÂÎÏÔÛÜËÇŒÆ’\-]+(?: (?:DE |DU |D’|LA |LE )?[A-ZÉÈÊÀÂÎÏÔÛÜËÇŒÆ’\-]+)*",lambda m:namecase(m.group(0)) if len(m.group(0))>1 else m.group(0),s)
def sc(s):  # smallcaps markers -> name case
    return re.sub('\x03(.*?)\x04',lambda m:(m.group(1).lower() if m.group(1).lower() in SMALL else caps2name(m.group(1))) if m.group(1).isupper() else m.group(1),s)
def didas(s):
    return re.sub('\x01(.*?)\x02',lambda m:'<span class="bb-didas">%s</span>'%m.group(1).strip(),s)
HEAD='''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="fr-FR" xml:lang="fr-FR">
<head><title>%s</title></head>
<body epub:type="%s">
<section id="%s" epub:type="%s" role="%s">
'''
def W(fn,title,body,mt='bodymatter',et='chapter',role='doc-chapter'):
    open('src/text/'+fn,'w',encoding='utf-8').write(HEAD%(re.sub('<[^>]+>','',title),mt,fn[:-6],et,role)+body+'\n</section>\n</body>\n</html>\n')
ROM=r'[IVXL]+'
notice=[];epitre=[];acts=[];mode='notice';cur=None
for e in doc.iter():
    if not isinstance(e.tag,str): continue
    cls=e.get('class') or ''
    if e.xpath('ancestor::div[@class="stanza" or @class="poem" or @class="stanzanoindent" or @class="cpoesie"]') and not (e.tag=='div' and cls in('stanza','poem')): continue
    if e.tag=='h2': continue
    if e.tag=='p' and cls=='center' and mode=='notice' and not notice: continue  # premiere line (in cfg)
    if e.tag=='p' and cls=='totop1': mode='epitre'; continue
    if e.tag=='table' or e.xpath('ancestor::table'): mode='cast'; continue
    if e.tag=='p' and cls in('pacte','vacte'):
        mode='play'; cur=[]; acts.append(cur); continue
    t=inner(e) if e.tag=='p' else ''
    if mode=='notice':
        if e.tag=='div' and cls=='poem':
            ls=[cl(re.sub(r'</?(?!i\b)[a-z][^>]*>','',x)) for x in re.split(r'<br\s*/?>',LH.tostring(e,encoding='unicode')) ]
            ls=[x for x in ls if x]
            notice.append('<blockquote class="bb-quote"><p class="bb-verse">'+'<br/>'.join(ls)+'</p></blockquote>'); continue
        if e.tag=='p' and t: notice.append('<p>%s</p>'%sc(t).replace('\x01','').replace('\x02',''))
        continue
    if mode=='epitre':
        if e.tag!='p' or not t: continue
        t=sc(t)
        if cls=='right3': epitre.append('<p class="bb-sign">%s</p>'%t)
        elif cls=='left3': epitre.append('<p class="bb-noindent">%s</p>'%t)
        else: epitre.append('<p>%s</p>'%t)
        continue
    if mode!='play': continue
    if e.tag=='p' and cls in('pscene','vscene'):
        if t.startswith('FIN'): mode='end'; continue
        m=re.match('\x03SCÈNE ('+ROM+')\\.?\x04((?:@@N\\d+@@)?)\\.?\\s*[—-]*\\s*(.*)$',t)
        assert m,t
        cur.append('<h3 class="bb-scene">Scène %s</h3>'%m.group(1))
        cast=m.group(3).strip()+m.group(2)
        if cast: cur.append('<p class="bb-scene-cast">%s</p>'%didas(caps2name(sc(cast))))
        continue
    if e.tag=='p' and cls in('center','character'):
        m=re.match('\x03(.*?)\x04\\s*,?\\s*(.*)$',t)
        if m:
            nm=caps2name(m.group(1).strip().rstrip('.').strip()); rest=m.group(2).strip()
            if rest:
                rest=sc(rest).replace('\x01','').replace('\x02','').strip()
                cur.append('<p class="bb-speaker">%s, <span class="bb-didas">%s</span></p>'%(nm,rest))
            else: cur.append('<p class="bb-speaker">%s</p>'%nm)
            continue
    if e.tag=='p' and cls in('notecenter','noteright','note'):
        cur.append('<p class="bb-stage"><i>%s</i></p>'%sc(t).replace('\x01','').replace('\x02','')); continue
    if e.tag=='div' and cls=='stanza':
        out=[];pend=''
        for sp in e.xpath('./span'):
            c=sp.get('class') or ''
            x=sc(inner(sp)).replace('\x01','').replace('\x02','')
            if c.startswith('vnote'):
                pend+='<span class="bb-didas">(%s)</span> '%x.strip('() '); continue
            n=int(re.sub(r'\D','',c) or 0)
            out.append(' '*(n//4)+pend+x); pend=''
        if pend: out.append(pend.strip())
        cur.append('<p class="bb-verse">'+'<br/>'.join(out)+'</p>'); continue
    if e.tag=='p' and t:
        if cls: print('CLS',cls,t[:50])
        cur.append('<p>%s</p>'%didas(sc(t))); continue
import os
os.makedirs('src/text',exist_ok=True)
spine=[];toc=[]
if notice:
    W('notice.xhtml','Notice','<h2>Notice</h2>\n<p class="bb-center"><i>%s</i></p>\n'%C['premiere']+'\n'.join(notice),'frontmatter','preface','doc-preface')
    spine.append('notice.xhtml'); toc.append({'t':'Notice','h':'text/notice.xhtml','c':[]})
if epitre:
    et=C.get('epitre_title','Épître')
    eh=('<hgroup>\n<h2>%s</h2>\n<p epub:type="title">%s</p>\n</hgroup>\n'%(et,C['epitre_sub'])) if C.get('epitre_sub') else '<h2>%s</h2>\n'%et
    W('epitre.xhtml',et,eh+'\n'.join(epitre),'frontmatter','dedication','doc-dedication')
    spine.append('epitre.xhtml'); toc.append({'t':et,'h':'text/epitre.xhtml','c':[]})
P=['<h2>Personnages</h2>','<div class="bb-cast">']
for r,a in C['cast']:
    P.append('<p>%s%s</p>'%(r,(' <span class="bb-actor">%s</span>'%a) if a else ''))
P+=['</div>','<p class="bb-center"><i>%s</i></p>'%C['setting']]
W('personnages.xhtml','Personnages','\n'.join(P),'frontmatter','chapter','doc-chapter')
spine.append('personnages.xhtml'); toc.append({'t':'Personnages','h':'text/personnages.xhtml','c':[]})
for i,a in enumerate(acts):
    fn='acte-%d.xhtml'%(i+1)
    W(fn,C['acts'][i],'<h2>%s</h2>\n'%C['acts'][i]+'\n'.join(a))
    spine.append(fn); toc.append({'t':C['acts'][i],'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1)
json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
print(len(acts),[len(a) for a in acts],len(NOTES),'notes',len(notice),'notice',len(epitre),'epitre')
