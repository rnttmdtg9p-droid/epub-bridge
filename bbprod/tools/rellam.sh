# rellam.sh N
n=$1; cd /home/user/W/b/fr134-$n || exit 1
R=(x I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI XXII XXIII XXIV XXV XXVI XXVII XXVIII)
grep -q '^ok' cover/gen.log 2>/dev/null || { echo "$n no art"; exit 1; }
[ $(grep -l '^ok' img/p0*.log 2>/dev/null | wc -l) = 8 ] || { echo "$n plates missing"; exit 1; }
python3 - <<'PY'
import json
s=json.load(open('../fr134-1/cover/spec.json')); s['subtitle']=open('cover_sub.txt').read().strip()
json.dump(s,open('cover/spec.json','w'),ensure_ascii=False)
PY
python3 ../../tools/cover_en.py cover/spec.json cover/cover.jpg >/dev/null 2>&1
rm -f plates_exception
python3 ../../tools/mkgen_fr.py > /tmp/mk134-$n.txt 2>&1
F=134-${n}_Lamartine_Cours-familier-T${n}_FR.epub
bash ../../tools/finish_fr.sh 134-$n $F > /tmp/f134-$n.txt 2>&1
if grep -q "BBQA PASS" /tmp/f134-$n.txt && grep -q "0 fatals / 0 errors" /tmp/f134-$n.txt; then
 bash ../../tools/rel1.sh 134-$n $F "134 Cours familier de littérature, tome ${R[$n]} — Alphonse de Lamartine" "Libre Caslon Display / Montserrat 300 caps (series)" > /tmp/r134-$n.txt 2>&1
 echo "$n REL $(tail -3 /tmp/r134-$n.txt | head -1)"
else echo "$n FAIL"; grep -i "fail\|ERROR" /tmp/f134-$n.txt | head -5; fi
