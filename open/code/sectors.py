"""TESS sectors within NEAR sectors of the peak's own whose chips hold part of the cloud (lists only). sectors.py NEAR OUT.json"""
import sys, json, numpy as np, cloud
from multiprocessing import Pool
from search import orbit, known
NEAR = int(sys.argv[1])
def run(no):
    C = cloud.Cloud(no, n=1500, span=40); s0 = C.o['sector']; D = known.sector_days(); L = [s for s in range(s0 - NEAR, s0 + NEAR + 1) if s != s0 and s in D]
    try: return no, orbit.predict(C.S, sectors=L, V=C.o['V'] or 22., min_frac=.03, log=lambda *a, **k: None)
    except Exception as e: return no, repr(e)[:200]
if __name__ == '__main__':
    known.sector_days(); known.mids(); known.eph()
    with Pool(4) as p: R = dict(p.imap(run, list(cloud.tracks())))
    json.dump(R, open(sys.argv[2], 'w'), indent=0)
    for k, v in R.items(): print(k, cloud.tracks()[k]['name'], v if isinstance(v, str) else [(r['sector'], r['cam'], r['ccd'], r['frac'], r['x'], r['y'], r['rate'][1], r['V'][1]) for r in v])
