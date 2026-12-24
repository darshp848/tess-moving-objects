#!/bin/bash
# after a pause: wait until the old driver has left, take the pause away, start the driver again
while pgrep -f 'tools/m/run_part.py$' >/dev/null; do sleep 1; done
rm -f /home/user/PAUSE-M; exec /home/user/venv/bin/python -u /home/user/tess-moving-objects/tools/m/run_part.py >> /home/user/mlog/survey.log 2>&1
