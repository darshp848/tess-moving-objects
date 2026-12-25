#!/bin/bash
# lists -> cutouts (2 connections) as soon as a list exists; sums run in sumq.sh
cd $S/ztf
for no in "$@"; do
  while [ ! -f lists/${no}_32.json ]; do sleep 5; grep -q "^$no FAILED" lists.log && break; done
  [ -f lists/${no}_32.json ] && python3 $R/code/ztf/fetch.py $no >> fetch.log 2>&1; touch cut/$no.done
done
