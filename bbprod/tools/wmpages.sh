# usage: wmpages.sh OUTDIR HASHPATH(e.g. 4/4f) ENCODEDNAME
mkdir -p $1; cd $1
miss=0
for i in $(seq 1 600); do
  [ -s p$i.jpg ] && continue
  for t in 1 2 3 4 5 6 7 8; do
    c=$(curl -s -A 'BBbuild/1.0 (books)' -o p$i.jpg -w "%{http_code}" "https://thumb.wikimedia.org/wikipedia/commons/thumb/$2/$3/page$i-1280px-$3.jpg")
    [ "$c" = 200 ] && break
    [ "$c" = 404 ] || [ "$c" = 400 ] && break
    sleep 20
  done
  echo "$(date +%T) $i $c" >> fetch.log
  if [ "$c" != 200 ]; then rm -f p$i.jpg; miss=$((miss+1)); [ $miss -ge 3 ] && break; else miss=0; fi
  sleep 5
done
touch done
