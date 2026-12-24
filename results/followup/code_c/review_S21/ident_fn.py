"""Two-body helpers (heliocentric ecliptic J2000 elements -> equatorial place seen from a heliocentric observer position)."""
import numpy as np
K = 0.01720209895
def unpack_epoch(p):
    c = {'I': 1800, 'J': 1900, 'K': 2000}[p[0]] + int(p[1:3]); f = lambda ch: int(ch) if ch.isdigit() else ord(ch) - 55
    from astropy.time import Time; return Time(f'{c}-{f(p[3]):02d}-{f(p[4]):02d}').jd
def place2body(a, e, i, node, peri, M0, ep, jd, obs):
    n = K / a ** 1.5; Mm = np.radians(M0) + n * (jd - ep); Mm = (Mm + np.pi) % (2 * np.pi) - np.pi; E = Mm if e < .8 else np.pi * np.sign(Mm)
    for _ in range(200): E = E - (E - e * np.sin(E) - Mm) / (1 - e * np.cos(E))
    x, y = a * (np.cos(E) - e), a * np.sqrt(1 - e * e) * np.sin(E); i, node, peri = map(np.radians, (i, node, peri))
    cw, sw, cn, sn, ci, si = np.cos(peri), np.sin(peri), np.cos(node), np.sin(node), np.cos(i), np.sin(i)
    X = (cn * cw - sn * sw * ci) * x + (-cn * sw - sn * cw * ci) * y; Y = (sn * cw + cn * sw * ci) * x + (-sn * sw + cn * cw * ci) * y; Z = si * sw * x + si * cw * y
    eps = np.radians(23.4392911); v = np.array([X, Y * np.cos(eps) - Z * np.sin(eps), Y * np.sin(eps) + Z * np.cos(eps)]) - obs; r = np.linalg.norm(v)
    return np.degrees(np.arctan2(v[1], v[0])) % 360, np.degrees(np.arcsin(v[2] / r)), r
