"""Own check: does the published orbit of GCT0085 pass the place and motion of A22? Two-body motion, Earth from a low-precision formula (about 0.01 deg)."""
import csv, io, math, subprocess, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
D = math.pi / 180; K = 0.01720209895
def sun_earth(jd):                                        # heliocentric ecliptic J2000 place of the Earth, au
    n = jd - 2451545.0; g = (357.528 + .9856003 * n) * D; l = (280.460 + .9856474 * n + 1.915 * math.sin(g) + .020 * math.sin(2 * g)) * D - 0.0002437 * n / 365.25 * 57.29578 * D
    r = 1.00014 - .01671 * math.cos(g) - .00014 * math.cos(2 * g); return -r * math.cos(l), -r * math.sin(l), 0.
def body(a, e, i, om, w, M):
    M = math.remainder(M, 2 * math.pi); E = M
    for _ in range(60): E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    x, y = a * (math.cos(E) - e), a * math.sqrt(1 - e * e) * math.sin(E); co, so, cw, sw, ci, si = *[f(v * D) for v in (om, w) for f in (math.cos, math.sin)], math.cos(i * D), math.sin(i * D)
    return (x * (co * cw - so * sw * ci) + y * (-co * sw - so * cw * ci), x * (so * cw + co * sw * ci) + y * (-so * sw + co * cw * ci), x * sw * si + y * cw * si), a * (1 - e * math.cos(E))
def radec(p, jd):
    s = sun_earth(jd); x, y, z = (p[k] - s[k] for k in range(3)); c, q = math.cos(23.4392911 * D), math.sin(23.4392911 * D); y, z = y * c - z * q, y * q + z * c
    return math.degrees(math.atan2(y, x)) % 360, math.degrees(math.atan2(z, math.hypot(x, y)))
def best(el, jd, ra, dec):                                # free: the place along the orbit only
    f = lambda M: math.hypot((radec(body(*el, M)[0], jd)[0] - ra + 180) % 360 - 180, 0) * math.cos(dec * D)
    def sep(M): r, d = radec(body(*el, M)[0], jd); return math.hypot(((r - ra + 180) % 360 - 180) * math.cos(dec * D), d - dec)
    M = min((sep(k / 20000 * 2 * math.pi), k / 20000 * 2 * math.pi) for k in range(20000))[1]; h = 2 * math.pi / 20000
    for _ in range(40): M = min((M - h, M, M + h), key=sep); h /= 2
    return M, sep(M)
def report(name, el, jd, ra, dec):
    M, s = best(el, jd, ra, dec); n = K / el[0] ** 1.5; p, r = body(*el, M); a, b = radec(body(*el, M - n / 2)[0], jd - .5), radec(body(*el, M + n / 2)[0], jd + .5)
    print(f'{name}: misses the place by {s * 60:.1f} arcmin; r {r:.2f} au; motion {((b[0] - a[0] + 180) % 360 - 180) * math.cos(dec * D) * 3600:+.1f}, {(b[1] - a[1]) * 3600:+.1f} arcsec/day; mean anomaly {math.degrees(M) % 360:.3f} deg')
JD, RA, DEC = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3])
report('A22 (own orbit)   ', (50.86, .673, 44.94, 39.03, 339.), JD, RA, DEC)
report('GCT0085           ', (51.064, .6733, 44.684, 39.202, 332.65), JD, RA, DEC)
for t in (2, 5, 10): report(f'GCT0085, node +{t} deg', (51.064, .6733, 44.684, 39.202 + t, 332.65), JD, RA, DEC)      # how easy is a hit by chance?
