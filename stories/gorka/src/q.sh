cd /home/claude/gorka
for k in 1 2 3; do for i in 9 8 7 6 5 4 3 2 1 0 10; do [ -f $(printf fr/r%02d $i)/done ] || python3 rnd.py $i >> log/r$i.log 2>&1; done; done; echo ok > fr/all
