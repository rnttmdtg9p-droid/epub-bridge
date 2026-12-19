# relone_it.sh NNN FILE "LABEL" "PAIR"   (uses b/itNNN)
n=$1; F=$2; cd /home/user/W/b/it$n || exit 1
grep -q "\[\]" kk.json || rm -f plates_exception
python3 ../../tools/mkgen_it.py > /tmp/mk$n.txt 2>&1; tail -1 /tmp/mk$n.txt
bash ../../tools/finish_it.sh $n $F > /tmp/fi$n.txt 2>&1
if grep -q "BBQA PASS" /tmp/fi$n.txt && grep -q "0 fatals / 0 errors" /tmp/fi$n.txt; then
 bash ../../tools/rel_it.sh $n $F "$3" "$4" > /tmp/ri$n.txt 2>&1; echo "$n REL $(head -1 /tmp/ri$n.txt)"
else echo "$n FAIL"; grep -iE "fail|ERROR" /tmp/fi$n.txt | head -8; fi
