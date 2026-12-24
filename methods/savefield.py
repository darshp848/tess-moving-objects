"""Save the peak list of a cleaned and searched field in the format linkall.py reads. python -m methods.savefield DIR MODE"""
import search, json, sys
from pathlib import Path
from search import report, stack
d, mode = Path(sys.argv[1]), sys.argv[2]; F = stack.Field(d, mode) if (d / f'N_{mode}.npy').exists() else None; m = F.meta
o = dict(sector=m['sector'], cam=m['cam'], ccd=m['ccd'], mode=mode, tref=F.tref, peaks={})
for n, s in (('fwd', 1), ('rev', -1)): o['peaks'][n] = [h for h in report.localise(F, report.dedupe(F, json.load(open(d / f'peaks_{mode}_{n}.json')), s, 6.0), s) if h['good'] and h['z'] >= 6.2]
f = f"methods/fields/s{m['sector']:04}_{m['cam']}_{m['ccd']}_{mode}.json"; json.dump(o, open(f, 'w'), default=float); print(f, {n: {t: sum(h['z'] >= t for h in v) for t in (6.5, 7, 7.5)} for n, v in o['peaks'].items()})
