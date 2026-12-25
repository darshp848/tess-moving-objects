"""Pairs of nights, fast: all passing sources of dec/NO.json, chi2 in the joint spread of the orbit cloud, then the full fit for the best ones and a look at how many
other exposures show a source on the same orbit. fastlink.py NO [NO ...]"""
import sys, os, json, itertools, numpy as np, cloud, orbfit
W = os.environ['OPEN_WORK']
def run(no, qmax=16., nfit=250):
    J = json.load(open(f'{W}/dec/{no}.json')); C = cloud.Cloud(no, n=6000, span=80); E = []
    for e in J['exposures']:
        if not e['sources']: continue
        m = e['sources'][0]['mjd']; A, D = C.places(m, 'decam'); a0, d0 = np.median(np.unwrap(A, period=360)), np.median(D); c = np.cos(np.radians(d0)); f = lambda r, d: np.c_[((np.asarray(r) - a0 + 180) % 360 - 180) * c, np.asarray(d) - d0] * 3600
        E.append(dict(m=m, e=e, X=f(A, D), S=e['pass'], P=f([o['ra'] for o in e['pass']], [o['dec'] for o in e['pass']]) if e['pass'] else np.zeros((0, 2))))
    L = []
    for i, j in itertools.combinations(range(len(E)), 2):
        if abs(E[i]['m'] - E[j]['m']) < .5 or not len(E[i]['P']) or not len(E[j]['P']): continue
        X = np.hstack([E[i]['X'], E[j]['X']]); mu = X.mean(0); V = np.linalg.inv(np.cov(X.T) + np.eye(4) * .3)
        for a, p in enumerate(E[i]['P']):
            d = np.c_[np.repeat(p[None], len(E[j]['P']), 0), E[j]['P']] - mu; q = np.einsum('ni,ij,nj->n', d, V, d); L += [(q[b], i, a, j, b) for b in np.where(q < qmax)[0]]
    L.sort(); print('==', no, J['name'], 'passing', [len(x['P']) for x in E], 'pairs in the spread', len(L)); R = []
    for q, i, a, j, b in L[:nfit]:
        s, t = E[i]['S'][a], E[j]['S'][b]; O = [(s['mjd'], s['ra'], s['dec'], .2, 'decam'), (t['mjd'], t['ra'], t['dec'], .2, 'decam')]; f = orbfit.fit(C, O)
        if f['prob'] < .01: continue
        K = [k for k in range(len(E)) if k not in (i, j)]; n = 0; T = []
        if K:
            for k, w in zip(K, orbfit.where(f, [E[k]['m'] for k in K], ['decam'] * len(K), n=200)):
                for o in E[k]['S']:
                    r = np.hypot((o['ra'] - w[0]) * np.cos(np.radians(w[1])), o['dec'] - w[1]) * 3600
                    if r < 3 * max(w[2], .3) and w[2] < 60: g = orbfit.fit(C, O + [(o['mjd'], o['ra'], o['dec'], .2, 'decam')], f['p']); (g['prob'] > .01) and T.append((round(E[k]['e']['day'], 1), o['band'], o['sn'], o['magpk'], round(r, 1)))
        R.append((len(T), round(q, 1), (round(E[i]['e']['day'], 1), s['band'], s['sn'], s['magpk'], round(s['ra'], 5), round(s['dec'], 5)), (round(E[j]['e']['day'], 1), t['band'], t['sn'], t['magpk'], round(t['ra'], 5), round(t['dec'], 5)), round(f['chi'], 1), {k: f['el'][k] for k in 'aeir'}, T))
    R.sort(key=lambda r: (-r[0], r[1])); [print('  ', *r) for r in R[:12]]; return R
if __name__ == '__main__':
    for k in sys.argv[1:]: run(k); sys.stdout.flush()
