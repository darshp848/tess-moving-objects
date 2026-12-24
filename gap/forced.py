"""S/N along the catalogued path of one object on a joined field (not blind).  python -m gap.forced SECTOR CAM A B 'name part'"""
import json, sys, numpy as np
from . import mosaic as M
from search import clean as C, stack
from search.load import get_wcs
from search.clib import direct


def main(sec, cam, a, b, name):
    o = M.ROOT / f's{sec:04}_{cam}_{a}{b}'; F = stack.Field(o, 'fast'); mb = json.load(open(M.ROOT / f's{sec:04}_{cam}_{b}' / 'meta.json')); wa, wb = get_wcs(F.meta), get_wcs(mb); P = {}
    for k in (a, b):
        z = [z for z in json.load(open(M.ROOT.parent.parent / 'known' / f's{sec:04}_c{cam}_ccd{k}.json')) if name in z['name']]
        if not z: print('not on chip', k); continue
        z = z[0]; A = np.array(z['track']); q = np.c_[[np.interp(F.t, A[:, 0], A[:, j], np.nan, np.nan) for j in (1, 2)]].T; ok = np.isfinite(q[:, 0]); print(z['name'], 'chip', k, 'V', z['V'], 'rate', z['rate_px_day'], 'v', z['vx'], z['vy'], 'bins', ok.sum(), 'x', q[ok][[0, -1]].round(0).tolist())
        if k == a: q = q - [M.OX, 0]
        else: q[ok] = wa.all_world2pix(wb.all_pix2world(q[ok], 0), 0, quiet=True)
        P[k] = np.nan_to_num(q, nan=-99)
    g = np.arange(-4, 4.01, .5); gx, gy = [v.ravel() for v in np.meshgrid(g, g)]; S = {}
    for k, p in P.items():
        on = p[:, 0] > -50; s, v = direct(F.N, F.D, np.where(on, p[:, 0] + gx[:, None], -99), np.where(on, p[:, 1] + gy[:, None], -99), F.g, 8, C.UN, C.UD); S[k] = s.sum(1), v.sum(1)
    for k in [*S, 'both']:
        s, v = S[k] if k != 'both' else [sum(q) for q in zip(*S.values())]; z = s / np.sqrt(np.maximum(v, 1)); i = z.argmax(); print(k, 'S/N at the path %.1f' % z[len(z) // 2], ' best %.1f at offset' % z[i], gx[i], gy[i], 'weight %.0f' % v[len(z) // 2])


if __name__ == '__main__': main(*map(int, sys.argv[1:5]), sys.argv[5])
