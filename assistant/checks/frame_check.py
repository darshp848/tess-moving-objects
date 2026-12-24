"""Small check (numpy only, seconds): how far apart are two paths built from the same hit parameters (delta, va, vb),
once in the tile's own frame as search/stack.py does, once in a frame centred on the hit as tools/c/from_peak.py does?
Tangent-plane sky centred at RA 77, Dec given on the command line, 21 arcsec pixels, circular 1 au observer. Follows geom.Tile."""
import sys
import numpy as np
PX = np.radians(21 / 3600); GM = 0.01720209895 ** 2
dec0 = float(sys.argv[1])


def vec(r, d): r, d = np.radians(r), np.radians(d); return np.array([np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)])


def frame(n): ra = np.arctan2(n[1], n[0]); e = np.array([-np.sin(ra), np.cos(ra), 0]); return e, np.cross(n, e)


n0 = vec(77, dec0); e0, q0 = frame(n0)
to_px = lambda v: np.stack([-(v @ e0) / (v @ n0), (v @ q0) / (v @ n0)], -1) / PX          # detector pixels about the field centre
to_n = lambda x, y: (lambda v: v / np.linalg.norm(v))(n0 - x * PX * e0 + y * PX * q0)
t = np.arange(-13, 13.01, .25); eps = np.radians(23.44)
a = np.radians(80) + t * 2 * np.pi / 365.25; R = np.stack([np.cos(a), np.sin(a) * np.cos(eps), np.sin(a) * np.sin(eps)], -1); R0 = R[len(t) // 2]


def path(cx, cy, d, va, vb):
    n = to_n(cx, cy); e, q = frame(n); X0 = R0 + d * n; V = va * e + vb * q; acc = -GM * X0 / np.linalg.norm(X0) ** 3
    X = X0 + t[:, None] * V + .5 * t[:, None] ** 2 * acc
    return to_px(X - R) - [cx, cy]


print(f'Dec {dec0}: distance, hit offset from tile centre, path length px, largest difference px (arcsec)')
for d in (5.7, 10., 20.):
    v = .8 * np.sqrt(GM / d); worst = []
    for cx, cy in ((0, 0), (700, 700), (-700, 500)):
        for dx, dy in ((60, 60), (120, 0), (0, 120), (120, 120), (-120, 120)):
            A = path(cx, cy, d, v, .1 * v); B = path(cx + dx, cy + dy, d, v, .1 * v)
            worst.append((np.hypot(*(A - B).T).max(), dx, dy, np.hypot(*(A[-1] - A[0]))))
    w = max(worst); m = np.median([k[0] for k in worst]); print(f'  {d:4.1f} au  worst at ({w[1]}, {w[2]})  path {w[3]:.0f}  worst {w[0]:.2f} px ({w[0]*21:.0f} arcsec), median {m:.2f} px ({m*21:.0f} arcsec)')
