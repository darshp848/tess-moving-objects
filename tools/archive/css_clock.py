"""Check of the clock: known asteroids (V 16 to 20) in the same Mt Lemmon images, measured against JPL. python css_clock.py RA DEC DAY [DAY ...]"""
import sys; A = sys.argv[1:]; sys.argv = ['x', 'none']; import numpy as np, css, requests, time, json; from astropy.time import Time; import css_known as ck
def one(ra, de, day):
    D = ck.get_('https://catch-api.astro.umd.edu/fixed', params=dict(ra=f'{ra:.5f}', dec=f'{de:.5f}', sources='catalina_lemmon', start_date=day, stop_date=Time(Time(day).jd + 1, format='jd').iso[:10], radius=1), timeout=90).json()['data']; L = sorted([dict(jd_mid=(v['mjd_start'] + v['mjd_stop']) / 2 + 2400000.5, cutout=v['cutout_url'].split('?')[0], product=v['product_id']) for v in D], key=lambda v: v['jd_mid'])
    if not L: return print(day, 'no image')
    for k in range(6):
        try: z = requests.get('https://ssp.imcce.fr/webservices/skybot/api/conesearch.php', params={'-ep': L[0]['jd_mid'], '-ra': ra, '-dec': de, '-rd': .6, '-mime': 'json', '-observer': 'G96', '-output': 'all', '-filter': 0}, timeout=80).json(); break
        except Exception: z = []; time.sleep(4 + 2 * k)
    z = [v for v in z if isinstance(v, dict) and 16 < float(v['VMag (mag)']) < 20.3 and v.get('Num')]; z.sort(key=lambda v: float(v['VMag (mag)'])); n = 0
    for v in z[:14]:
        if n >= 3: break
        num = str(v['Num']); 
        try: P = ck.hor(num + ';', [x['jd_mid'] for x in L])
        except Exception as e: continue
        Q = ck.hor(num + ';', [L[0]['jd_mid'], L[0]['jd_mid'] + 1 / 24]); re, rn = (Q[1][0] - Q[0][0]) * np.cos(np.radians(Q[0][1])) * 3600, (Q[1][1] - Q[0][1]) * 3600; out = []; M = css.loadall(L, P[0][0], P[0][1], 2); M = [(m, P[[round(x['jd_mid'], 6) for x in L].index(round(m.jd, 6))]) for m in M if m.ok]
        g = np.arange(-8, 8.1, .5); GX, GY = [q.ravel() for q in np.meshgrid(g, g)]
        for m, p in M:
            f, e = m.flux(*css.off(p[0], p[1], GX, GY)); s = f / e; j = int(np.nanargmax(s)) if np.isfinite(s).any() else 0; out.append((round(float(GX[j]), 1), round(float(GY[j]), 1), round(float(s[j]), 1)))
        if out: n += 1; along = [(a * re + b * rn) / np.hypot(re, rn) ** 2 * 60 for a, b, c in out if c > 6]; print(day, num, 'V', v['VMag (mag)'], 'motion E,N "/h %.1f %.1f' % (re, rn), 'offset E,N,S/N', out, 'time shift (min)', np.round(along, 1), flush=True)
if __name__ == '__main__':
    for d in A[2:]: one(float(A[0]), float(A[1]), d)
