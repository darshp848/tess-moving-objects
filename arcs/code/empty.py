"""Rule 3: S/N within 1 arcsec of each accepted place on other nights. usage: empty.py OBJ W pick | measure
pick: chooses up to 3 images on 3 other nights per place (deepest for the object's colors), writes $W/ctrl_OBJ.json; measure: runs m1 on them (after prep) and tests every place."""
import json, sys, os, subprocess, numpy as np; o, W, what = sys.argv[1:4]; os.environ['W'] = W; import pred, m1, pickle
from cand import M; from concurrent.futures import ThreadPoolExecutor
D = json.load(open(f'/tmp/w/q/places_{o}.json')); P = {p['image']: p for p in json.load(open(pred.R / 'positions.json'))[o]['positions']}; DEP = dict(g=(24.0, 90), r=(23.6, 90), i=(23.2, 90), z=(22.5, 90)); F = f'{W}ctrl_{o}.json'
EF = pred.R / f'work/{o}_empty.json'; DONE = json.load(open(EF)) if EF.exists() else []; good = {}
for q in DONE:
    if q.get('place') and (q['would_be'] or 0) >= 5: good.setdefault(q['place'], set()).add(q['night'])
tried = {(q.get('place'), q['image']) for q in DONE}
if what == 'pick':
    C = {};

    for k, d in D.items():
        L = []
        if len(good.get(k, ())) >= 2: continue
        for q in d['others']:
            b = q['filt'][0]
            if (k, q['id']) in tried: continue
            if abs(q['mjd'] - d['mjd']) < .6 or b not in DEP or q['id'].split('-')[0] not in ('decam', 'mosaic') or not (40 < q['x'] < 2006 and 40 < q['y'] < 4050): continue
            L.append((DEP[b][0] + 1.25 * np.log10(max(q['exptime'], 1) / DEP[b][1]) - M[o].get(b, 22) + (.8 if q['id'] in C else 0), q))
        L.sort(key=lambda t: -t[0]); n = set()
        for s, q in L:
            if int(q['mjd'] + .2) in n: continue
            n.add(int(q['mjd'] + .2)); C.setdefault(q['id'], []).append(k)
            if len(n) == 3: break
    json.dump(C, open(F, 'w')); jobs = {}
    for i, ks in C.items(): jobs.setdefault('%.4f:%.4f' % tuple(np.mean([D[k]['place'] for k in ks], 0)), []).append(i)
    print(len(C), 'images', jobs); [subprocess.run(['python3', 'prep.py', 'CTRL:' + a, *i]) for a, i in jobs.items()]
else:
    m1.VIEW = json.load(open(W + 'view.json')); C = json.load(open(F)); m1.BOK = {k: v['id'] for k, v in m1.VIEW.items() if not v.get('cfht')}; import __main__; __main__.PSF = m1.PSF
    def one(i):
        out = []
        try:
            f = m1.prepare(i); S = f['st']; f['t'] = t = m1.tie(S[:, 0], S[:, 1], S[:, 2], S[:, 3], S[:, 4], f['orders'], *np.median(S[:, :2], 0)); z = m1.zeropoint(f, t)
            for k, d in D.items():
                if abs(f['mid'].mjd - d['mjd']) < .6: continue
                e = m1.empty(f, *d['place'])
                if e['on_chip'] and e['edge'] > 8:
                    b = m1.VIEW[i]['band'][0]; col = M[o].get(b, 22) - M[o].get(P[k]['band'][0], 22); zp = z and z.get('zp'); w = 10 ** (-.4 * ((P[k]['mag'] or 0) + col - zp)) / e['sd'] if zp and P[k]['mag'] else None; out.append(dict(place=k, image=i, night=str(f['start'])[:10], band=b, sn_max=round(e['sn_max'], 1), would_be=w and round(w, 1)))
        except Exception as ex: out.append(dict(image=i, error=repr(ex)[:100]))
        return out
    import multiprocessing as mp
    with mp.get_context('fork').Pool(3) as p: R = [q for r in p.imap_unordered(one, C) for q in r]
    R = [q for q in DONE if (q.get('place'), q['image']) not in {(a.get('place'), a['image']) for a in R}] + R
    json.dump(R, open(pred.R / f'work/{o}_empty.json', 'w'), indent=0)
    for k in D: print(k, [(q['night'], q['band'], q['sn_max'], 'would be', q['would_be']) for q in R if q.get('place') == k])
    print([q for q in R if 'error' in q])
