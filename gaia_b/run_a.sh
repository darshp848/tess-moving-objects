#!/bin/sh
# run session A's linker on an exported region: run_a.sh DIR
export GAIA_WORK=$1
python3 gaia/pairs.py $1 2 && python3 gaia/link.py $1 -1030 960 $1/seeds 2 && python3 gaia/growlinks.py $1 $1/seeds $1/tracks -1030 960 2
