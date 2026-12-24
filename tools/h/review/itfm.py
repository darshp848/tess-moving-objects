import sys, pickle, numpy as np
E = pickle.load(open(sys.argv[1], 'rb')); t = E['t']; L = [l.rstrip('\n') for l in open(sys.argv[2], encoding='latin1')]
def jd(y, m, d):
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3; return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045 - 0.5
T, RA, DE, ok = [], [], [], []
for l in L:
    try:
        T.append(jd(int(l[15:19]), int(l[20:22]), float(l[23:32]))); RA.append(15 * (int(l[32:34]) + int(l[35:37]) / 60 + float(l[38:44]) / 3600)); s = -1 if l[44] == '-' else 1; DE.append(s * (int(l[45:47]) + int(l[48:50]) / 60 + float(l[51:56]) / 3600)); ok.append(l)
    except Exception: pass
T, RA, DE = map(np.array, (T, RA, DE)); print(len(T), 'observations parsed of', len(L))
for lab in ('p2', 'p1'):
    ra, de, s = E[lab]; m = (T > t[0]) & (T < t[-1]); pr = np.interp(T, t, ra); pd = np.interp(T, t, de); ps = np.interp(T, t, s)
    d = np.hypot((RA - pr) * np.cos(np.radians(pd)), DE - pd) * 3600; tol = np.maximum(30, 1.5 * ps); hit = m & (d < tol); wide = m & (d < 600)
    print(lab, 'in time range', m.sum(), '; within max(30 arcsec, 1.5 x 95% radius):', hit.sum(), '; within 600 arcsec:', wide.sum())
    for k in np.where(hit | (wide & (lab == 'p2')))[0][:60]: print(f'   sep {d[k]:7.1f} arcsec tol {tol[k]:6.0f} dRA {(RA[k]-pr[k])*np.cos(np.radians(pd[k]))*3600:7.1f} dDec {(DE[k]-pd[k])*3600:7.1f} | {ok[k]}')
