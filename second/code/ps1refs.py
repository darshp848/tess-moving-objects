"""Cutouts (240 arcsec) of Pan-STARRS stacks (g, r, i, z) and other-night warps at every place, read by HTTP ranges. ps1refs.py WORKDIR K N"""
import sys, os, io, json, csv, re, time, requests, numpy as np, warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from concurrent.futures import ThreadPoolExecutor as TP
W = sys.argv[1] + '/'; UA = {'User-Agent': 'python-astro-client/1.0'}; pr = {}; B = 'https://ps1images.stsci.edu'
for v in json.load(open('second/predicted.json')).values(): pr.update(v['places'])
class R(io.RawIOBase):
    def __init__(s, u): s.u, s.p, s.c, s.s = u, 0, {}, requests.Session(); r = s.get(0); s.n = int(r.headers['Content-Range'].split('/')[1])
    def get(s, k):
        for t in range(4):
            try:
                r = s.s.get(s.u, headers={**UA, 'Range': f'bytes={k*262144}-{(k+1)*262144-1}'}, timeout=(10, 40))
                if r.status_code == 206: s.c[k] = r.content; return r
            except requests.RequestException: pass
            time.sleep(2 + 4 * t)
        raise OSError('range ' + s.u)
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def readinto(s, b):
        k = s.p // 262144
        if s.p >= s.n: return 0
        if k not in s.c: s.get(k)
        d = s.c[k][s.p - k * 262144:][:len(b)]; b[:len(d)] = d; s.p += len(d); return len(d)
def cut(u, ra, de, f, h=480):
    if os.path.exists(f): return
    H = fits.open(io.BufferedReader(R(u), 65536)); q = H[1]; w = WCS(q.header); x, y = map(float, w.all_world2pix(ra, de, 0)); x0, y0 = int(max(0, x - h)), int(max(0, y - h)); d = q.section[y0:int(y + h), x0:int(x + h)]
    hd = w[y0:y0 + d.shape[0], x0:x0 + d.shape[1]].to_header()
    for k in ('BOFFSET', 'BSOFTEN', 'MJD-OBS', 'EXPTIME'):
        if k in q.header: hd[k] = q.header[k]
    fits.writeto(f, np.asarray(d, np.float32), hd, overwrite=True)
def job(g):
    p = pr[g['id']]; f = W + f"cat/fn_{g['id']}.csv"
    try:
        if not os.path.exists(f):
            r = requests.get(B + '/cgi-bin/ps1filenames.py', params=dict(ra='%.6f' % p['ra'], dec='%.6f' % p['dec'], filters='griz', type='stack,warp', sep='comma'), headers=UA, timeout=60); r.raise_for_status(); open(f, 'w').write(r.text)
        L = list(csv.DictReader(open(f))); C = [q for q in L if q['type'] == 'stack' and q['filter'] in 'ri']
        if 'wrp' in g['id']:
            b = re.search(r'wrp\.(\w)\.', g['id']).group(1); me = float(g['id'].split('.')[-1].replace('_', '.')); N = {}
            for q in L:
                if q['type'] == 'warp' and q['filter'] == b and abs(float(q['mjd']) - me) > .5: N.setdefault(int(float(q['mjd'])), []).append(q)
            C += [v[0] for k, v in sorted(N.items())[:5]]
        for q in C:
            try: cut(B + q['filename'], p['ra'], p['dec'], W + f"ref/{g['id']}__{q['type']}_{q['filter']}_{q['mjd']}.fits")
            except Exception as e: print('FAILED', q['shortname'], repr(e)[:150], flush=True)
        return g['id'], len(C)
    except Exception as e: print('FAILED', g['id'], repr(e)[:150], flush=True)
I = json.load(open('second/images.json')); k, n = int(sys.argv[2]), int(sys.argv[3])
for g in I[k::n]: print(job(g), flush=True)
