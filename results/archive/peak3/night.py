"""One-night stacks of peak 3 at the predicted, moving place: matched filter, Gaia tie, injected copies, shifted places. Rules: RULES.txt.
An image is a dict: a (sky image), bad (mask), w (WCS), jd (middle, UTC), site, filt, name. Everything is resampled on a grid (arcsec E, N) that follows the predicted place."""
import sys, os, io, json, time, math, numpy as np, warnings
warnings.filterwarnings('ignore'); sys.path.insert(0, '/home/user/tess-moving-objects/tools/archive'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meas, hunt, eph, fit
from astropy.time import Time
from scipy.ndimage import map_coordinates, gaussian_filter, uniform_filter, median_filter, maximum_filter
from scipy.spatial import cKDTree
for l in open('/tmp/claude-0/s/710951617327/scratchpad/p3/ObsCodes.html'):
    if l[:3] in ('Q63', '809', '645', 'F51', 'T09'): eph.SITES[l[:3]] = (float(l[4:13]), float(l[13:21]), float(l[21:30]))
O = json.load(open(eph.ROOT + '/results/archive/peak3_orbit.json')); CL = fit.draw(np.array(O['state']), np.array(O['cov']), 400); F = eph.integrate(CL, O['epoch'], 2453000, 2461400)
MAG = dict(u=25.3, g=23.2, r=22.3, i=21.8, z=21.4); COL = dict(g=2, r=3, i=4, z=5); FLOOR = .3
def place(jd, site):
    a, d, D, r = eph.sky(F, [jd], site, True); r0, d0, c = eph.cov(a[:, 0], d[:, 0]); return float(a[0, 0]), float(d[0, 0]), c, 5 * math.log10(D[0, 0] * r[0, 0] / 42.05 / 41.4)
def tan(ra0, de0, E, N):
    """Offsets in arcsec on the tangent plane at (ra0, de0) -> RA, Dec."""
    x, y = np.radians(np.asarray(E) / 3600), np.radians(np.asarray(N) / 3600); r, d = math.radians(ra0), math.radians(de0); q = math.cos(d) - y * math.sin(d); return np.degrees(r + np.arctan2(x, q)), np.degrees(np.arctan2(math.sin(d) + y * math.cos(d), np.hypot(x, q)))
def off(ra0, de0, ra, de):
    r, d, r0, d0 = np.radians(ra), np.radians(de), math.radians(ra0), math.radians(de0); q = np.sin(d) * math.sin(d0) + np.cos(d) * math.cos(d0) * np.cos(r - r0); return np.degrees(np.cos(d) * np.sin(r - r0) / q) * 3600, np.degrees((np.sin(d) * math.cos(d0) - np.cos(d) * math.sin(d0) * np.cos(r - r0)) / q) * 3600
def ps1(ra, de, r=.2):
    """Pan-STARRS1 DR2 mean PSF magnitudes of stars (PSF minus Kron below 0.05 in i): ra, dec, g, r, i, z."""
    f = f'/tmp/claude-0/s/710951617327/scratchpad/p3/star_{ra:.2f}_{de:+.2f}.npy'
    if os.path.exists(f): return np.load(f)
    t = hunt.ls1.get('https://catalogs.mast.stsci.edu/api/v0.1/panstarrs/dr2/mean.csv', {'ra': ra, 'dec': de, 'radius': r, 'pagesize': 50000, 'nDetections.gte': 6, 'rMeanPSFMag.lt': 21.5, 'rMeanPSFMag.gt': 14, 'columns': '[raMean,decMean,gMeanPSFMag,rMeanPSFMag,iMeanPSFMag,zMeanPSFMag,rMeanKronMag,iMeanKronMag]'}).text
    a = np.genfromtxt(io.StringIO(t), delimiter=',', skip_header=1); d = a[:, 4] - a[:, 7]; a = a[(d < .05) & (d > -.5) & (a[:, 2:6] > 0).all(1)][:, :6]; np.save(f, a); return a
def gauss_fit(s, ok, sg0, free=True):
    """Gaussian + constant, least squares: flux, dx, dy, sigma (pixels; from the middle of the stamp)."""
    n = s.shape[0] // 2; yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype(float); p = np.array([0., 0., sg0]); m = ok & (np.hypot(xx, yy) < 4 * sg0 + 2)
    for k in range(25):
        x0, y0, sg = p; G = np.exp(-((xx - x0) ** 2 + (yy - y0) ** 2) / 2 / sg ** 2) / 2 / np.pi / sg ** 2; A = np.stack([G, np.ones_like(G)], -1)[m]; q = np.linalg.lstsq(A, s[m], rcond=None)[0]; f = q[0]; r2 = (xx - x0) ** 2 + (yy - y0) ** 2
        J = np.stack([G, np.ones_like(G), f * G * (xx - x0) / sg ** 2, f * G * (yy - y0) / sg ** 2, f * G * (r2 / sg ** 3 - 2 / sg)], -1)[m]; J = J if free else J[:, :4]; d = np.linalg.lstsq(J, s[m] - A @ q, rcond=None)[0]; st = np.clip(d[2:], -.6, .6); p[:len(st)] += st; p[2] = np.clip(p[2], .4 * sg0, 3 * sg0)
        if abs(st).max() < 1e-3: break
    return f, p[0], p[1], p[2]
def prepare(im, scale, verbose=1, rad=.18, tie_rad=1200, minstar=6):
    """Sky subtraction, seeing, noise, Gaia tie (offset, or offset + linear when there are enough stars), zero point."""
    a, bad, w = im['a'].astype(float), im['bad'], im['w']; ny, nx = a.shape; sky = np.median(a[~bad]); sd = 1.4826 * np.median(abs(a[~bad] - sky)); c = np.where(bad, 0, np.clip(a - sky, -3 * sd, 3 * sd)); g = (~bad).astype(float); L = max(31, int(round(16 / scale)) | 1)
    c = np.where(abs(c) > 2.5 * sd, 0, c); g2 = np.where(abs(np.where(bad, 0, a - sky)) > 2.5 * sd, 0, g); bg = uniform_filter(c, L) / np.maximum(uniform_filter(g2, L), .15); a = np.where(bad, 0, a - sky - bg); im['s'] = a; im['sd'] = 1.4826 * np.median(abs(a[~bad])); im['sky'] = sky
    ra, de, C, dm = place(im['jd'], im['site']); im['place'] = (ra, de); im['C'] = C; im['dm'] = dm; G = meas.gaia(round(ra, 2), round(de, 2), rad); yr = (im['jd'] - 2457389.) / 365.25
    gr = G[:, 0] + G[:, 2] * yr / 3.6e6 / np.cos(np.radians(G[:, 1])); gd = G[:, 1] + G[:, 3] * yr / 3.6e6; X, Y = w.all_world2pix(gr, gd, 0); n = int(round(5 / scale)); tree = cKDTree(np.c_[X, Y]); E, N = off(ra, de, gr, gd); R = []
    ok = (X > n + 2) & (X < nx - n - 3) & (Y > n + 2) & (Y < ny - n - 3) & (np.hypot(E, N) < tie_rad) & (G[:, 6] < 1.4) & (G[:, 4] < 20.3) & (G[:, 4] > im.get('gmin', 14.5)); fw0 = im.get('fwhm', 1.5 / scale) / 2.355
    for i in np.where(ok)[0]:
        if len(tree.query_ball_point([X[i], Y[i]], 6 / scale)) > 1: continue
        I, J = int(round(X[i])), int(round(Y[i])); s = a[J - n:J + n + 1, I - n:I + n + 1]; b = bad[J - n:J + n + 1, I - n:I + n + 1]
        if b[n - 4:n + 5, n - 4:n + 5].any() or b.mean() > .1: continue
        f, dx, dy, sg = gauss_fit(s, ~b, fw0); er = im['sd'] * math.sqrt(4 * math.pi) * sg
        if f > 12 * er and math.hypot(dx - X[i] + I, dy - Y[i] + J) < 2.5 / scale: R.append((i, X[i], Y[i], I + dx, J + dy, f, sg, f / er, s.max()))
    if len(R) < minstar: im['nstar'] = len(R); return im
    R = np.array(R); br = R[:, 7] > 25; br = br if br.sum() >= 5 else R[:, 7] > 12; im['sg'] = float(np.median(R[br, 6])); D = R[:, 3:5] - R[:, 1:3]; x0, y0 = map(float, w.all_world2pix(ra, de, 0)); u = (R[:, 1:3] - [x0, y0]) / 1000; fl = 0.004 / scale * 5
    wt = 1 / np.hypot(.03 / scale, im['sg'] / R[:, 7]) ; k = np.ones(len(R), bool); lin = len(R) >= 15; B = np.c_[np.ones(len(R)), u] if lin else np.ones((len(R), 1))
    for _ in range(10):
        q = np.linalg.lstsq(B[k] * wt[k, None], D[k] * wt[k, None], rcond=None)[0]; e = D - B @ q; s_ = 1.4826 * np.median(abs(e[k] * wt[k, None]), 0); k2 = (abs(e * wt[:, None]) < 3.5 * s_ + 1e-6).all(1)
        if (k2 == k).all(): break
        k = k2
    cv = np.linalg.inv((B[k] * wt[k, None]).T @ (B[k] * wt[k, None])); chi = (((e[k] * wt[k, None]) ** 2).sum(0) / max(k.sum() - B.shape[1], 1)); im['tie'] = (np.sqrt(cv[0, 0] * np.maximum(chi, 1)) * scale).tolist(); im['q'] = q; im['lin'] = lin; im['x0'] = (x0, y0); im['nstar'] = int(k.sum()); im['rms'] = (np.sqrt((e[k] ** 2).mean(0)) * scale).tolist(); im['shift0'] = (q[0] * scale).tolist()
    T = ps1(round(ra, 2), round(de, 2)); m = T[:, COL[im['filt']]]; ct = math.cos(math.radians(de)); tt = cKDTree(np.c_[T[:, 0] * ct, T[:, 1]]); ii = R[:, 0].astype(int); dd, j = tt.query(np.c_[G[ii, 0] * ct, G[ii, 1]]); ok = (dd < 1 / 3600) & k; ok[ok] &= (m[j[ok]] > 14) & (m[j[ok]] < 20.5)
    z = m[j[ok]] + 2.5 * np.log10(R[ok, 5]); zc = (T[j[ok], 2] - T[j[ok], 4]); im['zp'] = float(np.median(z)); im['zps'] = float(1.4826 * np.median(abs(z - im['zp']))); im['nzp'] = int(ok.sum()); im['zcol'] = (zc, z)
    im['S'] = 10 ** (.4 * (im['zp'] - MAG[im['filt']] - dm))               # expected counts of the object
    if verbose: print(im['name'][-34:], im['filt'], 'fwhm %.2f" sd %.1f stars %d rms %.3f %.3f tie %.3f %.3f shift %.2f %.2f zp %.2f +- %.2f (%d) S/N expected %.1f' % (im['sg'] * 2.355 * scale, im['sd'], im['nstar'], *im['rms'], *im['tie'], *im['shift0'], im['zp'], im['zps'], im['nzp'], im['S'] / im['sd'] / math.sqrt(4 * math.pi) / im['sg']), flush=True)
    return im
def topix(im, ra, de):
    x, y = im['w'].all_world2pix(ra, de, 0); u, v = (x - im['x0'][0]) / 1000, (y - im['x0'][1]) / 1000; q = im['q']; d = q[0] + (u[..., None] * q[1] + v[..., None] * q[2] if im['lin'] else 0); return x + d[..., 0] if im['lin'] else x + q[0, 0], y + d[..., 1] if im['lin'] else y + q[0, 1]
def stack(ims, half=66., g=.25, fixed=None, use=None):
    """Weighted sum on a grid of g arcsec that follows the predicted place (or stands at `fixed`). Returns score map pieces."""
    n = int(half / g); ax = np.arange(-n, n + 1) * g; N_, E_ = np.meshgrid(ax, ax, indexing='ij'); num = np.zeros(E_.shape); den = np.zeros(E_.shape); raw = np.zeros(E_.shape); rw = np.zeros(E_.shape); per = []
    for im in ims:
        r, d = im['place'] if fixed is None else fixed; R, D = tan(r, d, E_, N_); x, y = topix(im, R, D); sc = im['scale']; sg = im['sg'] * sc / g      # seeing in grid pixels
        inside = (x > 0) & (x < im['s'].shape[1] - 1) & (y > 0) & (y < im['s'].shape[0] - 1); v = map_coordinates(im['s'], [y, x], order=3, mode='constant') * (g / sc) ** 2; b = ~inside | (map_coordinates(im['bad'].astype(float), [y, x], order=1, mode='constant', cval=1.) > .02); v = np.where(b, 0, v); ok = (~b).astype(float); sd = im['sd'] * g / sc      # white noise per grid pixel area
        # matched filter with a Gaussian: score = S (P x d) / var, var per grid pixel = sd^2
        P = lambda q: gaussian_filter(q, sg, mode='constant', truncate=5.); s2 = sg / math.sqrt(2); W = im['S'] ** 2 * gaussian_filter(ok, s2, mode='constant', truncate=5.) / (4 * math.pi * sg ** 2) / sd ** 2; cov = gaussian_filter(ok, s2, mode='constant', truncate=5.); u = cov > .5; num += np.where(u, im['S'] * P(v) / sd ** 2, 0); den += np.where(u, W, 0); raw += np.where(b, 0, v * im['S'] / sd ** 2); rw += np.where(b, 0, im['S'] ** 2 / sd ** 2); n0 = n
        per.append(dict(name=im['name'], cov=float(cov[n0, n0]), w=float(W[n0, n0]) if cov[n0, n0] > .5 else 0., num=np.where(u, im['S'] * P(v) / sd ** 2, 0), den=np.where(u, W, 0), sg=sg, S=im['S'], sd=sd))
    A = np.where(den > 0, num / np.maximum(den, 1e-30), 0)      # brightness in units of the expected one
    Z = np.where(den > 0, num / np.sqrt(np.maximum(den, 1e-30)), 0); return dict(ax=ax, E=E_, N=N_, A=A, Z=Z, den=den, raw=np.where(rw > 0, raw / np.maximum(rw, 1e-30), 0), rw=rw, per=per, g=g, n=n)
def noise(st, excl=6.):
    """Robust scatter of the Z map away from sources (iterated clip) within 60"."""
    r = np.hypot(st['E'], st['N']); m = (st['den'] > .5 * np.median(st['den'][st['den'] > 0])) & (r < 60) & (r > excl); z = st['Z'][m]; c = np.median(z); s = 1.4826 * np.median(abs(z - c))
    for _ in range(8): k = abs(z - c) < 3 * s; c = np.median(z[k]); s = 1.4826 * np.median(abs(z[k] - c)) / .986
    return c, s
def peak(st, C, e0=0., n0=0., c=0., s=1., frame_ok=5.99):
    """Highest local maximum of (Z - c)/s inside the ellipse around (e0, n0); sub-pixel by parabola."""
    V = (st['Z'] - c) / s; iv = np.linalg.inv(C + np.eye(2) * FLOOR ** 2); dE, dN = st['E'] - e0, st['N'] - n0; chi = iv[0, 0] * dE ** 2 + 2 * iv[0, 1] * dE * dN + iv[1, 1] * dN ** 2; box = (abs(dE) < 4) & (abs(dN) < 4); j0, j1 = np.where(box.any(1))[0][[0, -1]]; i0, i1 = np.where(box.any(0))[0][[0, -1]]; v = V[j0:j1 + 1, i0:i1 + 1]; mx = maximum_filter(v, 3) == v; k = mx & (chi[j0:j1 + 1, i0:i1 + 1] < frame_ok)
    if not k.any(): return None
    j, i = np.unravel_index(np.argmax(np.where(k, v, -99)), v.shape); j += j0; i += i0
    if not (1 <= j < V.shape[0] - 1 and 1 <= i < V.shape[1] - 1): return None
    q = V[j - 1:j + 2, i - 1:i + 2]; dx = .5 * (q[1, 0] - q[1, 2]) / (q[1, 0] - 2 * q[1, 1] + q[1, 2] - 1e-12); dy = .5 * (q[0, 1] - q[2, 1]) / (q[0, 1] - 2 * q[1, 1] + q[2, 1] - 1e-12); dx, dy = np.clip([dx, dy], -.7, .7); return dict(sn=float(V[j, i]), E=float(st['ax'][i] + dx * st['g']), N=float(st['ax'][j] + dy * st['g']), chi2=float(chi[j, i]), A=float(st['A'][j, i]), i=int(i), j=int(j), at0=float(V[st['n'], st['n']]))
def width(st, E, N, sg_eff):
    """FWHM ratio of the source in the weighted raw stack to the star shape of the stack."""
    n = int(5 * sg_eff) + 3; i, j = int(round(E / st['g'])) + st['n'], int(round(N / st['g'])) + st['n']; s = st['raw'][j - n:j + n + 1, i - n:i + n + 1]; ok = st['rw'][j - n:j + n + 1, i - n:i + n + 1] > 0; f, dx, dy, sg = gauss_fit(s, ok, sg_eff); return sg / sg_eff, (i - st['n'] + dx) * st['g'], (j - st['n'] + dy) * st['g']
def inject(st, A, c, s, C, n=200, seed=3):
    """Copies with the same brightness at blank places: scatter of place and brightness (linear, so the filtered copy is added to the score map)."""
    rng = np.random.default_rng(seed); g = st['g']; V = (st['Z'] - c) / s; quiet = maximum_filter(np.abs(V), int(5 / g)) < 4; o = []; t = 0; h = int(4 / g); ax = np.arange(-h, h + 1) * g
    while len(o) < n and t < 20000:
        t += 1; e, q = rng.uniform(-55, 55, 2); i, j = int(round(e / g)) + st['n'], int(round(q / g)) + st['n']
        if math.hypot(e, q) < 6 or not quiet[j, i] or st['den'][j, i] < .6 * st['den'][st['n'], st['n']]: continue
        sl = (slice(j - h, j + h + 1), slice(i - h, i + h + 1)); add = 0; ee, nn = np.meshgrid(ax + (i - st['n']) * g - e, ax + (j - st['n']) * g - q)
        for p in st['per']: r2 = (ee ** 2 + nn ** 2) / g ** 2; add = add + np.where(p['den'][sl] > 0, p['S'] ** 2 / p['sd'] ** 2 * np.exp(-r2 / 4 / p['sg'] ** 2) / (4 * math.pi * p['sg'] ** 2), 0) * A
        nz = np.sqrt(np.maximum(st['den'][sl], 1e-30)); Z = V[sl] + add / nz / s; k = np.hypot(ee, nn) < 1.2; J, I = np.unravel_index(np.argmax(np.where(k, Z, -99)), Z.shape)
        if not (1 <= J < 2 * h and 1 <= I < 2 * h): continue
        w = Z[J - 1:J + 2, I - 1:I + 2]; dx = .5 * (w[1, 0] - w[1, 2]) / (w[1, 0] - 2 * w[1, 1] + w[1, 2] - 1e-12); dy = .5 * (w[0, 1] - w[2, 1]) / (w[0, 1] - 2 * w[1, 1] + w[2, 1] - 1e-12); o.append((ee[J, I] + np.clip(dx, -.7, .7) * g, nn[J, I] + np.clip(dy, -.7, .7) * g, Z[J, I]))
    o = np.array(o); return (1.4826 * np.median(abs(o - np.median(o, 0)), 0)).tolist() + [float(np.median(o[:, 2])), len(o)]
def run(name, ims, scale, verbose=1, half=66., lcut=.5):
    """The whole test for one night."""
    for im in ims: im['scale'] = scale; prepare(im, scale, verbose)
    good = [im for im in ims if 'S' in im]; st = stack(good, half); used = [(im, p) for im, p in zip(good, st['per']) if p['w'] > 0]; o = dict(night=name, n_images=len(ims), n_used=len(used))
    if not used: o['result'] = 'no unmasked image at the place'; print(name, o); return o, st, good
    keep = [u[0] for u in used]; st = stack(keep, half); c, s = noise(st); C = np.mean([im['C'] for im in keep], 0); p = peak(st, C, 0, 0, c, s); wt = np.array([q['w'] for q in st['per']]); wt /= wt.sum(); jd = float(sum(w * im['jd'] for w, im in zip(wt, keep))); sge = float(np.sqrt(sum(w * q['sg'] ** 2 for w, q in zip(wt, st['per']))))
    o.update(jd_mid=jd, utc_mid=Time(jd, format='jd').isot, images=[im['name'] for im in keep], filt=''.join(sorted({im['filt'] for im in keep})), expected=float(math.sqrt(st['den'][st['n'], st['n']]) / s), noise_scale=s, noise_zero=c, fwhm=sge * st['g'] * 2.355)
    if p is None: o['result'] = 'no peak in the ellipse'; print(name, o); return o, st, keep
    v = [float((q['num'] / np.sqrt(np.maximum(q['den'], 1e-30)))[p['j'], p['i']] / s) if q['den'][p['j'], p['i']] > 0 else None for q in st['per']]; r, wE, wN = width(st, p['E'], p['N'], sge); o.update(sn=p['sn'], at_place=p['at0'], dE=p['E'], dN=p['N'], chi2=p['chi2'], rel_flux=p['A'], per_image_sn=v, width_ratio=float(r), fitE=float(wE), fitN=float(wN))
    # shifted places: 50 on rings from 8" to 60"
    rng = np.random.default_rng(11); m = 0; q = []; good_ = st['den'] > .5 * st['den'][st['n'], st['n']]
    while len(q) < 50 and m < 5000:
        m += 1; t, R = rng.uniform(0, 2 * np.pi), math.sqrt(rng.uniform(8 ** 2, min(half - 6, 60) ** 2)); e, n_ = R * math.cos(t), R * math.sin(t); i, j = int(round(e / st['g'])) + st['n'], int(round(n_ / st['g'])) + st['n']
        if not good_[j, i]: continue
        z = peak(st, C, e, n_, c, s); q.append((z['sn'], width(st, z['E'], z['N'], sge)[0]) if z else (0, 0))
    lim = .4 if p['sn'] < 8 else .3; o['control_n'] = len(q); o['control_sn5'] = sum(z[0] >= 5 for z in q); o['control_pass'] = sum(z[0] >= 5 and abs(z[1] - 1) < lim for z in q); o['control_max'] = max(z[0] for z in q)
    if p['sn'] >= 4: o['inj'] = inject(st, p['A'], c, s, C)
    if verbose: print(name, {k: (np.round(v, 3).tolist() if isinstance(v, (float, list)) and k not in ('images', 'per_image_sn') else v) for k, v in o.items() if k not in ('images', 'per_image_sn')}, 'per image', [None if z is None else round(z, 1) for z in v], flush=True)
    return o, st, keep
