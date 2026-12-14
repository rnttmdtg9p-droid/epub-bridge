# modern_fr.py SRC WSDIR : apply wikisource #modernisations word lists (from all ws/*.html) to text in SRC/text/*.xhtml
import sys,re,glob,html
src,ws=sys.argv[1:3]; D={}
for f in glob.glob(ws+'/*.html'):
    t=open(f).read()
    for blk in re.findall(r'<div id="modernisations"[^>]*>(.*?)</div>',t,re.S):
        for a,b in re.findall(r'<li>([^:<]+?)\s*:\s*([^<]+?)</li>',blk):
            a=html.unescape(a).strip(); b=html.unescape(b).strip()
            if a and b and a!=b and ' ' not in a: D[a]=b
for k in list(D):
    D.setdefault(k[0].upper()+k[1:],D[k][0].upper()+D[k][1:])
print(len(D),'entries')
if not D: sys.exit()
rx=re.compile(r"(?<![\w’'])("+'|'.join(sorted(map(re.escape,D),key=len,reverse=True))+r")(?![\w])")
n=0
for f in glob.glob(src+'/text/*.xhtml'):
    t=open(f).read(); parts=re.split(r'(<[^>]+>)',t)
    for i in range(0,len(parts),2):
        parts[i],k=rx.subn(lambda m:D[m.group(1)],parts[i]); n+=k
    open(f,'w').write(''.join(parts))
print(n,'replacements')
