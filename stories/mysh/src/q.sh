cd /home/claude/mysh; while [ ! -f /home/claude/gorka/fr/all ]; do sleep 20; done
for k in 1 2 3; do for x in h d b f g a c e; do [ -f fr/$x/done ] || python3 film.py $x >> log/$x.log 2>&1; done; done; echo ok > fr/all
