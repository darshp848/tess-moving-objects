"""Second try at a rough ring match: Gaia G < 17.5 in 0.5 deg, one point per ring, offsets to 3000 px."""
import sys, os, json, io, time, requests; import measure2_wide as M; from measure2_wide import *
from scipy.signal import fftconvolve
B = os.path.dirname(os.path.abspath(__file__)); M.S = B; f = B + '/gaia_bright.npy'
if not os.path.exists(f):
    for t in range(8):
        try:
            r = requests.post('https://gea.esac.esa.int/tap-server/tap/sync', data=dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY="SELECT ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE phot_g_mean_mag<17.5 AND 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',340.774,6.34,0.5))"), headers={'User-Agent': 'astro-research-client/1.0'}, timeout=60)
            if r.text.startswith('ra'): np.save(f, np.genfromtxt(io.StringIO(r.text), delimiter=',', skip_header=1)); break
            print('gaia', r.status_code)
        except Exception as ex: print(repr(ex)[:80])
        time.sleep(6)
g = np.load(f); print(len(g)); out = {}
for n, x in (('c4d_150829_014247_ori', 'ext 59'), ('c4d_150829_014344_ori', 'ext 58')):
    D, bad, w = M.load(dict(kind='noirlab raw', name=n, chip=x))[:3]; D = np.ascontiguousarray(D, dtype=np.float32); bk = sep.Background(D, mask=bad, bw=96, bh=96); im = np.clip(np.where(bad, 0, D - bk.back()), -600, 3000)
    yy, xx = np.mgrid[-32:33, -32:33]; rr = np.hypot(xx, yy); k = np.exp(-(rr - 14) ** 2 / (2 * 4.0 ** 2)) * (rr < 32); k -= k.mean(); m = fftconvolve(im, k, mode='same'); ok = ~maximum_filter(bad, 41); s = 1.4826 * np.median(abs(m[ok])); sn = m / s
    P = np.argwhere((sn == maximum_filter(sn, 81)) & (sn > 12) & ok); P = P[np.argsort(-sn[P[:, 0], P[:, 1]])][:25]; print(n, [(int(b), int(a), round(float(sn[a, b]))) for a, b in P])
    gx, gy = w.all_world2pix(g[:, 0], g[:, 1], 0, quiet=True); dx = (P[:, 1][:, None] - gx[None]).ravel(); dy = (P[:, 0][:, None] - gy[None]).ravel()
    H, xe, ye = np.histogram2d(dx, dy, bins=600, range=[[-3000, 3000]] * 2); Hs = gaussian_filter(H, 1); i = np.unravel_index(Hs.argmax(), H.shape); a, b = xe[i[0]] + 5, ye[i[1]] + 5; q = (abs(dx - a) < 18) & (abs(dy - b) < 18)
    out[n] = dict(rings=len(P), matched=int(q.sum()), rough_offset_px=[round(float(np.median(dx[q]))), round(float(np.median(dy[q])))], mags=sorted(round(float(v), 1) for v in np.tile(g[:, 2], (len(P), 1)).ravel()[q]), peaks=[round(float(v), 2) for v in np.sort(Hs[Hs == maximum_filter(Hs, 7)])[-3:]]); print(out[n])
json.dump(out, open(B + '/donut.json', 'w'), indent=1)
