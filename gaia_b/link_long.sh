#!/bin/sh
# copy of A's link.py with long seed gaps: 200-day windows every 60 days, pairs of visits up to 190 days apart. link_long.sh ACODE NEWCODE
rm -rf $2; cp -r $1 $2; rm -rf $2/__pycache__; sed -i 's/^HALF, STEP, GAP = 45.0, 30.0, 60.0/HALF, STEP, GAP = 100.0, 60.0, 190.0/' $2/link.py; grep "^HALF" $2/link.py
