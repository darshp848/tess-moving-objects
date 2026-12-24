"""Extension: places of the joint TESS orbit (S1 + S29 as one body, 20 arcsec per TESS point) at the DECam exposures that
CADC SSOIS lists along it in 2017 to 2019, seen from Cerro Tololo, with the formal error ellipse of the orbit."""
import sys, os, json, csv, re, numpy as np
from astropy.time import Time
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'; sys.path.insert(0, HERE)
import orbit, tessorbit as T
t, ra, de = T.pts(['S1', 'S29']); O = T.tess_pos(t); J0 = json.load(open(HERE + 'tess_orbits.json'))['S1+S29']; x0 = np.array(J0['state']); t0 = J0['epoch_jd_tdb']
x, chi, J, sc = T.fit(t, ra, de, O, x0, t0); C = np.linalg.inv(J.T @ J) * np.outer(sc, sc)
w, V = np.linalg.eigh(C); S = V * np.sqrt(np.clip(w, 0, None))
def sky(utc_jd):
    a, d, r = orbit.predict(utc_jd, x0=x, t0=t0); c = np.cos(np.radians(d[0])); Jm = np.zeros((2, 6))
    for i in range(6):
        a2, d2, _ = orbit.predict(utc_jd, x0=x + S[:, i], t0=t0); a1, d1, _ = orbit.predict(utc_jd, x0=x - S[:, i], t0=t0); Jm[:, i] = [(a2[0] - a1[0]) * c * 3600 / 2, (d2[0] - d1[0]) * 3600 / 2]
    P = Jm @ Jm.T; ww, VV = np.linalg.eigh(P); a3, d3, _ = orbit.predict(utc_jd + 1 / 24, x0=x, t0=t0)
    return a[0], d[0], r[0], P, float(np.sqrt(ww[1])), float(np.sqrt(ww[0])), float(np.degrees(np.arctan2(VV[0, 1], VV[1, 1])) % 180), [(a3[0] - a[0]) * c * 3600, (d3[0] - d[0]) * 3600]
if __name__ == '__main__':
    rows = list(csv.DictReader(open('/home/user/work-r/bright2/out/ssois.tsv'), delimiter='\t')); seen = set(); out = []
    for r in rows:
        if r['Telescope/Instrument'] != 'CTIO-4m/DECam' or not (57900 < float(r['MJD']) < 59600): continue
        k = re.match(r'(c4d_\d{6}_\d{6})', r['Image']).group(1)
        if k in seen: continue
        seen.add(k); mjd = float(r['MJD']) + float(r['Exptime']) / 2 / 86400; a, d, dist, P, smaj, smin, pa, rate = sky(mjd + 2400000.5)
        out.append(dict(name=k, filter=r['Filter'], exptime=float(r['Exptime']), mjd_mid_ssois=mjd, ra=a, dec=d, dist_au=dist, cov=P.tolist(), sig_major=smaj, sig_minor=smin, pa_major=pa, rate_arcsec_per_hour=rate))
        print('%s %s  %.4f %+.4f  dist %.2f au  1-sigma %.0f x %.0f arcsec at PA %.0f  rate %+.2f %+.2f arcsec/h' % (k, r['Filter'], a, d, dist, smaj, smin, pa, *rate), flush=True)
    json.dump(dict(orbit=dict(state=x.tolist(), epoch_jd_tdb=t0, cov=C.tolist(), chi2=chi), predictions=out), open(HERE + 'ext_predictions.json', 'w'), indent=1)
