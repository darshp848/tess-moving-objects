cd /home/user/s1bright_data/code; export OMP_NUM_THREADS=1; ulimit -v 3000000
for c in $(/home/user/venv/bin/python -c "import json;print(*json.load(open('/home/user/s1bright_data/out/g3plan.json')))"); do timeout 90 nice -n 10 /home/user/venv/bin/python g3.py $c 2>&1 | tail -1; echo "$(date -u +%H:%M:%S) $c"; done; echo ALLDONE
