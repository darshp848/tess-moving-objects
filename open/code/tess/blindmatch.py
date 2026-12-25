"""Orbit cloud of a signal against the survey's own blind peak lists of another sector (forward peaks, S/N 6.5 and more).  blindmatch.py C74 10 1 1 ...
Distance = largest of start, middle and end (px) to the nearest cloud orbit. Control: the same cloud moved by 100 to 400 px."""
from plan2 import *
import glob
no = sys.argv[1]; ch = tuple(map(int, sys.argv[2:5])); C, P = lone(no, 12000); S_ = orbit.pack(C.fr, P, np.zeros(len(P))); h = known.field(*ch); w = known.wcs_of(h); O = known.tess(ch[0]); tt = np.array([h['t0'], (h['t0'] + h['t1']) / 2, h['t1']]) + 2457000; or_ = orbit.Orbits(S_['bary'], S_['jd'], min(tt[0], S_['jd'].min()) - 5, max(tt[2], S_['jd'].max()) + 5)
from scipy.spatial import cKDTree
for f in glob.glob(os.environ['S'] + '/wt/*/results/part-*/s%04d_%d_%d*.json' % ch):
    if 'known' in f: continue
    J = json.load(open(f)); 
    if 'peaks' not in J: continue
    d0 = json.load(open(f)).get('tref'); tq = np.array([d0 - 11.5, d0, d0 + 11.5]); X = np.stack([np.array(known.sky2pix(w, *known.unit2sky(or_.seen(t + 2457000, O(t))[0]))).T for t in tq], 1); g = np.isfinite(X).all((1, 2)); X = X[g]; T = cKDTree(X.reshape(-1, 6))
    H = [q for q in J['peaks']['fwd'] if q['z'] >= 6.5]
    def ends(q): a, b = np.array(q['ends']); return np.r_[[q['x'] - 11.5 * q['vx'], q['y'] - 11.5 * q['vy'], q['x'], q['y'], q['x'] + 11.5 * q['vx'], q['y'] + 11.5 * q['vy']]]
    E = np.array([ends(q) for q in H]).reshape(-1, 6); mv = X[:, 2] - X[:, 0]; di = T.query(E)[0] / np.sqrt(3); r = np.random.default_rng(0); ct = []
    for _ in range(200): v = r.uniform(100, 400) * np.array([np.cos(a := r.uniform(0, 6.283)), np.sin(a)]); ct.append((T.query(E - np.tile(v, 3))[0] / np.sqrt(3) < 6).sum())
    print(no, os.path.basename(f), J['mode'], 'peaks', len(H), 'speed', np.percentile(np.hypot(*mv.T) / 23, [5, 50, 95]).round(1), 'peaks within 6 px (rms):', int((di < 6).sum()), 'by chance', np.mean(ct).round(2)); 
    for q, e in sorted(zip(H, di), key=lambda z: z[1])[:5]: print('    %.1f %.1f z %.1f v %.1f %.1f miss %.1f' % (q['x'], q['y'], q['z'], q['vx'], q['vy'], e), [k['name'] for k in q.get('known', [])][:1])
