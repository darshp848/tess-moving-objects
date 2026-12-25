#!/bin/bash
cd $S/ztf
for no in "$@"; do
  while [ ! -f cut/$no.done ]; do sleep 5; done
  [ -f res/${no}_32.json ] || python3 -u $R/code/ztf/zsum.py $no 32 >> sum.log 2>&1
done
