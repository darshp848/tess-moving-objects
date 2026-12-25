#!/bin/bash
# run1.sh NO KEY OBS IMAGES V : predtest for one image in its own folder, result in $S/q<NO>_<KEY>
. /tmp/claude-0/-home-user-tess-moving-objects/1e62b221-f5dc-5b88-a23a-8e429d40d52d/scratchpad/env.sh; cd $R/code; d=$S/t_$1_$2; mkdir -p $d
IMGDIR=$d/ timeout 500 python3 predtest.py $1 $S/work/$3 $S/work/$4 $5 $2 > $S/q$1_$2 2>&1; rm -rf $d
