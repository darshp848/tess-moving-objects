"""Compare the MPC astrometry of 2026 XB1 (December 2026, not used in any fit here) with the orbit fitted to TESS and DECam 2015 to 2018."""
import sys, json, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from astropy.time import Time
def obs80(fn):
    out = []
    for l in open(fn):
        if len(l) < 80: continue
        d = l[15:32].split(); t = Time(f'{d[0]}-{d[1]}-{int(float(d[2])):02d}', scale='utc').mjd + float(d[2]) % 1; r = l[32:44].split(); q = l[44:56].split(); sg = -1 if q[0].startswith('-') else 1
        out.append((t, 15 * (float(r[0]) + float(r[1]) / 60 + float(r[2]) / 3600), sg * (abs(float(q[0])) + float(q[1]) / 60 + float(q[2]) / 3600), l[65:70].strip(), l[70], l[77:80]))
    return out
if __name__ == '__main__':
    X = obs80(O.W / 'ext/2026XB1.obs'); F = json.load(open(O.W / 'fits0.json')); t = np.array([x[0] for x in X]); res = {}
    for k in sys.argv[1:] or ('tess2', 'B', 'ground7'):
        s, cov = np.array(F[k]['s']), np.array(F[k]['cov']); P = O.predict(s, cov, t, None, n=3000); print('fit', k); rows = []
        for x, (ra, de, cv, _) in zip(X, P):
            e, n = ((x[1] - ra + 180) % 360 - 180) * np.cos(np.radians(de)) * 3600, (x[2] - de) * 3600; cv2 = cv + np.eye(2) * .5**2; chi = float(np.array([e, n]) @ np.linalg.inv(cv2) @ np.array([e, n])); w = np.sqrt(np.linalg.eigvalsh(cv))
            rows.append(dict(mjd=x[0], site=x[5], mag=x[3], band=x[4], dE=round(float(e), 2), dN=round(float(n), 2), sd_major=round(float(w[1]), 2), sd_minor=round(float(w[0]), 2), chi2=round(chi, 2)))
            print('   MJD %.5f %s %s%s  observed minus predicted E %7.2f N %6.2f arcsec   predicted 1 sigma %.1f x %.1f   chi2 %.2f' % (x[0], x[5], x[3], x[4], e, n, w[1], w[0], chi))
        res[k] = rows
    json.dump(res, open(O.W / 'xb1_resid.json', 'w'), indent=1)
