"""Test of the join on catalogued asteroids that cross the gap (cleaned WITHOUT the asteroid mask, tag _nm).
For each: S/N map around the catalogued path on each chip separately -> offset of the light and S/N.  python -m gap.jointest SECTOR CAM A B"""
import json, sys, numpy as np
from pathlib import Path
from scipy.optimize import minimize
from . import clean, mosaic as M
from .run import OUT
from search import clean as C, stack
from search.load import get_wcs
from search.clib import direct


def main(sec, cam, a, b, tag='_nm'):
    D = [M.ROOT / f's{sec:04}_{cam}_{k}' for k in (a, b)]; o = M.ROOT / f's{sec:04}_{cam}_{a}{b}'; keep = clean.MASKV
    if not (o / f'N_fast{tag}.npy').exists():
        clean.asteroids = lambda m: []
        for d in D: clean.run(d, tag=tag)
        M.run(sec, cam, a, b, tag); [(d / f'{q}{tag}.npy').unlink() for d in D for q in 'nd']
    F = stack.Field(o, 'fast', tag); mb = json.load(open(D[1] / 'meta.json')); wa, wb = get_wcs(F.meta), get_wcs(mb); K = []
    ka, kb = [{q['desig']: q for q in json.load(open(M.ROOT.parent.parent / 'known' / f's{sec:04}_c{cam}_ccd{k}.json')) if len(q.get('track', [])) > 3} for k in (a, b)]
    g = np.arange(-4, 4.01, .5); gx, gy = [q.ravel() for q in np.meshgrid(g, g)]; out = []
    for n in sorted(set(ka) & set(kb), key=lambda n: ka[n]['V']):
        o1, o2 = ka[n], kb[n]
        if not 15.5 < o1['V'] < 20: continue
        A, B = np.array(o1['track']), np.array(o2['track']); px, py = [np.interp(F.t, A[:, 0], A[:, k], np.nan, np.nan) for k in (1, 2)]; pa = np.c_[px - M.OX, py]
        q = np.c_[[np.interp(F.t, B[:, 0], B[:, k], np.nan, np.nan) for k in (1, 2)]].T; ok = np.isfinite(q[:, 0]); pb = np.full_like(q, np.nan); pb[ok] = wa.all_world2pix(wb.all_pix2world(q[ok], 0), 0, quiet=True)
        r = dict(name=o1['name'], V=o1['V'], rate=o1['rate_px_day'])
        for w, p, lo, hi in (('A', pa, 262, 762), ('B', pb, 892, 1390)):
            k = (p[:, 0] > lo) & (p[:, 0] < hi) & (p[:, 1] > 6) & (p[:, 1] < 2041); r['n' + w] = int(k.sum())
            if k.sum() < 60: break
            P = np.where(k[:, None], np.nan_to_num(p), -99); x = np.where(k, P[:, 0] + gx[:, None], -99); y = np.where(k, P[:, 1] + gy[:, None], -99); s, v = direct(F.N, F.D, x, y, F.g, 8, C.UN, C.UD); z = (s.sum(1) / np.sqrt(np.maximum(v.sum(1), 1))).reshape(len(g), -1)
            j, i = np.unravel_index(z.argmax(), z.shape)
            if 0 < i < len(g) - 1 and 0 < j < len(g) - 1:
                pk = lambda q: .5 * (q[0] - q[2]) / (q[0] - 2 * q[1] + q[2]); r.update({'dx' + w: round(float(g[i] + .5 * pk(z[j, i - 1:i + 2])), 2), 'dy' + w: round(float(g[j] + .5 * pk(z[j - 1:j + 2, i])), 2)})
            r['sn' + w] = round(float(z[len(g) // 2, len(g) // 2]), 1)
        else: out.append(r)
        if len(out) >= 60: break
    for r in out[:12]: print(r)
    G = [r for r in out if min(r['snA'], r['snB']) > 10 and 'dxA' in r and 'dxB' in r]; med = {k: [round(float(np.median([r[k] for r in G])), 2), round(float(1.48 * np.median(np.abs(np.array([r[k] for r in G]) - np.median([r[k] for r in G])))), 2)] for k in ('dxA', 'dyA', 'dxB', 'dyB')}
    print(len(out), 'asteroids cross,', len(G), 'with S/N over 10 on both chips; median offset and scatter (px):', med); json.dump(dict(n=len(out), used=len(G), offsets=med, rows=out), open(OUT / f's{sec:04}_{cam}_{a}{b}_jointest.json', 'w'))


if __name__ == '__main__': main(*map(int, sys.argv[1:5]))
