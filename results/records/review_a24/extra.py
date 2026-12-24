"""Outside reviewer, A24 step 2b. The exposures that the session listed at 17:15 UTC (rule_list.txt, from m_pairA_rules.txt) but that are NOT among
its 14 measured places. My ground-only orbit A gives the place (error under 0.2 arcsec); is the source there? A real object must show where the image is deep enough.
extra.py x DE440s.bsp"""
import sys, json, numpy as np, os
sys.argv_keep = sys.argv
import own_orbit as oo, cut
from scipy.ndimage import gaussian_filter
oo.EP = 2458339.5; CTIO = (-70.8065, -30.1697, 2207.)
xA = np.array(json.load(open('orb_a24.json'))['A']['state']) if os.path.exists('orb_a24.json') else np.array([1.090083202188e+01, -8.246837383124e+00, -1.234660986859e+01, 2.589295308681e-03, 2.217878274343e-03, 2.675412020448e-03])
done = {l.split()[0] for l in open('claimed_places.txt') if l[0] != '#'}
R = [l.split() for l in open('rule_list.txt')]; R = [r for r in R if r[0] not in done]; print('listed exposures not among the 14:', len(R), flush=True)
from concurrent.futures import ThreadPoolExecutor
def first(r):
    name, exp, ra, dec = r[0], r[1], float(r[3]), float(r[4]); L = cut.listing(ra, dec, name); me = [e for e in L if e['name'] == name]
    if not me: return dict(image=name, status='not in listing')
    Lc = cut.load(me[0])
    if Lc is None: return dict(image=name, status='no image')
    return dict(image=name, status='ok', e=me[0], hd=Lc[2], ra0=ra, dec0=dec)
with ThreadPoolExecutor(3) as ex: F = list(ex.map(first, R))
ok = [f for f in F if f['status'] == 'ok']; ob = [oo.earth_site(float(f['hd']['MJD-OBS']) + float(f['hd']['EXPTIME']) / 172800, CTIO) for f in ok]; S = oo.sky(xA, [(float(a), b) for a, b in ob]); out = []
yy, xx = np.indices((91, 91)); far = np.hypot(xx - 45, yy - 45) > 10
for f, s in zip(ok, S):
    ra, dec = float(s[0]), float(s[1]); lay, cat = cut.stars(ra, dec); r = cut.measure(f['e'], ra, dec, cat, 'extra_' + f['image']); r['pred'] = [ra, dec]; r['image'] = f['image']
    if r.get('status') == 'ok':
        m = np.load('cut/extra_%s.npz' % f['image'])['sn']; k = 1.4826 * np.median(np.abs(m[far] - np.median(m[far]))); r['sn_local_at_place'] = float(m[45, 45] / k); r['sn_local_max_0.5arcsec'] = float(m[43:48, 43:48].max() / k); j = np.unravel_index(np.argmax(m[43:48, 43:48]), (5, 5)); r['peak_offset_arcsec'] = [float((j[1] - 2) * 0.263), float((j[0] - 2) * 0.263)]
        print('%s %s %s %ss fwhm %.2f | S/N at my orbit place %.1f, max within 0.5 arcsec %.1f (local noise) | centroid in 1.5 arcsec: S/N %.1f dE %+.2f dN %+.2f mag %s | depth5 %s | tie n %d | bad %.2f | DR10 sources within 3 arcsec %s' % (f['image'], r['id'], r['filt'], r['exptime'], r['fwhm_arcsec'], r['sn_local_at_place'], r['sn_local_max_0.5arcsec'], r.get('sn', np.nan), r.get('dE', np.nan), r.get('dN', np.nan), r.get('mag') and round(r['mag'], 2), r.get('depth5') and round(r['depth5'], 2), r['n_tie'], r['bad_frac'], [(c[5], round(np.hypot((c[0] - ra) * np.cos(np.radians(dec)), c[1] - dec) * 3600, 1)) for c in cat if np.hypot((c[0] - ra) * np.cos(np.radians(dec)), c[1] - dec) * 3600 < 3]), flush=True)
    else: print(f['image'], r, flush=True)
    out.append(r)
for f in F:
    if f['status'] != 'ok': print(f, flush=True); out.append(f)
json.dump(out, open('extra.json', 'w'), indent=1)
