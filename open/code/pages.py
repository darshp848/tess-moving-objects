"""Writes open/positions.json (layout of link/positions.json) and the pages open/C17.md, C73.md, C76.md from the measured files and open/texts.json."""
import json, os, numpy as np
R = os.environ['R']; W = os.environ['OPEN_WORK']; M = {}
for f in ('measured', 'measured_T'):
    for m in json.load(open(f'{R}/second/{f}.json'))['measurements']: M[m['name']] = m
T = {t['no']: t for t in json.load(open(R + '/tracks.json'))}; X = json.load(open(R + '/texts.json')); out = {}
for name, no in (('A33', 'C17'), ('A34', 'C73'), ('A35', 'C76')):
    P = json.load(open(f'{W}/final_{name}.json')); P.sort(key=lambda p: p['utc_mid']); O = json.load(open(f'{W}/orbit_{name}.json')); res = {r[0]: r[1:] for r in O['residuals']}
    for p in P:
        m = M.get(p['image'])
        if m and 'ra' in m: p['code2_dra'] = round((m['ra'] - p['ra_deg']) * np.cos(np.radians(p['dec_deg'])) * 3600, 3); p['code2_ddec'] = round((m['dec'] - p['dec_deg']) * 3600, 3)
        p['residual_arcsec'] = res.get(p['image'])
    out[name] = dict(object=name, signal=no, trkSub='TMO' + name, positions=P, orbit={k: O[k] for k in ('elements', 'frame', 'epoch_jd_tdb', 'bary_icrf_state_au_auday', 'chi2_ground', 'numbers', 'chi2_with_tess')}); t = T[no]; e = O['elements']; x = X[no]
    s = f"# {name}: signal {no}, {t['name']}, z {t['z']:.1f}\n\nSession open-1, 25 December 2026. **AI sessions did all of this. No astronomer has checked it.** Nothing was sent to anyone.\n\n{x['top']}\n\n## Orbit\nThrough the camera images, with the TESS track as a weak extra (30 arcsec per point): heliocentric, ecliptic J2000, epoch JD {O['epoch_jd_tdb']:.3f} TDB. Errors are formal and too small.\n\n| a (au) | e | i (deg) | q (au) | node | peri | r (au) |\n|---|---|---|---|---|---|---|\n| " + ' | '.join(f"{e[k]['value']:.{d}f} +- {e[k]['sigma']:.{d}f}" for k, d in x['dig']) + f" |\n\nChi-square {O['chi2_ground']:.1f} for {O['numbers']} numbers and 6 unknowns when TESS is left out. {x['orbit']}\n\n## Images (Dark Energy Camera, from the public Legacy Surveys viewer)\n| Middle of exposure, UTC | Band | RA | Dec | Error | S/N | Mag | Residual E, N | Second program minus first E, N | Role |\n|---|---|---|---|---|---|---|---|---|---|\n"
    for p in P: r = p['residual_arcsec'] or ['-', '-']; s += f"| {p['utc_mid'][:19].replace('T', ' ')} | {p['band']} | {p['ra_deg']:.6f} | {p['dec_deg']:+.6f} | {p['rms_ra']:.2f} | {p['sn']} | {p['mag']} | {r[0]:+.2f}, {r[1]:+.2f} | " + (f"{p['code2_dra']:+.2f}, {p['code2_ddec']:+.2f}" if p['code2_dra'] is not None else 'not measured') + f" | {x['role'].get(p['image'], '')} |\n"
    s += "\nEach night left out and predicted from the others (measured minus predicted, arcsec): " + '; '.join(f"{a} {b:+.2f} E {c:+.2f} N" for a, b, c, *_ in O['left_out']) + '.\n\n' + x['rest'] + '\n'; open(f'{R}/{no}.md', 'w').write(s)
json.dump(out, open(R + '/positions.json', 'w'), indent=1)
