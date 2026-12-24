"""For each DECam exposure of declist.json: at which share of the allowed orbits it has a CCD (Legacy Surveys viewer lists at places spread over the orbits). Names only."""
import run, json, pickle, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); X = [x for x in json.load(open(D0 / 'declist.json')) if x['day'] > -1000]; lo = min(x['day'] for x in X); C = f.Cloud(S, 400, lo - 30, 10, h=4.); jobs = []
for x in X:
    U = C.at(x['t'], 'decam'); E, N = f.offsets(U, x['ra'], x['de']); o = np.argsort(E + 0 * N)
    for q in (.03, .25, .5, .75, .97): k = o[int(q * len(o))]; jobs.append((x['exposure'], q, x['ra'] + E[k] / 3600 / np.cos(np.radians(x['de'])), x['de'] + N[k] / 3600))
def one(j):
    r = {}
    for lay in ('ls-dr10', 'ls-dr9'):
        try: r[lay] = [c for c, ref in f.legacy_at(j[2], j[3], lay) if ref == j[0][:17]]
        except Exception as e: r[lay] = str(e)[:30]
    return j, r
with ThreadPoolExecutor(4) as p:
    for j, r in p.map(one, jobs): print(j[0], j[1], round(j[2], 5), round(j[3], 5), r, flush=True)
