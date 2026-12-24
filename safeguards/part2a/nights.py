"""One night out: from maps and offsets to the table per night. Used for every object.
psi, phi: (images, y, x) filtered maps on 1 arcsec pixels, centre = nominal place, x to the east. DX, DY: (images, orbits) arcsec.
shifts: (S, 2) block shifts that the published test searched too. ctl: (C, 2) displaced places."""
import json, numpy as np
from astropy.time import Time
def night(mjd): return np.floor(np.asarray(mjd) + .1754).astype(int)
def date(n): return Time(float(n), format='mjd').iso[:10]
class Sum:
    def __init__(s, psi, phi, DX, DY, mjd, shifts=((0, 0),), ctl=(), bilinear=True, chunk=400):
        s.psi, s.phi, s.DX, s.DY, s.mjd, s.sh, s.ctl, s.bil, s.ch = psi, phi, np.asarray(DX, 'f8'), np.asarray(DY, 'f8'), np.asarray(mjd), np.array(shifts, float), np.array(ctl, float).reshape(-1, 2), bilinear, chunk
        s.H = psi.shape[1] // 2; s.n = night(mjd); s.N = np.unique(s.n); s.no = np.searchsorted(s.N, s.n)
    def read(s, E, N, m=None):
        """psi, phi at offsets (images, any)."""
        H, i = s.H, np.arange(len(E))[:, None]; x, y = E + H, N + H; out = []
        if s.bil:
            ok = (x > 0) & (x < 2 * H - 1) & (y > 0) & (y < 2 * H - 1); x, y = np.clip(x, 0, 2 * H - 1.01), np.clip(y, 0, 2 * H - 1.01); a, b = x.astype(int), y.astype(int); f, g = x - a, y - b
            for M in (s.psi, s.phi): out.append(((1 - g) * ((1 - f) * M[i, b, a] + f * M[i, b, a + 1]) + g * ((1 - f) * M[i, b + 1, a] + f * M[i, b + 1, a + 1])) * ok)
        else:
            x, y = np.rint(x).astype(int), np.rint(y).astype(int); ok = (x >= 0) & (x <= 2 * H) & (y >= 0) & (y <= 2 * H); x, y = np.clip(x, 0, 2 * H), np.clip(y, 0, 2 * H)
            for M in (s.psi, s.phi): out.append(M[i, y, x] * ok)
        return out
    def pernight(s, c=(0., 0.)):
        """Sums per night for all orbits x shifts at a displaced place c: two arrays (nights, S, orbits)."""
        A = np.zeros((len(s.N), len(s.sh), s.DX.shape[1]), 'f4'); B = A.copy()
        for j, (u, v) in enumerate(s.sh):
            a, b = s.read(s.DX + c[0] + u, s.DY + c[1] + v); np.add.at(A[:, j], s.no, a); np.add.at(B[:, j], s.no, b)
        return A, B
    @staticmethod
    def z(a, b): return a / np.sqrt(np.maximum(b, 1e-9))
    def displaced(s, drop=()):
        """Highest value of the same search at each displaced place, without the nights in drop (numbers in s.N)."""
        k = ~np.isin(s.no, list(drop)); o = []; S0 = (s.psi, s.phi, s.DX, s.DY)
        keep = np.where(k)[0]; r = []
        for c in s.ctl:
            b_ = -9.
            for u, v in s.sh:
                a, b = s.read_sub(keep, c[0] + u, c[1] + v); b_ = max(b_, float(s.z(a, b).max()))
            r.append(b_)
        return np.array(r)
    def read_sub(s, keep, u, v):
        a, b = s.read(s.DX + u, s.DY + v) if len(keep) == len(s.DX) else [q * np.isin(np.arange(len(s.DX)), keep)[:, None] for q in s.read(s.DX + u, s.DY + v)]
        return a.sum(0), b.sum(0)
    def region(s):
        x, y = s.DX - np.median(s.DX, 1)[:, None], s.DY - np.median(s.DY, 1)[:, None]; return float(np.median(np.percentile(np.hypot(x, y), 95, axis=1)))
    def out(s, c=(0., 0.), frozen=None, controls=True):
        """Everything rule part 2 asks for. frozen=(shift no., orbit no.) or None = highest."""
        A, B = s.pernight(c); TA, TB = A.sum(0), B.sum(0); Z = s.z(TA, TB); full = Z.max()
        j, k = np.unravel_index(Z.argmax(), Z.shape) if frozen is None else frozen; a, b = A[:, j, k].astype(float), B[:, j, k].astype(float); fz = float(s.z(a.sum(), b.sum()))
        im = np.bincount(s.no, minlength=len(s.N)); F = s.z(a.sum() - a, b.sum() - b); R = np.array([s.z(TA - A[i], TB - B[i]).max() for i in range(len(s.N))]) if Z.size > 1 else np.full(len(s.N), np.nan); w = int(F.argmin())
        r = dict(images=int(len(s.mjd)), nights=int(len(s.N)), sn_full=round(fz, 2), orbits=int(Z.shape[1]), shifts=int(Z.shape[0]), best_shift=s.sh[j].tolist(), best_orbit=int(k), region95_arcsec=round(s.region(), 2), region95_with_shifts_arcsec=round(s.region() + float(np.hypot(*np.abs(s.sh).max(0))), 2),
                 flux=float(a.sum() / b.sum()), lowest_F=round(float(F[w]), 2), lowest_F_night=date(s.N[w]), R_there=round(float(R[w]), 2) if R[w] == R[w] else None, lowest_R=round(float(R.min()), 2) if R[w] == R[w] else None, largest_weight_share=round(float((b / b.sum()).max()), 3), largest_weight_night=date(s.N[b.argmax()]), largest_signal_share=round(float((a / a.sum()).max()), 3), largest_signal_night=date(s.N[a.argmax()]))
        r['per_night'] = [dict(date=date(s.N[i]), images=int(im[i]), sn=round(float(s.z(a[i], b[i])), 2), weight_share=round(float(b[i] / b.sum()), 4), signal_share=round(float(a[i] / a.sum()), 4), F_without=round(float(F[i]), 2), R_without=round(float(R[i]), 2) if R[i] == R[i] else None) for i in range(len(s.N))]
        if controls and len(s.ctl): d = s.displaced(); e = s.displaced([w]); r.update(displaced=len(d), displaced_max=round(float(d.max()), 2), displaced_median=round(float(np.median(d)), 2), displaced_max_without_worst_night=round(float(e.max()), 2), displaced_all=[round(float(q), 2) for q in d])
        s.last = (j, k, w); return r
def share(s, s2, c, j, b, flux):
    """Share of a planted flux that comes back at its exact place (s before, s2 after planting)."""
    u, v = s.sh[j]; f = lambda q: [m.sum() for m in q.read(q.DX[:, [b]] + c[0] + u, q.DY[:, [b]] + c[1] + v)]; a0, b0 = f(s); a1, b1 = f(s2); return float((a1 - a0 * b1 / b0) / b1 / flux)
def planted(z, c, before, sh, sh_flux): return dict(place=[round(float(v), 1) for v in c], before=float(before), share_of_flux_back=round(sh, 2), sn=z['sn_full'], lowest_F=z['lowest_F'], night=z['lowest_F_night'], verdict='Holds' if z['lowest_F'] >= 8 else 'above 5' if z['lowest_F'] >= 5 else 'below 5')
def verdict(r, before, known_place=None):
    """before: the orbit holds no image of this sum. known_place: 95% region of an orbit that was fixed before, arcsec."""
    kp = before and (known_place if known_place is not None else r['region95_with_shifts_arcsec']) <= 2
    g = lambda z, c: 'Holds' if z >= 8 else 'Holds, place known' if z >= 5 and kp and z > c else None
    a, b = g(r['sn_full'], r.get('displaced_max', 0)), g(r['lowest_F'], r.get('displaced_max_without_worst_night', 0)); return b or ('Weak' if a else 'Below the floor')
def save(f, d): json.dump(d, open(f, 'w'), indent=1)
