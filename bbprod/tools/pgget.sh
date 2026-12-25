#!/bin/bash
# pgget.sh NNN PGID -> b/esNNN/dl/pg.html + /tmp/esNNN.txt (plain)
N=$1; P=$2; mkdir -p /home/user/W/b/es$N/dl; cd /home/user/W/b/es$N
curl -sL -A "Mozilla/5.0 (compatible; BBBot/1.0)" -o dl/pg.html https://www.gutenberg.org/cache/epub/$P/pg$P-images.html
python3 -I - <<PY
import re
from lxml import html as LH
d=LH.fromstring(open('dl/pg.html',encoding='utf8').read())
from collections import Counter
b=d.xpath('//body')[0]
print(Counter((e.tag,e.get('class')) for e in b.iter() if isinstance(e.tag,str)).most_common(18))
for e in b.xpath('//h1|//h2|//h3|//h4')[:40]: print(e.tag,e.get('class'),re.sub(r'\s+',' ',e.text_content())[:70])
t='\n'.join(re.sub(r'\s+',' ',e.text_content()) for e in b.iter('p'))
open('/tmp/es$N.txt','w').write(t); print(len(t.split()),'words')
PY
