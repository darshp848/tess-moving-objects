export DRAWS=$S/g96/C39_pred.npz NCON=3
ONLY=20220110 python3 -u bundle.py C39 prep; ONLY=20220205 REFGAP=4 python3 -u bundle.py C39 prep
SKIP=20220106 GPLANT=21.7 TAG=c python3 -u bundle.py C39 sum
