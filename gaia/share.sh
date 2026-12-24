#!/bin/bash
# One phase of the search over a share. usage: gaia/share.sh WORKDIR T1 T2 PHASE [WORKERS]     run after reduce.py and index.py
# Output: WORKDIR/ph<PHASE>/tracks/*.npz (small; push them), seeds and pairs beside them.
D=$1; T1=$2; T2=$3; P=$4; W=${5:-4}; S=${TAG:-ph}$P; O=$D/$S; G=$(dirname $0); mkdir -p $O
python3 $G/pairs.py $D $W $P $S/pairs > $O/pairs.log 2>&1 &&
python3 $G/link.py $D $T1 $T2 $O/seeds $W $P $S/pairs > $O/link.log 2>&1 &&
python3 $G/growlinks.py $D $O/seeds $O/tracks $T1 $T2 $W $P idx > $O/grow.log 2>&1
