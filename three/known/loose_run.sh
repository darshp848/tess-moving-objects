# Known answers for the wide screen. loose_run.sh (in the work folder with the lists; $PY, $Q_DL set)
K=$(dirname $(readlink -f $0)); i=0
$PY $K/known_loose.py unn.npz cmt.npz loose_pos.json loose_orb.json
$PY -c "import json; print('\n'.join(json.load(open('loose_orb.json'))))" | while read -r n; do i=$((i+1)); $PY $K/wide.py loose_orb.json "$n" loose_pos.json loose_w$i.json 0 unn.npz cmt.npz | cut -c1-200; $PY $K/pairs.py loose_orb.json loose_w$i.json loose_p$i.json loose_pos.json . | head -3 | cut -c1-300; done
$PY $K/loose_sum.py loose_pos.json loose_w*.json > loose_sum.txt; cat loose_sum.txt
