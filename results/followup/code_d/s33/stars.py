"""Gaia DR3 stars from VizieR (mirror at CfA), cached; and a mask for the cutouts of steps.Set_."""
import io, csv, numpy as np, requests, time
from zs import D0
RAD = ((11, 20.), (14, 8.), (17, 4.), (20.7, 2.5))


def gaia(ra0, ra1, de0, de1):
    fn = D0 / f'gaia_{ra0:.2f}_{ra1:.2f}_{de0:.2f}_{de1:.2f}.npy'
    if fn.exists(): return np.load(fn)
    for k in range(5):
        try:
            t = requests.get('https://vizier.cfa.harvard.edu/viz-bin/asu-tsv', params={'-source': 'I/355/gaiadr3', '-out': 'RA_ICRS,DE_ICRS,Gmag', '-c': f'{(ra0 + ra1) / 2:.5f} {(de0 + de1) / 2:+.5f}', '-c.bm': f'{(ra1 - ra0) * 60 * np.cos(np.radians(de0)):.2f}x{(de1 - de0) * 60:.2f}', '-out.max': '200000'}, timeout=(10, 100)).text
            G = np.array([[float(v) for v in l.split('\t')] for l in t.splitlines() if l[:1].isdigit() and l.count('\t') == 2 and l.split('\t')[2].strip()]); G = G[G[:, 2] < 20.7]; assert len(G) > 50; print('Gaia stars', len(G)); np.save(fn, G); return G
        except Exception as e: print('Gaia', str(e)[:80], flush=True); time.sleep(3)
    raise SystemExit('no Gaia list')


def mask(s, G):
    """Sets both sums to zero near the stars. Returns the share of pixels lost."""
    H = s.H; g = np.arange(-H, H + 1); z = s.phi > 0; n0 = z.sum(); s.psi, s.phi = s.psi.copy(), s.phi.copy()
    for i in range(len(s.k)):
        x, y = (G[:, 0] - s.ra[i]) * np.cos(np.radians(s.de[i])) * 3600 + H, (G[:, 1] - s.de[i]) * 3600 + H; R = np.array([next(r for m, r in RAD if q <= m) for q in G[:, 2]]); k = (x > -R) & (x < 2 * H + R) & (y > -R) & (y < 2 * H + R); M = np.zeros((2 * H + 1,) * 2, bool)
        for a, b, r in zip(x[k], y[k], R[k]): u0, v0 = max(0, int(a - r)), max(0, int(b - r)); sl = np.s_[v0:max(0, int(b + r + 2)), u0:max(0, int(a + r + 2))]; M[sl] |= (g[u0:max(0, int(a + r + 2))] + H - a)**2 + (g[v0:max(0, int(b + r + 2))][:, None] + H - b)**2 <= r * r
        s.psi[i][M] = 0; s.phi[i][M] = 0
    return 1 - (s.phi > 0).sum() / n0
