#!/bin/bash
# wsraw.sh TITLE OUT [lang]  : es.wikisource raw with 429 retry
L=${3:-es}
for i in 1 2 3 4 5 6 7 8; do
  curl -s -A "BBbooks/1.0 (bb)" "https://$L.wikisource.org/w/index.php?title=$1&action=raw" -o "$2"
  if ! grep -q 'Wikimedia Error' "$2"; then exit 0; fi
  sleep $((i*8))
done
echo FAIL $1; exit 1
