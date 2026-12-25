"""One orbit for a signal of part 1 through its own track and the best sum in a neighbouring sector; faint listed asteroids on that path; places in further sectors.
  joint1.py C25 46 1 2 [other chips: 45 2 2 44 4 1]"""
import deep46
from second import *
no = sys.argv[1]; ch = tuple(map(int, sys.argv[2:5])); J = json.load(open(SC / ('p1_%d_%d_%d.json' % ch)))['signals'][no]['mode']; t = max(J.values(), key=lambda q: q['best']); C = cloud.Cloud(no, n=5000, span=60); C.reach(90); j = t['j']; O = known.tess(ch[0]); h = known.field(*ch); w = known.wcs_of(h); ob = []
for q in np.linspace(h['t0'] + 1.5, h['t1'] - 1.5, 3): ra, de = known.unit2sky(C.O.seen(q + 2457000, O(q))[0][:, j]); ob.append((q + 2457000 - 2400000.5 - 69.184 / 86400, float(ra), float(de), 5., np.asarray(O(q))))
f = orbfit.fit(C, ob, p0=C.p[j]); X = orbfit.draws(f, 2000); V = C.m.state(X); el = orbit.elements(*V); S = orbit.pack(C.fr, f['p'][None], np.zeros(1)); r = dict(no=no, chip=ch, z=t['best'], chance_moved=t['chance'], prob=round(f['prob'], 3), chi=round(f['chi'], 2), dof=f['dof'], el=f['el'], range95={k: np.percentile(el[k], [2.5, 97.5]).round(2).tolist() for k in ('a', 'e', 'i', 'q', 'r', 'node')}, res=f['res'], jd=float(S['jd'][0]), bary=S['bary'][0].tolist(), mid=[ob[1][0], ob[1][1], ob[1][2]], p=f['p'].tolist())
tt = np.arange(h['t0'], h['t1'], 1 / 24); P = np.array([[float(np.ravel(v)[0]) for v in known.sky2pix(w, *known.unit2sky(C.O.seen(q + 2457000, O(q))[0][:, j:j + 1]))] for q in tt]); tb = tt + O(tt) @ np.ravel(known.sky2unit(*ob[1][1:3])) / C_; cut = np.zeros(len(tt), bool); T = []; near = []
for o in known.load_known(*ch, use_horizons=False):
    a = np.array(o.get('track', []))
    if len(a) < 2: continue
    d = np.hypot(np.interp(tb, a[:, 0], a[:, 1], np.nan, np.nan) - P[:, 0], np.interp(tb, a[:, 0], a[:, 2], np.nan, np.nan) - P[:, 1])
    if (d < 3).any(): cut |= d < 3; T.append((round(float(np.nansum(np.exp(-d**2 / 3.24)) * flux(o['V']) / len(tt)), 4), o['name'], o['V'], int((d < 3).sum())))
T.sort(reverse=True); r['asteroids'] = dict(hours=len(tt), hours_with=int(cut.sum()), lent=round(sum(q[0] for q in T), 3), largest=T[:4]); 
r['next'] = []
for a in range(5, len(sys.argv), 3):
    c = tuple(map(int, sys.argv[a:a + 3])); g = known.field(*c); tm = (g['t0'] + g['t1']) / 2; q = orbfit.where(f, [tm + 2457000 - 2400000.5 - 69.184 / 86400], [np.asarray(known.tess(c[0])(tm))])[0]; x, y = [float(v[0]) for v in known.sky2pix(known.wcs_of(g), q[0], q[1])]; r['next'].append(dict(chip=c, btjd=tm, ra=q[0], dec=q[1], x=round(x, 1), y=round(y, 1), sigma_arcsec=[round(q[2], 1), round(q[3], 1)]))
json.dump([[*o[:4], o[4].tolist()] for o in ob], open(SC / f'obs_{no}.json', 'w')); json.dump(r, open(SC / f'joint1_{no}.json', 'w'), default=float); print(json.dumps(r, default=float))
