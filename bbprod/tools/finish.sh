#!/bin/bash
# bbprod finish: build + language QA + epubcheck + release gate. Run inside the book dir.
# usage: finish.sh LANG FILE.epub "Title Font / Author Font"      (LANG = it|fr|es|en)
set -e
L=$1; F=$2; FP=$3; T=$(dirname "$(readlink -f "$0")"); BIN=$T/../bin
for p in img/p*.png; do [ -f "$p" ] && convert "$p" -quality 88 "${p%.png}.jpg"; done
python3 $T/cover_en.py cover/spec.json cover/cover.jpg | tail -1
python3 $T/mkgen_$L.py
python3 $T/bbbuild_$L.py . "$F" 2>&1 | tail -1
Q=$T/bbqa_$L.py; [ -f $Q ] || Q=$T/bbqa_fr.py
python3 $Q "$F" book.json | grep -E "BBQA|FAIL" | head -8
EC=$(ls /home/user/epubcheck*/epubcheck.jar /usr/local/lib/python3*/dist-packages/epubcheck/epubcheck.jar 2>/dev/null | head -1)
[ -n "$EC" ] && java -jar "$EC" "$F" 2>&1 | grep -E "Messages|ERROR" | head
python3 $BIN/gate "$F" --book book.json --cover cover/cover.jpg --covers-dir /mnt/project-files/production/recent_covers/$L --plan cover/plan.json --lang $L --fonts "$FP" --usedfonts "/mnt/project-files/production/usedfonts_*.txt,/mnt/project-files/*/usedfonts_*.txt,/mnt/project-files/english-toolkit/usedfonts_*.txt"
