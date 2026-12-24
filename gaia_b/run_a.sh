#!/bin/sh
# run session A's linker (code directory $1) on an exported region: run_a.sh CODEDIR DIR
export GAIA_WORK=$2; C=$1; D=$2; rm -rf $D/pairs $D/seeds $D/tracks $D/idx
python3 $C/pairs.py $D 2 && python3 $C/index.py $D && python3 $C/link.py $D -1030 960 $D/seeds 2 && python3 $C/growlinks.py $D $D/seeds $D/tracks -1030 960 2 && python3 $C/extend.py $D $D/tracks $D/ext.npz 0 idx 2
