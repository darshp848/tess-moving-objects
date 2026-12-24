"""What moves in the images of a Mt Lemmon night, against SkyBoT. python css_movers.py RA DEC DAY [size arcmin]"""
import sys; A = sys.argv[1:]; sys.argv = ['x', 'none']; import numpy as np, css, requests, time; from astropy.time import Time; from scipy.ndimage import maximum_filter, convolve; from scipy.spatial import cKDTree; import css_known as ck
ra, de, day = float(A[0]), float(A[1]), A[2]; sz = float(A[3]) if len(A) > 3 else 24.
def lst(a, b): return sorted([dict(jd_mid=(v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5, cutout=v['cutout_url'].split('?')[0], product=v['product_id']) for v in ck.get_('https://catch-api.astro.umd.edu/fixed', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', sources='catalina_lemmon', start_date=a, stop_date=b, radius=1), timeout=90).json()['data']], key=lambda v: v['jd_mid'])
L = lst(day, Time(Time(day).jd + 1, format='jd').iso[:10]); allL = lst('2023-01-01', '2024-12-31'); N = sorted({int(v['jd_mid'] - .2) for v in allL}); o = [n for n in N if abs(n - int(L[0]['jd_mid'] - .2)) > 3]; o = sorted(o, key=lambda n: abs(n - L[0]['jd_mid']))[:2]; ref = [[v for v in allL if int(v['jd_mid'] - .2) == n][0] for n in o]
def cat(v):
    f = css.fetch(v['cutout'], ra, de, sz); m = css.Img(f, v['jd_mid']); P = css.psf(css.ox, css.oy, m.p); s = convolve(m.d, P, mode='nearest') / np.sqrt((P * P).sum()) / m.sd; k = (s == maximum_filter(s, 5)) & (s > 6.5) & ~maximum_filter(m.bad, 7); y, x = np.where(k); w = np.array([[(s[j, i - 1:i + 2].clip(0) * [-1, 0, 1]).sum() / s[j, i - 1:i + 2].clip(0).sum() if 0 < i < s.shape[1] - 1 else 0, (s[j - 1:j + 2, i].clip(0) * [-1, 0, 1]).sum() / s[j - 1:j + 2, i].clip(0).sum() if 0 < j < s.shape[0] - 1 else 0] for i, j in zip(x, y)]); r, d = m.w.all_pix2world(x + w[:, 0] * 1.5, y + w[:, 1] * 1.5, 0); return np.c_[(r - ra) * np.cos(np.radians(de)) * 3600, (d - de) * 3600, s[y, x]], m
C = [cat(v) for v in L]; R = [cat(v)[0] for v in ref]; print(day, [v['product'][-34:] for v in L], 'sources', [len(c[0]) for c in C]); T = np.array([v['jd_mid'] for v in L]); st = cKDTree(np.vstack([r[:, :2] for r in R])); U = [c[0][st.query(c[0][:, :2])[0] > 4] for c in C]; print('not in the other nights', [len(u) for u in U]); W = []
dt = (T - T[0]) * 24
for a in U[0]:
    for b in U[-1]:
        v = (b[:2] - a[:2]) / dt[-1]
        if np.hypot(*v) > 150 or np.hypot(*v) < 1: continue
        ok = [np.hypot(*(u[:, :2] - a[:2] - v * t).T).min() if len(u) else 99 for u, t in zip(U[1:-1], dt[1:-1])]
        if max(ok) < 1.2: W.append((*a[:2], *v, min(a[2], b[2])))
print('movers', len(W)); W = np.array(W)
def sky(j):
    for k in range(6):
        try: z = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': j, '-ra': ra, '-dec': de, '-rd': sz / 60 * .7, '-mime': 'json', '-observer': 'G96', '-output': 'all', '-filter': 0}, timeout=80).json(); return [v for v in z if isinstance(v, dict) and float(v['VMag (mag)']) < 21.2]
        except Exception: time.sleep(4 + 2 * k)
    return []
z = sky(L[0]['jd_mid']); from astropy.coordinates import SkyCoord
if z:
    q = SkyCoord([v['RA (hms)'] for v in z], [v['DEC (dms)'] for v in z], unit=('hourangle', 'deg')); x, y = (q.ra.deg - ra) * np.cos(np.radians(de)) * 3600, (q.dec.deg - de) * 3600; inn = (abs(x) < sz * 30 - 20) & (abs(y) < sz * 30 - 20); print('known V<21.2 inside', inn.sum())
    for i in np.where(inn)[0]: d = np.hypot(W[:, 0] - x[i], W[:, 1] - y[i]) if len(W) else np.array([999.]); k = int(d.argmin()); print('  ', z[i]['Num'], z[i]['Name'], 'V', z[i]['VMag (mag)'], 'at %.0f %.0f' % (x[i], y[i]), 'nearest mover %.1f"' % d[k], np.round(W[k], 1) if len(W) else '')
for w in W: print('  mover at %.0f %.0f  motion %.1f %.1f "/h S/N %.0f' % tuple(w))
