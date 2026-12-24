"""Rule 3 (fixed source?) and rule 4 (neighbours): forced star-shape fits at each place on images of other nights. Writes nights.json."""
from A32_measure import *
import datetime as dt, sys
def night(i): return (dt.datetime.strptime(i[4:], '%y%m%d_%H%M%S') - dt.timedelta(hours=15)).strftime('%y%m%d')
OF = {'g': 0.65, 'r': 0., 'i': -.2, 'z': -.25}      # band magnitude of the object minus its r (g-r 0.65 from another session's table, i and z a guess for a neutral to red colour)
SG = {'g': 0.55, 'r': 0., 'i': -.2, 'z': -.28}      # the same for the reference stars, relative to Gaia G
M = json.load(open('meas.json')); O = json.load(open('others.json')); out = json.load(open('nights.json')) if os.path.exists('nights.json') else {}
CH = {}
for im in M:
    for e in O[im]: CH.setdefault(e[2], []).append((im, e))
for c, L in CH.items():
    if c in out.get('done', []): continue
    try: s = Chip(c)
    except Exception as ex: print(c, 'failed', repr(ex)[:80], flush=True); continue
    for im, e in L:
        m = M[im]; x, y = s.pix_of(m['ra'], m['dec']); r = dict(image=e[0], chip=c, band=s.band)
        if not (12 < x < s.nx - 12 and 12 < y < s.ny - 12): r['off'] = True
        else:
            nz, nb, _ = s.noise(x, y, 150); p = s.peak(m['ra'], m['dec'], 1.0, nz)
            if p is None: r['off'] = True
            else:
                exp = 10**(-.4 * (m['magG'] + (OF[s.band] - OF[m['band']]) - (SG[s.band] - SG[m['band']]) - s.zg)) / nz
                f0 = s.fit(x, y, free=False); r.update(peak=round(float(p[0]), 2), at=round(float(p[1]), 2), center=round(float(f0['flux'] / nz), 2), bad=p[2], expected=round(float(exp), 1), fwhm=round(float(s.width * 2.3548 * s.scale), 2))
                # neighbours within 3 arcsec: local maxima of the smoothed image above 4 sigma
                loc = s.G[max(0, int(y) - 60):int(y) + 60, max(0, int(x) - 60):int(x) + 60]; mG = np.median(loc); nzG = mad(loc); H = 14; G = s.G[int(round(y)) - H:int(round(y)) + H + 1, int(round(x)) - H:int(round(x)) + H + 1] if min(x, y, s.nx - x, s.ny - y) > H + 1 else None
                if G is not None:
                    G = (G - mG) / nzG
                    from scipy.ndimage import maximum_filter
                    q = np.argwhere((G == maximum_filter(G, 5)) & (G > 4)); r['near'] = [(round(float(np.hypot(a + int(round(y)) - H - y, b + int(round(x)) - H - x) * s.scale), 2), round(float(G[a, b]), 1)) for a, b in q if np.hypot(a - H, b - H) * s.scale < 3.6]
        out.setdefault(im, []).append(r); print(im, r, flush=True)
    out.setdefault('done', []).append(c); json.dump(out, open('nights.json', 'w'), indent=1)
