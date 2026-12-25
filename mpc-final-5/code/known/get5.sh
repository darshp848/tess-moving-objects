g(){ [ -s "$2" ] && return; curl -fsSL --retry 3 --retry-delay 10 --max-time 1500 -R -A research-script/1.0 -o "$2.part" "$1" && mv "$2.part" "$2" && echo "$(date -u +%H:%M:%S) ok $2 $(stat -c '%s %y' $2)" || echo "$(date -u +%H:%M:%S) FAILED $1"; }
B=https://www.minorplanetcenter.net/iau; cd $Q_DL
( g $B/lists/ObsCodes.html mpc/ObsCodes.html; for f in MPCORB.DAT.gz DAILY.DAT CometEls.txt AllCometEls.txt NEA.txt Unusual.txt Distant.txt NEAm00.txt PHA.txt; do g $B/MPCORB/$f mpc/$f; done; for f in neocp pccp; do g $B/NEO/$f.txt mpc/$f.txt; done; echo MPC1DONE ) &
( g $B/ITF/itf.txt.gz mpc/itf.txt.gz; for u in lists/TNOs.html lists/t_tnos.html lists/t_centaurs.html; do g $B/$u mpc/$(basename $u); done; g https://www.minorplanetcenter.net/mpec/RecentMPECs.html mpc/recent.html; g https://www.minorplanetcenter.net/mpec/K26/K26Y.html mpc/K26Y.html; echo MPC2DONE ) &
( g https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp jpl/de440s.bsp ) &
( g https://zenodo.org/api/records/25157200/versions/latest giorgi/latest.json; for f in Table_S1_catalogue Table_S4_L2_astrometry Table_S5_linked_detections; do g https://zenodo.org/api/records/25157200/files/$f.csv/content giorgi/$f.csv; done ) &
( for p in 2611.14330 2611.38833; do g https://arxiv.org/abs/$p sift/$p.html; sleep 3; g https://arxiv.org/e-print/$p sift/$p.tgz; sleep 3; done ) &
( g https://codeload.github.com/macrogrants/skydex/tar.gz/HEAD skydex.tgz ) &
wait; echo ALLDONE
