"""Observations of today for distant unnumbered objects that the file of unnumbered objects lacks (its last observation is of April 2026), or that were seen after it, if their own orbit puts them within 10 deg of one of ours at the first, middle or last date. new_obs.py UNN.npz OURS.json OUT.txt ; one name a request, three at a time."""
import sys, gzip, json, time, requests, numpy as np, core, screen_orb as so
from screen_pos import prep, T0, DAYS; from concurrent.futures import ThreadPoolExecutor
z = np.load(sys.argv[1]); K = {k.strip().decode() for k in np.unique(np.ascontiguousarray(z['key'][z['s']]).view('S12').ravel()).tolist()}; W = set()
for l in gzip.open(core.DL / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 202 or len(l[:7].strip()) != 7: continue
    try: e, a = float(l[70:79]), float(l[92:103])
    except ValueError: continue
    if (a > 5.5 or a * (1 - e) > 4.5) and (l[:7] not in K or l[194:202] > '20260401'): W.add(l[166:194].strip())
L = [l for l in so.mpc() if l[0] in W and l[11] == 'far']; V = np.array([l[1:10] for l in L], float); q, e, i, om, w, tp, ep, a, b = V.T; a = np.where(np.isfinite(a), a, 2461200.5); T = np.stack([a, (a + b) / 2, b], 1); OB = core.earth(T.ravel()).T.reshape(3, *T.shape).transpose(1, 2, 0) if False else np.stack([core.earth(T[:, m]) for m in range(3)], 1); U, _ = so.places(q, e, *map(np.radians, (i, om, w)), tp, ep, T, OB, so.Q, core.P, core.MASS, core.TG); near = np.zeros(len(L), bool)
for o in json.load(open(sys.argv[2])).values(): D = prep(o)[2]; k = ((T - T0) / 2).astype(int); near |= (np.degrees(np.arccos(np.clip((D[k] * U).sum(2), -1, 1))) < 10).any(1)
N = [L[j][0] for j in np.flatnonzero(near)]; print(len(W), 'not covered by the file,', len(L), 'with orbit,', len(N), 'within 10 deg', flush=True)
def one(n):
    for k in range(5):
        try: r = requests.get('https://data.minorplanetcenter.net/api/get-obs', json={'desigs': [n], 'output_format': ['OBS80']}, headers={'User-Agent': 'research-client'}, timeout=60); r.raise_for_status(); time.sleep(.3); return n, r.json()[0].get('OBS80') or ''
        except Exception as x: time.sleep(15 * (k + 1))
    return n, None
t0 = time.time(); empty = []; c = 0
with open(sys.argv[3], 'w') as f, ThreadPoolExecutor(3) as p:
    for n, s in p.map(one, N):
        c += 1
        if s: f.write(s.rstrip('\n') + '\n')
        else: empty.append(n)
        if c % 100 == 0: print(c, round(time.time() - t0), 's', flush=True)
print('asked', len(N), 'without an answer or empty', empty)
