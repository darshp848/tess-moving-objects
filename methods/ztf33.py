"""Test 33. python -m methods.ztf33 NAME DIR MODE X Y"""
import search, json, os, pickle, sys, numpy as np
os.environ['PERNIGHT'] = '4'
from methods import ztf1
from search import followup as f, orbit, stack
if __name__ == '__main__':
    name, d, mode, x, y = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]); key = f"{name}_{d.split('/')[-1]}"; p = ztf1.W / f'{key}_post.pkl'
    if not p.exists():
        F = stack.Field(d, mode); H = [h for v in json.load(open(f'{d}/peaks_{mode}_fwd.json')).values() for h in v['hits']] if os.path.exists(f'{d}/peaks_{mode}_fwd.json') else json.load(open(sys.argv[6]))['peaks']['fwd']; h = max((h for h in H if np.hypot(h['x'] - x, h['y'] - y) < 6), key=lambda h: h['z']); pickle.dump((h, orbit.posterior(F, h, log=lambda *a, **k: None)), open(p, 'wb'))
    h, S = pickle.load(open(p, 'rb')); C = f.Cloud(S, 1500, -60, 60, seed=3, h=4.)
    for days in (32, 14):
        try: ok, psi, phi, pad = ztf1.images(f'{key}_{days}', C, days=days); break
        except SystemExit: print(key, 'region too large at', days, flush=True)
    else: raise SystemExit
    R, D = ztf1.truth(name, [r['t'] for r in ok]); mid = np.array([(r['ra'], r['dec']) for r in ok]); tru = ((R - mid[:, 0]) * np.cos(np.radians(mid[:, 1])) * 3600, (D - mid[:, 1]) * 3600); r = ztf1.run(ok, psi, phi, pad, np.arange(len(ok)), 4., tru); H = psi.shape[1] // 2; best = (-9, 0)
    for dx in range(-1, 2):
        for dy in range(-1, 2):
            i = np.arange(len(ok)); X = np.rint(tru[0]).astype(int) + H + dx; Y = np.rint(tru[1]).astype(int) + H + dy; g = (X > 0) & (X < 2 * H) & (Y > 0) & (Y < 2 * H); a, b = psi[i[g], Y[g], X[g]].sum(), phi[i[g], Y[g], X[g]].sum(); best = max(best, (a / np.sqrt(max(b, 1e-9)), 25 - 2.5 * np.log10(max(a / max(b, 1e-9), 1e-9))))
    r.update(days=days, nights=len({int(q['mjd']) for q in ok}), sn_at_jpl=round(float(best[0]), 1), r_at_jpl=round(float(best[1]), 2), z=round(h['z'], 1), right=bool(r['p'] < .01 and r['miss'] < 3)); print('RESULT', key, json.dumps(r), flush=True)
