"""Control: known asteroids (JPL sb_ident places at the mid time) found by the same code in the same exposure."""
import sys, json, re, numpy as np, ident, im, srch, pa, orb
KEY = sys.argv[1]; t = [v for v in pa.TG.values() if v['key'] == KEY][0]; NAMES = sys.argv[2].split(',')
import requests, time
def hz(n, jd):
    q = dict(format='json', OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", CSV_FORMAT="'YES'", COMMAND=f"'{n}'", EPHEM_TYPE="'OBSERVER'", CENTER="'W84@399'", QUANTITIES="'1,9,36'", TLIST=f"'{jd:.6f}'", ANG_FORMAT="'DEG'", EXTRA_PREC="'YES'")
    for k in range(5):
        try: s = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60, headers={'User-Agent': 'python-requests'}).json()['result']; return s.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')
        except Exception as e: time.sleep(4 * (k + 1))
for n in NAMES:
    v = hz(n, t['jd'])
    if not v: print(n, 'no ephemeris'); continue
    ra, dec, V = float(v[3]), float(v[4]), v[5]; L = [x for l in ('ls-dr10', 'ls-dr11') for x in im.listing(ra, dec, l) if x['key'] == KEY]; print(n, 'JPL RA %.6f Dec %.6f V %s 3-sigma errors %s' % (ra, dec, V, v[7:9]), 'CCDs', sorted({x['ccd'] for x in L}), flush=True)
    if not L: continue
    x = L[0]; c = srch.Cut(x['lay'], x['id'], ra, dec, 120., True); cat = srch.catalog(ra, dec, 140.); c.calib(cat, x['filt']); c.meta = x; i, j = c.peaks(5.); r, d = c.sky(i, j); r = r - c.off[0] / 3600 / np.cos(np.radians(dec)); d = d - c.off[1] / 3600; e = (r - ra) * np.cos(np.radians(dec)) * 3600; m = (d - dec) * 3600; o = np.argsort(np.hypot(e, m))[:2]
    for k in o: g = c.gfit(i[k], j[k]); near = np.hypot((cat['ra'] - r[k]) * np.cos(np.radians(dec)), cat['dec'] - d[k]) * 3600 < 1; print('    source %.2f %.2f" E N from JPL, S/N %.1f, mag %.2f, width %.2f, in DR10 catalog: %s' % (e[k], m[k], c.sn[j[k], i[k]], c.mag(c.fl[j[k], i[k]]), g[3] / c.fw if g else np.nan, near.any()))
