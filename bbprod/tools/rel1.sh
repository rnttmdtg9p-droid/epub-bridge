#!/bin/bash
# rel1.sh N FILE "Title — Author" "Font pair"  (run inside b/frN): project release + log font pair
set -e
bash ../../tools/rel_fr.sh "$1" "$2" "$3" "$4" > /tmp/rel1.out 2>&1
cat /tmp/rel1.out
echo "$4 (FR $1)" >> /tmp/uf.txt
