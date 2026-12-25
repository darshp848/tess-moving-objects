"""After round 1 with a spot on one night only: does the light of the other nights, already measured, follow the orbit through that spot?
    python survey-p/follow/onehit.py P4
Support only. The orbit is fitted to the TESS track and the spot; the other nights are read along it (best sum, S/N per night cut at 8). The same
reading is done at shifted places that do not overlap. This test was thought of after the spot was seen."""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
nm = sys.argv[1]; P = json.load(open(out(nm) / 'cloud.json')); T = tess_set(P); V = P['V']; M = []
for f in sorted((fi.W / 'nights').glob(f'{nm}_0_0_*')):
    n = pickle.load(open(f, 'rb'))
    if isinstance(n, dict): n['mask'] = region_mask(n['E'], n['N'], n['X'], n['Y']); n['zm'] = maximum_filter(np.nan_to_num(np.clip(n['z'], -9, 8), nan=-9.), 5); M.append(n)
R = []
for a, n in enumerate(M):
    for c in n['cands']:
        x, y = [int(round((c[k] - n['X'][0, 0]) / n['step'])) for k in 'EN']
        if not (0 <= x < len(n['mask']) and 0 <= y < len(n['mask']) and n['mask'][y, x]) or not -1.4 < c['G'] - V < 1.1: continue
        g = place_of(n, c); C = cloud_of(P, [g], n=4000, seed=4); O = [m for i, m in enumerate(M) if i != a]; r, d, E, N = C.places([m['jd'] for m in O], [m['archive'] for m in O]); U = [(E[:, i] + wrap(r[i] - m['ra']) * np.cos(np.radians(m['dec'])) * 3600, N[:, i] + (d[i] - m['dec']) * 3600) for i, m in enumerate(O)]
        s, k = summed(O, U); el = [ellipse(e, q) for e, q in U]; D = 2 * max(e[0] for e in el) + 8; Lm = HALF - 40; K = int(2 * Lm // D); c0 = [np.median(U[0][0]), np.median(U[0][1])]; sh = [(i * D, j * D) for i in range(-K, K + 1) for j in range(-K, K + 1) if (i or j) and all(abs(np.median(u[0]) + i * D) < Lm and abs(np.median(u[1]) + j * D) < Lm for u in U)]; ct = np.array([summed(O, U, o)[0] for o in sh])
        # second control: each night shifted on its own (nights share no light), so there are many more independent sets
        rg = np.random.default_rng(6); c2 = []
        while len(c2) < 1000:
            Us = []
            for m, (e, q), l in zip(O, U, el):
                for _ in range(200):
                    o = rg.uniform(-Lm, Lm, 2)
                    if np.hypot(*o) > 2 * l[0] + 10 and abs(np.median(e) + o[0]) < Lm and abs(np.median(q) + o[1]) < Lm: break
                Us.append((e[::4] + o[0], q[::4] + o[1]))
            c2.append(summed(O, Us)[0])
        c2 = np.array(c2); s4 = summed(O, [(e[::4], q[::4]) for e, q in U])[0]
        per = []
        for m, (e, q), l in zip(O, U, el):
            i, j = [int(round((v[k] - m['X'][0, 0]) / m['step'])) for v in (e, q)]; z = m['zm'][j, i] if 0 <= i < len(m['zm']) and 0 <= j < len(m['zm']) else -9; b = dict(utc=m['utc'], archive=m['archive'], region=[round(float(v), 1) for v in l[:2]], sn_on_best_orbit=None if z < -8 else round(float(z), 1), expected_sn=round(5 * 10 ** (.4 * (m['depth5'] - c['G'])), 1)); per.append(b)
        w = np.array([10 ** (.4 * (m['depth5'] - 22)) for m in O]); R.append(dict(night=n['utc'], archive=n['archive'], ra=g['ra'], dec=g['dec'], sn=c['sn'], G=c['G'], ref_sn=c['ref_sn'], best_sum=round(s, 2), expected_sum=round(float(np.sqrt(((5 * 10 ** (.4 * (np.array([m['depth5'] for m in O]) - c['G']))) ** 2).sum())), 1), shifted_places=len(ct), shifted_as_good=int((ct >= s).sum()), nights_shifted_apart=dict(sets=1000, same_reading_here=round(s4, 2), as_good=int((c2 >= s4).sum()), median=round(float(np.median(c2)), 2), p99=round(float(np.percentile(c2, 99)), 2), max=round(float(c2.max()), 2)), shifted_median=round(float(np.median(ct)), 2) if len(ct) else None, shifted_max=round(float(ct.max()), 2) if len(ct) else None, nights=per, orbit={q: [round(float(v), 2) for v in np.percentile(C.tess_form(V)['el'][q], [2.5, 50, 97.5])] for q in ('a', 'e', 'i', 'r')}))
dump(out(nm) / 'onehit.json', dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), note=__doc__, spots=R)); print(json.dumps(R, indent=0, default=float))
