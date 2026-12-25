"""Chance count for the Mosaic3 image: random places without a bright source; highest S/N within 1.5 arcsec at 5 or more there, and nothing (under 3.5) at the same place in a DECam z image of another night."""
import sys, json, pickle; sys.path.insert(0, 'link/code'); import measure1 as M, __main__; __main__.PSF = M.PSF; import numpy as np
f, g = [pickle.load(open(f'/tmp/w/m/out/{k}.pkl', 'rb')) for k in ('k4m_160126_032550', 'decam_181105_790930')]
o = f['ob']; d = f['data']; ny, nx = d.shape; from concurrent.futures import ThreadPoolExecutor
S = [q for q in o if 100 < q['x'] < nx - 100 and 100 < q['y'] < ny - 100]; n = len(S); bl = M.blanks(f, 2000, 2000, 250, rmax=1500); r = max(1.5 * f['fwhm'], 4); sd = M.scatter(np.array([M.forced(f, f['psf'], a, b, r) for a, b in bl]))[0]
X, Y = M.apply(f['t'], np.array([q['x'] for q in S]), np.array([q['y'] for q in S])); ra, de = M.untan(X, Y, f['r0'], f['d0']); tot = lone = on = 0; L = []
gx, gy = M.invert(g['t'], *M.tan(ra, de, g['r0'], g['d0']), *np.median(g['st'][:, :2], 0)); l = g['lim']; bg = M.blanks(g, 1000, 3900, 150); rg = max(1.5 * g['fwhm'], 4); sg = M.scatter(np.array([M.forced(g, g['psf'], a, b, rg) for a, b in bg]))[0]
for q, x, y in zip(S, gx, gy):
    if not (l[0] + 10 < x < l[1] - 10 and l[2] + 10 < y < l[3] - 10): continue
    s = M.forced(f, f['psf'], q['x'], q['y'], r) / sd
    if not s >= 5: continue
    on += 1; v = max((M.forced(g, g['psf'], x + a, y + b, rg) / sg for a in np.arange(-3, 3.1, 1) for b in np.arange(-3, 3.1, 1)), default=np.nan)
    if v < 3.5: 
        w = M.fitstar(f, f['psf'], q['x'], q['y'], r, width=True); L.append((round(float(q['x'])), round(float(q['y'])), round(float(s), 1), round(float(v), 1), round(w['w'], 2) if w else None))
area = (l[1] - l[0]) * (l[3] - l[2]) * g['scale']**2 / 3600
gxy = [(a, b) for a in np.linspace(100, nx - 100, 60) for b in np.linspace(100, ny - 100, 60)]; A, B = M.apply(f['t'], np.array([p[0] for p in gxy]), np.array([p[1] for p in gxy])); r1, d1 = M.untan(A, B, f['r0'], f['d0']); u, v = M.invert(g['t'], *M.tan(r1, d1, g['r0'], g['d0']), *np.median(g['st'][:, :2], 0)); ok = (u > l[0] + 10) & (u < l[1] - 10) & (v > l[2] + 10) & (v < l[3] - 10); area = ok.mean() * (nx - 200) * (ny - 200) * f['scale']**2 / 3600
good = [q for q in L if q[4] and .7 <= q[4] <= 1.4]; out = dict(sources_sn5=on, vanished=L, vanished_starlike=len(good), area_arcmin2=round(float(area), 1), expected_in_1p5_arcsec=round(len(good) / area * np.pi * 1.5**2 / 3600, 6)); print(out); json.dump(out, open('link/work/A11_chance_mosaic.json', 'w'), indent=1)
