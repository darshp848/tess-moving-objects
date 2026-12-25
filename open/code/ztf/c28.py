"""C28: rule of open/pred/C28.md. Two sets of nights, three filter widths, transfer of the best orbit from one set to the other. python c28.py NO"""
import sys, os, json, math, numpy as np, zsum
zsum.STARS = False          # the source is bright enough to be in the star mask itself
def run(no, V=None):
    out = dict(no=no, widths={}); T = {}
    for w in (1.5, 3., 5.):
        zsum.WIDE = w; s = zsum.Run(no, 32, pool=4); t = np.array([r['t'] for r in s.L]); nights = np.unique(t.astype(int)); A = np.isin(t.astype(int), nights[::2]); res = {}; th = {}
        for lab, sel in (('A', A), ('B', ~A), ('all', np.ones(len(t), bool))):
            for a in ('win', 'first', 'tree', 'G'): s.__dict__.pop(a, None)
            s.sel = sel; s.pc = s.pc[:, :5]; F = s.search(7000); th[lab] = {k: (v[0], v[1] @ s.G + s.shm) for k, v in F.items()}
        A_, off = zsum.lay(s.A); B_, _ = zsum.lay(s.B); AB = np.stack([A_, B_], -1).astype('f4')
        def sn(sel, X): n = len(t); o = zsum.fast(AB, off[sel], np.ascontiguousarray(X[None, :n][:, sel]).astype('f4'), np.ascontiguousarray(X[None, n:][:, sel]).astype('f4'))[0]; return float(o[0] / math.sqrt(max(o[1], 1e-9))), float(o[0] / max(o[1], 1e-9))
        for k in th['A']: res[k] = (th['A'][k][0], sn(~A, th['A'][k][1])[0], th['B'][k][0], sn(A, th['B'][k][1])[0], th['all'][k][0]); T.setdefault(k, []).append(min(res[k][1], res[k][3]))
        c = np.array([v for k, v in res.items() if k != (0, 0)]); o = res[0, 0]; X = th['all'][0, 0][1]; f = sn(np.ones(len(t), bool), X)[1]; n = len(t); d = [float(np.median(np.hypot(*(th[a][0, 0][1] - th[b][0, 0][1]).reshape(2, n)))) for a, b in (('A', 'B'), ('A', 'all'))]
        r = dict(images_A=int(A.sum()), images_B=int((~A).sum()), best_A=round(o[0], 2), same_orbit_in_B=round(o[1], 2), best_B=round(o[2], 2), same_orbit_in_A=round(o[3], 2), best_all=round(o[4], 2), controls=dict(n=len(c), A_to_B_max=round(c[:, 1].max(), 2), B_to_A_max=round(c[:, 3].max(), 2), all_max=round(c[:, 4].max(), 2), all_median=round(float(np.median(c[:, 4])), 2)), p_all=round((1 + (c[:, 4] >= o[4]).sum()) / (1 + len(c)), 4), tracks_A_B_apart_arcsec=round(d[0], 1), r_mag_in_filter=round(25 - 2.5 * math.log10(f), 2) if f > 0 else None)
        c_ = np.cos(np.radians(s.mid[:, 1])); r['track_all'] = [[round(float(a), 5), round(float(m[0] + x / 3600 / q), 5), round(float(m[1] + y / 3600), 5)] for a, m, x, y, q in zip(t, s.mid, X[:n], X[n:], c_)]; out['widths'][w] = r; print(w, {k: v for k, v in r.items() if k != 'track_all'}, flush=True)
    v = {k: max(x) for k, x in T.items()}; c = np.array([x for k, x in v.items() if k != (0, 0)]); out['smaller_transfer_best_width'] = round(v[0, 0], 2); out['controls_max'] = round(float(c.max()), 2); out['p'] = round((1 + int((c >= v[0, 0]).sum())) / (1 + len(c)), 4); json.dump(out, open(f"{os.environ['S']}/ztf/res/{no}_halves.json", 'w')); print('final', {k: out[k] for k in ('smaller_transfer_best_width', 'controls_max', 'p')}, flush=True)
if __name__ == '__main__': run(sys.argv[1])
