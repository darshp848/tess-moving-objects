# Known answers for the wide screen. loose_run.sh (in the work folder with the lists; $PY, $Q_DL set). Joint fits: the object itself and the 40 other names closest to the curve.
K=$(dirname $(readlink -f $0)); i=0
[ -s loose_orb.json ] || $PY $K/known_loose.py unn.npz cmt.npz loose_pos.json loose_orb.json
$PY -c "import json; print('\n'.join(json.load(open('loose_orb.json'))))" > loose_names.txt
while read -r n; do i=$((i+1)); [ -s loose_w$i.json ] || $PY $K/wide.py loose_orb.json "$n" loose_pos.json loose_w$i.json 0 unn.npz cmt.npz > loose_w$i.txt
$PY -c "
import json, sys; (k, r), = json.load(open('loose_w$i.json')).items(); p = json.load(open('loose_pos.json'))[k]['packed']; A = sorted((x['sep'] / x['limit'], l, x['key']) for l, v in r['lists'].items() for x in v['kept'] if p not in x['key']); g = set(list(dict.fromkeys((l, n) for _, l, n in A))[:40])
for l, v in r['lists'].items(): v['kept'] = [x for x in v['kept'] if p in x['key'] or (l, x['key']) in g]
json.dump({k: r}, open('loose_f$i.json', 'w'))"
$PY $K/pairs.py loose_orb.json loose_f$i.json loose_p$i.json loose_pos.json . > loose_p$i.txt < /dev/null; done < loose_names.txt
$PY $K/loose_sum.py loose_pos.json loose_w?.json > loose_sum.txt; cat loose_sum.txt
