# all comparisons again with the new orbit
cd $S/known/code; export NUMBA_NUM_THREADS=1; N=$S/known/o_new.json; P=$S/known/pos_new.json; W=$S/known/work
sed "s#O+'o.json'#O+'o_new.json'#" hz.py > hz_n.py; POS=pos_new.json HZ=hz_new.json $PY hz_n.py | tail -1
$PY all_orbits.py $N $P $W/hz_new.json $W/all_new.json
cd $W; $PY ../code/itf_a36.py $N $P g.json itf.npz itfn_new.json
$PY ../code/screen_pos.py $N pos_new_lists.json 100 unn.npz cmt.npz sift.npz rubin.npz giorgi.npz sky.npz circ.npz
$PY ../code/screen_orb.py $N orb_new.json 100 mpc; $PY ../code/screen_orb.py $N orb_newj.json 100 jpl.csv; $PY ../code/screen_orb.py $N orb_newg.json 100 gio_orb.csv
$PY ../code/plant_lists.py $N plant_new.json sift.npz giorgi.npz sky.npz
echo FINALDONE
