"""Orbit refitted with one choice changed at a time. python sens.py OUT.json"""
import json, sys, numpy as np, eph, fit
R = '../../results/archive/'; OUT = {}
def obs(nm, floor=.02): return [dict(jd=p['jd_mid'], ra=p['ra'], dec=p['dec'], se=float(np.hypot(p['sig'][0], floor)), sn=float(np.hypot(p['sig'][1], floor)), site=p['site'], tag=p['image']) for p in json.load(open(R + nm + '_positions.json')) if p.get('use', True)]
def tel(o): return {'645': 'SDSS', 'F51': 'Pan-STARRS', 'W84': 'DECam', 'I41': 'ZTF'}[o['site']]
def run(nm, start, prior, thr):
    o0 = json.load(open(R + prior)); s, C0, t0 = np.array(o0['state']), np.array(o0['cov']), o0['epoch']; s1 = json.load(open(R + start))['state']; iC = np.linalg.inv(C0); A = obs(nm); T = {}
    cases = [('all', A, iC)] + [(f'without {t}' + (' (nights and the ZTF start orbit)' if t == 'ZTF' else ''), [x for x in A if tel(x) != t], None if t == 'ZTF' else iC) for t in sorted({tel(x) for x in A})] + [('without the ZTF start orbit', A, None), ('without the threshold nights', [x for x in A if not any(k in x['tag'] for k in thr)], iC), ('no error floor', obs(nm, 0.), iC), ('errors 2 times larger', [dict(x, se=2 * x['se'], sn=2 * x['sn']) for x in A], iC)] + [(f'{t} times 7 s later', [dict(x, jd=x['jd'] + (7 / 86400 if tel(x) == t else 0)) for x in A], iC) for t in sorted({tel(x) for x in A})] + [(f'{t} places moved 0.1" east', [dict(x, ra=x['ra'] + (.1 / 3600 / np.cos(np.radians(x['dec'])) if tel(x) == t else 0)) for x in A], iC) for t in sorted({tel(x) for x in A})]
    base = None
    for n, a, q in cases:
        try: S, C, c2, r = fit.fit(s1, t0, a, prior=None if q is None else (s, q), it=8)
        except np.linalg.LinAlgError: print(n, 'no fit'); continue
        e = eph.elements(S, t0); E = [eph.elements(x, t0) for x in fit.draw(S, C, 200)]; v = {k: (float(e[k]), float(np.std([x[k] for x in E]))) for k in ('a', 'e', 'i', 'q', 'r')}; base = base or v; T[n] = dict(n_nights=len(a), chi2=c2, numbers=2 * len(a), elements=v, shift_sigma_a=(v['a'][0] - base['a'][0]) / base['a'][1]); print(f"{nm} | {n} | {len(a)} | {c2:.1f} / {2 * len(a)} | {v['a'][0]:.4f} ± {v['a'][1]:.4f} | {v['e'][0]:.5f} ± {v['e'][1]:.5f} | {v['i'][0]:.4f} | {v['q'][0]:.3f} | {v['r'][0]:.3f} | {T[n]['shift_sigma_a']:+.1f}", flush=True)
    OUT[nm] = T
run('s17', 's17_orbit8.json', 's17_orbit0.json', ['55764', '55839', '56468']); run('p4', 'peak4_orbit3.json', 'peak4_orbit.json', ['56292', '56293']); json.dump(OUT, open(sys.argv[1], 'w'), indent=0)
