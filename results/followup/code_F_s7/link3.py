"""Session F, T3 link: family orbits that pass through a candidate (ra, dec in one exposure) -> their places in the other
exposures; nearest single-night NSC objects / pixel sources there.  link3.py PEAK EXPOSURE RA DEC [el.json]"""
import sys, json, pickle, numpy as np, cloud as c, t8, fam3, predict3 as p3
from search import orbit, known
W = t8.W
def through(pk, expo, ra0, de0, el=t8.TNO8, tol=1.5, n=3000):
    nm, x, sec = c.PEAKS[pk]; T = t8.Track(sec, c.track(nm, x)[0]); S, P, rows = pickle.load(open(W + f'fam_{pk}.pkl', 'rb')); out = {}
    for b, s in S.items():
        r = next(q for q in rows if q['branch'] == b and q['exposure'].startswith(expo)); X = P[(b, r['exposure'][:17])]; cd = np.cos(np.radians(r['dec'])); d = np.hypot(X[:, 0] - (ra0 - r['ra']) * cd * 3600, X[:, 1] - (de0 - r['dec']) * 3600); near = d < 6
        if near.sum() < 3: print(b, 'no sample within 6 arcsec; nearest', d.min().round(1)); continue
        r7 = s['el']['r7'][near]; lo, hi = r7.min() - .01, r7.max() + .01; sR = 1 if b.endswith('R+') else -1; ob, jd = p3.site(r['mjd_mid']); keep = []
        for seed in range(6):
            q = T.sample(dict(el, r=(lo + hi) / 2), -1, sR, 'A', n=n, seed=20 + seed, box=dict(t8.BOX, r=(hi - lo) / 2)); ok = np.isfinite(q['chi']) & (q['chi'] - T.chi_lin < 9.21)
            O = orbit.Orbits(q['bary'][ok], q['jd'][ok], min(jd, q['jd'].min()) - 8, max(jd, q['jd'].max()) + 8, h=4.); ra, de = known.unit2sky(O.seen(jd, ob)[0]); m = np.hypot((ra - ra0) * cd, de - de0) * 3600 < tol
            keep.append((q['bary'][ok][m], q['jd'][ok][m], {k: v[ok][m] for k, v in q['el'].items()}))
        B = np.concatenate([k[0] for k in keep]); J = np.concatenate([k[1] for k in keep]); E = {k: np.concatenate([q[2][k] for q in keep]) for k in keep[0][2]}
        print(b, 'orbits through the candidate:', len(B), 'r7 %.3f to %.3f' % (E['r7'].min(), E['r7'].max()) if len(B) else '', flush=True)
        if len(B) >= 5: out[b] = dict(bary=B, jd=J, el=E)
    return out, rows
def places(o, rows):
    """median place and scatter of the selected orbits in each exposure"""
    res = []; seen = set(); mj = np.array([r['mjd_mid'] for r in rows]); O = orbit.Orbits(o['bary'], o['jd'], min(mj.min() + 2400000.5, o['jd'].min()) - 8, max(mj.max() + 2400000.5, o['jd'].max()) + 8, h=4.)
    for r in rows:
        k = r['exposure'][:17]
        if k in seen: continue
        seen.add(k); ob, jd = p3.site(r['mjd_mid']); ra, de = known.unit2sky(O.seen(jd, ob)[0]); a, d = float(np.median(ra)), float(np.median(de)); cd = np.cos(np.radians(d)); X = np.c_[(ra - a) * cd, de - d] * 3600; C = np.cov(X.T) + np.eye(2) * 0.25; w = np.sqrt(np.linalg.eigvalsh(C))
        res.append(dict(exposure=k, mjd_mid=r['mjd_mid'], filter=r['filter'], exptime=r['exptime'], ra=a, dec=d, cov=C.tolist(), axes=[float(w[1]), float(w[0])], X=X))
    return res
if __name__ == '__main__':
    pk, expo, ra0, de0 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); el = t8.TNO8
    if len(sys.argv) > 5: el = json.load(open(sys.argv[5])); el.pop('rr', None)
    out, rows = through(pk, expo, ra0, de0, el); R = {}
    for b, o in out.items():
        R[b] = places(o, rows)
        for q in R[b]: print(b, q['exposure'], round(q['mjd_mid'], 4), q['filter'], q['exptime'], 'RA %.5f Dec %.5f axes %.1f x %.1f arcsec' % (q['ra'], q['dec'], *q['axes']))
    pickle.dump((out, R), open(W + f'link_{pk}_{expo}.pkl', 'wb'))
