cd /home/user/tess-moving-objects
until grep -q "^done" data/ep4.log; do sleep 5; done; rm -rf data/s0059_1_2/[ND]_*.npy
for f in "65 1 3" "60 1 1" "61 1 4" "86 1 3" "69 2 4" "64 1 1"; do
 [ $(date +%H%M) -ge 1745 ] && break
 set -- $f; git fetch -q
 if for b in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin); do git ls-tree --name-only $b | grep "^CLAIMS" | while read c; do git show $b:$c; done; done 2>/dev/null | grep -qE "^$1, ?$2, ?$3,"; then echo "skip $f, claimed"; continue; fi
 until [ $(df --output=avail -BG . | tail -1 | tr -dc 0-9) -ge 16 ]; do sleep 20; done
 printf "$1,$2,$3,epoch2,$(date -u +%FT%TZ)\n" >> CLAIMS-LEAD.csv; bash /tmp/ci.sh "Lead claims S$1 $2-$3; second-epoch results" > /dev/null
 bash /tmp/ep3.sh $f; n=$(printf s%04d_%d_%d $1 $2 $3); rm -f data/$n/[ND]_*.npy; bash /tmp/ci.sh "Second epoch S$1 $2-$3" >/dev/null
done; echo CHAINEND
