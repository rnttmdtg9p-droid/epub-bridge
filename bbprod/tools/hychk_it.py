# hychk_it.py DIR A B : vis page ends with '-' but djvu last text line does not end with a hyphen -> print (likely false hyphen)
import json,sys,re
D,A,B=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); P=json.load(open(D+'/ia/pages.json'))
for n in range(A,B+1):
    try: v=json.load(open(f'{D}/vis/{n}.json'))['text'].rstrip()
    except FileNotFoundError: continue
    if not v.endswith('-'): continue
    L=[l for l in P[n].split('\n') if re.search(r'[a-zà-ù]{2}',l) and not re.search(r'Serie|Vol\.|Voi\.|Yol\.',l)]
    last=L[-1].rstrip() if L else ''
    if not re.search(r'[-–—¬]$',last): print(n,repr(v[-40:]),'| djvu:',repr(last[-40:]))
