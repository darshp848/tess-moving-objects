"""Second estimator for blended positions: an empirical PSF made from bright isolated stars of the same exposure near the object
(each shifted to its fixed-width Gaussian centroid, scaled, median-stacked), then object and neighbour stars fitted together with it.
The PSF centre is by construction the Gaussian centroid of a single star, i.e. the same definition the tie stars use."""
import json, numpy as np
from scipy.ndimage import shift as ndshift
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import least_squares
import cfmeas as c
import measure as s13
H = 12

def build_psf(E, x, y, rad_px=1400, nmax=40):
    det = E.det; d = np.hypot(det['x'] - x, det['y'] - y); order = np.argsort(d); st = []
    for q in order:
        if d[q] > rad_px or len(st) >= nmax: break
        if d[q] < 40: continue
        pk = det['peak'][q]
        if pk < 60 * E.rms or pk + E.sky > 30000: continue
        if (np.hypot(det['x'] - det['x'][q], det['y'] - det['y'][q]) < 2 * H + 4).sum() > 1: continue
        f = s13.gfit(E.sub, E.bad, det['x'][q], det['y'][q], E.sig, E.rms, E.gain, lock=3.0)
        if f is None: continue
        xi, yi = int(round(f['x'])), int(round(f['y']))
        if yi - H - 2 < 0 or xi - H - 2 < 0 or yi + H + 3 > E.shape[0] or xi + H + 3 > E.shape[1]: continue
        if E.bad[yi - H - 2:yi + H + 3, xi - H - 2:xi + H + 3].any(): continue
        cut = E.sub[yi - H - 2:yi + H + 3, xi - H - 2:xi + H + 3].astype(float)
        sh = ndshift(cut, (yi - f['y'], xi - f['x']), order=3, mode='nearest')[2:-2, 2:-2]
        st.append(sh / f['amp'])
    if len(st) < 5: return None, len(st)
    psf = np.median(st, axis=0); edge = np.median(np.r_[psf[0], psf[-1], psf[:, 0], psf[:, -1]]); psf = psf - edge
    return RectBivariateSpline(np.arange(-H, H + 1), np.arange(-H, H + 1), psf, kx=3, ky=3), len(st)

def fit(E, psf, comps, pad=8):
    xs = [q['x'] for q in comps]; ys = [q['y'] for q in comps]
    x0, x1 = int(np.floor(min(xs))) - pad, int(np.ceil(max(xs))) + pad + 1; y0, y1 = int(np.floor(min(ys))) - pad, int(np.ceil(max(ys))) + pad + 1
    s = E.sub[y0:y1, x0:x1].astype(float); ok = ~E.bad[y0:y1, x0:x1]; yv = np.arange(y0, y1); xv = np.arange(x0, x1)
    noise = E.local_rms(np.mean(xs), np.mean(ys))
    def comp(cx, cy):
        dy = np.clip(yv - cy, -H, H); dx = np.clip(xv - cx, -H, H); m = psf(dy, dx)
        m[(abs(yv - cy) > H), :] = 0; m[:, (abs(xv - cx) > H)] = 0; return m
    def model(p, bk=True):
        m = np.zeros_like(s)
        for k in range(len(comps)): m += p[3 * k + 2] * comp(p[3 * k], p[3 * k + 1])
        return m + (p[-1] if bk else 0)
    p = []
    for q in comps: p += [q['x'], q['y'], q['amp']]
    p = np.array(p + [0.0]); w = np.full(s.shape, 1 / noise)
    lo = np.array(sum([[q['x'] - 3, q['y'] - 3, -np.inf] for q in comps], []) + [-np.inf]); hi = np.array(sum([[q['x'] + 3, q['y'] + 3, np.inf] for q in comps], []) + [np.inf])
    for it in range(2):
        r = least_squares(lambda q: ((model(q) - s) * w)[ok], p, bounds=(lo, hi), x_scale='jac'); p = r.x
        w = 1 / np.sqrt(noise ** 2 + np.clip(model(p, False), 0, None) / E.gain)
    cov = np.linalg.inv(r.jac.T @ r.jac); chi2r = float((r.fun ** 2).sum() / max(1, ok.sum() - len(p))); e = np.sqrt(np.diag(cov) * max(1.0, chi2r))
    return [dict(x=float(p[3 * k]), y=float(p[3 * k + 1]), amp=float(p[3 * k + 2]), ex=float(e[3 * k]), ey=float(e[3 * k + 1]), eamp=float(e[3 * k + 2])) for k in range(len(comps))], chi2r

if __name__ == '__main__':
    import measure_all as ma
    M = json.load(open(c.OUT + 'meas.json')); out = []
    for r, m in zip(ma.IM, M):
        if not m.get('found'): continue
        E = c.exposure(r['obs'], r['ra'], r['dec']); F = ma.fixed_stars(E, r['ra'], r['dec'])
        psf, n = build_psf(E, m['x'], m['y'])
        if psf is None: print(m['obs'], 'too few PSF stars', n); continue
        nb = [f for f in F if ma.sep_as((f['x'], f['y']), (m['x'], m['y'])) < 4.0]
        g = E.mfit([dict(x=m['x'], y=m['y'])] + [dict(x=f['x'], y=f['y']) for f in nb])
        comps, chi2r = fit(E, psf, g['comps']); q = comps[0]
        ra, de, _ = E.pix2sky(q['x'], q['y'], 2); cd = np.cos(np.radians(m['dec_deg'])); J = E.jac(q['x'], q['y']); cen = np.sqrt(np.diag(J @ np.diag([q['ex'] ** 2, q['ey'] ** 2]) @ J.T))
        d = [float((ra[0] - m['ra_deg']) * cd * 3600), float((de[0] - m['dec_deg']) * 3600)]
        out.append(dict(obs=m['obs'], n_psf_stars=n, ra_deg=float(ra[0]), dec_deg=float(de[0]), sn=q['amp'] / q['eamp'], err_centroid_arcsec=[float(cen[0]), float(cen[1])], chi2r=chi2r, gauss_chi2r=g['chi2r'], psf_minus_gauss_arcsec=d, blended=m['blended']))
        print('%s blended %-5s PSF stars %d  PSF fit minus Gaussian fit: %+.3f %+.3f arcsec  S/N %.1f (Gauss %.1f)  centroid err %.3f %.3f  chi2r %.2f (Gauss %.2f)' % (m['obs'], m['blended'], n, d[0], d[1], q['amp'] / q['eamp'], m['sn'], cen[0], cen[1], chi2r, g['chi2r']), flush=True)
        json.dump(out, open(c.OUT + 'psffit.json', 'w'), indent=1)
