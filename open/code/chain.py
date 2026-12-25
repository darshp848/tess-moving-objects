"""Search in several images at once for sources on one orbit with OBS and TESS. chain.py NO OBS.json IMAGES.json V KEY KEY ... : each KEY is one exposure.
Writes OPEN_WORK/NO_chain.json. Moved regions: the same chains among the passing sources of the whole chips."""
import sys, os, json, itertools, numpy as np, cloud, orbfit, decam
no, obsf, imf, V = sys.argv[1:5]; V = float(V); W = os.environ['OPEN_WORK']; obs = [tuple(o) for o in json.load(open(obsf))]; C0 = cloud.Cloud(no, n=4000, span=80); f = orbfit.fit(C0, obs); L = json.load(open(imf)); E = [next(e for e in L if k in e['image']) for k in sys.argv[5:]]
mids = [e['mjd'] + e['exptime'] / 172800 for e in E]; W_ = orbfit.where(f, mids, ['decam'] * len(E), n=2000); src = []; field = []
from concurrent.futures import ThreadPoolExecutor
for e, m, p in zip(E, mids, W_):
    S = []; F = []; rec = []
    for cn, ex, zp, sh in e['chips']:
        if sh < .02: continue
        C = decam.Chip(f'decam-{ex}-{cn}', zp - .13); xy = C.pix(p[4], p[5]); ny, nx = C.a.shape; on = (xy[:, 0] > 5) & (xy[:, 0] < nx - 5) & (xy[:, 1] > 5) & (xy[:, 1] < ny - 5); P, _ = decam.refs_for(np.median(p[4][on]), np.median(p[5][on]), e['mjd'], e['filt'], 2); refs = [decam.Chip(q[0]) for q in P]; b = e['filt']
        cov, wh = decam.whole(C, refs, V, b); F += [q + [cn] for q in wh]; ok, _ = decam.plant(C, p[4][on], p[5][on], refs, V + decam.COL[b], n=40); rec.append(on.mean() * ok.mean())
    F = np.array([[q[0], q[1], q[2], q[3]] for q in F]).reshape(-1, 4); field.append(F); chi, near, _ = decam.inside(F[:, 0], F[:, 1], p[4], p[5]) if len(F) else (np.zeros(0),) * 3; S = F[chi <= 14] if len(F) else F; src.append(S); print(e['image'][:22], b, 'sigma %.0fx%.0f' % p[2:4], 'planted', round(float(sum(rec)), 2), 'passing on chips', len(F), 'in region', len(S), flush=True)
json.dump(dict(mids=mids, field=[x.tolist() for x in field], images=[e['image'] for e in E]), open(f'{W}/{no}_field_{sys.argv[5]}.json', 'w'))
def chains(shift=(0, 0), full=True):
    """Linear prediction along the bundle: pairs of sources that agree with the same member of the orbit bundle, then the full fit."""
    X = []
    for F, p in zip(field, W_):
        c = np.cos(np.radians(p[1])); a = np.c_[((p[4] - p[0] + 180) % 360 - 180) * c, p[5] - p[1]] * 3600; q = np.c_[((F[:, 0] - shift[0] / 3600 / c - p[0] + 180) % 360 - 180) * c, F[:, 1] - shift[1] / 3600 - p[1]] * 3600; X.append((a, q))
    out = []
    for i, j in itertools.combinations(range(len(E)), 2):
        a = np.hstack([X[i][0], X[j][0]]); m = a.mean(0); Vi = np.linalg.inv(np.cov(a.T) + np.eye(4) * .15)
        for s, u in enumerate(X[i][1]):
            if len(X[j][1]) == 0: continue
            d = np.c_[np.repeat(u[None], len(X[j][1]), 0), X[j][1]] - m; q = np.einsum('ni,ij,nj->n', d, Vi, d)
            for t in np.where(q < 25)[0]:
                if not full: out.append((i, j)); continue
                o = [(mids[k], *field[k][z][:2], .2, 'decam') for k, z in ((i, s), (j, t))]; g = orbfit.fit(C0, obs + o, f['p'])
                if g['prob'] > .01: out.append(dict(i=i, j=j, src=[field[i][s].tolist(), field[j][t].tolist()], q=round(float(q[t]), 1), chi=round(g['chi'], 1), prob=round(g['prob'], 3), el=g['el'], nights=abs(mids[i] - mids[j]) > .5))
    return out
R = chains()
for r in R: print('CHAIN' if r['nights'] else 'same night', E[r['i']]['image'][:22], [round(v, 5) for v in r['src'][0]], E[r['j']]['image'][:22], [round(v, 5) for v in r['src'][1]], 'q', r['q'], 'chi2', r['chi'], 'p', r['prob'], r['el'])
rng = np.random.default_rng(1); h = 0; cnt = []
for _ in range(100):
    d = rng.uniform(30, 400); a = rng.uniform(0, 6.283); c = [x for x in chains((d * np.cos(a), d * np.sin(a)), False) if abs(mids[x[0]] - mids[x[1]]) > .5]; cnt.append(len(c))
print('moved regions with a chain on two nights (bundle test only):', sum(v > 0 for v in cnt), 'of 100; mean', np.mean(cnt)); json.dump([{**r, 'src': r['src']} for r in R], open(f'{W}/{no}_chain.json', 'w'), default=float)
