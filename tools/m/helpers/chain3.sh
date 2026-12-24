#!/bin/bash
# after S95 1-2: S106 1-2 (box of pair E pushed 16:47, sharpened 17:35 UTC). run_extra refuses after 18:15 UTC.
cd /home/user/tess-moving-objects
while pgrep -f run_extra.py >/dev/null; do sleep 2; done
/home/user/venv/bin/python -u tools/m/run_extra.py 106 1 2 > /home/user/mlog/extra5.log 2>&1
