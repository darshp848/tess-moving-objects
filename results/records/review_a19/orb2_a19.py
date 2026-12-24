"""Outside reviewer, A19 step 2b. After extra_named.py found the source on 12 March 2018 and 26 January 2019 at the orbit C place:
G: ground-only fit (my DECam places of 2018 and 2019, no TESS) -> the three TESS peaks. H: all ground + three TESS peaks -> elements.
Start: orbit C. orb2_a19.py x DE440s.bsp"""
import sys, json, numpy as np, runpy
sys.path.insert(0, '/home/user/tess-moving-objects')
import own_orbit as oo
from search import known
oo.EP = 2458530.5; CTIO = (-70.8065, -30.1697, 2207.); ERR = 0.12
C = [r for r in json.load(open('cut.json')) if r.get('status') == 'ok' and 'ra' in r] + [r for r in json.load(open('extra_named.json')) if r.get('status') == 'ok' and r.get('sn', 0) >= 5 and abs(r['dE']) < 1.4 and abs(r['dN']) < 1.4 and r['bad_frac'] == 0]
G = []; GL = []
for r in sorted(C, key=lambda r: r['mjd_mid']):
    jd, g = oo.earth_site(r['mjd_mid'], CTIO); G.append((float(jd), g, r['ra'], r['dec'], ERR)); GL.append(r['image'] + ' ' + r['filt'])
PEAK = {9: (1, 1, 1556.0472456360776, 313.40240602276685, 692.7662344565772, 9.9), 35: (2, 3, 2267.487367711675, 1375.1311274224904, 540.0627968736354, 11.3), 62: (2, 4, 3001.303498796271, 371.18931127574575, 1676.4879094206674, 16.6)}
W = {}; OB = {}; T = []; TL = []
for s, (cam, ccd, tref, x, y, z) in PEAK.items():
    h = known.field(s, cam, ccd); W[s] = known.wcs_of(h); OB[s] = known.tess(s); ra, de = W[s].all_pix2world(x, y, 0); T.append((tref + 2457000, np.asarray(OB[s](tref)).ravel()[:3], float(ra), float(de), 5.0)); TL.append('TESS S%d tref' % s)
O = json.load(open('orb_a19.json'))['C']; xC = np.array(O['state']); out = {}
def at_peak(x, cov, s, n=100):
    cam, ccd, tref, px, py, z = PEAK[s]; o = np.asarray(OB[s](tref)).ravel()[:3]; sk = oo.sky(x, [(tref + 2457000, o)])[0]; a, b = known.sky2pix(W[s], sk[0], sk[1])
    X = np.random.default_rng(1).multivariate_normal(x, cov, n); S = np.array([oo.sky(v, [(tref + 2457000, o)])[0] for v in X]); sx, sy = known.sky2pix(W[s], S[:, 0], S[:, 1])
    print('   S%d peak (%.1f, %.1f) z %.1f | ground-only orbit at tref: (%.1f, %.1f), scatter 1 sigma %.1f x %.1f px | peak - orbit %+.1f, %+.1f px' % (s, px, py, z, a[0], b[0], np.nanstd(sx), np.nanstd(sy), px - a[0], py - b[0]), flush=True); return dict(peak=[px, py], pred=[float(a[0]), float(b[0])], scatter=[float(np.nanstd(sx)), float(np.nanstd(sy))])
xG, cG, fG = oo.fit(xC, G); EG = oo.show('G: ground only, %d DECam places, no TESS' % len(G), xG, cG, fG, G, GL); out['G'] = dict(state=xG.tolist(), cov=cG.tolist(), chi2=float(fG @ fG), elements=EG)
xP, cP, fP = oo.fit(xC + np.r_[0.03, -0.03, 0.03, 1e-5, -1e-5, 1e-5], G); print('  perturbed start: chi2 %.2f, state shift from G %s' % (fP @ fP, np.array2string(xP - xG, precision=3)))
print('--- G at the three TESS peaks (none in the fit):'); out['G_at'] = {s: at_peak(xG, cG, s) for s in PEAK}
json.dump(out, open('orb2_a19.json', 'w'), indent=1)
xH, cH, fH = oo.fit(xG, G + T); EH = oo.show('H: all ground + three TESS peaks', xH, cH, fH, G + T, GL + TL); out['H'] = dict(state=xH.tolist(), cov=cH.tolist(), chi2=float(fH @ fH), elements=EH)
json.dump(out, open('orb2_a19.json', 'w'), indent=1)
