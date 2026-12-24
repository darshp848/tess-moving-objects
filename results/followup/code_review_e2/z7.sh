#!/bin/bash
# claim 2: the record's own seasons, for comparison and for season positions
cd /home/user/tess-moving-objects/results/followup/code_review_e2; P=/home/user/venv/bin/python
nice -n 15 $P s18_list.py 58340 59330 && cp /root/work/rev2/s18_rows_58340.json /root/work/rev2/s18_rows.json
nice -n 15 $P s18_get.py 58340 59330
for r in "58340 58700 U1" "58700 59070 U2" "59070 59330 U3"; do nice -n 15 $P s18_stack.py $r 3; done
echo ALLDONE
