"""A14 (N1): the six ZTF sums. Lists, cuts, loader, orbit draws and displaced places are those of the published code (lead, code/n1/lib.py, z12.py, ztest.py).
run_a14.py [fetch]  -> with fetch: lists and cutouts only."""
import net, shutil, sys, os, json, time, numpy as np
import ztf_stack as Z; Z.get = net.get
import lib; lib.UA.clear(); lib.UA.update(net.UA)
from lib import *
from scipy.interpolate import CubicSpline
import nights; ztf_list = net.ztf_list
O = net.LEAD + 'results/followup/'; W = net.W + 'a14/'; os.makedirs(W, exist_ok=True)
#          orbit, MJD range(s), draws, most images, published S/N, published images, highest control
SUMS = dict(Z1=('n1_orbit0', JD20 - 2400000.5 - 32, JD20 - 2400000.5 + 32, 3000, 90, 8.65, 26, 4.57), Z4a=('n1_orbit1', 58700, 58823, 2000, 90, 11.5, 63, 4.6), Z4b=('n1_orbit1', 58888, 59000, 2000, 90, 12.8, 61, 4.6),
            Z5=('n1_orbit1', 59440, 59720, 2000, 200, 18.8, 179, 4.8), Z6a=('n1_orbit2', 59050, 59340, 2000, 90, 21.7, 74, 3.6), Z6b=('n1_orbit2', 58330, 58640, 2000, 90, 15.8, 72, 4.1))
CTL = [(30 * x, 30 * y) for x in range(-5, 6) for y in range(-5, 6) if x or y]
def prepare(k):
    of, lo, hi, nd, nm, *_ = SUMS[k]; x, cov, ep = load(O + of + '.json'); f = W + f'list_{k}.json'
    if not os.path.exists(f):
        g = np.arange(lo - 4, hi + 8, 3.); r, d = sky(x[None], ep, g, h=8.); a, b = CubicSpline(g, np.unwrap(r[:, 0], period=360)), CubicSpline(g, d[:, 0])
        L, bad = ztf_list(lambda m: (float(a(m)) % 360, float(b(m))), lo, hi); json.dump([L, bad], open(f, 'w'))
    L, bad = json.load(open(f)); Q = choose(L, nmax=nm); X = draw(x, cov, nd); t = np.array([r['mjd'] + r['exptime'] / 2 / 86400 for r in Q]); ra, de = sky(X, ep, t, 'ztf', 4. if k == 'Z1' else 8.); E, N = off(ra, de, ra[:, :1], de[:, :1])
    half = min(260 if k == 'Z1' else 300, int(np.percentile(np.hypot(E, N), 99.5)) + 160); print(time.strftime('%T'), k, 'listed', len(L), 'no answer', bad, 'chosen', len(Q), 'half', half, flush=True)
    ok, psi, phi, why = cutouts(Q, ra[:, 0], de[:, 0], half, W + 'cut_' + k); print(time.strftime('%T'), k, 'used', len(ok), 'dropped', why, flush=True); return Q, ok, psi, phi, E[ok], N[ok], t[ok], why, bad
def inj(psi, phi, E, N, flux, m=None):
    """Adds a point source to filtered maps. The filtered image of a point is flux x phi x the PSF autocorrelation (Gaussian, sigma 1.5 arcsec, see fable-review t5)."""
    H = psi.shape[1] // 2; o = psi.copy(); g = np.arange(-H, H + 1)
    for i in range(len(psi)):
        if m is None or m[i]: o[i] += flux * phi[i] * np.exp(-.5 * ((g[None] - E[i])**2 + (g[:, None] - N[i])**2) / 1.5**2)
    return o
def with_source(Q, ok, k, E, N, flux, half):
    """Loads the same images again with a point source (each image's own PSF) in the pixels, before the filter."""
    of, lo, hi, nd, *_ = SUMS[k]; x, cov, ep = load(O + of + '.json'); q = [Q[i] for i in ok]; t = np.array([r['mjd'] + r['exptime'] / 2 / 86400 for r in q]); ra, de = sky(x[None], ep, t, 'ztf', 4. if k == 'Z1' else 8.)
    n = {r['image']: i for i, r in enumerate(q)}; L0 = Z.load
    Z.load = lambda r, a, d, h: L0(r, a, d, h, (25 - 2.5 * np.log10(flux), np.array([[E[n[r['image']]], N[n[r['image']]]]])))
    try: k2, psi, phi, why = cutouts(q, ra[:, 0], de[:, 0], half, W + 'inj_' + k)
    finally: Z.load = L0
    assert len(k2) == len(q), why; return psi, phi
if __name__ == '__main__':
    out = json.load(open('a14.json')) if os.path.exists('a14.json') else {}
    for k in ([a for a in sys.argv[1:] if a in SUMS] or SUMS):
        Q, ok, psi, phi, E, N, t, why, bad = prepare(k)
        if 'fetch' in sys.argv: continue
        pub = SUMS[k]; s = nights.Sum(psi, phi, E, N, t, ctl=CTL); r = s.out(); r.update(sum=k, orbit=pub[0], searched=f'{pub[3]} draws of the covariance of {pub[0]}, no block shift', published=dict(sn=pub[5], images=pub[6], displaced_max=pub[7]), dropped=why, lists_without_answer=bad, nominal_orbit_sn=round(float(s.z(*[q.sum(0)[0] for q in s.read(E[:, :1], N[:, :1])])), 2))
        r['reproduced'] = abs(r['sn_full'] / pub[5] - 1) <= .1; r['verdict'] = nights.verdict(r, True) if r['reproduced'] else 'Not reproduced'; j, b, w = s.last
        out[k] = r; print(json.dumps({a: v for a, v in r.items() if a not in ('per_night', 'displaced_all')}), flush=True); nights.save('a14.json', out)
        if k in ('Z1', 'Z6b'):                                   # planted answers
            d = np.array(r['displaced_all']); o = np.argsort(d); P = {}
            c = CTL[o[len(o) // 2]]; fl = r['flux']
            for lab in ('even, measured flux', 'even'):
                shutil.rmtree(W + 'inj_' + k, ignore_errors=True); p2, f2 = with_source(Q, ok, k, E[:, b] + c[0], N[:, b] + c[1], fl, psi.shape[1] // 2); s2 = nights.Sum(p2, f2, E, N, t, ctl=CTL); sh = nights.share(s, s2, c, 0, b, fl); P[lab] = nights.planted(s2.out(c, controls=False), c, np.median(d), sh, fl); fl = r['flux'] / sh
            c = CTL[o[len(o) // 2 + 1]]; A, B_ = s.pernight(c); Bn = B_[:, 0, b]; h = int(Bn.argmax()); fl = (9 * np.sqrt(Bn.sum()) - A[:, 0, b].sum()) / Bn[h]; s3 = nights.Sum(inj(psi, phi, E[:, b] + c[0], N[:, b] + c[1], fl, s.no == h), phi, E, N, t, ctl=CTL); q = s3.out(c, controls=False)
            P['one night'] = dict(place=c, night=nights.date(s.N[h]), sn=q['sn_full'], lowest_F=q['lowest_F'], lowest_night=q['lowest_F_night'], verdict='Holds' if q['lowest_F'] >= 8 else 'Weak or below the floor', single_image_sn=round(float(fl * np.sqrt(Bn[h] / (s.no == h).sum())), 1), clip='published clip is 8 per image; put in after it')
            r['planted'] = P; print('planted', k, json.dumps(P), flush=True); nights.save('a14.json', out)
