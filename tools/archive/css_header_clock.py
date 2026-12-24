"""Header clock of every night used: MJD and sidereal time (ST) of the first image against the time used here. python css_header_clock.py [NAME] -> results/archive/css_header_clock.json"""
import sys, json, css, numpy as np, astropy.units as u; from astropy.io import fits; from astropy.time import Time
R = '../../results/archive/'; LON = dict(catalina_lemmon=-110.78872, catalina_bokneosurvey=-111.60040); O = []
for nm in sys.argv[1:] or ('s17', 'p4', 'peak3'):
    N = {}
    for v in json.load(open(R + f'{nm}_catch.json'))['images']:
        if v['edge_arcsec'] > 12 and v['source'] in LON: N.setdefault((int(v['jd_mid'] - .2), v['source']), v)
    for k, v in sorted(N.items()):
        H = {}
        try:
            for h in fits.open(css.fetch(v['cutout'], v['ra'], v['dec'], 7.)): H.update({q: h.header[q] for q in ('MJD', 'ST', 'DATE-OBS', 'DATE-MID') if q in h.header})
            st = H.get('ST'); lst = float(Time(v['jd_mid'], format='jd').sidereal_time('apparent', longitude=LON[v['source']] * u.deg).hour); s = None
            if isinstance(st, str) and ':' in st: s = sum(float(x) / 60 ** i for i, x in enumerate(st.split(':'))); s = round(((lst - s + 12) % 24 - 12) * 3600, 1)
            O.append(dict(object=nm, night=Time(k[0] + .7, format='jd').iso[:10], source=k[1], used_minus_MJD_s=round((v['jd_mid'] - 2400000.5 - float(H['MJD'])) * 86400, 2), sidereal_used_minus_header_s=s, date_obs=str(H.get('DATE-OBS'))[:10], date_agrees=str(H.get('DATE-OBS'))[:10] == Time(v['jd_mid'], format='jd').iso[:10]))
        except Exception as e: O.append(dict(object=nm, night=Time(k[0] + .7, format='jd').iso[:10], source=k[1], error=repr(e)[:80]))
json.dump(O, open(R + ('css_header_clock.json' if len(sys.argv) < 2 else 'css_header_clock_' + '_'.join(sys.argv[1:]) + '.json'), 'w'), indent=0); G = [o for o in O if 'error' not in o]; print('nights', len(O), 'read', len(G), 'largest |used - MJD| s', max(abs(o['used_minus_MJD_s']) for o in G), 'date agrees', sum(o['date_agrees'] for o in G)); q = [o['sidereal_used_minus_header_s'] for o in G if o['sidereal_used_minus_header_s'] is not None]; print('sidereal: n', len(q), 'min', min(q), 'max', max(q)); [print(o) for o in O if 'error' in o or not o['date_agrees'] or abs(o['used_minus_MJD_s']) > 2]
