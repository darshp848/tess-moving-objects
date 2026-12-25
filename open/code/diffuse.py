"""C28 may be a comet: spread-out light inside its cloud in the DECam image of 23 January 2021. Matched filters of 1.5, 3 and 5 arcsec sigma, stars masked with the
source lists of this and other nights; S/N scaled on the same filter at 400 blank places."""
import os, json, numpy as np, cloud, decam, sep
from scipy.ndimage import gaussian_filter, maximum_filter
import sys
no = sys.argv[1]; key = sys.argv[2]; e = [q for q in json.load(open(os.environ['OPEN_WORK'] + '/ccds.json'))[no] if key in q['image']][0]; m = e['mjd'] + e['exptime'] / 172800; C0 = cloud.Cloud(no, n=5000, span=80); A, D = C0.places(m, 'decam')
for cn, ex, _, sh in e['chips']:
    if sh < .05: continue
    C = decam.Chip(f'decam-{ex}-{cn}', 25.); C.zp = decam.zeropoint(C, e['filt']); P, _ = decam.refs_for(np.median(A), np.median(D), e['mjd'], e['filt'], 3); refs = [decam.Chip(p[0]) for p in P]; print(e['image'][:22], e['filt'], 'share', sh, 'refs', [p[0] for p in P])
    o = sep.extract(C.a, 1.5, err=C.rms, mask=C.bad, minarea=5); fixed = np.zeros(len(o), bool); r = C.w.all_pix2world(np.c_[o['x'], o['y']], 0)
    for d in refs:
        xy = np.nan_to_num(d.pix(r[:, 0], r[:, 1]), nan=-99); i, j = np.rint(xy).astype(int).T; my, mx = d.a.shape; ok = (i > 5) & (i < mx - 5) & (j > 5) & (j < my - 5); M = maximum_filter(np.nan_to_num(d.sn, nan=99), 5); v = np.zeros(len(o)); v[ok] = M[j[ok], i[ok]]; fixed |= v > 3.5
    mask = C.bad.copy(); sep.mask_ellipse(mask, o['x'][fixed], o['y'][fixed], o['a'][fixed], o['b'][fixed], o['theta'][fixed], r=4.); xy = C.pix(A, D); ny, nx = C.a.shape
    for s in (1.5, 3., 5.):
        k = s / .262; w = (~mask).astype(np.float32); G = gaussian_filter(np.where(mask, 0, np.clip(C.a, -5 * C.rms, 30 * C.rms)), k); N = gaussian_filter(w, k); S = np.where(N > .45, G / N * np.sqrt(N), np.nan); g = S[np.isfinite(S)][::53]; md = np.median(g); sd = 1.4826 * np.median(abs(g - md)); S = (S - md) / sd; yy, xx = np.mgrid[0:ny:4, 0:nx:4]; s4 = S[::4, ::4]; q = C.w.all_pix2world(np.c_[xx.ravel(), yy.ravel()], 0); chi, near, _ = decam.inside(q[:, 0], q[:, 1], A, D); v = np.where(np.isfinite(s4.ravel()) & (chi < 11.8), s4.ravel(), -9); j = v.argmax(); mag = C.zp - 2.5 * np.log10(max(v[j], .1) * sd * 4 * np.pi * k * k / C.exp)
        pk = s4 == maximum_filter(np.nan_to_num(s4, nan=-9), int(6 * k / 4) + 1); allp = np.sort(s4[pk & np.isfinite(s4)])[::-1]; print('  sigma %.1f": best in the cloud %.1f at %.5f %.5f, about %.1f mag; usable share of the cloud %.2f; peaks on the chip as high: %d of %d' % (s, v[j], *q[j], mag, np.mean(np.isfinite(s4.ravel()[chi < 11.8])), (allp >= v[j]).sum(), len(allp)), flush=True)
