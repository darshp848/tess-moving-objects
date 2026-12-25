"""C44 against the isolated Euclid tracklets ELC000Q (station 273, 21 to 23 November 2023), with the spacecraft places printed in the file. c44_euclid.py KNOWNDIR TRACKS.json OBSDIR
Orbit from the ZTF places and the S31 track (as in pin.py), with and without six Euclid places (0.3 arcsec); the same with the Euclid places moved."""
import sys; from tight import *; no = 'C44'; L = open(D / 'elc.txt').read().split('\n'); E_ = []
for a, b in zip(L[::2], L[1::2]):
    d = float(a[23:32]); j = dt.date(int(a[15:19]), int(a[20:22]), 1).toordinal() + 1721424.5 + d - 1; ra = 15 * (int(a[32:34]) + int(a[35:37]) / 60 + float(a[38:44]) / 3600); de = (-1 if a[44] == '-' else 1) * (int(a[45:47]) + int(a[48:50]) / 60 + float(a[51:56]) / 3600); v = [float(x.replace(' ', '')) for x in (b[34:45], b[46:57], b[58:69])]; E_.append((j + UT, ra, de, *v))
E_ = np.array(E_); print(len(E_), 'Euclid places', E_[0].round(5).tolist(), 'distance from the Earth, au', np.linalg.norm(E_[0, 3:]).round(5)); k = np.linspace(0, len(E_) - 1, 8).astype(int); X = E_[k]; te = X[:, 0]; Oe = A.earth(te) + X[:, 3:]
OB = json.load(open(f'{W}/obs_C44.json')); t = np.array([x[0] for x in OB]) + 2400000.5 + UT; pos = A.site(t, 'I41'); U = A.uv(np.array([x[1] for x in OB]), np.array([x[2] for x in OB])); er = np.array([x[3] for x in OB]); F9 = Fit(type('X', (), dict(o=TR[no], m=cloud.M(TR[no]['sector'], TR[no]['track']), sig=12.))()); k9 = [1, 4, 7]; t = np.r_[F9.t[k9], t]; pos = np.r_[F9.O[k9], pos]; U = np.r_[F9.U[k9], U]; er = np.r_[np.full(3, 12.), er]; J = json.load(open(D / 'pin.json'))['C44']; y0 = np.array(J['helio_state']); tref = J['epoch']; sc = np.r_[np.full(3, .01), np.full(3, 1e-6)]
def el(y): r = np.linalg.norm(y[:3]); er_ = np.array([[1, 0, 0], [0, np.cos(EPS), np.sin(EPS)], [0, -np.sin(EPS), np.cos(EPS)]]); X_, V = er_ @ y[:3], er_ @ y[3:]; L_ = np.cross(X_, V); ev = np.cross(V, L_) / K2 - X_ / r; e = np.linalg.norm(ev); return [round(float(v), 3) for v in (1 / (2 / r - V @ V / K2), e, np.degrees(np.arccos(L_[2] / np.linalg.norm(L_))), np.degrees(np.arctan2(L_[0], -L_[1])) % 360, r)]
def fit(dra=0., dde=0., use=True, se=.3, only=False):
    ue = A.uv(X[:, 1] + dra / np.cos(np.radians(X[:, 2])), X[:, 2] + dde); tt, pp, uu, ee = (te, Oe, ue, np.full(len(te), se)) if only else (t, pos, U, er) if not use else (np.r_[t, te], np.r_[pos, Oe], np.r_[U, ue], np.r_[er, np.full(len(te), se)]); o = np.argsort(tt); tt, pp, uu, ee = tt[o], pp[o], uu[o], ee[o]; E, N = basis(uu)
    def f(z): y = y0 + z * sc; d = model(y, tref, tt, pp, T, gm, G0, 4.) - uu; return np.r_[(d * E).sum(1) * AS / ee, (d * N).sum(1) * AS / ee]
    z = np.zeros(6)
    for _ in range(3): r = least_squares(f, z, x_scale='jac', max_nfev=100); z = r.x
    y = y0 + z * sc; q = f(z).reshape(2, -1) * ee; e_ = ee == se; return 2 * r.cost, 2 * len(tt) - 6, y, q, e_, tt
c0, n0, y, q, e_, tt = fit(use=False); print('without Euclid: chi2 %.1f for %d' % (c0, n0), el(y)); m = model(y, tref, te, Oe, T, gm, G0, 4.); ue = A.uv(X[:, 1], X[:, 2]); E, N = basis(ue); print('Euclid minus orbit, arcsec: RA %s Dec %s' % ((-(m - ue) * E).sum(1).__mul__(AS).round(0).tolist(), (-(m - ue) * N).sum(1).__mul__(AS).round(0).tolist()))
c1, n1, y, q, e_, tt = fit(); print('with Euclid: chi2 %.1f for %d, chance %.3g' % (c1, n1, chi2.sf(c1, n1)), el(y), '\n  residuals, arcsec, MJD RA Dec', np.c_[(tt - 2400000.5).round(2), q.T.round(2)].tolist())
print('same with the Euclid places moved (deg RA, Dec): chi2'); rg = np.random.default_rng(4); R_ = []
for s, a in zip(rg.uniform(.3, 3, 24), rg.uniform(0, 2 * np.pi, 24)): c, n, *_ = fit(s * np.cos(a), s * np.sin(a)); R_.append(round(float(c), 1))
print(' ', sorted(R_)); json.dump(dict(chi2=c1, dof=n1, state=y.tolist(), epoch=tref, moved=R_), open(D / 'c44_euclid.json', 'w'))
