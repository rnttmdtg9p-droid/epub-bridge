# itanc.py N... : for each cap-N print a mid long paragraph start (180 chars)
import re,sys
for n in sys.argv[1:]:
    t=open(f'src/text/cap-{int(n):02d}.xhtml').read()
    ps=[re.sub('<[^>]+>','',p) for p in re.findall(r'<p[^>]*>(.*?)</p>',t,re.S)]
    ps=[p for p in ps if len(p)>200 and p[0].isupper() and not p.startswith('—')]
    print(n,'|',ps[len(ps)//2][:200] if ps else None)
