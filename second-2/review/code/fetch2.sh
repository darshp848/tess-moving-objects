#!/bin/bash
# other-night images; usage fetch2.sh outdir
D=$1; export UA=python-astro-client/1.0
g(){ [ -s "$1" ] || { curl -sSfL -A $UA --connect-timeout 20 --max-time 200 --retry 2 --retry-delay 8 -o "$1.part" "$2" && mv "$1.part" "$1" && echo ok $1 || echo "FAIL $1"; }; }
export -f g
for k in 884939-S31 900087-N5 630262-N9 626872-N2 743009-N19 633965-N4 541753-S28 624906-S28 930913-N3 927909-S26 970739-N22 633963-N24; do echo "$D/on-$k.fits https://www.legacysurvey.org/viewer/image-data/ls-dr10/decam-$k"; done | xargs -P 4 -L 1 bash -c 'g "$0" "$1"' &
W="https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc:CFHT"
g $D/cfht-789147.fits "$W/789147p.fits.fz&CIRCLE=134.8687%20-3.8193%200.04" &
g $D/on-cfht-831433.fits "$W/831433p.fits.fz&CIRCLE=134.8687%20-3.8193%200.04" &
g $D/on-cfht-987069.fits "$W/987069p.fits.fz&CIRCLE=134.8687%20-3.8193%200.04" &
wait
