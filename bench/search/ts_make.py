"""Small cut-outs in the TESSCut file format for the function runRealTessShiftAndStack (repository tess-tno-shift-stack, not copied).
One 19 x 19 px cut-out (the size its own campaign uses) round every fake (random offset up to 4 px), and as many at random places
without fakes. Each 1 h bin is written twice, 0.25 h either side of its middle, so that the program's 2-frame bins are exactly our 1 h means."""
import sys, json, zipfile, io, numpy as np
sys.path.insert(0, '/opt/b/ours')
from astropy.io import fits
from search.load import get_wcs
n = sys.argv[1]; sd = int(sys.argv[2]); D = f'/opt/b/data/{n}'; m = json.load(open(D + '/meta.json')); R = json.load(open(D + '/region.json')); c = R['cut']; w = get_wcs(m); t = np.array(m['btjd'])
F = json.load(open(D + '/fakes.json'))['fakes']; A, B = np.load(D + '/cube_fakes.npy', mmap_mode='r'), np.load(D + '/cube_nofakes.npy', mmap_mode='r'); ref = np.load(D + '/ref.npy'); r = np.random.default_rng(sd); S = 19; H = 9; out = []
def cut(C, cx, cy, name):
    i0, j0 = cy - H - c['y0'], cx - H - c['x0']; X = np.array(C[:, i0:i0 + S, j0:j0 + S], 'f4') + ref[i0:i0 + S, j0:j0 + S]; X = np.repeat(X, 2, 0); tt = np.repeat(t, 2) + np.tile([-.25 / 24, .25 / 24], len(t)); k = len(tt); z = np.zeros((k, S, S), 'f4'); dim = f'({S},{S})'; p = S * S
    col = [fits.Column('TIME', 'D', array=tt), fits.Column('TIMECORR', 'E', array=np.zeros(k)), fits.Column('CADENCENO', 'J', array=np.arange(k)), fits.Column('RAW_CNTS', f'{p}J', dim=dim, array=z.astype('i4')), fits.Column('FLUX', f'{p}E', dim=dim, array=X),
           *[fits.Column(q, f'{p}E', dim=dim, array=z) for q in ('FLUX_ERR', 'FLUX_BKG', 'FLUX_BKG_ERR')], fits.Column('QUALITY', 'J', array=np.zeros(k, 'i4'))]
    h1 = fits.BinTableHDU.from_columns(col); h2 = fits.ImageHDU(np.ones((S, S), 'i4')); a, d = w.all_pix2world([[cx, cy], [cx + 1, cy], [cx, cy + 1]], 0).T; cd = np.cos(np.deg2rad(d[0]))
    for q, v in dict(CRPIX1=H + 1., CRPIX2=H + 1., CRVAL1=a[0], CRVAL2=d[0], CD1_1=(a[1] - a[0]) * cd, CD1_2=(a[2] - a[0]) * cd, CD2_1=d[1] - d[0], CD2_2=d[2] - d[0]).items(): h2.header[q] = float(v)
    b = io.BytesIO(); fits.HDUList([fits.PrimaryHDU(), h1, h2]).writeto(b)
    with zipfile.ZipFile(f'/opt/b/search/ts/{n}_{name}.zip', 'w', zipfile.ZIP_STORED) as q: q.writestr('a.fits', b.getvalue())
    J = np.array([[(a[1] - a[0]) * cd, (a[2] - a[0]) * cd], [d[1] - d[0], d[2] - d[0]]]) * 3600 / 24      # px/day -> arcsec/h
    out.append(dict(name=name, cx=int(cx), cy=int(cy), J=J.tolist()))
for f in F: dx, dy = r.integers(-4, 5, 2); cut(A, int(round(f['x'])) + dx, int(round(f['y'])) + dy, f'f{f["id"]:03d}')
for k in range(240): x, y = r.integers(16, 1024 - 16, 2); cut(B, R['x0'] + x, R['y0'] + y, f'e{k:03d}')
json.dump(out, open(f'/opt/b/search/ts/{n}_list.json', 'w'))
