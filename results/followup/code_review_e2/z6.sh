#!/bin/bash
# claim 2: list, download, stack the unused ZTF seasons along the record's orbit
cd /home/user/tess-moving-objects/results/followup/code_review_e2; P=/home/user/venv/bin/python
nice -n 15 $P s18_list.py 59420 60090 && cp /root/work/rev2/s18_rows_59420.json /root/work/rev2/s18_rows.json
nice -n 15 $P s18_get.py 59420 59720; nice -n 15 $P s18_get.py 59790 60090
nice -n 15 $P s18_stack.py 59420 59720 A 3; nice -n 15 $P s18_stack.py 59790 60090 B 3
echo ALLDONE
