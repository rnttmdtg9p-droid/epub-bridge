IDS=(x 22618 45012 25276 30917 30918 27314 41054 37075 37076 37604 38736 39885 40195 41251 37608 37616 37617 45013 41056 37630 41079 41080 49397 49398 49399 49408 49409 49446)
for n in $(seq 1 28); do id=${IDS[$n]}; d=/home/user/W/b/fr134-$n; mkdir -p $d/dl $d/pgimg
 [ -s $d/dl/pg.html ] || for i in 1 2 3 4 5; do curl -s -A "BBbuild/1.0 (books)" -o $d/dl/pg.html "https://www.gutenberg.org/cache/epub/$id/pg$id-images.html" && grep -q "ENTRETIEN" $d/dl/pg.html && break; sleep 10; done
 for im in $(grep -o 'src="images/[^"]*"' $d/dl/pg.html | sed 's/src="images\///;s/"//' | sort -u); do [ -s $d/pgimg/$im ] || curl -s -A "BBbuild/1.0 (books)" -o $d/pgimg/$im "https://www.gutenberg.org/cache/epub/$id/images/$im"; done
 echo "$n $id $(wc -c < $d/dl/pg.html) $(ls $d/pgimg | wc -l)"
done
