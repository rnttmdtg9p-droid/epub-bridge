import re,sys
f,pat=sys.argv[1],sys.argv[2]
t=re.sub(r'<[^>]+>','',open(f).read())
for m in list(re.finditer(pat,t))[:int(sys.argv[3]) if len(sys.argv)>3 else 4]:
    print('  >',t[max(0,m.start()-80):m.end()+60].replace('\n',' '))
