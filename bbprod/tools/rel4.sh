# release: log fonts, copy EPUB+cover+CONTENTS line to project files, stage up/ for download page 2 (slug 81ae406a-724c-4e7b-9742-1b9aad296e03)
set -e
N=$1; F=$2; T=$3; A=$4; FT=$5
P=/mnt/project-files/spanish-expansion
printf '%s (ES %s %s)\n' "$FT" "$N" "$T" | tee -a $P/usedfonts_ES.txt >> /mnt/project-files/english-toolkit/usedfonts_B.txt
echo "$FT (ES $N $T)" >> /tmp/allf.txt
mkdir -p /home/user/W/up; cp $F /home/user/W/up/$N.zip
python3 -c "from PIL import Image;Image.open('cover/cover.jpg').resize((600,921)).save('/home/user/W/up/$N.jpg',quality=85)"
S=$(python3 -c "import os;print(('%.1f MB'%(os.path.getsize('$F')/1e6)).replace('.',','))")
echo "$N|$T|$A|$F|$S" > /home/user/W/up/pending.txt
cp $F $P/epubs/$F; cp cover/cover.jpg $P/covers/$N.jpg
grep -q "^$F" $P/CONTENTS.txt || printf '%s\t978-0-00-000000-2 (provisional)\t%s\n' "$F" "$T" >> $P/CONTENTS.txt
sha1sum $F
