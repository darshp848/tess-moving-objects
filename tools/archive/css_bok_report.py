"""Applies the rule with change 4 to the Bok nights: css_bok.py results, asteroid test (css_bokclock.py), Pan-STARRS stacks (*_css_static.json). python css_bok_report.py NAME"""
import json, sys, os, numpy as np
R = '../../results/archive/'; nm = sys.argv[1]; B = json.load(open(R + f'{nm}_bok.json')); f = R + f'cssok2_bok_{nm}.json'; CK = {d['night']: d for d in (json.load(open(f)) if os.path.exists(f) else [])}; ST = {x['image'][-10:]: x['stack'] for x in json.load(open(R + f'{nm}_css_static.json')) if 'bok' in x['image']}
for d in B:
    if d.get('state') != 'ok': continue
    w = []; T = [t for t in CK.get(d['night'], {}).get('asteroids', []) if float(t['V']) <= 22.3]; n = sum(t['found'] for t in T); lab = 'not asked' if d['night'] not in CK else 'right' if (n >= 2 and n >= len(T) / 2) or (n == 1 and len(T) == 1) else 'wrong' if len(T) >= 2 and n == 0 else 'unclear'
    d.update(time_test=lab, asteroids_found=n, asteroids_tried=len(T), panstarrs=ST.get(d['night']))
    if d['sn'] < 5: w.append('a: below 5')
    if d['controls_ge5'] > 10: w.append(f"b: {d['controls_ge5']} of {d['controls']}")
    if d['star_near']: w.append('c: star near')
    if abs(d['other_sn_exact']) >= 3.5 or abs(d['other_sn_at_best']) >= 3.5: w.append('c: light there on other nights')
    if any(abs(v['at_place']) >= 3.5 for v in (d['panstarrs'] or {}).values()): w.append('c: Pan-STARRS stack')
    if not .7 <= d['best_width'] <= 1.5: w.append(f"d: width {d['best_width']}")
    if d['sn_without_best'] < 3.5: w.append('e')
    if lab != 'right': w.append(f'f: asteroid test {lab} ({n} of {len(T)}); header clock agrees')
    d['why'] = w; d['verdict'] = 'PASS' if not w else 'not counted'
    P = d['single_images']; t = np.array([p['jd_mid'] for p in P]) * 24; t -= t.mean(); sg = np.array([p['err'] for p in P]); r0, d0 = P[0]['ra'], P[0]['dec']; x = np.array([(p['ra'] - r0) * np.cos(np.radians(d0)) * 3600 for p in P]); y = np.array([(p['dec'] - d0) * 3600 for p in P]); ox, oy = np.array([p['dE'] for p in P]), np.array([p['dN'] for p in P])
    W = 1 / sg ** 2; tm = t - (W * t).sum() / W.sum(); er = 1 / np.sqrt((W * tm ** 2).sum()); vx, vy = [(W * tm * q).sum() / (W * tm ** 2).sum() for q in (x, y)]; px, py = x - ox, y - oy; ex, ey = [(W * tm * q).sum() / (W * tm ** 2).sum() for q in (px, py)]
    c = lambda q: float((W * (q - (W * q).sum() / W.sum()) ** 2).sum()); d['motion'] = dict(measured_arcsec_per_h=[round(float(vx), 2), round(float(vy), 2)], error=round(float(er), 2), predicted=[round(float(ex), 2), round(float(ey), 2)], chi2_moving_as_predicted=round(c(ox) + c(oy), 1), chi2_standing_still=round(c(x) + c(y), 1), numbers=2 * len(P) - 2)
    print(d['night'], 'S/N', d['sn'], 'exact', d['sn_exact'], 'without best', d['sn_without_best'], 'width', d['best_width'], 'b', d['controls_ge5'], 'as high', d['controls_as_high'], 'other nights', d['other_sn_exact'], 'would be', d['if_fixed_other_sn'], '|', d['verdict'], '; '.join(w), '|', d['motion'])
json.dump(B, open(R + f'{nm}_bok.json', 'w'), indent=0)
