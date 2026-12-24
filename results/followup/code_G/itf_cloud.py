"""Session G: MPC isolated tracklets against the orbit cloud of a TESS peak (place and motion), then a joint fit for each coarse match.
itf_cloud.py itf.txt.gz KEY WORKDIR STEM X SECTOR [SHIFT_DEG]  (cloud pickle WORKDIR/KEY.pkl from batch.py; SHIFT_DEG moves all tracklets in RA for a chance run)."""
import os, sys, gzip, pickle, numpy as np
os.environ['TESS_KNOWN_CACHE'] = '/root/work/g_b/cache'
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import cloud as c
itf, k, W, stem, x, sec = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), int(sys.argv[6]); shift = float(sys.argv[7]) if len(sys.argv) > 7 else 0.
c.PEAKS = {k: (stem, x, sec)}; c.R = W + 'known/'
import link_ground as l, follow_pair as F
from astropy.time import Time
from scipy.stats import chi2 as X2
l.D = W; l.ALL = c.PEAKS; S, im = pickle.load(open(W + k + '.pkl', 'rb')); t0 = S['t0'] + 56999.5; YR = Time(t0, format='mjd').datetime.year
# cloud places on a time grid (Earth's centre), every 20 days over +-400 d
g = np.arange(-400, 401, 20.); P = c.places(S, [t0 + 2400000.5 + d for d in g]); RAc = np.array([p[0] for p in P]); DEc = np.array([p[1] for p in P]); P2 = c.places(S, [t0 + 2400000.5 + d + .05 for d in g]); cdc = np.cos(np.radians(DEc)); vE = (np.array([p[0] for p in P2]) - RAc) * cdc * 3600 / 1.2; vN = (np.array([p[1] for p in P2]) - DEc) * 3600 / 1.2
ra_lo, ra_hi, de_lo, de_hi = RAc.min() - 1, RAc.max() + 1, DEc.min() - 1, DEc.max() + 1; print('cloud box RA %.1f to %.1f Dec %.1f to %.1f' % (ra_lo, ra_hi, de_lo, de_hi), flush=True); G = {}
for ln in gzip.open(itf, 'rt', errors='replace'):
    if len(ln) < 80: continue
    try:
        y = int(ln[15:19])
        if abs(y - YR) > 2: continue
        ra = (int(ln[32:34]) + int(ln[35:37]) / 60 + float(ln[38:44]) / 3600) * 15 + shift; de = (int(ln[45:47]) + int(ln[48:50]) / 60 + float(ln[51:56]) / 3600) * (-1 if ln[44] == '-' else 1)
        if not (ra_lo < ra < ra_hi and de_lo < de < de_hi): continue
        m, d = int(ln[20:22]), float(ln[23:32])
    except ValueError: continue
    G.setdefault((ln[:12].strip(), ln[77:80], y, m, int(d)), []).append((Time(f'{y}-{m:02d}-01', scale='utc').mjd + d - 1, ra, de))
n = 0; hits = []
for key, v in G.items():
    if len(v) < 2: continue
    v.sort(); dt = (v[-1][0] - v[0][0]) * 24; tm = np.mean([q[0] for q in v])
    if dt < .1 or abs(tm - t0) > 400: continue
    n += 1; j = int(np.argmin(abs(g - (tm - t0)))); 
    if abs(g[j] - (tm - t0)) > 10: continue
    cd = np.cos(np.radians(v[0][2])); e = (v[-1][1] - v[0][1]) * cd * 3600 / dt; nn = (v[-1][2] - v[0][2]) * 3600 / dt
    # move the cloud from the grid time to the tracklet time with each orbit's own motion
    h = (tm - t0 - g[j]) * 24; ra = RAc[j] + vE[j] * h / 3600 / cdc[j]; de = DEc[j] + vN[j] * h / 3600; s = np.hypot((ra - np.mean([q[1] for q in v])) * cd, de - np.mean([q[2] for q in v])); ok = (s < .3) & (abs(vE[j] - e) < 3) & (abs(vN[j] - nn) < 3)
    if ok.any(): hits.append((key, v, np.flatnonzero(ok)[np.argsort(s[ok])[:30]], float(s[ok].min() * 3600), e, nn))
print('tracklets in the box within 400 d: %d; coarse matches: %d' % (n, len(hits)), flush=True); npass = 0
for key, v, idx, smin, e, nn in hits:
    obs = [(q[0], q[1], q[2]) for q in v]
    try: p0, ch, el, gg, C, r = F.fitset(k, obs, S['p'][idx], np.full(len(obs), .5))
    except Exception as ex: print('  ', key[0], 'fit failed', str(ex)[:60]); continue
    pr = X2.sf(ch, 2 * len(obs) + 18 - 6); npass += pr > .01
    print('  %s %s day %+.0f, %d positions, motion %.1f %.1f arcsec/h, nearest cloud orbit %.0f arcsec: joint chi2 %.1f p %.3f %s  a %.1f e %.2f i %.1f r %.1f' % (key[0], key[1], np.mean([q[0] for q in v]) - t0, len(v), e, nn, smin, ch, pr, 'PASS' if pr > .01 else '', el['a'], el['e'], el['i'], el['r']), flush=True)
print('passes:', npass)
