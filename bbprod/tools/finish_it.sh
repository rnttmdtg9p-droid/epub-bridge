#!/bin/bash
# finish.sh NNN FILE "Title — Author" "Font pair"  : build, QA, epubcheck, release (staging), prep page-2 files
set -e
N=$1;F=$2
cd /home/user/W/b/it$N
for i in 1 2 3 4 5 6 7 8; do [ -f img/p0$i.png ] && convert img/p0$i.png -quality 88 img/p0$i.jpg; done
python3 ../../tools/cover_en.py cover/spec.json cover/cover.jpg | tail -1
python3 ../../tools/mkgen_it.py
python3 ../../tools/bbbuild_it.py . $F 2>&1 | tail -1
python3 ../../tools/bbqa_fr.py $F book.json | grep -E "BBQA|FAIL" | head -5
java -jar /usr/local/lib/python3.13/dist-packages/epubcheck/epubcheck.jar $F 2>&1 | grep -E "Messages|ERROR" | head
