# готовый шот сразу собирается в видео, тяжёлая глубина удаляется
cd /home/claude/champ; export OMP_NUM_THREADS=2
while true; do
 for d in fr/*/; do n=$(basename $d); [ $n = s3 ] && [ ! -f fr/s3/okaux ] && continue; if [ -f fr/$n/done ] && [ ! -f fr/$n/filled ]; then python3 fill.py $n > log/fill_$n.log 2>&1 && touch fr/$n/filled && { [ $n = s3 ] || rm -f fr/$n/a*.npz; }; fi; done
 [ -f fr/all ] && ls fr/*/done | wc -l | grep -q . && c=0 && for d in fr/*/; do [ -f $d/filled ] || c=1; done && [ "$c" = 0 ] && break
 sleep 15
done
