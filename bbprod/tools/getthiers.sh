IDS=(x 27380 27381 30603 31846 41965 42298 44675 43312 43313 45014 45015 61134 61602 45211 63575 63576 65989 65990 67136 68476)
for n in $(seq 2 20); do id=${IDS[$n]}; d=/home/user/W/b/fr132-$n; mkdir -p $d/dl $d/pgimg
 [ -s $d/dl/pg.html ] || for i in 1 2 3 4 5; do curl -s -A "BBbuild/1.0 (books)" -o $d/dl/pg.html "https://www.gutenberg.org/cache/epub/$id/pg$id-images.html" && grep -q "LIVRE" $d/dl/pg.html && break; sleep 10; done
 for im in $(grep -o 'src="images/[^"]*"' $d/dl/pg.html | sed 's/src="images\///;s/"//' | sort -u); do [ -s $d/pgimg/$im ] || curl -s -A "BBbuild/1.0 (books)" -o $d/pgimg/$im "https://www.gutenberg.org/cache/epub/$id/images/$im"; done
 echo "$n $id $(wc -c < $d/dl/pg.html) $(ls $d/pgimg | wc -l)"
done
