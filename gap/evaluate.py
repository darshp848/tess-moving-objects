"""Injection recovery (joined search against the survey's one-chip rule) and expected false alarms.  python -m gap.evaluate LINE field [field...]"""
import json, sys, numpy as np
from scipy.optimize import minimize
from .run import OUT


def v50(V, ok):
    def q(p, v): return p[2] / (1 + np.exp(np.clip((v - p[0]) / abs(p[1]), -50, 50)))
    def nll(p): return 1e9 if not 0 < p[2] <= 1 or abs(p[1]) < .02 else -np.log(np.where(ok, np.clip(q(p, V), 1e-6, 1), np.clip(1 - q(p, V), 1e-6, 1))).sum()
    b = min((minimize(nll, [v, .15, c], method='Nelder-Mead') for v in (20.5, 21, 21.5) for c in (.5, .8, .95)), key=lambda r: r.fun).x; g = np.linspace(18.5, 23.5, 5001); return float(g[np.argmin(abs(q(b, g) - .5))]) if b[2] > .5 else np.nan, float(b[2])


def boot(V, ok, n=200):
    r = np.random.default_rng(1); q = [v50(V[i], ok[i])[0] for i in (r.integers(0, len(V), len(V)) for _ in range(n))]; return float(np.nanstd(q))


def main(line, fields):
    I, z, s1 = [], [], []; per = {}
    for f in fields:
        for p in sorted(OUT.glob(f'{f}_inj*.json')):
            R = json.load(open(p)); I += R['inj']; z += R['z']; s1 += np.maximum(R['onlyA'], R['onlyB']).tolist(); per[p.stem] = [int((np.array(R['z']) >= line).sum()), int((np.maximum(R['onlyA'], R['onlyB']) >= 7.5).sum()), len(R['inj'])]
    V, sp, fr, mn = [np.array(q) for q in zip(*[(o['V'], o['rate'], o['frac'], min(o['fA'], o['fB'])) for o in I])]; j, c = np.array(z) >= line, np.array(s1) >= 7.5; out = dict(line=line, n=len(V), per_set=per)
    print(f'{len(V)} crossing tracks. joined z >= {line}; one chip z >= 7.5 with the survey rule'); print('V from to     n  joined  one-chip  joined only  one-chip only')
    out['by_V'] = []
    for a in np.arange(19.5, 22.5, .25):
        k = (V >= a) & (V < a + .25); r = [round(float(a), 2), int(k.sum()), *[round(float(q[k].mean()), 3) for q in (j, c, j & ~c, c & ~j)]]; out['by_V'].append(r); print(f'{a:.2f} {a+.25:.2f}', *r[1:])
    def row(k): return dict(n=int(k.sum()), joined=round(float(j[k].mean()), 3), one=round(float(c[k].mean()), 3), either=round(float((j | c)[k].mean()), 3), gain=round(float((j[k].astype(int) - c[k]).mean()), 3), gain_err=round(float((j[k].astype(int) - c[k]).std() / np.sqrt(max(k.sum(), 1))), 3))
    b = (V >= 20) & (V < 21.5); out['V20_21.5'] = row(b); print('V 20 to 21.5:', out['V20_21.5'])
    for nm, q, E in (('rate', sp, (6, 10, 14, 18)), ('min share', mn, (.1, .2, .3, .5))):
        for a, e in zip(E, E[1:]): k = b & (q >= a) & (q < e); out[f'{nm} {a}-{e}'] = row(k); print(f'  {nm} {a} to {e}:', out[f'{nm} {a}-{e}'])
    for nm, q in (('joined', j), ('one_chip', c), ('either', j | c)): out['V50_' + nm] = [round(v, 2) for v in (*v50(V, q), boot(V, q))]; print('V50, ceiling, error', nm, out['V50_' + nm])
    json.dump(out, open(OUT / 'completeness.json', 'w'), indent=1); return out


def false(fields):
    """Expected number of false crossing tracks per copy, summed over the fields, against the line."""
    tot = {}; fit = {}; E = np.arange(6.5, 9.51, .25); S = np.zeros(len(E)); X = np.zeros(len(E)); U = np.zeros(len(E)); res = {}
    for f in fields:
        P = [json.load(open(p)) for p in sorted(OUT.glob(f'{f}_sh*.json'))]; z = np.array([h['z'] for q in P for h in q['peaks']]); n = len(P); lam = 1 / (z - 6.5).mean(); m = np.array([(z >= e).sum() / n for e in E]); x = len(z) / n * np.exp(-lam * (E - 6.5)); S += m; X += x
        rv = [h['z'] for h in json.load(open(OUT / f'{f}_rev.json'))['peaks'] if h['cross']]; res[f] = dict(copies=n, total=len(z), top=np.sort(z)[::-1][:6].round(2).tolist(), slope=round(float(lam), 2), reversed=np.sort(rv)[::-1][:6]); print(f, res[f])
    print('line, mean per copy (both fields), exponential fit')
    for e, a, b in zip(E, S, X): print(f'{e:.2f} {a:.3f} {b:.4f}')
    res['table'] = np.c_[E, S, X].round(4).tolist(); ok = [e for e, a, b in zip(E, S, X) if e >= 8 and max(a, b) < .1]; res['line'] = float(ok[0]) if ok else None; print('LINE', res['line']); json.dump(res, open(OUT / 'false_pilot.json', 'w'), indent=1, default=list); return res


def false_added(secs, name='false_added'):
    """Added boundaries: pooled exponential fit, expected number summed over all of them (5 copies each)."""
    E = np.arange(6.5, 10.01, .25); Z = []; res = {}
    for s in secs:
        P = [json.load(open(p)) for p in sorted(OUT.glob(f's{s:04}_1_34_sh*.json'))]; z = np.array([h['z'] for q in P for h in q['peaks']]); rv = sorted([h['z'] for h in json.load(open(OUT / f's{s:04}_1_34_rev.json'))['peaks'] if h['cross']])[::-1]
        assert len(P) == 5; Z.append(z); res[s] = dict(copies=5, n=len(z), top=np.sort(z)[::-1][:4].round(2).tolist(), reversed_n=len(rv), reversed_top=np.round(rv[:3], 2).tolist()); print(s, res[s])
    z = np.concatenate(Z); lam = 1 / (z - 6.5).mean(); T = [[float(e), round((z >= e).sum() / 5, 3), round(len(z) / 5 * float(np.exp(-lam * (e - 6.5))), 4)] for e in E]; print('slope', round(lam, 2), '| line, sum by count, sum by fit')
    for t in T: print(*t)
    res['slope'] = float(lam); res['table'] = T; res['line'] = next((t[0] for t in T if t[0] >= 8 and max(t[1:]) < .1), None); print('LINE', res['line']); json.dump(res, open(OUT / f'{name}.json', 'w'), indent=1); return res


if __name__ == '__main__':
    if sys.argv[1][:5] == 'added': false_added(list(map(int, sys.argv[2:])), 'false_' + sys.argv[1])
    elif sys.argv[1] == 'false': false(sys.argv[2:])
    else: main(float(sys.argv[1]), sys.argv[2:])
