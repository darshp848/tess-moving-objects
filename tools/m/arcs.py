"""Arc and oppositions (MPCORB) of every object in the known lists of my fields -> tools/m/arcs.json   python tools/m/arcs.py"""
import glob, gzip, json, os
from pathlib import Path
R = Path(__file__).resolve().parents[2]; N = {o['name'] for f in glob.glob(str(R / 'results/part-b/s0*.json')) for o in json.load(open(f)).get('known_in_range', [])}; A = {}
for L in gzip.open(os.environ.get('TESS_KNOWN_CACHE', '/home/user/tess_cache/known') + '/MPCORB.DAT.gz', 'rt', errors='replace'):
    n = L[166:194].strip() if len(L) > 195 else ''
    if n in N: A[n] = [int(L[123:126].strip() or 1), L[127:136].strip()]
json.dump(dict(sorted(A.items())), open(R / 'tools/m/arcs.json', 'w'), indent=0); print(len(N), 'names,', len(A), 'in MPCORB; one opposition:', {k: v[1] for k, v in A.items() if v[0] == 1})
