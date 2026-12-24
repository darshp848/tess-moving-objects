"""DECam exposures (names only) whose field holds the predicted place: NSC DR2 exposure table by TAP, and the Data Lab SIA list for the same nights is left to later.
declist.py ORBIT day0 day1"""
import run, sys, pickle, csv, io, json, requests, numpy as np
from zs import D0, f
h, S = pickle.load(open(D0 / sys.argv[1], 'rb')); lo, hi = float(sys.argv[2]), float(sys.argv[3]); C = f.Cloud(S, 400, lo - 30, hi + 30, h=8.); m0 = C.T0 - 2400000.5
def tap(q):
    for k in range(4):
        try:
            t = requests.get('https://datalab.noirlab.edu/tap/sync', params=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q, MAXREC=200000), timeout=(10, 110)).text
            if not t.lstrip().startswith('<'): return list(csv.DictReader(io.StringIO(t)))
            print(t[-300:])
        except requests.RequestException as e: print(type(e).__name__)
    return []
P = [C.middle(m0 + x) for x in np.arange(lo, hi, 20.)]; r = [p[0] for p in P]; d = [p[1] for p in P]; print('path box', min(r), max(r), min(d), max(d))
R = tap(f"SELECT exposure,mjd,filter,exptime,ra,dec,depth95 FROM nsc_dr2.exposure WHERE mjd BETWEEN {m0+lo:.2f} AND {m0+hi:.2f} AND ra BETWEEN {min(r)-1.6:.3f} AND {max(r)+1.6:.3f} AND dec BETWEEN {min(d)-1.4:.3f} AND {max(d)+1.4:.3f}"); print('exposures in the box', len(R)); out = []
for q in R:
    t = float(q['mjd']) + float(q['exptime']) / 2 / 86400; ra, de, L, W = C.middle(t, 'decam'); s = np.hypot((float(q['ra']) - ra) * np.cos(np.radians(de)), float(q['dec']) - de)
    if s < 1.1 + L / 120: out.append(dict(exposure=q['exposure'], day=round(t - m0, 3), t=t, filt=q['filter'], exptime=float(q['exptime']), depth95=q['depth95'], sep=round(float(s), 3), ra=ra, de=de, L=round(L, 2), W=round(W, 2)))
for o in sorted(out, key=lambda o: o['day']): print(*o.values())
json.dump(out, open(D0 / 'declist.json', 'w'))
