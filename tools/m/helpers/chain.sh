#!/bin/bash
# wait for the check run, compare with the lead's gate file, start the survey only if the counts agree
R=/home/user/tess-moving-objects; C=/home/user/run-0af6b87; PY=/home/user/venv/bin/python
while pgrep -f 'search.field 19 1 2' >/dev/null; do sleep 2; done
for m in "" _slow; do $PY $R/tools/m/compare.py $C/results/part-check/s0019_1_2$m.json $R/results/part-gates/s0019_1_2$m.json; done > /home/user/mlog/compare.txt 2>&1
if $PY - <<'P'
import json,sys
a,b=(json.load(open(f)) for f in ('/home/user/run-0af6b87/results/part-check/s0019_1_2.json','/home/user/tess-moving-objects/results/part-gates/s0019_1_2.json'))
sys.exit(a['count']!=b['count'])
P
then echo "counts agree, survey starts $(date -u)" >> /home/user/mlog/compare.txt; exec $PY -u $R/tools/m/run_part.py > /home/user/mlog/survey.log 2>&1
else echo "COUNTS DIFFER, survey not started" >> /home/user/mlog/compare.txt; fi
