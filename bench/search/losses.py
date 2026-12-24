"""Where the S/N goes: raw S/N of each fake along its true path (interpolated, whole-chip cubes), against each program's own raw S/N.
usage: losses.py NAME"""
import sys, json, numpy as np
sys.path[:0] = ['/opt/b/ours', '/home/user/tess-moving-objects/bench/search']
import compare as C
from search import stack, clean
from search.clib import direct


def main(name):
    R = C.region(name); I = json.load(open(f'/opt/b/data/{name}/fakes.json'))['fakes']; F = stack.Field(f'/opt/b/ours/data/{name}', 'slow', '_inj'); T = len(F.t); L = C.ours(name, R)['fwd']; true = []
    for o in I:
        p = np.array(o['path']); a, b = direct(F.N, F.D, np.interp(F.t, p[:, 0], p[:, 1])[None], np.interp(F.t, p[:, 0], p[:, 2])[None], np.zeros(T, 'i4'), 1, clean.UN, clean.UD); true.append(float(a.sum() / np.sqrt(b.sum())))
    true = np.array(true); V = np.array([o['V'] for o in I]); out = dict(true_median={str(v): round(float(np.median(true[V == v])), 2) for v in C.VS})
    o = C.found(I, [dict(h, z=h['z'] * h['u']) for h in L]); out['noise_unit_median'] = round(float(np.median([h['u'] for h in L])), 3); S = dict(ours=o)
    for m in ('corr', 'corrnosg', 'corrfine', 'straight'):
        q = C.kb(name, R, 'clean', m)
        if 'fwd' in q: S['kbmod_' + m] = C.found(I, q['fwd'])
    for k, z in S.items(): out[k] = {str(v): round(float(np.median(z[(V == v) & (z > 0)] / true[(V == v) & (z > 0)])), 3) if ((V == v) & (z > 0)).sum() > 4 else None for v in C.VS}
    json.dump(out, open(f'/opt/b/search/{name}/losses.json', 'w'), indent=1); return out


if __name__ == '__main__': print(json.dumps(main(sys.argv[1])))
