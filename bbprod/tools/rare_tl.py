# rare_tl.py DIR A B [vocab.json]: words in vis pages that are absent from the Tagalog PG corpus and occur once in the book -> leaf list for proofreading
import json,re,sys,unicodedata,collections
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); VOC=json.load(open(sys.argv[4] if len(sys.argv)>4 else '/tmp/tl/corpus/vocab.json'))
def norm(s): s=unicodedata.normalize('NFD',s); return re.sub(r'[\u0300-\u036f]','',s).lower()
pages={}
for n in range(A,B+1):
    try: pages[n]=json.load(open(f'{D}/vis/{n}.json'))['text']
    except FileNotFoundError: pass
bk=collections.Counter(w for t in pages.values() for w in re.findall(r'[a-z]+',norm(t)))
out=collections.defaultdict(list)
for n,t in pages.items():
    for w in re.findall(r"[^\W\d_]+",unicodedata.normalize('NFC',t)):
        k=norm(w)
        if len(k)>=4 and k not in VOC and bk[k]<=1 and not w[0].isupper(): out[n].append(w)
tot=sum(len(v) for v in out.values()); print('rare words',tot,'on',len(out),'pages')
for n in sorted(out): print(n,' '.join(out[n]))
