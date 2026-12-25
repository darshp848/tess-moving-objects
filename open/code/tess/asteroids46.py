"""Do faint known main-belt asteroids explain the forward peaks of S46 1-4?  asteroids46.py SURVEY_PEAKS.json [sector cam ccd]
For a path, 'borrowed light' = mean over the 1 h bins of the light of all catalogued asteroids (V over 19, or slower than 20 px/day: not masked by the survey) that falls into the star image on the path.
Compared: forward peaks without a name, the same speeds at random places (forward), reversed peaks, random reversed."""
from common import *
J = json.load(open(sys.argv[1])); s, c, k = J['sector'], J['cam'], J['ccd']; import deep46; L = known.load_known(s, c, k); w = known.wcs_of(known.field(s, c, k)); O = known.tess(s); tr = J['tref']; t = np.arange(tr - 12.4, tr + 12.4, 1 / 24)
A = []
for o in L:
    if o['V'] < 19 and o['rate_px_day'] > 20: continue
    if len(o.get('track', [])) > 3: a = np.array(o['track']); x, y = np.interp(t, a[:, 0], a[:, 1], np.nan, np.nan), np.interp(t, a[:, 0], a[:, 2], np.nan, np.nan)
    else: x, y = o['x'] + o['vx'] * (t - o['btjd_mid']), o['y'] + o['vy'] * (t - o['btjd_mid'])
    A.append((float(flux(o['V'])), o['V'], x, y, o['vx'], o['vy'], o['rate_px_day'], o['r_au']))
f = np.array([a[0] for a in A]); V = np.array([a[1] for a in A]); X = np.array([a[2] for a in A], 'f4'); Y = np.array([a[3] for a in A], 'f4'); vx, vy, rt = [np.array([a[q] for a in A]) for q in (4, 5, 6)]
print(len(L), 'known on the chip,', len(A), 'not masked; V percentiles', np.percentile(V, [5, 50, 95]), 'speed', np.percentile(rt, [1, 5, 25, 50, 75, 95]).round(1), 'median v', np.median(vx).round(1), np.median(vy).round(1), 'slower than 20:', int((rt < 20).sum()))
def Ob(tt): v = O(np.atleast_1d(tt)) - known.sun_state(np.atleast_1d(tt) + 2457000)[0]; return v[0] if np.ndim(tt) == 0 else v
class Obs:
    def __call__(q, tt): return Ob(tt)
_T = {}
def path(h, sign=1, dx=(0, 0)):
    q = (h['tx'], h['ty'])
    if q not in _T: _T[q] = geom.Tile(w, q[0] + 128, q[1] + 128, t, Obs(), tr)
    return sign * _T[q].path(h['delta'], h['va'], h['vb']) + [h['x'] + dx[0], h['y'] + dx[1]]
def borrowed(P, own=None):
    d2 = (X - P[None, :, 0])**2 + (Y - P[None, :, 1])**2; g = np.nan_to_num(np.exp(-d2 / (4 * .9**2)), nan=0.) * f[:, None]; return g.sum(0).mean(), (np.nanmin(np.where(np.isfinite(d2), d2, 1e9), 0) < 2.5**2).mean(), g.mean(1).max()
r = np.random.default_rng(0); res = {}
F = [h for h in J['peaks']['fwd'] if not h.get('known')]; Rv = J['peaks']['rev']
def rnd(H, sg, n): 
    o = []
    for _ in range(n):
        h = dict(H[r.integers(len(H))]); q = r.uniform(-300, 300, 2); P = path(h, sg, q)
        if ((P > 0) & (P < 2047)).all(1).mean() > .8: o.append(borrowed(P))
    return np.array(o)
res['forward peaks z>=7.5'] = np.array([borrowed(path(h)) for h in F if h['z'] >= 7.5]); res['forward peaks 6.5-7.5'] = np.array([borrowed(path(h)) for h in F if h['z'] < 7.5]); res['same speeds, moved by up to 300 px'] = rnd(F, 1, 800); res['reversed peaks'] = np.array([borrowed(path(h, -1)) for h in Rv]); res['reversed, moved'] = rnd(Rv, -1, 400)
out = {k_: dict(n=len(v), mean=round(float(v[:, 0].mean()), 4), err=round(float(v[:, 0].std() / np.sqrt(len(v))), 4), pct=np.percentile(v[:, 0], [5, 50, 95]).round(3).tolist(), share_of_time=round(float(v[:, 1].mean()), 3), largest_single=round(float(np.median(v[:, 2])), 3)) for k_, v in res.items()}
for k_, v in out.items(): print(k_, v, flush=True)
print('flux of V 22.5:', round(float(flux(22.5)), 3)); C = {}
for r_ in json.load(open(os.environ['S'] + '/gather.json')):
    if (r_['s'], r_['c'], r_['k']) == (s, c, k) and r_['mode'] == J['mode']: h = max(r_['found'], key=lambda q: len(q[2]))[2]; b = borrowed(path(h)); C[r_['no']] = [round(float(x), 3) for x in b]; print(r_['no'], C[r_['no']])
json.dump(dict(groups=out, signals=C, known=len(L), unmasked=len(A)), open(SC / f'ast_{s}_{c}_{k}.json', 'w'))
# control: signals injected? speeds of slow known objects
print('known, r>4.2, V<22.5, speed 5.6 to 18.4:', sum(1 for a in A if a[7] > 4.2 and a[1] < 22.5 and 5.6 < a[6] < 18.4), ' r<4.2:', sum(1 for a in A if a[7] < 4.2 and 5.6 < a[6] < 18.4))
