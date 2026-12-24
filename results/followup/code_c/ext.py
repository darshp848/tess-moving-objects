# is there an extended (comet-like) source? difference images smoothed further; depth for a round blob of given width
import sys; from look import *
for k in IM:
    z = np.load(f'../diff_{k}.npz'); D, in9, ref, E, N = z['D'], z['in9'], z['ref'], z['E'], z['N']; ok = np.isfinite(D) & (gaussian_filter(np.nan_to_num(ref), 4) < 8) & (abs(D) < 8)
    for fw in (2., 3., 5., 8.):                                 # arcsec
        s0 = 6.0 / 2.355; sg = np.sqrt(max((fw / .262 / 2.355) ** 2 * 2 + 3.2 - 0, .1)); w = gaussian_filter(ok * 1., sg); G = gaussian_filter(np.where(ok, D, 0), sg) / np.maximum(w, .3); u = (w > .5); sd = 1.48 * np.median(abs(G[u] - np.median(G[u]))); q = (G - np.median(G[u])) / sd
        m = in9 & u; i = np.where(m, q, -99).argmax(); i = np.unravel_index(i, q.shape)
        # response to a blob of total flux F: in units where a point source of z m5 gives 5 in D
        n = 201; y, x = np.mgrid[:n, :n] - 100; tot = np.exp(-(x ** 2 + y ** 2) / 2 / ((fw / .262 / 2.355) ** 2 + s0 ** 2)); tot /= tot.sum(); pt = np.exp(-(x ** 2 + y ** 2) / 2 / s0 ** 2); pt /= pt.sum(); r = gaussian_filter(tot, sg).max() / pt.max()
        print(k, 'blob FWHM', fw, 'best S/N in 99%% region %.1f at E %.0f N %.0f; elsewhere best %.1f; share of region usable %.2f; 5 sigma total mag = point-source limit %.2f' % (q[i], E[i], N[i], np.where(u & ~in9, q, -99).max(), m.sum() / in9.sum(), 2.5 * np.log10(r / sd)))
