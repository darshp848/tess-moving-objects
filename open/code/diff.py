"""Search in difference images: this chip minus a chip of the same sky and band from another night, widths and fluxes matched on stars. Recovers objects that sit on faint stars.
diff.py NO KEY [KEY ...] : for each exposure the sources of S/N >= 5 in the cloud of the peak, and the share of planted stars (V of TESS + 0.7 mag) that come back at S/N >= 5."""
import sys, os, json, numpy as np, cloud, decam
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, binary_dilation
W = os.environ['OPEN_WORK']
def sub(C, D):
    """C minus D on the pixels of C."""
    ny, nx = C.a.shape; g = np.mgrid[0:ny + 63:64, 0:nx + 63:64]; r = C.w.all_pix2world(np.c_[g[1].ravel(), g[0].ravel()], 0); p = D.w.all_world2pix(r, 0, quiet=True); n = g.shape[1:]; f = np.indices((ny, nx)) / 64.
    X = map_coordinates(p[:, 0].reshape(n), f, order=1, mode='nearest'); Y = map_coordinates(p[:, 1].reshape(n), f, order=1, mode='nearest'); d = map_coordinates(D.a, [Y, X], order=1, cval=0).astype(np.float32); b = map_coordinates(D.bad.astype(np.float32), [Y, X], order=1, cval=1) > .02
    a = np.where(C.bad, 0, C.a); q = C.sig**2 - D.sig**2 - .08; s = np.sqrt(abs(q))
    if q > 0: d = gaussian_filter(np.where(b, 0, d), s); ref = C.sig
    else: a = gaussian_filter(a, s); ref = D.sig
    bad = C.bad | b; bad = binary_dilation(bad, iterations=2); G1 = gaussian_filter(np.where(bad, 0, a), ref); G2 = gaussian_filter(np.where(bad, 0, d), ref); pk = (G1 == maximum_filter(G1, 21)) & (G1 > 30 * 1.4826 * np.median(abs(G1[::37, ::37] - np.median(G1[::37, ::37])))) & ~bad & (G2 > 0) & (C.a < 2.5e4); k = np.median(G1[pk] / G2[pk]) if pk.sum() > 10 else np.nan
    # scale in tiles, zero point and transparency change slowly over the chip
    d = a - k * d; d[bad] = 0; import warnings; warnings.filterwarnings('ignore'); from sep import Background; B = Background(d.astype(np.float32).copy(order='C'), mask=bad, bw=32, bh=32); d = d - B.back(); G = gaussian_filter(d, ref); t = 64; H, Wd = ny // t, nx // t; q_ = np.where(bad, np.nan, G)[:H * t, :Wd * t].reshape(H, t, Wd, t).transpose(0, 2, 1, 3).reshape(H, Wd, -1); mad = 1.4826 * np.nanmedian(abs(q_ - np.nanmedian(q_, 2, keepdims=True)), 2); mad = np.where(np.isfinite(mad) & (mad > 0), mad, np.nanmedian(mad)); base = map_coordinates(mad, np.indices((ny, nx)) / t - .5, order=1, mode='nearest'); sg = np.sqrt(base**2 + (.04 * np.maximum(k * G2, 0))**2)          # noise by tile, plus 4% of the light of any star under it
    return d, G / sg, sg, bad, ref, float(k), int(pk.sum())
def run(no, key, nref=2, V=None, fitted=None, images=None):
    """fitted = OBS file: the region is then that of the orbit through TESS and OBS, images = the list written by years.py."""
    C0 = cloud.Cloud(no, n=4000, span=80)
    if fitted:
        import orbfit; e = [q for q in json.load(open(images)) if key in q['image']][0]; e['chips'] = [[c[0], c[1], 0, c[3]] for c in e['chips']]; e['day'] = e['mjd'] - C0.mjd0; zp0 = {}
    else: e = [q for q in json.load(open(W + '/ccds.json'))[no] if key in q['image']][0]
    e = dict(e); V = V or C0.o['V']; m = e['mjd'] + e['exptime'] / 172800; A, D0 = C0.places(m, 'decam') if not fitted else orbfit.where(orbfit.fit(C0, [tuple(o) for o in json.load(open(fitted))]), [m], ['decam'], n=3000)[0][4:]; b = e['filt']; res = []
    for cn, ex, _, sh in e['chips']:
        if sh < .03: continue
        C = decam.Chip(f'decam-{ex}-{cn}', 25.); C.zp = decam.zeropoint(C, b); xy = C.pix(A, D0); ny, nx = C.a.shape; on = (xy[:, 0] > 15) & (xy[:, 0] < nx - 15) & (xy[:, 1] > 15) & (xy[:, 1] < ny - 15); L = [q for q in decam.listing(np.median(A[on]), np.median(D0[on])) if abs(q[2] - e['mjd']) > .6]; S = [q for q in L if q[1] == b] or [q for q in L if q[1] in 'griz']; by = {}; [by.setdefault(int(q[2] - .1), q) for q in sorted(S, key=lambda q: -q[3])]; S = list(by.values())[:7]; T_ = []; M = []
        for q in S:
            try: T = decam.Chip(q[0])
            except Exception as x: print('   ref failed', q[0], repr(x)[:80]); continue
            if T.sig < 1.35 * C.sig: T_.append((q, T))                       # a blurred comparison image spoils the difference
            if len(T_) >= 4: break
        for q, T in T_: M.append((q, *sub(C, T)))
        M.sort(key=lambda t: np.nanmedian(np.where(t[4], np.nan, t[3])[::29, ::29]) + 5 * np.mean(t[4][::29, ::29])); M = M[:3]
        if not M: print(no, key, cn, 'no other night'); continue
        # the deepest usable comparison decides; a second one may only throw a source out (under 2.5 there)
        sn = np.full(C.a.shape, np.nan); sg = np.full(C.a.shape, np.nan)
        for t in M: z = np.isnan(sn) & ~t[4]; sn[z] = t[2][z]; sg[z] = t[3][z]
        for t in M[1:]: z = ~t[4] & (t[2] < 2.5) & (sn >= 5) & (sn * sg / t[3] > 5); sn[z] = 0
        mask = np.isnan(sn); sn = np.nan_to_num(sn, nan=-9); d = M[0][1]; sg = np.nan_to_num(sg, nan=9e9); ref = max(t[5] for t in M); pk = np.argwhere((sn == maximum_filter(sn, 7)) & (sn >= 5)); pk = pk[(pk[:, 0] > 10) & (pk[:, 1] > 10) & (pk[:, 0] < ny - 10) & (pk[:, 1] < nx - 10)]; r = C.w.all_pix2world(pk[:, ::-1], 0); chi, near, _ = decam.inside(r[:, 0], r[:, 1], A, D0); f1 = 1 / (4 * np.pi * ref**2); k = chi < 16; out = []
        for (j, i), (ra, de), q in zip(pk[k], r[k], chi[k]):
            mg = C.zp - 2.5 * np.log10(sn[j, i] * sg[j, i] / f1 / C.exp); under = C.a[j, i] / C.rms; out.append((round(float(ra), 5), round(float(de), 5), round(float(sn[j, i]), 1), round(float(mg), 2), round(float(q), 1), round(float(under))))
        rng = np.random.default_rng(1); u = rng.choice(np.where(on)[0], 200); fl = C.exp * 10**(.4 * (C.zp - (V + decam.COL[b] + .7))) * f1; I, Jy = np.rint(xy[u]).astype(int).T; ok = ~mask[Jy, I]; add = fl / sg[Jy, I]; pr = np.mean(ok & (sn[Jy, I] + add >= 5) & (sn[Jy, I] > -4))
        near_ = [o for o in out if abs(o[3] - (V + decam.COL[b])) < 1.3]; print(f"{no} {e['image'].split('/')[-1][:20]} {b} day {e['day']:+.1f} chip {cn} share {on.mean():.2f} against {[(t[0][0], t[0][1], 'stars %d' % t[7]) for t in M]} median noise {np.nanmedian(sg[sg < 1e9]):.2f} star {fl:.1f} planted {pr:.3f} of the part on the chip; sources in the cloud {len(out)}, right brightness {len(near_)}: {near_[:8]}; on the whole chip {len(pk)}", flush=True); res.append((float(on.mean() * pr), near_, m))
    return res
if __name__ == '__main__':
    a = sys.argv
    if a[2] == 'fit': json.dump([run(a[1], k, fitted=a[3], images=a[4]) for k in a[5:]], open(f'{W}/{a[1]}_difffit.json', 'w'))
    else:
        for k in a[2:]: run(a[1], k)
