"""A3 (peak 4): ZTF images from 1 April 2021 on the orbit fitted to earlier images only (branch fable-review, review/peak4/orbit_early.json). No search: the exact place.
Filter, cuts, g to r step and sky level as in review/peak4/dl.py and lib.py. Different here: cutouts of 400 arcsec, not 660; displaced places on a 30 arcsec grid out to 180 arcsec.
run_a3.py [fetch]"""
import net, sys, os, io, json, time, numpy as np
import lib; lib.UA.clear(); lib.UA.update(net.UA)
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits; from astropy.wcs import WCS; from scipy.signal import fftconvolve; from scipy.ndimage import binary_dilation, map_coordinates, shift as nshift
from scipy.interpolate import CubicSpline
import nights
W = net.W + 'a3/'; os.makedirs(W, exist_ok=True); H = 185; LO, HI = 59305., 61286.
J = json.load(open(net.B + 'wt/fable-review/review/peak4/orbit_early.json')); X = np.array(J['state'])[None]; EP = J['epoch_jd_tdb']
def listing():
    f = W + 'list.json'
    if not os.path.exists(f):
        g = np.arange(LO - 9, HI + 12, 3.); r, d = lib.sky(X, EP, g); a, b = CubicSpline(g, np.unwrap(r[:, 0], period=360)), CubicSpline(g, d[:, 0])
        old = [dict(r, image=r['image']) for r in json.load(open(net.LEAD + 'results/records/scratch/p4_ztf.json')) if r['mjd'] >= LO]; m0 = max(r['mjd'] for r in old)     # saved list of the first ZTF run, IRSA
        L, bad = net.ztf_list(lambda m: (float(a(m)) % 360, float(b(m))), m0 + .3, HI, step=6.); print('saved list', len(old), 'to MJD', m0, 'new', len(L), flush=True); L = old + L; json.dump([L, bad], open(f, 'w'))
    L, bad = json.load(open(f)); return [r for r in L if r['filt'] in ('zg', 'zr') and r['maglim'] >= 19.5 and LO <= r['mjd']], bad
def place(L): t = np.array([r['mjd'] + (.5 + r['exptime'] / 2) / 86400 for r in L]); ra, de = lib.sky(X, EP, t, 'ztf'); return t, ra[:, 0], de[:, 0]
def fetch(r, ra, de): net.diff(r['image'], ra, de, H); net.psf(r['image'])
def one(r, ra, de, inj=None):
    d = net.diff(r['image'], ra, de, H); h = next(q for q in fits.open(io.BytesIO(d)) if q.data is not None and q.data.ndim == 2); d = h.data.astype('f8'); p = fits.open(io.BytesIO(net.psf(r['image'])))[0].data.astype('f8'); p /= p.sum(); s = 10**(.4 * (h.header['MAGZP'] - 25.)); w_ = WCS(h.header); cd = np.cos(np.radians(de)); gr = 10**(-.4 * .6) if r['filt'] == 'zg' else 1.
    if inj:                                                       # (E, N, flux on the r scale)
        x, y = w_.world_to_pixel_values(ra + inj[0] / 3600 / cd, de + inj[1] / 3600); q = p.shape[0] // 2; ix, iy = int(round(float(x))), int(round(float(y)))
        if q < ix < d.shape[1] - q - 1 and q < iy < d.shape[0] - q - 1: d[iy - q:iy + q + 1, ix - q:ix + q + 1] += s * gr * inj[2] * nshift(p, (y - iy, x - ix), order=1)
    fin = np.isfinite(d)
    if d.size < 400 or fin.mean() < .5: raise ValueError('blank')
    med = np.median(d[fin]); sd = 1.4826 * np.median(abs(d[fin] - med))
    if not sd > 0: raise ValueError('flat')
    bad = binary_dilation(~fin | (abs(d - med) > 10 * sd), iterations=2); w = np.where(bad, 0., 1 / sd**2); dd = np.where(bad, 0., d - med); k = p[::-1, ::-1]; psi = s * fftconvolve(dd * w, k, 'same'); phi = s * s * np.clip(fftconvolve(w, k * k, 'same'), 0, None); ok = phi > .5 * np.median(phi[~bad]); sn = psi[ok] / np.sqrt(phi[ok]); n = 1.4826 * np.median(abs(sn - np.median(sn)))
    if not .5 <= n <= 2: raise ValueError('noise scale')
    psi[~ok] = 0; phi[~ok] = 0; psi /= n**2; phi /= n**2; m5 = 25 - 2.5 * np.log10(5 / np.sqrt(np.median(phi[phi > 0])))
    if not -.7 <= m5 - r['maglim'] <= 1.3: raise ValueError('depth')
    psi = psi - np.median(psi[phi > 0]); n = np.arange(-H, H + 1.); E, N = np.meshgrid(n, n); x, y = w_.world_to_pixel_values(ra + E / 3600 / cd, de + N / 3600); a, b, c = [map_coordinates(q, [y, x], order=1, cval=0.) for q in (psi, phi, (phi > 0).astype('f4'))]; z = c < .999; a[z] = 0; b[z] = 0
    if b[H, H] <= 0: raise ValueError('place masked or off the chip')
    return (a * gr).astype('f4'), (b * gr * gr).astype('f4')
def allmaps(L, ra, de, inj=None):
    def f(i):
        try: return one(L[i], ra[i], de[i], inj and inj[i])
        except Exception as e: return str(e)[:40]
    with ThreadPoolExecutor(3) as ex: return list(ex.map(f, range(len(L))))
CTL = [(30 * x, 30 * y) for x in range(-6, 7) for y in range(-6, 7) if 30 <= 30 * np.hypot(x, y) <= 180]
def complete():
    """Asks IRSA for every date from April 2021 to the end of the saved list too (places more than 40 deg from the Sun), and joins the lists."""
    L, bad = json.load(open(W + 'list.json')); g = np.arange(LO - 9, HI + 12, 3.); r, d = lib.sky(X, EP, g); a, b = CubicSpline(g, np.unwrap(r[:, 0], period=360)), CubicSpline(g, d[:, 0]); D = {q['image'].replace('.fits', ''): q for q in L}
    for lo, hi in ((59400., 59710.), (59765., 60075.), (60130., 60440.), (60495., 60664.)):
        if os.path.exists(W + f'block{lo:.0f}'): continue
        #              # object in the evening or night sky
        M, m = net.ztf_list(lambda t: (float(a(t)) % 360, float(b(t))), lo, hi, step=6.); bad = bad + m; n = len(D)
        for q in M: D.setdefault(q['image'].replace('.fits', ''), q)
        print('dates', lo, hi, 'images', len(M), 'new', len(D) - n, flush=True); json.dump([sorted(D.values(), key=lambda q: q['mjd']), bad], open(W + 'list.json', 'w')); open(W + f'block{lo:.0f}', 'w').close()
if __name__ == '__main__':
    if 'complete' in sys.argv: complete()
    L, bad = listing(); t, ra, de = place(L); print(time.strftime('%T'), 'listed', len(L), 'no answer', bad, flush=True)
    if 'fetch' in sys.argv:
        def g(i):
            try: fetch(L[i], ra[i], de[i]); return 0
            except Exception as e: return 1
        n = 0
        with ThreadPoolExecutor(4) as ex:
            for i, z in enumerate(ex.map(g, range(len(L)))):
                n += z
                if i % 50 == 0: print(time.strftime('%T'), i, len(L), 'failed', n, flush=True)
        print('done'); sys.exit()
    M = allmaps(L, ra, de); why = {}
    for z in M:
        if isinstance(z, str): why[z] = why.get(z, 0) + 1
    k = [i for i, z in enumerate(M) if not isinstance(z, str)]; psi, phi = [np.array([M[i][j] for i in k]) for j in (0, 1)]; Z0 = np.zeros((len(k), 1)); s = nights.Sum(psi, phi, Z0, Z0, t[k], ctl=CTL)
    r = s.out(); r.update(sum='images from April 2021', searched='nothing: exact place of an orbit fitted to images before April 2021', published=dict(sn=26.0, images=550, displaced_max=3.1), dropped=why, lists_without_answer=bad); r['reproduced'] = abs(r['sn_full'] / 26 - 1) <= .1; r['verdict'] = nights.verdict(r, True) if r['reproduced'] else 'Not reproduced'
    print(json.dumps({a: v for a, v in r.items() if a not in ('per_night', 'displaced_all')}), flush=True); out = {'late': r}
    F = t[k] + .1754; seas = np.floor((F - 51544.5 - 182) / 365.25).astype(int) + 2000            # by season, as information
    r['seasons'] = {}
    for y in np.unique(seas):
        m = seas == y
        if m.sum() > 5: q = nights.Sum(psi[m], phi[m], Z0[m], Z0[m], t[k][m], ctl=CTL).out(); r['seasons'][f'{y}-{y+1}'] = {a: q[a] for a in ('images', 'nights', 'sn_full', 'lowest_F', 'lowest_F_night', 'largest_weight_share', 'largest_signal_share', 'displaced_max')}; print(y, r['seasons'][f'{y}-{y+1}'], flush=True)
    nights.save('a3.json', out); o = np.argsort(r['displaced_all']); c = CTL[o[len(o) // 2]]; fl = r['flux']; r['planted'] = {}
    for lab in ('even, measured flux', 'even'):
        M = allmaps([L[i] for i in k], ra[k], de[k], [(c[0], c[1], fl)] * len(k)); g = [i for i, z in enumerate(M) if not isinstance(z, str)]; s2 = nights.Sum(np.array([M[i][0] for i in g]), np.array([M[i][1] for i in g]), Z0[g], Z0[g], t[k][g]); sh = nights.share(s, s2, c, 0, 0, fl); r['planted'][lab] = nights.planted(s2.out(c, controls=False), c, np.median(r['displaced_all']), sh, fl); fl = r['flux'] / sh
    print(json.dumps(r['planted']), flush=True); nights.save('a3.json', out)
