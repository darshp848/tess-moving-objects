"""Tables of exposures for A19, A24, A27, A2 (JSON in arcs/work) and arcs/EXPOSURES.md for all objects, from the archive lists in /tmp/w."""
import json, os, re, numpy as np, pred; from astropy.time import Time
from cand import M; Q = '/tmp/w/q/'; POS = json.load(open(pred.R / 'positions.json')); C = json.load(open(Q + 'cand.json'))
SPECIAL = {'1534608p': 'rule 6: a dead column runs within 4 pixels of the place', 'decam-289587-N19': 'rule 5: 6 pixels from the chip edge, on flagged pixels', 'decam-193621-S27': 'rule 5: 3 pixels from the chip edge, masked', 'decam-289928-N19': 'rule 4: a fixed source lies 0.4 arcsec away', 'decam-916609-S31': 'rule 6: flagged pixels within 4 pixels, 35 pixels from the edge; the second program sees it (S/N 7.8, 0.02 arcsec from the orbit)', 'decam-1201507-S5': 'image taken through cloud: limit r 20.5', 'decam-1325841-S27': 'too shallow, nothing seen', 'decam-357356-N23': 'cut by the survey (1.8 arcsec seeing, shallow); star fit failed', 'decam-662396-N11': 'a star of magnitude 19 at the place', 'decam-901802-S1': 'nothing at S/N 5'}
def rows(o, W):
    out = []; seen = set(); acc = {p['image'] for p in POS.get(o, {}).get('positions', [])}
    def meas(k):
        f = f'{W}out/{k}.json'
        if not os.path.exists(f): return {}
        return json.load(open(f))
    for q in C:
        if q['obj'] != o: continue
        k = f"{q['camera']}-{int(q['expnum'])}-{q['ccdname']}"; m = meas(k); lim = None; z = m.get('zp') or {}
        if m.get('sky_sd') and isinstance(z, dict) and z.get('zp'): lim = round(z['zp'] - 2.5 * np.log10(5 * m['sky_sd']), 2)
        st = 'accepted' if k in acc else 'position already reported' if q['old'] else ('weak' if 3.5 <= m.get('sn', 0) < 5 else 'nothing' if m.get('sn', 0) < 3.5 else 'not accepted') if m else ('listed only' if q['esn'] < 5 else 'not opened'); why = SPECIAL.get(k, '')
        if st in ('not accepted',) and not why: why = 'width %.2f' % m['width'] if m.get('width') and not .7 <= m['width'] <= 1.4 else 'see notes'
        if o == 'A19' and k in ('decam-729408-S13', 'decam-729409-S13', 'decam-826578-S4'): st, why = 'left out by session mpc-3', 'chip edge'
        if o != 'A19' and st == 'not opened': why = 'other exposures of the same season are in the reported list or time was short'
        out.append(dict(utc=q['utc'], telescope=dict(decam='Blanco DECam', mosaic='Mayall Mosaic3').get(q['camera'], q['camera']), id=k, band=q['filter'], exptime_s=q['exptime'], expected_sn=round(q['esn'], 1), measured_sn=round(m['sn'], 1) if m.get('sn') else None, limit_5sigma=lim, status=st, reason=why)); seen.add(round(q['mjd'], 5))
    for f in (f'{Q}hold_{o}.json',):
        if not os.path.exists(f): continue
        for q in json.load(open(f)):
            if not q['holds']: continue
            t = Time(q['utc']).mjd
            if any(abs(t - x) < .0003 for x in seen): continue
            seen.add(round(t, 5)); k = q['name'] + ('p' if q['coll'] == 'CFHT' else ''); m = meas(k); why = SPECIAL.get(k, '')
            if q['coll'] == 'NOAO': st, why = 'cannot be reached', "only at NOIRLab's archive, which resets connections from here"
            elif q['coll'].startswith('SUBARU'): st, why = 'cannot be reached', 'raw data at SMOKA need an account'
            elif k in acc: st = 'accepted'
            elif m: st = 'nothing' if m.get('sn', 0) < 5 else 'not accepted'
            else: st = 'position already reported' if any(abs(t - Time(p['utc_mid'].rstrip('Z')).mjd) < .002 for p in json.load(open(pred.R / f'work/{o}_old.json'))['positions']) else 'not opened'
            nm = next((n for n in q['products'] if n.startswith(('c4d', 'ksb', 'k4m', 'HSC'))), k); z = m.get('zp'); lim = m.get('lim5') or (round(z['zp'] - 2.5 * np.log10(5 * m['sky_sd']), 2) if isinstance(z, dict) and z.get('zp') and m.get('sky_sd') else None)
            out.append(dict(utc=q['utc'], telescope={'decam': 'Blanco DECam', 'MegaPrime': 'CFHT MegaCam', 'HSC': 'Subaru HSC'}.get(q['inst'], q['inst']), id=re.sub('_(oo|op|or).*', '', nm), band=q['band'].split()[0], exptime_s=float(q['exp'] or 0) or None, expected_sn=None, measured_sn=round(m['sn'], 1) if m.get('sn') else None, limit_5sigma=lim, status=st, reason=why))
    if os.path.exists(Q + 'eso_hits.json'):
        for q in json.load(open(Q + 'eso_hits.json')):
            if q['obj'] == o and q['instrument'] != 'VIRCAM': out.append(dict(utc=Time(float(q['mjd_obs']), format='mjd').isot[:19], telescope='ESO ' + q['instrument'], id=q['dp_id'], band=q['filter_path'], exptime_s=round(float(q['exposure'])), expected_sn=None, measured_sn=None, limit_5sigma=None, status='listed only', reason='expected S/N under 5'))
    f = f'/tmp/w/{o.lower()}/smoka.json'
    if os.path.exists(f):
        for q in json.load(open(f)):
            if q[-1] and q[1][:3] in ('HSC', 'SUP') and not any(r['utc'][:16] == f'{q[2]}T{q[3]}'[:16] for r in out): out.append(dict(utc=f'{q[2]}T{q[3][:8]}', telescope='Subaru ' + dict(HSC='HSC', SUP='Suprime-Cam')[q[1][:3]], id=q[1], band=q[5].split()[-1], exptime_s=float(q[4]), expected_sn=None, measured_sn=None, limit_5sigma=None, status='cannot be reached', reason=f'raw data at SMOKA need an account; place {q[0]} deg from the field center, chip gaps not tested'))
    out.sort(key=lambda r: r['utc']); json.dump(out, open(pred.R / f'work/{o}_exposures.json', 'w'), indent=0); return out
A = {o: rows(o, W) for o, W in (('A19', '/tmp/w/m/'), ('A24', '/tmp/w/late/'), ('A27', '/tmp/w/late/'), ('A2', '/tmp/w/late/'))}
for o in ('A13', 'A32', 'A5'): d = json.load(open(pred.R / f'work/{o}_exposures.json')); A[o] = d if isinstance(d, list) else d['exposures']
L = ['# All exposures considered (session arcs-1, 25 December 2026)', '', 'Made by AI sessions; no astronomer has checked it. Nothing was sent to anyone. "Expected S/N" is a rough estimate from exposure time and seeing; clouds and moonlight are not in it. S/N is the highest within 1.5 arcsec of the predicted place. Times are the start for the archive lists and for A32, A5 and A13 as given in their files. The same tables as data: `work/<object>_exposures.json`.', '']
for o in ('A13', 'A19', 'A32', 'A5', 'A27', 'A2', 'A24'):
    R = A[o]; n = {}; [n.__setitem__(r['status'], n.get(r['status'], 0) + 1) for r in R]; L += [f'## {o}', '', '; '.join(f'{k}: {v}' for k, v in n.items()), '', '| UTC | Telescope | Id | Band | s | Expected S/N | Measured S/N | 5-sigma limit | Status | Reason |', '|' + '---|' * 10]; ps = 0
    for r in R:
        if 'arrs' in str(r.get('telescope')) and o == 'A13': ps += 1; continue
        a = lambda v: '' if v is None else (f'{v:.1f}'.rstrip('0').rstrip('.') if isinstance(v, float) else str(v)); ms = r.get('measured_sn', r.get('measured_sn_or_limit')); L.append(f"| {r['utc'][:19]} | {r['telescope']} | {r['id']} | {r['band']} | {a(r['exptime_s'])} | {a(r['expected_sn'])} | {a(ms)} | {a(r.get('limit_5sigma'))} | {r['status']} | {r['reason']} |")
    if ps: L.append(f'| 2009 to 2015 | Pan-STARRS | {ps} single warps, listed in the data file | griz | 30 to 45 | up to 2.5 | | | added along the orbit, see RESULT.md | too shallow one by one |')
    L.append('')
open(pred.R / 'EXPOSURES.md', 'w').write('\n'.join(L)); print({o: len(v) for o, v in A.items()}, os.path.getsize(pred.R / 'EXPOSURES.md'))
