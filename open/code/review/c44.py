"""Reviewer, C44: the orbit of 2020 (ZTF normal places and the S31 track, the session's fit program) carried to the Euclid tracklet ELC000Q of 21 to 23 Nov 2023,
seen from the spacecraft (Earth centre plus the offset printed in the tracklet file). The orbits allowed in 2020 form a thin band on the sky in 2023.
Asked: how long and how thick is the band, where on it is the tracklet, and does the tracklet move as the band asks at that point (place 2 days later)?
c44.py S_DIR ZTF_OBS.json"""
import sys, json, datetime as dt, numpy as np, cloud, orbfit
from search import orbit, known
S = sys.argv[1]; L = open(S + '/known/elc.txt').read().split('\n'); E = []
for a, b in zip(L[::2], L[1::2]):
    if len(a) < 60: continue
    d = float(a[23:32]); m = dt.date(int(a[15:19]), int(a[20:22]), 1).toordinal() + 1721424.5 + d - 1 - 2400000.5; ra = 15 * (int(a[32:34]) + int(a[35:37]) / 60 + float(a[38:44]) / 3600); de = (-1 if a[44] == '-' else 1) * (int(a[45:47]) + int(a[48:50]) / 60 + float(a[51:56]) / 3600); E.append((m, ra, de, *[float(x.replace(' ', '')) for x in (b[34:45], b[46:57], b[58:69])]))
E = np.array(E); print('Euclid places', len(E), 'MJD %.3f to %.3f' % (E[0, 0], E[-1, 0]), 'spacecraft from the Earth %.4f au' % np.linalg.norm(E[0, 3:])); c = np.cos(np.radians(E[0, 2]))
v = np.polyfit((E[:, 0] - E[:, 0].mean()) * 24, np.c_[(E[:, 1] - E[0, 1]) * c * 3600, (E[:, 2] - E[0, 2]) * 3600], 2); print('tracklet motion %.2f E %.2f N arcsec/hour; scatter about a curve %.2f arcsec' % (v[1, 0], v[1, 1], np.std(np.c_[(E[:, 1] - E[0, 1]) * c * 3600, (E[:, 2] - E[0, 2]) * 3600] - np.polyval(v[:, 0], (E[:, 0] - E[:, 0].mean()) * 24)[:, None] * [1, 0] - np.polyval(v[:, 1], (E[:, 0] - E[:, 0].mean()) * 24)[:, None] * [0, 1])))
ob = [tuple(o[:5]) for o in json.load(open(sys.argv[2])) if o[4] == 'ztf']; C = cloud.Cloud('C44', n=3000, span=80); f = orbfit.fit(C, ob); print('orbit of 2020: %d ZTF places, chi2 %.1f' % (len(ob), f['chi']), f['el'], 'arc MJD %.0f to %.0f' % (min(o[0] for o in ob), max(o[0] for o in ob)))
P = orbfit.draws(f, 2500); Sx = orbit.pack(C.fr, P, np.zeros(len(P))); k = [0, len(E) // 2, len(E) - 1]; jd = [cloud.tdb(E[i, 0]) for i in k]; Q = orbit.Orbits(Sx['bary'], Sx['jd'], Sx['jd'].min() - 5, max(jd) + 5, h=2.); D = []
for i, j in zip(k, jd):
    ra, de = known.unit2sky(Q.seen(j, cloud.site_xyz(None, E[i, 0]) + E[i, 3:])[0]); D.append(np.c_[((ra - E[i, 1] + 180) % 360 - 180) * c * 3600, (de - E[i, 2]) * 3600])
D = np.array(D); x1 = D[0]; print('orbit of 2020 minus Euclid at the start of the tracklet: best orbit %.0f E %.0f N arcsec; band of allowed orbits, 1 sigma along %.0f arcsec (%.1f arcmin)' % (x1[0, 0], x1[0, 1], np.sqrt(np.linalg.eigvalsh(np.cov(x1.T))[1]), np.sqrt(np.linalg.eigvalsh(np.cov(x1.T))[1]) / 60))
w, V = np.linalg.eigh(np.cov(x1.T)); a = V[:, 1]; b = V[:, 0]; s = (x1 - x1.mean(0)) @ a; t = (x1 - x1.mean(0)) @ b; s0 = (0 - x1.mean(0)) @ a; t0 = (0 - x1.mean(0)) @ b; near = abs(s - s0) < 400
pt = np.polyfit(s[near], t[near], 2); thick = np.std(t[near] - np.polyval(pt, s[near])); print('the tracklet lies %.2f sigma along the band; across the band it is %.2f arcsec from the band, whose thickness there is %.2f arcsec (1 sigma, %d orbits within 400 arcsec)' % (s0 / np.sqrt(w[1]), t0 - np.polyval(pt, s0), thick, near.sum()))
for n, name in ((1, 'middle'), (2, 'end')):
    dm = D[n] - D[0]; out = []
    for q in range(2): p = np.polyfit(s[near], dm[near, q], 2); out += [np.polyval(p, s0), np.std(dm[near, q] - np.polyval(p, s[near]))]
    print('  motion test, %s of the tracklet (%.2f days later): orbit at that point of the band minus Euclid: %.2f E %.2f N arcsec; spread of the band there %.2f %.2f; change along the whole band (3 sigma each way) %.1f %.1f arcsec' % (name, E[k[n], 0] - E[0, 0], out[0], out[2], out[1], out[3], np.ptp(dm[abs(s) < 3 * np.sqrt(w[1]), 0]), np.ptp(dm[abs(s) < 3 * np.sqrt(w[1]), 1])))
json.dump(dict(along_sigma_arcsec=float(np.sqrt(w[1])), thick=float(thick), across=float(t0 - np.polyval(pt, s0)), along_sig=float(s0 / np.sqrt(w[1]))), open('c44_band.json', 'w'))
