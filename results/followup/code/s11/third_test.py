"""One test on Sectors 100 (cam 1 ccd 2) and 101 (cam 1 ccd 4) together, along common orbits.  python third_test.py inject S CAM CCD | test
Rule: results/followup/s11_third_sector.md, pushed before the sectors were loaded here."""
import json, sys, shutil, numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline
from search import orbit, known, load, prf, geom, stack, clean
from search.clib import direct
R = Path('results/followup'); MODE = sys.argv[-1] if sys.argv[1] == 'test' else 'v1'
V1 = json.load(open(R / 's11_third_orbit_v1.json'))['TESS and DECam']     # by a slip 14 of the 15 TESS places and no DECam place; injections were made on these orbits
J = V1 if MODE == 'v1' else json.load(open(R / 's11_third_orbit.json'))[dict(may='TESS and DECam', feb='TESS, May 2018 and February 2019')[MODE]]; EP = 2458610.238185893
SEC = {100: (1, 2), 101: (1, 4)}; NS = 6000; MAG = [22.0] * 20 + [22.5] * 20 + [23.0] * 20; VT, ZP = .65, 20.44
def bundle(J=J):
    """Orbits of the fit, spread widened 1.5 times. The first is the best one."""
    x = np.array(J['state']); c = np.array(J['cov']) * 1.5**2; X = np.vstack([x, np.random.default_rng(3).multivariate_normal(x, c, NS - 1)]); return X, orbit.Orbits(X, np.full(NS, EP), 2458200, 2461200, h=8.)
def paths(O, sec, meta, t):
    ob = known.tess(sec); w = load.get_wcs(meta); n = known.sky2unit(171., -26.7).ravel(); tn = np.linspace(t[0] - .1, t[-1] + .1, 15); ts = tn - ob(tn) @ n / known.CLIGHT
    P = np.array([np.array(w.all_world2pix(np.c_[known.unit2sky(O.seen(q + 2457000, ob(q))[0])], 0)) for q in ts]).transpose(1, 0, 2); return CubicSpline(tn, P, axis=1)
def offsets(P, n, rng, gap, avoid=()):
    lo, hi = P.min((0, 1)), P.max((0, 1)); out = []; A = [np.zeros(2), *avoid]
    for _ in range(200000):
        if len(out) == n: break
        o = rng.uniform(np.maximum(-700, 8 - lo), np.minimum(700, 2039 - hi))
        if all(np.hypot(*(o - a)) > gap for a in A):
            out.append(o)
            if gap > 45: A.append(o)
    return out
def inject(sec, cam, ccd):
    d = Path(f'data/s{sec:04}_{cam}_{ccd}'); meta = json.load(open(d / 'meta.json')); b = meta['bins']; t = np.array([q['btjd'] for q in b]); X, O = bundle(); S = paths(O, sec, meta, t); P = S(t); rng = np.random.default_rng(sec)
    off = offsets(P, 60, rng, 60); j = np.random.default_rng(9).integers(0, NS, 60); C = np.lib.format.open_memmap(d / 'cube.npy', mode='r+'); fl = 10 ** (-.4 * (np.array(MAG) - VT - ZP)); sub = (np.arange(3) - 1) / 3 * meta['hours'] / 24; Q = [S(t + s)[j] for s in sub]
    A = [prf.model(sec, cam, ccd, *(P[j[k]].mean(0) + off[k])) for k in range(60)]
    for i in range(len(t)):
        z = np.array(C[b[i]['bin']], 'f4')
        for k in range(60):
            q = [Q[s][k, i] + off[k] for s in range(3)]; cx, cy = np.rint(q[1]).astype(int)
            if 5 <= cx < 2043 and 5 <= cy < 2043: z[cy-5:cy+6, cx-5:cx+6] += (fl[k] * sum(prf.stamp(A[k], np.array([p[0] - cx]), np.array([p[1] - cy]))[0] for p in q) / 3).astype('f4')
        C[b[i]['bin']] = z
    C.flush(); json.dump(dict(off=[list(o) for o in off], orbit=j.tolist(), V=MAG), open(d / 'third_inj.json', 'w')); print('injected', sec, 'target box x', P[..., 0].min(), P[..., 0].max(), 'y', P[..., 1].min(), P[..., 1].max())
def test():
    X, O = bundle(); F, Q, I = {}, {}, {}
    print('set of orbits:', MODE); O1 = bundle(V1)[1]; own = {}
    for s, (c, k) in SEC.items(): d = Path(f'data/s{s:04}_{c}_{k}'); F[s] = stack.Field(d, 'fast'); Q[s] = paths(O, s, F[s].meta, F[s].t)(F[s].t); I[s] = json.load(open(d / 'third_inj.json'))
    if MODE != 'v1':      # move each box so that its best orbit runs through the injected source (then a random part of the spread is added back)
        jj = np.random.default_rng(5).integers(0, NS, 60)
        for s in SEC: m_ = len(F[s].t) // 2; q1 = paths(O1, s, F[s].meta, F[s].t)(F[s].t)[:, m_]; own[s] = [np.array(o) + q1[j] - Q[s][k, m_] for o, j, k in zip(I[s]['off'], I[s]['orbit'], jj)]
    else: own = {s: I[s]['off'] for s in SEC}
    key = np.rint(np.concatenate([Q[s][:, [0, len(F[s].t) // 2, -1]].reshape(NS, 6) for s in SEC], 1) / .6).astype(int); first = np.unique(key, axis=0, return_index=True)[1]; print('separate orbits', len(first)); f = np.r_[0, first[first != 0]]
    def ab(s, o):
        a, b = direct(F[s].N, F[s].D, Q[s][f][..., 0] + o[0], Q[s][f][..., 1] + o[1], np.zeros(len(F[s].t), 'i4'), 1, clean.UN, clean.UD); return a[:, 0], b[:, 0]
    z = lambda a, b: a / np.sqrt(np.maximum(b, 1e-3)); rng = np.random.default_rng(77); cs = {s: offsets(Q[s], 400, rng, 45, [np.array(o) for o in I[s]['off']]) for s in SEC}
    ct = [[ab(s, cs[s][i]) for s in SEC] for i in range(400)]; J3 = np.array([[z(p[0][0] + p[1][0], p[0][1] + p[1][1]), z(*p[0]), z(*p[1])] for p in ct]); m = np.median(J3, (0, 2)); sd = 1.4826 * np.median(np.abs(J3 - m[None, :, None]), (0, 2)); mx = ((J3 - m[None, :, None]) / sd[None, :, None]).max(2)
    def res(p):
        Z = (np.array([z(p[0][0] + p[1][0], p[0][1] + p[1][1]), z(*p[0]), z(*p[1])]) - m[:, None]) / sd[:, None]; k = Z.argmax(1); mid = [Q[s][f][k[0], len(F[s].t) // 2] - Q[s][0, len(F[s].t) // 2] for s in SEC]
        fx = [(pp[0][k[0]] / pp[1][k[0]]) for pp in p]; return dict(z_joint=float(Z[0, k[0]]), z_each_there=[float(Z[1, k[0]]), float(Z[2, k[0]])], z_each_best=[float(Z[1].max()), float(Z[2].max())], p=[float((1 + (mx[:, q] >= Z[q].max()).sum()) / 401) for q in range(3)], shift_px=[v.round(1).tolist() for v in mid], amp=[float(v) for v in fx], z_best_orbit=Z[:, 0].round(2).tolist())
    inj = [dict(V=MAG[i], **res([ab(s, own[s][i]) for s in SEC])) for i in range(60)]; T = res([ab(s, (0, 0)) for s in SEC]); out = dict(target=T, control_joint=np.percentile(mx[:, 0], [50, 90, 95, 99, 100]).round(2).tolist(), control_each=[np.percentile(mx[:, q], [50, 95, 99]).round(2).tolist() for q in (1, 2)], sd=sd.tolist(), median=m.tolist(), orbits=len(f), found={str(v): sum(q['p'][0] <= .01 for q in inj if q['V'] == v) for v in (22., 22.5, 23.)}, median_z={str(v): float(np.median([q['z_joint'] for q in inj if q['V'] == v])) for v in (22., 22.5, 23.)}, median_amp={str(v): np.median([q['amp'] for q in inj if q['V'] == v], 0).tolist() for v in (22., 22.5, 23.)}, injections=inj)
    json.dump(out, open(R / (f's11_third_sector_{MODE}.json'), 'w'), indent=1); print(json.dumps({k: v for k, v in out.items() if k != 'injections'}, indent=1))
if __name__ == '__main__': inject(*map(int, sys.argv[2:5])) if sys.argv[1] == 'inject' else test()
