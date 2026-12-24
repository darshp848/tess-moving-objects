#!/usr/bin/env python3
"""Check one TESS peak (field, pixel, px/day) in ZTF frames of the same weeks.

python tools/b/peak_check.py SECTOR CAM CCD X Y VX VY BTJD_REF [--days 12 --epos 30 --evel 1.5 --list]
X, Y: trimmed 0-based pixels at BTJD_REF. VX, VY: straight-line mean rate over the sector, as the search reports it.
Uses the lead's geometry (package `search`, from the repo root or $LEAD_DIR), so TESS parallax is included: for each distance
the transverse velocity is solved so that the path seen from TESS has this mean rate, for radial speeds up to 0.9 of escape speed.
Needs ZTF coverage: declination above about -28 deg, 2018 March onward."""
import argparse, json, math, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.environ.get('LEAD_DIR', os.path.dirname(os.path.dirname(H)))]
from archives import ephem, exposures, state_to_elements, C, GM
import ztf_stack


def orbits(sector, cam, ccd, x, y, vx, vy, tref, dmin=4.5, dmax=45., n=120, span=None):
    from search import geom, known
    fd = known.field(sector, cam, ccd); w = known.wcs_of(fd); t = np.arange(fd['t0'] + .1, fd['t1'], .25) if span is None else np.arange(*span, .25)
    obs = geom.observer(t); T = geom.Tile(w, x, y, t, obs, tref); out = []
    A = np.linalg.pinv(np.c_[np.ones(len(t)), t - tref])[1]; q = np.array([vx, vy])
    for d in np.geomspace(dmin, dmax, n):
        r = T.R0 + d * T.n; R = np.linalg.norm(r); ve = math.sqrt(2 * GM / R)
        for vr in np.linspace(-.9, .9, 13) * ve:             # radial speed up to 0.9 of escape speed
            f = lambda v: A @ T.path(d, v[0], v[1], vr=vr)
            v = np.zeros(2); h = 1e-4
            for _ in range(4):
                J = np.c_[(f(v + [h, 0]) - f(v)) / h, (f(v + [0, h]) - f(v)) / h]; v = v + np.linalg.solve(J, q - f(v))
            V = v[0] * T.e + v[1] * T.q + vr * T.n
            if V @ V > .97 * ve * ve: continue               # unbound
            try: out.append((d, state_to_elements(r, V, tref + 56999.5 - 69.2 / 86400 - d / C)))
            except ValueError: pass
    return out, T


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('field', nargs=3, type=int); p.add_argument('peak', nargs=5, type=float, metavar=('X', 'Y', 'VX', 'VY', 'BTJD_REF'))
    p.add_argument('--days', type=float, default=12); p.add_argument('--epos', type=float, default=30); p.add_argument('--evel', type=float, default=1.5)
    p.add_argument('--clip', type=float, default=8., help='drop single-image pixels above this S/N; 4.5 for a target near V 22')
    p.add_argument('--inject', type=float, help='r magnitude: put one source in each control region and report how many are found')
<<<<<<< HEAD
    p.add_argument('--nmax', type=int, default=40, help='most images to use')
    p.add_argument('--skip', type=int, nargs=2, default=[0, 1], metavar=('K', 'N'), help='use every N-th image starting at K (independent subsets)')
    p.add_argument('--gap', type=float, default=0, help='leave out images within this many days of the reference time')
=======
>>>>>>> origin/lead
    p.add_argument('--dist', nargs=2, type=float, default=[4.5, 45]); p.add_argument('--list', action='store_true', help='list exposures of all archives and stop')
    a = p.parse_args(); O, T = orbits(*a.field, *a.peak, *a.dist); m = a.peak[4] + 56999.5
    if not O: sys.exit('no bound orbit')
    c = O[len(O) // 2][1]; ra, dec, _ = ephem(c, [m], 'ztf'); print(f'{len(O)} orbits, {O[0][0]:.1f} to {O[-1][0]:.1f} au; from Earth at MJD {m:.2f}: {ra[0]:.4f} {dec[0]:.4f}', file=sys.stderr)
    if a.list:
        for x in exposures(c, m - a.days, m + a.days): print(x)
        return
<<<<<<< HEAD
    print(json.dumps(ztf_stack.run(ra[0], dec[0], m, 0, 0, a.days, a.epos, a.evel, clip=a.clip, fine=O, inject=a.inject, nmax=a.nmax, skip=a.skip, gap=a.gap)))
=======
    print(json.dumps(ztf_stack.run(ra[0], dec[0], m, 0, 0, a.days, a.epos, a.evel, clip=a.clip, fine=O, inject=a.inject)))
>>>>>>> origin/lead


if __name__ == '__main__': main()
