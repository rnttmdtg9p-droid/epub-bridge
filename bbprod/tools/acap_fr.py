import glob,re,sys
for f in glob.glob(sys.argv[1]+'/text/*.xhtml'):
    s=open(f).read()
    s2=re.sub(r'(<p>|<p class="[^"]*">|[.!?:»][\s  ]+|«[\s  ]*|—[\s ]+)A (?=[a-zéèêàâ])',r'\1À ',s)
    if s2!=s: open(f,'w').write(s2)
