"""TESS PRF (MAST model, 13x13 px, 9x oversampled) for a detector position."""
import re, io, time, numpy as np, requests
from functools import lru_cache
from pathlib import Path
from astropy.io import fits
from scipy.ndimage import map_coordinates
ROOT = Path(__file__).resolve().parent.parent / 'data' / 'prf'
ROWS = [1, 513, 1025, 1536, 2048]; COLS = [45, 557, 1069, 1580, 2092]


@lru_cache(None)
def raw(sec, cam, ccd):
    f = ROOT / f'{"a" if sec < 4 else "b"}{cam}{ccd}.npy'
    if not f.exists():
        ROOT.mkdir(exist_ok=True, parents=True)
        u = f'https://archive.stsci.edu/missions/tess/models/prf_fitsfiles/start_s000{1 if sec < 4 else 4}/cam{cam}_ccd{ccd}/'
        s = requests.Session(); idx = s.get(u, timeout=60).text; out = []
        for r in ROWS:
            for c in COLS:
                n = re.search(rf'href="([^"]*row{r:04}-col{c:04}\.fits)"', idx)[1]
                for i in range(6):          # the server sometimes sends an error page with status 200
                    try: b = s.get(u + n, timeout=60).content; assert b[:6] == b'SIMPLE'; break
                    except Exception:
                        if i == 5: raise
                        time.sleep(1 + 2 * i)
                out.append(fits.getdata(io.BytesIO(b)).astype('f4'))
        np.save(f, np.array(out).reshape(5, 5, *out[0].shape))
    return np.load(f)


def model(sec, cam, ccd, x, y):
    """Oversampled PRF at trimmed pixel (x, y), bilinear between grid points; flux sum 1 per pixel phase."""
    P = raw(sec, cam, ccd)
    c = np.clip((x + 45 - np.array(COLS[:-1])) / np.diff(COLS), 0, None); i = max(0, min(3, np.searchsorted(COLS, x + 45) - 1))
    j = max(0, min(3, np.searchsorted(ROWS, y + 1) - 1))
    f = np.clip((x + 45 - COLS[i]) / (COLS[i + 1] - COLS[i]), 0, 1); g = np.clip((y + 1 - ROWS[j]) / (ROWS[j + 1] - ROWS[j]), 0, 1)
    A = (1 - g) * ((1 - f) * P[j, i] + f * P[j, i + 1]) + g * ((1 - f) * P[j + 1, i] + f * P[j + 1, i + 1])
    return A / A.sum() * 81


def stamp(A, dx, dy, half=5):
    """Pixel-integrated PRF on a (2half+1)^2 stamp for source offset(s) (dx, dy) from the central pixel."""
    dx, dy = np.atleast_1d(dx), np.atleast_1d(dy); c = (np.array(A.shape) - 1) / 2; k = np.arange(-half, half + 1)
    yy = c[0] + 9 * (k[None, :, None] - dy[:, None, None]) + 0 * k; xx = c[1] + 9 * (k[None, None, :] - dx[:, None, None]) + 0 * k[:, None]
    return map_coordinates(A, [np.broadcast_to(yy, xx.shape) if yy.shape != xx.shape else yy, xx], order=1)


def kernel(A, half=3):
    """Phase-averaged matched filter."""
    g = (np.arange(5) - 2) / 5; X, Y = [a.ravel() for a in np.meshgrid(g, g)]
    return stamp(A, X, Y, half).mean(0)
