#!/bin/bash
# itprep.sh NNN WSPAGE [skip]  -> b/itNNN with wse/, dl/pg.html, src/
N=$1; P=$2; SK=$3
mkdir -p /home/user/W/b/it$N/dl; cd /home/user/W/b/it$N
for k in 1 2 3; do curl -s -m 175 -A "BBBot/1.0" -o dl/ws.epub -w "%{http_code} %{size_download}\n" "https://ws-export.wmcloud.org/?format=epub-3&lang=it&page=$P"; file dl/ws.epub | grep -q EPUB && break; sleep 10; done
rm -rf wse; mkdir wse; (cd wse; unzip -oq ../dl/ws.epub)
python3 ../../tools/conv_wsx.py wse "$SK"; sed 's/<[^>]*>/ /g' dl/pg.html|wc -w; grep -c '<h3>' dl/pg.html
cp ../fr071/cfg.json cfg.json
python3 ../../tools/gwrite_it.py cfg.json 2>&1|tail -1|cut -c1-300
