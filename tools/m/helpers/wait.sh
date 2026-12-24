#!/bin/bash
# wait.sh SECONDS : return when the survey log gains a line, or after SECONDS; print only what is new
L=/home/user/mlog/survey.log; P=/home/user/mlog/.seen; n=$(cat $P 2>/dev/null || echo 0); c() { grep -cE ' (done|FAILED|18:15|no free|three|PUSH|given|also|paused)' $L; }; k=$(cat $P.k 2>/dev/null || echo 0); e=$((SECONDS+$1))
while [ $SECONDS -lt $e ] && [ $(c) -le $k ] && pgrep -f run_part.py >/dev/null; do sleep 2; done
sleep 1; c > $P.k; date -u +%H:%M:%S; tail -n +$((n+1)) $L | grep -v '^$' | cut -c1-330; wc -l < $L > $P; f=$(ls -t /home/user/run-0af6b87/logs/s*.log | head -1); echo "-- $(basename $f): $(tail -n 1 $f | cut -c1-150)"; free -m | awk 'NR==2{print "free MB",$7}'; pgrep -f run_part.py >/dev/null || echo DRIVER NOT RUNNING
