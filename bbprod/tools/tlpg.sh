#!/bin/bash
# tlpg.sh NNN PGID : fetch PG html -> /home/user/W/b/tlNNN/dl/pg.html (+ images zip), show headings + word count
N=$1; P=$2
mkdir -p /home/user/W/b/tl$N/dl && cd /home/user/W/b/tl$N
for t in 1 2 3; do curl -sfL -A "Mozilla/5.0 (compatible; BBBot/1.0)" -o dl/pg-h.zip https://www.gutenberg.org/cache/epub/$P/pg$P-h.zip && break; sleep 20; done
rm -rf dl/h && mkdir -p dl/h && unzip -qo dl/pg-h.zip -d dl/h && cp "$(ls dl/h/*/*.htm* dl/h/*.htm* 2>/dev/null | head -1)" dl/pg.html
python3 - <<'P'
import re
h=open('dl/pg.html',encoding='utf-8',errors='replace').read()
print(len(h), len(re.sub(r'<[^>]+>',' ',h).split()),'words', h.count('~g')+h.count('~G'),'~g markers', h.count('\u0360'),'U+0360')
for m in re.finditer(r'<h([1-4])[^>]*>(.*?)</h\1>',h,re.S):
    print('h'+m.group(1),re.sub(r'\s+',' ',re.sub('<[^>]+>','',m.group(2)))[:70])
P
ls dl/h/*/images 2>/dev/null | head -30
