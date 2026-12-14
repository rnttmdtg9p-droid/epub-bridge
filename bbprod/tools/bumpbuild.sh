#!/bin/bash
# bumpbuild.sh NNN [textdir] : build+QA; on SCENE-02 failures move plate match 2 paragraphs later; repeat up to 6x
cd /tmp/claude-0/W
N=$1; TD=${2:-b/$N/_src/epub/text}
for k in $(seq 1 20); do
  python3 tools/bbbuild_en.py b/$N b/$N/OUT.epub > b/$N/qa.log 2>&1; tail -1 b/$N/qa.log
  [ -s b/$N/OUT.epub ] && grep -q '^built' b/$N/qa.log && { timeout 900 python3 tools/bbqa.py b/$N/OUT.epub b/$N/book.json >> b/$N/qa.log 2>&1; tail -1 b/$N/qa.log; }
  grep -q "BBQA PASS" b/$N/qa.log && exit 0
  python3 - "$N" "$TD" <<'P' || exit 1
import json,re,sys
sys.path.insert(0,'/tmp/claude-0/W/tools'); from rawmatch import rawmatch
from lxml import etree
N,TD=sys.argv[1],sys.argv[2]
log=open(f'b/{N}/qa.log').read()
bad=re.findall(r'SCENE-02[^\n]*',log)
if not bad or len(re.findall(r'^\s*FAIL|\bF[A-Z]+-\d+',log))==0: pass
d=json.load(open(f'b/{N}/book.json')); ch=0
for line in bad:
    m=re.search(r'fig-plate-(\d+)',line)
    if not m: continue
    for p in [d['plates'][int(m.group(1))-1]]:
        if True:
            ps=list(etree.parse(f"{TD}/{p['doc']}").iter('{http://www.w3.org/1999/xhtml}p'))
            j=[i for i,q in enumerate(ps) if p['match'] in ''.join(q.itertext())][0]
            if j+2<len(ps): p['match']=rawmatch(TD,p['doc'],j+2); ch+=1
print('bumped',ch)
if not ch: print(log[-1500:]); sys.exit(1)
json.dump(d,open(f'b/{N}/book.json','w'),ensure_ascii=False,indent=1)
P
done
