"""Step 1, R5: point-like or spread out. Injections of point sources (5 x flux) before cleaning. usage: step1b.py SECTOR"""
import sys, json, pickle, numpy as np, rev, step1
from scipy.optimize import curve_fit
from scipy.ndimage import maximum_filter
sec = int(sys.argv[1]); c = dict(step1.CFG[sec], sec=sec)
s1 = json.load(open(f'step1_s{sec}.json')); F = s1['flux']; p = np.array(s1['track']); P = s1['P_used']
geo = np.load(rev.D + f'tess_geo_s{sec}.npy')
r0 = rev.load_raw(c['tag'], c['xlo'], c['xhi'])
par, radec, J = rev.par_term(r0, c['x'], c['y'], c['dist'], geo)
tb = r0['t']
# star widths from the time-median image
med = np.median(rev.sky_sub2(r0['cube'])[::4], axis=0)
mx = maximum_filter(med, 13)
ys, xs = np.where((med == mx) & (med > 60) & (med < 3000))
def g2(X, A, x0, y0, sx, sy, b):
    x, y = X; return (A * np.exp(-(x - x0) ** 2 / 2 / sx ** 2 - (y - y0) ** 2 / 2 / sy ** 2) + b).ravel()
sw = []
for y, x in zip(ys, xs):
    if y < 6 or x < 6 or y > med.shape[0] - 7 or x > med.shape[1] - 7: continue
    cut = med[y - 4:y + 5, x - 4:x + 5]; yy, xx = np.mgrid[-4:5, -4:5]
    try:
        po, _ = curve_fit(g2, (xx, yy), cut.ravel(), p0=[cut.max(), 0, 0, 0.9, 0.9, np.median(cut)])
        if abs(po[1]) < 1 and abs(po[2]) < 1 and 0.4 < abs(po[3]) < 2 and 0.4 < abs(po[4]) < 2: sw.append((abs(po[3]), abs(po[4])))
    except Exception: pass
sw = np.array(sw); sx0, sy0 = np.median(sw, axis=0); print('stars', len(sw), 'median sigma x,y', sx0, sy0, 'spread', sw.std(0), flush=True)
rng = np.random.default_rng(5)
offs = [(float(rng.uniform(-40, 40)), float(s * rng.uniform(25, 60))) for s in (1, -1) * 5]
def pos(tt, off):
    dt = tt - c['tref']
    x = p[0] + p[2] * dt + 0.5 * p[4] * dt ** 2 + P * np.interp(tt, tb, par[:, 0]) + off[0]
    y = p[1] + p[3] * dt + 0.5 * p[5] * dt ** 2 + P * np.interp(tt, tb, par[:, 1]) + off[1]
    return x, y
def inject(ta, tbb, sub, y0, xlo):
    for off in offs:
        for tt in np.linspace(ta, tbb, 7)[1::2]:
            x, y = pos(tt, off); xi = int(round(x - xlo)); yi = int(round(y - y0))
            if yi < 6 or xi < 6 or yi > sub.shape[0] - 7 or xi > sub.shape[1] - 7: continue
            yy, xx = np.mgrid[yi - 5:yi + 6, xi - 5:xi + 6]
            g = np.exp(-(xx - (x - xlo)) ** 2 / 2 / sx0 ** 2 - (yy - (y - y0)) ** 2 / 2 / sy0 ** 2) / (2 * np.pi * sx0 * sy0)
            sub[yi - 5:yi + 6, xi - 5:xi + 6] += 5 * F * g / 3
r = rev.clean(rev.load_raw(c['tag'], c['xlo'], c['xhi'], inject=inject))
def width(img):
    n = img.shape[0]; h = (n - 1) / 4; yy, xx = np.mgrid[0:n, 0:n]; xx = (xx - (n - 1) / 2) / 2; yy = (yy - (n - 1) / 2) / 2
    k = (np.abs(xx) <= 5) & (np.abs(yy) <= 5)
    po, cov = curve_fit(lambda X, A, x0, y0, sx, sy, b: g2(X, A, x0, y0, sx, sy, b), (xx[k], yy[k]), img[k], p0=[img.max(), 0, 0, 1.2, 1.2, 0])
    er = np.sqrt(np.diag(cov)) * 2  # pixels oversampled 2x2 and correlated: errors widened by 2
    return dict(A=float(po[0]), x0=float(po[1]), y0=float(po[2]), sx=float(abs(po[3])), sy=float(abs(po[4])), sx_err=float(er[3]), sy_err=float(er[4]), flux=float(po[0] * 2 * np.pi * abs(po[3] * po[4])))
x, y = pos(tb, (0, 0))
img = rev.shift_add(r, x, y); obj = width(img); np.save(f'step1b_s{sec}_obj.npy', img)
inj = []
for off in offs:
    xo, yo = pos(tb, off)
    try: inj.append(width(rev.shift_add(r, xo, yo)))
    except Exception as e: print('inj fit failed', off, e)
ix = np.array([i['sx'] for i in inj]); iy = np.array([i['sy'] for i in inj]); ifl = np.array([i['flux'] for i in inj])
# aperture growth: flux within radius 1.5, 3, 5 px relative (curve of growth), object vs injections
def cog(img):
    n = img.shape[0]; yy, xx = np.mgrid[0:n, 0:n]; rr = np.hypot((xx - (n - 1) / 2) / 2, (yy - (n - 1) / 2) / 2)
    bg = np.median(img[(rr > 7) & (rr < 10)])
    return [float((img[rr <= a] - bg).sum() / 4) for a in (1.5, 3.0, 5.0)]
cobj = cog(img); cinj = np.array([cog(rev.shift_add(r, *pos(tb, off))) for off in offs])
out = dict(sector=sec, star_sigma=[float(sx0), float(sy0)], n_stars=len(sw), obj=obj, inj_sx=[float(ix.mean()), float(ix.std())], inj_sy=[float(iy.mean()), float(iy.std())], inj_flux_recovered_over_injected=[float(ifl.mean() / (5 * F)), float(ifl.std() / (5 * F))],
           obj_flux_gauss=obj['flux'], nsig_x=float((obj['sx'] - ix.mean()) / np.hypot(ix.std(), obj['sx_err'])), nsig_y=float((obj['sy'] - iy.mean()) / np.hypot(iy.std(), obj['sy_err'])),
           cog_obj_r1p5_3_5=cobj, cog_inj_mean=cinj.mean(0).tolist(), cog_inj_std=cinj.std(0).tolist(), ratio_obj_5_over_1p5=cobj[2] / cobj[0], ratio_inj_5_over_1p5=[float((cinj[:, 2] / cinj[:, 0]).mean()), float((cinj[:, 2] / cinj[:, 0]).std())])
# flux in 12 time pieces: object and injections (do the injections lose flux where the object does?)
def pieces(xo, yo):
    n, ins = rev.interp(r['num'], xo, yo, r); dn, _ = rev.interp(r['den'], xo, yo, r); res = []
    for q in np.array_split(np.where(ins)[0], 12): res.append(float(n[q].sum() / dn[q].sum()))
    return res
pobj = pieces(x, y); pinj = np.array([pieces(*pos(tb, off)) for off in offs]) / (5 * F)
out['pieces_obj_flux'] = pobj; out['pieces_inj_ratio_mean'] = pinj.mean(0).tolist(); out['pieces_inj_ratio_sd'] = pinj.std(0).tolist()
print(json.dumps(out, indent=1)); json.dump(out, open(f'step1b_s{sec}.json', 'w'), indent=1)
