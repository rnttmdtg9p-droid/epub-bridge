# relone.sh NNN FILE "LABEL" "PAIR"   (run anywhere; uses b/frNNN)
n=$1; F=$2; cd /home/user/W/b/fr$n || exit 1
grep -q "\[\]" kk.json || rm -f plates_exception
python3 ../../tools/mkgen_fr.py > /tmp/mk$n.txt 2>&1; tail -1 /tmp/mk$n.txt
bash ../../tools/finish_fr.sh $n $F > /tmp/f$n.txt 2>&1
if grep -q "BBQA PASS" /tmp/f$n.txt && grep -q "0 fatals / 0 errors" /tmp/f$n.txt; then
 bash ../../tools/rel1.sh $n $F "$3" "$4" > /tmp/r$n.txt 2>&1; echo "$n REL $(tail -3 /tmp/r$n.txt | head -1)"
else echo "$n FAIL"; grep -iE "fail|ERROR" /tmp/f$n.txt | head -8; fi
