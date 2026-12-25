"""Best sum of light over all measured nights along any orbit of the TESS cloud, against sets in which every night is shifted on its own.
    python survey-p/follow/sumtest.py P5 [G96]        with G96: Mt Lemmon nights only
Support only. Nights share no light, so shifting them apart gives many independent sets. S/N per night cut at 8, best within 1.5 arcsec."""
import sys, pickle
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
nm = sys.argv[1]; only = sys.argv[2:3]; P = json.load(open(out(nm) / 'cloud.json')); M = []
for f in sorted((fi.W / 'nights').glob(f'{nm}_0_0_*')):
    n = pickle.load(open(f, 'rb'))
    if isinstance(n, dict) and (not only or n['archive'] in only): n['zm'] = maximum_filter(np.nan_to_num(np.clip(n['z'], -9, 8), nan=-9.), 5); n.pop('f'); n.pop('e'); M.append(n)
C = cloud_of(P, n=20000, seed=5); r, d, E, N = C.places([n['jd'] for n in M], [n['archive'] for n in M]); U = [(E[:, i] + wrap(r[i] - n['ra']) * np.cos(np.radians(n['dec'])) * 3600, N[:, i] + (d[i] - n['dec']) * 3600) for i, n in enumerate(M)]; s, k = summed(M, U); rg = np.random.default_rng(9); ct = []; el = [ellipse(*u)[0] for u in U]; Lm = HALF - 30
while len(ct) < 300:
    Us = []
    for (e, q), a in zip(U, el):
        for _ in range(500):
            o = rg.uniform(-Lm, Lm, 2)
            if np.hypot(*o) > min(2 * a + 5, .75 * Lm) and np.abs(o).max() < Lm - min(a, 100): break
        Us.append((e + o[0], q + o[1]))
    ct.append(summed(M, Us)[0])
ct = np.array(ct); el_ = C.tess_form(P['V'])['el']; per = [dict(utc=n['utc'], archive=n['archive'], depth5=n['depth5'], E=round(float(e[k]), 1), N=round(float(q[k]), 1), sn=round(float(n['zm'][tuple(int(np.clip(round((v[k] - n['X'][0, 0]) / n['step']), 0, len(n['zm']) - 1)) for v in (q, e))]), 1)) for n, (e, q) in zip(M, U)]
R = dict(when=time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()), signal=nm, nights=len(M), best_sum=round(s, 2), expected_sum={str(g): round(float(np.sqrt(sum((5 * 10 ** (.4 * (n['depth5'] - g))) ** 2 for n in M))), 1) for g in (21.9, 22.2, 22.5, 22.8)}, sets=len(ct), as_good=int((ct >= s).sum()), median=round(float(np.median(ct)), 2), p99=round(float(np.percentile(ct, 99)), 2), max=round(float(ct.max()), 2), best_orbit={q: round(float(el_[q][k]), 2) for q in ('a', 'e', 'i', 'r')}, per_night=per)
dump(out(nm) / f"sumtest{'_' + only[0] if only else ''}.json", R); print(json.dumps(R, default=float))
