#!/bin/bash
# after S69 1-4: S96 1-1 (box of pair E pushed 16:47 UTC), then the ordinary fields that are still free
cd /home/user/tess-moving-objects
while pgrep -f run_extra.py >/dev/null; do sleep 3; done
/home/user/venv/bin/python -u tools/m/run_extra.py 96 1 1 > /home/user/mlog/extra3.log 2>&1
