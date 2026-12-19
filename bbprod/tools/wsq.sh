#!/bin/bash
# wsq.sh TITLE OUT [lang]: like wsraw.sh but percent-encodes the title (accents)
T=$(python3 -c "import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1],safe='/:_()'))" "$1")
exec bash "$(dirname "$0")/wsraw.sh" "$T" "$2" "$3"
