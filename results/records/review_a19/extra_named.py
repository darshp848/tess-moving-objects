"""Outside reviewer, A19 step 1b, short form of extra.py: only the dates the session named (12 Mar 2018, 26 Jan, 23 Feb, 6 Jun 2019), one request at a time; started because extra.py was slow. DECam exposures the session did not use. My orbit C (orb_a19.json: my DECam places + three TESS peaks) gives the place.
Listing of the Legacy Surveys viewer at the orbit place on the dates the session named (12 Mar 2018, 26 Jan, 23 Feb, 6 Jun 2019) and every 2 days in
November to May of 2017 to 2023; exposures within 1.2 days of a sample are measured at the orbit place for their own time. extra.py x DE440s.bsp"""
import sys, json, numpy as np, os
import own_orbit as oo, cut
from astropy.time import Time
from concurrent.futures import ThreadPoolExecutor
oo.EP = 2458530.5; CTIO = (-70.8065, -30.1697, 2207.)
O = json.load(open('orb_a19.json'))['C']; xC = np.array(O['state']); cC = np.array(O['cov'])
used = {l.split()[0] for l in open('claimed_places.txt') if l[0] != '#'}
mj = [58189.26, 58509.34, 58537.21, 58640.96]
mj += [58189.28, 58537.24]
mj = sorted(mj); ob = [oo.earth_site(m, CTIO) for m in mj]; S = oo.sky(xC, [(float(a), b) for a, b in ob]); print('samples', len(mj), flush=True)
def lst(a):
    m, s = a
    try: return [e for e in cut.listing(float(s[0]), float(s[1])) if abs(e['mjd'] - m) < 1.2]
    except Exception as e: return []
with ThreadPoolExecutor(1) as ex: LL = list(ex.map(lst, zip(mj, S)))
E = {}
for L in LL:
    for e in L: E.setdefault(e['name'], e)
E = {k: v for k, v in E.items() if k not in used}; print('exposures near the path, not among the four used:', len(E), sorted(E), flush=True)
names = sorted(E); ob = [oo.earth_site(E[n]['mjd'] + E[n]['exptime'] / 172800, CTIO) for n in names]; P = oo.predict(xC, cC, [(float(a), b) for a, b in ob], n=100) if names else []
yy, xx = np.indices((91, 91)); far = np.hypot(xx - 45, yy - 45) > 10; out = []
def one(a):
    n, p = a; ra, dec = float(p[0]), float(p[1]); L = cut.listing(ra, dec, n); me = [e for e in L if e['name'] == n and 60 < e['x'] < 1988 and 60 < e['y'] < 4036]
    if not me: return dict(image=n, status='place not on a CCD of this exposure', pred=[ra, dec], sig=[p[2], p[3]])
    lay, cat = cut.stars(ra, dec); r = cut.measure(me[0], ra, dec, cat, 'named_' + n); r['pred'] = [ra, dec]; r['sig'] = [float(p[2]), float(p[3])]; r['image'] = n; r['cat3'] = [(c[5], round(np.hypot((c[0] - ra) * np.cos(np.radians(dec)), c[1] - dec) * 3600, 1)) for c in cat if np.hypot((c[0] - ra) * np.cos(np.radians(dec)), c[1] - dec) * 3600 < 3]
    if r.get('status') == 'ok':
        m = np.load('cut/named_%s.npz' % n)['sn']; k = 1.4826 * np.median(np.abs(m[far] - np.median(m[far]))); r['sn_local_at_place'] = float(m[45, 45] / k)
        print('%s %s %s %ss fwhm %.2f | orbit place %.5f %+.5f (1 sigma %.1f x %.1f arcsec) | S/N at the place %.1f | best within 1.5 arcsec: S/N %.1f at dE %+.2f dN %+.2f, mag %s | depth5 %s | tie n %d | bad %.2f | shape %.2f | control>=5: %.3f | catalogue within 3 arcsec %s' % (n, r['id'], r['filt'], r['exptime'], r['fwhm_arcsec'], ra, dec, p[2], p[3], r['sn_local_at_place'], r.get('sn', np.nan), r.get('dE', np.nan), r.get('dN', np.nan), r.get('mag') and round(r['mag'], 2), r.get('depth5') and round(r['depth5'], 2), r['n_tie'], r['bad_frac'], r.get('peak_ratio_2sg', np.nan), r.get('control_frac_ge_5', np.nan), r['cat3']), flush=True)
    else: print(n, r, flush=True)
    return r
with ThreadPoolExecutor(1) as ex: out = list(ex.map(one, zip(names, P)))
json.dump(out, open('extra_named.json', 'w'), indent=1)
