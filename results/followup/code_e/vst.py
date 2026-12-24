"""p4 in VST OmegaCAM 25 s images of 8 and 9 March 2020 (raw files): overscan, local background, astrometry on NSC DR2 / Gaia, sources along the orbit line."""
import sys, pickle, os, numpy as np, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/root/work/fu13'); from nsc import q
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter, maximum_filter, median_filter; from scipy.spatial import cKDTree
import p4w, nbody
D = '/root/work/fu13/vst/'; F = dict(r0308='2020-03-08T08:36:23.640', i0308='2020-03-08T08:52:47.852', r0309='2020-03-09T05:39:05.971', i0309='2020-03-09T05:54:26.874'); T = dict(r0308=58916.358606941, i0308=58916.369998287, r0309=58917.235485784, i0309=58917.246144373)
A0, D0 = 243.06, -29.033
def cat():
    if not os.path.exists(D + 'cat.pkl'):
        n = q(f"SELECT ra,dec,rmag,imag,gmag,ndet FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{A0},{D0},0.17)"); g = q(f"SELECT ra,dec,phot_g_mean_mag,pmra,pmdec FROM gaia_dr3.gaia_source WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{A0},{D0},0.17)"); pickle.dump((n, g), open(D + 'cat.pkl', 'wb'))
    return pickle.load(open(D + 'cat.pkl', 'rb'))
TP = lambda r, d: np.c_[(np.asarray(r, float) - A0) * np.cos(np.radians(D0)) * 3600 * np.cos(np.radians(np.asarray(d, float))) / np.cos(np.radians(D0)), (np.asarray(d, float) - D0) * 3600]
def load(k, i, G, Gm):
    with fits.open(D + F[k] + '.fz') as h: a = h[i].data.astype('f4'); w = WCS(h[i].header)
    a = a - np.median(a[:, 5:40], 1)[:, None]; a = a[105:4095, 50:2094]; b = median_filter(a[::8, ::8], 9); b = np.kron(b, np.ones((8, 8), 'f4'))[:a.shape[0], :a.shape[1]]; b = np.pad(b, ((0, a.shape[0] - b.shape[0]), (0, a.shape[1] - b.shape[1])), 'edge'); sky = np.median(b); a = a / b * sky - sky
    s = gaussian_filter(a, 1.7); sd = 1.48 * np.median(abs(s)); pk = np.argwhere((s == maximum_filter(s, 9)) & (s > 6 * sd)); fl = s[pk[:, 0], pk[:, 1]]; r, d = w.all_pix2world(pk[:, 1] + 50, pk[:, 0] + 105, 0); X = TP(r, d)
    # offset by voting with bright stars, then affine
    b1 = X[np.argsort(-fl)[:400]]; b2 = G[Gm < np.sort(Gm)[min(len(Gm) - 1, 1500)]]; df = (b2[None] - b1[:, None]).reshape(-1, 2); df = df[(abs(df) < 40).all(1)]; H, ex, ey = np.histogram2d(*df.T, bins=80, range=[[-40, 40]] * 2); u = np.unravel_index(H.argmax(), H.shape); of = np.array([ex[u[0]] + .5, ey[u[1]] + .5]); t = cKDTree(G); M = None; pxy = pk[:, ::-1].astype(float); Y = X + of; tol = 1.5
    for _ in range(6):
        dd, j = t.query(Y); ok = dd < tol; B = np.c_[np.ones(ok.sum()), pxy[ok], pxy[ok, :1] * pxy[ok, 1:], pxy[ok]**2]; M = np.linalg.lstsq(B, G[j[ok]], rcond=None)[0]; Y = np.c_[np.ones(len(pxy)), pxy, pxy[:, :1] * pxy[:, 1:], pxy**2] @ M; tol = max(.4, tol * .6)
    print(k, i, 'sky %.0f, matched %d of %d, offset %s, rms %.3f arcsec, votes %d' % (sky, ok.sum(), len(pk), of, dd[ok].std() + dd[ok].mean(), H.max())); return a, M
def main(nm='p4three', tol=6.):
    n, g = cat(); Gx = TP([x['ra'] for x in g], [x['dec'] for x in g]); Gm = np.array([float(x['phot_g_mean_mag'] or 99) for x in g]); Nx = TP([x['ra'] for x in n], [x['dec'] for x in n]); allc = cKDTree(np.r_[Gx, Nx]); rm = {b: np.array([float(x[b + 'mag']) for x in n]) for b in 'ri'}; f = p4w.orb(nm); P, _ = nbody.where(f, [T[k] + 12.5 / 86400 for k in F], 1500, nbody.code('VST')); out = {}
    print('catalogue', len(n), 'NSC', len(g), 'Gaia; NSC with r', (rm['r'] < 90).sum(), 'i', (rm['i'] < 90).sum())
    for k, (ra, de) in zip(F, P):
        C = TP(ra, de); m = C[0]; V = np.cov(C.T) + .09 * np.eye(2); iv = np.linalg.inv(V); L = []
        for i in (15, 16):
            a, M = load(k, i, Gx, Gm); best = None
            for sg in (1.2, 1.5, 1.8, 2.2, 2.8): pass
            sg = 1.9 if k.endswith('0308') else 1.6; s = gaussian_filter(a, sg); sd = 1.48 * np.median(abs(s - np.median(s))); s = s / sd; pk = np.argwhere((s == maximum_filter(s, 7)) & (s > 4)); Y = np.c_[np.ones(len(pk)), pk[:, ::-1], pk[:, 1:] * pk[:, :1], pk[:, ::-1]**2] @ M; b = k[0]; dd, j = cKDTree(Nx).query(Y); ok = (dd < .4) & (rm[b][j] < 20.5) & (rm[b][j] > 17.5); pkv = s[pk[:, 0], pk[:, 1]]
            if ok.sum() > 5: zp = np.median(rm[b][j[ok]] + 2.5 * np.log10(pkv[ok])); print('    5 sigma depth %s %.2f from %d stars' % (b, zp - 2.5 * np.log10(5), ok.sum()))
            else: zp = np.nan; print('    no', b, 'zero point', ok.sum())
            c = np.einsum('ni,ij,nj->n', Y - m, iv, Y - m); near = allc.query(Y)[0]
            for z in np.flatnonzero(c < 40):
                y, x = pk[z]; q0 = a[max(0, y - 5):y + 6, max(0, x - 5):x + 6]; sh = a[y - 1:y + 2, x - 1:x + 2].sum() / max(q0.sum(), 1e-3); L.append((c[z], *(Y[z] - m), pkv[z], near[z], a[y, x] / s[y, x] / sd, i, x, y, *Y[z]))
        out[k] = (m, V, L); print(k, 'line place', m.round(1), 'sources with S/N>4 and chi2<9.2, not in a catalogue (1 arcsec):'); [print('     chi2 %.1f E %.1f N %.1f S/N %.1f nearest catalogue %.1f arcsec sharp %.2f ccd %d x %d y %d' % l[:9]) for l in sorted(L) if l[0] < 9.2 and l[4] > 1.]
    pickle.dump(out, open(D + nm + '_out.pkl', 'wb')); return out
if __name__ == '__main__': main(*sys.argv[1:2])
