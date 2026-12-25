"""Which later or earlier TESS chips hold the region of a signal that has ground places.  plan2.py C79 ...  -> $S/tess/plan_<no>.json"""
from box import *
import orbfit
OBS = dict(C76='C76_obs4', C17='C17_obs5', C73='C73_obs3')      # latest file of ground places
def places(no):
    f = SC / f'obs_{no}.json'      # places from another TESS sector: site = position of TESS (au)
    if f.exists(): return [(*o[:4], np.array(o[4])) for o in json.load(open(f))]
    return [tuple(o) for o in json.load(open(os.environ['S'] + f'/work/{OBS.get(no, no + "_obs")}.json'))]
def bundle(no, n=600, sector=None):
    C = cloud.Cloud(no, n=4000, span=80); obs = places(no); f = orbfit.fit(C, obs); P = orbfit.draws(f, n); S = orbit.pack(C.fr, P, np.zeros(len(P))); S['Rsun'] = float(np.linalg.norm(C.m.R0)); return C, f, S
def lone(no, n, seed=1):
    """Orbits of a signal without ground places: the TESS track alone, 9 arcsec per point. Many independent draws put together."""
    P = []; q = 0; C0 = None
    while q < n:
        C = cloud.Cloud(no, n=3000, seed=seed * 1000 + len(P), sig=9., span=1); C0 = C0 or C; r = np.random.default_rng(len(P)); u = np.unique(C.p, axis=0); u = u[r.permutation(len(u))]; P.append(u); q += len(u)
    return C0, np.concatenate(P)[:n]
def isl(no): return not (Path(os.environ['S']) / f'work/{OBS.get(no, no + "_obs")}.json').exists() or no in ('C68', 'C74', 'C70', 'C75', 'C5', 'C2')
if __name__ == '__main__':
    orbfit.cloud = cloud
    for no in sys.argv[1:]:
        if isl(no):
            C, P = lone(no, 1500); S = orbit.pack(C.fr, P, np.zeros(len(P))); S['Rsun'] = float(np.linalg.norm(C.m.R0)); f = dict(prob=1., chi=0., el={}, res=[], bound=0.)
        else: C, f, S = bundle(no)
        print(no, 'fit chance %.3f' % f['prob'], 'chi', round(f['chi'], 2), f['el'], 'residuals', f['res'], 'bound', round(f['bound'], 2), 'samples', len(S['p']), flush=True)
        sp = {k: np.percentile(S['el'][k], [2.5, 50, 97.5]).round(2).tolist() for k in ('a', 'e', 'i', 'r')}; print('   ', sp, flush=True)
        rows = orbit.predict(S, V=C.o['V'], min_frac=.05, log=None); json.dump(dict(no=no, prob=f['prob'], el=f['el'], spread=sp, rows=rows), open(SC / f'plan_{no}.json', 'w'))
        for r in rows: print('   S%d %d-%d on chip %.2f x %s y %s rate %s V %s region %s x %s px' % (r['sector'], r['cam'], r['ccd'], r['frac'], r['x'], r['y'], r['rate'][1], r['V'][1], r['len_px'], r['wid_px']), flush=True)
