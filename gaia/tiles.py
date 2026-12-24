"""Sky tiles of 64 arcsec with 8+8 bit positions inside (0.25 arcsec steps), and the star list lookup."""
import numpy as np, numba as nb, math
NROW = 10125                       # declination rows of 64 arcsec
_d = np.arange(NROW + 1) * 64 / 3600 - 90
_cos = np.maximum(np.cos(np.radians(_d[:-1])), np.cos(np.radians(_d[1:])))
NX = np.maximum(1, np.ceil(360 * 3600 * _cos / 64)).astype(np.int64)
OFF = np.r_[0, np.cumsum(NX)].astype(np.int64)
NTILE = int(OFF[-1])

@nb.njit(cache=True, nogil=True)
def encode(ra, dec, NX, OFF, tile, xy):
    for i in range(len(ra)):
        y = (dec[i] + 90.0) * 56.25
        j = int(y)
        if j > 10124: j = 10124
        if j < 0: j = 0
        r = ra[i] % 360.0
        x = r * (NX[j] / 360.0)
        k = int(x)
        if k >= NX[j]: k = NX[j] - 1
        fx = min(255, int((x - k) * 256)); fy = min(255, int((y - j) * 256))
        tile[i] = OFF[j] + k
        xy[i] = (fx << 8) | fy

@nb.njit(cache=True, nogil=True)
def _probe(start, stars, t, x, y, wx, r2, sx):
    a = np.int64(start[t]); b = np.int64(start[t + 1])
    if a == b: return False
    lo = int(math.floor(x - wx)); hi = int(math.floor(x + wx))
    if hi < 0 or lo > 255: return False
    key = 0 if lo <= 0 else lo << 8
    e = b
    while a < e:
        m = (a + e) >> 1
        if stars[m] < key: a = m + 1
        else: e = m
    while a < b:
        s = stars[a]; fx = s >> 8
        if fx > hi: return False
        dx = (fx + 0.5 - x) * sx; dy = (s & 255) + 0.5 - y
        if dx * dx + dy * dy < r2: return True
        a += 1
    return False

@nb.njit(cache=True, nogil=True)
def match(ra, dec, NX, OFF, start, stars, rad, out):
    """out[i] = True when a listed star lies within rad arcsec."""
    ru = rad * 4.0; r2 = ru * ru
    for i in range(len(ra)):
        y = (dec[i] + 90.0) * 56.25; j = int(y)
        if j > 10124: j = 10124
        fy = (y - j) * 256
        cd = math.cos(math.radians(dec[i])); r = ra[i] % 360.0
        hit = False
        for dj in (0, -1, 1):
            jj = j + dj
            if jj < 0 or jj > 10124: continue
            yy = fy - dj * 256
            if yy < -ru or yy > 256 + ru: continue
            n = NX[jj]; x = r * (n / 360.0); k = int(x)
            if k >= n: k = n - 1
            fx = (x - k) * 256
            sx = 360.0 * 3600 / n * cd / 64.0        # one x step in units of 0.25 arcsec
            wx = ru / max(sx, 1e-3) + 1
            if _probe(start, stars, OFF[jj] + k, fx, yy, wx, r2, sx): hit = True
            elif fx < wx and _probe(start, stars, OFF[jj] + (k - 1 if k > 0 else n - 1), fx + 256, yy, wx, r2, sx): hit = True
            elif fx > 256 - wx and _probe(start, stars, OFF[jj] + (k + 1 if k < n - 1 else 0), fx - 256, yy, wx, r2, sx): hit = True
            if hit: break
        out[i] = hit
