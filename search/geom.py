"""Track geometry seen from TESS: heliocentric two-body paths mapped to detector offsets per tile."""
import json, re, numpy as np, requests, time
from pathlib import Path
from scipy.interpolate import CubicSpline
from astropy.coordinates import SkyCoord
import astropy.units as u
ROOT = Path(__file__).resolve().parent.parent / 'data'
GM = 0.01720209895 ** 2
RANGES = dict(fast=dict(rate=(5.6, 18.4), delta=(4.5, 32.), dv=.14, seg_dv=.8, nseg=16, tol=.8),
              slow=dict(rate=(.8, 6.4), delta=(20., 160.), dv=.10, seg_dv=.35, nseg=9, tol=.7))


REPORT = dict(fast=(6., 18.), slow=(1., 6.))     # speeds the completeness refers to; the grid goes a little beyond


def observer(t, center='@10', who='-95'):
    """Heliocentric ICRF position (au) of TESS as a spline over BTJD (TDB)."""
    a, b = float(np.min(t)) - 1, float(np.max(t)) + 1
    f = ROOT / f'obs_{who}_{a:.1f}_{b:.1f}.npy'
    if not f.exists():
        q = dict(format='text', COMMAND=f"'{who}'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'",
                 CENTER=f"'500{center}'", START_TIME=f"'JD{2457000+a:.5f}'", STOP_TIME=f"'JD{2457000+b:.5f}'",
                 STEP_SIZE="'1h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")
        for i in range(6):
            r = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=q, timeout=60).text
            if '$$SOE' in r: break
            time.sleep(3 * (i + 1))
        rows = [[float(v) for v in l.split(',')[0:1] + l.split(',')[2:5]] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
        np.save(f, np.array(rows))
    A = np.load(f)
    return CubicSpline(A[:, 0] - 2457000, A[:, 1:])


class Tile:
    """Local geometry for one tile centre (cx, cy)."""

    def __init__(self, w, cx, cy, t, obs, tref):
        self.t = np.asarray(t, float); self.tref = tref; self.c = np.array([cx, cy], float)
        ra, dec = np.deg2rad(w.all_pix2world([[cx, cy]], 0)[0])
        self.n = np.array([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])
        self.e = np.array([-np.sin(ra), np.cos(ra), 0]); self.q = np.cross(self.n, self.e)
        self.R = obs(self.t); self.R0 = obs(tref)
        # tangent plane -> pixel, cubic polynomial fit over the area a track can reach
        g = np.linspace(-420, 420, 13); X, Y = [a.ravel() for a in np.meshgrid(g, g)]
        s = np.deg2rad(w.all_pix2world(np.c_[X + cx, Y + cy], 0))
        v = np.c_[np.cos(s[:, 1]) * np.cos(s[:, 0]), np.cos(s[:, 1]) * np.sin(s[:, 0]), np.sin(s[:, 1])]
        xi, eta = self.tan(v)
        self.co = np.linalg.lstsq(self.basis(xi, eta), np.c_[X, Y], rcond=None)[0]
        self.fiterr = np.abs(self.basis(xi, eta) @ self.co - np.c_[X, Y]).max()
        eps = np.deg2rad(23.4393); pole = np.array([0, -np.sin(eps), np.cos(eps)])
        east = np.cross(pole, self.n); self.east = east / np.linalg.norm(east); self.radec = ra, dec

    @property
    def lat(self): return SkyCoord(self.radec[0] * u.rad, self.radec[1] * u.rad).barycentrictrueecliptic.lat.deg      # slow, and only written to inj files

    def tan(self, v):
        z = v @ self.n; return v @ self.e / z, v @ self.q / z

    @staticmethod
    def basis(a, b):
        s = 100.; a = a * s; b = b * s
        aa, ab, bb = a * a, a * b, b * b
        return np.stack([np.ones_like(a), a, b, aa, ab, bb, aa * a, aa * b, a * bb, bb * b], -1)

    def path(self, delta, va, vb, t=None, vr=0., R=None):
        """Offsets (…, T, 2) in pixels from the tile centre. va, vb: heliocentric transverse velocity
        (east, north, au/day); vr radial. The object is at the tile centre at tref."""
        t = self.t if t is None else t; R = self.R if R is None else R
        va, vb = np.broadcast_arrays(np.asarray(va, float), np.asarray(vb, float))
        dt = (t - self.tref)[:, None]
        P0 = self.R0 + delta * self.n; r = np.linalg.norm(P0)
        base = P0 - .5 * GM * P0 / r**3 * dt**2 + vr * self.n * dt - R         # T,3
        z = 100 / (base @ self.n); dt = dt[:, 0]      # va and vb are perpendicular to n
        a = (base @ self.e + va[..., None] * dt) * z; b = (base @ self.q + vb[..., None] * dt) * z; c = self.co; out = np.empty(a.shape + (2,))
        for i in (0, 1):
            g = c[:, i]; out[..., i] = g[0] + a * (g[1] + a * (g[3] + a * g[6]) + b * (g[4] + a * g[7] + b * g[8])) + b * (g[2] + b * (g[5] + b * g[9]))
        return out

    def paths(self, delta, va, vb):
        """Same as path for arrays of (delta, va, vb), one track each, at the tile's own times."""
        dt = self.t - self.tref; P0 = self.R0 + delta[:, None] * self.n; r = np.linalg.norm(P0, axis=1)
        k = 1 - .5 * GM / r[:, None]**3 * dt**2                                   # m,T
        pr = lambda u: (P0 @ u)[:, None] * k - self.R @ u
        z = pr(self.n); a = 100 * (pr(self.e) + va[:, None] * dt) / z; b = 100 * (pr(self.q) + vb[:, None] * dt) / z; c = self.co
        out = []
        for i in (0, 1):
            g = c[:, i]; out.append(g[0] + a * (g[1] + a * (g[3] + a * g[6]) + b * (g[4] + a * g[7] + b * g[8])) + b * (g[2] + b * (g[5] + b * g[9])))
        return out

    def reflex(self, ld):
        """Mean position and velocity (px, px/day, east and north) of a body at rest at log distance ld."""
        if not hasattr(self, '_rf'):
            g = np.linspace(np.log(2.), np.log(400.), 80); dt = self.t - self.tref; A = np.linalg.pinv(np.c_[np.ones(len(dt)), dt]); o = []
            px = np.linalg.norm(self.co[1:3], axis=1).mean() * 100
            for q in g:
                d = np.exp(q); P0 = self.R0 + d * self.n; r = np.linalg.norm(P0); a, b = self.tan(P0 - .5 * GM * P0 / r**3 * dt[:, None]**2 - self.R); o.append(np.r_[A @ a, A @ b] * px)
            self._rf = g, np.array(o)
        g, o = self._rf; return np.stack([np.interp(ld, g, o[:, k]) for k in (0, 2, 1, 3)], -1)      # e0, n0, ve, vn

    def grid(self, delta, dv):
        """Transverse velocities on a lattice of about dv px/day for one distance."""
        r = np.linalg.norm(self.R0 + delta * self.n); vmax = np.sqrt(1.6 * GM / r)
        pxrad = np.linalg.norm(self.co[1:3], axis=1).mean() * 100      # px per radian
        h = dv * delta / pxrad; k = int(vmax / h) + 1
        g = np.arange(-k, k + 1) * h; a, b = [z.ravel() for z in np.meshgrid(g, g)]
        n0 = (self.R0 + delta * self.n) / r
        V = a[:, None] * self.e + b[:, None] * self.q
        ok = (a * a + b * b <= vmax**2) & (V @ self.east > 0)
        return a[ok], b[ok]


def linear(t, D, tref):
    """Mean velocity from a straight-line fit to offsets (…, T, 2)."""
    x = t - t.mean(); return np.tensordot(D - D.mean(-2, keepdims=True), x / (x @ x), axes=(-2, 0))


def tracks(tile, cfg, tol=None):
    """All trajectories of a tile: list of parameters and node offsets at segment-resolved times."""
    tol = tol or cfg['tol']; lo, hi = cfg['delta']; gam = np.geomspace(1 / hi, 1 / lo, 60)
    t = tile.t; k = np.linspace(0, len(t) - 1, 40).astype(int); tk = t[k]
    A = np.c_[np.ones(len(k)), tk - tile.tref]; Q = np.eye(len(k)) - A @ np.linalg.pinv(A)
    shapes = np.array([Q @ tile.path(1 / g, 0., 0., tk, R=tile.R[k]) for g in gam])
    use = [0]
    for i in range(1, len(gam)):
        if np.abs(shapes[i] - shapes[use[-1]]).max() > tol: use.append(i)
    mid = [(a + b) // 2 for a, b in zip(use, use[1:] + [len(gam) - 1])]
    par = []
    for i in range(len(use)):
        ds = 1 / gam[use[i]:(use[i + 1] if i + 1 < len(use) else len(gam))]
        # velocity lattice shared for the distance bin: take the union over its distances, dedupe in mean rate
        seen = {}
        c = 1 / gam[mid[i]]
        for d in sorted({ds[0], ds[-1], c, *ds[::6]}):
            a, b = tile.grid(d, cfg['dv'])
            D = tile.path(d, a, b, tk, R=tile.R[k]); v = linear(tk, D, tile.tref); s = np.hypot(*v.T)
            for j in np.where((s >= cfg['rate'][0]) & (s <= cfg['rate'][1]))[0]:
                key = tuple(np.round(v[j] / cfg['dv']).astype(int))
                if key not in seen or abs(d - c) < abs(seen[key][0] - c): seen[key] = (d, a[j], b[j], *v[j])
        par += list(seen.values())
    return np.array(par), len(use)
