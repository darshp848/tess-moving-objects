"""DECam-only orbit (never saw TESS) predicted at the two TESS peaks. TESS position: Horizons -95 fetched by the reviewer. WCS: FFI header fetched by the reviewer, 44 columns trimmed as in search/load.py."""
import io, json, sys, numpy as np, warnings
from astropy.io import fits
from astropy.wcs import WCS, Sip
from scipy.interpolate import CubicSpline
from orb import *
warnings.simplefilter('ignore')
T = '/home/user/data/fu/review_s32/tess/'
def wcs(s):
    raw = open(T + f'hdr_{s}.bin', 'rb').read(); n = 2880 * (len(raw) // 2880); h0 = fits.Header.fromstring(raw[:n].decode('ascii', 'replace'))
    # second header follows the primary one
    i = raw.find(b'END' + b' ' * 77); j = 2880 * (i // 2880 + 1); h = fits.Header.fromstring(raw[j:n].decode('ascii', 'replace'))
    w = WCS(h).celestial
    if w.sip is not None: w.sip = Sip(w.sip.a, w.sip.b, w.sip.ap, w.sip.bp, w.sip.crpix - np.array([44., 0]))
    w.wcs.crpix[0] -= 44; return w, h
def tess(s):
    A = np.array([[float(l.split(',')[i]) for i in (0, 2, 3, 4)] for l in open(T + f'hz_{s}.txt').read().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]); return CubicSpline(A[:, 0], A[:, 1:])
def pix(O, w, sp, btjd):
    jd = 2457000 + btjd; ra, de, dist = O.radec(jd, sp(jd)); x, y = w.all_world2pix(ra, de, 0); return float(x), float(y), ra, de, dist
if __name__ == '__main__':
    F = json.load(open(sys.argv[1])); F = F[0] if isinstance(F, list) else F; S0 = np.array(F['state']); C = np.array(F['cov']) if F.get('cov') else None
    M = json.load(open(T + 's0005_1_2.json')); P5 = min(M['peaks']['fwd'], key=lambda p: abs(p['x'] - 758.9) + abs(p['y'] - 696.6))
    D32 = json.load(open('/home/user/tess-moving-objects/results/part-d/s0032_1_2.json')); P32 = min(D32['peaks']['fwd'], key=lambda p: abs(p['x'] - 814.7) + abs(p['y'] - 1533.2))
    rng = np.random.default_rng(1); draws = [S0] + ([rng.multivariate_normal(S0, C) for _ in range(int(sys.argv[2]) if len(sys.argv) > 2 else 40)] if C is not None else [])
    for s, P, tref in (('s0032', P32, D32['tref']), ('s0005', P5, M['tref'])):
        w, h = wcs(s); sp = tess('s32' if s == 's0032' else 's5'); R = []
        for S in draws:
            O = Orbit(S, F['jd0'], span=(2458440., 2459200.)); a = pix(O, w, sp, tref); b = pix(O, w, sp, tref + .5); c = pix(O, w, sp, tref - .5); R.append([a[0], a[1], b[0] - c[0], b[1] - c[1], a[2], a[3], a[4]])
        R = np.array(R); sd = R[1:].std(0) if len(R) > 2 else np.zeros(7)
        print(f"{s} tref BTJD {tref:.3f}: TESS peak x {P['x']:.1f} y {P['y']:.1f} vx {P['vx']:.2f} vy {P['vy']:.2f} z {P['z']:.1f} | DECam-only orbit: x {R[0,0]:.1f}+-{sd[0]:.1f} y {R[0,1]:.1f}+-{sd[1]:.1f} vx {R[0,2]:.2f}+-{sd[2]:.2f} vy {R[0,3]:.2f}+-{sd[3]:.2f} | RA {R[0,4]:.4f} Dec {R[0,5]:.4f} dist from TESS {R[0,6]:.3f} au | miss dx {R[0,0]-P['x']:+.1f} dy {R[0,1]-P['y']:+.1f} px = {np.hypot(R[0,0]-P['x'], R[0,1]-P['y'])*21:.0f}\"")
