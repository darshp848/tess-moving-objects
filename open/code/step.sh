#!/bin/bash
# step.sh NO OBS.json N LO HI "text" : fits OBS, writes the places of all images between MJD LO and HI into open/pred/NO.md and NO_imagesN.json, commits and pushes.
. /tmp/claude-0/-home-user-tess-moving-objects/1e62b221-f5dc-5b88-a23a-8e429d40d52d/scratchpad/env.sh; cd $R/code
timeout 110 python3 years.py $2 $1 $S/work/$1_years$3.json 3000 > $S/work/$1_years$3.txt; cp $S/work/$1_years$3.json $R/pred/$1_images$3.json; cp $2 $R/pred/$1_obs$3.json
{ echo; echo "## Prediction $3, written $(date -u +'%Y-%m-%d %H:%M:%S') UTC"; echo "$6"; echo; echo '```'; head -3 $S/work/$1_years$3.txt | cut -c1-300; awk -v a=$4 -v b=$5 '$1>a && $1<b && NR>2' $S/work/$1_years$3.txt | cut -c1-230; echo '```'; } >> $R/pred/$1.md
cd $R/..; git add open/pred open/code; git commit -qm "open-1: $1 prediction $3 before the images are opened

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01T1ZLNBXyKCBGtMGyocq49m"; git pull -q --rebase origin open-1; git push -q origin open-1; git log --oneline | head -1; tail -45 $R/pred/$1.md
