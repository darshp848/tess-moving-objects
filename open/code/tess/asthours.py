"""Faint catalogued asteroids on the path found in a second sector: hours within 3 px and lent light.  asthours.py p3_C76_107_1_3.json"""
import deep46
from plan2 import *
from second import Bnd
j = json.load(open(SC / sys.argv[1])); ch = tuple(j['chip']); L = known.load_known(*ch, use_horizons=False); b = Bnd(j['no'], ch[0], n=5); h = known.field(*ch); w = known.wcs_of(h); O = known.tess(ch[0]); t = np.arange(h['t0'], h['t1'], 1 / 24); b.reach(abs(t.mean() + 56999.5 - b.mjd0) + 25)
P = np.array([[float(np.ravel(v)[0]) for v in known.sky2pix(w, *known.unit2sky(b.O.seen(q + 2457000, O(q))[0]))] for q in t]); u = np.ravel(known.sky2unit(*np.median([w.all_pix2world([P[len(P) // 2]], 0)[0]], 0))); tb = t + O(t) @ u / C_; T = []; cut = np.zeros(len(t), bool)
for o in L:
    a = np.array(o['track'])
    if len(a) < 2: continue
    d = np.hypot(np.interp(tb, a[:, 0], a[:, 1], np.nan, np.nan) - P[:, 0], np.interp(tb, a[:, 0], a[:, 2], np.nan, np.nan) - P[:, 1])
    if (d < 3).any(): cut |= d < 3; T.append((round(float(np.nansum(np.exp(-d**2 / 3.24)) * flux(o['V']) / len(t)), 4), o['name'], o['V'], int((d < 3).sum())))
T.sort(reverse=True); r = dict(catalogued=len(L), hours=len(t), hours_with_asteroid=int(cut.sum()), lent_light=round(sum(q[0] for q in T), 4), expected_flux=round(float(flux(j['test']['V_expected'])), 3), largest=T[:5]); print(j['no'], ch, r); j['asteroids'] = r; json.dump(j, open(SC / sys.argv[1], 'w'), default=float)
