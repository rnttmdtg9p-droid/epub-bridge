# Restore the tilded ng per page zone (2027-01-02), for prints whose typesetting changes between pages.
# usage: ngzones_tl.py DIR zones.json   zones.json: {"src":"visf","out":"visn","zones":[[A,B,"enye"|"tilde"|"none"],...],"mga":{"enye":"mga","tilde":"mg̃a"},"except":[words]}
# heading lines (#C/#T) use heading_mode (default enye: caps type had no g̃). enye: ñg before a vowel, particle ñg (Ñg/ÑG); tilde: g̃ before a vowel, particle ng̃, mga -> mg̃a. Then run conv_tl with cfg "visdir":"visn","ng":"none".
import json,os,re,sys,unicodedata
D=sys.argv[1]; Z=json.load(open(sys.argv[2])); os.chdir(D)
SRC,OUT=Z.get('src','visf'),Z.get('out','visn'); os.makedirs(OUT,exist_ok=True)
EXC=set(w.lower() for w in Z.get('except',[])); MGA=Z.get('mga',{'enye':'mga','tilde':'mg\u0303a'})
V='aeiouáéíóúàèìòùâêîôûAEIOUÁÉÍÓÚÀÈÌÒÙÂÊÎÔÛ'; T='\u0303'; chg={}
def mode(n):
    for a,b,m in Z['zones']:
        if a<=n<=b: return m
    return 'none'
def word(w,m):
    if w.lower() in EXC or m=='none': return w
    o=w; base=re.sub('([gG])'+T,r'\1',unicodedata.normalize('NFD',w)); base=unicodedata.normalize('NFC',base)
    if m=='tilde':
        if base.lower()=='ng': w=base+T
        elif base.lower()=='mga': w=base[0]+base[1]+T+base[2] if MGA['tilde']!='mga' else base
        else: w=re.sub(r'(?<=[nN])([gG])(?=['+V+'])',lambda x:x.group(1)+T,base)
    elif m=='enye':
        if base.lower()=='ng': w=('ñ' if base[0]=='n' else 'Ñ')+base[1]
        elif base.lower()=='mga' and MGA['enye']=='mñga': w=base[0]+('ñ' if base[1]=='g' else 'Ñ')+'g'+base[2]
        else: w=re.sub(r'n(?=g['+V+'])','ñ',base); w=re.sub(r'N(?=[gG]['+V+'])','Ñ',w)
    w=unicodedata.normalize('NFC',w)
    if w!=o: chg[o]=chg.get(o,0)+1
    return w
for f in os.listdir(SRC):
    n=int(f.split('.')[0]); d=json.load(open(f'{SRC}/{f}')); m=mode(n)
    parts=re.split(r'(\*)',d['text'])
    d['text']='\n'.join(('#'+l.split(' ',1)[0][1:]+' ' if l.startswith('#') and ' ' in l else '')+re.sub(r"[^\W\d_]+[\u0303\w]*",lambda x:word(x.group(0),Z.get('heading_mode','enye') if l.startswith('#C') or l.startswith('#T') else m),l.split(' ',1)[1] if l.startswith('#') and ' ' in l else l) for l in d['text'].split('\n'))
    s=json.dumps(d,ensure_ascii=False); open(f'{OUT}/{f}','w').write(s)
s=json.dumps(chg,ensure_ascii=False,indent=0); open('ngzones_changes.json','w').write(s)
print(len(chg),'distinct words changed; capitalised:',sorted(w for w in chg if w[:1].isupper())[:80])
