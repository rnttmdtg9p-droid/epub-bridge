#!/bin/bash
# bbprod regression: language QA + release gate on a fixed set of delivered books. Must stay all-PASS before any toolkit
# change is pushed. Fixtures: /mnt/project-files/production/regress/*.epub (Italian: essay 024, play 019, verse 029,
# scan-OCR 134, own translation 402). SCENE-02 is ignored here because those books' book.json plate exceptions aren't stored.
B=$(dirname "$(readlink -f "$0")")/..; R=${1:-/mnt/project-files/production/regress}; rc=0
for f in $R/*.epub; do
  g=$(python3 $B/bin/gate "$f" | tail -1); [[ $g == "GATE PASS"* ]] || rc=1
  out=$(python3 $B/tools/bbqa_it.py "$f" --no-overflow 2>&1)
  other=$(echo "$out" | grep -E "^   [A-Z]" | grep -v "^   SCENE-02" | head -3)
  if [ -n "$other" ]; then rc=1; q="QA FAIL: $other"; else q="QA PASS"; fi
  echo "$(basename $f): $g | $q"
done; rm -f $R/*.gate.json $R/*.qa.json; [ $rc = 0 ] && echo "REGRESSION PASS" || echo "REGRESSION FAIL"; exit $rc
