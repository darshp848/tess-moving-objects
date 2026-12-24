"""Puts the fits together, applies the pass rules of tasks/mpc-final.md, writes orbits.json and prints the table.
  python combine.py FOLDER_OF_FITS OUT.json"""
import sys, json, math
from pathlib import Path
F = Path(sys.argv[1]); OUT = {}; files = json.load(open(F / 'files.json')); dl = json.load(open(F / 'datalab.json')) if (F / 'datalab.json').exists() else {}
KNOWN = {k: False for k in ('02', '05', '11', '13', '14', '19', '24', '27', '32')}     # a match with a known object or isolated tracklet in the notes of today: none
r = lambda x, n: None if x is None else round(x, n)
def diff(a, b): return max(math.hypot(((p['ra'] - q['ra'] + 180) % 360 - 180) * math.cos(math.radians(p['dec'])), p['dec'] - q['dec']) * 3600 for p, q in zip(a, b))
def els(d): e, s = d['elements'], d['sigma']; return dict(a_au=r(e['a'], 5), e=r(e['e'], 7), i_deg=r(e['i'], 6), node_deg=r(e['node'], 6), peri_deg=r(e['peri'], 5), M_deg=r(e['M'], 6), q_au=r(e['q'], 5), distance_from_sun_au=r(e['r'], 5), sigma=dict(a_au=float('%.2g' % s['a']), e=float('%.2g' % s['e']), i_deg=float('%.2g' % s['i']), q_au=float('%.2g' % s['q'])))
print('| Object | Result | Positions | Nights | rms (arcsec) | Chance | Largest residual (sigma) | Programs differ by (arcsec) |\n|---|---|---|---|---|---|---|---|')
for k in KNOWN:
    f = F / f's{k}.json'
    if not f.exists(): continue
    s = json.load(open(f)); L = {n: json.load(open(F / f'l{k}_{n}.json')) for n in ('cartesian', 'bk_native')}; l = L['cartesian']; ok = lambda d: not d.get('flag')
    assert [x['obsTime'] for x in s['lines']] == [x['obsTime'] for x in l['lines']]
    d = diff(s['lines'], l['lines']); d2 = diff(s['lines'], L['bk_native']['lines']) if ok(L['bk_native']) else None; fl = files['TMOA' + k]; dt = [abs(v) for x in dl.values() if x['object'] == 'TMOA' + k for q, v in x.items() if q != 'object']
    y = s['years']; from datetime import date; span = (date.fromisoformat(s['last'][:10]) - date.fromisoformat(s['first'][:10])).days
    lo = min(s['r_at_positions'][0], s['range_3sigma_splits']['r'][1])
    R = {'splits.py fits (chance at least 0.001, no residual over 3.5 sigma)': s['chance'] >= .001 and s['max_sigma'] <= 3.5, 'layup fits (same limits)': ok(l) and l['chance'] >= .001 and l['max_sigma'] <= 3.5, 'programs within 0.1 arcsec at every time': d <= .1, 'splits.py raises no flag': not s['flags'],
         'every orbit within 3 sigma farther than 5 au at the positions': lo > 5, 'at least 5 positions, 4 nights, 2 years': s['positions'] >= 5 and s['nights'] >= 4 and (len(y) >= 2 or span >= 365), 'no known object or isolated tracklet matched today': not KNOWN[k], 'no error in the file check': not fl['errors'] and max(dt, default=0) < .01}
    p = s['place_2027_02_01']; v = 'PASS' if all(R.values()) else 'FAIL'; pd = math.hypot((p['ra'] - l['place_2027_02_01']['ra']) * math.cos(math.radians(p['dec'])), p['dec'] - l['place_2027_02_01']['dec']) * 3600
    OUT['TMOA' + k] = dict(result=v, rules=R, positions=s['positions'], nights=s['nights'], first=s['first'], last=s['last'], frame='heliocentric, ecliptic J2000', epoch_jd_tdb=s['epoch_jd_tdb'],
        splits=els(s) | dict(rms_ra_arcsec=r(s['rms_ra'], 4), rms_dec_arcsec=r(s['rms_dec'], 4), rms_arcsec=r(s['rms'], 4), chi2=r(s['chi2'], 2), dof=s['dof'], chance=r(s['chance'], 4), largest_residual_sigma=r(s['max_sigma'], 2), largest_residual_at=s['max_sigma_where'], flags=s['flags']),
        layup=dict(program='layup 1.1.0 with ASSIST 1.2.3', start=l['how'], chi2_after_each_pass=l['chi2_after_each_pass']) | els(l) | dict(rms_arcsec=r(l['rms'], 4), chi2=r(l['chi2'], 2), dof=l['dof'], chance=r(l['chance'], 4), largest_residual_sigma=r(l['max_sigma'], 2)),
        largest_difference_of_places_arcsec=r(d, 5), same_with_second_engine_of_layup=r(d2, 5), range_3sigma={n: [r(min(a[1], b[0]), 5), r(max(a[2], b[1]), 5)] for n in ('a', 'e', 'i', 'q', 'r') for a, b in [(s['range_3sigma_splits'][n], s['range_3sigma_draws'][n])]}, distance_from_sun_at_positions_within_3sigma_au=[r(x, 3) for x in s['r_at_positions']], unbound_or_inside_5_au_within_3sigma=bool(lo <= 5 or s['range_3sigma_draws']['e'][1] >= 1), sigmas_from_e_equal_1=round((1 - s['elements']['e']) / s['sigma']['e']),
        next_best_distance_in_scan=[min((g for g in s['scan'] if g['chi2'] > s['chi2'] + 9), key=lambda g: g['chi2'], default=None)], weakly_tested_nights=s['splits']['weakly_tested_nights'], H_G015_by_band=s['H_G015'] or None,
        place_2027_02_01=dict(utc='2027-02-01T00:00:00Z', seen_from='center of the Earth (500), astrometric ICRF', ra_deg=r(p['ra'], 5), dec_deg=r(p['dec'], 5), err_ra_cosdec_arcsec=r(p['err_ra'], 2), err_dec_arcsec=r(p['err_dec'], 2), err_long_axis_arcsec=r(p['err_long'], 2), err_short_axis_arcsec=r(p['err_short'], 2), layup_minus_splits_arcsec=r(pd, 3)))
    print(f"| {s['object']} | {v} | {s['positions']} | {s['nights']} | {s['rms']:.3f} | {s['chance']:.3f} | {s['max_sigma']:.2f} | {d:.4f} |", '' if v == 'PASS' else [n for n, q in R.items() if not q], 'loo worst', max((q['miss'], q['left_out'], round(q['pred_err'], 2), round(q['p2'], 4)) for q in s['splits']['without_night'] if 'miss' in q), 'dt', max(dt, default=None), 'pred', p['err_long'], round(pd, 3))
json.dump(dict(note='Made from single-image positions only (no TESS, no sums of images), by AI programs. No astronomer has checked it. Nothing was sent to the Minor Planet Center. Errors are 1 sigma and formal.', objects=OUT), open(sys.argv[2], 'w'), indent=1)
