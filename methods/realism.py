"""S/N on the true track when the source is not what the matched filter expects. Same 1500 orbits (V 21.0) every time.
python -m methods.realism DIR"""
import search, json, shutil, sys, numpy as np
from pathlib import Path
from methods import clean2
from methods.bench import only


def rot(A):
    def f(t, o):
        r = np.random.default_rng(int(o['x'] * 1000)); P = r.uniform(5, 16) / 24; a = 10 ** (-.4 * A / 2 * np.sin(4 * np.pi * t / P + r.uniform(0, 6.28))); return a / a.mean()
    return f


if __name__ == '__main__':
    d = Path(sys.argv[1]); L = json.load(open(d / 'inj_t.json')); keep = {}
    for name, k in (('normal', {}), ('width 0.85', dict(width=.85)), ('width 1.15', dict(width=1.15)), ('width 1.3', dict(width=1.3)), ('rotation 0.3 mag', dict(amp=rot(.3))), ('rotation 0.8 mag', dict(amp=rot(.8)))):
        shutil.copyfile(d / 'cube.npy', d / 'cube_t.npy'); only(d, L, 'cube_t.npy', **k); keep[name] = clean2.test(d, [(name, {})])[name]
    B = keep['normal']
    for n, A in keep.items():
        g = (A[:, 2] > 0) & (B[:, 2] > 0); x = A[g, 1] / B[g, 1]; bs = np.random.default_rng(0); print(f'{n:18s} S/N ratio to normal: median {np.median(x):.3f} +- {np.std([np.median(bs.choice(x, len(x))) for _ in range(200)]):.3f}   = {2.5*np.log10(np.median(x)):+.2f} mag')
