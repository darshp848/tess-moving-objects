"""Faster form of wide.py run for a chip that is already loaded and cleaned: six 1 h bins are added along the middle path of the bundle first (all orbits of a bundle move nearly alike within 6 h).
  wide2.py plant|search SEC CAM CCD NO ..."""
from wide import *
from numba import njit
from scipy.ndimage import shift


@njit(cache=True, fastmath=True)
def sums6(N, D, X, Y, ox, oy, lim):
    m, T = X.shape; H, W = N.shape[1:]; z = np.full(m, -99., np.float32)
    for j in range(m):
        a = 0.; b = 0.
        for i in range(T):
            x = X[j, i] + ox; y = Y[j, i] + oy
            if not (x >= 0 and y >= 0 and x < W - 1 and y < H - 1): continue
            p, q = int(x), int(y); u, v = x - p, y - q; w0, w1, w2, w3 = (1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v
            a += w0 * N[i, q, p] + w1 * N[i, q, p + 1] + w2 * N[i, q + 1, p] + w3 * N[i, q + 1, p + 1]; b += w0 * D[i, q, p] + w1 * D[i, q, p + 1] + w2 * D[i, q + 1, p] + w3 * D[i, q + 1, p + 1]
        if b > lim: z[j] = a / np.sqrt(b)
    return z


def six(F, Qm, y0, y1, G=6):
    t = np.array(F.t); g = np.floor((t - t[0]) * 24 / G + .01).astype(int); U = np.unique(g); N = np.zeros((len(U), y1 - y0, 2048), 'f4'); D = np.zeros_like(N); tc = np.array([t[g == u].mean() for u in U]); P = np.stack([np.interp(tc, t, Qm[:, i]) for i in (0, 1)], 1)
    for k, u in enumerate(U):
        for i in np.where(g == u)[0]: s = P[k] - Qm[i]; N[k] += shift(F.N[i, y0:y1].astype('f4') / clean.UN, (s[1], s[0]), order=1, prefilter=False); D[k] += shift(F.D[i, y0:y1].astype('f4') / clean.UD, (s[1], s[0]), order=1, prefilter=False)
    return N, D, tc


def rowof(no, ch): return next(q for q in json.load(open(SC / f'plan_{no}.json'))['rows'] if (q['sector'], q['cam'], q['ccd']) == ch)
def plants_of(no, ch, meta, F_t, ya, yb):
    b = Loose(no, ch[0], 20000, 3); b.V = View(b, meta); X = b.V.X; rg = np.random.default_rng(4); on = np.where(((X > [15, ya + 15]) & (X < [2032, yb - 15])).all(2).mean(1) > .9)[0]; vp = rowof(no, ch)['V'][1]; return b, [(int(rg.choice(on)), vp + (.5 if n % 2 else 0)) for n in range(40)]


NORB = 150000      # 300,000 as in the written rule did not fit into the shared memory
def main():
    ch, L = tuple(map(int, sys.argv[2:5])), sys.argv[5:]; d = DATA / ('s%04d_%d_%d' % ch); meta = json.load(open(d / 'meta.json')); ya, yb = meta['rows']
    if sys.argv[1] == 'plant':
        S_ = []
        for no in L: b, P = plants_of(no, ch, meta, None, ya, yb); S_ += [((lambda t, i=i, b=b: CubicSpline(b.V.tn, np.nan_to_num(b.V.X[i], nan=-999.), axis=0)(t)), float(flux(v))) for i, v in P]
        log('planting', len(S_)); plant(d, S_); clean_rows(d, 'fast', '_inj', log=log); (d / 'ok_inj').touch(); return
    F = fld(d, 'fast'); k = len(F.t) // 2
    for no in L:
        t0 = time.time(); r = rowof(no, ch); b = Loose(no, ch[0], NORB); b.V = View(b, meta); Q = V_q(b, 0, 6000, F); T, _, _ = test(F, Q, 40); mv = offsets(F, Q, NMOVE, 11, 25, (350, 200)); Qm = np.nanmedian(Q, 0); N6, D6, tc = six(F, Qm, ya, yb); X = np.concatenate([CubicSpline(b.V.tn, np.nan_to_num(b.V.X[a:a + 10000], nan=-999.), axis=1)(tc).astype('f4') for a in range(0, len(b.V.X), 10000)]); log(no, 'ready', len(b.p), 'orbits', len(tc), 'bins', f'{time.time()-t0:.0f}s')
        z = sums6(N6, D6, X[..., 0], X[..., 1] - ya, 0., 0., T['lim']); good = float((z > -90).mean()); o = np.argsort(-z)[:3000]; al = z[z > -90]; m, sd = float(np.median(al)), float(1.4826 * np.median(abs(al - np.median(al)))); q = CubicSpline(b.V.tn, np.nan_to_num(b.V.X[o], nan=-999.), axis=-2)(F.t); zf = (zr(*raw(F, q), T['lim']) - T['m']) / T['sd']; j = int(np.nanargmax(zf)); z0 = float(np.nanmax((z - m) / sd)); full = float(zf[j]); q = q[j]; mid = X[:, len(tc) // 2]; cm = q[k]; ct = []; own = z0 >= 5
        for v in mv:
            y = (sums6(N6, D6, X[..., 0], X[..., 1] - ya, v[0], v[1], T['lim']) - m) / sd
            if own: y[np.hypot(mid[:, 0] + v[0] - cm[0], mid[:, 1] + v[1] - cm[1]) < 12] = -99
            ct.append(float(y.max()))
        ct = np.array(ct); pb = b.p[o[j]]; log(no, 'coarse', round(z0, 2), 'full bins', round(full, 2), 'moved', np.percentile(ct, [50, 95, 99]).round(2), f'{time.time()-t0:.0f}s'); O = known.tess(ch[0]); k3 = [6, k, -7]; sk = b.V.w.all_pix2world(q[k3], 0); ex = []
        for t, (ra, de) in zip(np.array(F.t)[k3], sk): ts = t - O(t) @ known.sky2unit(ra, de) / C_; ex.append((ts + 2457000 - 2400000.5 - 69.184 / 86400, float(ra), float(de), 5., np.asarray(O(ts))))
        try: g = orbfit.fit(b.C, ex, p0=pb); Jn = dict(chance=round(g['prob'], 4), chi=round(g['chi'], 2), dof=g['dof'], el=g['el'], res=g['res'])
        except Exception as e: Jn = repr(e)[:150]
        a, bb = stack.direct(F.N, F.D, q[None, :, 0].astype('f4'), q[None, :, 1].astype('f4'), np.minimum(np.arange(len(F.t)) * 8 // len(F.t), 7), 8, clean.UN, clean.UD); near = []
        for s in known.load_known(*ch):
            if len(s.get('track', [])) > 1:
                e = np.array(s['track']); dd = np.hypot(np.interp(np.array(F.t)[k3], e[:, 0], e[:, 1], np.nan, np.nan) - q[k3, 0], np.interp(np.array(F.t)[k3], e[:, 0], e[:, 2], np.nan, np.nan) - q[k3, 1])
                if np.nanmin(np.r_[dd, 1e9]) < 8: near.append((s['name'], s['V'], dd.round(1).tolist()))
        lim = max(6., float(np.percentile(ct, 99))); res = dict(no=no, chip=ch, region=[r['len_px'], r['wid_px']], rate=r['rate'][1], orbits=len(b.p), on_good_pixels=round(good, 3), coarse=round(z0, 2), fine=round(full, 2), moved=len(ct), moved_50_95_99=np.percentile(ct, [50, 95, 99]).round(2).tolist(), limit=round(lim, 2), chance=round(float((1 + (ct >= z0).sum()) / (1 + len(ct))), 4), V=round(float(vmag(flux_of(F, q))), 2), V_expected=r['V'][1], btjd=np.array(F.t)[k3].round(3).tolist(), xy=q[k3].round(1).tolist(), radec=sk.round(5).tolist(), z_eighths=(a[0] / np.sqrt(np.maximum(bb[0], 1e-3)) / T['sd']).round(2).tolist(), joint=Jn, listed_near=near); log(json.dumps(res, default=float)); fo = SC / ('p4_%s_%d_%d_%d.json' % (no, *ch)); json.dump(res, open(fo, 'w'), default=float); del N6, D6
        while not (d / 'ok_inj').exists(): time.sleep(3)
        H = fld(d, 'fast', '_inj'); b3, P = plants_of(no, ch, meta, None, ya, yb); X3 = b3.V.X; out = []; M_ = b.V.X[:, len(b.V.tn) // 2]
        for i, v in P:
            e = np.where(np.hypot(*(M_ - X3[i, len(b3.V.tn) // 2]).T) < 4)[0][:4000]
            if not len(e): out.append((v, -9.)); continue
            q = CubicSpline(b.V.tn, np.nan_to_num(b.V.X[e], nan=-999.), axis=-2)(F.t); y = (zr(*raw(H, q), T['lim']) - T['m']) / T['sd']; out.append((v, round(float(np.nan_to_num(y, nan=-9.).max()), 2)))
        res['planted'] = [dict(V=round(v, 2), n=len(s), over_limit=sum(x >= lim for x in s), median=round(float(np.median(s)), 2), all=s) for v in sorted({x[0] for x in out}) for s in [[x[1] for x in out if x[0] == v]]]; log(no, [{a_: c for a_, c in p.items() if a_ != 'all'} for p in res['planted']]); json.dump(res, open(fo, 'w'), default=float)


main()
