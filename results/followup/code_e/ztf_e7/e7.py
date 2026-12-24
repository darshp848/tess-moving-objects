"""Set-up for the ground follow-up of the two slow peaks of S7 1-4 (worker E, 24 Dec 2026).
The image cube is gone. The path the search summed is rebuilt from the saved hit, and the posterior of search/orbit.py is
run with a Gaussian stand-in for the image S/N: z^2 = z_peak^2 - chi2(path), nine points of SIG arcsec each.
That gives errors of SIG/3 in position and SIG/24 per day in rate, as measured on injections (tools/c/README.md, test 5).
Library: search/ and tools/ of the lead's branch, unpacked in /root/work/fu7/lib. At most 4 requests at a time."""
import os
W = '/root/work/fu7/'; os.environ.update(TESS_KNOWN_CACHE=W + 'cache', OMP_NUM_THREADS='1', NUMBA_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
import concurrent.futures as cf
class Few(cf.ThreadPoolExecutor):
    def __init__(self, n=4, *a, **k): super().__init__(min(n or 4, 4), *a, **k)
cf.ThreadPoolExecutor = Few
import sys, json, pickle, numpy as np
sys.path[:0] = [W + 'lib', W + 'lib/tools/b']
from pathlib import Path
from types import SimpleNamespace
from astropy.io import fits
from search import geom, known, orbit, load, followup as f
R = '/home/user/tess-moving-objects/results/'
PK = dict(p1=(335.8, 1813.4, 8.), p2=(783.8, 1741.8, 10.), ck46=(1189.8, 235.8, 10.), s18=(867.1, 1973.5, 10.), q1=(548.0, 1259.1, 8.), q2=(203.4, 1338.8, 10.), q3=(1123.2, 1110.9, 10.))      # x, y, SIG
FD = dict(s18=(18, 1, 3), q1=(6, 1, 2), q2=(6, 1, 2), q3=(6, 1, 2)); FAST = {'q2'}      # sector, camera, CCD; default S7 1-4

def stub(npt=9, fd=(7, 1, 4), mode='slow'):
    t = 's%04d_%d_%d' % fd; u = t + '_slow' if mode == 'slow' else t
    J = json.load(open(R + f'part-c/{u}.json')); h = json.load(open(W + f'cache/hdr_{t}.json'))
    H = fits.Header(); [H.__setitem__(k, v) for k, v in h['header'].items() if v is not None]
    m = dict(sector=fd[0], cam=fd[1], ccd=fd[2], wcs=H.tostring(sep='\n')); F = SimpleNamespace(meta=m, mode=mode, d=Path('/nonexistent'), w=load.get_wcs(m), tref=J['tref'], cfg=geom.RANGES[mode])
    K = json.load(open(R + f'part-c/{u}_known.json'))['fwd'][0]['track']['btjd']; F.t = np.linspace(K[0], K[-1], npt); F.obs = geom.observer(np.array(F.t))
    F.tile = lambda x, y: geom.Tile(F.w, x + 128, y + 128, F.t, F.obs, F.tref); F.tile_of = lambda h: F.tile(h['tx'], h['ty']); return F, J

def cloud(name, steps=3000, n=1000):
    x, y, sig = PK[name]; F, J = stub(fd=FD.get(name, (7, 1, 4)), mode='fast' if name in FAST else 'slow'); h = min(J['peaks']['fwd'], key=lambda q: np.hypot(q['x'] - x, q['y'] - y)); Q = orbit.hit_path(F, h); s = sig / 21
    orbit.zscore = lambda F_, P, norm: np.sqrt(np.maximum(h['z']**2 - (((P - Q) / s)**2).sum((-1, -2)), 0)); orbit.tile_norm = lambda *a: (0., 1., 1.)
    S = orbit.posterior(F, h, n=n, steps=steps); S['V'] = h['vet']['V']; return F, h, Q, S
