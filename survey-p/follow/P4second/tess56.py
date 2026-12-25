"""P4, second program, TESS Sector 56 camera 1 CCD 3. Own reader (HTTP Range on the public MAST cube) and own stack. Rule: rule.md."""
import sys, json, time, numpy as np, requests
from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); D = Path('/home/user/p1data'); URL = 'https://stpubdata.s3.amazonaws.com/tess/public/mast/tess-s0056-1-3-cube.fits'
X0, X1, R0, R1 = 1880, 2048, 1690, 1791; Q = np.load(D / 't56.npz'); S = requests.Session(); H = json.load(open(D / 'h56.json')); tm = (Q['t0'] + Q['t1']) / 2


def wcs():
    from astropy.io import fits; from astropy.wcs import WCS
    h = fits.Header()
    for k, v in H.items():
        if k.split('_')[0] in ('A', 'B', 'AP', 'BP', 'CTYPE1', 'CTYPE2', 'CRVAL1', 'CRVAL2', 'CRPIX1', 'CRPIX2', 'CD1', 'CD2', 'RADESYS', 'WCSAXES') and k not in ('A_DMAX', 'B_DMAX'): h[k] = v
    h['CRPIX1'] -= 44; return WCS(h)


def path(t, y=None, t0=None):
    """Trimmed column and row (0-based) at BTJD t as TESS sees the orbit. Frame times are barycentric; corrected with BARYCORR."""
    import ground as g; from scipy.interpolate import CubicSpline
    f = D / 'tesspos.npy'
    if not f.exists():
        r = g.fi.get('https://ssd.jpl.nasa.gov/api/horizons.api', dict(format='text', COMMAND="'-95'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'VECTORS'", CENTER="'500@0'", START_TIME="'JD2459824.5'", STOP_TIME="'JD2459854.5'", STEP_SIZE="'1h'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'")).text; np.save(f, [[float(l.split(',')[k]) for k in (0, 2, 3, 4)] for l in r.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')])
    A = np.load(f); jd = np.asarray(t) + 2457000 - H['BARYCORR']; O = CubicSpline(A[:, 0], A[:, 1:])(jd); return wcs().all_world2pix(g.radec(g.Y0 if y is None else y, g.T0 if t0 is None else t0, O, jd), 0)


def show():
    t = np.arange(2825.5, 2853.2, 1.); P = path(t); print('BTJD x y'); [print(f'{a:.1f} {x:.2f} {y:.2f}') for a, (x, y) in zip(t, P)]; print('BARYCORR middle', H['BARYCORR'])


if __name__ == '__main__': [globals()[a]() for a in sys.argv[1:]]
