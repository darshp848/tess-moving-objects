#!/bin/bash
cd /root/work/rev
run(){ for n in 1 2 3 4 5 6 7 8 9 10 11 12; do curl -s -m 170 -A "astro-review-client" -G "https://datalab.noirlab.edu/tap/sync" --data-urlencode "REQUEST=doQuery" --data-urlencode "LANG=ADQL" --data-urlencode "FORMAT=csv" --data-urlencode "QUERY=$1" -o "$2"; if ! grep -q "QUERY_STATUS\|<html\|^$" "$2" && [ -s "$2" ]; then echo "$2 ok try $n $(wc -l < $2) lines $(date -u +%H:%M:%S)"; return; fi; sleep 25; done; echo "$2 FAILED 12 tries $(date -u +%H:%M:%S)"; }
C="measid,objectid,exposure,ccdnum,mjd,ra,dec,mag_auto,magerr_auto,fwhm,class_star"
run "SELECT $C FROM nsc_dr2.meas WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',286.50047,-39.39165,0.0167)) AND mjd>58765.0 AND mjd<58765.1" nsc_1009.csv
run "SELECT $C FROM nsc_dr2.meas WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',289.58874,-39.18187,0.0167)) AND mjd>58620.30 AND mjd<58620.33" nsc_0517.csv
run "SELECT $C FROM nsc_dr2.meas WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',286.45739,-39.42795,0.0167)) AND mjd>58761.04 AND mjd<58761.10" nsc_1005.csv
