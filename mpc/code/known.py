"""Known object? One orbit against the MPC orbit file + daily update, isolated tracklets, OrbitSift and Giorgi positions.
known.py NAME state.json   (state.json: {ep, x, sig}); lists in /tmp/w/known. itf.npz is made by known_itf.py."""
import sys, json, gzip, glob, csv, numpy as np; sys.path.insert(0, sys.path[0]); from orbit import *
W = '/tmp/w/known/'
def geo(jd_tdb): return np.array([(K[0, 3].compute(j) + K[3, 399].compute(j)) / AU for j in jd_tdb])
def track(x, ep, lo, hi, step=1.):
    """Geocentric unit vectors on a grid of days: cubic spline."""
    from scipy.interpolate import CubicSpline
    t = np.arange(lo - 3, hi + 4, step); f = orbit(x, ep, t[0] - 1, t[-1]); O = geo(t); P = []
    for j, o in zip(t, O):
        r = 20.
        for _ in range(4): D = f(j - r / CL)[0, :3] - o; r = np.linalg.norm(D)
        P.append(D / r)
    return CubicSpline(t, np.array(P))
def unit(ra, de): ra, de = np.radians(ra), np.radians(de); return np.c_[np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]
def sep(sp, t, ra, de): d = sp(t) - unit(ra, de); return np.degrees(np.sqrt((d * d).sum(1))) * 3600
def orbits():
    B = {c: i for i, c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}; import datetime as dt; R = []; n = {}
    for f, op in ((W + 'MPCORB.DAT.gz', gzip.open), (W + 'DAILY.DAT', open)):
        for l in op(f, 'rt', encoding='latin1'):
            if len(l) < 160 or l[0] == '-': continue
            try: e, a, M, w, N, i = (float(l[p:q]) for p, q in ((70, 79), (92, 103), (26, 35), (37, 46), (48, 57), (59, 68)))
            except ValueError: continue
            n[f] = n.get(f, 0) + 1
            if a * (1 + e) < 7.5 or e >= 1: continue
            s = l[20:25]; jd = dt.date({'I': 18, 'J': 19, 'K': 20}[s[0]] * 100 + int(s[1:3]), B[s[3]], B[s[4]]).toordinal() + 1721424.5; R.append((l[166:194].strip() or l[:7], jd, a, e, i, N, w, M, l[8:13]))
    print('orbits read', n, 'kept (aphelion over 7.5 au)', len(R)); return R
def kep(R, t):
    """Heliocentric ICRF places (two-body) of many orbits at t."""
    q = np.array([r[1:8] for r in R], float); jd, a, e = q[:, 0], q[:, 1], q[:, 2]; i, N, w, M = np.radians(q[:, 3:7]).T; M = M + np.sqrt(GMS / a**3) * (t - jd); M = (M + np.pi) % (2 * np.pi) - np.pi; E = M + e * np.sin(M)
    for _ in range(60): E -= np.clip((E - e * np.sin(E) - M) / (1 - e * np.cos(E)), -.5, .5)
    X, Y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); c, s = np.cos, np.sin
    x = X * (c(N) * c(w) - s(N) * s(w) * c(i)) - Y * (c(N) * s(w) + s(N) * c(w) * c(i)); y = X * (s(N) * c(w) + c(N) * s(w) * c(i)) + Y * (c(N) * c(w) * c(i) - s(N) * s(w)); z = X * s(w) * s(i) + Y * c(w) * s(i); o = np.radians(23.43929111); return np.c_[x, y * c(o) - z * s(o), y * s(o) + z * c(o)]
def check(name, x, ep, lo=2446000., hi=2461400., R=None):
    out = {'object': name}; sp = track(x, ep, lo, hi)
    # 1 isolated tracklets
    Z = np.load(W + 'itf.npz'); t = Z['jd'] + 69.2 / 86400; k = (t > lo) & (t < hi); s = np.full(len(t), 9e9); s[k] = sep(sp, t[k], Z['ra'][k], Z['dec'][k]); near = np.flatnonzero(s < 120); out['itf_n'] = int(k.sum()); out['itf_within_120'] = [(Z['line'][j].decode(), round(float(s[j]), 1)) for j in near[np.argsort(s[near])][:30]]
    # 2 distant orbits of the MPC, five dates
    if R is not None:
        D = []; dates = [2455180., 2456500., 2458100., 2458860., 2460600., 2461398.]
        for q in dates:
            sun = K[0, 10].compute(q) / AU; g = geo([q])[0]; v = kep(R, q - .15) + sun - g; v /= np.linalg.norm(v, axis=1)[:, None]; D.append(np.degrees(2 * np.arcsin(np.clip(np.linalg.norm(v - sp(q) / np.linalg.norm(sp(q)), axis=1) / 2, 0, 1))))
        D = np.array(D); m = D.max(0); o = np.argsort(m)[:3]; out['mpcorb_nearest_worst_of_dates_deg'] = [(R[j][0], round(float(m[j]), 2), [round(float(v), 2) for v in D[:, j]], R[j][2:7]) for j in o]; j = np.unravel_index(D.argmin(), D.shape); out['mpcorb_nearest_single_date'] = (R[j[1]][0], dates[j[0]], round(float(D.min()), 3), R[j[1]][2:7])
        e = elements(x, ep); pole = lambda i, N: np.c_[np.sin(i) * np.sin(N), -np.sin(i) * np.cos(N), np.cos(i)]; q = np.radians(np.array([r[4:6] for r in R])); d = np.degrees(np.arccos(np.clip(pole(q[:, 0], q[:, 1]) @ pole(np.radians([e['i']]), np.radians([e['node']]))[0], -1, 1))); o = np.argsort(d)[:3]; out['mpcorb_nearest_plane'] = [(R[j][0], round(float(d[j]), 2), R[j][2:7]) for j in o]
    # 3 OrbitSift, 4 Giorgi positions
    P = np.load(W + 'pub.npz'); s = sep(sp, P['jd'] + 69.2 / 86400, P['ra'], P['dec']); o = np.argsort(s)[:3]; out['published_positions'] = {'n': len(s), 'nearest': [(str(P['name'][j]), round(float(s[j]) / 3600, 3), 'deg') for j in o]}
    return out
if __name__ == '__main__':
    R = orbits()
    for a in sys.argv[1:]: n, f = a.split('='); d = json.load(open(f)); print(json.dumps(check(n, np.array(d['x']), d['ep'], R=R), indent=0), flush=True)
