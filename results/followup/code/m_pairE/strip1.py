"""Sector 28 peak alone in image A: point sources along the strip of 3000 single-sector orbits that are not in DR10."""
import numpy as np, json, orb, im, srch, sys
from concurrent.futures import ThreadPoolExecutor
from scipy.spatial import cKDTree
KEY = 'c4d_201125_012857'; JD = 2459178.56230; FILT = 'i'
Z = np.load('/home/user/pairE_data/single0.npz'); orb.T0 = float(Z['t0']); tt, O = orb.ctio(JD); r, d, _ = orb.seen(Z['X'], Z['V'], tt, O); r, d = r[:, 0], d[:, 0]; r0, d0 = np.median(r), np.median(d); cd = np.cos(np.radians(d0)); E = np.c_[(r - r0) * cd, d - d0] * 3600; T = cKDTree(E)
g = {}
for e, n in E: g.setdefault((int(e // 200), int(n // 200)), (e // 200 * 200 + 100, n // 200 * 200 + 100))
pts = [(r0 + e / 3600 / cd, d0 + n / 3600) for e, n in g.values()]; print('points asked', len(pts), flush=True)
with ThreadPoolExecutor(3) as ex: L = list(ex.map(lambda p: [x for x in im.listing(*p, 'ls-dr10') if x['key'] == KEY], pts))
S = {x['ccd']: x for l in L for x in l}; print('CCDs', sorted(S), 'points without a CCD', sum(not l for l in L), flush=True); out = []; tot = 0; miss = 0
for x in S.values():
    a, w, h, q = im.ccd('ls-dr10', x['id'], False); rc, dc = map(float, w.all_pix2world(a.shape[1] / 2, a.shape[0] / 2, 0)); del a, q
    c = srch.Cut('ls-dr10', x['id'], rc, dc, 620, True); cat = srch.catalog(rc, dc, 620); c.calib(cat, FILT); X, Y = c.peaks(5.); ra, de = c.sky(X, Y); ra = ra - c.off[0] / 3600 / cd; de = de - c.off[1] / 3600
    P = np.c_[(ra - r0) * np.cos(np.radians(de)) , de - d0] * 3600; dist = T.query(P)[0]; on = dist < 15; tc = cKDTree(np.c_[(cat['ra'] - r0) * np.cos(np.radians(cat['dec'])), cat['dec'] - d0] * 3600); dc_, ic = tc.query(P); n0 = len(out)
    for i in np.where(on)[0]:
        m = c.mag(c.fl[Y[i], X[i]]); tot += 1
        if not 20.2 <= m <= 22.0: continue
        b = c.gfit(X[i], Y[i]); W = b[3] / c.fw if b else np.nan
        if dc_[i] < 1.: continue
        if not .7 <= W <= 1.25: miss += 1; continue
        rr, dd = c.sky(b[0], b[1]); out.append(dict(ccd=x['ccd'], ra=float(rr - c.off[0] / 3600 / cd), dec=float(dd - c.off[1] / 3600), sn=float(c.sn[Y[i], X[i]]), mag=float(m), w=float(W), flag=int(c.q[Y[i], X[i]]), dist=float(dist[i]), catdist=float(dc_[i])))
    print(x['ccd'], 'stars', c.nstar, 'fwhm %.2f' % (c.fw * srch.P), 'limit %.2f' % c.mag(5 * np.median(c.fe[np.isfinite(c.fe)])), 'sources on the strip', int(on.sum()), 'not in DR10 and star-like', len(out) - n0, flush=True)
print('sources on the strip', tot, 'not in DR10 but wrong width', miss)
for s in out:
    v = []
    for lay in ('ls-dr10', 'ls-dr11'):
        for x in im.listing(s['ra'], s['dec'], lay):
            if abs(x['mjd'] - (JD - 2400000.5)) < .5 or x['key'] in {q[1] for q in v}: continue
            if len(v) >= 8: break
            try:
                o = srch.Cut(x['lay'], x['id'], s['ra'], s['dec'], 150, False); o.calib(srch.catalog(s['ra'], s['dec'], 160), x['filt']); q, fe = o.at(s['ra'] + o.off[0] / 3600 / cd, s['dec'] + o.off[1] / 3600)
                if np.isfinite(q) and np.isfinite(o.zp) and s['mag'] + .2 + srch.REL[x['filt']] <= o.mag(5 * fe): v.append((round(q, 1), x['key'], x['filt']))
            except Exception as e: pass
    s['others'] = v; s['lead'] = len(v) >= 2 and max(q[0] for q in v) < 3.5; print(s, flush=True)
json.dump(out, open('/home/user/pairE_data/strip1.json', 'w'), indent=1)
