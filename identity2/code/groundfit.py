"""Orbit from single-night places + the frozen ZTF orbits (used as nine places of 2019 to 2021 with their spread) + the TESS lines through that prior. groundfit.py NAME PRIOR SINGLE.json OUT.json [CCD names to use...]"""
import sys, json, numpy as np, core, ztf
nm, pr, sj, out = sys.argv[1:5]; C = ztf.cloud(nm); f = np.load(ztf.W / f'{nm}_{pr}.npz')['p']; J = [r for r in json.load(open(sj)) if r['ccd'] in sys.argv[5:]]
mu, Q = f.mean(0), np.cov(f.T); L = np.linalg.cholesky(np.linalg.inv(Q)).T                                             # Gaussian prior from ZTF + TESS
t = np.array([r['mid'] for r in J]) + 2400000.5; code = ['V00' if 'prime' in r['ccd'] else '568' if 'cfht' in r['ccd'] else '695' for r in J]; ob = np.array([core.ground(a, c)[0] for a, c in zip(t, code)]); S = core.Set(core.utc2tdb(t), ob, core.unit(np.array([r['peak']['ra'] for r in J]), np.array([r['peak']['dec'] for r in J])), np.array([max(max(.05, 3 * max(r['tie_cubic']['error_arcsec'])) if 'cfht' in r['ccd'] else .1, r['seeing'] / r['peak']['sn'] / 1.5) for r in J]))
fr = type('F', (), {})(); fr.F, fr.o0, fr.t0 = C['F'], C['o0'], float(C['t0'])
def res(p): return np.r_[core.resid(p, fr.F, fr.o0, fr.t0, *S.args()), L @ (p - mu)]
def solve(p):
    lam = 1e-4; r = res(p); s = np.sqrt(np.diag(Q))
    for _ in range(60):
        A = np.stack([(res(p + e * s * .05) - r) / .05 for e in np.eye(6)], 1); H = A.T @ A
        for _ in range(10):
            d = -np.linalg.solve(H + lam * np.diag(np.diag(H)), A.T @ r); q = p + d * s; rq = res(q)
            if rq @ rq <= r @ r: break
            lam *= 6
        else: break
        g = r @ r - rq @ rq; p, r, lam = q, rq, lam / 8
        if g < 1e-7: break
    return p, r, np.linalg.inv(H) * np.outer(s, s)
p, r, cov = solve(f[0]); n = len(J); X = core.tostate(p, fr.F, fr.o0); el = core.elements(X, fr.t0); g = np.random.default_rng(1); smp = g.multivariate_normal(p, (cov + cov.T) / 2, 400, method='eigh'); E = [core.elements(core.tostate(q, fr.F, fr.o0), fr.t0) for q in smp]; o = core.off(p, S, fr)
R = dict(epoch=fr.t0, state=X.tolist(), elements={k: [round(float(v), 5), round(float(np.std([e[k] for e in E])), 5)] for k, v in el.items()}, chi2_places=round(float(r[:2 * n] @ r[:2 * n]), 2), chi2_prior=round(float(r[2 * n:] @ r[2 * n:]), 2), residuals_arcsec={a['ccd']: [round(float(v), 3) for v in b] for a, b in zip(J, o)}); print(json.dumps(R)); json.dump(R, open(out, 'w'), indent=1); np.savez(ztf.W / f"{nm}_{out.split('/')[-1][:-5]}.npz", p=np.r_[p[None], smp], z=np.zeros(401))
