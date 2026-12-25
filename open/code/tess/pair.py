"""One orbit through the track of a signal and a blind peak of the survey in another sector.  pair.py C68 23 1 3 fast 1550.4 1325.9"""
from second import *
import glob
no, ch, mode, x, y = sys.argv[1], tuple(map(int, sys.argv[2:5])), sys.argv[5], float(sys.argv[6]), float(sys.argv[7]); f = next(f for f in glob.glob(os.environ['S'] + '/wt/*/results/part-*/s%04d_%d_%d%s.json' % (*ch, '_slow' if mode == 'slow' else '')) ); J = json.load(open(f)); h = min(J['peaks']['fwd'], key=lambda q: abs(q['x'] - x) + abs(q['y'] - y)); tr = J['tref']; w = known.wcs_of(known.field(*ch)); O = known.tess(ch[0])
class Ob:
    def __call__(q, t): v = O(np.atleast_1d(t)) - known.sun_state(np.atleast_1d(t) + 2457000)[0]; return v[0] if np.ndim(t) == 0 else v
print({k: h.get(k) for k in ('z', 'half', 'seg', 'V', 'delta', 'known', 'vet', 'rough')}); T = geom.Tile(w, h['tx'] + 128, h['ty'] + 128, np.linspace(tr - 11, tr + 11, 5), Ob(), tr); sk = w.all_pix2world(T.path(h['delta'], h['va'], h['vb']) + [h['x'], h['y']], 0); ex = []
for t, (a, d) in zip(T.t, sk): ts = t - O(t) @ known.sky2unit(a, d) / C_; ex.append((ts + 2457000 - 2400000.5 - 69.184 / 86400, float(a), float(d), 8., np.asarray(O(ts))))
C, P = lone(no, 20000); S_ = orbit.pack(C.fr, P, np.zeros(len(P))); q = orbit.Orbits(S_['bary'], S_['jd'], min(e[0] for e in ex) + 2400000 - 5, max(S_['jd'].max(), max(e[0] for e in ex) + 2400006)); D = 0
for e in ex[::2]: r, d = known.unit2sky(q.seen(cloud.tdb(e[0]), e[4])[0]); D = D + ((r - e[1] + 180) % 360 - 180)**2 * np.cos(np.radians(e[2]))**2 + (d - e[2])**2
i = np.argsort(D)[:12]; print('nearest cloud orbits (arcsec rms):', (np.sqrt(D[i[:5]] / 3) * 3600).round(1)); best = None
def go(ex, tag):
    b = None
    for j in i[:8]:
        try: g = orbfit.fit(C, ex, p0=P[j], it=40)
        except Exception as e: continue
        if b is None or g['chi'] < b['chi']: b = g
    print(tag, 'chance %.4f chi %.1f dof %d' % (b['prob'], b['chi'], b['dof']), b['el'], 'bound', round(b['bound'], 3), 'res', b['res'], flush=True); return b
g = go(ex, 'pair'); r = np.random.default_rng(0); n = 0
S = orbit.pack(C.fr, g['p'][None], np.zeros(1)); json.dump(dict(no=no, chip=ch, x=x, y=y, z=h['z'], prob=g['prob'], chi=g['chi'], dof=g['dof'], el=g['el'], res=g['res'], p=g['p'].tolist(), jd=float(S['jd'][0]), bary=S['bary'][0].tolist(), delta=float(S['delta'][0]), radec=[[float(e[0]), e[1], e[2]] for e in ex]), open(SC / f'pair_{no}.json', 'w'))
for k in range(20):       # control: the same peak moved on the sky by 0.1 to 1 degree
    s, a = r.uniform(.1, 1), r.uniform(0, 6.283); e2 = [(e[0], e[1] + s * np.cos(a) / np.cos(np.radians(e[2])), e[2] + s * np.sin(a), e[3], e[4]) for e in ex]; b = None
    for j in i[:3]:
        try: q_ = orbfit.fit(C, e2, p0=P[j], it=30); b = min(b or 1e9, q_['chi'])
        except Exception: pass
    n += b is not None and b < 25; print(round(s, 2), None if b is None else round(b, 1), end='; ')
print('moved peaks that fit:', n, 'of 20')
