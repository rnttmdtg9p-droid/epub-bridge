#!/bin/bash
# prep_fr.sh NNN PGID : fetch, show headings
N=$1; P=$2
mkdir -p /home/user/W/b/fr$N && cd /home/user/W/b/fr$N
bash ../../tools/pgget_fr.sh $N $P >/dev/null 2>&1
python3 - <<'P'
import re
h=open('dl/pg.html',encoding='utf-8',errors='replace').read()
print(len(h))
for m in re.finditer(r'<h([1-4])[^>]*>(.*?)</h\1>',h,re.S):
    print('h'+m.group(1),re.sub(r'\s+',' ',re.sub('<[^>]+>','',m.group(2)))[:70])
P
