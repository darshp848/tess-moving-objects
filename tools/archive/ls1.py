"""Single DECam CCDs from the Legacy Surveys viewer. Lists and downloads, matched filter, transient search inside a predicted ellipse."""
import re, os, io, gzip, time, json, sys, threading, warnings, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import gaussian_filter, maximum_filter
warnings.filterwarnings('ignore'); SP = os.environ.get('SP', '/tmp/claude-0/s/710951617327/scratchpad'); D = SP + '/ccd'; os.makedirs(D, exist_ok=True); tl = threading.local()
def get(url, params=None, tries=6, timeout=90):
    for k in range(tries):
        try:
            if not hasattr(tl, 's'): tl.s = requests.Session()
            r = tl.s.get(url, params=params, timeout=(15, timeout))
            if r.status_code == 200: return r
            e = r.status_code
        except requests.RequestException as x: e = type(x).__name__; tl.s = requests.Session()
        time.sleep(1.5 * (k + 1))
    raise IOError(f'{url} {e}')
def listing(ra, de, layer='ls-dr10'):
    """[(ccd key, exposure id, filter, exptime, x, y, MJD start)]"""
    t = get('https://www.legacysurvey.org/viewer/exposures/', dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', layer=layer)).text; out = []
    for m in re.finditer(r'/viewer/ccd/' + layer + r'/([\w-]+-\d+-\w+)\.xhtml.*?>(\w+) (\w+) \d+ \w+</a>, ([\d.]+) sec \(x,y ~ (-?\d+),(-?\d+)\).*?/(\w+?)_(\d{6}_\d{6})\w*?_(?:ooi|\w+?)_.*?MJD ([\d.]+)\)', t, re.S): out.append((m[1], m[7] + '_' + m[8], m[3], float(m[4]), int(m[5]), int(m[6]), float(m[9])))
    return out
def ccd(c, layer='ls-dr10', kind='image-data'):
    f = f'{D}/{c}.{kind}.fits'
    if not os.path.exists(f):
        b = get(f'https://www.legacysurvey.org/viewer/{kind}/{layer}/{c}').content; b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b; open(f + '.t', 'wb').write(b); os.rename(f + '.t', f)
    h = fits.open(f)[-1]; return np.asarray(h.data, float), h.header
