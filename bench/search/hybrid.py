"""Which part makes the difference? KBMOD's lists, taken as they are, then given (tile) one noise factor per 256 px tile, which any user could
work into the variance, (u) our noise unit, which also depends on speed, (uc) also our segment
cuts, (ucl) also our local S/N. usage: hybrid.py NAME MODE   (ours-venv, TESS_FAST=1). Explains only; it is not the comparison of the rules."""
import sys, json, numpy as np
sys.path[:0] = ['/opt/b/ours', '/home/user/tess-moving-objects/bench/search']
from scipy.interpolate import CubicSpline
import compare as C
from search import stack, clean, fast, vet, cuts, geom
from search.clib import direct


def add(F, P, H, step):
    out = []; ts = np.linspace(F.t[0], F.t[-1], 9); sp = np.linspace(*F.cfg['rate'], 5); R = vet.R; o = np.ones((2 * R + 1,) * 2, bool); o[R - 4:R + 5, R - 4:R + 5] = False
    for h in H:
        k = f"{int(np.clip(h['x'], 0, 2047)) // 256 * 256}_{int(np.clip(h['y'], 0, 2047)) // 256 * 256}"; u = float(np.mean(P[k]['sd'])) if step == 'tile' else float(np.interp(np.hypot(h['vx'], h['vy']), sp, P[k]['sd'])); q = CubicSpline(ts, np.array(h['p9']))(F.t); g = dict(h, z=h['z'] / u)
        if step not in ('u', 'tile'):
            a, b = direct(F.N, F.D, q[None, :, 0], q[None, :, 1], F.g, 8, clean.UN, clean.UD); g.update(seg=(a[0] / np.sqrt(np.maximum(b[0], 1e-3)) / u).tolist(), segd=b[0].tolist())
            if not cuts.good(g, mode='slow'): continue
        if step == 'ucl' and g['z'] >= 5:
            N, D = fast.stamps(F, q, R, len(F.t)); S = vet.comb(N, D, slice(None))[o]; f = max(1.4826 * np.median(abs(S - np.median(S))) / u, .8 * S.std() / u); g['z'] /= max(1., f / 1.15)
        out.append(g)
    return out


def main(name, mode):
    R = C.region(name); d = f'/opt/b/ours/data/{name}'; q = C.kb(name, R, 'clean', mode); I = json.load(open(f'/opt/b/data/{name}/fakes.json'))['fakes']; V = np.array([o['V'] for o in I]); out = {}; O = C.ours(name, R); zo = C.found(I, O['fwd']); s = V >= 21
    Ff, Fr = stack.Field(d, 'slow', '_inj'), stack.Field(d, 'slow', ''); Pf, Pr = [json.load(open(f'{d}/peaks_slow{t}.json')) for t in ('_inj_fwd', '_rev')]
    for step in ('tile', 'u', 'uc', 'ucl'):
        f, r = add(Ff, Pf, q['fwd'], step), add(Fr, Pr, q['rev'], step); z = C.found(I, f); out[step] = {}
        for n in (0, 1, 2, 5): t = C.limit(r, n); out[step][str(n)] = dict(limit=round(t, 2), **C.table(I, z, t), ours_minus_this=C.boot(zo[s] >= C.limit(O['rev'], n), z[s] >= t))
    json.dump(out, open(f'/opt/b/search/{name}/hybrid_{mode}.json', 'w'), indent=1); return out


if __name__ == '__main__':
    for k, v in main(*sys.argv[1:3]).items(): print(k, json.dumps(v))
