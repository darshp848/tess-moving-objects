#!/bin/bash
# Data for known_check.py. rebuild.sh TARGET_DIR   (about 20 minutes on one core, 5 GB of disk). Run in the repository. Sources: KNOWN-DESK.md
set -e; D=$1; P=${PYTHON:-python}; H=$(cd "$(dirname "$0")" && pwd); T=$H/../..; export DESKDATA=$D OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p $D/{mpc,jpl,supp,giorgi,sift/x}; get() { [ -s "$1" ] || curl -sS --fail --retry 4 --retry-delay 10 -L -o "$1" "$2"; }
for f in MPCORB.DAT.gz DAILY.DAT Distant.txt; do get $D/mpc/$f https://www.minorplanetcenter.net/iau/MPCORB/$f; done
get $D/mpc/itf.txt.gz https://www.minorplanetcenter.net/iau/ITF/itf.txt.gz; get $D/mpc/ObsCodes.html https://www.minorplanetcenter.net/iau/lists/ObsCodes.html
get $D/jpl/comets.json 'https://ssd-api.jpl.nasa.gov/sbdb_query.api?fields=full_name,pdes,epoch,e,q,i,om,w,tp,M1,K1,M2,K2,first_obs,last_obs&sb-kind=c&full-prec=true'
get $D/jpl/de440s.bsp https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp
for f in Table_S1_catalogue.csv Table_S4_L2_astrometry.csv Table_S5_linked_detections.csv; do get $D/giorgi/$f https://zenodo.org/api/records/25157200/files/$f/content; done; cp $D/giorgi/Table_S1_catalogue.csv $D/supp/
get $D/sift/src.tgz https://arxiv.org/src/2611.14330; tar xzf $D/sift/src.tgz -C $D/sift/x; [ -d $D/skydex ] || git clone -q --depth 1 https://github.com/macrogrants/skydex $D/skydex
R="nice -n 10 $P"; $R $T/tools/d/tess_ephem.py $D; $R $H/build_p.py $D; $R $H/itf_build_p.py $D; $R $T/tools/d/supplement.py $D $D/skydex; $R $H/our_orbits.py; $R $H/pub.py
