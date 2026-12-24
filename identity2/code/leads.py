"""MPC isolated tracklets near our orbits. leads.py OUT.json GROUP...   Lead: within 30" of the cloud, motion within 20% or 3"/h.
Then a joint fit of the TESS places and the tracklet: TESS within 21", tracklet rms up by less than 0.15" against a fit of the tracklet alone. The same with the whole cloud moved by 1 deg, 8 directions."""
import sys, json, numpy as np, core
from concurrent.futures import ProcessPoolExecutor
from core import Set, Frame, fit, off, unit
W = core.DL.parent / 'work'; I = {k: v for k, v in np.load(W / 'itf.npz').items()}; OB = {k: v for k, v in np.load(W / 'itf_obs.npz').items()}; TR = json.load(open('../data/tracks.json')); C = dict(np.load('../data/clouds.npz')); GO = json.load(open('../data/ground_orbits.json'))
g_ = (I['n'] >= 2) & (I['dt'] > .1) & (I['dt'] < 12) & (I['t'] > 2451000) & (I['t'] < 2461500); I = {k: v[g_] for k, v in I.items()}; UT = unit(I['ra'], I['dec'])
def tess(g): T = [TR['tracks'][s] for s in TR['groups'][g]]; t = np.concatenate([x['t'] for x in T]); return Set(t, core.tess(t), unit(np.concatenate([x['ra'] for x in T]), np.concatenate([x['dec'] for x in T])), np.full(len(t), 6.))
def shift(u, a, b): e = np.stack([-u[:, 1], u[:, 0], 0 * u[:, 0]], 1); e /= np.linalg.norm(e, axis=1)[:, None]; v = u + a * e + b * np.cross(u, e); return v / np.linalg.norm(v, axis=1)[:, None]
def run(a):
    g, use = a; T = tess(g); one = use == 'ground'; X = np.array([GO[g]['state']]) if one else C[g][:900 if len(C[g]) < 2000 else 2500]; t0 = GO[g]['epoch'] if one else float(C[g + '_t0']); lo, hi = (2451000, 2461500) if one or len(TR['groups'][g]) == 2 else (t0 - 400, t0 + 400)
    days = np.arange(lo, hi + 1, 1.); ob = core.earth(days); t1 = float(np.round(t0 - core.TG) + core.TG); Q = []
    for x in X: D = core.look(np.r_[x[:3] + (t1 - t0) * x[3:], x[3:]], t1, days, ob, core.P, core.MASS); Q.append((D / np.linalg.norm(D, axis=1)[:, None]).astype(np.float32))
    Q = np.array(Q); cen = Q.mean(0); cen /= np.linalg.norm(cen, axis=1)[:, None]; rad = np.arccos(np.clip((Q * cen[None]).sum(2).min(0), -1, 1)); r = []
    for k, (sa, sb) in enumerate([(0, 0)] + [(np.radians(1) * np.cos(q), np.radians(1) * np.sin(q)) for q in np.arange(8) * np.pi / 4]):
        U = UT if k == 0 else shift(UT, sa, sb); tt = core.utc2tdb(I['t']); ok = (tt > lo) & (tt < hi - 1); i = np.clip((tt - lo).astype(int), 0, len(days) - 2); f = tt - lo - i; j = np.where(ok & ((U * cen[i]).sum(1) > np.cos(np.minimum(rad[i] + np.radians(.03) + 6e-4, 1.5))))[0]
        for m in j:
            q = Q[:, i[m]] * (1 - f[m]) + Q[:, i[m] + 1] * f[m]; q = q / np.linalg.norm(q, axis=1)[:, None]; d = np.linalg.norm(q - U[m], axis=1) * core.AS; b = d.argmin(); gap = 0 if one else np.percentile([np.sort(np.linalg.norm(q - q[c], axis=1))[1] for c in range(40)], 95) * core.AS
            if d[b] > 30 + gap: continue
            v = (Q[b, i[m] + 1] - Q[b, i[m]]) * core.AS / 24; e = np.array([-U[m, 1], U[m, 0], 0]); e /= np.linalg.norm(e); vx, vy = v @ e, v @ np.cross(U[m], e); dv = np.hypot(vx - I['vx'][m], vy - I['vy'][m])
            if dv > max(3, .2 * np.hypot(vx, vy)): continue
            s = slice(I['s'][m], I['s'][m] + I['n'][m]); ky = I['key'][m].decode(); o = core.ground(OB['jd'][s], ky[7:]); L = dict(key=ky, t=float(I['t'][m]), date=str(np.datetime64('1970-01-01') + np.timedelta64(int((I['t'][m] - 2440587.5) * 1440), 'm')), n=int(I['n'][m]), dt_h=round(float(I['dt'][m]), 2), d=round(float(d[b]), 1), gap=round(float(gap), 1), dv=round(float(dv), 2), v=round(float(np.hypot(vx, vy)), 2), mag=float(I['mag'][m]), pos=[round(float(I['ra'][m]), 4), round(float(I['dec'][m]), 4)])
            if o is None: L['fit'] = 'station without coordinates'; r.append((k, L)); continue
            u = unit(OB['ra'][s], OB['dec'][s]); u = u if k == 0 else shift(u, sa, sb); G = Set(core.utc2tdb(OB['jd'][s]), o, u, np.full(len(o), .5)); S = G + T; fr = Frame(T)
            st = [fr.par(X[c], t0) for c in d.argsort()[:3]]; z = fit(S, st, fr, 60); h = off(z[0], S, fr); n = len(o); tm = np.c_[np.ones(n), G.t - G.t.mean()]; pl = np.stack([(u * G.E[:1]).sum(1), (u * G.N[:1]).sum(1)], 1) * core.AS; al = pl - tm @ np.linalg.lstsq(tm, pl, rcond=None)[0]; ra = np.sqrt((al**2).mean()); rj = np.sqrt((h[:n]**2).mean()); mx = np.hypot(*h[n:].T).max()
            L.update(rms_alone=round(float(ra), 2), rms=round(float(rj), 2), tess_max=round(float(mx), 1), conv=bool(z[2]), passes=bool(mx < 21 and rj - ra < .15), el={a: round(float(b_), 3) for a, b_ in core.elements(core.tostate(z[0], fr.F, fr.o0), fr.t0).items()}); r.append((k, L))
    return g, use, r
if __name__ == '__main__':
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for g, use, r in ex.map(run, [(g.split(':')[0], 'cloud' if ':' in g or g not in GO else 'ground') for g in sys.argv[2:]]):
            real = [L for k, L in r if k == 0]; sh = [L for k, L in r if k]; print(g, use, 'leads', len(real), 'pass', sum(bool(L.get('passes')) for L in real), '| moved by 1 deg: leads per copy %.1f, pass per copy %.2f' % (len(sh) / 8, sum(bool(L.get('passes')) for L in sh) / 8), flush=True); out[g + ':' + use] = dict(real=real, moved_leads=len(sh), moved_pass=sum(bool(L.get('passes')) for L in sh))
            for L in real:
                if L.get('passes', True): print('   ', json.dumps(L), flush=True)
    json.dump(out, open(sys.argv[1], 'w'), indent=0)
