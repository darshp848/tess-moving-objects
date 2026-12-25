"""Rule 2 of RULES.md: can a group of nights be moved by 10 arcsec with one orbit still fitting within 3 sigma?
  SPLITS=folder of splits.py SPLITS_CACHE=folder of de440s.bsp python shift10.py CODE_OF_mpc-final FILE.psv RUN_SPLITS_OUTPUT.json OUT.json"""
import sys, json, numpy as np
sys.path.insert(0, sys.argv[1]); import run_splits as R
S = R.S; P = R.read(sys.argv[2]); L = json.load(open(sys.argv[3]))['splits']['groups']; s = R.make(P); p, c0, cov = s.fit(); gr = np.r_[0, np.cumsum(np.diff(s.jd) > 60)]; M0 = s.miss; out = []
w = 1 / s.sg
for j, g in enumerate(L):
    o = gr == j; assert g['group'][:10] == s.utc[o][0][:10]
    # worst direction of the linear estimate, from the same matrix as splits.py
    E = np.zeros((s.n, 2, 2)); E[o, 0, 0] = w[o, 0]; E[o, 1, 1] = w[o, 1]; M = np.c_[(s.jac(p) * w[:, :, None]).reshape(-1, 6), E.reshape(-1, 2)]; sc = 1 / np.sqrt((M * M).sum(0)); V = np.linalg.pinv((M * sc).T @ (M * sc), rcond=1e-14) * np.outer(sc, sc); worst = np.arctan2(*np.linalg.eigh(V[6:, 6:])[1][:, 1][::-1])
    def refit(ang, size=10.):
        d = size * np.array([np.cos(ang), np.sin(ang)]); s.miss = lambda q: M0(q) + d * o[:, None]          # the measured places of the group moved by d
        dp = V[:6, 6:] @ np.linalg.solve(V[6:, 6:], d)
        best = None
        for st in (p, p - dp, p + dp):
            try: q = s.lm(st, np.ones(s.n, bool), it=80)
            except Exception: continue
            if np.isfinite(q[1]) and (best is None or q[1] < best): best = q[1]
        s.miss = M0; return best
    A = np.r_[np.radians(np.arange(0, 360, 15)), worst, worst + np.pi]; C = [refit(a) for a in A]
    ok = all(x is not None for x in C); k = int(np.argmin([x if x is not None else np.inf for x in C]))
    # control: with a shift at the edge of the linear limit chi-square should rise by about 9
    lim = g['could_shift_3sigma']; q = [refit(a, lim) - c0 for a in A[-2:]] if lim else None
    out.append(dict(group=g['group'], nights=g['nights'], linear_largest_shift_3sigma_arcsec=lim, across_arcsec=g['across'], offset_from_the_others_arcsec=g['offset'], offset_chance=g['p'], refits_10_arcsec=len(C), all_refits_ran=ok, least_rise_of_chi2_after_10_arcsec=float(C[k] - c0), at_direction_deg_from_east_to_north=float(np.degrees(A[k]) % 360), rise_at_linear_limit=q, passes=bool(ok and lim is not None and lim <= 10 and C[k] - c0 > 9)))
    print(out[-1])
json.dump(dict(object=P[0]['trkSub'], chi2=c0, groups=out, passes=len(out) > 1 and all(g['passes'] for g in out)), open(sys.argv[4], 'w'), indent=1)
