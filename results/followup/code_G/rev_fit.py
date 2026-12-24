"""Reviewer: fit p1 and p2 with rev_nb.py, then leave each night out and predict it. Usage: rev_fit.py obs.json out.json [dt_seconds]"""
import sys, json, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import rev_nb as N
obs = json.load(open(sys.argv[1])); dt = float(sys.argv[3]) if len(sys.argv) > 3 else 0.
T0 = 2458668.5
START = {'p1': [10.271091619285773, -24.519744040828197, -21.030991536081125, 0.0032317197036880007, 0.001150372920931278, -0.00012263546847263377],
         'p2': [8.857043936, -22.030513372, -19.094317787, 0.00336503916, 0.00071801693, 0.00023479059]}
out = {}
for o, L in obs.items():
    t = np.array([r[0] for r in L]) + dt / 86400; ra = np.array([r[1] for r in L]); de = np.array([r[2] for r in L]); sg = np.array([r[3] for r in L]); nm = [r[4] for r in L]
    jd, O = N.ctio(t); y0 = np.array(START[o])
    y, cov, chi2 = N.fit(y0, T0, jd, O, ra, de, sg); res = N.resid(y, T0, jd, O, ra, de); el = N.elements(y, T0)
    print(o, 'all positions: chi2 %.2f for %d numbers, rms %.3f arcsec, largest %.3f arcsec' % (chi2, 2 * len(t), np.sqrt((res**2).mean()), np.abs(res).max()))
    print('  elements at JD %.1f TDB:' % T0, ' '.join('%s %.4f' % kv for kv in el.items()))
    for n_, r_ in zip(nm, res): print('   %-24s res E %+.3f N %+.3f' % (n_, *r_))
    # second start: distance and speed scaled, to see that the minimum is the same
    for f in (0.85, 1.15):
        y2, _, c2 = N.fit(y0 * np.r_[f, f, f, 1 / f**.5, 1 / f**.5, 1 / f**.5], T0, jd, O, ra, de, sg); e2 = N.elements(y2, T0)
        print('  start scaled by %.2f: chi2 %.2f a %.3f e %.4f i %.3f' % (f, c2, e2['a'], e2['e'], e2['i']))
    out[o] = dict(state=list(y), cov=cov.tolist(), chi2=chi2, elements=el, res=res.tolist(), loo=[])
    night = np.floor(t + 0.5 - 0.2).astype(int)   # local night at CTIO
    for n in sorted(set(night)):
        k = night != n; yk, ck, c2 = N.fit(y, T0, jd[k], O[k], ra[k], de[k], sg[k]); ek = N.elements(yk, T0)
        m = ~k; r = N.resid(yk, T0, jd[m], O[m], ra[m], de[m])
        # predicted error by finite differences of the predicted place
        J = np.zeros((2 * m.sum(), 6))
        for i in range(6):
            d = np.zeros(6); d[i] = 1e-6 * N.SC[i] * (1 if i < 3 else 1); J[:, i] = ((N.resid(yk - d, T0, jd[m], O[m], ra[m], de[m]) - r) / d[i]).ravel()
        P = J @ ck @ J.T; Pm = P + np.diag(np.repeat(sg[m]**2, 2)); rr = r.ravel(); x2 = float(rr @ np.linalg.solve(Pm, rr))
        w, V = np.linalg.eigh(P[:2, :2]); maj, mnr = np.sqrt(w[1]), np.sqrt(max(w[0], 0)); along = r[0] @ V[:, 1]; across = r[0] @ V[:, 0]
        print('  leave out %s (%s): fit of the rest chi2 %.2f, a %.3f e %.4f; miss E %+.2f N %+.2f = %.2f arcsec; predicted 1 sigma %.2f x %.2f; along %.2f sigma, across %.2f sigma (with %.2f arcsec measuring error); chi2 %.2f for %d numbers'
              % (N.Time(t[m][0], format='mjd').iso[:10], ','.join(x.split()[0][4:] for x in np.array(nm)[m]), c2, ek['a'], ek['e'], r[0, 0], r[0, 1], np.hypot(*r[0]), maj, mnr,
                 along / np.hypot(maj, sg[m][0]), across / np.hypot(mnr, sg[m][0]), sg[m][0], x2, 2 * m.sum()), flush=True)
        out[o]['loo'].append(dict(night=N.Time(t[m][0], format='mjd').iso[:10], miss=r.tolist(), maj=maj, min=mnr, chi2=x2, n=int(2 * m.sum()), a=ek['a'], e=ek['e']))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
