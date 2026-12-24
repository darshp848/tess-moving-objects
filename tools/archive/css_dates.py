"""Mt Lemmon images whose time in the CATCH list (and in the header keyword DATE-MID) is one day off. The file name and the header keywords MJD and DATE-OBS are right. Corrects jd_mid and the predicted place in results/archive/NAME_catch.json (keeps the wrong list time as jd_header). python css_dates.py NAME [NAME ...]"""
import sys, json, numpy as np, eph, collections; from datetime import datetime; from astropy.time import Time
R = '../../results/archive/'; CF = dict(s17='s17_orbit8.json', p4='peak4_orbit3.json', peak3='peak3_orbit.json', a14='a14_orbit.json', a11='a11_orbit.json', a21='a21_orbit.json', a13='a13_orbit.json', a5='a5_orbit.json', a4='a4_orbit.json')
def fix(jd, product):
    n = product.split(':')[-1]
    if not n.startswith(('g96', 'i52')): return jd     # i52 (1.0 m telescope beside G96) added 18:09 UTC
    h = (Time(jd, format='jd').datetime - datetime.strptime(n.split('_')[1], '%Y%m%d')).total_seconds() / 3600; return jd - np.floor(h / 24)
if __name__ == '__main__':
    for nm in sys.argv[1:]:
        f = R + f'{nm}_catch.json'; D = json.load(open(f)); o = json.load(open(R + CF[nm])); F = eph.integrate(np.array(o['state']), o['epoch'], 2452600, 2461420); C = collections.Counter()
        for v in D['images']:
            j = fix(v.get('jd_header', v['jd_mid']), v['product'])
            if abs(j - v['jd_mid']) > .5: v['jd_header'] = v['jd_mid']; v['jd_mid'] = float(j); a, d = eph.sky(F, np.array([j]), 'G96')[:2]; v['ra'], v['dec'] = float(np.ravel(a)[0]), float(np.ravel(d)[0]); C[(v['product'].split(':')[-1].split('_')[1], round(float(j - v['jd_header'])))] += 1
        json.dump(D, open(f, 'w'), indent=0); print(nm, dict(C))
