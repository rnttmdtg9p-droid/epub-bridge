# conv_tl.py (2027-01-02): assemble visprose_tl pages (vis/N.json) into src/ like gwrite_tl.
# usage (inside b/tlNNN): python3 ../../tools/conv_tl.py cfg.json
# cfg: leaves [A,B]; skip [leaf,...]; ng "tilde" (default: restore g̃ by rule: ng+vowel, particles ng/mga) | "enye" (ñg+vowel) | "none";
#      ng_except [words kept as printed]; front {heading: toc title}; omit_titles [..]; drop_lines [regex..];
#      title_join " " (how consecutive #C lines join); fix {"wrong":"right"} exact word fixes after proofreading;
#      hy_keep / hy_drop [joined words] to force the line-end hyphen decision.
import json,re,sys,os,shutil,unicodedata
from lxml import etree
exec(open('../../tools/hdr.py').read().split('shutil.rmtree')[0]); HDR=HDR.replace('en-GB','tl')
cfg=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'cfg.json'))
VDIR=cfg.get('visdir','visf' if os.path.isdir('visf') else 'vis')
A,B=cfg['leaves']; SK=set(cfg.get('skip',[]))
V='aeiouáéíóúàèìòùâêîôûAEIOUÁÉÍÓÚÀÈÌÒÙÂÊÎÔÛ'
DJ=json.load(open('ia/pages.json')) if os.path.exists('ia/pages.json') else None
ROMP=re.compile(r'^[\s—–\-.]*[IVXLCDM0-9]+[\s—–\-.]*$')
def pagetext(n):
    t=json.load(open(f'{VDIR}/{n}.json'))['text']; t=unicodedata.normalize('NFC',t)
    if t.lstrip().startswith('#AD'): return []
    L=[l.rstrip() for l in t.split('\n')]
    while L and not L[0].strip(): L.pop(0)
    # running page numbers the model kept: '#T — X —' or bare numeral heading followed by a continued paragraph
    if L and re.match(r'#[CT] ',L[0]) and ROMP.match(L[0][3:]):
        if re.search(r'[—–-]',L[0][3:]) or (len(L)>1 and L[1].startswith('+ ')): L.pop(0)
    # false page-end hyphen: djvu's last text line has none -> drop the hyphen, and the dangling fragment if djvu lacks it
    if L and L[-1].endswith('-') and DJ:
        dl=[x for x in DJ[n].split('\n') if re.search(r'[a-zA-Z]{2}',x)]
        last=dl[-1].rstrip() if dl else ''
        if not re.search(r'[-–—¬]$',last):
            frag=re.search(r'(\S+)-$',L[-1]).group(1)
            if frag.lower() not in re.findall(r'[\w\u0303]+',last.lower()): L[-1]=L[-1][:-len(frag)-1].rstrip(); print('page',n,'dropped hallucinated fragment',frag)
            else: L[-1]=L[-1][:-1]; print('page',n,'dropped false hyphen')
    return [l for l in L if not l.startswith('#PIC') and not any(re.search(r,l) for r in cfg.get('drop_lines',[]))]
# ---- chapter numerals must run in sequence (I, II, ...); any other bare numeral heading is a page number the model kept
def rom(x):
    x=x.strip(' .—–-'); v={'I':1,'V':5,'X':10,'L':50,'C':100}
    if x.isdigit(): return int(x)
    if not re.fullmatch(r'[IVXLC]+',x): return None
    t=0
    for i,c in enumerate(x): t+=-v[c] if i+1<len(x) and v[c]<v[x[i+1]] else v[c]
    return t
last=[0]
def numeral_ok(l):
    r=rom(l[3:])
    if r==last[0]+1 or (l.startswith('#C') and r==1): last[0]=r; return True
    print('drop numeral heading',l[3:]); return False
# ---- stream of blocks
blocks=[]; notes={}; fnk=0
for n in range(A,B+1):
    if n in SK or not os.path.exists(f'{VDIR}/{n}.json'): 
        if n not in SK: print('MISSING vis',n)
        continue
    pfn={}
    L=pagetext(n)
    for l in L:
        if l.startswith('#FN '):
            m=re.match(r'#FN\s*(\(\d+\)|\*+|\d+\)?|[†‡])\s*(.*)',l)
            if m: fnk+=1; pfn[m.group(1)]=f'n{fnk}'; notes[f'n{fnk}']='<p>'+m.group(2)+'</p>'
            elif notes: notes[f'n{fnk}']+='<p>'+l[4:]+'</p>'
    first=True
    for l in L:
        if l.startswith('#FN '): continue
        if re.match(r'#[CT] ',l) and ROMP.match(l[3:]):
            if not numeral_ok(l): continue
            l='#C '+l[3:]
        for mk,i in pfn.items():
            if mk in l: l=l.replace(mk,f'@@N{i}@@',1)
        if first and blocks and blocks[-1][0] in('p','v') and (l.startswith('+ ') or (blocks[-1][1].endswith('-') and not l.startswith('#'))):
            if not l.startswith('+ '): l='+ '+l
            blocks[-1][1]+='\x00'+l[2:]; first=False; continue
        first=False
        if l.startswith('+ '): l=l[2:]
        if l.startswith('#C '): blocks.append(['c',l[3:].strip()])
        elif l.startswith('#T '): blocks.append(['t',l[3:].strip()])
        elif l.startswith('#V'): blocks.append(['v',re.sub(r'^\+\s+','',l[2:].strip())])
        elif l.strip(): blocks.append(['p',l.strip()])
    unused=[k for k,i in pfn.items() if not any('@@N'+i+'@@' in b[1] for b in blocks[-40:])]
    if unused: print('WARN page',n,'footnote marker not found in text',unused)
# ---- line/page-end hyphen joins (\x00 joins); decide keep/drop by book vocabulary
plain=' '.join(b[1] for b in blocks)
voc={}
for w in re.findall(r"[\w\u0303’'-]+",plain.replace('\x00',' ')): voc[w.lower()]=voc.get(w.lower(),0)+1
HK=set(cfg.get('hy_keep',[])); HD=set(cfg.get('hy_drop',[]))
def joinp(t):
    def j(m):
        a,b=m.group(1),m.group(2); w1=(a+b).lower(); w2=(a+'-'+b).lower()
        if w1 in HD: return a+b
        if w2 in HK or a+'-'+b in HK: return a+'-'+b
        if voc.get(w2,0)>voc.get(w1,0): return a+'-'+b
        if voc.get(w1,0)>voc.get(w2,0): return a+b
        if re.search(r'(pag|mag|nag|pang|mang|nang|ipag|ipang|tag|pinag|makipag|nakipag|ika)$',a.lower()) and b[:1] in V: return a+'-'+b
        return a+b
    t=re.sub(r"([\w\u0303]+)-\x00([\w\u0303]+)",j,t)
    return t.replace('-\x00','-').replace('\x00',' ')
for b in blocks: b[1]=joinp(b[1])
# a printed hyphen closing a paragraph before a new speech (printer's slip for the full stop) -> '.'
for i,b in enumerate(blocks[:-1]):
    if b[0]=='p' and re.search(r'[\w\u0303]-$',b[1]) and blocks[i+1][1].startswith('—'): print('para-end hyphen -> .',b[1][-30:]); b[1]=b[1][:-1]+'.'
# ---- tilde over g by rule
EXC=set(w.lower() for w in cfg.get('ng_except',[]))
chg={}
def ngw(w):
    if w.lower() in EXC: return w
    o=w
    if cfg.get('ng','tilde')=='tilde':
        if w.lower()=='ng': w=w[0]+w[1]+'\u0303'
        elif w.lower()=='mga': w=w[0]+w[1]+'\u0303'+w[2]
        else: w=re.sub(r'(?<=[nN])([gG])(?![\u0303])(?=['+V+'])',lambda m:m.group(1)+'\u0303',w)
    elif cfg.get('ng')=='enye':
        w=re.sub(r'n(?=g['+V+'])','ñ',w); w=re.sub(r'N(?=[gG]['+V+'])','Ñ',w)
        if w.lower()=='ng': w=('ñ' if w[0]=='n' else 'Ñ')+w[1]
    if w!=o: chg[o]=chg.get(o,0)+1
    return unicodedata.normalize('NFC',w)
def ngt(t):
    parts=re.split(r'(<[^>]+>|@@N\w+@@)',t)
    return ''.join(p if p.startswith('<') or p.startswith('@@') else re.sub(r"[^\W\d_]+",lambda m:ngw(m.group(0)),p) for p in parts)
FIX=cfg.get('fix',{})
def fixt(t):
    for a,b in FIX.items(): t=re.sub(r'(?<![\w\u0303])'+re.escape(a)+r'(?![\w\u0303])',b,t)
    return t
def esc(t): return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def ital(t): return re.sub(r'\*([^*\n]+)\*',r'<i>\1</i>',t)
def tx(t):
    t=re.sub(r"(?<=\w)'(?=\w)",'’',t)
    return ital(esc(fixt(ngt(t)))).replace(' ,',',').replace('  ',' ')
for k in notes: notes[k]=re.sub(r'<p>(.*?)</p>',lambda m:'<p>'+tx(m.group(1))+'</p>',notes[k])
# ---- sections
secs=[];cur=None;FR=cfg.get('front',{})
i=0
while i<len(blocks):
    k,t=blocks[i]
    if k=='c':
        tl=[t]
        while i+1<len(blocks) and blocks[i+1][0]=='c': i+=1; tl.append(blocks[i][1])
        head=tl[0]
        if len(tl)>1: head=(head.rstrip('.')+'.' if ROMP.match(head) else head)+cfg.get('title_join',' ')+' '.join(tl[1:])
        head=tx(head)
        if head in cfg.get('omit_titles',[]): cur=None
        else: cur={'t':FR.get(head,head),'b':[],'front':head in FR}; secs.append(cur)
        i+=1; continue
    if cur is None:
        if k=='t' and t in FR: cur={'t':FR[t],'b':[],'front':True}; secs.append(cur)
        i+=1; continue
    if k=='t':
        s=t.strip()
        if re.fullmatch(r'[*·.\s✱⁂~oO°]+',s) or re.fullmatch(r'\[?ornament[oe]?\]?',s,re.I): cur['b'].append('<hr class="bb-break"/>')
        elif s.strip('.').upper() in('WAKAS','KATAPUSAN','FIN','WAKAS NG AKLAT','WAKAS NG UNANG BAHAGI'): cur['b'].append(f'<p class="bb-end">{tx(s)}</p>')
        else: cur['b'].append(f'<p class="bb-center">{tx(s)}</p>')
    elif k=='v':
        if not t: 
            if cur['b'] and cur['b'][-1].startswith('<p class="bb-verse'): cur['b'].append('<p class="bb-stanza"/>')
        else: cur['b'].append(f'<p class="bb-verse">{tx(t)}</p>')
    else: cur['b'].append(f'<p>{tx(t)}</p>')
    i+=1
for s in secs:
    s['b']=[b for j,b in enumerate(s['b']) if not (b=='<p class="bb-stanza"/>' and (j+1>=len(s['b']) or not s['b'][j+1].startswith('<p class="bb-verse')))]
# stanza marker -> class on the next verse line
for s in secs:
    out=[];mark=False
    for b in s['b']:
        if b=='<p class="bb-stanza"/>': mark=True; continue
        if mark and b.startswith('<p class="bb-verse">'): b='<p class="bb-verse bb-stanza">'+b[len('<p class="bb-verse">'):]
        mark=False; out.append(b)
    s['b']=out
for s_ in secs:
    while s_['b'] and s_['b'][-1]=='<hr class="bb-break"/>': s_['b'].pop()
    while s_['b'] and s_['b'][0]=='<hr class="bb-break"/>': s_['b'].pop(0)
if cfg.get('open_caps',True):
    for s_ in secs:
        for i,b in enumerate(s_['b']):
            if b.startswith('<p>'):
                m=re.match(r'<p>([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ\u0303]+)(?=[\s,.;:!?’]|$)',b)
                if m: s_['b'][i]='<p>'+m.group(1)[0]+m.group(1)[1:].lower()+b[m.end():]
                break
secs=[s for s in secs if s['b']]
shutil.rmtree('src',ignore_errors=True); os.makedirs('src/text'); os.makedirs('src/css')
spine=[];toc=[]
def W(fn,t,b):
    x=HDR.format(t=re.sub('<[^>]+>','',t),b=b); etree.fromstring(x.encode()); open('src/text/'+fn,'w').write(x); spine.append(fn)
for n,s in enumerate(secs,1):
    fn=f'kab-{n:02d}.xhtml'; sid=(f'front-{n:02d}' if s.get('front') else f'kab-{n:02d}')
    W(fn,s['t'],f'<section id="{sid}" epub:type="chapter" role="doc-chapter">\n<h2>{s["t"]}</h2>\n'+'\n'.join(s['b'])+'\n</section>')
    toc.append({'t':re.sub('<[^>]+>','',s['t']),'h':'text/'+fn,'c':[]})
json.dump(spine,open('src/spine.json','w'),indent=1); json.dump(toc,open('src/toc.json','w'),indent=1,ensure_ascii=False)
open('src/lang','w').write('tl'); shutil.copy('../../tools/core.css','src/css/core.css')
open('src/css/local.css','w').write('p.bb-verse{text-indent:0;margin:0 0 0 1.5em}\np.bb-verse.bb-stanza{margin-top:.9em}\np.bb-end{text-align:center;text-indent:0;margin-top:2em;font-variant:small-caps;letter-spacing:.1em}\n'
 'hr.bb-break{border:0;text-align:center;margin:1em 0}\nhr.bb-break:after{content:"* * *"}\n.bb-center{text-align:center;text-indent:0}\nh3.bb-sub{font-size:1em;text-align:center;font-weight:400;font-style:italic}\n')
json.dump(notes,open('notes.json','w'),ensure_ascii=False,indent=1)
if notes: os.system('python3 ../../tools/pgfn_tl.py post src notes.json')
json.dump(dict(sorted(chg.items(),key=lambda x:-x[1])),open('ngchanges.json','w'),ensure_ascii=False,indent=0)
# words that may be Spanish/foreign and wrongly tilded: capitalised or containing nge/ngi
sus=[w for w in chg if w[:1].isupper() or re.search(r'ng[eiéí]',w,re.I)]
print(len(secs),'sections; words',len(plain.split()),'; ng changes',len(chg),'distinct; review:',sus[:80])
print([(s['t'],len(s['b'])) for s in secs][:60])
