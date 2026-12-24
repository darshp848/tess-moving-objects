"""Isaac Newton / William Herschel images near the path (CASU ING archive, list only), asked in windows of 15 days. python ing.py ORBIT.json TELESCOPE INSTRUMENT RADIUS_DEG"""
import sys, json, re, requests, time, numpy as np, eph; from astropy.time import Time; from concurrent.futures import ThreadPoolExecutor
o = json.load(open(sys.argv[1])); tel, ins, rad = sys.argv[2], sys.argv[3], float(sys.argv[4]); F = eph.integrate(np.array(o['state']), o['epoch'], 2451500, 2461430); at = lambda j: [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), '950')]
T = np.arange(2451545., 2461400., 15.); sx = lambda t: [abs(float(v)) for v in t.split(':')]
def one(t):
    r, d = at(t + np.array([0., 7.5, 15.])); s = max(np.hypot((r - r[1]) * np.cos(np.radians(d[1])), d - d[1])); f = lambda j: Time(j, format='jd').strftime('%Y%m%d')
    for k in range(5):
        try:
            z = requests.post('http://casu.ast.cam.ac.uk/casuadc/ingarch/displayResults', files={n: (None, v) for n, v in dict(coordinates=f'{r[1]:.4f} {d[1]:.4f}', radius=f'{(rad + s) * 60:.1f}', telescope=tel, objname='', nightobs=f'{f(t - 1)}..{f(t + 15)}', instrument=ins, waveband='', pattref='', runno='').items()}, timeout=90); m = re.search(r'returned (\d+) results', z.text)
            if m: return t, int(m[1]), z.text
        except requests.RequestException: pass
        time.sleep(2 + 2 * k)
    return t, -1, ''
C = {}; bad = []; cut = 0
with ThreadPoolExecutor(3) as ex:
    for i, (t0, m, t) in enumerate(ex.map(one, T)):
        if m < 0: bad.append(Time(t0, format='jd').iso[:10])
        cut += m > 1000
        for tr in re.findall(r'<tr.*?</tr>', t, re.S):
            s = re.sub(' +', ' ', re.sub(r'<[^>]*>|\s+', ' ', tr)); g = re.search(r'(\d+:\d+:[\d.]+) ([+-]\d+:\d+:[\d.]+)', s); w = re.search(r' (\d\d):(\d\d):(\d\d) ((?:19|20)\d{6}) ', s)
            if g and w: h = sx(g[1]); d = sx(g[2]); C[s] = (15 * (h[0] + h[1] / 60 + h[2] / 3600), (-1 if g[2][0] == '-' else 1) * (d[0] + d[1] / 60 + d[2] / 3600), w[4], (int(w[1]) + int(w[2]) / 60 + int(w[3]) / 3600) / 24)
        if i % 100 == 99: print(i + 1, 'windows, frames', len(C), 'failed', len(bad), flush=True)
K = list(C.items()); print(tel, ins, 'windows', len(T), 'failed', len(bad), bad[:5], 'cut', cut, 'frames in the circles', len(K), flush=True)
if K:
    f = np.array([v[3] for _, v in K]); J = Time([f'{v[2][:4]}-{v[2][4:6]}-{v[2][6:]}' for _, v in K]).jd + f + (f < .5); q = [np.concatenate(at(j)) for j in J]; a, d = np.array(q).T; R, D = np.array([v[:2] for _, v in K]).T; e = np.hypot(((R - a + 180) % 360 - 180) * np.cos(np.radians(d)), D - d); k = np.argsort(e)
    for i in k[:40]:
        if e[i] < rad: print('  ', round(float(e[i]), 3), K[i][0][:170])
    print('within', rad, 'deg:', int((e < rad).sum()), 'nearest %.2f deg' % e.min())
