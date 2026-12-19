import re,sys,glob
# pickm.py FILE [start] : print a unique 6-7 word match from paragraphs
f=sys.argv[1]; st=int(sys.argv[2]) if len(sys.argv)>2 else 2
s=open(f).read(); allt=''.join(open(x).read() for x in glob.glob('src/text/*.xhtml'))
for p in re.findall(r'<p>([^<]{80,})</p>',s)[st:]:
    m=' '.join(re.split(r'[,;:!?«»()  ]',p)[0].split()[:7])
    if len(m.split())>=5 and allt.count(m)==1: print(m); break
