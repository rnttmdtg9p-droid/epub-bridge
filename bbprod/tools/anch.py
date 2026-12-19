import re,sys,glob
fs=sorted(glob.glob('src/text/cap-*.xhtml'))
want=[int(x) for x in sys.argv[1:]]
for n in want:
    t=open(fs[n-1]).read()
    ps=[re.sub('<[^>]+>','',p) for p in re.findall(r'<p[ >].*?</p>',t,re.S)]
    ps=[p for p in ps if len(p)>120 and not p.startswith('—') and not p.startswith('«')]
    print(n,'|',ps[0][:260] if ps else '')
