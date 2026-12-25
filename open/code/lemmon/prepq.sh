#!/bin/bash
# star-subtracted cutouts, one object after the other; waits for its list
for no in "$@"; do
 for k in $(seq 60); do [ -f $S/g96/lists/$no.json ] && break; sleep 5; done
 nice -n 5 python3 -u gprep.py $no; done
