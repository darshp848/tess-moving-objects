#!/usr/bin/env python3
"""Stack ZTF difference images along an uncertain track (worker B).

Each image is matched-filtered with its own PSF, shifted to follow the track, and summed with
inverse-variance weights over a grid of distance and velocity error. The best S/N inside the
position error is compared with the best S/N in same-sized regions elsewhere in the same stack.
"""
import argparse, concurrent.futures as cf, io, json, math, os, re, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from archives import get, exposures, search_motion, orbit_from_motion, family, ephem, jpl_radec
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import map_coordinates, shift, uniform_filter
from scipy.signal import fftconvolve
from numba import njit, prange

ZP0, NZ = 25., {'zg': .5, 'zr': 0., 'zi': -.2}     # rough outer solar system colours, scaled to r


def load(x, ra, dec, half, inj=None):
    """Matched-filter numerator and denominator on a 1 arcsec grid centred on the nominal position."""
    m = re.match(r'(ztf_(\d{4})(\d{4})(\d{6})_.*)_sciimg', x['image'])
    base = 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s' % (m[2], m[3], m[4], m[1])
    f = fits.open(io.BytesIO(get(base + '_scimrefdiffimg.fits.fz', dict(center=f'{ra:.6f},{dec:.6f}', size=f'{2 * half + 30}arcsec', gzip='false'), timeout=9, tries=6).content))
    h = next(q for q in f if q.data is not None and q.data.ndim == 2)
    psf = fits.open(io.BytesIO(get(base + '_diffimgpsf.fits', timeout=9, tries=6).content))[0].data.astype(float); psf /= psf.sum()
    d = h.data.astype(float); d[~np.isfinite(d)] = np.nan
    if inj is not None:                        # sources of given r magnitude at offsets (arcsec east, north) from the nominal place
        rm, off = inj; f0 = 10 ** (-.4 * (rm + NZ.get(x['filt'], 0) - h.header['MAGZP'])); H = psf.shape[0] // 2
        for px, py in zip(*WCS(h.header).world_to_pixel_values(ra + off[:, 0] / 3600 / math.cos(math.radians(dec)), dec + off[:, 1] / 3600)):
            ix, iy = int(round(px)), int(round(py))
            if H < ix < d.shape[1] - H - 1 and H < iy < d.shape[0] - H - 1: d[iy - H:iy + H + 1, ix - H:ix + H + 1] += f0 * shift(psf, (py - iy, px - ix), order=1)
    med = np.nanmedian(d); sd = 1.4826 * np.nanmedian(abs(d - med)); bad = ~np.isfinite(d) | (abs(d - med) > 40 * sd)
    if bad.mean() > .5: raise ValueError('mostly blank')
    q2 = np.where(bad, 0, np.clip(d - med, -5 * sd, 5 * sd)) ** 2          # noise is higher around bright stars
    loc = np.sqrt(uniform_filter(q2, 15) / np.maximum(uniform_filter((~bad).astype(float), 15), .1)); sd = np.maximum(sd, loc)
    s = 10 ** (.4 * (h.header['MAGZP'] - ZP0 - NZ.get(x['filt'], 0))); w = np.where(bad, 0, 1 / sd ** 2); d = np.where(bad, 0, d - med)
    k = psf[::-1, ::-1]
    psi = s * fftconvolve(d * w, k, 'same'); phi = s * s * np.clip(fftconvolve(w, k * k, 'same'), 0, None)
    m5 = ZP0 - 2.5 * math.log10(5 / math.sqrt(max(np.median(phi[~bad]), 1e-9)))
    if not 17.5 < m5 < 21.7: raise ValueError(f'image depth {m5:.1f} not credible (blank fill or cloud)')
    e = phi < .3 * np.median(phi[~bad]); psi[e] = 0; phi[e] = 0          # image edges and masked places
    n = np.arange(-half, half + 1.); E, N = np.meshgrid(n, n)
    X, Y = WCS(h.header).world_to_pixel_values(ra + E / 3600 / math.cos(math.radians(dec)), dec + N / 3600)
    return [map_coordinates(q, [Y, X], order=1, cval=0).astype('f4') for q in (psi, phi)]


@njit(parallel=True, fastmath=True, cache=True)
def stack(psi, phi, sx, sy, pad):
    """Best S/N over trials at each position. sx, sy: shift in pixels per trial and image."""
    T, F = sx.shape; n = psi.shape[1] - 2 * pad
    sn, bt = np.zeros((n, n), np.float32) - 99, np.zeros((n, n), np.int32)
    for y in prange(n):
        for t in range(T):
            a, b = np.zeros(n, np.float32), np.zeros(n, np.float32)
            for f in range(F):
                r, c = y + pad + sy[t, f], pad + sx[t, f]
                for x in range(n): a[x] += psi[f, r, c + x]; b[x] += phi[f, r, c + x]
            for x in range(n):
                if b[x] > 0:
                    v = a[x] / math.sqrt(b[x])
                    if v > sn[y, x]: sn[y, x] = v; bt[y, x] = t
    return sn, bt


<<<<<<< HEAD
def run(ra, dec, mjd, rate, pa, days=10., epos=15., evel=1., nmax=40, rlim=(6., 60.), clip=8., fine=None, inject=None, seed=1, skip=(0, 1), gap=0., verbose=True):
=======
def run(ra, dec, mjd, rate, pa, days=10., epos=15., evel=1., nmax=40, rlim=(6., 60.), clip=8., fine=None, inject=None, seed=1, verbose=True):
>>>>>>> origin/lead
    """epos: position error radius (arcsec). evel: velocity error (arcsec/day, each axis)."""
    if fine is None:
        rows, _ = search_motion(ra, dec, mjd, rate, pa, None, days)
        fine = family(ra, dec, mjd, rate, pa, np.geomspace(rlim[0], rlim[1], 400))
    else:                                      # orbits supplied by the caller (peak_check.py): list of (distance, elements)
        rows = {}
        for i in np.unique(np.linspace(0, len(fine) - 1, 5).astype(int)):
            for x in exposures(fine[i][1], mjd - days, mjd + days): rows.setdefault((x['archive'], x['image']), x)
        rows = sorted(rows.values(), key=lambda x: x['mjd'])
    rows = [x for x in rows if x['archive'] == 'ztf']
<<<<<<< HEAD
    rows = [x for x in rows if abs(x['mjd'] - mjd) >= gap][skip[0]::skip[1]]
=======
>>>>>>> origin/lead
    if len(rows) < 3: return dict(n=len(rows), note='fewer than 3 images')
    t = np.array([x['mjd'] for x in rows])
    # distances so close together that neighbours differ by at most 2 arcsec in any image
    if not fine: return dict(n=len(rows), note='no bound orbit in the distance range')
    Q = np.array([ephem(el, t, 'ztf')[:2] for _, el in fine]); mid = len(fine) // 2; R, D = Q[mid]; cd = np.cos(np.radians(D))
    xy = np.stack([((Q[:, 0] - R + 180) % 360 - 180) * cd, Q[:, 1] - D], 1) * 3600; dist = [0]
    for i in range(1, len(fine)):
        if np.abs(xy[dist] - xy[i]).max((1, 2)).min() > 2: dist.append(i)
    curv = xy[dist]
    dt = t - mjd; vmax = evel; step = 1.5 / max(1., np.abs(dt).max())
    v = np.arange(-math.ceil(vmax / step), math.ceil(vmax / step) + 1) * step
    tr = [(i, a, b) for i in range(len(dist)) for a in v for b in v]
    sx = np.array([np.rint(curv[i, 0] + a * dt) for i, a, b in tr]).astype(np.int64)
    sy = np.array([np.rint(curv[i, 1] + b * dt) for i, a, b in tr]).astype(np.int64)
    pad = int(max(abs(sx).max(), abs(sy).max())) + 1; reg = int(math.ceil(epos)); inner = 5 * reg + 10; half = inner + pad
    if half > 600: raise ValueError(f'error region too large ({half} arcsec); use fewer days or a smaller error')
    if len(rows) > nmax:
        idx = np.unique(np.linspace(0, len(rows) - 1, nmax).astype(int))
        rows = [rows[i] for i in idx]; sx, sy, R, D = sx[:, idx], sy[:, idx], R[idx], D[idx]
    if inject:                                 # one source in each control region, on a random allowed track
        q = np.random.default_rng(seed); inj = []; m = (5 * reg + 10 - reg) // (2 * reg); tt = np.array([x['mjd'] for x in rows]) - mjd
        for j in range(-m, m + 1):
            for i in range(-m, m + 1):
                if i == j == 0: continue
                k, a, b = tr[q.integers(len(tr))]; ph, rr = q.uniform(0, 2 * np.pi), .6 * reg * math.sqrt(q.uniform())
                C = curv[k] if len(curv[k][0]) == len(rows) else curv[k][:, idx]
                inj.append([2 * reg * i + rr * math.cos(ph) + C[0] + .8 * a * tt, 2 * reg * j + rr * math.sin(ph) + C[1] + .8 * b * tt])
        inj = np.array(inj)                    # source, axis, image
    def one(i):
        try: return load(rows[i], R[i], D[i], half, (inject, inj[:, :, i]) if inject else None)
        except Exception as e: return f'{type(e).__name__}: {e}'[:90]
    with cf.ThreadPoolExecutor(6) as ex: z = list(ex.map(one, range(len(rows))))
    ok = [i for i, q in enumerate(z) if not isinstance(q, str)]
    if verbose and len(ok) < len(rows): print('  skipped', len(rows) - len(ok), next(q for q in z if isinstance(q, str)))
    if len(ok) < 3: return dict(n=len(ok), note='fewer than 3 usable images')
    psi, phi = (np.array([z[i][k] for i in ok]) for k in (0, 1))
    # a source at one sky place in many images is a star residual, not the target: clip single images
    s1 = psi / np.sqrt(np.maximum(phi, 1e-12)); cov = (phi > 0).mean((1, 2))
    norm = np.array([1.4826 * np.median(abs(q[p > 0])) if c > .2 else 0 for q, p, c in zip(s1, phi, cov)])
    good = norm > .3; phi[~good] = 0; psi[~good] = 0; norm = np.maximum(norm, 1)             # images that barely touch the area
    if good.sum() < 3: return dict(n=int(good.sum()), note='fewer than 3 usable images')
    phi /= (norm ** 2)[:, None, None]; psi /= (norm ** 2)[:, None, None]; s1 /= norm[:, None, None]
    m = abs(s1) > clip; psi[m] = 0; phi[m] = 0
    sn, bt = stack(psi, phi, sx[:, ok], sy[:, ok], pad)
    c = sn.shape[0] // 2; best = []
    g = range(-(c - reg) // (2 * reg) * 1, (c - reg) // (2 * reg) + 1)
    yy, xx = np.mgrid[-reg:reg + 1, -reg:reg + 1]; disk = xx ** 2 + yy ** 2 <= reg ** 2
    for j in g:
        for i in g:
            y0, x0 = c + 2 * reg * j, c + 2 * reg * i
            if y0 - reg < 0 or x0 - reg < 0 or y0 + reg >= sn.shape[0] or x0 + reg >= sn.shape[0]: continue
            q = np.where(disk, sn[y0 - reg:y0 + reg + 1, x0 - reg:x0 + reg + 1], -99); k = np.unravel_index(q.argmax(), q.shape)
            best.append((i == 0 and j == 0, float(q[k]), y0 - reg + k[0], x0 - reg + k[1]))
    if inject:                                 # found = right place (3 arcsec, median over the images) in its region
        W = [f for f in range(len(ok)) if good[f]]; n = 0; res = []
        for b in best:
            if b[0]: continue
            k = bt[b[2], b[3]]; e = np.median(np.hypot(sx[k, ok][W] + b[3] - c - inj[n, 0, ok][W], sy[k, ok][W] + b[2] - c - inj[n, 1, ok][W])); res.append((round(b[1], 1), round(float(e), 1))); n += 1
        return dict(n=len(W), inject=inject, results=sorted(res, reverse=True))
    on = next(b for b in best if b[0]); off = np.array([b[1] for b in best if not b[0]])
    T = tr[bt[on[2], on[3]]]; F = sum(psi[f, on[2] + pad + sy[bt[on[2], on[3]], ok[f]], on[3] + pad + sx[bt[on[2], on[3]], ok[f]]] for f in range(len(ok)))
    W = sum(phi[f, on[2] + pad + sy[bt[on[2], on[3]], ok[f]], on[3] + pad + sx[bt[on[2], on[3]], ok[f]]] for f in range(len(ok)))
    k = bt[on[2], on[3]]; use = [f for f in range(len(ok)) if good[f]]; E = sx[k, ok] + on[3] - c; N = sy[k, ok] + on[2] - c
    track = [[round(rows[ok[f]]['mjd'], 5), round(float(R[ok[f]] + E[f] / 3600 / math.cos(math.radians(D[ok[f]]))), 5), round(float(D[ok[f]] + N[f] / 3600), 5),
              round(float(s1[f, on[2] + pad + sy[k, ok[f]], on[3] + pad + sx[k, ok[f]]]), 1)] for f in use]       # MJD, RA, Dec, S/N per image
    return dict(n=int(good.sum()), track=track, sn=round(on[1], 1), off_max=round(float(off.max()), 1), off_med=round(float(np.median(off)), 1), n_off=len(off),
                dx=int(on[3] - c), dy=int(on[2] - c), dvx=round(float(T[1]), 2), dvy=round(float(T[2]), 2), r=round(float(fine[dist[T[0]]][0]), 1), trials=len(tr), ndist=len(dist),
                rmag=round(ZP0 - 2.5 * math.log10(float(F / W)), 2) if F > 0 else None, lim5=round(ZP0 - 2.5 * math.log10(5 / math.sqrt(W)), 2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--motion', nargs=5, type=float, metavar=('RA', 'DEC', 'MJD', 'ARCSEC_PER_H', 'PA'))
    p.add_argument('--test', help='NAME@MJD: known object, start values blurred by random errors'); p.add_argument('--seed', type=int, default=1)
    p.add_argument('--shift', type=float, default=0, help='test on a place this many arcsec north of the object')
    p.add_argument('--days', type=float, default=10); p.add_argument('--epos', type=float, default=15); p.add_argument('--evel', type=float, default=1.)
    p.add_argument('--r', nargs=2, type=float, default=[6, 60])
    a = p.parse_args()
    if a.test:
        n, t0 = a.test.split('@'); t0 = float(t0); j = jpl_radec(n, [t0 - 3, t0, t0 + 3]); q = np.random.default_rng(a.seed)
        cd = math.cos(math.radians(j[1, 1])); vx, vy = (j[2, 0] - j[0, 0]) * cd * 600, (j[2, 1] - j[0, 1]) * 600       # arcsec/day
        ex, ey = q.normal(0, a.epos / 2.5, 2); ux, uy = q.normal(0, a.evel / 2.5, 2)
        m = [j[1, 0] + ex / 3600 / cd, j[1, 1] + (ey + a.shift) / 3600, t0, math.hypot(vx + ux, vy + uy) / 24, math.degrees(math.atan2(vx + ux, vy + uy)) % 360]
        r = run(*m, a.days, a.epos, a.evel, rlim=a.r); r.update(name=n, shift=a.shift, V=float(j[1, 4]), true_dx=round(-ex), true_dy=round(-ey - a.shift), true_dv=[round(-ux, 2), round(-uy, 2)])
    else: r = run(*a.motion, a.days, a.epos, a.evel, rlim=a.r)
    print(json.dumps(r))
