#!/bin/bash
# claim 2, T5: seasons C and D along my own orbit
cd /home/user/tess-moving-objects/results/followup/code_review_e2; P=/home/user/venv/bin/python
nice -n 15 $P s18_list.py 60160 60820 && cp /root/work/rev2/s18_rows_60160.json /root/work/rev2/s18_rows.json
nice -n 15 $P s18_get.py 60160 60450; nice -n 15 $P s18_get.py 60520 60820
nice -n 15 $P s18_stack.py 60160 60450 C 2.5; nice -n 15 $P s18_stack.py 60520 60820 D 2.5; nice -n 15 $P s18_stack.py 60160 60820 CD 2.5
echo ALLDONE
