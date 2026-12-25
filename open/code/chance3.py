"""Rule 7 for look 1: how many moved clouds give a chain of three images on at least two nights, all on one member of the cloud?
Any three exposures may form it. The places of the true object (OBS) are taken out for the moved clouds. chance3.py NO OBS.json [N]"""
import sys, os, json, itertools, numpy as np, cloud
W = os.environ['OPEN_WORK']; no = sys.argv[1]; obs = json.load(open(sys.argv[2])); N = int(sys.argv[3]) if len(sys.argv) > 3 else 300; J = json.load(open(f'{W}/dec/{no}.json')); C = cloud.Cloud(no, n=5000, span=80); E = []
for e in J['exposures']:
    F = [f for f in e.get('field', []) if f['src']]
    if not F: continue
    m = F[0]['mjd']; A, D = C.places(m, 'decam'); a0, d0 = np.median(np.unwrap(A, period=360)), np.median(D); c = np.cos(np.radians(d0)); X = np.c_[((A - a0 + 180) % 360 - 180) * c, D - d0] * 3600; s = np.array([q for f in F for q in f['src']]); P = np.c_[((s[:, 0] - a0 + 180) % 360 - 180) * c, s[:, 1] - d0] * 3600; true = np.zeros(len(P), bool)
    for o in obs:
        if abs(o[0] - m) < .002: true |= np.hypot((s[:, 0] - o[1]) * c, s[:, 1] - o[2]) * 3600 < 1.5
    E.append(dict(m=m, X=X, P=P, true=true, day=e['day'], f=e['filt']))
T = []
for t in itertools.permutations(range(len(E)), 3):                         # pair i, j on different nights, k the image that must agree
    i, j, k = t
    if i > j or abs(E[i]['m'] - E[j]['m']) < .5: continue
    Q = np.c_[E[i]['X'], E[j]['X']]; m4 = Q.mean(0); V = np.linalg.inv(np.cov(Q.T) + np.eye(4) * .3); H = np.c_[np.ones(len(Q)), Q - m4, (Q - m4)[:, :1]**2 / 1e3, (Q - m4)[:, 1:2]**2 / 1e3]; B = np.linalg.lstsq(H, E[k]['X'], rcond=None)[0]; r = (E[k]['X'] - H @ B).std(0); jac = np.abs(B[1:5]).sum(0) * .2; w = np.sqrt(r**2 + jac**2 + .2**2)
    if w.max() < 12: T.append((i, j, k, m4, V, B, w))
print(no, J['name'], 'exposures', [(e['day'], e['f'], len(e['P'])) for e in E], 'usable triples', len(T))
def count(s, drop):
    P = [(e['P'][~e['true']] if drop else e['P']) - s for e in E]; out = []
    for i, j, k, m4, V, B, w in T:
        a = P[i]; b = P[j]; Li = np.linalg.inv(np.cov(E[i]['X'].T) + .3 * np.eye(2)); Lj = np.linalg.inv(np.cov(E[j]['X'].T) + .3 * np.eye(2)); da = a - m4[:2]; db = b - m4[2:]; a = a[np.einsum('ni,ij,nj->n', da, Li, da) < 16]; b = b[np.einsum('ni,ij,nj->n', db, Lj, db) < 16]
        if not len(a) or not len(b): continue
        d = np.concatenate([np.repeat(a, len(b), 0), np.tile(b, (len(a), 1))], 1) - m4; d = d[np.einsum('ni,ij,nj->n', d, V, d) < 16]
        if not len(d): continue
        p = np.c_[np.ones(len(d)), d, d[:, :1]**2 / 1e3, d[:, 1:2]**2 / 1e3] @ B; z = ((P[k][None] - p[:, None]) / w)**2; hit = (z.sum(2) < 11.8).sum(); out += [(i, j, k)] * int(hit)
    return out
t = count(np.zeros(2), False); print('  true place:', len(t), 'chains,', len(set(sum(map(list, t), []))) if t else 0, 'exposures take part'); rng = np.random.default_rng(4); n = []
for _ in range(N): d = rng.uniform(30, 600); a = rng.uniform(0, 6.283); n.append(len(count(np.array([d * np.cos(a), d * np.sin(a)]), True)))
n = np.array(n); print('  moved clouds with any chain of three: %d of %d; with as many chains as the true place: %d; mean %.2f' % ((n > 0).sum(), N, (n >= max(len(t), 1)).sum(), n.mean()))
