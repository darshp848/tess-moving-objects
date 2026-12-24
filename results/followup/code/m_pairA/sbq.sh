#!/bin/bash
# sbq.sh RA DEC TIME LABEL: JPL sb_ident, asteroids, seen from W84, half width 0.25 deg, no magnitude limit; up to 3 tries
read hr dr <<< $(awk -v r=$1 -v d=$2 'BEGIN{h=r/15; H=int(h); m=(h-H)*60; M=int(m); s=(m-M)*60; a=(d<0?-d:d); D=int(a); n=(a-D)*60; N=int(n); t=(n-N)*60; printf "%02d-%02d-%05.2f %s%02d-%02d-%05.2f",H,M,s,(d<0?"M":""),D,N,t}')
for k in 1 2 3; do
 curl -s -m 290 -G https://ssd-api.jpl.nasa.gov/sb_ident.api -d sb-kind=a -d mpc-code=W84 --data-urlencode "obs-time=$3" -d fov-ra-center=$hr -d fov-dec-center=$dr -d fov-ra-hwidth=0.35 -d fov-dec-hwidth=0.25 -d two-pass=true -d suppress-first-pass=true -d req-elem=false > /home/user/pairA_data/lists/sb_$4_a.json
 if jq -e .signature /home/user/pairA_data/lists/sb_$4_a.json > /dev/null 2>&1; then echo "$(date -u +%H:%M:%S) $4 $3 $hr $dr answered"; jq -c '{n2:.n_second_pass,msg:.message,w:.warning},(.data_second_pass//[])[]' /home/user/pairA_data/lists/sb_$4_a.json; exit; fi; sleep $((k*8)); done; echo "$4 no answer"
