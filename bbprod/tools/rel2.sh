# usage: rel2.sh NNN FILE "Title" "Author" "Fonts line"  (run from build dir)
set -e
N=$1; F=$2; T=$3; A=$4; FT=$5
cp $F /mnt/project-files/spanish-expansion/epubs/
cp cover/cover.jpg /mnt/project-files/spanish-expansion/covers/$N.jpg
printf '%s\t978-0-00-000000-2 (provisional)\t%s\n' "$F" "$T" >> /mnt/project-files/spanish-expansion/CONTENTS.txt
printf '%s (ES %s %s)\n' "$FT" "$N" "$T" | tee -a /mnt/project-files/spanish-expansion/usedfonts_ES.txt >> /mnt/project-files/english-toolkit/usedfonts_B.txt
mkdir -p /home/user/W/up; cp $F /home/user/W/up/$N.zip
python3 -c "from PIL import Image;Image.open('cover/cover.jpg').resize((600,921)).save('/home/user/W/up/$N.jpg',quality=85)"
S=$(python3 -c "import os;print(('%.1f MB'%(os.path.getsize('$F')/1e6)).replace('.',','))")
echo "$N|$T|$A|$F|$S" > /home/user/W/up/pending.txt
sha1sum $F; tail -2 /mnt/project-files/spanish-expansion/CONTENTS.txt
