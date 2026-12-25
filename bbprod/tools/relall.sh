#!/bin/bash
# relall.sh NNN FILE "Title — Author" "Font pair"
N=$1;F=$2
/home/user/W/tools/finish.sh $N "$F" 2>&1 | tail -4
cd /home/user/W/b/es$N && bash ../../tools/rel_es.sh $N "$F" "$3" "$4" | tail -1
mkdir -p /home/user/W/pub$N && cp /home/user/W/dl_es/$N.{jpg,zip} /home/user/W/pub$N/
echo "$N $F $(stat -c %s $F)" >> /home/user/W/pending_page2.txt
