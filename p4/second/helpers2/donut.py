"""Raw frames are far out of focus (ring images). Match rings to Gaia only to learn where the regions fall and how deep the frame is. No source is measured with this."""
import sys, os, json; import measure2_wide as M; from measure2_wide import *
from scipy.signal import fftconvolve
B = os.path.dirname(os.path.abspath(__file__)); M.S = B; L = [e for e in json.load(open(B + '/list.json')) if e['kind'] != 'viewer']; out = {}
for n in sorted({e['name'] for e in L}):
    E = [e for e in L if e['name'] == n]; D, bad, w, tm, ex, how, red = M.load(E[0]); D = np.ascontiguousarray(D, dtype=np.float32); bk = sep.Background(D, mask=bad, bw=96, bh=96); im = np.where(bad, 0, D - bk.back())
    yy, xx = np.mgrid[-26:27, -26:27]; rr = np.hypot(xx, yy); k = np.exp(-(rr - 15) ** 2 / (2 * 4.0 ** 2)) * (rr < 25); k -= k.mean()
    m = fftconvolve(im, k, mode='same'); ok = ~(maximum_filter(bad, 41)); s = 1.4826 * np.median(abs(m[ok] - np.median(m[ok]))); sn = m / s
    P = np.argwhere((sn == maximum_filter(sn, 31)) & (sn > 7) & ok); o = np.argsort(-sn[P[:, 0], P[:, 1]]); P = P[o][:60]
    g, _ = M.gaia_for(E[0]['ra'], E[0]['dec']); g = g[g[:, 4] < 18.5]; dt = tm.jyear - 2016; gx, gy = w.all_world2pix(g[:, 0], g[:, 1], 0, quiet=True)
    dx = (P[:, 1][:, None] - gx[None]).ravel(); dy = (P[:, 0][:, None] - gy[None]).ravel(); H, xe, ye = np.histogram2d(dx, dy, bins=250, range=[[-1000, 1000]] * 2); Hs = gaussian_filter(H, 1); i = np.unravel_index(Hs.argmax(), H.shape)
    a, b = xe[i[0]] + 4, ye[i[1]] + 4; q = (abs(dx - a) < 14) & (abs(dy - b) < 14); a, b = np.median(dx[q]), np.median(dy[q])
    G = np.full(sn.shape, 0); inside = (gx + a > 30) & (gx + a < D.shape[1] - 30) & (gy + b > 30) & (gy + b < D.shape[0] - 30)
    v = [(float(mm), float(sn[max(0, int(y) - 6):int(y) + 7, max(0, int(x) - 6):int(x) + 7].max())) for x, y, mm in zip(gx[inside] + a, gy[inside] + b, g[inside, 4])]
    r = dict(rings=len(P), matched=int(q.sum()), peak=round(float(Hs.max()), 2), second=round(float(np.sort(Hs.ravel())[-40]), 2), offset_px=[round(float(a), 1), round(float(b), 1)], gaia_sn=[(round(x, 1), round(y, 1)) for x, y in sorted(v)], regions={e['id']: [round(float(c), 0) for c in np.array(w.all_world2pix(e['ra'], e['dec'], 0, quiet=True)) + [a, b]] for e in E}); out[n] = r; print(n, D.shape, r)
json.dump(out, open(B + '/donut.json', 'w'), indent=1)
