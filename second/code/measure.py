"""Second measurement: one image. measure.py WORKDIR ID ... -> WORKDIR/out/<id>.json, .png. Star shape, tie and planted copies: functions of mpc1_code1.py."""
import sys, os, json, glob, csv, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mpc1_code1 as M; from mpc1_code1 import *; W = sys.argv[1] + '/'
IM = {g['id']: g for g in json.load(open('second/images.json'))}; PR = {}
for v in json.load(open('second/predicted.json')).values(): PR.update(v['places'])
FLOOR = {'T14': .02, 'F51': .03, '809': .03, 'I41': .05, 'G96': .10}; RMIN = {'I41': 1.5, 'G96': 1.5}
def crop(d, w, x, y, h):
    x0, y0 = int(max(0, x - h)), int(max(0, y - h)); x1, y1 = int(min(d.shape[1], x + h)), int(min(d.shape[0], y + h)); return d[y0:y1, x0:x1].astype(float), w[y0:y1, x0:x1]
def load(i):
    g, p = IM[i], PR[i]; f = dict(stn=g['stn'], band=g['band'], order=(1, 2, 3), R=3.)
    if g['stn'] == 'T14':
        best = None
        for x in fits.open(W + (f'big/{i}.fits' if os.path.exists(W + f'big/{i}.fits') and os.path.getsize(W + f'big/{i}.fits') > 1e6 else f'img/{i}.fits')):
            if x.data is None or x.data.ndim != 2: continue
            w = WCS(x.header); a, b = map(float, w.all_world2pix(p['ra'], p['dec'], 0)); m = min(a, x.shape[1] - a, b, x.shape[0] - b)
            if best is None or m > best[0]: best = (m, x, w)
        m, x, w = best; d = x.data.astype(float); mask = (d <= 1) | (d > 60000); f.update(chip=x.name if x.name != 'PRIMARY' else x.header.get('EXTNAME', 'one chip'), gain=x.header['GAIN'], sat=45000, R=60. if g['utc_mid'] < '2016-06' else 12., header_edge=m)
    elif g['stn'] == 'F51':
        x = fits.open(W + f'img/{i}.fits')[1]; w = WCS(x.header); a, b = map(float, w.all_world2pix(p['ra'], p['dec'], 0)); d, w = crop(x.data, w, a, b, 1100); mask = ~np.isfinite(d); f.update(chip='warp', gain=x.header.get('CELL.GAIN', 1.), sat=40000)
    elif g['stn'] == '809': x = fits.open(W + f'img/{i}.fits')[0]; d = x.data.astype(float); w = WCS(x.header); mask = ~np.isfinite(d) | (d > 55000); f.update(chip=x.header['EXTNAME'], gain=x.header['GAIN'], sat=40000)
    elif g['stn'] == 'I41': x = fits.open(W + f'img/{i}')[0]; d = x.data.astype(float); w = WCS(x.header); mask = ~np.isfinite(d) | (d > 50000); f.update(chip=i[-15:-12], gain=x.header['GAIN'], sat=45000)
    elif g['stn'] == 'G96': x = fits.open(W + f"css/{g['object']}_{i}.fits")[0]; d = x.data.astype(float); w = WCS(x.header); mask = ~np.isfinite(d) | (d <= 0) | (d > 50000); f.update(chip='cutout', gain=x.header['GAIN'], sat=40000)
    f['scale'] = float(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))) * 3600
    good = ~mask; f['lim'] = (np.where(good.mean(0) > .15)[0][[0, -1]].tolist() + np.where(good.mean(1) > .15)[0][[0, -1]].tolist())
    dd = np.where(mask, 0, d).astype(np.float32).copy(order='C'); bk = sep.Background(dd, mask=mask, bw=64, bh=64); s = d - bk.back(); s[mask] = 0
    f.update(data=s.astype(float), mask=mask, rms=bk.rms().astype(float), wcs=w, mid=Time(g['utc_mid'].rstrip('Z'), scale='utc')); f['var'] = f['rms']**2 + np.clip(gaussian_filter(s, .7), 0, None) / f['gain']; return f
def prep(f, i, gaiafile):
    p = PR[i]; base = M.W; M.W = W; os.makedirs(W + 'cat', exist_ok=True); gg = gaia(i, f['mid'].decimalyear); M.W = base; f['G'] = gg
    f['r0'], f['d0'] = p['ra'], p['dec']; sc = f['scale']; dd = f['data'].astype(np.float32).copy(order='C'); ob = sep.extract(dd, 3., err=f['rms'].astype(np.float32).copy(order='C'), mask=f['mask'], minarea=5 if sc < .6 else 3, deblend_cont=.005)
    hl, _ = sep.flux_radius(dd, ob['x'], ob['y'], np.full(len(ob), max(5, 2.4 / sc)), .5, mask=f['mask'], normflux=ob['flux']); ny, nx = dd.shape; gx, gy = f['wcs'].all_world2pix(gg['ra'], gg['dec'], 0, quiet=True)
    near = (gx > -50) & (gx < nx + 50) & (gy > -50) & (gy < ny + 50); sel = near & (gg['g'] < 20.5); br = np.argsort(-ob['flux'])[:200]; R = f['R'] / sc
    dX = (ob['x'][br][:, None] - gx[sel][None]).ravel(); dY = (ob['y'][br][:, None] - gy[sel][None]).ravel(); k = (abs(dX) < R) & (abs(dY) < R); T = cKDTree(np.c_[dX[k], dY[k]]); n = np.array([len(a) for a in T.query_ball_point(T.data, max(1.2, .6 / sc))]); c = np.median(T.data[T.query_ball_point(T.data[n.argmax()], max(1.2, .6 / sc))], 0)
    f['shift'] = (c * sc).tolist(); f['votes'] = int(n.max()); tr = cKDTree(np.c_[ob['x'], ob['y']]); X, Y = tan(gg['ra'], gg['dec'], f['r0'], f['d0']); px, py = gx + c[0], gy + c[1]
    for it in range(3):
        dist, j = tr.query(np.c_[px, py]); m = near & (dist < max(1.5, (1. if it == 0 else .5) / sc)) & (gg['g'] < 20.5)
        A = np.c_[np.ones(m.sum()), gx[m], gy[m]]; B = np.c_[np.ones(len(gx)), gx, gy]; ro = lambda v: least_squares(lambda c: A / [1, 1000, 1000] @ c - v, np.linalg.lstsq(A / [1, 1000, 1000], v, rcond=None)[0], loss='soft_l1', f_scale=.3).x / [1, 1000, 1000]
        px, py = B @ ro(ob['x'][j[m]]), B @ ro(ob['y'][j[m]])
    dist, j = tr.query(np.c_[px, py]); l = f['lim']; m = near & (dist < max(1.2, .5 / sc)) & gg['ok'] & (px > l[0] + 8) & (px < l[1] - 8) & (py > l[2] + 8) & (py < l[3] - 8); idx = np.where(m)[0]; j = j[idx]
    peak = np.array([f['data'][max(0, int(y) - 2):int(y) + 3, max(0, int(x) - 2):int(x) + 3].max() for x, y in zip(ob['x'][j], ob['y'][j])]); f['fw0'] = max(1.8, 2 * np.median(hl[j][ob['flag'][j] == 0]))
    iso = np.array([not any(ob['flux'][q] > .1 * ob['flux'][a] for q in tr.query_ball_point([ob['x'][a], ob['y'][a]], 3. * f['fw0']) if q != a) for a in j]); clean = np.array([not f['mask'][max(0, int(y - f['fw0'])):int(y + f['fw0']) + 2, max(0, int(x - f['fw0'])):int(x + f['fw0']) + 2].any() for x, y in zip(ob['x'][j], ob['y'][j])])
    sn = ob['peak'][j] / f['rms'][ob['y'][j].astype(int), ob['x'][j].astype(int)]; hh = hl[j] / (f['fw0'] / 2)
    for lo in (40, 20, 10):
        ps = np.where(iso & clean & (peak < f['sat']) & (sn > lo) & (hh < 1.3) & (hh > .7))[0]
        if len(ps) >= 12: break
    ps = ps[np.argsort(-peak[ps])][:30]; f['psf'], f['npsf'] = build_psf(f, ob['x'][j[ps]], ob['y'][j[ps]]); fw = f['fwhm'] = f['psf'].fwhm(); rows = []
    for a, q, pk, s_, is_, cl in zip(j, idx, peak, sn, iso, clean):
        if pk > f['sat'] or s_ < 6 or not is_ or not cl: continue
        z = fitstar(f, f['psf'], ob['x'][a], ob['y'][a], max(1.5 * fw, 3), flat=False)
        if z is None or z['flux'] <= 0: continue
        e = fw / 2.35 / (s_ * 1.5) * sc; rows.append((z['x'], z['y'], X[q], Y[q], 1 / (e**2 + gg['s'][q]**2 + .01**2), z['flux'], gg['ra'][q], gg['dec'][q], gg['g'][q], s_))
    f['st'] = np.array(rows); f['ob'] = ob; f['tr'] = tr; f['orders'] = f['order']; f['nd'] = np.array([ob['npix'].max()]); return f
def best(f, x, y, r, rad):
    s = f['scale'] * .7 if f['scale'] < .5 else f['scale'] * .45; g = np.arange(-r, r + 1e-6, s) / f['scale']; v = [(forced(f, f['psf'], x + a, y + b, rad), x + a, y + b) for a in g for b in g if np.hypot(a, b) * f['scale'] <= r]; v = [q for q in v if np.isfinite(q[0])]; return max(v) if v else None
def measure(i):
    g, p = IM[i], PR[i]; f = prep(load(i), i, None); S, sc, fw, psf = f['st'], f['scale'], f['fwhm'], f['psf']; rad = max(1.5 * fw, 3.); r = max(RMIN.get(g['stn'], .7), 3 * p['ell'][0]); med = np.median(S[:, :2], 0)
    t = tie(*S[:, :5].T, f['orders'], *med); x0, y0 = [v[0] for v in invert(t, 0., 0., *med)]; t = f['t'] = tie(*S[:, :5].T, f['orders'], x0, y0); l = f['lim']; edge = float(min(x0 - l[0], l[1] - x0, y0 - l[2], l[3] - y0))
    o = dict(id=i, object=g['object'], stn=g['stn'], band=g['band'], utc_mid=g['utc_mid'], exptime=g['exptime'], chip=f['chip'], fwhm=fw * sc, npsf=f['npsf'], header_shift=f['shift'], votes=f['votes'], n_gaia=t['n'], order=t['order'], rmsx=t['rmsx'], rmsy=t['rmsy'], predicted=[p['ra'], p['dec']], ellipse=p['ell'], search_radius=r, edge_px=edge)
    b = best(f, x0, y0, r, rad) if edge > 1 else None; o['png'] = png(f, o, x0, y0)
    if b is None: o['error'] = 'place is off the good pixels'; return o
    bl = blanks(f, x0, y0, n=250, rmax=(75 if sc < .5 else 240) / sc); sd, nb, md = scatter(np.array([forced(f, psf, a, c, rad) for a, c in bl])); z = np.array([(best(f, a, c, r, rad) or (np.nan,))[0] for a, c in bl]) / sd; z = z[np.isfinite(z)]
    q = fitstar(f, psf, b[1], b[2], rad); x, y = q['x'], q['y']; moved = np.hypot(x - x0, y - y0) * sc; t = f['t'] = tie(*S[:, :5].T, f['orders'], x, y); A, D = untan(t['X'], t['Y'], f['r0'], f['d0']); qw = fitstar(f, psf, x, y, rad, width=True)
    sw = [fitstar(f, psf, s[0], s[1], rad, width=True) for s in S[np.argsort(-S[:, 5])][:40]]; sw = np.array([s['w'] for s in sw if s and s['w'] < 1.8]); rng = np.random.default_rng(7); dx, wid = [], []
    for a, c in bl[:200]:
        a, c = a + rng.uniform(-.5, .5), c + rng.uniform(-.5, .5); xx, yy, DD, V, mm = stamp(f, a, c, int(rad) + 4); m = q['flux'] * psf(xx - a, yy - c); sl = np.s_[yy[0, 0]:yy[0, 0] + DD.shape[0], xx[0, 0]:xx[0, 0] + DD.shape[1]]; old = f['data'][sl].copy(); f['data'][sl] = old + rng.poisson(np.clip(m * f['gain'], 0, None)) / f['gain']
        bb = best(f, a, c, .5 * fw * sc, rad); u = fitstar(f, psf, bb[1], bb[2], rad) if bb else None; uw = fitstar(f, psf, a, c, rad, width=True); f['data'][sl] = old
        if u: dx.append((u['x'] - a, u['y'] - c))
        if uw: wid.append(uw['w'])
    dx = np.array(dx); J = np.array([[apply(t, x + 1, y)[k][0] - apply(t, x, y)[k][0], apply(t, x, y + 1)[k][0] - apply(t, x, y)[k][0]] for k in (0, 1)]); e = dx @ J.T; cen = [scatter(e[:, 0])[0], scatter(e[:, 1])[0]]; fl = float(np.hypot(FLOOR[g['stn']], .04 if g['band'] in 'ug' else 0))
    xx, yy, DD, V, mm = stamp(f, x, y, int(4 * fw)); mo = q['flux'] * psf(xx - x, yy - y); res = DD - mo - q['bg']; rr = np.hypot(xx - x, yy - y); sg = np.sqrt(np.median(f['rms'][yy[0, 0]:yy[-1, 0] + 1, xx[0, 0]:xx[0, -1] + 1])**2 + np.clip(mo, 0, None) / f['gain']); inn = rr < fw
    G = f['G']; gd = np.hypot((G['all_ra'] - A) * np.cos(np.radians(D)), G['all_dec'] - D) * 3600; k = int(np.argmin(gd)); sr = np.array([forced(f, psf, a, c, rad) for a, c in S[:, :2]]); zp = np.median(S[:, 8] + 2.5 * np.log10(S[:, 5]))
    o.update(x=x, y=y, ra=float(A), dec=float(D), off_E=t['X'], off_N=t['Y'], off_total=float(moved), flux=q['flux'], sd=sd, n_blank=nb, sn=q['flux'] / sd, sn_best_forced=b[0] / sd, chance_false=float((z >= b[0] / sd).mean()), blanks_best_p50_p99=np.percentile(z, [50, 99]).tolist(), chi2=q['chi2'], width=qw and qw['w'], stars_width=[float(np.median(sw)), float(np.std(sw))], planted_width95=np.percentile(wid, [2.5, 97.5]).tolist(), planted_bias=np.median(e, 0).tolist(),
             centroid=cen, tie=[t['sx'], t['sy']], floor=fl, rms_ra=float(np.sqrt(cen[0]**2 + t['sx']**2 + fl**2)), rms_dec=float(np.sqrt(cen[1]**2 + t['sy']**2 + fl**2)), n_gaia=t['n'], order=t['order'], rmsx=t['rmsx'], rmsy=t['rmsy'], hot=float((res / sg)[inn & ~mm].max()), masked_share=float(mo[mm].sum() / mo.sum()), masked_in_fwhm=int(mm[inn].sum()), masked_in_half=int(mm[rr < fw / 2].sum()), gaia_nearest=[float(gd[k]), float(G['g'][k])], mag_on_gaia_G_scale=float(zp - 2.5 * np.log10(max(q['flux'], 1e-9))), limit5_G_scale=float(zp - 2.5 * np.log10(5 * sd)))
    o['others'] = others(f, o); return o
def others(f, o):
    """same sky place in other images: matched filter, flux scale from common Gaia stars"""
    R = []; i = o['id']; F = sorted(glob.glob(W + f'ref/{i}__*.fits'))
    if o['stn'] == 'G96': n = i[:12]; F += [x for x in sorted(glob.glob(W + f"css/{o['object']}_*.fits")) if n not in x]
    for x in F:
        try:
            for h in fits.open(x):
                if h.data is None or h.data.ndim != 2: continue
                w = WCS(h.header); a, b = map(float, w.all_world2pix(o['ra'], o['dec'], 0)); d = h.data.astype(float)
                if h.header.get('BSOFTEN'): v = d / 1.0857362; d = h.header['BSOFTEN'] * 2 * np.sinh(v) + h.header['BOFFSET']
                if not (8 < a < d.shape[1] - 8 and 8 < b < d.shape[0] - 8): continue
                sc = float(np.sqrt(abs(np.linalg.det(w.pixel_scale_matrix)))) * 3600; bad = ~np.isfinite(d) | (d > 60000); dd = np.where(bad, 0, d).astype(np.float32).copy(order='C'); bk = sep.Background(dd, mask=bad, bw=48, bh=48); s = np.where(bad, 0, d - bk.back()).astype(np.float32).copy(order='C'); ob = sep.extract(s, 6., err=bk.globalrms, mask=bad, minarea=4)
                gg = f['G']; kk = gg['ok'] & (gg['g'] > 15) & (gg['g'] < 20.5); fG = 10**(-.4 * gg['g'][kk]); fo = 10**(-.4 * o['mag_on_gaia_G_scale']); gx, gy = w.all_world2pix(gg['ra'][kk], gg['dec'][kk], 0, quiet=True); T = cKDTree(np.c_[ob['x'], ob['y']]); q, j = T.query(np.c_[gx, gy]); m = q < 3 / sc
                if m.sum() < 5: R.append(dict(image=os.path.basename(x), note='too few stars')); continue
                m2 = lambda v: np.median(v); da, db = m2(ob['x'][j[m]] - gx[m]), m2(ob['y'][j[m]] - gy[m]); q, j = T.query(np.c_[gx + da, gy + db]); m = q < .8 / sc; hl, _ = sep.flux_radius(s, ob['x'][j[m]], ob['y'][j[m]], np.full(m.sum(), 2.5 / sc + 2), .5, mask=bad); fw = 2 * np.median(hl); g = fw / 2.355
                k = 2 * np.sqrt(np.pi) * g; mf = gaussian_filter(s, g) * (4 * np.pi * g * g); cf = map_coordinates(mf, [gy[m] + db, gx[m] + da], order=1); ra = np.median(cf / fG[m]); yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; rr = np.hypot(xx - a - da, yy - b - db); an = (rr < 60) & (rr > 3 * fw) & ~bad; v = mf[an]; md = np.median(v); sd = 1.4826 * np.median(abs(v - md)); r1 = rr < max(1 / sc, .8)
                R.append(dict(image=os.path.basename(x).split('__')[-1], chip=h.name, sn_max_1as=float((mf[r1].max() - md) / sd), sn_centre=float((map_coordinates(mf, [[b + db], [a + da]], order=1)[0] - md) / sd), object_would_have=float(fo * ra / sd), masked_1as=float(bad[r1].mean()), stars=int(m.sum()), fwhm=fw * sc))
        except Exception as e: R.append(dict(image=os.path.basename(x), note=repr(e)[:100]))
    return R
def png(f, o, x, y):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    h = int(12 / f['scale']); xx, yy, D, V, mm = stamp(f, x, y, h); D = np.where(mm, np.nan, D); s = np.median(f['rms']); fig, ax = plt.subplots(1, 2, figsize=(7, 3.6))
    for a, I in zip(ax, (D, gaussian_filter(np.nan_to_num(D), f['fwhm'] / 2.355) * 3)): a.imshow(I, origin='lower', cmap='gray_r', vmin=-2 * s, vmax=5 * s, extent=(xx[0, 0] - .5, xx[0, -1] + .5, yy[0, 0] - .5, yy[-1, 0] + .5)); a.add_patch(plt.Circle((x, y), o['search_radius'] / f['scale'], fill=False, color='r', lw=.8)); a.set_xticks([]); a.set_yticks([])
    ax[0].set_title(o['id'][:44], fontsize=7); ax[1].set_title('smoothed; 24 arcsec; circle = search radius', fontsize=7); n = W + f"out/{o['id']}.png"; fig.tight_layout(); fig.savefig(n, dpi=70); plt.close(fig); return os.path.basename(n)
if __name__ == '__main__':
    os.makedirs(W + 'out', exist_ok=True)
    for i in sys.argv[2:]:
        try:
            o = measure(i); json.dump(o, open(W + f'out/{i}.json', 'w'), indent=1, default=float); r = lambda v: round(v, 3) if isinstance(v, float) else [round(q, 3) for q in v] if isinstance(v, list) and v and isinstance(v[0], float) else v
            print(i, {k: r(o[k]) for k in ('fwhm', 'npsf', 'header_shift', 'n_gaia', 'order', 'rmsx', 'rmsy', 'edge_px', 'error', 'sn', 'chance_false', 'off_E', 'off_N', 'rms_ra', 'rms_dec', 'width', 'stars_width', 'planted_width95', 'hot', 'masked_share', 'masked_in_half', 'gaia_nearest', 'mag_on_gaia_G_scale', 'limit5_G_scale') if k in o}, flush=True)
            for q in o.get('others', []): print('    ', {k: r(v) for k, v in q.items()}, flush=True)
        except Exception as ex: import traceback; traceback.print_exc(); print(i, 'ERROR', ex, flush=True)
