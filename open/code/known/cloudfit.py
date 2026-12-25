"""Joint-orbit test of a TESS track against observed places of others. cloudfit.py KNOWNDIR TRACKS.json OUT.jsonl
Per track: orbit cloud (open/code/cloud.py, 1000 members), run with the planets over 1999 to 2027.
 far:  objects of anchors.npz (MPC one-opposition, OrbitSift, SkyDex) whose first and last place lie within 2 deg of a member with like motion (20%); the 40 nearest of each source are fitted
 near: isolated tracklets (and single SkyDex places) within 75 days of mid-sector, within 60 arcsec of a member with a fitting rate; the 14 nearest are fitted
Fit: six orbit numbers, planets included, to the nine TESS points (12 or 15 arcsec per axis) and the places; chance from chi-square (18 + 2n - 6 degrees of freedom)."""
import sys, json, time, os, numpy as np, numba as nb
from pathlib import Path
D = Path(sys.argv[1]); sys.path.insert(0, str(D / 'd')); sys.path.insert(0, str(Path(__file__).resolve().parent))
from kernels import *; from scipy.optimize import least_squares; from scipy.stats import chi2
import cloud, anchors as A
LO, HI = 2451179, 2461500; G0 = LO + .5; T, gm = A.planets(LO, HI); TG = np.arange(0, HI - LO, 32); TESS = np.load(D / 'tess.npy')
@nb.njit(cache=True)
def model(y0, tref, t, O, T, gm, g0, step):
    n = len(t); out = np.zeros((n, 3))
    for sg in (-1., 1.):
        y = y0.copy(); tc = tref; idx = np.arange(n) if sg > 0 else np.arange(n - 1, -1, -1)
        for i in idx:
            if (t[i] - tref) * sg < 0 or (t[i] == tref and sg < 0): continue
            while (t[i] - tc) * sg > 1e-9:
                h = min(step, (t[i] - tc) * sg) * sg; drift(y, h / 2); kick(y, T[int(round((tc + h / 2 - g0) * 2))], gm, h); drift(y, h / 2); tc += h
            tau = 0.; z = y.copy()
            for _ in range(2):
                z[:] = y; drift(z, -tau); d0 = z[0] - O[i, 0]; d1 = z[1] - O[i, 1]; d2 = z[2] - O[i, 2]; dl = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2); tau = dl / C
            z[:] = y; drift(z, -tau); d0 = z[0] - O[i, 0]; d1 = z[1] - O[i, 1]; d2 = z[2] - O[i, 2]; dl = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2); out[i, 0] = d0 / dl; out[i, 1] = d1 / dl; out[i, 2] = d2 / dl
    return out
@nb.njit(cache=True)
def seen(S, tg, t, O, g0):
    """places of all members (table S every 32 days) at the times t from O: (nt, nm, 3) unit vectors and distances"""
    nm = S.shape[1]; out = np.zeros((len(t), nm, 4)); y = np.zeros(6)
    for i in range(len(t)):
        k = min(max(int(round((t[i] - g0) / 32)), 0), len(tg) - 1); dt = t[i] - g0 - tg[k]
        for j in range(nm):
            y[:] = S[k, j]; r = np.sqrt((y[0] - O[i, 0])**2 + (y[1] - O[i, 1])**2 + (y[2] - O[i, 2])**2); drift(y, dt - r / C); a = y[0] - O[i, 0]; b = y[1] - O[i, 1]; c = y[2] - O[i, 2]; r = np.sqrt(a * a + b * b + c * c); out[i, j, 0] = a / r; out[i, j, 1] = b / r; out[i, j, 2] = c / r; out[i, j, 3] = r
    return out
AS = 206264.806
def basis(U): ra = np.arctan2(U[:, 1], U[:, 0]); de = np.arcsin(U[:, 2]); return np.c_[-np.sin(ra), np.cos(ra), 0 * ra], np.c_[-np.sin(de) * np.cos(ra), -np.sin(de) * np.sin(ra), np.cos(de)]
class Fit:
    def __init__(s, cl):
        s.cl = cl; tr = cl.o['track']; s.t = np.array(tr['btjd']) + 2457000.
        from search import known
        ot = known.tess(cl.o['sector']); s.t = np.array([b - 0. for b in s.t]); s.U = A.uv(np.array(tr['ra']), np.array(tr['dec'])); b = np.array(tr['btjd']); t = b - ot(b) @ cl.m.n / cloud.CC; s.t = t + 2457000.   # barycentric to local time, as cloud.py
        s.O = ot(t) - known.sun_state(t + 2457000.)[0]; s.sig = np.full(9, cl.sig)
    def run(s, R, p0):
        t = np.r_[s.t, R[:, 0]]; U = np.r_[s.U, R[:, 1:4]]; O = np.r_[s.O, R[:, 4:7]]; e = np.r_[s.sig, R[:, 7]]; o = np.argsort(t); t, U, O, e = t[o], U[o], O[o], e[o]; E, N = basis(U); m = s.cl.m; tess = np.isin(o, np.arange(9))
        def res(p, full=False):
            X, V = m.state(p[None]); X, V = X[0], V[0]; j = 2457000 + m.t0 - np.linalg.norm(X - m.R0) / C; M = model(np.r_[X, V], j, t, O, T, gm, G0, 4.); d = M - U; q = np.r_[(d * E).sum(1), (d * N).sum(1)] * AS / np.r_[e, e]
            b = max(0., (V @ V) * np.linalg.norm(X) / (2 * K2) - 1); lim = 300 * (max(0, p[4] - 7.5) + max(0, -.5 - p[4])); return (q, V, X) if full else np.r_[np.clip(np.nan_to_num(q, nan=1e6), -1e6, 1e6), 300 * b, lim]
        sc = np.array([3e-5, 3e-5, 1.5e-6, 1.5e-6, .05, 2e-5]); best = None
        for p in p0:
            try:
                for soft in (1000., 30., 0.):                    # long arcs: loose errors for the places first, then the real ones
                    w = np.where(tess, 1., e / np.hypot(e, soft)); w = np.r_[w, w, 1., 1.]; r = least_squares(lambda z: w * res(p + z * sc), np.zeros(6), x_scale='jac', max_nfev=15); p = p + r.x * sc
                    if soft and r.cost > 2000: break
                if r.cost < 3000 and r.status == 0: r = least_squares(lambda z: res(p + z * sc), np.zeros(6), x_scale='jac', max_nfev=40); p = p + r.x * sc
                r.x = r.x * 0; r.cost = .5 * float((res(p)**2).sum())
            except ValueError: continue
            if best is None or 2 * r.cost < best[0]: best = (2 * r.cost, p + r.x * sc)
            if best[0] < 2 * len(t): break
        if best is None: return dict(chi2=1e9, p=0.)
        q, V, X = res(best[1], True); q = q.reshape(2, -1); r = np.linalg.norm(X); a = 1 / (2 / r - V @ V / K2); L = np.cross(X, V); ec = np.linalg.norm(np.cross(V, L) / K2 - X / r); L = L / np.linalg.norm(L); pole = np.array([0, -np.sin(EPS), np.cos(EPS)]); dof = 2 * len(t) - 6
        return dict(best=best[1], chi2=round(float(best[0]), 1), dof=dof, p=float('%.3g' % chi2.sf(best[0], dof)), tess_chi2=round(float((q[:, tess]**2).sum()), 1), other_rms_sig=round(float(np.sqrt((q[:, ~tess]**2).mean())), 2), a=round(float(a), 1), e=round(float(ec), 3), i=round(float(np.degrees(np.arccos(L @ pole))), 1), r=round(float(r), 1))
Z = np.load(D / os.environ.get('ANCH', 'anchors.npz')); P = Z['P']; n = np.isfinite(P[:, :, 0]).sum(1); first, last = P[:, 0], P[np.arange(len(P)), n - 1]; ok = (first[:, 0] > LO + 40) & (last[:, 0] < HI - 40)
I = dict(np.load(D / 'itf.npz')); it = I['t']; iu = A.uv(I['ra'], I['dec']); cd = I['dt']; c_ = np.cos(np.radians(I['dec'])); iv = np.stack([I['vx'], I['vy']], 1)
def unit2(U, V): E, N = basis(U.reshape(-1, 3)); d = (V - U).reshape(-1, 3); return np.stack([(d * E).sum(1), (d * N).sum(1)], -1).reshape(*U.shape[:-1], 2) * AS
def plant(cl, o):
    """Test: a tracklet of the member no. 17, 40 days after mid-sector, half an hour long, is put into the list."""
    global it, iu, iv, cd
    X = cl.S['helio'][17]; t = 2457000. + o['track']['btjd'][4] + o['plant'] + np.array([0., .02]); u = model(X, float((cl.S['jd'] * np.ones(1000))[17]), t, A.site(t, 'W84'), T, gm, G0, 4.)
    it[0] = t[0]; iu[0] = u[0]; cd[0] = .02; iv[0] = unit2(u[0], u[1]) / .02; I['key'][0] = 'PLANTEDW84'
def track(o, near=True, far=True):
    cl = cloud.Cloud(o['no'], n=1000, span=5, track=o); F = Fit(cl)
    if o.get('plant'): plant(cl, o)
    H = cl.S['helio'].copy(); j = np.asarray(cl.S['jd']) * np.ones(len(H)); of = np.round(j - G0) - (j - G0); A_ = np.ascontiguousarray(H)
    for k in range(len(A_)): drift(A_[k], of[k])
    S = propagate(A_, j + of, G0, .5, T, gm, TG, np.full(len(A_), 4, np.int64)).astype(float); out = dict(no=o['no'], neff=round(cl.neff), fits=[], n_near=0, n_far=0); tm = 2457000 + o['track']['btjd'][4]
    if far:
        w = np.flatnonzero(ok); a = np.full(len(w), 9e9); bi = np.zeros(len(w), int)
        for q in range(0, len(w), 500):
            k = w[q:q + 500]; u1 = seen(S, TG, first[k, 0], first[k, 4:7], G0); d1 = np.linalg.norm(u1[..., :3] - first[k, None, 1:4], axis=-1) * AS
            c = np.flatnonzero(d1.min(1) < 7200)
            if not len(c): continue
            k2 = k[c]; u2 = seen(S, TG, last[k2, 0], last[k2, 4:7], G0); mv = last[k2, 1:4] - first[k2, 1:4]; dm = np.linalg.norm(u2[..., :3] - u1[c][..., :3] - mv[:, None], axis=-1) * AS; L = np.linalg.norm(mv, axis=1)[:, None] * AS
            x = np.hypot(d1[c] / 3600, dm / (.2 * L + 60)) + 1e9 * (d1[c] > 7200); a[q + c] = x.min(1); bi[q + c] = x.argmin(1)
        for src in np.unique(Z['src']):
            z = np.flatnonzero((Z['src'][w] == src) & (a < 3)); out['n_far'] += len(z)
            for i in z[np.argsort(a[z])][:40]:
                k = w[i]; r = F.run(P[k, :n[k]], [cl.p[bi[i]], np.median(cl.p, 0)]); out['fits'].append(dict(src=src, name=str(Z['name'][k]), info=str(Z['info'][k])[:90], pre=round(float(a[i]), 2), years=round(float((first[k, 0] - tm) / 365.25), 2), arc_d=round(float(last[k, 0] - first[k, 0]), 1), **r))
    if near:
        L = []
        for d in range(-75, 75, 3):
            g = np.array([tm + d, tm + d + 3.]); u = seen(S, TG, g, A.earth(g), G0); mid = u[0, :, :3].mean(0); mid /= np.linalg.norm(mid); rad = np.linalg.norm(u[0, :, :3] - mid, axis=1).max() + .006
            i = np.flatnonzero((it >= g[0]) & (it < g[1])); i = i[(np.linalg.norm(iu[i] - mid, axis=1) < rad) & (cd[i] > .008) & (cd[i] < 1)]
            if not len(i): continue
            f = ((it[i] - g[0]) / 3)[:, None, None]; m = u[0, None, :, :3] * (1 - f) + u[1, None, :, :3] * f; s = np.linalg.norm(iu[i][:, None] - m, axis=-1) * AS; v = unit2(u[0, :, :3], u[1, :, :3]) / 3; dv = np.linalg.norm(iv[i][:, None] - v[None], axis=-1)
            er = .12 * np.linalg.norm(v, axis=1)[None] + 1.2 / cd[i][:, None]; x = np.hypot(s / 30, dv / er) + 1e9 * ((s > 60) | (dv > 3 * er)); L += [(x[q].min(), i[q], x[q].argmin(), s[q].min()) for q in range(len(i)) if x[q].min() < 1e8]
        out['n_near'] = len(L); L.sort()
        for x, i, b, s in L[:14]:
            t = np.array([it[i], it[i] + cd[i]]); u0 = iu[i]; E, N = basis(u0[None]); u1 = u0 + (E[0] * iv[i, 0] + N[0] * iv[i, 1]) * cd[i] / AS * 1.; u1 /= np.linalg.norm(u1); key = str(I['key'][i]); R_ = np.c_[t, [u0, u1], A.site(t, key[7:10]), [1., 1.]]
            r = F.run(R_, [cl.p[b], np.median(cl.p, 0)]); out['fits'].append(dict(src='ITF', name=key, pre=round(float(x), 2), days=round(float(it[i] - tm), 1), sep_arcsec=round(float(s), 1), mag=round(float(I['mag'][i]), 1), V=o.get('V'), ra=round(float(I['ra'][i]), 5), dec=round(float(I['dec'][i]), 5), rate_arcsec_day=np.round(iv[i], 1).tolist(), **r))
    [f.pop('best', None) for f in out['fits']]; out['fits'].sort(key=lambda f: -f['p']); return out
if __name__ == '__main__':
    J = json.load(open(sys.argv[2])); f = Path(sys.argv[3]); done = {json.loads(l)['no'] for l in open(f)} if f.exists() else set(); t0 = time.time()
    for o in J:
        if o['no'] in done: continue
        try: r = track(o, near='ANCH' not in os.environ, far=os.environ.get('ONLY') != 'near')
        except Exception as e: import traceback; traceback.print_exc(); r = dict(no=o['no'], error=repr(e)[:200], fits=[])
        open(f, 'a').write(json.dumps(r) + '\n'); print('%.0fs' % (time.time() - t0), o['no'], o['name'], r.get('n_near'), r.get('n_far'), [(q['src'], q['name'], q['p'], q['chi2']) for q in r['fits'][:3]], flush=True)
