"""Third set of places: MPCORB orbits with two or more oppositions, a over 5.5 au and U 4 to 9 (or none). Place on the last day of observation, 30 days before, and the same season of the first year of the arc (3 arcsec). anchors_multi.py KNOWNDIR"""
import sys; from anchors import *
R = []
for l in gzip.open(D / 'mpc/MPCORB.DAT.gz', 'rt', encoding='latin1'):
    if len(l) < 202 or l[131:132] != '-' or l[105] in '0123': continue
    try:
        e, a = float(l[70:79]), float(l[92:103])
        if not a > 5.5 or e >= 1: continue
        p = l[20:25]; ep = dt.date({'I': 18, 'J': 19, 'K': 20}[p[0]] * 100 + int(p[1:3]), B62[p[3]], B62[p[4]]).toordinal() + 1721424.5; tl = dt.datetime.strptime(l[194:202], '%Y%m%d').date().toordinal() + 1721425.; yr = int(l[132:136]) - int(l[127:131])
        M = (r(float(l[26:35])) + np.pi) % (2 * np.pi) - np.pi; y = elements_to_state(a * (1 - e), e, r(float(l[59:68])), r(float(l[48:57])), r(float(l[37:46])), M / (np.sqrt(K2) / a**1.5))[0]; R.append((l[166:194].strip(), 'arc %s U %s H %s' % (l[127:136], l[105], l[8:13].strip()), ep, y, [tl - 365.25 * yr, tl - 30, tl]))
    except (ValueError, KeyError): continue
LO = 2451179 - 9000; HI = 2461800; T, gm = planets(LO, HI); g0 = LO + .5; P = []; K_ = []
for x in R:
    y = x[3].copy(); of = np.round(x[2] - g0) - (x[2] - g0); drift(y, of); u = np.unique(np.round(np.array(x[4]) - g0).astype(int))
    if u.min() < 9000: continue
    O = propagate(y[None], np.array([x[2] + of]), g0, .5, T, gm, u, np.array([4])); row = np.full((6, 8), np.nan)
    for j, d in enumerate(u): t = g0 + d; z = O[j, 0].astype(float); o = earth(t); drift(z, -np.linalg.norm(z[:3] - o) / C); v = z[:3] - o; row[j] = [t, *(v / np.linalg.norm(v)), *o, 3.]
    P.append(row); K_.append(x)
print(len(R), 'orbits,', len(P), 'used'); np.savez(D / 'anchors_multi.npz', P=np.array(P), name=np.array([x[0] for x in K_]), src=np.array(['MULTI'] * len(P)), info=np.array([x[1] for x in K_]), dist=np.zeros(len(P)))
