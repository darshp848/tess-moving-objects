"""Shared helpers for the review stacks: read psi/phi of one saved cutout at sky places."""
import numpy as np, json, os, warnings
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning
from scipy.ndimage import map_coordinates
warnings.simplefilter('ignore', FITSFixedWarning)
W = '/home/user/work-r/peak2/'
import os
SPLIT = float(os.environ.get('SPLIT', 2459305.5))            # 2021-04-01 00:00 UTC unless set (second stage: 2460126.5 = 2023-07-01)
GR = 0.6                     # fixed g - r


def images(sets=('on',)):
    """List entries that have a usable saved cutout, by time."""
    L = json.load(open(W + 'list.json')); out = []
    for x in L:
        if x['set'] in sets and x['filt'] in ('zg', 'zr') and x['infobits'] < 2**25 and x['maglim'] >= 19.5 and os.path.exists(W + f"cut/{x['set']}_{x['name']}.npz"): out.append(x)
    return sorted(out, key=lambda x: (x['set'], x['obsjd']))


def load(x):
    z = np.load(W + f"cut/{x['set']}_{x['name']}.npz")
    if 'fail' in z or not .5 <= float(z['n']) <= 2.: return None
    p = z['phi']; p = p[p > 0]
    if p.size == 0: return None
    d = 25 - 2.5 * np.log10(5 / np.sqrt(np.median(p))) - x['maglim']      # my depth minus listed depth (see rules.txt, change 1)
    if not -.7 <= d <= 1.3: return None
    return z


def read(z, ra, de, filt):
    """psi, phi at sky places (arrays, deg), bilinear on the native grid; g put on the r flux scale."""
    w = WCS(fits.Header.fromstring(str(z['hdr']), sep='\n'))
    x, y = w.all_world2pix(np.ravel(ra), np.ravel(de), 0)
    c = 10 ** (-.4 * GR) if filt == 'zg' else 1.       # expected g flux / r flux
    P = z['psi']; Q = z['phi']; P = P - np.median(P[Q > 0])       # sky level: see rules.txt, change 2
    psi = map_coordinates(P, [y, x], order=1, cval=0.); phi = map_coordinates(Q, [y, x], order=1, cval=0.)
    phi0 = map_coordinates((Q > 0).astype('f4'), [y, x], order=1, cval=0.)
    bad = phi0 < .999; psi[bad] = 0; phi[bad] = 0
    return (psi * c).reshape(np.shape(ra)), (phi * c * c).reshape(np.shape(ra))
