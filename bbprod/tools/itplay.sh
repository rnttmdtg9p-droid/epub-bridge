#!/bin/bash
# itplay.sh NNN MINOCC [noact] : in b/itNNN with fresh dl/pg.html: play_it, personaggi centered, gwrite, itfix
cd /home/user/W/b/it$1
cp dl/pg.html dl/pg0.html
python3 ../../tools/play_it.py $2 $3 | tail -1 | cut -c1-400
python3 - <<'P'
import re
t=open('dl/pg.html').read()
def cast(m):
    b=m.group(2); b=re.sub(r'<p>\*</p>\n','',b); b=re.sub(r'<p>PERSONAGGI\.?</p>\n','',b); b=re.sub(r'<p>§C§PERSONAGGI\.?</p>\n','',b)
    b=re.sub(r'<p>(?!§)',r'<p>§C§',b); b=b.replace('<br/>',' — ')
    return m.group(1)+b
t=re.sub(r'(<h3>Personaggi</h3>\n)(.*?)(?=<h3>)',cast,t,flags=re.S)
open('dl/pg.html','w').write(t)
P
python3 ../../tools/gwrite_it.py cfg.json | tail -1 | cut -c1-160
bash ../../tools/itfix.sh
sed -i 's/ - / — /g' src/text/*.xhtml
sed -i 's|<p class="bb-stage">§C§TELA</p>|<p class="bb-center">TELA</p>|;s|<p class="bb-stage">§C§|<p class="bb-stage">|' src/text/*.xhtml
