"""A8: ZTF sums of September 2018 (rule 1), August to December 2021 (rule 8), July to December 2020 (rule 11).
Loaders, filters, cuts and displaced places are those of the published zstack.py, r8d.py, r11.py (lead, code/s2peak). Orbits: a8_orbits.py."""
import net, a8_orbits, io, sys, os, json, math, time, numpy as np, nights
from concurrent.futures import ProcessPoolExecutor
from orb import obs, sky
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates, uniform_filter, shift as nshift; from scipy.signal import fftconvolve as fc
HERE = os.path.dirname(os.path.abspath(__file__)); W = net.W + 'a8/'; S = net.LEAD + 'results/records/scratch/s2/'; NZ = {'zg': .5, 'zr': 0., 'zi': -.2}
def diffimg(r, half):
    f = fits.open(io.BytesIO(net.diff(r['image'], r['ra'], r['dec'], half))); return [q for q in f if q.data is not None and q.data.ndim == 2][0]
def load_psf(r, ra, de, half, inj=None):
    """zstack.load: the image's own PSF. inj = (E, N, flux): point source put into the pixels first."""
    h = diffimg(r, half); p = fits.open(io.BytesIO(net.psf(r['image'])))[0].data.astype(float); p /= p.sum(); d = h.data.astype(float); d[~np.isfinite(d)] = np.nan; s = 10**(.4 * (h.header['MAGZP'] - 25 - NZ[r['filt']])); cd = math.cos(math.radians(de))
    if inj:
        X, Y = WCS(h.header).world_to_pixel_values(ra + inj[0] / 3600 / cd, de + inj[1] / 3600); H = p.shape[0] // 2; ix, iy = int(round(float(X))), int(round(float(Y)))
        if H < ix < d.shape[1] - H - 1 and H < iy < d.shape[0] - H - 1: d[iy - H:iy + H + 1, ix - H:ix + H + 1] += s * inj[2] * nshift(p, (Y - iy, X - ix), order=1)
    med = np.nanmedian(d); sd = 1.4826 * np.nanmedian(abs(d - med)); bad = ~np.isfinite(d) | (abs(d - med) > 40 * sd)
    if bad.mean() > .5: raise ValueError('blank')
    q2 = np.where(bad, 0, np.clip(d - med, -5 * sd, 5 * sd))**2; loc = np.sqrt(uniform_filter(q2, 15) / np.maximum(uniform_filter((~bad).astype(float), 15), .1)); sd = np.maximum(sd, loc)
    w = np.where(bad, 0, 1 / sd**2); d = np.where(bad, 0, d - med); k = p[::-1, ::-1]; psi = s * fc(d * w, k, 'same'); phi = s * s * np.clip(fc(w, k * k, 'same'), 0, None); m5 = 25 - 2.5 * math.log10(5 / math.sqrt(np.median(phi[~bad])))
    if not 17.5 < m5 < 21.8: raise ValueError('depth %.1f' % m5)
    e = phi < .3 * np.median(phi[~bad]); psi[e] = 0; phi[e] = 0; n = np.arange(-half, half + 1.); E, N = np.meshgrid(n, n); X, Y = WCS(h.header).world_to_pixel_values(ra + E / 3600 / cd, de + N / 3600); a, b = [map_coordinates(q, [Y, X], order=1, cval=0) for q in (psi, phi)]
    t = a / np.sqrt(np.maximum(b, 1e-12)); nm = max(1, 1.4826 * np.median(abs(t[b > 0]))) if (b > 0).mean() > .2 else np.inf
    if not np.isfinite(nm): raise ValueError('edge')
    a, b = a / nm**2, b / nm**2; m = abs(a) / np.sqrt(np.maximum(b, 1e-12)) > 12; a[m] = 0; b[m] = 0; return a.astype('f4'), b.astype('f4')
def load_gauss(r, ra, de, half, pa, L, W_, inj=None):
    """r8d / r11 raw + setup: Gaussian L x W_ arcsec, long axis at angle pa. inj: a source of the filter's own shape, before the filter."""
    h = diffimg(r, half); d = h.data.astype(float); med = np.nanmedian(d); sd = 1.4826 * np.nanmedian(abs(d - med)); bad = ~np.isfinite(d) | (abs(d - med) > 5 * sd) | (d == 0); bad = uniform_filter(bad.astype(float), 3) > 0; d = np.where(bad, 0, d - med); w = (~bad) / sd**2
    s = 10**(.4 * (h.header['MAGZP'] - 25 - NZ[r['filt']])); n = np.arange(-half, half + .5); E, N = np.meshgrid(n, n); X, Y = WCS(h.header).world_to_pixel_values(ra + E / 3600 / math.cos(math.radians(de)), de + N / 3600)
    a = map_coordinates(d / s * w * s**2, [Y, X], order=1, cval=0); c = map_coordinates(w * s**2, [Y, X], order=1, cval=0); a, c = np.nan_to_num(a), np.nan_to_num(c)
    if (c > 0).mean() < .3: raise ValueError('coverage')
    n = np.arange(-60, 61); xx, yy = np.meshgrid(n, n); shape = lambda x, y: np.exp(-.5 * ((x * np.sin(pa) + y * np.cos(pa)) / L)**2 - .5 * ((x * np.cos(pa) - y * np.sin(pa)) / W_)**2); k = shape(xx, yy)
    if inj: a = a + c * inj[2] * shape(E - inj[0], N - inj[1])
    g = c > 0; c = np.where(c > .2 * np.median(c[g]), c, 0); a = np.where(c > 0, a, 0); med = np.median((a / np.maximum(c, 1e-12))[c > 0]); p = fc(a - med * c, k, 'same'); q = fc(c, k * k, 'same'); full = q / ((k * k).sum() * np.median(c[c > 0])); q = np.maximum(q, 1e-12); z = p / np.sqrt(q); ok = full > .5; sd = 1.4826 * np.median(abs(z[ok] - np.median(z[ok]))); return (np.where(ok, p, 0) / sd**2).astype('f4'), (np.where(ok, q, 0) / sd**2).astype('f4')
def job(a):
    try: return load_psf(*a[1:]) if a[0] == 'psf' else load_gauss(*a[1:])
    except Exception as e: return str(e)[:60]
RING = [(rr * np.cos(a), rr * np.sin(a)) for rr, na in ((35, 8), (60, 16), (90, 24)) for a in np.arange(na) * 2 * np.pi / na]; PA = np.radians(62)
LINES = [(p * np.cos(PA) + q * np.sin(PA), -p * np.sin(PA) + q * np.cos(PA)) for p in (-105, -80, -60, -45, 45, 60, 80, 105) for q in (-60, -36, -12, 12, 36, 60)]
grid = lambda m: [(u, v) for u in range(-m, m + 1) for v in range(-m, m + 1)]
SUMS = {'2018': dict(list='ssois0', lo=-16.5, hi=16.5, half=145, orbits='post0', n=1500, shifts=grid(6), ctl=RING, filt=None, pub=(7.7, 54, 4.9), text='1500 orbits of the TESS-only posterior, each moved by up to 6 arcsec'),
        '2021': dict(list='z21', lo=1000, hi=1300, half=145, orbits='j44', n=300, shifts=grid(2), ctl=LINES, filt=(15., 2.), pub=(6.7, 67, 3.5), text='300 orbits fitted to TESS S2, S43, S44 and ZTF of Sept 2018, each moved by up to 2 arcsec'),
        '2020': dict(list='z20', lo=600, hi=900, half=205, orbits='j21', n=600, shifts=grid(2), ctl=LINES, filt=(3., 3.), pub=(8.2, 100, 4.4), text='600 orbits of that fit with the ZTF places of 2021, each moved by up to 2 arcsec')}
def maps(k, R, S0, pa, ex, inj=None):
    q = SUMS[k]; J = [(('psf', r, *S0[i], q['half']) if not q['filt'] else ('g', r, *S0[i], q['half'], pa[i], *q['filt'])) + ((inj[i],) if inj else ()) for i, r in enumerate(R)]; return list(ex.map(job, J, chunksize=4))
def wide2018():
    """Information only: September 2018 with the 15 x 2 arcsec filter, which the published work chose after it had seen the streak."""
    SUMS['2018 wide'] = dict(SUMS['2018'], filt=(15., 2.), pub=(8.8, 54, None), text=SUMS['2018']['text'] + '; filter chosen after a look at these same images')
def main():
    out = json.load(open(HERE + '/a8.json')) if len(sys.argv) > 1 else {}; ex = ProcessPoolExecutor(2)
    wide2018()
    for k, q in SUMS.items():
        if len(sys.argv) > 1 and k != sys.argv[1]: continue
        R = [r for r in json.load(open(S + q['list'] + '.json')) if r['archive'] == 'ztf' and q['lo'] <= r['day'] <= q['hi']]; f = np.load(W + q['orbits'] + '.npy')[:q['n']]; x = np.median(f, 0) if k[:4] == '2018' else np.load(W + q['orbits'] + '_x.npy')
        ep = [obs(r['mjd'] + 15 / 86400, 'ztf') for r in R]; S0 = sky(x[None], ep, 4.)[:, :, 0]; S1 = sky(x[None], [(e[0] + .5, e[1]) for e in ep], 4.)[:, :, 0]; pa = np.arctan2((S1[:, 0] - S0[:, 0]) * np.cos(np.radians(S0[:, 1])), S1[:, 1] - S0[:, 1])
        M = maps(k, R, S0, pa, ex); why = {}
        for z in M:
            if isinstance(z, str): why[z] = why.get(z, 0) + 1
        keep = [i for i, z in enumerate(M) if not isinstance(z, str)]; cut = []
        if k == '2020':
            w = np.array([np.median(M[i][1][M[i][1] > 0]) for i in keep]); lim = 25 - 2.5 * np.log10(5 / np.sqrt(w) * 2 * np.pi * 9 / 1.0242); cut = [keep[i] for i in range(len(keep)) if lim[i] > np.median(lim) + 1.2]; print('dropped by the published depth cut:', [(R[i]['image'][:28], round(float(l), 1)) for i, l in zip(keep, lim) if i in cut], flush=True)
        s_ = sky(f, ep, 4.); cd = np.cos(np.radians(S0[:, 1]))[:, None]; DX = (s_[:, 0] - S0[:, :1]) * cd * 3600; DY = (s_[:, 1] - S0[:, 1:]) * 3600; t = np.array([r['mjd'] for r in R])
        def build(idx, M_=None, ps=None): m = M_ or M; return nights.Sum(np.array([m[i][0] for i in idx]) if ps is None else ps, np.array([m[i][1] for i in idx]), DX[idx], DY[idx], t[idx], q['shifts'], q['ctl'], bilinear=False)
        idx = [i for i in keep if i not in cut]; s = build(idx); r = s.out(); r.update(sum=k, searched=q['text'], filter='own PSF of each image' if not q['filt'] else 'Gaussian %g x %g arcsec' % q['filt'], published=dict(sn=q['pub'][0], images=q['pub'][1], displaced_max=q['pub'][2]), dropped=why)
        r['reproduced'] = abs(r['sn_full'] / q['pub'][0] - 1) <= .1 or (k == '2018' and 6.93 <= r['sn_full'] <= 9.35); r['verdict'] = nights.verdict(r, True) if r['reproduced'] else 'Not reproduced'; r['verdict'] = 'information only' if k == '2018 wide' else r['verdict']; j, b, w = s.last; out[k] = r; Sx, Sy = q['shifts'][j]
        if cut: z = build(keep).out(controls=False); r['without_the_depth_cut'] = {a: z[a] for a in ('images', 'sn_full', 'lowest_F', 'lowest_F_night', 'largest_weight_share')}; r['images_cut'] = [R[i]['image'][:40] for i in cut]
        print(time.strftime('%T'), json.dumps({a: v for a, v in r.items() if a not in ('per_night', 'displaced_all')}), flush=True); nights.save(HERE + '/a8.json', out)
        o = np.argsort(r['displaced_all']); c = q['ctl'][o[len(o) // 2]]; fl = r['flux']; P = {}
        for lab in ('even, measured flux', 'even'):
            I = [(float(DX[i, b] + Sx + c[0]), float(DY[i, b] + Sy + c[1]), fl) for i in idx]; M2 = {i: z for i, z in zip(idx, maps(k, [R[i] for i in idx], S0[idx], pa[idx], ex, I))}; s2 = build(idx, M2); sh = nights.share(s, s2, c, j, b, fl); P[lab] = nights.planted(s2.out(c, controls=False), c, np.median(r['displaced_all']), sh, fl); fl = r['flux'] / sh
        c = q['ctl'][o[len(o) // 2 + 1]]; A, B = s.pernight(c); Bn, An = B[:, j, b], A[:, j, b]; h = int(Bn.argmax()); m = s.no == h; fl = float((9 * np.sqrt(Bn.sum()) - An.sum()) / Bn[h]); one = float(fl * np.sqrt(Bn[h] / m.sum()))
        ps = s.psi.copy(); g = np.arange(-q['half'], q['half'] + 1)
        for i in np.where(m)[0]:                                 # after the filter: flux x phi x autocorrelation of the filter shape
            ex_, ey_ = g[None] - (s.DX[i, b] + Sx + c[0]), g[:, None] - (s.DY[i, b] + Sy + c[1]); L, W_ = q['filt'] or (1.1, 1.1); u, v = ex_ * np.sin(pa[idx[i]]) + ey_ * np.cos(pa[idx[i]]), ex_ * np.cos(pa[idx[i]]) - ey_ * np.sin(pa[idx[i]]); ps[i] += fl * s.phi[i] * np.exp(-(u / L)**2 / 4 - (v / W_)**2 / 4)
        z = build(idx, ps=ps).out(c, controls=False); P['one night'] = dict(place=[round(float(v), 1) for v in c], night=nights.date(s.N[h]), images=int(m.sum()), single_image_sn=round(one, 1), sn=z['sn_full'], lowest_F=z['lowest_F'], lowest_night=z['lowest_F_night'], verdict='Holds' if z['lowest_F'] >= 8 else 'above 5' if z['lowest_F'] >= 5 else 'Weak or below the floor', note='put in after the filter and the clip')
        r['planted'] = P; print('planted', k, json.dumps(P), flush=True); nights.save(HERE + '/a8.json', out)
if __name__ == '__main__': main()
