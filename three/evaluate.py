"""Found share against V for the present rules and for three sectors together. python -m three.evaluate LINE"""
import sys, json, numpy as np
from scipy.optimize import minimize
from three.rules import passes
R = 'results/three/'; J = lambda f: json.load(open(R + f))
Tr = [J(f'truth_s{s:04d}.json') for s in (19, 59, 73)]; V = np.array([t['V'] for t in Tr[0]]); n = len(V)


def best(H, T):
    P = np.array([[h['x'], h['y'], h['vx'], h['vy'], h['z']] for h in H if h['good']]); o = np.zeros(n)
    for i, t in enumerate(T):
        g = (np.hypot(P[:, 0] - t['x'], P[:, 1] - t['y']) < 3) & (np.hypot(P[:, 2] - t['vx'], P[:, 3] - t['vy']) < .35); o[i] = P[g, 4].max() if g.any() else 0
    return o


def triple(D, ok):
    """For each planted object: is there a passing orbit within 3 px and 0.35 px/day of it in all three sectors? Also the passing ones that fit no object."""
    f = np.zeros(n, bool); wrong = []
    xy = [np.array([[t['x'], t['y'], t['vx'], t['vy']] for t in T]) for T in Tr]
    for d in D:
        if not (np.hypot(*(xy[0][:, :2] - [d['x'], d['y']]).T) < 3).any(): continue        # a real peak in the planted images: not looked at here
        A = [v for v in d['res'] if ok(v)]
        for v in A[:]:
            g = np.ones(n, bool)
            for k in range(3): p = np.r_[v['places'][k]['xy'], v['places'][k]['v']]; g &= (np.hypot(*(xy[k][:, :2] - p[:2]).T) < 3) & (np.hypot(*(xy[k][:, 2:] - p[2:]).T) < .35)
            v['hit'] = bool(g.any()); f |= g
        A.sort(key=lambda v: -v['zj'])
        if A and not A[0]['hit']: wrong.append((round(d['x'], 1), round(d['y'], 1), round(d['z'], 2), round(A[0]['zj'], 2)))
    return f, wrong


def v50(f, V):
    def nll(p): c = 1 / (1 + np.exp(-p[0])); q = np.clip(c / (1 + np.exp(np.clip((V - p[1]) / np.exp(p[2]), -30, 30))), 1e-6, 1 - 1e-6); return -np.where(f, np.log(q), np.log(1 - q)).sum()
    r = min((minimize(nll, [2.5, m, -1.5], method='Nelder-Mead', options=dict(maxiter=600, xatol=1e-3, fatol=1e-3)) for m in (21.0, 21.6)), key=lambda r: r.fun); c = 1 / (1 + np.exp(-r.x[0])); return (r.x[1] + np.exp(r.x[2]) * np.log(max(c / .5 - 1, 1e-9))) if c > .5 else np.nan, c


if __name__ == '__main__':
    L = float(sys.argv[1]); a = best(J('../../data/s0019_1_4/summary_inj.json')['fwd'], Tr[0]); b, c = [best(J(f'blind_s{s:04d}.json'), t) for s, t in ((59, Tr[1]), (73, Tr[2]))]; D = J('plant.json'); f, wrong = triple(D, lambda v: passes(v, L)); f10, _ = triple(D, lambda v: passes(v, 10., cap=False))
    lat = np.maximum(b, c); rules = {'first 6.0 (needed by the joint search)': a >= 6, 'PRESENT 6.5 + 6.5': (a >= 6.5) & (lat >= 6.5), 'follow-up 7.5 + 6.5': (a >= 7.5) & (lat >= 6.5), 'any two of three 6.5': (a >= 6.5).astype(int) + (b >= 6.5) + (c >= 6.5) >= 2, f'THREE TOGETHER {L}': f, 'three together, plain joint 10': f10, 'present or three together': f | ((a >= 6.5) & (lat >= 6.5))}
    e = np.arange(20.25, 23.01, .25); out = dict(line=L, bins=e.tolist(), n=[int(((V >= x) & (V < x + .25)).sum()) for x in e[:-1]], rules={}, wrong=wrong); rng = np.random.default_rng(5); K = [rng.integers(n, size=n) for _ in range(1000)]; ref = None; boot = {}
    print('V from', e[:-1]); 
    for k, g in rules.items():
        s = [round(float(g[(V >= x) & (V < x + .25)].mean()), 2) for x in e[:-1]]; v, c_ = v50(g, V); boot[k] = np.array([v50(g[q], V[q])[0] for q in (K if k.split()[0] in ('PRESENT', 'THREE', 'follow-up', 'any') else K[:50])]); out['rules'][k] = dict(share=s, v50=v, err=float(np.nanstd(boot[k])), top=c_, found=int(g.sum())); print(f'{k:42} {int(g.sum()):4} found  V50 {v:.3f} +- {np.nanstd(boot[k]):.3f}  top {c_:.2f} ', s, flush=True)
    m = [k for k in rules if k.startswith('THREE')][0]; out['gain'] = {}
    for k in ('PRESENT 6.5 + 6.5', 'follow-up 7.5 + 6.5', 'any two of three 6.5'): d = boot[m] - boot[k]; out['gain'][k] = dict(gain=out['rules'][m]['v50'] - out['rules'][k]['v50'], err=float(np.nanstd(d)), p95=[float(x) for x in np.nanpercentile(d, [2.5, 97.5])]); print('gain over', k, {a: np.round(b, 3) for a, b in out['gain'][k].items()})
    print('planted first-sector peaks whose best orbit is a wrong one:', len(wrong), wrong[:12]); json.dump(out, open(R + 'gain.json', 'w'), indent=0)
