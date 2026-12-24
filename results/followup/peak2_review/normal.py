"""Normal points from ZTF stacks per season (all images: N1, N2, U). Offsets are measured against orbit B."""
import json, numpy as np, orb, ztf_stack as Z
from scipy.optimize import least_squares
E, N = Z.E, Z.N
def centroid(S):
    sn = S['A'] / np.sqrt(np.maximum(S['B'], 1e-30)); rr = np.hypot(E, N); j = np.argmax(np.where(rr <= 2.0, sn, -9)); e0, n0 = E.flat[j], N.flat[j]
    m = np.hypot(E - e0, N - n0) <= 3.0
    def r(p): return (p[0] * np.exp(-((E[m] - p[1])**2 + (N[m] - p[2])**2) / 2 / p[3]**2) + p[4] - sn[m])
    q = least_squares(r, [sn.flat[j], e0, n0, 1.3, 0.], bounds=([0, e0 - 1.5, n0 - 1.5, 0.6, -3], [100, e0 + 1.5, n0 + 1.5, 3., 3]))
    return q.x
def season_points(rows, split=True, nboot=60, seed=1):
    rng = np.random.default_rng(seed); out = []
    seasons = sorted({int((x['jd'] - 2458300) // 365.25) for x in rows})
    for s in seasons:
        rs = [x for x in rows if int((x['jd'] - 2458300) // 365.25) == s and Z.load(x) is not None]
        if len(rs) < 10: continue
        parts = [rs]
        if split and len(rs) >= 40:
            tm = np.median([x['jd'] for x in rs]); parts = [[x for x in rs if x['jd'] < tm], [x for x in rs if x['jd'] >= tm]]
        for pr in parts:
            S = Z.stack(pr); p = centroid(S); c0 = len(Z.G) // 2
            w = np.array([(Z.load(x)[1][c0, c0]) * (Z.KG**2 if x['filtercode'] == 'zg' else 1) for x in pr]); t = float(np.sum(w * np.array([x['jd'] for x in pr])) / w.sum())
            bs = []
            for _ in range(nboot):
                k = rng.integers(0, len(pr), len(pr)); q = centroid(Z.stack([pr[i] for i in k])); bs.append(q[1:3])
            bs = np.array(bs); sd = 1.4826 * np.median(np.abs(bs - np.median(bs, 0)), 0)
            out.append(dict(season=2018 + s, jd=t, n=len(pr), sn=float(p[0]), dE=float(p[1]), dN=float(p[2]), width=float(p[3]), sE=float(sd[0]), sN=float(sd[1]), t1=min(x['jd'] for x in pr), t2=max(x['jd'] for x in pr)))
            print(json.dumps(out[-1]), flush=True)
    return out
if __name__ == '__main__':
    R = json.load(open('ztf_sel.json')); out = season_points(R)
    B = json.load(open('orbitB.json')); f = orb.integrate(np.array(B['state']), B['epoch_jd_tdb'], 2458150., 2461500.)
    for o in out:
        ra, de, _ = orb.radec(f, [o['jd']], 'I41'); o['ra'] = float(ra[0] + o['dE'] / 3600 / np.cos(np.radians(de[0]))); o['dec'] = float(de[0] + o['dN'] / 3600)
    json.dump(out, open('normal_points.json', 'w'), indent=1)
