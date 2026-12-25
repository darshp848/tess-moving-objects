"""Does a blind peak of another sector lie on the orbit of a signal (ground or ZTF places and its own track)? Joint fit, and the same for every other peak of the project's lists with like speed. pair.py KNOWNDIR TRACKS.json OBSDIR SIGNAL FIELD X KNOWN.csv..."""
import sys; SG, FL, XX = sys.argv[4:7]; FS = sys.argv[7:]; from tight import *; import csv
P = json.load(open(D / 'pin.json'))[SG]; y0 = np.array(P['helio_state']); tref = P['epoch']; OB = json.load(open(f'{W}/obs_{SG}.json')); t = np.array([x[0] for x in OB]) + 2400000.5 + UT; pos = A.site(t, 'I41'); U = A.uv(np.array([x[1] for x in OB]), np.array([x[2] for x in OB])); er = np.maximum([x[3] for x in OB], .5); F9 = Fit(type('X', (), dict(o=TR[SG], m=cloud.M(TR[SG]['sector'], TR[SG]['track']), sig=12.))()); k9 = [1, 4, 7]; t = np.r_[F9.t[k9], t]; pos = np.r_[F9.O[k9], pos]; U = np.r_[F9.U[k9], U]; er = np.r_[np.full(3, 12.), er]; sc = np.r_[np.full(3, .01), np.full(3, 1e-6)]
hel = lambda t: np.stack([np.interp(t, TESS[:, 0], TESS[:, j]) for j in (1, 2, 3)], 1) - A.S[0, 10].compute(t).T / A.AU
def fit(t2, u2, O2, e2):
    tt = np.r_[t, t2]; pp = np.r_[pos, O2]; uu = np.r_[U, u2]; ee = np.r_[er, e2]; o = np.argsort(tt); tt, pp, uu, ee = tt[o], pp[o], uu[o], ee[o]; E, N = basis(uu); f = lambda z: (lambda d, y: np.r_[(d * E).sum(1) * AS / ee, (d * N).sum(1) * AS / ee, 40 * max(0, (y[3:] @ y[3:]) * np.linalg.norm(y[:3]) / (2 * K2) - 1)])(model(y0 + z * sc, tref, tt, pp, T, gm, G0, 4.) - uu, y0 + z * sc)
    r = least_squares(f, np.zeros(6), x_scale='jac', max_nfev=60); y = y0 + r.x * sc; r0 = np.linalg.norm(y[:3]); return 2 * r.cost, 2 * len(tt) - 6, 1 / (2 / r0 - y[3:] @ y[3:] / K2), y
def rows(w):
    t0 = float(w['btjd']) + 2457000; u0 = A.uv(float(w['ra']), float(w['dec'])); v = float(w['speed_px_day']) * 21.; pa = np.radians(float(w['pa_deg'])); E, N = basis(u0[None]); tt = t0 + np.array([-8., 0, 8.]); u = np.array([u0 + (E[0] * np.sin(pa) + N[0] * np.cos(pa)) * v * d / AS for d in (-8, 0, 8)]); return tt, u / np.linalg.norm(u, axis=1)[:, None], hel(tt), np.array([20., 12., 20.])
R_ = [r for f in FS for r in csv.DictReader(open(f)) if r['ra'] and r['btjd']]; w = next(r for r in R_ if r['field'] == FL and r['x'] == XX); X = rows(w); m = model(y0, tref, X[0], X[2], T, gm, G0, 4.); E, N = basis(X[1]); print('peak minus orbit, arcsec, at -8, 0, +8 days: RA', (((X[1] - m) * E).sum(1) * AS).round(0).tolist(), 'Dec', (((X[1] - m) * N).sum(1) * AS).round(0).tolist()); c0 = fit(np.zeros(0), np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0)); c = fit(*X); print('chi2 without %.1f for %d, with %.1f for %d, a %.2f -> %.2f' % (c0[0], c0[1], c[0], c[1], c0[2], c[2]))
L = []
for r in R_:
    if r['field'][:5] != FL[:5] or abs(float(r['speed_px_day']) - float(w['speed_px_day'])) > 1.5: continue
    q = fit(*rows(r)); L.append((round(float(q[0]), 1), r['field'], r['x'], r['y'], r['z']))
L.sort(); print('peaks of that sector with like speed:', len(L), L[:4]); mv = []
for s, a in zip(np.random.default_rng(6).uniform(.05, 1.5, 200), np.random.default_rng(7).uniform(0, 2 * np.pi, 200)): uu = shifted(X[1], s * np.cos(a), s * np.sin(a)); mv.append(fit(X[0], uu, X[2], X[3])[0])
print('the same peak moved by 0.05 to 1.5 deg: lowest chi2 of 200', np.sort(mv)[:4].round(1).tolist())
tt = np.array([2458849.8, 2459593.3, 2461000.5]); json.dump(dict(chi2=c[0], dof=c[1], helio_icrf=c[3].tolist(), epoch_jd_tdb=tref, a=c[2], moved_lowest=float(np.min(mv)), peak=[FL, XX], field_peaks=len(L)), open(D / f'pair_{SG}.json', 'w'))
