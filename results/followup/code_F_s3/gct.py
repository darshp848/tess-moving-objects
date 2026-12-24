"""G. Cerati's DECam astrometry of 2026 XB1 = GCT0204 (SkyDex repository, ADES file sent to the MPC on 2026-12-10) against Fit B,
then the final orbit from everything. These positions were not used in Fit B."""
import sys, json, glob, numpy as np
sys.path.insert(0, '/home/user/wt-s3/results/followup/code_F_s3'); import orbF as O
from astropy.time import Time
from fit0 import L, show
from xb1 import obs80
rows = []
for f in glob.glob(str(O.W / 'ext/skydex/findings/code/gct-archive-407-tnos/*.psv')):
    for l in open(f, errors='replace'):
        if l.startswith('2026 XB1|'): v = l.strip().split('|'); rows.append((Time(v[4].rstrip('Z'), scale='utc').mjd, float(v[5]), float(v[6]), max(float(v[7]), .05), 'decam'))
rows.sort(); F = json.load(open(O.W / 'fits0.json')); s, cov = np.array(F['B']['s']), np.array(F['B']['cov']); P = O.predict(s, cov, np.array([r[0] for r in rows]), 'decam', n=3000); out = []
print('Cerati DECam positions of 2026 XB1 against Fit B (TESS + DECam 2015 to 2018):')
for r, (ra, de, cv, _) in zip(rows, P):
    e, n = (r[1] - ra) * np.cos(np.radians(de)) * 3600, (r[2] - de) * 3600; w = np.sqrt(np.linalg.eigvalsh(cv)); c2 = float(np.array([e, n]) @ np.linalg.inv(cv + np.eye(2) * r[3]**2) @ np.array([e, n]))
    print('   %s  observed minus predicted E %6.2f N %6.2f arcsec, predicted 1 sigma %.1f x %.1f, chi2 %.2f' % (Time(r[0], format='mjd').iso[:16], e, n, w[1], w[0], c2)); out.append(dict(mjd=r[0], dE=round(float(e), 2), dN=round(float(n), 2), sd_major=round(float(w[1]), 2), sd_minor=round(float(w[0]), 2), chi2=round(c2, 2)))
json.dump(out, open(O.W / 'gct_resid.json', 'w'), indent=1)
PTS = json.load(open(O.W / 'points.json')); mine = [tuple(PTS[k]) for k in ('dec15', 'sep17', 'oct17i', 'oct17z', 'oct18', 'nov18r', 'nov18g')]
X = obs80(O.W / 'ext/2026XB1.obs'); mpc = [(x[0], x[1], x[2], .5, None) for x in X]        # geocentre used for sites 587 and Z10: up to 0.3 arcsec of parallax, error 0.5 arcsec
for name, lines, pts in (('final', L, mine + rows + mpc), ('final_no_tess', [], mine + rows + mpc), ('decam_all', [], mine + rows)):
    Fi = O.Fit(lines, pts)
    if not lines: Fi.guess = O.Fit(L[:1]).guess
    s2, c2 = show(name, Fi); F[name] = dict(s=s2.tolist(), cov=c2.tolist(), chi2=Fi.chi2, nres=Fi.nres)
    if name == 'final_no_tess': print('   TESS tracks against it, in sigma:', O.Fit(L, []).resid(s2[None])[0].round(2))
    if name == 'final':
        r = Fi.resid(s2[None])[0][8:].reshape(-1, 2) * np.array([p[3] for p in pts])[:, None]; print('   residuals arcsec (E, N): mine+C', r[:7].round(2).tolist(), 'rms Cerati %.2f' % np.sqrt((r[7:7 + len(rows)]**2).mean()), 'rms MPC Dec 2026 %.2f' % np.sqrt((r[7 + len(rows):]**2).mean()))
json.dump(F, open(O.W / 'fits0.json', 'w'))
