S=$1; U="https://ssd-api.jpl.nasa.gov/sb_ident.api"
q() { for k in 1 2 3; do curl -sS -m 280 "$U?$2&two-pass=true&suppress-first-pass=true" -o $S/sbid_$1.json && head -c 40 $S/sbid_$1.json | grep -q signature && { echo ok $1 $(date -u +%T); return; }; sleep 5; done; echo fail $1; }
q ps1 "mpc-code=F51&obs-time=2010-08-16_09:56:36&fov-ra-center=22-17-07.6&fov-dec-center=25-59-43&fov-ra-hwidth=0.5&fov-dec-hwidth=0.5"
q sdss "mpc-code=645&obs-time=2009-10-18_03:55:17&fov-ra-center=21-50-34&fov-dec-center=24-19-20&fov-ra-hwidth=0.6&fov-dec-hwidth=0.4"
q d1 "mpc-code=W84&obs-time=2018-10-13_03:30:03&fov-ra-center=00-33-33.4&fov-dec-center=22-24-30&fov-ra-hwidth=0.05&fov-dec-hwidth=0.05"
q d2 "mpc-code=W84&obs-time=2024-11-09_02:36:42&fov-ra-center=01-55-10.3&fov-dec-center=16-36-30&fov-ra-hwidth=0.05&fov-dec-hwidth=0.05"
q d3 "mpc-code=F51&obs-time=2011-09-18_07:16:44&fov-ra-center=22-32-01&fov-dec-center=25-36-26&fov-ra-hwidth=0.05&fov-dec-hwidth=0.05"
