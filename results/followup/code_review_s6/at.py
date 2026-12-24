"""S/N, flux and magnitude at a given lambda/perp in a stack file, per stack. at.py lam file..."""
import sys, numpy as np
lam0 = float(sys.argv[1])
for f in sys.argv[2:]:
    z = np.load(f); lam = z['lam']; P = z['perp']; i = np.abs(lam - lam0).argmin(); c = np.abs(P) <= 1.5; sl = slice(max(i - 3, 0), i + 4); T = z['SN'][sl][:, c]; k = np.unravel_index(T.argmax(), T.shape); nu = z['num'][sl][:, c][k]; de = z['den'][sl][:, c][k]
    rms = z['SN'][:, np.abs(P) > 10].std(); print(f.split('/')[-1], 'images', len(z['used']), 'S/N near lambda', lam0, ':', round(T.max(), 2), '(map rms', round(rms, 2), '-> corrected', round(T.max() / rms, 2), ') perp', P[c][k[1]], 'lam', round(lam[sl][k[0]], 3), 'mag', round(25 - 2.5 * np.log10(nu / de), 2) if nu > 0 else None, '+-', round(1.0857 * rms / T.max(), 2))
