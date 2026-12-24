"""Exposures of pair A with open pixels: predicted place, covariance, expected brightness. Writes targets.json. args: cloud file, output"""
import re, ast, json, sys, numpy as np, orb
D = '/home/user/pairA_data/'; Z = np.load(sys.argv[1] if len(sys.argv) > 1 else D + 'cloud.npz'); X, V = Z['X'], Z['V']; T = {}
for l in open(D + 'lists/keyexp.log'):
    m = re.match(r'(\S+) ([\d.]+) (\S+) (ls-dr1\d) listed there \d+ latest [\d.]+ (\[.*\])$', l.strip())
    if not m: continue
    for f, exn, ccd, x, y, nm in ast.literal_eval(m[5]):
        k = nm[:17]
        if k == m[1]: T.setdefault((k, ccd), dict(key=k, mjd0=float(m[2]), filt=f, lay=m[4], id=f'decam-{exn}-{ccd}', ccd=ccd, x=int(x), y=int(y), name=nm))
S = {r['image'][:17]: r for r in json.load(open(D + 'lists/ssois.json')) if r['archive'] == 'decam'}
L = sorted(T.values(), key=lambda t: t['mjd0']); jd = np.array([S[t['key']]['mjd'] + S[t['key']]['exptime'] / 2 / 86400 for t in L]) + 2400000.5
tt, O = orb.ctio(jd); r, d, dist = orb.seen(X, V, tt, O); P, _ = orb.states(X[:1], V[:1], tt); r2, d2, _ = orb.seen(X, V, *orb.ctio(jd + 1 / 24))
for j, t in enumerate(L):
    a, b, e, c = orb.ell(r[:, j], d[:, j]); c = c + np.eye(2) * .09; w, U = np.linalg.eigh(c); sun = np.linalg.norm(P[0, j] - orb.bodies(tt[j])[0]); dm = 5 * np.log10(sun * np.median(dist[:, j]) / (18.43 * 17.53))
    t.update(jd=float(jd[j]), exptime=S[t['key']]['exptime'], ra=float(a), dec=float(b), cov=c.tolist(), sig=np.sqrt(w).round(2).tolist(), pa=float(np.degrees(np.arctan2(U[0, 1], U[1, 1])) % 180), dm=float(dm), dist=float(np.median(dist[:, j])), mot=[float(np.median(r2[:, j] - r[:, j]) * np.cos(np.radians(b)) * 3600), float(np.median(d2[:, j] - d[:, j]) * 3600)])
    q = np.einsum('ni,ij,nj->n', e - e.mean(0), np.linalg.inv(c), e - e.mean(0)); t['in95'] = float((q < 5.99).mean())
json.dump(L, open(sys.argv[2] if len(sys.argv) > 2 else D + 'targets.json', 'w'), indent=1)
if __name__ == '__main__':
    for t in L: print(f"{t['key']} {t['filt']} {t['exptime']:.0f}s {t['ccd']} JD {t['jd']:.5f} RA {t['ra']:.5f} Dec {t['dec']:.5f} 95% semi-axes {2.447*t['sig'][0]:.1f} x {2.447*t['sig'][1]:.1f}\" PA {t['pa']:.0f} motion {t['mot'][0]:+.2f} {t['mot'][1]:+.2f} \"/h dm {t['dm']:+.2f}")
