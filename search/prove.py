"""Proof that the compiled two-level stack equals a direct sum, per tile block.  python -m search.prove DIR"""
import sys, numpy as np
from . import geom, clean, stack
from .clib import L


def main(d, x0=1024, y0=1280, side=64):
    L.omp_set_num_threads(1); stack.SIDE = side; stack.FLOORS = dict(fast=.01, slow=.01); F = stack.Field(d, 'fast'); T = F.tile(x0, y0); par, _ = geom.tracks(T, F.cfg); bad = 0
    for sign in (1, -1):
        m, sd, _, b = stack.noise(F, T, par, sign, x0, y0, 0., 1600, 5); dmin = float(.25 * np.percentile(b.sum(1), 90)); wt = np.ascontiguousarray(1 / sd(np.hypot(par[:, 3], par[:, 4])), 'f4')
        best, idx, _ = stack.stack(F, x0, y0, par, T, sign, dmin, wt); p = stack.plan(F, T, par, sign); k = np.arange(len(F.t)); s = np.searchsorted(F.tb, k, 'right') - 1; r = np.random.default_rng(1)
        for px, py in [(0, 0), (side - 1, side - 1), (31, 7), (32, 8), *r.integers(0, side, (4, 2))]:
            z = np.empty(len(par))
            for a in range(0, len(par), 2000):
                j = np.arange(a, min(a + 2000, len(par))); e = p['e2'][j][:, s]; q = p['ds'][p['dsoff'][e] + k - F.tb[s]]; X = x0 + px + p['ex'][j][:, s, 0] + q[..., 0]; Y = y0 + py + p['ex'][j][:, s, 1] + q[..., 1]
                ok = (X >= 0) & (X < 2048) & (Y >= 0) & (Y < 2048); K = np.broadcast_to(k, X.shape); X, Y = X.clip(0, 2047), Y.clip(0, 2047)
                n = (F.N[K, Y, X].astype('i8') * ok).sum(1); w = (F.D[K, Y, X].astype('i8') * ok).sum(1); z[j] = np.where(w >= dmin * clean.UD, n * np.sqrt(clean.UD) / clean.UN / np.sqrt(np.maximum(w, 1)) * wt[j], -99)
            g = z.max(); same = abs(g - best[py, px]) < 2e-3 * max(1, abs(g)); bad += not same; print(sign, (int(px), int(py)), 'direct', round(g, 4), int(z.argmax()), 'two-level', round(float(best[py, px]), 4), int(idx[py, px]), 'ok' if same else 'MISMATCH', flush=True)
    print('mismatches', bad, 'of 16; each compares', len(par), 'tracks'); return bad


if __name__ == '__main__': sys.exit(main(sys.argv[1]) > 0)
