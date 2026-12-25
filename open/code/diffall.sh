#!/bin/bash
# diffall.sh NO KEYS... ; results in OPEN_WORK/diff_NO.txt
. /tmp/claude-0/-home-user-tess-moving-objects/1e62b221-f5dc-5b88-a23a-8e429d40d52d/scratchpad/env.sh; cd $R/code; n=$1; shift; d=$S/imgD_$n; mkdir -p $d; IMGDIR=$d/ timeout 1500 python3 diff.py $n "$@" > $S/work/diff_$n.txt 2>&1; rm -rf $d
