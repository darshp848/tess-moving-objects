#!/bin/sh
# control skies through A's pairs and seeds, B's growth, A's extend. phase_ab.sh ACODE DIR T1 T2 PHASE...
C=$1;D=$2;A=$3;B=$4;shift 4;export GAIA_WORK=$D
for p in "$@"; do
 python3 $C/pairs.py $D 2 $p pairs$p && python3 $C/link.py $D $A $B $D/seeds$p 2 $p pairs$p > $D/l$p.log && python3 gaia_b/growb.py $C $D $D/seeds$p $D/tracksB$p $A $B 2 $p > $D/g$p.log && python3 $C/extend.py $D $D/tracksB$p $D/extB$p.npz $p idx 2
done
