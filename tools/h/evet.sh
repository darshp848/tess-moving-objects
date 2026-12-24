cd /home/user/etool/tools/e; PY=/home/user/venv/bin/python
eph() { for i in $(seq 20); do $PY ephem.py $1 >/dev/null 2>&1 && return 0; sleep 6; done; echo "ephem failed $1"; return 1; }
for f in "10 1 1"; do set -- $f; n=$(printf "s%04d_%s_%s" $1 $2 $3); W=/root/work/e_$n
[ $(date -u +%H%M) -ge 1920 ] && { echo "too late for $f"; break; }
date -u +"%H:%M start $f"; [ -f $W/bins.json ] || nice -n 5 $PY load.py $f $W > /home/user/logs/eload.log 2>&1; eph $W && (cd /home/user/etool; $PY tools/e/vetfield.py $f h 7.5 all 2>&1); date -u +"%H:%M end $f"; done; echo finished
