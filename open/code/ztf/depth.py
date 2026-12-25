"""Expected S/N of a sum, from the noise of the cutouts alone (no search): python depth.py C27 ..."""
import sys, os, json, math, glob, numpy as np, zsum
S = os.environ['S'] + '/ztf/'; T = {q['no']: q['V'] for q in json.load(open(os.environ['S'] + '/work/tracks.json'))}
for no in sys.argv[1:]:
    L = json.load(open(f'{S}cut/{no}/list.json')); w = []; V = T[no]
    for r in L:
        f = f"{S}cut/{no}/{r['name']}.npz"
        if os.path.exists(f):
            m = zsum.maps(f, r, None, V - .2)
            if not isinstance(m, str): h = m[1].shape[0] // 2; w.append(float(m[1][h - 60:h + 61, h - 60:h + 61].mean()))
    W = np.array(w); fr = np.ones(len(W))
    for _ in range(20): x = W * fr; fr = np.minimum(1, fr * np.minimum(1, .15 * x.sum() / x))
    o = dict(no=no, images=len(W), V=round(V, 2), expected_sn=round(10**(-.4 * (V - .2 - 25)) * math.sqrt((W * fr).sum()), 1)); json.dump(o, open(f'{S}res/depth_{no}.json', 'w')); print(o, flush=True)
