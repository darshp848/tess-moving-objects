"""p3_fit.py obs.json MJD... : orbit from TESS + ground positions (E's two-body fit), predicted place and 95% ellipse at each MJD (CTIO)."""
import p3_env, sys, json, numpy as np, follow_pair as F
from known_place import get
def run(obs, mjds, k='p3', extra=.2):
    p0, ch, el, g, C, r = get(k, obs); P, S = F.places(k, g, p0, C, mjds); out = []
    for m, (ra, de) in zip(mjds, P):
        c = np.cos(np.radians(de[0])); V = np.cov(np.array([(ra - ra[0]) * c, de - de[0]]) * 3600) + extra**2 * np.eye(2); w, v = np.linalg.eigh(V)
        out.append(dict(mjd=m, ra=float(ra[0]), dec=float(de[0]), cov=V.tolist(), ax=[float(np.sqrt(w[1])), float(np.sqrt(w[0]))], pa=float(np.degrees(np.arctan2(v[0, 1], v[1, 1])) % 180)))
    return dict(chi2=ch, el=el, resid=np.asarray(r).round(3).tolist(), pred=out), (p0, C, g)
if __name__ == '__main__':
    obs = json.load(open(sys.argv[1])); R, _ = run(obs, [float(x) for x in sys.argv[2:]])
    print('chi2 %.2f' % R['chi2'], {a: round(v, 3) for a, v in R['el'].items()}, 'resid', R['resid'])
    for p in R['pred']: print('MJD %.5f RA %.5f Dec %.5f 1-sigma axes %.1f x %.1f arcsec, long axis PA %.0f' % (p['mjd'], p['ra'], p['dec'], *p['ax'], p['pa']))
