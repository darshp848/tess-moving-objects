"""All imaging frames of the SMOKA archive (Subaru Suprime-Cam and others, Kiso, Okayama, ...) near the path. List only. python supsearch.py ORBIT.json INSTRUMENT radius_deg [Y1 Y2]"""
import sys, re, time, json, numpy as np, requests, eph; from astropy.time import Time
o = json.load(open(sys.argv[1])); ins = sys.argv[2]; rad = float(sys.argv[3]); Y = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 4 else (2000, 2017); F = eph.integrate(np.array(o['state']), o['epoch'], 2451500, 2461420); at = lambda j: [np.ravel(v) for v in eph.sky(F, np.atleast_1d(j), 'T09')]
W = requests.Session(); W.headers['User-Agent'] = 'generic-client/1.0'
def ask(a0, a1, d0, d1, date):
    d = [('object', ''), ('resolver', 'NONE'), ('coordsys', 'Equatorial'), ('equinox', 'J2000'), ('fieldofview', 'auto'), ('RadOrRec', 'rectangle'), ('longitudeC', ''), ('latitudeC', ''), ('radius', '10.0'), ('longitudeF', f'{a0:.2f}'), ('longitudeT', f'{a1:.2f}'), ('latitudeF', f'{d0:.2f}'), ('latitudeT', f'{d1:.2f}'), ('date_obs', date), ('exptime', ''), ('observer', ''), ('prop_id', ''), ('frameid', ''), ('exp_id', ''), ('dataset', ''), ('asciitable', 'Ascii'), ('frameorshot', 'Shot'), ('action', 'Search'), ('instruments', ins), ('obs_mod', 'IMAG'), ('data_typ', 'OBJECT'), ('obs_cat', 'Science Observation'), ('obs_cat', 'Engineering Observation'), ('bandwidth_type', 'FILTER'), ('band', '')] + [('dispcol', c) for c in 'FRAMEID DATE_OBS DATA_TYPE OBJECT FILTER RA2000 DEC2000 UT_START EXPTIME'.split()] + [('orderby', 'FRAMEID'), ('diff', '1000'), ('output_equinox', 'J2000'), ('from', '0')]
    for k in range(4):
        try:
            z = W.post('https://smoka.nao.ac.jp/fssearch', data=d, timeout=(15, 120))
            if z.ok: return z.text
        except requests.RequestException: pass
        time.sleep(3 + k)
    return None
if __name__ == '__main__':
    tot = near = bad = 0
    for y in range(Y[0], Y[1] + 1):
        r, d = at(Time(f'{y}-01-01').jd + np.arange(0, 370, 10.)); r = np.degrees(np.unwrap(np.radians(r))); lo, hi = r.min() - rad / .85, r.max() + rad / .85; n = 0
        for a0, a1 in ([(lo, hi)] if lo >= 0 and hi <= 360 else [(lo % 360, 360.), (0., hi % 360)]):
            t = ask(a0, a1, d.min() - rad, d.max() + rad, f'{y}-01-01..{y}-12-31')
            if t is None: bad += 1; continue
            if y == Y[0]: open(f'/tmp/claude-0/s/710951617327/scratchpad/smoka_{ins}.txt', 'w').write(t)
            for l in t.split('\n'):
                m = re.search(r'(\d{4}-\d\d-\d\d).*?(\d+:\d+:[\d.]+)\s+([+-]\d+:\d+:[\d.]+)\s+(\d+:\d+:[\d.]+)\s+([\d.]+)', l)
                if not m: continue
                n += 1; h = [float(v) for v in m[2].split(':')]; e = [abs(float(v)) for v in m[3].split(':')]; a, b = 15 * (h[0] + h[1] / 60 + h[2] / 3600), (-1 if m[3][0] == '-' else 1) * (e[0] + e[1] / 60 + e[2] / 3600); u = m[4].split(':'); j = Time(m[1]).jd + (int(u[0]) + int(u[1]) / 60) / 24; p, q = at(j); s = float(np.hypot((a - p[0]) * np.cos(np.radians(b)), b - q[0]))
                if s < rad: near += 1; print('  ', round(s, 3), l[:170], flush=True)
            time.sleep(1)
        tot += n; print(ins, y, 'frames in the box', n, flush=True)
    print(ins, 'years', Y, 'failed', bad, 'frames in the boxes', tot, 'near the place', near, flush=True)
