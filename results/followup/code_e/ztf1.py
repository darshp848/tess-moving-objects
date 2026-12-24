import sys,time; from e7 import *
S_ = sys.argv[1:]
for nm in S_:
    o = Path(W + 'run/' + nm); h, S = pickle.load(open(o / 'orbit.pkl', 'rb')); C = f.Cloud(S, 1000, -60, 60); t0 = time.time()
    if not (o / 'list.json').exists():
        L, bad = f.ztf_list(C, 32); (o / 'list.json').write_text(json.dumps(dict(images=L, no_answer=bad)))
    L = json.load(open(o / 'list.json')); print(nm, 'listed', len(L['images']), 'no answer', L['no_answer'], 'depth quartiles', np.percentile([q['maglim'] for q in L['images']], [0, 25, 50, 75, 100]).round(1), round(time.time() - t0), 's', flush=True)
    D = f.Cloud(S, 8000, -60, 60, seed=3, h=2.); r = dict(rule='see s0007_1_4_rules.txt')
    for w in (32., 16.):
        r[f'{w:.0f}d'] = q = f.ztf_stack(D, [q for q in L['images'] if abs(q['day']) <= w], inject=(21.3, 21.6, 21.9, 22.2, 22.5) if w > 20 else ()); q['when'] = time.ctime(); print(nm, w, json.dumps(q)[:1500], round(time.time() - t0), 's', flush=True); (o / 'ztf.json').write_text(json.dumps(r, indent=1))
