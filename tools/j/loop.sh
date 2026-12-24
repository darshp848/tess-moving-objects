#!/bin/bash
cd /home/user/tess-moving-objects
while [ $(date -u +%H%M) -lt 1815 ]; do
  /home/user/venv/bin/python -u tools/j/run.py >> /home/user/logs/run.log 2>&1; (tools/j/status.sh "after a field") >> /home/user/logs/status.log 2>&1; tail -n 1 /home/user/logs/run.log | grep -q " END " || { echo "$(date -u +%H:%M) RUNNER PROBLEM" >> /home/user/logs/run.log; sleep 30; }
done
