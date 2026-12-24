"""How often does a peak list of S5 1-2 hold a peak whose place and motion fit an orbit allowed by the S32 1-2 peak?
Every unidentified peak (forward, and reversed with its velocity turned round) keeps its speed and direction and is put at random
places on the CCD. It counts if an orbit of the S32 cloud passes within 8 px with the velocity equal to 0.15 px/day per axis."""
import sys, pickle, json; sys.path.insert(0, '/home/user/fu')
import numpy as np
from scipy.spatial import cKDTree
from search import orbit, known
h, S = pickle.load(open('/home/user/data/fu/s0032_1_2_fast_815_1533/orbit.pkl', 'rb')); ch = S['chain']; f = known.field(5, 1, 2); w = known.wcs_of(f); ob = known.tess(5); ts = np.linspace(f['t0'], f['t1'], 9); X = []
for a in range(0, len(ch), 40000):
    q = orbit.pack(S['frame'], ch[a:a+40000], S['chain_z'][a:a+40000]); O = orbit.Orbits(q['bary'], q['jd'], 2457000+ts[0]-20, 2457000+ts[-1]+20); P = []
    for t in ts: P.append(np.array(known.sky2pix(w, *known.unit2sky(O.seen(t+2457000, ob(t))[0]))))
    P = np.array(P); d = ts-ts.mean(); X.append(np.r_[P[4], (d[:, None, None]*P).sum(0)/(d@d)].T)
X = np.concatenate(X); X = X[np.isfinite(X).all(1)]; print('orbits', len(X)); sc = np.array([8, 8, .15, .15])
r = json.load(open(sys.argv[1])); L = {}
for n, s in (('fwd', 1), ('rev', -1)): L[n] = np.array([[p['x'], p['y'], s*p['vx'], s*p['vy']] for p in r['peaks'][n] if p['good'] and p['z'] >= 6.5 and not p.get('known')])
T = cKDTree(X/sc); hit = lambda A: T.query(A/sc, p=np.inf, distance_upper_bound=1.)[0] <= 1
print('real lists, linking peaks:', {n: A[hit(A)].round(2).tolist() for n, A in L.items()}); rng = np.random.default_rng(1)
for n, A in L.items():
    c = []
    for _ in range(3000): B = A.copy(); B[:, :2] = rng.uniform(0, 2048, (len(A), 2)); c.append(hit(B).sum())
    print(n, 'peaks', len(A), 'expected chance links per list', np.mean(c), '+-', np.std(c)/np.sqrt(3000))
