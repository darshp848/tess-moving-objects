"""Outside reviewer, A19 step 2. Own n-body fit (own_orbit.py of review_n1/review_a24: Sun + 8 planets, DE440s, DOP853; no search/orbit.py).
Data: MY DECam places (cut.json, Gaia-tied, 0.12 arcsec) and the three blind TESS peaks (x, y, vx, vy at the field's own tref from the JSON
files), each turned into two sky points at tref -1 and +1 day (5 arcsec each: place 3.5 arcsec, rate 3.5 arcsec per day). v1 used -6 and +6 days on a straight line; that is wrong by up to 44 arcsec, because the path seen from TESS curves (log kept: orb_a19_v1_linear_track_wrong.log). Start values: my own grid, not the claimed orbit.
Repo geometry helpers only (headers, TESS place). orb_a19.py x DE440s.bsp"""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/tess-moving-objects')
import own_orbit as oo
from search import known
oo.EP = 2458530.5; CTIO = (-70.8065, -30.1697, 2207.); ERR = 0.12; TERR = 5.0
C = [r for r in json.load(open('cut.json')) if r.get('status') == 'ok' and 'ra' in r]
G = []; GL = []
for r in sorted(C, key=lambda r: r['mjd_mid']):
    jd, g = oo.earth_site(r['mjd_mid'], CTIO); G.append((float(jd), g, r['ra'], r['dec'], ERR)); GL.append(r['image'] + ' ' + r['filt'])
PEAK = {9: (1, 1, 1556.0472456360776, 313.40240602276685, 692.7662344565772, -7.928992942912687, -1.8959816573958292, 9.9),
        35: (2, 3, 2267.487367711675, 1375.1311274224904, 540.0627968736354, 8.367123252273569, 2.0159070346755983, 11.3),
        62: (2, 4, 3001.303498796271, 371.18931127574575, 1676.4879094206674, 8.60172525894233, 2.0297002239150426, 16.6)}
W = {}; OB = {}; T = {}; TL = {}
for s, (cam, ccd, tref, x, y, vx, vy, z) in PEAK.items():
    h = known.field(s, cam, ccd); W[s] = known.wcs_of(h); OB[s] = known.tess(s); T[s] = []; TL[s] = []
    for dt in (0.,):
        ra, de = W[s].all_pix2world(x + vx * dt, y + vy * dt, 0); bx, by = known.sky2pix(W[s], float(ra), float(de)); assert abs(bx[0] - x - vx * dt) < .02 and abs(by[0] - y - vy * dt) < .02
        T[s].append((tref + dt + 2457000, np.asarray(OB[s](tref + dt)).ravel()[:3], float(ra), float(de), TERR)); TL[s].append('TESS S%d tref%+d d' % (s, dt))
    print('S%d %d-%d tref %.3f frames %.2f to %.2f; peak sky at tref: %.4f %.4f' % (s, cam, ccd, tref, h['t0'], h['t1'], T[s][0][2], T[s][0][3]), flush=True)
def at_peak(x, cov, s, n=100):
    cam, ccd, tref, px, py, vx, vy, z = PEAK[s]; o = np.asarray(OB[s](tref)).ravel()[:3]; sk = oo.sky(x, [(tref + 2457000, o)])[0]; a, b = known.sky2pix(W[s], sk[0], sk[1])
    sk2 = oo.sky(x, [(tref + 2457001, np.asarray(OB[s](tref + 1)).ravel()[:3])])[0]; a2, b2 = known.sky2pix(W[s], sk2[0], sk2[1])
    X = np.random.default_rng(1).multivariate_normal(x, cov, n); S = np.array([oo.sky(v, [(tref + 2457000, o)])[0] for v in X]); sx, sy = known.sky2pix(W[s], S[:, 0], S[:, 1]); ok = np.isfinite(sx)
    print('   S%d peak (%.1f, %.1f) v (%+.2f, %+.2f) z %.1f | orbit at tref: (%.1f, %.1f) v (%+.2f, %+.2f), scatter 1 sigma %.1f x %.1f px (%d of %d draws on chip map) | peak - orbit %+.1f, %+.1f px; delta %.2f au' % (s, px, py, vx, vy, z, a[0], b[0], a2[0] - a[0], b2[0] - b[0], np.nanstd(sx), np.nanstd(sy), ok.sum(), n, px - a[0], py - b[0], sk[2]), flush=True)
    return dict(peak=[px, py], pred=[float(a[0]), float(b[0])], v=[float(a2[0] - a[0]), float(b2[0] - b[0])], scatter=[float(np.nanstd(sx)), float(np.nanstd(sy))])
# own start: two-point guess on a grid of heliocentric distance and its rate, screened on ground + S9
def start(r1, rd):
    def pt(d, r):
        u = np.array([np.cos(np.radians(d[3])) * np.cos(np.radians(d[2])), np.cos(np.radians(d[3])) * np.sin(np.radians(d[2])), np.sin(np.radians(d[3]))]); S = oo.K[0, 10].compute(d[0]) / oo.AU; e = d[1] - S; b = e @ u; return d[1] + (-b + np.sqrt(b * b - e @ e + r * r)) * u
    a, b = G[0], G[-1]; dt = b[0] - a[0]; P1 = pt(a, r1); P2 = pt(b, r1 + rd * dt); v = (P2 - P1) / dt; tm = (a[0] + b[0]) / 2; x = np.r_[(P1 + P2) / 2, v]
    sol = oo.solve_ivp(oo.rhs, (tm, oo.EP), x, method='DOP853', rtol=1e-10, atol=1e-12); return sol.y[:, -1]
D1 = G + T[9]; best = []
for r1 in np.arange(22., 28.01, 0.5):
    for rd in np.arange(-0.006, 0.0061, 0.001):
        x = start(r1, rd); f = oo.resid(x, D1); best.append((f @ f, r1, rd, x))
best.sort(key=lambda b: b[0]); print('start grid (ground + S9), best 4: ' + '; '.join('r %.1f rdot %+.3f chi2 %.0f' % b[:3][::-1][::-1][1:] + ' ' for b in best[:0]) + str([(round(b[1], 1), round(b[2], 3), round(b[0])) for b in best[:4]]), flush=True)
out = {}
fits = []
for b in best[:3]:
    x, c, f = oo.fit(b[3], D1); fits.append((f @ f, x, c, f)); print('  fit from start r %.1f rdot %+.3f: chi2 %.2f, elements %s' % (b[1], b[2], f @ f, {k: round(v, 3) for k, v in oo.elements(x).items()}), flush=True)
fits.sort(key=lambda b: b[0]); c2, xA, cA, fA = fits[0]
EA = oo.show('A: my DECam places + TESS S9 only', xA, cA, fA, D1, GL + TL[9]); out['A'] = dict(state=xA.tolist(), cov=cA.tolist(), chi2=float(c2), elements=EA)
print('--- A at the other two TESS peaks (not in the fit):'); out['A_at'] = {s: at_peak(xA, cA, s) for s in (35, 62)}
json.dump(out, open('orb_a19.json', 'w'), indent=1)
# B: + S35 -> S62
D2 = D1 + T[35]; xB, cB, fB = oo.fit(xA, D2); EB = oo.show('B: DECam + S9 + S35', xB, cB, fB, D2, GL + TL[9] + TL[35]); out['B'] = dict(state=xB.tolist(), cov=cB.tolist(), chi2=float(fB @ fB), elements=EB); print('--- B at S62 (not in the fit):'); out['B_at'] = {62: at_peak(xB, cB, 62)}
# C: all
D3 = D2 + T[62]; xC, cC, fC = oo.fit(xB, D3); EC = oo.show('C: DECam + three TESS peaks', xC, cC, fC, D3, GL + TL[9] + TL[35] + TL[62]); out['C'] = dict(state=xC.tolist(), cov=cC.tolist(), chi2=float(fC @ fC), elements=EC)
json.dump(out, open('orb_a19.json', 'w'), indent=1)
# D: no ground at all: three TESS peaks only -> DECam places
DT = T[9] + T[35] + T[62]; xD, cD, fD = oo.fit(xC, DT); pr = oo.predict(xD, cD, [(d[0], d[1]) for d in G]); print('--- D: three TESS peaks only (no ground), chi2 %.2f; my DECam places against it:' % (fD @ fD)); out['D'] = []
for d, l, p in zip(G, GL, pr): dE, dN = oo.off(d[2], d[3], p[0], p[1]); print('   %-22s measured - predicted %+7.2f E %+7.2f N arcsec; 1 sigma %.1f x %.1f PA %.0f' % (l, dE, dN, p[2], p[3], p[4]), flush=True); out['D'].append(dict(image=l, dE=dE, dN=dN, sig=[p[2], p[3]], pa=p[4]))
# E: leave one night out (TESS all in)
night = [int(d[0] - 0.2) for d in G]; out['E'] = []; print('--- E: leave one DECam night out (three TESS peaks kept), predict it')
for n in sorted(set(night)):
    keep = [d for d, k in zip(G, night) if k != n]; lv = [(d, l) for d, k, l in zip(G, night, GL) if k == n]; x, c, f = oo.fit(xC, keep + DT); pr = oo.predict(x, c, [(d[0], d[1]) for d, _ in lv])
    for (d, l), p in zip(lv, pr): dE, dN = oo.off(d[2], d[3], p[0], p[1]); print('   %-22s left out: measured - predicted %+6.2f E %+6.2f N arcsec; 1 sigma %.2f x %.2f PA %.0f; chi2 rest %.1f' % (l, dE, dN, p[2], p[3], p[4], f @ f), flush=True); out['E'].append(dict(image=l, dE=dE, dN=dN, sig=[p[2], p[3]], chi2_rest=float(f @ f)))
# F: places for other dates (DECam hunt, sb_ident)
from astropy.time import Time
dates = ['2018-03-12T03:00', '2019-01-26T08:08', '2019-02-23T05:09', '2019-06-06T23:08', '2019-12-15', '2020-02-15', '2021-02-15', '2022-03-01', '2023-02-20', '2026-12-24']; ob = [oo.earth_site(Time(d).mjd, CTIO) for d in dates]; pr = oo.predict(xC, cC, ob); out['F'] = []
print('--- F: orbit C places (CTIO)')
for d, p in zip(dates, pr): print('   %s RA %.5f Dec %+.5f delta %.2f au; 1 sigma %.1f x %.1f arcsec PA %.0f' % (d, p[0], p[1], p[5], p[2], p[3], p[4])); out['F'].append(dict(date=d, ra=p[0], dec=p[1], delta=p[5], sig=[p[2], p[3]], pa=p[4]))
json.dump(out, open('orb_a19.json', 'w'), indent=1)
