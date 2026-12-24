"""Peak 4 in Pan-STARRS warps with the deep stack subtracted. Rule: RULES.txt.  python diff4.py DIR OUT PART NPART [night ...] ; option inject=N for the test of the method"""
import sys, os, json, math, pickle, numpy as np, night, ps1nights_lib as L; from astropy.io import fits; from astropy.time import Time
from scipy.ndimage import gaussian_filter, uniform_filter, binary_dilation, map_coordinates, fourier_shift
K = 8; HW = 600
def kernelfit(W, S, use, var):
    """Least squares kernel (2K+1)^2 + constant: W = kernel * S + c."""
    n = 2 * K + 1; J, I = np.where(use); A = np.zeros((n * n + 1, n * n + 1)); b = np.zeros(n * n + 1)
    for s in range(0, len(J), 60000):
        j, i = J[s:s + 60000], I[s:s + 60000]; M = np.ones((len(j), n * n + 1), np.float32); k = 0
        for dy in range(-K, K + 1):
            for dx in range(-K, K + 1): M[:, k] = S[j - dy, i - dx]; k += 1
        w = 1 / np.sqrt(var[j, i]); M *= w[:, None].astype(np.float32); y = W[j, i] * w; A += M.T @ M; b += M.T @ y
    d = np.diag(A).copy(); A[np.diag_indices(n * n)] += 1e-5 * d[:-1].mean(); q = np.linalg.solve(A, b); return q[:-1].reshape(n, n), q[-1]
def conv(S, k): from scipy.signal import fftconvolve; return fftconvolve(S, k, mode='same')
def diff(e, d, inj=None, rng=None):
    """One warp: dictionary with the difference, its variance, the star tie and the zero point."""
    I = [i for i in L.load(d, e['night']) if i['name'] == e['name'].replace('rings.v3.skycell.', '').replace('.fits', '')]
    if not I: return None
    im = I[0]; im['scale'] = .25; f = d + '/' + e['name'].replace('.fits', '.cut.fits'); h = fits.getheader(f); c = e['name'].split('.'); g = f'{d}/stk_{c[3]}.{c[4]}.{c[6]}.fits'
    if not os.path.exists(g): return dict(name=im['name'], why='no stack')
    H = fits.open(g)[0]; S0 = H.data.astype(float); ox = int(round(H.header['CRPIX1'] - h['CRPIX1'])) - H.header['X0']; oy = int(round(H.header['CRPIX2'] - h['CRPIX2'])) - H.header['Y0']; night.prepare(im, .25, 0)
    if 'S' not in im: return dict(name=im['name'], why='too few stars')
    x, y = map(int, im['x0']); x0, y0 = max(x - HW, 0, -ox), max(y - HW, 0, -oy); x1, y1 = min(x + HW, im['a'].shape[1], S0.shape[1] - ox), min(y + HW, im['a'].shape[0], S0.shape[0] - oy); W = im['s'][y0:y1, x0:x1].copy(); bad = im['bad'][y0:y1, x0:x1].copy(); T = S0[y0 + oy:y1 + oy, x0 + ox:x1 + ox].copy(); tb = ~np.isfinite(T); T[tb] = 0; T -= np.median(T[~tb])
    if inj:                                                       # copies of the object, star shape of the warp, before anything else
        im['inj'] = []; yy, xx = np.indices(W.shape)
        for _ in range(inj):
            a, b_ = rng.uniform(-430, 430, 2) + [im['x0'][0] - x0, im['x0'][1] - y0]
            if not (12 < a < W.shape[1] - 13 and 12 < b_ < W.shape[0] - 13): continue
            sl = (slice(int(b_) - 12, int(b_) + 13), slice(int(a) - 12, int(a) + 13)); W[sl] += im['S'] * np.exp(-((xx[sl] - a) ** 2 + (yy[sl] - b_) ** 2) / 2 / im['sg'] ** 2) / 2 / np.pi / im['sg'] ** 2; im['inj'].append((a + x0, b_ + y0))
    st = binary_dilation(tb, iterations=K); ok = ~bad & ~st; ok[:K] = ok[-K:] = False; ok[:, :K] = ok[:, -K:] = False; sd = im['sd']; sm = gaussian_filter(T, 2); ts = 1.4826 * np.median(abs(sm[~tb] - np.median(sm[~tb]))); star = sm > 8 * ts; r = np.random.default_rng(1).random(W.shape); use = ok & (binary_dilation(star, iterations=3) | (r < .06)); var = np.full(W.shape, sd ** 2); sat = binary_dilation(W > 25000, iterations=6) if (W > 25000).any() else np.zeros(W.shape, bool); use &= ~sat
    ph = [0., 0.]
    for it in range(3):
        k, c0 = kernelfit(W, T, use, var); M = conv(T, k); D = W - M - c0; m = np.maximum(gaussian_filter(M, .7), 0); u = use & np.isfinite(D); B = np.quantile(m[u & (m > 2 * sd)], np.linspace(0, .995, 14)) if (u & (m > 2 * sd)).sum() > 500 else None
        if B is None: break
        X = []; V = []
        for a, b_ in zip(B[:-1], B[1:]):
            q = u & (m >= a) & (m < b_)
            if q.sum() > 60: X.append(np.median(m[q])); V.append((1.4826 * np.median(abs(D[q]))) ** 2)
        X, V = np.array(X), np.array(V); z = np.maximum(V - sd ** 2, 0); wt = 1 / np.maximum(V, sd ** 2); A = np.c_[X, X ** 2] * wt[:, None]
        from scipy.optimize import nnls; ph = nnls(A, z * wt)[0]; var = sd ** 2 + ph[0] * m + ph[1] * m ** 2; use = ok & ~sat & use & (abs(D) < 6 * np.sqrt(var) + .1 * m)
    iv = np.where(ok & ~sat, 1 / var, 0.); q = np.where(abs(D) < 3 * np.sqrt(var), iv, 0); bg = uniform_filter(D * q, 61) / np.maximum(uniform_filter(q, 61), 1e-12); D = D - bg; im.update(D=D, iv=iv, o=(x0, y0), ph=ph, ksum=float(k.sum()), chi=float(1.4826 * np.median(abs(D[use] * np.sqrt(iv[use]))))); return im
def maps(im, half=66., g=.25):
    """Score and information of one warp on the grid that follows the object."""
    n = int(half / g); ax = np.arange(-n, n + 1) * g; N, E = np.meshgrid(ax, ax, indexing='ij'); s = im['sg']; a = gaussian_filter(im['D'] * im['iv'], s, mode='constant', truncate=5.); b = gaussian_filter(im['iv'], s / math.sqrt(2), mode='constant', truncate=5.) / (4 * math.pi * s ** 2); cv = gaussian_filter((im['iv'] > 0).astype(float), s / math.sqrt(2), mode='constant'); R, D = night.tan(*im['place'], E, N); x, y = night.topix(im, R, D); x, y = x - im['o'][0], y - im['o'][1]; f = lambda q: map_coordinates(q, [y, x], order=1, mode='constant'); c = f(cv) > .6
    num = map_coordinates(a, [y, x], order=3, mode='constant'); return dict(ax=ax, E=E, N=N, g=g, n=n, num=np.where(c, im['S'] * num, 0), den=np.where(c, im['S'] ** 2 * f(b), 0))
def together(Q, g=.25): num = sum(q['num'] for q in Q); den = sum(q['den'] for q in Q); return dict(Q[0], num=num, den=den, Z=np.where(den > 0, num / np.sqrt(np.maximum(den, 1e-30)), 0), A=np.where(den > 0, num / np.maximum(den, 1e-30), 0))
def judge(st, C, dref, nc=1000, seed=7):
    n = st['n']; c, s = night.noise(st); o = dict(scale=s, zero=c, expected=float(math.sqrt(st['den'][n, n]) / s), share=float(st['den'][n, n] / np.median(st['den'][st['den'] > 0])) if (st['den'] > 0).any() else 0); p = night.peak(st, C, 0, 0, c, s) if st['den'][n, n] > 0 else None; o.update(sn=p['sn'], dE=p['E'], dN=p['N'], A=p['A'] if 'A' in p else float(st['A'][n, n]), at_place=float((st['Z'][n, n] - c) / s)) if p else o.update(sn=None, at_place=float((st['Z'][n, n] - c) / s))
    rng = np.random.default_rng(seed); m = t = 0; v = []
    while m < nc and t < 40 * nc:
        t += 1; e, q = rng.uniform(-58, 58, 2); i, j = int(round(e / st['g'])) + n, int(round(q / st['g'])) + n
        if math.hypot(e, q) < 6 or st['den'][j, i] < .5 * np.median(st['den'][st['den'] > 0]): continue
        m += 1; z = night.peak(st, C, e, q, c, s); v.append(z['sn'] if z else -9)
    v = np.array(v); o.update(control_n=m, control_5=int((v >= 5).sum()), control_as_high=int((v >= (o['sn'] or 99)).sum()), control_max=float(v.max()) if m else None); return o
if __name__ == '__main__':
    d, out, part, npart = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sel = [a for a in sys.argv[5:] if '=' not in a]; inj = int(next((a.split('=')[1] for a in sys.argv[5:] if a.startswith('inject=')), 0)); L.setup('p4', '../../results/archive/peak4_orbit.json'); E = json.load(open(d + '/list.json')); N = sorted({e['night'] for e in E}); N = [n for n in N if str(n) in sel] if sel else N[part::npart]; R = []; rng = np.random.default_rng(11)
    for n in N:
        I = []
        for e in E:
            if e['night'] != n: continue
            im = diff(e, d, inj, rng)
            if im and 'D' in im: I.append(im); print('  ', im['name'], 'seeing %.2f" kernel sum %.3f noise ok %.2f photon %.3g %.2g' % (im['sg'] * .25 * 2.355, im['ksum'], im['chi'], *im['ph']), flush=True)
            elif im: print('  ', im)
        Q = [maps(i) for i in I]; Q = [(i, q) for i, q in zip(I, Q) if q['den'][q['n'], q['n']] > 0 or inj]
        if not Q: R.append(dict(night=n, n_used=0)); print(n, 'no usable image', flush=True); continue
        if inj:
            for i, q in Q:
                q = together([q]); c, s = night.noise(q); v = []
                for a, b in i['inj']:
                    r, dd = i['w'].all_pix2world(a, b, 0); ee, nn = night.off(*i['place'], r, dd); x, y = night.topix(i, np.array(r), np.array(dd)); ee -= float((x - a)) * -.25 * 0; ii, jj = int(round(float(ee) / q['g'])) + q['n'], int(round(float(nn) / q['g'])) + q['n']
                    if 3 < ii < 2 * q['n'] - 3 and 3 < jj < 2 * q['n'] - 3 and q['den'][jj, ii] > .5 * np.median(q['den'][q['den'] > 0]): A_ = map_coordinates(np.nan_to_num(q['A']), [[float(nn) / q['g'] + q['n']], [float(ee) / q['g'] + q['n']]], order=3)[0]; v.append((A_, math.sqrt(q['den'][jj, ii]) / s))
                v = np.array(v); print(n, i['name'], 'copies', len(v), 'brightness at the true place median %.2f mean %.2f, expected S/N %.1f, scatter x expected %.2f' % (np.median(v[:, 0]), v[:, 0].mean(), v[:, 1].mean(), v[:, 0].std() * v[:, 1].mean()), flush=True)
            continue
        st = together([q for _, q in Q]); C = np.mean([i['C'] for i, _ in Q], 0); o = judge(st, C, None); w = np.array([q['den'][q['n'], q['n']] for _, q in Q]); jd = float((w * [i['jd'] for i, _ in Q]).sum() / w.sum()); o.update(night=n, n_used=len(Q), jd_mid=jd, utc=Time(jd, format='jd').iso, filt=''.join(sorted({i['filt'] for i, _ in Q})), images=[i['name'] for i, _ in Q]); o['single'] = [dict(name=i['name'], **{k: v for k, v in judge(together([q]), C, None, 1000).items() if k in ('sn', 'expected', 'dE', 'dN', 'control_5', 'control_as_high', 'control_max', 'at_place')}) for i, q in Q]; R.append(o); pickle.dump((st['Z'], st['den'], st['ax'], o), open(f'{night.hunt.ls1.SP}/df_p4_{n}.pkl', 'wb'))
        print(n, o['utc'][:16], o['filt'], len(Q), 'expected %.1f S/N %s E %.2f N %.2f; shifted 5: %d, as high: %d of %d, max %.1f; map scatter %.2f' % (o['expected'], None if o['sn'] is None else round(o['sn'], 1), o.get('dE', 0), o.get('dN', 0), o['control_5'], o['control_as_high'], o['control_n'], o['control_max'] or 0, o['scale']), '| single', [(None if q['sn'] is None else round(q['sn'], 1), round(q['expected'], 1), q['control_5']) for q in o['single']], flush=True); json.dump(R, open(f'{out}.{part}', 'w'), default=float)
    json.dump(R, open(f'{out}.{part}', 'w'), default=float); print('done', flush=True)
