#!/bin/bash
# itsal.sh NNN : for ws-export books with "R|Title" h3 headings: fix title quotes/apostrophes, gwrite, romtitle, itfix, dashes
cd /home/user/W/b/it$1
python3 - <<'E'
import re
t=open('dl/pg.html').read()
def f(m):
    s=m.group(0).replace("'",'’'); s=re.sub(r'"([^"]*)"',r'«\1»',s); return s
t=re.sub(r'<h3>[^<]*</h3>',f,t)
open('dl/pg.html','w').write(t)
E
python3 ../../tools/gwrite_it.py cfg.json | tail -1 | cut -c1-40
python3 ../../tools/romtitle.py 2>&1 | grep -v -i -E "deprec|re.sub"
../../tools/itfix.sh
sed -i 's/<p>- /<p>— /g;s/ - / — /g' src/text/*.xhtml
