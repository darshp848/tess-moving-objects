"""How much light of a faint mover does the star subtraction take away? Stars of TESS brightness + 0.7 mag go into the raw image, everything is subtracted again, and the difference to the run without them is measured. python lossub.py C6 C53 C72"""
import sys, os, json, numpy as np, glist, gprep; from scipy.ndimage import shift
S = os.environ['S'] + '/g96/'; raw = gprep.sub; out = {}
for no in sys.argv[1:]:
    C = glist.make(no); mag = C.o["V"] - .2 + .7; L = {}; R = []
    for v in json.load(open(f'{S}lists/{no}.json'))['images']: L.setdefault((int(v['t'] - .2), v['name'].split('_2b_')[-1].split('_')[0]), []).append(v)
    k = min((k for k in L if len(L[k]) == 4 and '_2b_' in L[k][0]['name']), key=lambda k: abs(k[0] - C.mjd0))
    def sub(m, a, RD):
        D, hot, M = raw(m, a, RD); g = np.random.default_rng(5); ny, nx = m.d.shape; P = [(x, y) for x, y in zip(g.uniform(20, nx - 21, 150), g.uniform(20, ny - 21, 150))]; add = np.zeros_like(m.d); f0 = 10 ** (-.4 * (mag - m.zp))
        for x, y in P: i, j = int(round(x)), int(round(y)); add[j - 7:j + 8, i - 7:i + 8] += f0 * shift(m.Q, (y - j, x - i), order=3)
        d = m.d; m.d = d + add; D2, hot2, _ = raw(m, a, RD); m.d = d; q = np.nan_to_num(D2 - D); r = []; lost = 0
        for x, y in P:
            i, j = int(round(x)), int(round(y)); K = shift(m.Q, (y - j, x - i), order=3); w = np.s_[j - 7:j + 8, i - 7:i + 8]
            if hot[j, i] or not np.isfinite(D[j, i]): lost += 1; continue
            ok = ~(hot2[w]) & np.isfinite(D[w]); r.append((q[w] * K * ok).sum() / (add[w] * K * ok).sum())
        R.append((float(np.median(r)), float(np.percentile(r, 5)), lost / len(P), float((hot2 & ~hot).mean()))); return D, hot, M
    gprep.sub = sub; d = S + 'cut/tmp'; os.makedirs(d, exist_ok=True); gprep.night(no, L[k], C, d, print); out[no] = dict(night=k[0], field=k[1], G=round(mag, 2), images=[dict(share_left=round(a, 3), worst_5_percent=round(b, 3), under_star_mask=round(c, 3), mask_grows_by=round(e, 4)) for a, b, c, e in R]); print(no, out[no], flush=True)
json.dump(out, open(S + 'lossub.json', 'w'))
