"""For each wanted image: all chips (centres) from the archive's file index, and the share of the uncertainty strip (long axis, 1 sigma s, at angle PA)
that falls on each chip. A DECam chip covers about 0.2985 deg (RA direction) x 0.1493 deg (Dec direction). Index only, no pixels."""
import json, math, sys, time, urllib.request
import numpy as np
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True); T0 = time.time(); H = {'Content-Type': 'application/json', 'User-Agent': 'python-urllib'}; A = 'https://astroarchive.noirlab.edu/api/adv_search/find/?limit=400'
def post(u, d):
    for k in (1, 2):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, data=json.dumps(d).encode(), headers=H), timeout=40).read())
        except Exception as e: err = f"{type(e).__name__} {e} {e.read()[:300] if hasattr(e, 'read') else ''}"
    return err
W = [('c4d_231025_031208', 26.0929, 17.8427, 21, 108), ('c4d_231025_032034', 26.0927, 17.8426, 21, 108), ('c4d_231025_035024', 26.0921, 17.8422, 21, 108), ('c4d_240908_081941', 30.5263, 17.5114, 31, 106),
     ('c4d_241109_022544', 28.7979, 16.6080, 30, 110), ('c4d_241109_023556', 28.7977, 16.6079, 30, 110), ('c4d_170921_053216', 5.0482, 23.5286, 2.4, 105), ('c4d_140813_074705', 353.2785, 25.5664, 25, 99)]
out = []
for n, ra, de, s, pa in W:
    d = f'20{n[4:6]}-{n[6:8]}-{n[8:10]}'; nx = str(np.datetime64(d) + 1)
    f = post(A, {'outfields': ['md5sum', 'archive_filename', 'filesize', 'release_date', 'exposure', 'ifilter', 'dateobs_center', 'ra_center', 'dec_center'], 'search': [['instrument', 'decam'], ['proc_type', 'instcal'], ['prod_type', 'image'], ['dateobs_center', d, nx], ['ra_center', ra - 1.6, ra + 1.6], ['dec_center', de - 1.4, de + 1.4]]})
    if isinstance(f, str): print(n, 'ERROR', f[:300]); continue
    m = [x for x in f[1:] if n in x['archive_filename']]
    if not m: print(n, 'not in the index; that night near the place:', sorted({x['archive_filename'].split('/')[-1][:17] for x in f[1:]})[:8]); continue
    for x in m:
        h = post(A + '&rectype=hdu', {'outfields': ['md5sum', 'hdu:hdu_idx', 'hdu:ra_center', 'hdu:dec_center'], 'search': [['md5sum', x['md5sum'], 'exact']]})
        if isinstance(h, str): print(n, 'HDU ERROR', h[:300]); continue
        t = np.linspace(-2.5, 2.5, 401); w = np.exp(-t * t / 2); w /= w.sum(); E = ra + t * s * math.sin(math.radians(pa)) / 3600 / math.cos(math.radians(de)); N = de + t * s * math.cos(math.radians(pa)) / 3600; got = []
        for r in h[1:]:
            rc, dc = r.get('hdu:ra_center'), r.get('hdu:dec_center')
            if rc is None: continue
            on = (np.abs((E - rc) * math.cos(math.radians(de))) < .1492) & (np.abs(N - dc) < .0746); p = float(w[on].sum())
            if p > .01: got.append({'hdu_idx': r['hdu:hdu_idx'], 'share': round(p, 2), 'ra_c': rc, 'dec_c': dc})
        got.sort(key=lambda g: -g['share']); out.append({**x, 'chips': got, 'n_hdu': len(h) - 1, 'place': [ra, de]})
        print(x['archive_filename'].split('/')[-1], 'public', str(x['release_date'])[:10], round(x['filesize'] / 1e6), 'MB', len(h) - 1, 'chips; strip on:', [(g['hdu_idx'], g['share']) for g in got], f'{time.time() - T0:.0f} s')
json.dump(out, open('s17_plan.json', 'w'), indent=1)
