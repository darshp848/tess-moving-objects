#!/bin/bash
# Downloads of the lists, one after the other per host.
B=https://www.minorplanetcenter.net/iau; g(){ [ -s "$2" ] && return; curl -fsSL --retry 3 --retry-delay 10 --max-time 1500 -R -A research-script/1.0 -o "$2.part" "$1" && mv "$2.part" "$2" && echo "$(date -u +%H:%M:%S) ok $2 $(stat -c '%s %y' $2)" || echo "$(date -u +%H:%M:%S) FAILED $1"; }; cd $Q_DL
( for f in MPCORB.DAT.gz DAILY.DAT CometEls.txt AllCometEls.txt; do g $B/MPCORB/$f mpc/$f; done; for f in neocp pccp; do g $B/NEO/$f.txt mpc/$f.txt; done; echo MPCDONE1 ) &
( g $B/ITF/itf.txt.gz mpc/itf.txt.gz; g $B/ECS/MPCAT-OBS/UnnObs.txt.gz mpc/UnnObs.txt.gz; echo MPCDONE2 ) &
( curl -fsSL -A research-script/1.0 https://zenodo.org/api/records/25157200/versions/latest -o giorgi/latest.json; for f in Table_S1_catalogue Table_S4_L2_astrometry Table_S5_linked_detections; do g https://zenodo.org/api/records/25157200/files/$f.csv/content giorgi/$f.csv; done; echo GIODONE ) &
( for p in 2611.14330 2611.38833; do g https://arxiv.org/abs/$p sift/$p.html; sleep 3; g https://arxiv.org/e-print/$p sift/$p.tgz; sleep 3; done; echo ARXDONE ) &
( [ -d skydex ] || GIT_TERMINAL_PROMPT=0 timeout 1200 git clone -q --depth 1 https://github.com/macrogrants/skydex skydex; git -C skydex log -1 --format='%H %cI'; du -sh skydex; echo SKYDONE ) &
wait; echo ALLDONE
