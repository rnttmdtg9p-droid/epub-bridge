#!/bin/bash
# usage: rel_fr.sh NNN FILE "Title — Author" "Font pair"   (run inside b/esNNN)
set -e
N=$1; F=$2; LINE=$3; FP=$4; S=/mnt/project-files/italian-expansion
python3 - "$F" <<'PY' || { echo "MARKER LEAK in epub: fix src and rebuild"; exit 1; }
import zipfile,re,sys
z=zipfile.ZipFile(sys.argv[1]); bad=[]
for n in z.namelist():
    if n.endswith('.xhtml'):
        for m in re.finditer(r'.{0,25}(@@N?\w*@@|§[A-Z]§).{0,25}',z.read(n).decode('utf8')): bad.append((n,m.group(0)))
if bad: print(bad[:5]); sys.exit(1)
PY
sha1sum $F | cut -c1-8
cp $F $S/epubs/; cp cover/cover.jpg $S/covers/$N.jpg
printf '%s\t978-0-00-000000-2 (provvisorio)\t%s %s\n' $F $N "$LINE" >> $S/CONTENTS.txt
echo "$FP (IT $N ${LINE%% — *})" >> $S/usedfonts_IT.txt
D=$(basename $PWD)
( cd .. && tar czf /tmp/${D}_src.tgz --exclude="$D/tess" --exclude="$D/img2" --exclude="$D/es_full.txt" --exclude="$D/dl/*.xml" --exclude="$D/scan" --exclude='*.epub' --exclude="$D/epub" --exclude="$D/img/*.png" --exclude="$D/t/es_full.txt" --exclude="$D/dl/*.pdf" $D )
mv /tmp/${D}_src.tgz /home/user/W/srcbak/ && ls -la /home/user/W/srcbak/${D}_src.tgz | awk '{print $5}'
python3 -c "
from PIL import Image; im=Image.open('cover/cover.jpg').convert('RGB').resize((586,900)); im.save('/home/user/W/dl_it/$N.jpg',quality=85)"
cp $F /home/user/W/dl_it/$N.zip
du -h $F | cut -f1
