"""Session G: sources in the viewer CCD images of one night inside the 95% region of a TESS-only orbit cloud.
s28_scan.py KEY [NIGHT]   Step A: which CCDs of that night cover the region (viewer exposure lists along the ellipse). Step B: star-like sources with S/N >= 5
on each CCD (p2_lib.Img over the whole CCD), kept if inside chi2 < 9 of the cloud at that exposure's time. Saves /root/work/g_b28/KEY_det.pkl. Rule: s0028_1_3_rules_G.txt."""
import sys, os, pickle, json, numpy as np, p2_lib as L
L.W = '/root/work/g_b28/'; L.pix.D = L.W + 'img/'
k = sys.argv[1]; night = sys.argv[2] if len(sys.argv) > 2 else '201107'; S, im = pickle.load(open(L.W + k + '.pkl', 'rb'))
def frame(ra, de):
    a0, d0 = np.median(ra), np.median(de); cd = np.cos(np.radians(d0)); X = np.array([(ra - a0) * cd, de - d0]) * 3600; C = np.cov(X) + 4 * np.eye(2); w, v = np.linalg.eigh(C); return a0, d0, cd, C, np.sqrt(w), v
ref = im[0]; a0, d0, cd, C, w, v = frame(*ref[3]); print(k, 'reference', ref[0], 'centre %.5f %.5f axes %.0f x %.0f arcsec' % (a0, d0, w[1], w[0]), flush=True)
# step A: CCDs
ccds = {}
for u in np.arange(-2.6, 2.61, 0.2):
    for t in (-1.5, 0, 1.5):
        e, n = u * w[1] * v[:, 1] + t * w[0] * v[:, 0]; ra, de = a0 + e / 3600 / cd, d0 + n / 3600
        try: l = L.lst(ra, de)
        except Exception as x: print('  list failed at', round(ra, 4), round(de, 4), str(x)[:60]); continue
        for i, (lay, c, b) in l.items():
            if i[4:10] == night: ccds.setdefault((i, lay, c), b)
print('  CCD images of the night that touch the region:', len(ccds), sorted({i for i, _, _ in ccds}), flush=True)
times = {i[:17]: (m, p) for i, m, b, p in im}; det = []; info = []
for (i, lay, c), b in sorted(ccds.items()):
    m, (ra, de) = times.get(i[:17], (ref[1], ref[3])); A0, D0, CD, Ci, wi, vi = frame(ra, de); iv = np.linalg.inv(Ci)   # exposures of other nights (reference for fixed sources) use the cloud of the first listed exposure; A0, D0, CD, Ci, wi, vi = frame(ra, de); iv = np.linalg.inv(Ci)
    try: a, wc, hd = L.pix.ccd(lay, c)
    except Exception as x: print('  ', i, c, 'download failed', str(x)[:60]); continue
    ny, nx = a.shape; rc, dc = wc.all_pix2world(nx / 2, ny / 2, 0); I = L.Img(lay, c, float(rc), float(dc), 2200)
    if not I.ok: continue
    z, zk = I.zp(); n_all = n_in = 0; E = (I.R - A0) * CD * 3600; N = (I.Dc - D0) * 3600; q = E * E * iv[0, 0] + 2 * E * N * iv[0, 1] + N * N * iv[1, 1]; cover = float((q < 5.99).sum()) * L.PS**2
    for x, y, sn, r_, d_ in I.peaks(5.):
        n_all += 1; e_, n_ = (r_ - A0) * CD * 3600, (d_ - D0) * 3600; chi = float(np.array([e_, n_]) @ iv @ np.array([e_, n_]))
        if chi > 9: continue
        f = I.fit(x, y)
        if f is None or not .7 < f['width_ratio'] < 1.3: continue
        n_in += 1; t = float(hd.get('EXPTIME', 0) or 0); mag = float(z - 2.5 * np.log10(f['flux'] / (t if zk == 'MAGZERO' and t > 0 else 1))) if z and f['flux'] > 0 else np.nan
        det.append(dict(exp=i[:17], ccd=c, layer=lay, mjd=m, ra=f['ra'], dec=f['dec'], sn=sn, fsn=f['sn'], mag=mag, chi=chi, wr=f['width_ratio']))
    info.append(dict(exp=i[:17], ccd=c, layer=lay, depth=I.depth5(), fwhm=I.sig * 2.355 * L.PS, cover_sqarcsec=cover, exptime=hd.get('EXPTIME'))); print('  ', i[:17], c, 'fwhm %.2f depth %s' % (I.sig * 2.355 * L.PS, None if I.depth5() is None else round(I.depth5(), 2)), 'peaks %d, star-like in region %d, region covered %.0f sq arcsec' % (n_all, n_in, cover), flush=True)
    del I
    pickle.dump(dict(det=det, info=info, ref=ref[0]), open(L.W + k + '_det_%s.pkl' % night, 'wb'))
print('  95%% region area %.0f sq arcsec' % (np.pi * 5.99 * w[0] * w[1]))
