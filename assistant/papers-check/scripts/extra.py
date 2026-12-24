"""Small sums: V50 at other z, field depth of S22 1-4 against the others, orbit errors of a one-season arc."""
import json, sys, subprocess, numpy as np
from pathlib import Path
from scipy.optimize import minimize
W = Path(__file__).parent; R = sys.argv[1]
rows = json.load(open(W / 'known_rows.json'))


def fit(v, h):
    def L(p):
        c = 1 / (1 + np.exp(-np.clip(p[2], -30, 30))); q = np.clip(c / (1 + np.exp(np.clip((v - p[0]) / np.exp(p[1]), -50, 50))), 1e-9, 1 - 1e-9)
        return -(h * np.log(q) + (1 - h) * np.log(1 - q)).sum()
    b = min((minimize(L, [a, -1.2, 2.5], method='Nelder-Mead', options=dict(maxiter=4000)) for a in (21.5, 22, 22.5)), key=lambda r: r.fun)
    c = 1 / (1 + np.exp(-b.x[2])); return b.x[0] + np.exp(b.x[1]) * np.log(max(2 * c - 1, 1e-9))


for m in ('slow', 'fast'):
    s = [x for x in rows if x[0] == m]; v = np.array([x[1] for x in s]); z = np.array([x[2] for x in s])
    print(m, {t: round(fit(v, (z >= t) * 1.), 2) for t in (6.5, 7.5, 7.95, 8.5, 9.14)}, 'same object counted once per sector; different names', len({x[5] for x in s}))
G = lambda *a: subprocess.run(['git', *a], capture_output=True, text=True, cwd=R, encoding='utf8').stdout
D = {'fast': {}, 'slow': {}}
for b in ['origin/lead'] + G('for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/survey-*').split():
    fs = [f for f in G('ls-tree', '-r', '--name-only', b, 'results').split('\n') if '/part-' in f and Path(f).name[:2] == 's0' and f.endswith('.json') and 'known' not in f]
    pr = subprocess.Popen(['git', 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, cwd=R); out, _ = pr.communicate(('\n'.join(f'{b}:{f}' for f in fs) + '\n').encode()); i = 0
    for f in fs:
        j = out.index(b'\n', i); n = int(out[i:j].split()[-1]); r = json.loads(out[j + 1:j + 1 + n]); i = j + 2 + n
        if 'count' in r and r.get('depth', {}).get('sn'): D[r['mode']][(r['sector'], r['cam'], r['ccd'])] = r['depth']['sn'][2]
for m, d in D.items():
    a = np.array(list(d.values())); print(m, 'fields', len(a), 'S/N of V 20.5 plants, 10 50 90 %', np.percentile(a, [10, 50, 90]).round(1), 'S22 1-4', d.get((22, 1, 4)))
# orbit of a one-season arc: linearised errors, two-body, observer on a circular 1 au orbit
GM = 2.959122082855911e-4


def kep(s, t):
    x, v = s[:3], s[3:]; n = max(8, int(abs(t) / 1.)); h = t / n
    f = lambda x: -GM * x / np.linalg.norm(x) ** 3
    for _ in range(n):
        k1 = v; l1 = f(x); k2 = v + h / 2 * l1; l2 = f(x + h / 2 * k1); k3 = v + h / 2 * l2; l3 = f(x + h / 2 * k2); k4 = v + h * l3; l4 = f(x + h * k3)
        x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4); v = v + h / 6 * (l1 + 2 * l2 + 2 * l3 + l4)
    return x


def el(s):
    r = np.linalg.norm(s[:3]); a = 1 / (2 / r - s[3:] @ s[3:] / GM); h = np.cross(s[:3], s[3:]); return np.array([a, np.sqrt(max(0, 1 - h @ h / GM / a)), r])


def case(name, a, e, r, t0, t1, sig, off, nt=12):
    q = a * (1 - e); p = a * (1 - e * e); cf = np.clip((p / r - 1) / e, -1, 1); vt = np.sqrt(GM * p) / r; vr = np.sqrt(GM / p) * e * np.sqrt(1 - cf ** 2)
    s = np.array([r, 0, 0, vr, vt * np.cos(.15), vt * np.sin(.15)]); T = np.linspace(t0, t1, nt)

    def sky(s):
        o = []
        for t in T:
            w = 2 * np.pi / 365.25 * t; d = kep(s, t) - np.array([np.cos(w), np.sin(w), 0]); o += [np.arctan2(d[1], d[0]), np.arcsin(d[2] / np.linalg.norm(d))]
        return np.array(o) * 206264.8
    h = np.array([1e-4] * 3 + [1e-7] * 3); J = np.array([(sky(s + np.eye(6)[k] * h[k]) - sky(s - np.eye(6)[k] * h[k])) / 2 / h[k] for k in range(6)]).T
    S = np.eye(2 * nt) * sig ** 2
    # an offset common to the first half and another common to the second half of the arc, per axis
    for ax in (0, 1):
        for half in (T <= T.mean(), T > T.mean()):
            u = np.zeros(2 * nt); u[ax::2] = half; S += off ** 2 * np.outer(u, u)
    C = np.linalg.inv(J.T @ np.linalg.inv(S) @ J); E = np.array([(el(s + np.eye(6)[k] * h[k]) - el(s - np.eye(6)[k] * h[k])) / 2 / h[k] for k in range(6)]).T
    print(name, 'sigma', sig, 'offset', off, '-> errors of a, e, r:', np.sqrt(np.diag(E @ C @ E.T)).round(4))


for sig, off in ((.1, 0), (.2, 0), (.2, .1), (.5, .1)):
    case('A10, 5.12 au, 32 to 45 days each side', 42.86, .8821, 5.123, -32, 45, sig, off)
for sig, off in ((.2, 0), (.2, .1)): case('42 au object, one season of 77 days', 45.7, .16, 42.2, -32, 45, sig, off)
