"""Outside reviewer, A24 step 2. Own n-body fit (own_orbit.py of review_n1: Sun + 8 planets, DE440s, DOP853; no search/orbit.py)
to MY DECam places only (cut.json, Gaia-tied). No TESS in the fit. Then: leave one night out; TESS peak pixels predicted.
Start value: the claimed state (start only). orb_a24.py x DE440s.bsp"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects')
import own_orbit as oo
from astropy.time import Time
oo.EP = 2458339.5; CTIO = (-70.8065, -30.1697, 2207.)
C = [r for r in json.load(open('cut.json')) if r.get('status') == 'ok' and 'ra' in r]
ERR = 0.12
D = []; L = []
for r in sorted(C, key=lambda r: r['mjd_mid']):
    jd, g = oo.earth_site(r['mjd_mid'], CTIO); D.append((float(jd), g, r['ra'], r['dec'], ERR)); L.append(r['image'] + ' ' + r['filt'])
night = [int(d[0] - 0.2) for d in D]; nights = sorted(set(night)); print('places', len(D), 'nights', len(nights))
x0 = np.array([10.900838692678109, -8.246843884720622, -12.346616955573294, 0.0025892971670033503, 0.002217879540110374, 0.00267541607306252])
out = {}
xA, cA, fA = oo.fit(x0, D); EA = oo.show('A: all my DECam places, no TESS (error %.2f arcsec each)' % ERR, xA, cA, fA, D, L); out['A'] = dict(state=xA.tolist(), cov=cA.tolist(), chi2=float(fA @ fA), n=len(fA), elements=EA, rms_arcsec=float(np.sqrt(np.mean((fA * ERR) ** 2))))
print('  rms residual %.3f arcsec per coordinate' % out['A']['rms_arcsec'])
# start far from the claim: same fit from a perturbed start (position 0.05 au, velocity 2e-5 au/day off)
xP, cP, fP = oo.fit(x0 + np.r_[0.05, -0.05, 0.05, 2e-5, -2e-5, 2e-5], D); print('  perturbed start: chi2 %.2f, state shift from A %s' % (fP @ fP, np.array2string(xP - xA, precision=3)))
# leave one night out
print('--- B: leave one night out, predict it'); out['B'] = []
for n in nights:
    keep = [d for d, k in zip(D, night) if k != n]; lv = [(d, l) for d, k, l in zip(D, night, L) if k == n]; x, c, f = oo.fit(xA, keep); pr = oo.predict(x, c, [(d[0], d[1]) for d, _ in lv])
    for (d, l), p in zip(lv, pr):
        dE, dN = oo.off(d[2], d[3], p[0], p[1]); print('   %-22s left out: measured - predicted %+6.2f E %+6.2f N arcsec; orbit 1 sigma %.2f x %.2f arcsec; chi2 of the rest %.1f for %d' % (l, dE, dN, p[2], p[3], f @ f, len(f) - 6)); out['B'].append(dict(image=l, dE=dE, dN=dN, sig=[p[2], p[3]], chi2_rest=float(f @ f)))
# fit of 2014-2017 only predicts 2018-2023, and the reverse
for nm, sel in (('2014-2017 only -> later', lambda j: j < 2458200), ('2018-2023 only -> earlier', lambda j: j > 2458200), ('first 3 nights (2014, 2015, 2016) -> rest', lambda j: j < 2457700)):
    keep = [d for d in D if sel(d[0])]; lv = [(d, l) for d, l in zip(D, L) if not sel(d[0])]
    if len({int(d[0]-.2) for d in keep}) < 3: continue
    x, c, f = oo.fit(xA, keep); pr = oo.predict(x, c, [(d[0], d[1]) for d, _ in lv]); print('--- C: fit %s: chi2 %.1f for %d' % (nm, f @ f, len(f) - 6)); out.setdefault('C', {})[nm] = []
    for (d, l), p in zip(lv, pr): dE, dN = oo.off(d[2], d[3], p[0], p[1]); print('   %-22s measured - predicted %+7.2f E %+7.2f N; 1 sigma %.2f x %.2f PA %.0f' % (l, dE, dN, p[2], p[3], p[4])); out['C'][nm].append(dict(image=l, dE=dE, dN=dN, sig=[p[2], p[3]]))
# TESS: ground-only orbit A at the three peaks. Repo geometry helpers only (headers, TESS place, pixel map).
from search import known
PEAK = {1: (1, 1, 1338.5, 470.8, 9.0), 28: (1, 2, 126.7, 1046.1, 8.1), 69: (1, 4, 1066.2, 1675.2, 8.8)}; out['TESS'] = {}
print('--- D: ground-only orbit A at the TESS peaks (pixels, 0-based trimmed, as known.sky2pix)')
for s, (cam, ccd, px, py, z) in PEAK.items():
    try:
        h = known.field(s, cam, ccd); w = known.wcs_of(h); ob = known.tess(s); ref = known.mids()[s] - 2457000; res = {}
        for nm, t in (('first', h['t0']), ('ref', ref), ('last', h['t1'])):
            o = np.asarray(ob(t)).ravel()[:3]; jd = t + 2457000; sk = oo.sky(xA, [(jd, o)])[0]; x, y = known.sky2pix(w, sk[0], sk[1]); res[nm] = (float(x[0]), float(y[0]), float(sk[0]), float(sk[1]), float(sk[2]))
        X = np.random.default_rng(1).multivariate_normal(xA, cA, 100); o = np.asarray(ob(ref)).ravel()[:3]; S = np.array([oo.sky(v, [(ref + 2457000, o)])[0] for v in X]); sx, sy = known.sky2pix(w, S[:, 0], S[:, 1])
        print('   S%d %d-%d peak (%.1f, %.1f) z %.1f | orbit A at reference time BTJD %.1f: (%.2f, %.2f), orbit scatter %.3f x %.3f px; peak - orbit: %+.2f, %+.2f px | at first frame (%.1f, %.1f), last (%.1f, %.1f); delta %.2f au' % (s, cam, ccd, px, py, z, ref, res['ref'][0], res['ref'][1], np.std(sx), np.std(sy), px - res['ref'][0], py - res['ref'][1], *res['first'][:2], *res['last'][:2], res['ref'][4]))
        out['TESS'][s] = dict(peak=[px, py], pred=res, diff=[px - res['ref'][0], py - res['ref'][1]], scatter=[float(np.std(sx)), float(np.std(sy))])
    except Exception as e: print('   S%d failed: %s %s' % (s, type(e).__name__, str(e)[:200]))
json.dump(out, open('orb_a24.json', 'w'), indent=1)
