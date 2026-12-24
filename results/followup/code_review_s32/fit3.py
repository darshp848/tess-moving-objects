"""Orbit from the DECam nights alone. 3 nights = 6 numbers (plus the second image of 1 November = 8)."""
import sys, json, numpy as np
from scipy.optimize import least_squares
from orb import *
# mid-exposure MJD (UTC) = MJD-OBS of the reviewer's cutout headers + EXPTIME/2 ; RA, Dec as claimed by the helper
OBS = [(58423.25559116 + 125 / 86400, 74.091773, -3.547201, .12), (58741.3677527 + 106 / 86400, 77.205609, -0.394423, .15), (58765.37389923 + 25 / 86400, 77.029156, -0.696341, .12)]
if len(sys.argv) > 1: OBS = json.load(open(sys.argv[1]))
G = [site_obs(o[0]) for o in OBS]; JD0 = G[0][0]
def unit(ra, de): ra, de = np.radians(ra), np.radians(de); return np.array([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)])
def res(s, full=False):
    O = Orbit(s, JD0, span=(JD0 - 1, G[-1][0] + 1)); out = []
    for (jd, ob), o in zip(G, OBS):
        ra, de, _ = O.radec(jd, ob); out += [(ra - o[1]) * 3600 * np.cos(np.radians(o[2])) / (1 if full else o[3]), (de - o[2]) * 3600 / (1 if full else o[3])]
    return np.array(out)
def start(d):
    """Guess: same barycentric distance d on the first and last night, straight line between."""
    def P(i):
        ob = G[i][1]; n = unit(OBS[i][1], OBS[i][2]); b = ob @ n; rho = -b + np.sqrt(b * b - ob @ ob + d * d); return ob + rho * n
    p0, p1 = P(0), P(-1); return np.r_[p0, (p1 - p0) / (G[-1][0] - G[0][0])]
if __name__ == '__main__':
    sols = []
    for d in (4, 8, 14, 20, 28, 40, 60):
        try: r = least_squares(res, start(d), x_scale=[1, 1, 1, 1e-3, 1e-3, 1e-3], xtol=1e-13, ftol=1e-13, gtol=1e-13, max_nfev=150)
        except Exception as e: print(d, 'failed', e); continue
        el = elements(r.x, JD0); rr = res(r.x, True)
        print('start %3d au: rms %.3f" max %.3f"  a %.3f e %.4f i %.3f node %.3f peri %.2f q %.2f r %.3f' % (d, np.sqrt(np.mean(rr ** 2)), abs(rr).max(), el['a'], el['e'], el['i'], el['node'], el['peri'], el['q'], el['r']), flush=True)
        if abs(rr).max() < 0.3: sols.append((r.x.tolist(), el, r))
    # distinct solutions
    uniq = []
    for s, el, r in sols:
        if not any(abs(el['a'] - e2['a']) < 1e-3 * abs(el['a']) for _, e2, _ in uniq): uniq.append((s, el, r))
    print('distinct exact solutions:', len(uniq))
    out = []
    for s, el, r in uniq:
        J = r.jac; 
        try: C = np.linalg.inv(J.T @ J)
        except Exception: C = None
        out.append(dict(state=s, jd0=JD0, el=el, cov=C.tolist() if C is not None else None)); print(json.dumps(el))
    json.dump(out, open('/home/user/data/fu/review_s32/fit3%s.json' % ('' if len(sys.argv) < 2 else '_' + sys.argv[2]), 'w'))
