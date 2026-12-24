"""Cached downloads for part 2a. At most 4 requests at a time per process, timeouts, backoff, generic client name.
The four slots are shared by all processes of part 2a."""
import os, re, sys, time, threading, hashlib, requests
B = '/tmp/claude-0/-home-user-tess-moving-objects/e10fe077-4a75-5228-b0cb-12b4d2989204/scratchpad/'; W = B + 'dl2a/'; RAW = W + 'raw/'
LEAD = B + 'wt/lead/'
os.environ['TESS_KNOWN_CACHE'] = W + 'known'
sys.path[:0] = [LEAD, LEAD + 'tools/b', LEAD + 'results/followup/code/n1']
UA = {'User-Agent': 'research-script/1.0'}; tl = threading.local()
class Slots:
    """SLOTS in the environment gives a process its share of the slots. Four slots shared by all processes of part 2a (file locks), so that IRSA never gets more than 4 requests at a time from here."""
    def __enter__(s):
        import fcntl
        while True:
            for i in map(int, os.environ.get('SLOTS', '0,1,2,3').split(',')):
                f = open(W + f'slot{i}', 'w')
                try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); tl.f = f; return
                except OSError: f.close()
            time.sleep(.05)
    def __exit__(s, *a): tl.f.close()
SEM = Slots()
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
def ztf_list(place, lo, hi, step=4.):
    """As lib.ztf_list of the published N1 code (same steps, same flag), but with the dates in the query, which IRSA answers two to three times faster."""
    import csv, io, numpy as np
    from concurrent.futures import ThreadPoolExecutor
    g = np.arange(lo + step / 2, hi + step / 2, step); out = {}; bad = []
    def one(m):
        ra, de = place(m)
        for k in range(8):
            try:
                with SEM:
                    if not hasattr(tl, 's'): tl.s = requests.Session()
                    r = tl.s.get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', params=dict(POS=f'{ra:.5f},{de:.5f}', ct='csv', COLUMNS='obsjd,infobits,filefracday,field,filtercode,ccdid,imgtypecode,qid,exptime,maglimit', WHERE=f'obsjd>{m+2400000.5-step/2-.001:.4f} AND obsjd<{m+2400000.5+step/2+.001:.4f}'), timeout=(10, 45), headers=UA)
                if r.ok and 'obsjd' in r.text: return m, [x for x in csv.DictReader(io.StringIO(r.text)) if abs(float(x['obsjd']) - 2400000.5 - m) <= step / 2 and int(x['infobits']) < 33554432]
            except requests.RequestException: tl.s = requests.Session()
            time.sleep(1 + k)
        return m, None
    with ThreadPoolExecutor(4) as p:
        for i, (m, L) in enumerate(p.map(one, g)):
            if i % 10 == 0: print(time.strftime('%T'), 'list', i, len(g), len(out), flush=True)
            if L is None: bad.append(float(m)); continue
            for x in L: im = f"ztf_{x['filefracday']}_{int(x['field']):06d}_{x['filtercode']}_c{int(x['ccdid']):02d}_o_q{x['qid']}_sciimg.fits"; out[im] = dict(image=im, mjd=float(x['obsjd']) - 2400000.5, filt=x['filtercode'], exptime=float(x['exptime']), maglim=float(x['maglimit']))
    return sorted(out.values(), key=lambda r: r['mjd']), bad
