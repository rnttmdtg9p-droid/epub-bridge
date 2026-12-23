#!/bin/bash
# rupg.sh NNN PGID : fetch PG html -> b/itNNN/dl/pg.html, show headings + word count
N=$1; P=$2
mkdir -p /home/user/W/b/ru$N/dl && cd /home/user/W/b/ru$N
curl -sL -A "Mozilla/5.0 (compatible; BBBot/1.0)" -o dl/pg.html https://www.gutenberg.org/cache/epub/$P/pg$P-images.html
python3 - <<'P'
import re
h=open('dl/pg.html',encoding='utf-8',errors='replace').read()
print(len(h), len(re.sub(r'<[^>]+>',' ',h).split()),'words')
m=re.search(r'<title>(.*?)</title>',h,re.S); print(m.group(1)[:100] if m else '')
for m in re.finditer(r'<h([1-4])[^>]*>(.*?)</h\1>',h,re.S):
    print('h'+m.group(1),re.sub(r'\s+',' ',re.sub('<[^>]+>','',m.group(2)))[:70])
P
