"""p3_all.py list : for the five-night orbit (obs5.json), find every DECam exposure the viewer holds at the predicted place on a set of nights (all nights seen in any viewer
list so far near the track, plus all nights CADC SSOIS lists); write each exposure's predicted place and covariance to pred5.json. No pixels.
p3_all.py test : the rule at each written place: S/N at the place, the highest S/N inside chi2 < 5.99, fitted position and width, and the S/N at that sky place in all other exposures."""
import p3_env, pix, sys, json, os, time, re, numpy as np, p3_multi as M
import p3_nbody_e as nb
from astropy.time import Time
from scipy.optimize import least_squares
W = p3_env.W; A = pix.A
def mjd_of(im, exp=90.): d, s = A.decam_sec(im); return Time('20%s-%s-%s' % (d[:2], d[2:4], d[4:6])).mjd + (s + exp / 2) / 86400
if sys.argv[1] == 'list':
    obs = json.load(open(W + 'obs5.json')); f = nb.nfit('p3', obs); nights = set()
    for L in M.LST.values(): nights |= {A.decam_sec(i)[0] for i in L}
    for fn in ('more_all.json', 'more5.json'):
        if os.path.exists(W + fn): nights |= {A.decam_sec(r['im'])[0] for r in json.load(open(W + fn))['images'] if r['im'].startswith('c4d_')}
    nights = sorted(nights); mid = [Time('20%s-%s-%s' % (d[:2], d[2:4], d[4:6])).mjd + .2 for d in nights]; P, _ = nb.where(f, mid); out = {}; print(len(nights), 'nights', flush=True)
    for d, (ra, de) in zip(nights, P):
        try: L = pix.lst(float(ra[0]), float(de[0]))
        except Exception as e: print(d, 'viewer failed', str(e)[:50]); continue
        time.sleep(.4); E = sorted(i for i in L if A.decam_sec(i)[0] == d)
        if not E: continue
        Q, _ = nb.where(f, [mjd_of(i) for i in E])
        for i, (a, b) in zip(E, Q):
            c = np.cos(np.radians(b[0])); V = np.cov(np.array([(a - a[0]) * c, b - b[0]]) * 3600) + .04 * np.eye(2); ww = np.sqrt(np.linalg.eigvalsh(V)); out[i] = dict(mjd=mjd_of(i), filt=L[i][2], ra=float(a[0]), dec=float(b[0]), cov=V.tolist(), ax=[float(ww[1]), float(ww[0])], layer=L[i][0], ccd=L[i][1]); print(i, L[i][2], 'RA %.5f Dec %.5f 1 sigma %.2f x %.2f arcsec' % (a[0], b[0], ww[1], ww[0]), flush=True)
    json.dump(out, open(W + 'pred5.json', 'w'), indent=0)
else:
    P = json.load(open(W + (sys.argv[2] if len(sys.argv) > 2 else 'pred5.json'))); out = {}
    for t, p in sorted(P.items()):
        try: L = M.lst(round(p['ra'], 4), round(p['dec'], 4))
        except Exception as e: print(t, 'viewer failed'); continue
        me = [(i, v) for i, v in L.items() if M.same(i, t)]
        if not me: print(t[4:], p['filt'], 'not on a chip at the exact place'); out[t] = None; continue
        try: G, B, w, sg, s = M.smap(me[0][1][0], me[0][1][1], True)
        except Exception as e: print(t[4:], 'no image', str(e)[:50]); continue
        x0, y0 = map(float, w.all_world2pix(p['ra'], p['dec'], 0)); xi, yi = int(round(x0)), int(round(y0))
        if not (20 <= xi < G.shape[1] - 20 and 20 <= yi < G.shape[0] - 20) or B[yi - 6:yi + 7, xi - 6:xi + 7].any(): print(t[4:], p['filt'], 'place off the chip or masked (x %.0f y %.0f)' % (x0, y0)); out[t] = None; continue
        iv = np.linalg.inv(np.array(p['cov'])); yy, xx = np.mgrid[yi - 16:yi + 17, xi - 16:xi + 17]; R, D = w.all_pix2world(xx, yy, 0); cd = np.cos(np.radians(p['dec'])); E = (R - p['ra']) * cd * 3600; N = (D - p['dec']) * 3600; chi = iv[0, 0] * E * E + 2 * iv[0, 1] * E * N + iv[1, 1] * N * N; g = np.where(chi < 5.99, G[yi - 16:yi + 17, xi - 16:xi + 17], -99); j = np.unravel_index(g.argmax(), g.shape); px, py = int(xx[j]), int(yy[j])
        n = 6; b = s[py - n:py + n + 1, px - n:px + n + 1]; q2, p2 = np.indices(b.shape) - n; no = 1.48 * np.median(abs(b - np.median(b))) + 1e-9; r = least_squares(lambda u: ((u[0] * np.exp(-((p2 - u[1])**2 + (q2 - u[2])**2) / 2 / sg**2) + u[3] - b) / no).ravel(), [b[n, n], 0, 0, 0], bounds=([-np.inf, -2.5, -2.5, -np.inf], [np.inf, 2.5, 2.5, np.inf])); C = np.linalg.inv(r.jac.T @ r.jac); fr, fd = map(float, w.all_pix2world(px + r.x[1], py + r.x[2], 0)); wd = M.width(s, px, py, sg)
        flux = 2 * np.pi * r.x[0] * sg**2; fe = 2 * np.pi * np.sqrt(C[0, 0]) * sg**2; oth = []
        for i, v in L.items():
            if A.decam_sec(i)[0] == A.decam_sec(t)[0]: continue
            try: G2, B2, w2, sg2, _ = M.smap(v[0], v[1])
            except Exception: continue
            x2, y2 = map(float, w2.all_world2pix(fr, fd, 0)); a_, b_ = int(round(x2)), int(round(y2))
            if 3 <= a_ < G2.shape[1] - 3 and 3 <= b_ < G2.shape[0] - 3 and not B2[b_, a_]: oth.append((i[4:17], v[2], round(float(G2[b_ - 2:b_ + 3, a_ - 2:a_ + 3].max()), 1)))
        mo = max([o[2] for o in oth], default=np.nan); ok = g[j] >= 5 and len(oth) >= 2 and mo < 3.5 and .7 < wd < 1.3
        print(t[4:], p['filt'], 'fwhm %.2f" S/N exact %.1f, best in ellipse %.1f at E %.2f N %.2f chi2 %.1f, fit %.6f %.6f +- %.2f, amp S/N %.1f, width %.2f, other nights max %.1f of %d' % (sg * .617, G[yi, xi], g[j], E[j], N[j], chi[j], fr, fd, np.hypot(*np.sqrt(np.diag(C))[1:3]) * .262 / 1.414, r.x[0] / np.sqrt(C[0, 0]), wd, mo, len(oth)), 'PASS' if ok else '', flush=True)
        out[t] = dict(filt=p['filt'], mjd=p['mjd'], exact=float(G[yi, xi]), best=float(g[j]), E=float(E[j]), N=float(N[j]), chi=float(chi[j]), ra=fr, dec=fd, err=float(np.hypot(*np.sqrt(np.diag(C))[1:3]) * .262 / 1.414), amp_sn=float(r.x[0] / np.sqrt(C[0, 0])), flux=float(flux), flux_err=float(fe), width=wd, other=oth, ok=bool(ok), layer=me[0][1][0], ccd=me[0][1][1], fwhm=float(sg * .617))
    json.dump(out, open(W + 'test5.json', 'w'), indent=0)
