"""80-column observation files -> single positions and tracklets (npz).  obs80.py IN.gz OUT.npz [--sort]
Position: jd (UTC), ra, dec (deg), mag, key (columns 1-12), stn, geocentric place of a satellite if given (au). Tracklet: first index, number, mean time."""
import sys, gzip, numpy as np
from numba import njit, prange
@njit(cache=True)
def num(b, i, j):
    v = 0.; f = 0; dot = False; got = False
    for k in range(i, j):
        c = b[k]
        if 48 <= c <= 57: v = v * 10 + (c - 48); f += dot; got = True
        elif c == 46: dot = True
    return v / 10.**f, got
@njit(cache=True)
def jdn(y, m, d): a = (14 - m) // 12; y2 = y + 4800 - a; m2 = m + 12 * a - 3; return d + (153 * m2 + 2) // 5 + 365 * y2 + y2 // 4 - y2 // 100 + y2 // 400 - 32045
@njit(cache=True)
def parse(b, end, jd, ra, de, mg, key, stn, sat, n):
    """Reads whole lines up to end. Returns next n and lines not used."""
    s = 0; bad = 0; two = 0
    while s < end:
        e = s
        while e < end and b[e] != 10: e += 1
        L = e - s; t = b[s + 14] if L >= 80 else 0
        if L < 80: bad += L > 0; s = e + 1; continue
        if t == 115 or t == 118 or t == 114:                        # second line: s, v, r
            two += 1
            if t == 115 and n > 0:
                au = b[s + 32] == 50; ok = True; x = np.empty(3)
                for q in range(3): v, g = num(b, s + 35 + 12 * q, s + 45 + 12 * q); x[q] = (-v if b[s + 34 + 12 * q] == 45 else v) / (1. if au else 149597870.7); ok &= g
                if ok: sat[n - 1] = x
            s = e + 1; continue
        if t == 88 or t == 120 or t == 86 or t == 82: bad += 1; s = e + 1; continue          # X, x replaced; V roving, R radar
        y, g1 = num(b, s + 15, s + 19); m, g2 = num(b, s + 20, s + 22); d, g3 = num(b, s + 23, s + 32); h, g4 = num(b, s + 32, s + 34); q, g5 = num(b, s + 45, s + 47)
        if not (g1 and g2 and g3 and g4 and g5) or m < 1 or m > 12 or y < 1800: bad += 1; s = e + 1; continue
        jd[n] = jdn(int(y), int(m), int(d)) - .5 + (d - int(d)); ra[n] = 15 * (h + (num(b, s + 35, s + 44)[0] / 60 if b[s + 37] == 46 else num(b, s + 35, s + 37)[0] / 60 + num(b, s + 38, s + 44)[0] / 3600))
        v = q + (num(b, s + 48, s + 56)[0] / 60 if b[s + 50] == 46 else num(b, s + 48, s + 50)[0] / 60 + num(b, s + 51, s + 56)[0] / 3600); de[n] = -v if b[s + 44] == 45 else v; mg[n] = num(b, s + 65, s + 70)[0]
        for k in range(12): key[n, k] = b[s + k]
        for k in range(3): stn[n, k] = b[s + 77 + k]
        sat[n] = np.nan; n += 1; s = e + 1
    return n, bad, two
@njit(cache=True)
def breaks(jd, key, stn):
    n = len(jd); o = np.zeros(n, np.bool_); o[0] = True
    for i in range(1, n):
        if abs(jd[i] - jd[i - 1]) > .5: o[i] = True; continue
        for k in range(12):
            if key[i, k] != key[i - 1, k]: o[i] = True; break
        for k in range(3):
            if stn[i, k] != stn[i - 1, k]: o[i] = True; break
    return o
def read(f, cap):
    jd, ra, de = (np.empty(cap) for _ in range(3)); mg = np.empty(cap, 'f4'); key = np.empty((cap, 12), 'u1'); stn = np.empty((cap, 3), 'u1'); sat = np.empty((cap, 3), 'f4'); n = bad = two = 0; rest = b''
    with (gzip.open(f) if f.endswith('.gz') else open(f, 'rb')) as h:
        while True:
            c = h.read(1 << 26)
            if not c: break
            c = rest + c; k = c.rfind(b'\n') + 1; rest = c[k:]; a = np.frombuffer(c, 'u1'); n, x, y = parse(a, k, jd, ra, de, mg, key, stn, sat, n); bad += x; two += y
    return [x[:n] for x in (jd, ra, de, mg, key, stn, sat)], bad, two
if __name__ == '__main__':
    A, bad, two = read(sys.argv[1], int(sys.argv[3]))
    if '--sort' in sys.argv: o = np.lexsort((A[0], np.ascontiguousarray(A[5]).view('S3').ravel(), np.ascontiguousarray(A[4]).view('S12').ravel())); A = [x[o] for x in A]
    s = np.flatnonzero(breaks(A[0], A[4], A[5])); n = np.diff(np.r_[s, len(A[0])]); np.savez(sys.argv[2], **dict(zip(('jd', 'ra', 'dec', 'mag', 'key', 'stn', 'sat'), A)), s=s, n=n); print(sys.argv[1].split('/')[-1], 'positions', len(A[0]), 'tracklets', len(s), 'lines not used', bad, 'second lines', two, 'first and last date', A[0].min(), A[0].max())
