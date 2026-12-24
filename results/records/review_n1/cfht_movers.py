"""Reviewer, step 1c. How many moving sources of any rate are in the CFHT r cutouts (4 arcmin radius)?
A mover: detected (S/N >= 6) in frame 1 and frame 5 of a night, no source within 0.7 arcsec at either sky place in any
frame of the other night, no Legacy DR10 source within 1 arcsec, straight-line motion up to 2000 arcsec/day,
and found within 0.35 arcsec of the line in at least 2 of the 3 middle frames. cfht_movers.py CAT.pkl LEGACY.fits"""
import sys, numpy as np, json
from scipy.spatial import cKDTree
from cfht_obj import P, CL, RATE, tan
from astropy.table import Table
t = Table.read(sys.argv[2]); LSXY = np.c_[tan(np.array(t['ra'], float), np.array(t['dec'], float))]; LT = cKDTree(LSXY)
def dets(k, sn=6):
    fr = P[k]; X = []; S = []
    for e in fr['E']:
        m = (e['ap'] / e['ae'] >= sn) & (e['flag'] < 8) & np.isfinite(e['sky']).all(1) & (e['r50'] > 1.0); X.append(e['sky'][m]); S.append((e['ap'] / e['ae'])[m])
    return np.vstack(X), np.concatenate(S)
out = {}
for night in (13, 14):
    ids = sorted(k for k, v in P.items() if v['band'] == 'r' and int(v['mjd']) == 55165 + night); oth = sorted(k for k, v in P.items() if v['band'] == 'r' and int(v['mjd']) == 55165 + 27 - night)
    OT = cKDTree(np.vstack([dets(k, 4)[0] for k in oth])); D = [dets(k) for k in ids]; T = [P[k]['mjd'] for k in ids]
    def free(X): return (OT.query(X)[0] > 0.7) & (LT.query(X)[0] > 1.0)
    A = D[0][0][free(D[0][0])]; B = D[4][0][free(D[4][0])]; dt = T[4] - T[0]; found = []
    print(f'{night} Dec: detections S/N>=6 frame 1: {len(D[0][0])}, not static: {len(A)}; frame 5: {len(D[4][0])}, not static: {len(B)}')
    TB = cKDTree(B)
    for a in A:
        for j in TB.query_ball_point(a, 2000 * dt):
            v = (B[j] - a) / dt; n = 0
            for i in (1, 2, 3):
                p = a + v * (T[i] - T[0]); n += cKDTree(D[i][0]).query(p)[0] < 0.35
            if n >= 2: found.append(dict(xi=float(a[0]), eta=float(a[1]), rate_E=float(v[0]), rate_N=float(v[1]), middle=int(n)))
    ra, de, t0 = CL[night]; p0 = np.array(tan(ra, de))
    for f in found: f['from_claim_arcsec'] = float(np.hypot(f['xi'] - p0[0] - RATE[0] * (T[0] - t0), f['eta'] - p0[1] - RATE[1] * (T[0] - t0)))
    out[night] = found; print(f'  movers: {len(found)}')
    for f in found: print('   xi %+7.1f eta %+7.1f  rate %+8.1f %+8.1f arcsec/day  middle frames %d  distance from claimed place %.1f arcsec' % (f['xi'], f['eta'], f['rate_E'], f['rate_N'], f['middle'], f['from_claim_arcsec']))
json.dump(out, open('cfht_movers.json', 'w'), indent=1)
