"""ctl.py NAME: known asteroids of JPL sb_ident (seen from DECam at mid exposure) on the CCDs of that exposure; same detection code. Fetches the CCD that holds each one."""
import sys, json, re, numpy as np, im, srch, ident
G = json.load(open('/home/user/pairE_data/regions.json'))[sys.argv[1]]; jd = G['mjd'] + 2400000.5 + G['exptime'] / 2 / 86400; vm = float(sys.argv[2]) if len(sys.argv) > 2 else 22.; hw = float(sys.argv[3]) if len(sys.argv) > 3 else 1.
sc, j = ident.ident(G['ra'], G['dec'], jd, hw, vm); T = [x for k in j if k.startswith('data') for x in j[k]]; print(sys.argv[1], 'known objects V <', vm, ':', len(T))
def deg(s, h): s = s.replace("'", ' ').replace('"', '').replace(':', ' ').split(); a = abs(float(s[0])) + float(s[1]) / 60 + float(s[2]) / 3600; return a * 15 if h else (-a if s[0].startswith('-') else a)
n = 0
for t in sorted(T, key=lambda t: abs(float(t[6]) - 21.5)):
    ra, de = deg(t[1], 1), deg(t[2], 0); L = [x for l in ('ls-dr10', 'ls-dr11') for x in im.listing(ra, de, l) if x['key'] == G['key']]
    if not L: print('  ', t[0], t[6], 'not on a CCD in the viewer'); continue
    x = L[0]; c = srch.Cut(x['lay'], x['id'], ra, de, 180, True); cat = srch.catalog(ra, de, 200); c.calib(cat, x['filt']); X, Y = c.peaks(5.); r, d = c.sky(X, Y); q = np.hypot((r - ra) * np.cos(np.radians(de)), d - de) * 3600; k = np.argsort(q)[:1]
    for i in k:
        r_ = np.hypot((cat['ra'] - r[i]) * np.cos(np.radians(de)), cat['dec'] - d[i]) * 3600; g = c.gfit(X[i], Y[i]); print('  ', t[0], 'V', t[6], 'rate "/h', t[7], t[8], '| nearest source %.2f" from the JPL place (E %.2f N %.2f), S/N %.1f, %s %.2f, width %.2f, DR10 source within 1": %s' % (q[i], (r[i] - ra) * np.cos(np.radians(de)) * 3600, (d[i] - de) * 3600, c.sn[Y[i], X[i]], x['filt'], c.mag(c.fl[Y[i], X[i]]), g[3] / c.fw if g else np.nan, (r_ < 1).any()), 'limit %.1f' % c.mag(5 * np.median(c.fe[np.isfinite(c.fe)])), flush=True)
    n += 1
    if n >= 5: break
