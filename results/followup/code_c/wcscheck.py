# star positions against the WCS used by the search, near the peak's path and near the comet's path
import sys, io, re, json, numpy as np, requests; sys.path.insert(0, '/home/user/work/lead'); sys.dont_write_bytecode = True
from search.load import get_wcs; from astropy.io import fits; from astropy.table import Table
meta = json.load(open('/home/user/work/lead/data/small/s0003_1_3/meta.json')); w = get_wcs(meta); B = 'https://stpubdata.s3.amazonaws.com/'
K = json.load(open('/home/user/tess-moving-objects/results/part-c/s0003_1_3_known.json'))['fwd']
sys.path.insert(0,'/home/user/work/fu_fast/code_c'); from g import gaia
G = {}
for i in (0, 2): G[i] = np.unique(np.concatenate([gaia(a, b) for a, b in list(zip(K[i]['track']['ra'], K[i]['track']['dec']))[::2]]), axis=0); print(K[i]['id'], len(G[i]))
for day in ('2018/265', '2018/277', '2018/289'):
    x = requests.get(B, params={'list-type': 2, 'prefix': f'tess/public/ffi/s0003/{day}/1-3/', 'max-keys': 40}, timeout=60).text; ks = [k for k in re.findall(r'<Key>(.*?)</Key>', x) if k.endswith('ffic.fits')]
    if not ks: print(day, 'no frames'); continue
    b = requests.get(B + ks[len(ks) // 2], headers={'Range': 'bytes=0-18200000'}, timeout=120).content; im = fits.open(io.BytesIO(b), ignore_missing_end=True)[1].data[:2048, 44:2092].astype(float)
    for i in G:
        g = G[i]; pm = 2.8 / 3.6e6; a = g[:, 0] + np.nan_to_num(g[:, 2]) * pm; d = g[:, 1] + np.nan_to_num(g[:, 3]) * pm; q = w.all_world2pix(np.c_[a, d], 0); p = w.all_world2pix(np.c_[K[i]['track']['ra'], K[i]['track']['dec']], 0); o = []
        for (X, Y) in q:
            s = np.hypot(p[:, 0][:, None] + (np.roll(p[:, 0], -1) - p[:, 0])[:, None] * np.linspace(0, 1, 9) - X, p[:, 1][:, None] + (np.roll(p[:, 1], -1) - p[:, 1])[:, None] * np.linspace(0, 1, 9) - Y)[:-1].min()
            if s > 60 or not (6 < X < 2040 and 6 < Y < 2040): continue
            cx, cy = int(round(X)), int(round(Y)); c = im[cy - 5:cy + 6, cx - 5:cx + 6]; bg = np.median(c); c = np.clip(c[3:8, 3:8] - bg, 0, None); yy, xx = np.mgrid[-2:3, -2:3]; o.append((cx + (c * xx).sum() / c.sum() - X, cy + (c * yy).sum() / c.sum() - Y))
        o = np.array(o); print(day, ks[len(ks) // 2][-40:], K[i]['id'], 'stars', len(o), 'median star minus WCS (px)', np.median(o, 0).round(2), 'scatter', (1.48 * np.median(abs(o - np.median(o, 0)), 0)).round(2), 'error of median', (1.48*1.25 * np.median(abs(o - np.median(o, 0)), 0)/np.sqrt(len(o))).round(3))
