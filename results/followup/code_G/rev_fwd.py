"""Reviewer: forward test for p1 with my own orbit (fit to the six listed positions): find every DECam exposure in the Legacy Surveys viewer
that holds the orbit's place on nights not used in the fit, write place and error (step 'predict'), and only then read pixels (step 'measure').
Usage: rev_fwd.py predict fit.json out.json [p2] | rev_fwd.py measure out.json stampdir [p2]"""
import sys, json, os, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0])
T0 = 2458668.5
NIGHTS = ['140512', '170808', '190517', '190603', '190607', '190609', '190623', '190731', '190809', '190820', '190822', '191022', '191116', '201010', '210426', '210921', '210922', '220919', '220903', '220910', '230617', '230623', '230715', '230813', '230901', '240627']
NIGHTS2 = ['140512', '140627', '150901', '170808', '180713', '180722', '180723', '190603', '190607', '190609', '190731', '190808', '190809', '190822', '191022', '191116', '201010', '210426', '210922', '220903', '220910', '220919', '230617', '230623', '230715', '230813', '230901']
OBJ = 'p2' if sys.argv[-1] == 'p2' else 'p1'
if OBJ == 'p2': NIGHTS = NIGHTS2
def mjd_of(name, exptime):
    from astropy.time import Time
    d, h = name[4:10], name[11:17]; return Time('20%s-%s-%sT%s:%s:%s' % (d[:2], d[2:4], d[4:], h[:2], h[2:4], h[4:]), scale='utc').mjd + exptime / 2 / 86400
if sys.argv[1] == 'predict':
    import rev_nb as N; from rev_list import lst
    F = json.load(open(sys.argv[2]))[OBJ]; y = np.array(F['state']); cov = np.array(F['cov']); out = {}
    def place(t):
        jd, O = N.ctio([t]); c = N.radec(y, T0, jd, O)[0]; J = np.zeros((2, 6))
        for i in range(6):
            d = np.zeros(6); d[i] = 1e-6 * N.SC[i]; c2 = N.radec(y + d, T0, jd, O)[0]; J[:, i] = [(c2[0] - c[0]) * np.cos(np.radians(c[1])) * 3600 / d[i], (c2[1] - c[1]) * 3600 / d[i]]
        return c, J @ cov @ J.T
    for n in NIGHTS:
        t = mjd_of('c4d_%s_050000' % n, 0); c, P = place(t); E = lst(c[0], c[1]); hit = {e: v for e, v in E.items() if e[4:10] == n}
        # an exposure after 0 h UT of the next calendar day carries the same date in its name; exposures before 0 h UT carry the day before
        print(n, 'place %.4f %.4f' % tuple(c), 'exposures of that night at the place:', sorted(hit), flush=True)
        for e, v in hit.items():
            te = mjd_of(e, v['exptime']); c, P = place(te); w, V = np.linalg.eigh(P)
            out[e] = dict(v, mjd=te, ra=float(c[0]), dec=float(c[1]), P=P.tolist(), maj=float(np.sqrt(w[1])), min=float(np.sqrt(w[0])), pa=float(np.degrees(np.arctan2(V[0, 1], V[1, 1])) % 180))
            print('   %s %s %3.0f s mid MJD %.5f  RA %.6f Dec %.6f  1 sigma %.2f x %.2f arcsec PA %.0f' % (e, v['band'], v['exptime'], te, c[0], c[1], out[e]['maj'], out[e]['min'], out[e]['pa']), flush=True)
        json.dump(out, open(sys.argv[3], 'w'), indent=1)
else:
    import rev_pix as X; from rev_list import lst
    D = json.load(open(sys.argv[2])); out = sys.argv[3]; R = {}
    for e, v in sorted(D.items()):
        ra, de = v['ra'], v['dec']; d = X.stamp(v['layer'], v['ccd'], ra, de, 'fwd_' + OBJ + '_' + e, out)
        if d is None: print(e, 'no stamp (place off the chip or no image)'); continue
        sig = float(d['sig']); M = d['M']; Mi = np.linalg.inv(M); sc = abs(np.linalg.det(M))**.5; S, q, bad = X.snmap(d['s'], sig); iy, ix = np.indices(S.shape)
        EN = np.einsum('ij,jkl->ikl', M, np.array([ix - float(d['x']), iy - float(d['y'])])); P = np.array(v['P']) + np.eye(2) * 0.3**2; Pi = np.linalg.inv(P); chi = np.einsum('ikl,ij,jkl->kl', EN, Pi, EN)
        m = chi < 11.83   # 3 sigma region for two numbers, 0.3 arcsec added per axis
        j = np.argmax(np.where(m, S, -9)); py, px = np.unravel_index(j, S.shape); p = X.gfit(q, px, py, sig=sig)
        if p is None: print(e, 'peak at the stamp edge'); continue
        off = M @ np.array([p[1] - float(d['x']), p[2] - float(d['y'])]); wd = (abs(p[3]) * abs(p[4]))**.5; c2 = float(off @ Pi @ off)
        r_ = np.hypot(ix - float(d['x']), iy - float(d['y'])) * sc; ctrl = S[(r_ > 8) & (S == X.maximum_filter(S, 7))]; nctrl = int((ctrl >= max(S[py, px], 5)).sum()); area = (S.size * sc**2)
        res = dict(v, sn=float(S[py, px]), off_E=float(off[0]), off_N=float(off[1]), chi2=c2, width_ratio=float(wd / sig), star_fwhm=2.355 * sig * sc, masked=float(bad[m].mean()), n_px_region=int(m.sum()), others=[])
        print('%s %s %3.0f s seeing %.2f arcsec: highest S/N in the 3 sigma region %.1f at E %+.2f N %+.2f arcsec from the place (chi2 %.2f), width %.2f of the stars; masked %.2f; peaks this high elsewhere in the stamp: %d in %.0f sq arcsec'
              % (e, v['band'], v['exptime'], 2.355 * sig * sc, S[py, px], off[0], off[1], c2, wd / sig, bad[m].mean(), nctrl, area), flush=True)
        if S[py, px] >= 4.5:
            # the found place on other nights
            ra2 = ra + off[0] / 3600 / np.cos(np.radians(de)); de2 = de + off[1] / 3600; E = lst(ra2, de2); n = 0
            for e2, v2 in sorted(E.items(), key=lambda z: (z[1]['band'] != v['band'], z[0])):
                if e2[4:10] == e[4:10] or n >= 5: continue
                d2 = X.stamp(v2['layer'], v2['ccd'], ra2, de2, 'fwd_' + OBJ + '_' + e + '_oth_' + e2, out)
                if d2 is None: continue
                s2 = float(d2['sig']) if np.isfinite(d2['sig']) else sig; S2, q2, b2 = X.snmap(d2['s'], s2); sc2 = abs(np.linalg.det(d2['M']))**.5; jy, jx = np.indices(S2.shape); m2 = np.hypot(jx - float(d2['x']), jy - float(d2['y'])) * sc2 < 0.6
                if m2.any(): res['others'].append((e2, v2['band'], float(S2[m2].max()))); n += 1
            print('      found place on other nights:', ' '.join('%s %s %.1f' % (a[4:10], b, c) for a, b, c in res['others']), flush=True)
        R[e] = res; json.dump(R, open(out + ('/fwd.json' if OBJ == 'p1' else '/fwd_p2.json'), 'w'), indent=1)
