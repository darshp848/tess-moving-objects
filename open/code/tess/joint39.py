"""One orbit for C39 through S46 (track of the signal), S44 4-2 and S45 2-4 (best sums of the boxes, three places of 6 arcsec each)."""
from second import *
C = cloud.Cloud('C39', n=5000, span=60); T = {}
def obs(sec, f):
    t = json.load(open(SC / f))['signals']['C39']['mode']['slow']; j = t['j']; O = known.tess(sec); h = known.field(sec, 1, 1); C.reach(80); o = []; w = [json.load(open(SC / f))]
    for q in np.linspace(h['t0'] + 1.5, h['t1'] - 1.5, 3): ra, de = known.unit2sky(C.O.seen(q + 2457000, O(q))[0][:, j]); o.append((q + 2457000 - 2400000.5 - 69.184 / 86400, float(ra), float(de), 6., np.asarray(O(q))))
    return o, C.p[j]
a, pa = obs(44, 'p1_44_4_2.json'); b, pb = obs(45, 'p1_45_2_4.json')
def show(n, f): print(n, 'chance %.3f chi %.1f dof %d' % (f['prob'], f['chi'], f['dof']), f['el'], f['res'], flush=True)
fa = orbfit.fit(C, a, p0=pa); show('S46+S44', fa); fb = orbfit.fit(C, b, p0=pb); show('S46+S45', fb); f3 = orbfit.fit(C, a + b, p0=pa); show('all three', f3)
w = {s: known.wcs_of(known.field(*s)) for s in ((44, 4, 2), (45, 2, 4))}
for nm, f, ob, s in (('S46+S44 predicts S45', fa, b, (45, 2, 4)), ('S46+S45 predicts S44', fb, a, (44, 4, 2))):
    r = orbfit.where(f, [o[0] for o in ob], [o[4] for o in ob]); print(nm)
    for q, o in zip(r, ob): p = np.array(known.sky2pix(w[s], *q[:2])).ravel(); m = np.array(known.sky2pix(w[s], o[1], o[2])).ravel(); print('   place', p.round(1), 'measured', m.round(1), 'miss px', round(float(np.hypot(*(p - m))), 2), 'error arcsec %.0f x %.0f' % (q[2], q[3]))
json.dump(dict(el=f3['el'], prob=f3['prob'], chi=f3['chi'], dof=f3['dof'], res=f3['res'], p=f3['p'].tolist()), open(SC / 'joint39.json', 'w'))
