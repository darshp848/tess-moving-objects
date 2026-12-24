"""Cached downloads for part 2a. At most 4 requests at a time per process, timeouts, backoff, generic client name.
fetch.py runs as ONE process at a time, so the limit holds for the host too."""
import os, re, sys, time, threading, hashlib, requests
B = '/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad/'; W = B + 'dl2a/'; RAW = W + 'raw/'
LEAD = B + 'wt/lead/'
os.environ['TESS_KNOWN_CACHE'] = W + 'known'
sys.path[:0] = [LEAD, LEAD + 'tools/b', LEAD + 'results/followup/code/n1']
UA = {'User-Agent': 'research-script/1.0'}; SEM = threading.BoundedSemaphore(4); tl = threading.local()
class Ans:
    def __init__(s, c): s.content = c; s.text = c.decode('latin1'); s.ok = True; s.status_code = 200
def get(url, params=None, timeout=40, tries=7, **k):
    """Content of one file, from disk if it was fetched before. A 404 is remembered."""
    tag = os.path.basename(url) + ('' if not params else '_' + hashlib.md5(repr(sorted(params.items())).encode()).hexdigest()[:10]); f = RAW + tag
    if os.path.exists(f):
        c = open(f, 'rb').read()
        if c == b'404': raise RuntimeError('404')
        return Ans(c)
    err = ''
    for i in range(tries):
        try:
            with SEM:
                if not hasattr(tl, 's'): tl.s = requests.Session()
                r = tl.s.get(url, params=params, timeout=(8, 40), headers=UA)
            if r.status_code == 404: open(f, 'wb').write(b'404'); raise RuntimeError('404')
            if r.status_code == 200 and r.content[:6] == b'SIMPLE': t = f + f'.{os.getpid()}.{threading.get_ident()}'; open(t, 'wb').write(r.content); os.replace(t, f); return Ans(r.content)
            err = f'{r.status_code} {r.text[:80]}'
        except requests.RequestException as e: err = type(e).__name__; tl.s = requests.Session()
        time.sleep(1 + 2 * i)
    raise RuntimeError('download ' + err)
def base(image):
    m = re.match(r'(ztf_(\d{4})(\d{4})(\d{6})_.*?)(_sciimg.*)?$', image); return 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s' % (m[2], m[3], m[4], m[1])
def par(ra, de, half): return dict(center=f'{ra:.6f},{de:.6f}', size=f'{2 * half + 30}arcsec', gzip='false')
def diff(image, ra, de, half): return get(base(image) + '_scimrefdiffimg.fits.fz', par(ra, de, half)).content
def psf(image): return get(base(image) + '_diffimgpsf.fits').content
