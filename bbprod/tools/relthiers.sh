# relthiers.sh N  (run from anywhere)
n=$1; cd /home/user/W/b/fr132-$n || exit 1
R=(x I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX)
grep -q '^ok' cover/gen.log 2>/dev/null || [ $n = 1 ] || { echo "$n no art"; exit 1; }
python3 - <<'PY'
import json
s=json.load(open('../fr132-1/cover/spec.json')); s['subtitle']=open('cover_sub.txt').read().strip()
json.dump(s,open('cover/spec.json','w'),ensure_ascii=False)
PY
python3 ../../tools/cover_en.py cover/spec.json cover/cover.jpg >/dev/null 2>&1
[ -f kk.tsv ] || echo '[]' > kk.json; touch plates_exception
python3 ../../tools/mkgen_fr.py >/dev/null 2>&1
F=132-${n}_Thiers_Consulat-Empire-T${n}_FR.epub
bash ../../tools/finish_fr.sh 132-$n $F > /tmp/f132-$n.txt 2>&1
if grep -q "BBQA PASS" /tmp/f132-$n.txt && grep -q "0 fatals / 0 errors" /tmp/f132-$n.txt; then
 bash ../../tools/rel1.sh 132-$n $F "132 Histoire du Consulat et de l’Empire, tome ${R[$n]} — Adolphe Thiers" "GFS Didot / Bodoni Moda SC 500 (series)" > /tmp/r132-$n.txt 2>&1
 echo "$n REL $(tail -3 /tmp/r132-$n.txt | head -1)"
else echo "$n FAIL"; grep -i "fail\|ERROR" /tmp/f132-$n.txt | head -3; fi
