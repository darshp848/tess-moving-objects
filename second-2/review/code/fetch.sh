#!/bin/bash
# usage: fetch.sh outdir ; at most 4 parallel requests per host
D=$1; B=https://www.legacysurvey.org/viewer; UA=python-astro-client/1.0
g(){ [ -s "$1" ] || { curl -sSfL -A $UA --connect-timeout 20 --max-time 400 --retry 3 --retry-delay 8 -o "$1.part" "$2" && mv "$1.part" "$1" || echo "FAIL $1"; }; }
export -f g; export UA
{ for e in "ls-dr10 960161-S26" "ls-dr10 289885-N19" "ls-dr10 414278-N14" "ls-dr10 420185-N1" "ls-dr10 420184-N1" "ls-dr11 1320908-N18" "ls-dr10 862902-N3" "ls-dr10 286349-S5" "ls-dr10 193623-N20"; do set -- $e
echo "$D/im-$2.fits $B/image-data/$1/decam-$2"; done
for e in "ls-dr10 960161-S26" "ls-dr10 289885-N19" "ls-dr10 414278-N14" "ls-dr10 420185-N1" "ls-dr10 420184-N1" "ls-dr11 1320908-N18" "ls-dr10 862902-N3" "ls-dr10 286349-S5" "ls-dr10 193623-N20"; do set -- $e
echo "$D/dq-$2.fits $B/dq-data/$1/decam-$2"; done; } | xargs -P 4 -L 1 bash -c 'g "$0" "$1"' &
for n in 789146 789147; do g $D/cfht-$n.fits "https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT/${n}p.fits.fz&CIRCLE=134.8687%20-3.8193%200.05"; done
wait
