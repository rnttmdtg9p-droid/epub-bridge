#!/bin/bash
# usage: rel_es.sh NNN FILE "Title — Author" "Font pair"   (run inside b/esNNN)
# Mac/Crusable delivery: EPUB straight into boundary_bay_epubs/spanish_expansion/ (never epubs/), cover into spanish_expansion/covers/ (Alex 2026-12-11)
set -e
N=$1; F=$2; LINE=$3; FP=$4; S=/mnt/project-files/spanish-expansion
sha1sum $F | cut -c1-8
cp $F $S/epubs/; cp cover/cover.jpg $S/covers/$N.jpg
printf '%s\t978-0-00-000000-2 (provisional)\t%s %s\n' $F $N "$LINE" >> $S/CONTENTS.txt
echo "$FP (ES $N ${LINE%% — *})" >> $S/usedfonts_ES.txt
echo "$FP (ES $N ${LINE%% — *})" >> /mnt/project-files/english-toolkit/usedfonts_B.txt
D=$(basename $PWD)
( cd .. && tar czf /tmp/${D}_src.tgz --exclude="$D/tess" --exclude="$D/img2" --exclude="$D/es_full.txt" --exclude="$D/dl/*.xml" --exclude="$D/scan" --exclude='*.epub' --exclude="$D/epub" --exclude="$D/img/*.png" --exclude="$D/t/es_full.txt" --exclude="$D/dl/*.pdf" $D )
mv /tmp/${D}_src.tgz /home/user/W/srcbak/ && ls -la /home/user/W/srcbak/${D}_src.tgz | awk '{print $5}'
python3 -c "
from PIL import Image; im=Image.open('cover/cover.jpg').convert('RGB').resize((586,900)); im.save('/home/user/W/dl_es/$N.jpg',quality=85)"
cp $F /home/user/W/dl_es/$N.zip
du -h $F | cut -f1
