"""A13, code 1: own measurement of each exposure (mpc/RULES.md). Reads images fetched into WORK (img/, oth/, gaia/, ps1/).
Star shape: one elliptical Moffat per chip (fitted to its own Gaia stars), the same least-squares fit for stars and object.
Tie: Gaia DR3 at the date (motion, parallax), polynomial of order 1-4 on the header WCS, order chosen by leave-one-out scatter of the stars.
A13_code1.py [name-filter]"""
import sys, os, csv, json, warnings, re, glob
os.environ['OMP_NUM_THREADS'] = '1'; warnings.filterwarnings('ignore')
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time, TimeDelta
from astropy.coordinates import get_body_barycentric
from scipy.optimize import least_squares
from scipy.ndimage import median_filter
W = os.environ.get('WORK', '/tmp/w/A13_c1'); REPO = '/home/user/tess-moving-objects/mpc'
G = np.concatenate([np.genfromtxt(f, delimiter=',', names=True) for f in sorted(glob.glob(W + '/gaia/*.csv'))]); G = G[np.unique(np.round(G['ra'], 7), return_index=True)[1]]
P = np.concatenate([np.genfromtxt(f, delimiter=',', names=True) for f in sorted(glob.glob(W + '/ps1/*.csv'))]); P = P[np.unique(np.round(P['raMean'], 7), return_index=True)[1]]

def gaia_at(t):
    dt = (t.tcb.jyear if hasattr(t, 'tcb') else t.jyear) - 2016.0; f = lambda k: np.nan_to_num(G[k]); a, d = np.radians(G['ra']), np.radians(G['dec']); E = get_body_barycentric('earth', t).xyz.to('au').value
    pe = E[0] * np.sin(a) - E[1] * np.cos(a); pn = E[0] * np.cos(a) * np.sin(d) + E[1] * np.sin(a) * np.sin(d) - E[2] * np.cos(d); px = np.clip(f('parallax'), 0, None)
    return G['ra'] + (f('pmra') * dt + px * pe) / 3.6e6 / np.cos(d), G['dec'] + (f('pmdec') * dt + px * pn) / 3.6e6

def moff(p, x, y):  # p: sx, sy, theta, beta ; unit volume
    c, s = np.cos(p[2]), np.sin(p[2]); u = (x * c + y * s) / p[0]; v = (-x * s + y * c) / p[1]
    return (p[3] - 1) / (np.pi * p[0] * p[1]) * (1 + u * u + v * v) ** -p[3]
SUB = [(i, j) for i in (-.25, .25) for j in (-.25, .25)]
def psf(p, x, y): return sum(moff(p, x + i, y + j) for i, j in SUB) / 4

class Img:
    def __init__(s, f, ext=1, dq=None, crop=None):
        H = fits.open(f); h = H[ext].header; s.h = h; s.h0 = H[0].header; s.a = H[ext].data.astype('f4'); s.w = WCS(h); s.ny, s.nx = s.a.shape
        s.g = lambda k: h.get(k, s.h0.get(k)); s.px = float(np.sqrt(abs(np.linalg.det(s.w.pixel_scale_matrix)))) * 3600; s.bad = ~np.isfinite(s.a); 
        if dq: q = fits.open(dq)[1].data; s.bad |= q > 0
        sat = s.g('SATURATE') or 6e4; s.sat = sat if 'MJDSTART' not in s.h0 and s.g('GAIN') is None else sat * .6
        s.a[~np.isfinite(s.a)] = np.nanmedian(s.a[::7, ::7])
        if s.g('SHUTOPEN'): a, b = Time(s.g('SHUTOPEN')), Time(s.g('SHUTCLOS')); s.start, s.exp = a, float(s.g('EXPTIME')); s.mid = a + (b - a) / 2; m2 = Time(float(s.g('MJD-OBS')), format='mjd') + TimeDelta(s.exp / 2, format='sec'); s.tn = 'middle of SHUTOPEN and SHUTCLOS; MJD-OBS + exptime/2 is %.2f s earlier (MJD-OBS is the start of the sequence, before the shutter opens)' % (s.mid - m2).sec
        else:
            s.start = Time(s.g('DATE-OBS')); s.exp = float(s.g('EXPTIME')); s.mid = s.start + TimeDelta(s.exp / 2, format='sec'); s.tn = 'DATE-OBS + EXPTIME/2'
            if s.g('MJDSTART'): s.tn += '; MJDSTART is %.2f s after DATE-OBS, MJDEND-MJDSTART %.1f s (includes readout)' % ((float(s.g('MJDSTART')) - s.start.mjd) * 86400, (float(s.g('MJDEND')) - float(s.g('MJDSTART'))) * 86400)
        s.mid.format = 'isot'; ra, de = gaia_at(s.mid); ok = (abs(de - s.w.wcs.crval[1]) < 1.2); s.gra, s.gde, s.gm = ra[ok], de[ok], G['phot_g_mean_mag'][ok]
        x, y = s.w.all_world2pix(s.gra, s.gde, 0); m = (x > 25) & (y > 25) & (x < s.nx - 25) & (y < s.ny - 25); s.gx, s.gy, s.gra, s.gde, s.gm = x[m], y[m], s.gra[m], s.gde[m], s.gm[m]
    def cut(s, x, y, r): i, j = int(round(x)), int(round(y)); return s.a[j - r:j + r + 1, i - r:i + r + 1], np.mgrid[j - r:j + r + 1, i - r:i + r + 1][::-1], s.bad[j - r:j + r + 1, i - r:i + r + 1]
    def shape(s, x0, y0):
        """global shift, then star shape from the best isolated stars, nearest to the object first"""
        iso = np.array([np.sort(np.hypot(s.gx - x, s.gy - y))[1] if len(s.gx) > 1 else 99 for x, y in zip(s.gx, s.gy)]); s.iso = iso; r = int(round(5 / s.px)); d = []
        good = np.where((s.gm > 15.5) & (s.gm < 19.5) & (iso * s.px > 8))[0]; good = good[np.argsort(np.hypot(s.gx[good] - x0, s.gy[good] - y0))][:150]
        for i in good:
            c, _, b = s.cut(s.gx[i], s.gy[i], r)
            if c.shape != (2 * r + 1,) * 2 or b.any() or c.max() > s.sat: continue
            c = c - np.median(np.r_[c[0], c[-1], c[:, 0], c[:, -1]]); c = median_filter(c, 3); j, k = np.unravel_index(c.argmax(), c.shape); d.append((round(s.gx[i]) + k - r - s.gx[i], round(s.gy[i]) + j - r - s.gy[i]))
        s.sh = np.median(d, 0); s.r = 0; sh = []; f0 = 1.2 / s.px
        for _ in range(2):
            sh = []; r = int(round(2.2 * f0)) + 2
            for i in good:
                c, (X, Y), b = s.cut(s.gx[i] + s.sh[0], s.gy[i] + s.sh[1], r)
                if c.shape != (2 * r + 1,) * 2 or b.any() or c.max() > s.sat: continue
                sk = np.median(np.r_[c[0], c[-1], c[:, 0], c[:, -1]]); F = (c - sk).sum()
                if F <= 0: continue
                fun = lambda q: (q[6] * F * psf((q[2], q[3], q[4], 3.), X - q[0] - s.gx[i] - s.sh[0], Y - q[1] - s.gy[i] - s.sh[1]) + sk + q[5] * F / c.size - c).ravel() / F * 50
                try: q = least_squares(fun, [0, 0, f0, f0 * .95, .3, 0, 1.1], x_scale=[1, 1, 1, 1, 1, .1, 1], max_nfev=25).x
                except Exception: continue
                if q[6] > 0 and .3 * f0 < abs(q[2]) < 4 * f0 and .3 * f0 < abs(q[3]) < 4 * f0: 
                    a, b_, t = abs(q[2]), abs(q[3]), q[4]; sh.append((a * a * np.cos(t)**2 + b_ * b_ * np.sin(t)**2, a * a * np.sin(t)**2 + b_ * b_ * np.cos(t)**2, (a * a - b_ * b_) * np.sin(t) * np.cos(t)))
                if len(sh) >= 45: break
            A, B, C = np.median(sh, 0); ev, V = np.linalg.eigh([[A, C], [C, B]]); s.p = (float(np.sqrt(ev[1])), float(np.sqrt(ev[0])), float(np.arctan2(V[1, 1], V[0, 1])), 3.); s.fw = 2 * np.sqrt(s.p[0] * s.p[1]) * np.sqrt(2**(1 / 3) - 1); f0 = s.fw
        s.nshape = len(sh); s.R = max(4, int(np.ceil(1.6 * s.fw)))
    def fit(s, x, y, wid=False, img=None, free=True):
        """least squares fit of flux, sky and place (and width) of the star shape in a circle of 1.6 FWHM; sky ring for the start"""
        a = s.a if img is None else img; i, j = int(round(x)), int(round(y)); R = s.R
        if i - R < 0 or j - R < 0 or i + R >= s.nx or j + R >= s.ny: return None
        c = a[j - R:j + R + 1, i - R:i + R + 1]; Y, X = np.mgrid[-R:R + 1, -R:R + 1]; m = X * X + Y * Y <= R * R; X, Y, c = X[m] - (x - i), Y[m] - (y - j), c[m].astype(float); p = s.p
        def lin(dx, dy, k): M = np.stack([psf((p[0] * k, p[1] * k, p[2], p[3]), X - dx, Y - dy), np.ones(len(X))], 1); q = np.linalg.lstsq(M, c, rcond=None)[0]; return q, c - M @ q
        if not free: q, r = lin(0, 0, 1); return q[0]
        sc = np.std(c) + 1e-9; z = least_squares(lambda v: lin(v[0], v[1], 1)[1] / sc, [0, 0], diff_step=1e-3, x_scale=1, max_nfev=30); dx, dy = z.x; q, r = lin(dx, dy, 1); o = dict(x=x + dx, y=y + dy, f=q[0], sky=q[1], res=r, X=X - dx, Y=Y - dy)
        if wid: 
            z = least_squares(lambda v: lin(v[0], v[1], np.clip(v[2], .1, 5))[1] / sc, [dx, dy, 1], diff_step=1e-3, max_nfev=40); o['w'] = float(z.x[2])
        return o
    def stars(s, mmax=20.3):
        T = []
        for i in np.where((s.iso > 3 * s.fw) & (s.gm < mmax))[0]:
            x, y = s.gx[i] + s.sh[0], s.gy[i] + s.sh[1]; c, _, b = s.cut(x, y, s.R)
            if c.size != (2 * s.R + 1)**2 or b.any() or c.max() > s.sat: continue
            o = s.fit(x, y, True)
            if o and o['f'] > 0 and .8 < o['w'] < 1.25 and np.hypot(o['x'] - x, o['y'] - y) < 1.5 / s.px: T.append((s.gx[i], s.gy[i], o['x'] - s.gx[i], o['y'] - s.gy[i], o['f'], s.gm[i], s.gra[i], s.gde[i], o['w']))
        s.T = np.array(T)
    def tie(s, x, y, forced=None):
        T = s.T; cx, cy, L = s.nx / 2, s.ny / 2, max(s.nx, s.ny) / 2; best = None; s.loo = {}
        T = T[(T[:, 4] > 25 * s.sig) ]; tm = lambda u, v, n: np.stack([u**a * v**b for a in range(n + 1) for b in range(n + 1 - a)], 1)
        u, v = (T[:, 0] + T[:, 2] - cx) / L, (T[:, 1] + T[:, 3] - cy) / L; e0 = np.hypot(.012 / s.px, .6 * s.fw * s.sig / T[:, 4]); keep = np.ones(len(T), bool)
        for n in (3, 3, 3, 3, 3): M = tm(u, v, n)[keep]; k = np.linalg.lstsq(M / e0[keep, None], T[keep, 2:4] / e0[keep, None], rcond=None)[0]; r = T[:, 2:4] - tm(u, v, n) @ k; z = r / e0[:, None]; keep = (abs(z) < 3.5 * np.maximum(1.48 * np.median(abs(z[keep]), 0), .7)).all(1)
        w = 1 / e0[keep]
        for n in (1, 2, 3, 4):
            M = tm(u, v, n)[keep]; A = M * w[:, None]
            if len(A) < A.shape[1] * 2: continue
            I = np.linalg.pinv(A.T @ A); h = np.einsum('ij,jk,ik->i', A, I, A); k = I @ A.T @ (T[keep, 2:4] * w[:, None]); r = T[keep, 2:4] - M @ k; l = r / (1 - h)[:, None]; sc = np.sqrt((l**2 * (w**2)[:, None]).sum() / (w**2).sum() / 2) * s.px; s.loo[n] = round(float(sc), 5)
            if best is None or sc < best[0]: best = (sc, n, k, I, r, l * w[:, None])
        if forced: raise NotImplementedError
        _, n, k, I, r, z = best; m = tm(np.array([(x - cx) / L]), np.array([(y - cy) / L]), n); d = (m @ k)[0]; te = np.sqrt((m @ I @ m.T)[0, 0]) * np.sqrt(np.mean(z**2, 0)) * s.px; ra, de = s.w.all_pix2world(x - d[0], y - d[1], 0)
        return dict(ra=float(ra), dec=float(de), n=int(keep.sum()), order=n, rms=(np.sqrt((r**2 * (w**2)[:, None]).sum(0) / (w**2).sum()) * s.px).tolist(), te=te.tolist(), d=d)
    def inv(s, ra, de):
        """sky -> pixel with the tie of the stars (local median shift, enough for a forced fit)"""
        x, y = s.w.all_world2pix(ra, de, 0); q = np.argsort(np.hypot(s.T[:, 0] - x, s.T[:, 1] - y))[:15]; return float(x + np.median(s.T[q, 2])), float(y + np.median(s.T[q, 3]))
    def blanks(s, x, y, n=300, rad=60., seed=1):
        """fits at blank places near by: no detected source (map of local peaks) within 2 FWHM of them, scatter of the flux"""
        rng = np.random.default_rng(seed); R = int(rad / s.px); x0, x1, y0, y1 = max(0, int(x) - R - 40), min(s.nx, int(x) + R + 40), max(0, int(y) - R - 40), min(s.ny, int(y) + R + 40); import sep
        c = s.a[y0:y1, x0:x1].astype('f4').copy(order='C'); b = sep.Background(c, bw=64, bh=64); c2 = c - b.back(); kr = np.mgrid[-3:4, -3:4]; _, seg = sep.extract(c2, 1.5, err=b.globalrms, minarea=4, segmentation_map=True, filter_kernel=psf(s.p, kr[1], kr[0])); from scipy.ndimage import binary_dilation
        g = int(np.ceil(1.2 * s.fw)); mask = binary_dilation(seg > 0, iterations=g) | binary_dilation(s.bad[y0:y1, x0:x1], iterations=2); m = s.R + 2; mask[:m] = mask[-m:] = True; mask[:, :m] = mask[:, -m:] = True; J, I = np.where(~mask); d = np.hypot(I + x0 - x, J + y0 - y); q = (d < R) & (d > 2.5 * s.fw); J, I = J[q], I[q]
        k = rng.permutation(len(I))[:n]; s.B = np.stack([I[k] + x0 + rng.uniform(-.5, .5, len(k)), J[k] + y0 + rng.uniform(-.5, .5, len(k))], 1); f = np.array([s.fit(a, b_, free=False) for a, b_ in s.B]); s.sig = float(1.4826 * np.median(abs(f - np.median(f)))); s.sig = max(s.sig, float(np.std(np.clip(f, np.median(f) - 4 * s.sig, np.median(f) + 4 * s.sig)))); s.fmed = float(np.median(f)); s.prms = float(b.globalrms); return s.sig
    def plant(s, f, n=200):
        out = []; R = s.R + 3
        for x, y in s.B[:n]:
            i, j = int(round(x)), int(round(y)); Y, X = np.mgrid[j - R:j + R + 1, i - R:i + R + 1]
            if i - R < 0 or j - R < 0 or i + R >= s.nx or j + R >= s.ny: continue
            old = s.a[j - R:j + R + 1, i - R:i + R + 1].copy(); s.a[j - R:j + R + 1, i - R:i + R + 1] = old + f * psf(s.p, X - x, Y - y); o = s.fit(x + .3, y - .2, True); s.a[j - R:j + R + 1, i - R:i + R + 1] = old
            if o: out.append((o['x'] - x, o['y'] - y, o['f'], o['w']))
        return np.array(out)
    def zp(s, band):
        """PS1 DR2 mean PSF magnitude, same band, g-r 0.4-1.2"""
        c = P['gMeanPSFMag'] - P['rMeanPSFMag']; m = P[band + 'MeanPSFMag']; kr = P['rMeanPSFMag'] - P['rMeanKronMag']; q = (c > .4) & (c < 1.2) & (m > 15.5) & (m < 20) & (kr < .06) & (P['rMeanPSFMag'] > 0) & (P['gMeanPSFMag'] > 0); q &= abs(P['decMean'] - s.w.wcs.crval[1]) < 1.2; A = P[q]; m = m[q]; z = []
        for t in s.T:
            d = np.hypot((A['raMean'] - t[6]) * np.cos(np.radians(t[7])), A['decMean'] - t[7]) * 3600
            if len(d) and d.min() < .6 and t[4] > 25 * s.sig: z.append((m[d.argmin()] + 2.5 * np.log10(t[4]), t[4]))
        z = np.array(z); 
        if len(z) < 8: return None
        k = np.ones(len(z), bool)
        for _ in range(5): c0 = np.median(z[k, 0]); sd = max(1.48 * np.median(abs(z[k, 0] - c0)), .01); k = abs(z[:, 0] - c0) < 3 * sd
        return float(np.mean(z[k, 0])), float(np.std(z[k, 0])), int(k.sum())

def load(name):
    a, n = name.split(' '); n, band = n.rsplit('-', 1)
    if a == 'cfht': 
        e, c = n.split('-'); return Img(f'{W}/img/cfht-{e}.fits', c), band
    return Img(f'{W}/img/{a}-{n}.im.fits', 1, f'{W}/img/{a}-{n}.dq.fits'), band

def measure(e):
    I, band = load(e['image']); ra0, de0 = float(e['ra_approx']), float(e['dec_approx']); x0, y0 = map(float, I.w.all_world2pix(ra0, de0, 0)); I.shape(x0, y0); I.blanks(x0 + I.sh[0], y0 + I.sh[1]); I.stars(); xs, ys = I.inv(ra0, de0)
    g = np.arange(-1.5, 1.51, .5 * I.px if I.px > .3 else I.px); F = [(I.fit(xs + u / I.px, ys + v / I.px, free=False), u, v) for u in g for v in g if np.hypot(u, v) <= 1.5]; F.sort(reverse=True); C = []
    for f, u, v in F[:1]: o = I.fit(xs + u / I.px, ys + v / I.px, True); C.append(o)
    o = C[0]; T = I.tie(o['x'], o['y']); sn = (o['f'] - I.fmed) / I.sig; Q = I.plant(o['f']); cx = np.median(abs(Q[:, 0])) * 1.4826, np.median(abs(Q[:, 1])) * 1.4826; q = np.hypot(Q[:, 0], Q[:, 1]) < 1.5 * I.fw; cx = [max(c, float(np.std(np.clip(Q[q, i], -4 * c, 4 * c)))) for i, c in enumerate(cx)]
    cd = I.w.pixel_scale_matrix; cr = np.abs(cd) @ np.array(cx) * 3600 if abs(cd[0, 1]) > abs(cd[0, 0]) else np.array([cx[0], cx[1]]) * I.px; te = [T['te'][1], T['te'][0]] if abs(cd[0, 1]) > abs(cd[0, 0]) else T['te']; gr = [T['rms'][1], T['rms'][0]] if abs(cd[0, 1]) > abs(cd[0, 0]) else T['rms']
    r = np.hypot(o['X'], o['Y']); ps = np.sqrt(I.prms**2 + 0); inn = r < I.fw; cos = float((o['res'][inn]).max() / I.prms); W95 = np.percentile(Q[:, 3], [2.5, 97.5]); lo, hi = (min(.7, W95[0]), max(1.4, W95[1])) if sn < 8 else (.7, 1.4)
    sub = I.a.copy(); R = I.R + 3; i, j = int(round(o['x'])), int(round(o['y'])); Y, X = np.mgrid[j - R:j + R + 1, i - R:i + R + 1]; sub[j - R:j + R + 1, i - R:i + R + 1] -= o['f'] * psf(I.p, X - o['x'], Y - o['y']); bl = []
    for t in np.arange(0, 2 * np.pi, .3):
        for rr in (.8, 1.0, 1.25, 1.5): f = I.fit(o['x'] + rr * I.fw * np.cos(t), o['y'] + rr * I.fw * np.sin(t), img=sub, free=False); bl.append((f / o['f'], f / I.sig, rr * I.fw * I.px, float(np.degrees(t))))
    bl.sort(reverse=True); edge = min(o['x'], o['y'], I.nx - 1 - o['x'], I.ny - 1 - o['y']); near = I.bad[int(j - I.fw):int(j + I.fw) + 2, int(i - I.fw):int(i + I.fw) + 2]; Z = I.zp(band); floor = .04 if band == 'g' else .02; f0 = np.median(I.T[:, 8])
    dq = '' if e['stn'] == 'T14' else 'dq-data read'
    if 'cfht' in e['image']: I.edge_note = 'cutout edge; real chip edge is not nearer'
    rec = dict(image=e['image'], stn=e['stn'], start_utc=I.start.isot + 'Z', exptime_s=I.exp, utc_mid=Time(I.mid, precision=3).isot + 'Z', time_note=I.tn, ra_deg=T['ra'], dec_deg=T['dec'], centroid_ra=float(cr[0]), centroid_dec=float(cr[1]), tie_ra=float(te[0]), tie_dec=float(te[1]), floor=floor, rms_ra=float(np.sqrt(cr[0]**2 + te[0]**2 + floor**2)), rms_dec=float(np.sqrt(cr[1]**2 + te[1]**2 + floor**2)), sn=round(float(sn), 2), width_ratio=round(o['w'] / f0, 3), width_limits=[round(float(lo), 2), round(float(hi), 2)], width_planted_95=W95.round(2).tolist(), band=band, mag=None, mag_err=None, n_phot=Z[2] if Z else 0, zp=Z[0] if Z else None, zp_scatter=Z[1] if Z else None, program=I.g('PROPID') or I.g('RUNID'), expnum=str(I.g('EXPNUM') or I.g('OBSID')), n_gaia=T['n'], tie_order=T['order'], loo_by_order_arcsec=I.loo, gaia_rms_ra=gr[0], gaia_rms_dec=gr[1], edge_px=round(float(edge), 1), fwhm_arcsec=round(I.fw * I.px, 3), pix_arcsec=round(I.px, 4), chip=e['image'].split('-')[-2], x=o['x'], y=o['y'], n_blank=len(I.B), n_planted=len(Q), blend_max_frac=round(bl[0][0], 3), blend_max_sn=round(bl[0][1], 2), blend_where_arcsec_deg=[round(bl[0][2], 2), round(bl[0][3])], cosmic_max_sigma=round(cos, 2), masked_in_1fwhm=int(near.sum()), dE_from_list=(T['ra'] - ra0) * np.cos(np.radians(de0)) * 3600, dN_from_list=(T['dec'] - de0) * 3600, flux=o['f'], sig=I.sig, ell=round(I.p[0] / I.p[1], 3), flux_1sig_mag=None)
    if Z: rec['mag'] = round(Z[0] - 2.5 * np.log10(o['f']), 3); rec['mag_err'] = round(float(np.hypot(1.0857 / sn, np.hypot(Z[1] / np.sqrt(Z[2]), .02))), 3); rec['depth5_mag'] = round(Z[0] - 2.5 * np.log10(5 * I.sig), 2)
    return rec, I, o

if __name__ == '__main__':
    E = list(csv.DictReader(open(REPO + '/inputs/A13_exposures.csv'))); f = sys.argv[1] if len(sys.argv) > 1 else ''; import time
    for e in E:
        if f and not re.search(f, e['image']): continue
        t = time.time(); r, I, o = measure(e); json.dump(r, open(f"{W}/log/m_{e['image'].replace(' ', '_')}.json", 'w'), indent=1); j, i = int(round(o['y'])), int(round(o['x'])); k = int(7 / I.px); np.save(f"{W}/log/s_{e['image'].replace(' ', '_')}.npy", I.a[max(0, j - k):j + k + 1, max(0, i - k):i + k + 1])
        print(r['image'], r['utc_mid'], '%.7f %.7f' % (r['ra_deg'], r['dec_deg']), 'SN', r['sn'], 'w', r['width_ratio'], r['width_limits'], 'err %.3f %.3f (c %.3f %.3f t %.3f %.3f)' % tuple(r[k] for k in ('rms_ra', 'rms_dec', 'centroid_ra', 'centroid_dec', 'tie_ra', 'tie_dec')), 'n', r['n_gaia'], 'ord', r['tie_order'], r['loo_by_order_arcsec'], 'mag', r['mag'], r['mag_err'], r['n_phot'], r.get('depth5_mag'), 'fw', r['fwhm_arcsec'], 'bl', r['blend_max_frac'], r['blend_max_sn'], 'cr', r['cosmic_max_sigma'], 'edge', r['edge_px'], 'd %.2f %.2f' % (r['dE_from_list'], r['dN_from_list']), 'nb', r['n_blank'], '%.0fs' % (time.time() - t), flush=True)
