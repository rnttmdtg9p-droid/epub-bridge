# oiai_fr.py SRC : modernise old imperfect/conditional spellings (avoit->avait, connoître->connaître) in text nodes
import sys,re,glob,collections
STOP=re.compile(r"^((re|pré|entre|pour)?voi[st]|(re|pré|entre)?voient|croi[st]|croient|accroît|croît|croître|emplois|doi[st]|soi[st]|soient|trois|lois|rois|mois|pois|bois|boit|toit|exploits?|endroits?|droits?|.*fois|françois|bourgeois|courtois|minois|chamois|narquois|sournois|villageois|chinois|.*ç.*|(r?env|r?empl|dépl|pl|n|ab|côt|nett|tut|rud|foudr|br|octr|guerr|chat|tournoy|apit|charr|corr|dét|fl|gramm|merc|ond)oient)$",re.I)
rx=re.compile(r"\b(\w+?)o(i(?:t|s|ent)|î(?:tre|t))\b")
src=sys.argv[1]; C=collections.Counter()
def f(m):
    w=m.group(0)
    if STOP.match(w) or len(w)<4: return w
    if m.group(2) in ('itre',): return w
    r=re.sub(r'^((?:re)?conn|(?:ap|dis|com)?par)oiss',r'\1aiss',m.group(1),flags=re.I)+'a'+m.group(2); C[w+'>'+r]+=1; return r
for fn in glob.glob(src+'/text/*.xhtml'):
    t=open(fn).read(); p=re.split(r'(<[^>]+>)',t)
    for i in range(0,len(p),2):
        p[i]=rx.sub(f,p[i]); p[i]=re.sub(r'\b([Dd])esir',r'\1ésir',p[i]); p[i]=re.sub(r'\b([Ff])oibl',r'\1aibl',p[i]); p[i]=re.sub(r'\b([Aa])me(s?)\b',lambda m:('Â' if m.group(1)=='A' else 'â')+'me'+m.group(2),p[i]); p[i]=re.sub(r'\b((?:re|mé)?[Cc]onn|(?:[Aa]p|[Dd]is|[Cc]om)?[Pp]ar)oi(ss|t)',r'\1ai\2',p[i])
    open(fn,'w').write(''.join(p))
print(sum(C.values()),' '.join(sorted(C)))
