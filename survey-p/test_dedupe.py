"""runfield.dedupe against report.dedupe on real raw peaks of a loaded field: python survey-p/test_dedupe.py DIR MODE [max per tile]"""
import sys, json; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import runfield, time
from search.stack import Field
F = Field(sys.argv[1], sys.argv[2]); m = int(sys.argv[3]) if len(sys.argv) > 3 else 40
for n, s in (('fwd', 1), ('rev', -1)):
    P = json.load(open(f'{sys.argv[1]}/peaks_{sys.argv[2]}_{n}.json')); P = {k: dict(v, hits=v['hits'][:m]) for k, v in P.items()}; t = time.time(); a = runfield.old_dedupe(F, P, s, 6.); t1 = time.time(); b = runfield.dedupe(F, P, s, 6.); print(n, sum(len(v['hits']) for v in P.values()), 'raw,', len(a), 'kept, equal:', a == b, f'{t1-t:.1f} s and {time.time()-t1:.1f} s')
