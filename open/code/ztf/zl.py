"""ZTF image lists and cutouts for an orbit cloud. IRSA only (the public bucket holds no difference images).
list_(C, days) -> images (one row per quadrant) whose footprint holds the middle of the cloud."""
import os, io, re, csv, time, json, threading, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
UA = {'User-Agent': 'astro-research-client/1.0'}; SEM = threading.Semaphore(int(os.environ.get('NCON', 2))); TT = time.time(); tl = threading.local(); VERB = bool(os.environ.get('ZVERB'))
def get(u, params=None, tries=int(os.environ.get('TRIES', 10)), timeout=60):
    e = ''
    for k in range(tries):
        if not hasattr(tl, 's'): tl.s = requests.Session()
        try:
            with SEM: r = tl.s.get(u, params=params, headers=UA, timeout=(4, timeout))
            if r.status_code == 200: return r
            e = 'HTTP %d' % r.status_code
            if r.status_code in (400, 401, 403, 404): break
        except requests.RequestException as x: e = type(x).__name__; tl.s = requests.Session()
        if VERB: print('  retry', k, e, flush=True)
        time.sleep(20 if '503' in e or '429' in e else min(10, 1 + k))
    raise RuntimeError(e)
def mid(C, t):
    ra, de = C.places(t, 'ztf'); r0 = np.median((ra - ra[0] + 180) % 360 - 180) + ra[0]; d0 = np.median(de); return r0 % 360, d0, ((ra - r0 + 180) % 360 - 180) * np.cos(np.radians(d0)) * 3600, (de - d0) * 3600
def inside(ra, de, r):
    c = np.cos(np.radians(de)); x = [((float(r['ra%d' % k]) - ra + 180) % 360 - 180) * c for k in (1, 2, 3, 4)]; y = [float(r['dec%d' % k]) - de for k in (1, 2, 3, 4)]
    s = [x[k] * y[(k + 1) % 4] - x[(k + 1) % 4] * y[k] for k in range(4)]; return all(v > 0 for v in s) or all(v < 0 for v in s)
def list_(C, days, t0=None, step=4., inner=0, cols='obsjd,field,ccdid,qid,filtercode,filefracday,imgtypecode,exptime,maglimit,seeing,infobits,ra,dec,ra1,dec1,ra2,dec2,ra3,dec3,ra4,dec4'):
    t0 = t0 or C.mjd0; W = np.arange(-days, days, step); W = W[(W < -inner) | (W + step > inner)]
    def q(a):
        f = os.environ['S'] + '/ztf/lists/w_%s_%d_%d.csv' % (C.no, round(t0 + a), step)
        if os.path.exists(f): return list(csv.DictReader(open(f)))
        P = [mid(C, t0 + a + h)[:2] for h in (0, step / 2, step)]; c = np.cos(np.radians(P[1][1])); sz = 2 * max(max(abs((p[0] - P[1][0] + 180) % 360 - 180) * c, abs(p[1] - P[1][1])) for p in P) + .02
        t = get('https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci', dict(POS='%.5f,%.5f' % P[1], SIZE='%.4f' % sz, INTERSECT='OVERLAPS', COLUMNS=cols, ct='csv', WHERE='obsjd>=%.5f AND obsjd<%.5f' % (t0 + a + 2400000.5, t0 + a + step + 2400000.5)), timeout=100, tries=40).text
        open(f, 'w').write(t)
        if VERB: print('  window', a, len(t), '%.0fs' % (time.time() - TT), flush=True)
        return list(csv.DictReader(io.StringIO(t)))
    for a in W: mid(C, t0 + a)          # keep the orbit integration out of the threads
    with ThreadPoolExecutor(4) as ex: R = [r for x in ex.map(q, W) for r in x]
    out = {}
    for r in R:
        t = float(r['obsjd']) - 2400000.5 + float(r['exptime']) / 172800; a, d, _, _ = mid(C, t)
        if inside(a, d, r): f = r['filefracday']; n = 'ztf_%s_%06d_%s_c%02d_%s_q%s' % (f, int(r['field']), r['filtercode'], int(r['ccdid']), r['imgtypecode'], r['qid']); out[n] = dict(name=n, t=t, f=r['filtercode'], mlim=float(r['maglimit'] or 0), see=float(r['seeing'] or 9), exp=float(r['exptime']), info=int(r['infobits'] or 0))
    return sorted(out.values(), key=lambda r: r['t'])
def url(n, suf): f = n.split('_')[1]; return 'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/%s/%s/%s/%s_%s' % (f[:4], f[4:8], f[8:], n, suf)
