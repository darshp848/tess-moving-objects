cd $S/known/work; K=$S/known/code; export NUMBA_NUM_THREADS=1
mkdir -p $Q_DL/sift/x $Q_DL/sift/y; tar xzf $Q_DL/sift/2611.14330.tgz -C $Q_DL/sift/x --no-same-owner; tar xzf $Q_DL/sift/2611.38833.tgz -C $Q_DL/sift/y --no-same-owner
$PY $K/obs80.py $Q_DL/mpc/itf.txt.gz itf.npz 9500000 --sort; date -u
$PY $K/pub80.py sift.npz sift; $PY $K/pub80.py giorgi.npz giorgi; $PY $K/giorgi_orb.py $Q_DL/giorgi/Table_S1_catalogue.csv gio_orb.csv
$PY $K/jpl_list.py jpl.csv; $PY $K/skydex.py $Q_DL/skydex sky_pos.csv sky_orb.csv; $PY $K/pub80.py sky.npz sky_pos.csv
echo LISTSDONE; date -u
