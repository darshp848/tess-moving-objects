import gzip, numpy as np, datetime
from jplephem.spk import SPK
T = np.load('/home/user/data/fu/review_s6/misc/table.npz'); mj = T['mjd']; RD = T['radec']; lam = T['lam']; P = np.array([[np.interp(0.448, lam, RD[:, i, k]) for k in (0, 1)] for i in range(len(mj))])
def unpack(s):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[s[0]] + int(s[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    return (datetime.date(c, f(s[3]), f(s[4])) - datetime.date(1858, 11, 17)).days + 2400000.5
S = SPK.open('/home/user/data/jpl/de440s.bsp'); AU = 149597870.7; k2 = 0.01720209895**2; eps = np.radians(23.4392911111)
def place(jd, ep, M, w, O, i, e, a):
    n_ = np.sqrt(k2 / a**3); Mt = np.radians(M) + n_ * (jd - ep); E = Mt
    for _ in range(60): E = E - (E - e * np.sin(E) - Mt) / (1 - e * np.cos(E))
    x = a * (np.cos(E) - e); y = a * np.sqrt(1 - e * e) * np.sin(E); cw, sw, cO, sO, ci, si = np.cos(np.radians(w)), np.sin(np.radians(w)), np.cos(np.radians(O)), np.sin(np.radians(O)), np.cos(np.radians(i)), np.sin(np.radians(i))
    X = (cO * cw - sO * sw * ci) * x + (-cO * sw - sO * cw * ci) * y; Y = (sO * cw + cO * sw * ci) * x + (-sO * sw + cO * cw * ci) * y; Z = sw * si * x + cw * si * y
    d = np.array([X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)]) - (S[0, 3].compute(jd) + S[3, 399].compute(jd) - S[0, 10].compute(jd)) / AU; return d / np.linalg.norm(d)
started = False; n = 0; out = []; early = 0
for l in gzip.open('/home/user/data/mpc/MPCORB.DAT.gz', 'rt', errors='replace'):
    if not started:
        started = l.startswith('-----'); continue
    if len(l) < 202 or not l[92:103].strip(): continue
    try:
        a = float(l[92:103]); e = float(l[70:79])
        if not (a * (1 + e) > 10 and e < 1): continue
        lo = l[194:202]; m = (datetime.date(int(lo[:4]), int(lo[4:6]), int(lo[6:8])) - datetime.date(1858, 11, 17)).days
        if m < mj[0] or m > mj[-1]: early += 1; continue
        u = place(m + 2400000.5, unpack(l[20:25]), float(l[26:35]), float(l[37:46]), float(l[48:57]), float(l[59:68]), e, a); ra, de = np.radians(P[int(m - mj[0])]); t = np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)]); n += 1
        out.append((np.degrees(np.arccos(np.clip(u @ t, -1, 1))), l[166:194].strip(), lo, a, e, float(l[59:68]), l[127:136].strip()))
    except Exception: continue
out.sort(); print('orbits with aphelion > 10 au and last observation in 2010-2026:', n, '; last observation outside that range (not checked):', early); print('nearest to my orbit on the day of their own last observation (deg, name, last obs, a, e, i, arc):'); [print('  ', (round(o[0], 2),) + o[1:]) for o in out[:6]]
