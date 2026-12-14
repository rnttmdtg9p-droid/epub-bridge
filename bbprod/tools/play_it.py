# play_it.py [minocc] [noact]: transform dl/pg.html of an Italian Wikisource play to marker paragraphs
# inline "Speaker (stage). text"  or  "§C§Speaker (stage)." + next paragraph  ;  markers: §P§ speaker, §H§ scene (h3.bb-scene), §K§ scene cast, §G§ setting, §T§ stage
import re,sys,collections
minocc=int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1].isdigit() else 5
noact='noact' in sys.argv
t=open('dl/pg.html',encoding='utf-8').read()
NAME=r'[A-ZÀ-Ý][^.<(§]{0,30}?'
A=re.compile(r'^<p>('+NAME+r')(?: \((.*?)\))?\. (.*)</p>$')
B=re.compile(r'^<p>§C§('+NAME+r')(?: ?(?:\(|<i>\()(.*?)(?:\)|\)</i>))?\.</p>$')
cnt=collections.Counter()
for l in t.split('\n'):
    m=A.match(l) or B.match(l)
    if m: cnt[m.group(1).strip()]+=1
SP={n for n,c in cnt.items() if c>=minocc and n not in ('Pausa','Silenzio','Pausa breve','Pausa lunga','Scena')}
print('speakers',sorted(SP))
def scene_title(s):
    s=re.sub(r'<[^>]+>','',s).strip().rstrip('.')
    x=re.match(r'SCENA\s+(.*)$',s,re.I).group(1).strip()
    if re.fullmatch(r'[IVXL]+',x.upper()) and len(x)>1 or x.upper() in('I','V','X'): return 'Scena '+x.upper()
    return 'Scena '+x.lower()
def it(b): return re.sub(r'\(([^()]*)\)',lambda m:'<i>(%s)</i>'%re.sub(r'</?i>','',m.group(1)),b)
def stagefmt(st): return '<i>(%s)</i> '%re.sub(r'</?i>','',st) if st else ''
secs=re.split(r'(?=<h3>)',t); out=[secs[0]]
for s in secs[1:]:
    h=re.match(r'<h3>(.*?)</h3>',s).group(1)
    if not (re.match(r'Atto',h,re.I) or (noact and not re.match(r'Personaggi|I personaggi|Gli attori|Nota',h))): out.append(s); continue
    lines=s.split('\n'); res=[]; pre=False; mono=None; pending=None
    for l in lines:
        m=re.match(r'<p>(.*)</p>$',l)
        if not m: res.append(l); continue
        x=m.group(1); plain=re.sub(r'<[^>]+>','',x).strip()
        if pending is not None:
            sp,st=pending; pending=None
            res.append('<p>§P§%s</p>'%sp); res.append('<p>%s%s</p>'%(stagefmt(st),it(x))); continue
        if x.startswith('§Q§'): res.append('<p>%s</p>'%it(x[3:])); continue
        if re.match(r'ATTO\b',plain): continue
        if re.match(r'SCENA\b',plain):
            res.append('<p>§H§%s</p>'%scene_title(x)); pre=True; mono=None; continue
        bm=B.match(l)
        if bm and bm.group(1).strip() in SP:
            pending=(bm.group(1).strip(),bm.group(2)); pre=False; continue
        am=A.match(l)
        if am and am.group(1).strip() in SP:
            pre=False; sp,st,body=am.groups()
            res.append('<p>§P§%s</p>'%sp.strip()); res.append('<p>%s%s</p>'%(stagefmt(st),it(body))); continue
        if mono:
            res.append('<p>§P§%s</p>'%mono); res.append('<p>%s</p>'%it(x)); mono=None; pre=False; continue
        if pre:
            mm=re.match(r'([A-ZÀ-Ý][a-zà-ù]+) sol[ao]\.?$',plain)
            if mm: mono=mm.group(1)
            if len(plain)>=100: res.append('<p>§T§%s</p>'%it(x))
            elif re.search(r'<i>',x) or re.search(r'\bsol[aoei]\.?$',plain) or re.search(r' - |, [A-Z]',plain): res.append('<p>§K§%s</p>'%x)
            else: res.append('<p>§G§%s</p>'%x)
            continue
        res.append('<p>§T§%s</p>'%it(x))
    out.append('\n'.join(res))
t=''.join(out)
t=re.sub(r'<h3>Atto ([IVXivx]+|[A-Za-z]+)</h3>',lambda m:'<h3>Atto %s</h3>'%{'i':'primo','ii':'secondo','iii':'terzo','iv':'quarto','v':'quinto','primo':'primo','secondo':'secondo','terzo':'terzo'}.get(m.group(1).lower(),m.group(1)),t)
open('dl/pg.html','w',encoding='utf-8').write(t)
