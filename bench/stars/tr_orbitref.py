"""TESSreduce's option orbit_ref=True (median image of each orbit taken off), applied to its finished difference images: the package runs it as the last step too.
Usage: tr_orbitref.py FIELD_DIR IN_DIR OUT_DIR"""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import data
from tessreduce.helpers import orbit_ref_subtract
F = data.Field(sys.argv[1]); I, O = map(Path, sys.argv[2:4]); O.mkdir(parents=True, exist_ok=True)
for f in sorted(I.glob('r_????_????.npy')):
    R, seg, _ = orbit_ref_subtract(np.load(f), F.t3 + 56999.5, sector=F.sec, camera=F.cam, vector_path='/opt/b/stars/vec'); np.save(O / f.name, R.astype('f4'))
print('orbits', dict(zip(*np.unique(seg, return_counts=True))))
