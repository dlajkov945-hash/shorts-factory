cd /home/claude/champ; mkdir -p log
r(){ [ -f fr/$2/done ] || python3 $1 $2 go 100 $3 > log/$2.log 2>&1; }
r frz.py s1 9; r frz.py s2 10; r frz.py s3 10; r rsh.py s4a 11; r rsh.py s4b 10; r rsh.py s4c 11; r frz.py s5 9; r cut.py s6 10; r cut.py s7 10; r frz.py s8 9; r frz.py s9 10; r frz.py s10 10; r rsh.py s10b 11
r ksh.py s12 10; r ksh.py s13a 10; r ksh.py s13b 11; r ksh.py s13c 11; r ksh.py s14a 11; r ksh.py s14b 11; r rsh.py s15 12
echo ok > fr/all
