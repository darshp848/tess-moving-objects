"""Second program against first, position by position. Fills code2 fields of three/positions.json and writes S/sp/OBJ.{json,psv} with the positions that two programs share (limits: 0.15 arcsec per axis and 3 combined errors)."""
import json, os, numpy as np
S = os.environ['S']; F = '../positions.json'; J = json.load(open(F)); M = json.load(open('../second/measured.json'))
def key(p): return {f"decam-{p.get('expnum')}-{p['chip']}", p['image'], p['image'] + '_ori'}
for o in ('A33', 'A34', 'A35'):
    for p in J[o]['positions']:
        m = [e for e in M if e['name'] in key(p)]
        if m and m[0].get('sources'):
            c = np.cos(np.radians(p['dec_deg'])); s = min(m[0]['sources'], key=lambda s: np.hypot((s['ra'] - p['ra_deg']) * c, s['dec'] - p['dec_deg'])); p.update(code2_dra=round((s['ra'] - p['ra_deg']) * c * 3600, 3), code2_ddec=round((s['dec'] - p['dec_deg']) * 3600, 3), code2_err=[round(v, 3) for v in s['err_total_arcsec']], code2_sn=round(s['sn'], 1), code2_by='three-1')
        elif p.get('code2_dra') is not None and 'code2_by' not in p: p.update(code2_err=None, code2_by='open-1')
        a, b = p.get('code2_dra'), p.get('code2_ddec'); p['two_programs_agree'] = None if a is None else bool(max(abs(a), abs(b)) <= .15 and all(abs(d) <= 3 * np.hypot(e, f) for d, e, f in zip((a, b), (p['rms_ra'], p['rms_dec']), p['code2_err'] or (p['rms_ra'], p['rms_dec']))))
    P = J[o]['positions']; A = [p for p in P if p['two_programs_agree']]; print(o, 'positions', len(P), 'agree', len(A), 'nights', len({p['utc_mid'][:10] for p in A}), A[0]['utc_mid'][:10], A[-1]['utc_mid'][:10]); [print('   not:', p['image'], p['code2_dra'], p['code2_ddec'], p['sn']) for p in P if not p['two_programs_agree']]; [print('   new:', p['image'], p['code2_dra'], p['code2_ddec'], p['code2_err'], p['sn'], p['code2_sn']) for p in P if p.get('session') == 'three-1']
    json.dump(dict(object=o, positions=A, orbit={}), open(f'{S}/sp/{o}.json', 'w')); H = ['permID', 'provID', 'trkSub', 'mode', 'stn', 'obsTime', 'ra', 'dec', 'rmsRA', 'rmsDec', 'astCat']; open(f'{S}/sp/{o}.psv', 'w').write('|'.join(H) + '\n' + ''.join('|'.join(['', '', o, 'CCD', p['stn'], p['utc_mid'][:23] + 'Z', f"{p['ra_deg']:.7f}", f"{p['dec_deg']:.7f}", str(p['rms_ra']), str(p['rms_dec']), 'Gaia3']) + '\n' for p in A))
json.dump(J, open(F, 'w'), indent=1)
