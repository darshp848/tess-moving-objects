"""(1) Forced photometry at the sky places of the candidate detections in exposures taken at least 15 minutes away
(same night or other nights). (2) Two-source fits where the object sits within 1.5 arcsec of a star
(2009-09-20, both exposures; 2008-10-26, second and third exposure): two fixed-width Gaussians fitted together."""
import sys, os, json, glob, numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import cfht_measure as C, measure as M
OUT = C.OUT; SC = C.SC
R = {os.path.basename(f)[5:12]: json.load(open(f)) for f in sorted(glob.glob(OUT + 'cfht_1*.json'))}
CH = {r['obs']: r['chips'][0] for r in json.load(open(OUT + 'chips.json')) if r['chips']}
def pick(r):
    """the candidate: nearest source to the common offset seen in 2009 (+0.75, +0.11); for 2008 the source nearest (+0.9, +0.35)"""
    t = (0.75, 0.11) if r['mid_mjd_utc'] > 55000 else (0.9, 0.35); best = None
    for s in r['sources']:
        if 'sn' not in s or (s['width_ratio'] or 0) < 0.5: continue
        d = np.hypot(s['offset_EN'][0] - t[0], s['offset_EN'][1] - t[1])
        if d < 0.35 and (best is None or d < best[0]): best = (d, s)
    return best and best[1]
def to_pixel(L, ra, de, x, y):
    c = np.cos(np.radians(L['pde']))
    for _ in range(6):
        T = C.ties_at(L, min(max(x, 0), L['nx']), min(max(y, 0), L['ny'])); q = T['quad_5arcmin'] if 'quad_5arcmin' in T else T['quad_chip']; Jm = np.array([[q['cx'][1], q['cx'][2]], [q['cy'][1], q['cy'][2]]]) / 100 * SC
        d = np.linalg.solve(Jm, [(ra - q['ra']) * c * 3600, (de - q['dec']) * 3600]); x, y = x + d[0], y + d[1]
        if np.hypot(*d) < 0.005: break
    return x, y, Jm
def two(L, p1, p2, lrms):
    sub, bad, sig = L['sub'], L['bad'], L['sig']; cx, cy = int(round((p1[0] + p2[0]) / 2)), int(round((p1[1] + p2[1]) / 2)); h = 14
    s = sub[cy - h:cy + h + 1, cx - h:cx + h + 1].astype(float); b = bad[cy - h:cy + h + 1, cx - h:cx + h + 1]; yy, xx = np.mgrid[cy - h:cy + h + 1, cx - h:cx + h + 1]; ok = ~b
    g = lambda x, y: np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * sig * sig))
    f = lambda p: ((p[2] * g(p[0], p[1]) + p[5] * g(p[3], p[4]) + p[6] - s) / lrms)[ok]
    p0 = [p1[0], p1[1], max(s.max() * 0.5, 3 * lrms), p2[0], p2[1], s.max(), np.median(s)]
    lo = [p1[0] - 3, p1[1] - 3, 0, p2[0] - 3, p2[1] - 3, 0, -np.inf]; hi = [p1[0] + 3, p1[1] + 3, np.inf, p2[0] + 3, p2[1] + 3, np.inf, np.inf]
    r = least_squares(f, p0, bounds=(lo, hi), x_scale='jac'); e = np.sqrt(np.diag(np.linalg.inv(r.jac.T @ r.jac))); chi = (r.fun ** 2).sum() / (ok.sum() - 7)
    return r.x, e * max(1, np.sqrt(chi)), float(chi)
if __name__ == '__main__':
    cand = {o: pick(r) for o, r in R.items()}
    targets = [(o, R[o]['mid_mjd_utc'], s['ra'], s['dec']) for o, s in cand.items() if s]
    print('candidates:', {o: (s and [round(v, 2) for v in s['offset_EN']] + [round(s['sn'], 1)]) for o, s in cand.items()}, flush=True)
    DEBLEND = {'1118978': None, '1118979': None, '1038342': None, '1038343': None}
    out = {}
    for o in (sys.argv[1:] or sorted(R)):
        r = R[o]
        if r['edge_dist_px'] < 20: continue
        L = C.run(o, CH[o]['ext'], CH[o]['file']); res = dict(forced=[]); c = np.cos(np.radians(L['pde'])); px, py = r['pred_xy']
        for (o2, mjd2, ra, de) in targets:
            if abs(mjd2 - r['mid_mjd_utc']) < 15 / 1440: continue
            if np.hypot((ra - L['rc']) * np.cos(np.radians(de)), de - L['dc']) > 0.14: continue
            try: x, y, _ = to_pixel(L, ra, de, px, py)
            except Exception: continue
            ds = L['ds']
            if not (ds[0] + 20 < x < ds[1] - 20 and 20 < y < ds[3] - 20): continue
            xi, yi = int(round(x)), int(round(y)); h = 30; s = L['sub'][yi - h:yi + h + 1, xi - h:xi + h + 1].astype(float); b = L['bad'][yi - h:yi + h + 1, xi - h:xi + h + 1]
            yy, xx = np.mgrid[yi - h:yi + h + 1, xi - h:xi + h + 1]; rr = np.hypot(xx - x, yy - y); sig = L['sig']; Pm = np.exp(-rr ** 2 / (2 * sig * sig)); m = (rr < 3 * sig) & ~b
            lr = 1.48 * np.median(abs(s[~b] - np.median(s[~b]))); bk = np.median(s[(rr > 5 * sig) & (rr < 10 * sig) & ~b]); amp = (Pm[m] * (s[m] - bk)).sum() / (Pm[m] ** 2).sum(); sn = amp * np.sqrt((Pm[m] ** 2).sum()) / lr
            res['forced'].append(dict(place_from=o2, dt_days=float(r['mid_mjd_utc'] - mjd2), forced_sn=float(sn), masked=int(b[rr < 3 * sig].sum())))
        if o in DEBLEND:
            # start: object where the common 2009 offset (or, 2008, the first exposure's offset) puts it; star = brightest source within 3 arcsec
            t = (0.75, 0.11) if r['mid_mjd_utc'] > 55000 else tuple(cand['1038341']['offset_EN']) if cand.get('1038341') else (0.9, 0.35)
            q0 = C.ties_at(L, px, py); q0 = q0.get('quad_5arcmin', q0['quad_chip']); Jm = np.array([[q0['cx'][1], q0['cx'][2]], [q0['cy'][1], q0['cy'][2]]]) / 100 * SC
            dpx = np.linalg.solve(Jm, t); p1 = (px + dpx[0], py + dpx[1])
            st = max([s for s in r['sources'] if 'sn' in s and np.hypot(s['offset_EN'][0] - t[0], s['offset_EN'][1] - t[1]) < 3.2], key=lambda s: s['sn'])
            lrms = r['local_rms']; p, e, chi = two(L, p1, (st['x'], st['y']), lrms)
            T = C.ties_at(L, p[0], p[1]); q = T.get('quad_5arcmin', T['quad_chip']); d = [(q['ra'] - L['pra']) * c * 3600, (q['dec'] - L['pde']) * 3600]
            Jq = np.array([[q['cx'][1], q['cx'][2]], [q['cy'][1], q['cy'][2]]]) / 100 * SC; cen = np.sqrt(np.diag(Jq @ np.diag([e[0] ** 2, e[1] ** 2]) @ Jq.T))
            Ts = C.ties_at(L, p[3], p[4]); qs = Ts.get('quad_5arcmin', Ts['quad_chip'])
            res['deblend'] = dict(ra=q['ra'], dec=q['dec'], offset_EN=d, sn=float(p[2] / e[2]), amp=float(p[2]), star_amp=float(p[5]), star_offset_EN=[(qs['ra'] - L['pra']) * c * 3600, (qs['dec'] - L['pde']) * 3600],
                                  sep_arcsec=float(np.hypot(p[0] - p[3], p[1] - p[4]) * SC), err_centroid=cen.tolist(), chi2r=chi, tie_n=q['n'], tie_rms=q['rms'], tie_err=q['tie_err'], x=float(p[0]), y=float(p[1]), start_offset_EN=list(t))
        out[o] = res; json.dump(res, open(OUT + f'forced_{o}.json', 'w'), indent=1)
        print(o, r['filter'], r['mid_utc'][:16], 'forced S/N at candidate places >=15 min away:', [(f['place_from'], round(f['dt_days'], 3), round(f['forced_sn'], 1)) for f in res['forced']], flush=True)
        if 'deblend' in res: dd = res['deblend']; print('   two-source fit: object offset E %+.2f N %+.2f, S/N %.1f, %.2f arcsec from the star (star offset %+.2f %+.2f, flux ratio %.2f), centroid err %.3f %.3f, chi2r %.2f' % (*dd['offset_EN'], dd['sn'], dd['sep_arcsec'], *dd['star_offset_EN'], dd['amp'] / dd['star_amp'], *dd['err_centroid'], dd['chi2r']), flush=True)
