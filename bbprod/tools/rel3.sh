# like rel2.sh but no big copies to project files (storage full): queue in W/pend
set -e
N=$1; F=$2; T=$3; A=$4; FT=$5
printf '%s (ES %s %s)\n' "$FT" "$N" "$T" | tee -a /mnt/project-files/spanish-expansion/usedfonts_ES.txt >> /mnt/project-files/english-toolkit/usedfonts_B.txt
echo "$FT (ES $N $T)" >> /tmp/allf.txt
mkdir -p /home/user/W/up /home/user/W/pend; cp $F /home/user/W/up/$N.zip
python3 -c "from PIL import Image;Image.open('cover/cover.jpg').resize((600,921)).save('/home/user/W/up/$N.jpg',quality=85)"
S=$(python3 -c "import os;print(('%.1f MB'%(os.path.getsize('$F')/1e6)).replace('.',','))")
echo "$N|$T|$A|$F|$S" > /home/user/W/up/pending.txt
echo "$N $(pwd)/$F" >> /home/user/W/pend/list.txt
printf '%s\t978-0-00-000000-2 (provisional)\t%s\n' "$F" "$T" > /home/user/W/pend/contents_$N.txt
sha1sum $F
