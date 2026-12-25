"""Reviewer: pass rules on subsets. Group rule by the linear form: chi-square rise when one group of nights (gap over 60 d) is moved, orbit refitted.
Usage: python rgroup.py DE440S.bsp OBS.json RORB.json OUT.json"""
import sys, json, numpy as np
from scipy.stats import chi2 as CH
import rorb
O = json.load(open(sys.argv[2])); p0 = np.array(json.load(open(sys.argv[3]))['all']['state']); out = {}
def run(name, drop):
    o = [x for x in O if not any(d in x['image'] for d in drop)]; s = rorb.Obs(o); p, c, cov = s.fit(p0); r = s.res(p) / s.sg; n = s.n
    J = (-s.jac_all(p) / s.sg[:, :, None]).reshape(-1, 6); sc = np.sqrt((J * J).sum(0)); U = np.linalg.svd(J / sc, full_matrices=False)[0]; P = np.eye(2 * n) - U @ U.T
    gr = np.r_[0, np.cumsum(np.diff(s.jd) > 60)]; G = []
    for g in range(gr.max() + 1):
        Sw = np.zeros((2 * n, 2)); 
        for i in np.where(gr == g)[0]: Sw[2 * i, 0] = 1 / s.sg[i, 0]; Sw[2 * i + 1, 1] = 1 / s.sg[i, 1]
        Q = Sw.T @ P @ Sw; b = 2 * Sw.T @ P @ r.ravel(); A = np.radians(np.arange(0, 360, 1)); D = np.c_[np.cos(A), np.sin(A)]
        rise10 = [float(100 * d @ Q @ d + 10 * b @ d) for d in D]; mx = max((-(b @ d) + np.sqrt((b @ d) ** 2 + 36 * (d @ Q @ d))) / (2 * d @ Q @ d) for d in D)
        G.append(dict(group=o[np.where(gr == g)[0][0]]['utc'][:10], positions=int((gr == g).sum()), largest_shift_3sigma_arcsec=round(float(mx), 2), least_rise_after_10_arcsec=round(min(rise10), 1), passes=bool(mx <= 10 and min(rise10) > 9)))
    nights = sorted(set(x['utc'][:10] for x in o))
    out[name] = dict(positions=n, nights=len(nights), years=sorted(set(x[:4] for x in nights)), chi2=round(c, 2), dof=2 * n - 6, chance=float(CH.sf(c, 2 * n - 6)), largest_sigma_one_axis=round(float(np.abs(r).max()), 2), a_e_i=rorb.elements(p, s.t0), groups=G, group_rule=all(g['passes'] for g in G), mpc_final=bool(n >= 5 and len(nights) >= 4 and CH.sf(c, 2 * n - 6) >= 0.001 and np.abs(r).max() <= 3.5))
    print(name, json.dumps(out[name])); sys.stdout.flush(); json.dump(out, open(sys.argv[4], 'w'), indent=1)
run('all 11', [])
run('without 2015-10-29', ['488158'])
run('without 2015-10-29 and SDSS', ['488158', 'sdss'])
run('first program as run (no 488158, no 661964), no SDSS, no CFHT', ['488158', '661964', 'sdss', 'cfht'])
