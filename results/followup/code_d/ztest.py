"""Rule 4, test A: ZTF S/N on the orbits from TESS + DECam. The bundle (moved by at most 1.5") against 300 shifted places."""
import sys, json, pickle, time
sys.path.insert(0, '/home/user/tess-moving-objects/results/followup/code_d')
from zdeep import *


def bundle(D, S2, n, seed):
    C = f.Cloud(S2, n, -60, 60, seed=seed, h=2.); E, N = zip(*[f.offsets(C.at(r['t'], 'ztf'), r['ra'], r['dec']) for r in D.ok]); return np.array(E).T.astype('f4'), np.array(N).T.astype('f4')


def main():
    T0 = time.time(); h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); S2 = pickle.load(open(D0 / 'orbit2.pkl', 'rb'))[1]; rows = [r for r in json.load(open(D0 / 'archives.json'))['ztf'] if r['maglim'] > 19.5]; D = Deep(S, rows, D0 / 'target' / 'deep'); E, N = bundle(D, S2, 20000, 1); al = np.arange(len(D.ok)); of = [(x * .75, y * .75) for x in range(-2, 3) for y in range(-2, 3) if x * x + y * y <= 4]
    def best(cx, cy, use):
        b = (-9,)
        for o in of: s = score(D.psi, D.phi, D.org, D.st, D.wd, D.ht, use, E, N, cx + o[0], cy + o[1]); k = int(s.argmax()); b = max(b, (float(s[k]), k, o))
        return b
    rng = np.random.default_rng(12); sh = []
    while len(sh) < 300:
        o = rng.uniform(-200, 200, 2)
        if 15 < np.hypot(*o) < 200: sh.append(o)
    out = {}
    for nm, use in (('all', al), ('within 17 d', al[np.abs(D.day) <= 17]), ('days 17 to 45, both sides', al[np.abs(D.day) > 17])):
        v, k, o = best(0., 0., use); c = np.array([best(*s, use)[0] for s in sh]); x, y = E[k] + o[0], N[k] + o[1]; tot = np.zeros(2); per = []
        for i in use:
            ix, iy = int(round(x[i] - D.org[i, 0])), int(round(y[i] - D.org[i, 1])); q = D.st[i] + iy * D.wd[i] + ix; a, b = float(D.psi[q]), float(D.phi[q]); tot += (a, b); per.append((D.ok[i]['image'][4:18], D.ok[i]['filt'], round(D.day[i], 1), round(a / max(b, 1e-9)**.5, 1), b))
        w = sum(p[-1] for p in per); g = lambda s: [p for p in per if s(p)]; out[nm] = dict(images=len(use), sn=round(v, 2), offset=o, shifted_median=round(float(np.median(c)), 2), shifted_max=round(float(c.max()), 2), p=round(float((1 + (c >= v).sum()) / 301), 4), r_mag=round(float(25 - 2.5 * np.log10(max(tot[0] / tot[1], 1e-6))), 2), positive_share=round(float(np.mean([p[3] > 0 for p in per])), 2), largest_weight=round(max(p[-1] for p in per) / w, 3)); print(nm, out[nm], round(time.time() - T0), 's', flush=True)
        if nm == 'all': out['per_image'] = [(*p[:4], round(p[4] / w, 3)) for p in per]; out['best_elements'] = {}; print(out['per_image'])
    json.dump(out, open(D0 / 'ztest.json', 'w'), indent=1, default=float)


if __name__ == '__main__': main()
