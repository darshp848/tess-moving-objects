"""Put together: code 1 + code 2 + orbit -> mpc/<obj>.json, mpc/<obj>_<stn>.psv, and mpc/work/<obj>_summary.txt. final.py OBJ [excluded image ...]"""
import sys, json, os, subprocess, numpy as np; sys.path.insert(0, sys.path[0]); from orbit import *
from scipy.stats import chi2 as X2
OBJ = sys.argv[1]; W = 'mpc/work/'; A = json.load(open(f'{W}{OBJ}_code1.json')); B = json.load(open(f'{W}{OBJ}_code2.json')); START = json.load(open(f'/tmp/w/old_{OBJ}.json')); LOG = []
def say(*a): s = ' '.join(map(str, a)); print(s, flush=True); LOG.append(s)
key = lambda s: ' '.join(s.split()); b2 = {key(p['image']): p for p in B['positions']}
extra = json.load(open(f'{W}{OBJ}_decisions.json')) if os.path.exists(f'{W}{OBJ}_decisions.json') else {}      # image -> reason, written by hand after the comparison
P, X = [], list(A['excluded']) + extra.get('_groups', [])
for p in A['positions']:
    if not p['pass']: 
        if not any(key(x['image']) == key(p['image']) for x in X): X.append({'image': p['image'], 'reason': p.get('note', 'fails a clause')})
        continue
    q = b2.get(key(p['image'])); p['c2'] = q
    if q: d = diff([q['ra_deg']], [q['dec_deg']], p['ra_deg'], p['dec_deg'])[0]; p['d2'] = d
    if p['image'] in extra: X.append({'image': p['image'], 'reason': extra[p['image']]}); continue
    P.append(p)
P.sort(key=lambda p: p['utc_mid']); utc = [p['utc_mid'] for p in P]; stn = [p['stn'] for p in P]; ra, de = (np.array([p[k] for p in P]) for k in ('ra_deg', 'dec_deg')); sig = np.array([[p['rms_ra'], p['rms_dec']] for p in P])
say(OBJ, len(P), 'positions; code 2 minus code 1 (arcsec), flag if over 0.1 or 2 sigma')
for p in A['positions']:
    if 'd2' in p: d = p['d2']; s = np.array([p['rms_ra'], p['rms_dec']]); say('  ', p['image'], np.round(d, 3), 'sigma', np.round(d / s, 1), '***' if (abs(d) > .1).any() or (abs(d / s) > 2).any() else '', 'S/N', round(p['sn'], 1), round(p['c2']['sn'], 1), 'dt %.2f s' % ((Time(p['c2']['utc_mid'].rstrip('Z')) - Time(p['utc_mid'].rstrip('Z'))).sec))
    elif p['pass']: say('  ', p['image'], 'NO CODE 2')
jd, O = observer(utc, stn); ep = 2458855.5; x0 = move(np.array(START['x']), START['ep'], ep); x, C, r, c = fit(x0, ep, jd, O, ra, de, sig); n = 2 * len(P); pr = float(X2.sf(c, n - 6)); E = elerr(x, C, ep); EB = elerr(x, C, ep, bary=True); rms = float(np.sqrt((r**2).mean())); S = sky(x, ep, jd, O)[0]
nights = [int(np.floor(Time(u.rstrip('Z')).jd - (.0 if s in ('W84', 'V00', '695', '645') else .3) + .0)) for u, s in zip(utc, stn)]; N = sorted(set(nights)); arc = (jd.max() - jd.min()) / 365.25
say(f'orbit: chi2 {c:.1f} for {n} numbers and 6 parameters, probability {pr:.3f}; rms {rms:.3f} arcsec per axis; {len(N)} nights, arc {arc:.2f} years; epoch JD {ep} TDB'); say('heliocentric', {k: (round(v[0], 5), float('%.2g' % v[1])) for k, v in E.items()}); say('barycentric', {k: round(v[0], 5) for k, v in EB.items()})
for p, q, s in zip(P, r, sig): say('  ', p['utc_mid'], p['stn'], p['image'], 'residual', np.round(q, 3), 'sigma', np.round(q / s, 1), '*** over 3 sigma' if (abs(q / s) > 3).any() else '')
x2, *_ = fit(x, ep, jd, O, np.array([p['c2']['ra_deg'] if p['c2'] else p['ra_deg'] for p in P]), np.array([p['c2']['dec_deg'] if p['c2'] else p['dec_deg'] for p in P]), sig); say('same with the places of code 2: chi2 %.1f' % _[2], {k: round(v, 5) for k, v in elements(x2, ep).items()})
loo = []
for m in N:
    k = np.array([q != m for q in nights]); 
    if k.sum() < 4: continue
    x1, C1, r1, c1 = fit(x, ep, jd[k], O[k], ra[k], de[k], sig[k]); T, U = predict(x1, C1, ep, jd[~k], O[~k]); d = diff(ra[~k], de[~k], T[:, 0], T[:, 1]); tot = [np.sqrt(np.diag(u) + s**2) for u, s in zip(U, sig[~k])]; e1 = elements(x1, ep); j = int(np.argmax(np.abs(d).max(1))); loo.append(dict(night_left_out=utc[list(~k).index(True)][:10], measured_minus_predicted_arcsec=[round(float(v), 3) for v in d[j]], expected_error_arcsec=[round(float(v), 3) for v in tot[j]], a=round(float(e1['a']), 4), e=round(float(e1['e']), 5), q=round(float(e1['q']), 4))); say('   without', loo[-1])
# brightness reduced to 1 au, G 0.15
sun = np.array([K[0, 10].compute(j) / AU for j in jd]); f = orbit(x, ep, jd.min() - 2, jd.max()); H = {}
for k, p in enumerate(P):
    if p.get('mag') is None: continue
    y = f(jd[k] - S[k, 2] / CL)[0, :3]; rh = np.linalg.norm(y - sun[k]); D = S[k, 2]; al = np.arccos(np.clip((y - sun[k]) @ (y - O[k]) / rh / D, -1, 1)); t = np.tan(al / 2); ph = -2.5 * np.log10(.85 * np.exp(-3.33 * t**.63) + .15 * np.exp(-1.87 * t**1.22)); H.setdefault(p['band'], []).append(p['mag'] - 5 * np.log10(rh * D) - ph)
H = {b: [round(float(np.mean(v)), 2), round(float(np.std(v)), 2), len(v)] for b, v in H.items()}; say('H per band (mean, scatter, number), G 0.15:', H)
# TESS: compared with the ground orbit (error of the orbit at that date included), then added to it
T = {}
try:
    TT, TO, TR, TD, TS, TN = [], [], [], [], [], []
    if OBJ == 'A14':                                                                                  # TESS-only orbit of 24 December (n1_orbit0), sampled at five dates per sector as it was made
        q = json.load(open('/tmp/w/tessorb_A14.json')); G = {'S20 1-2': 2458855.0, 'S47 1-1': 2459593.0}
        for g, m0 in G.items(): t = m0 + np.linspace(-11, 11, 5); o = np.array([(K[0, 3].compute(j) + K[3, 399].compute(j)) / AU for j in t]); s_ = sky(np.array(q['x']), q['ep'], t, o)[0]; TT += list(t); TO += list(o); TR += list(s_[:, 0]); TD += list(s_[:, 1]); TS += [11.6] * 5; TN += [g] * 5
    else:
        import requests; tr = json.load(open('/tmp/w/tracks.json'))
        for g in tr['groups'][OBJ]:
            q = tr['tracks'][g]; t = np.array(q['t']); v = requests.get('https://ssd.jpl.nasa.gov/api/horizons.api', params=dict(format='json', COMMAND="'-95'", CENTER="'500@0'", EPHEM_TYPE="'VECTORS'", REF_PLANE="'FRAME'", OUT_UNITS="'AU-D'", VEC_TABLE="'1'", CSV_FORMAT="'YES'", TLIST="'" + ' '.join('%.6f' % j for j in t) + "'", TIME_TYPE="'TDB'", OBJ_DATA="'NO'"), timeout=40).json()['result']; o = np.array([[float(z) for z in l.split(',')[2:5]] for l in v.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]); TT += list(t); TO += list(o); TR += list(q['ra']); TD += list(q['dec']); TS += [7.35 * (len(t) / 2)**.5] * len(t); TN += [g] * len(t)
    TT, TO, TR, TD, TS, TN = map(np.array, (TT, TO, TR, TD, TS, TN)); M, U = predict(x, C, ep, TT, TO); d = diff(TR, TD, M[:, 0], M[:, 1])
    for g in dict.fromkeys(TN): k = TN == g; T[str(g)] = dict(TESS_minus_ground_orbit_mean_arcsec=[round(float(z), 1) for z in d[k].mean(0)], error_of_ground_orbit_there_arcsec=[round(float(z), 1) for z in np.sqrt(np.mean([np.diag(U[i]) for i in np.flatnonzero(k)], 0))], largest_single_arcsec=round(float(np.hypot(*d[k].T).max()), 1))
    o_ = np.argsort(np.r_[jd, TT]); x3, C3, r3, c3 = fit(x, ep, np.r_[jd, TT], np.vstack([O, TO]), np.r_[ra, TR], np.r_[de, TD], np.vstack([sig, np.c_[TS, TS]])); e3 = elerr(x3, C3, ep); rg = r3[:len(jd)]; T['orbit_with_TESS_added'] = dict(a=[round(e3['a'][0], 4), round(e3['a'][1], 4)], e=[round(e3['e'][0], 5), round(e3['e'][1], 5)], q=[round(e3['q'][0], 4), round(e3['q'][1], 4)], chi2_ground=round(float(((rg / sig)**2).sum()), 1), TESS_largest_arcsec=round(float(np.hypot(*r3[len(jd):].T).max()), 1), tess_error_used_arcsec=7.35)
except Exception as e: T['error'] = type(e).__name__ + str(e)[:80]
say('TESS (one pixel is 21 arcsec):', T)
MODE = {}; trk = 'TM' + 'OA%02d' % int(OBJ[1:]); f2 = lambda v: None if v is None else round(float(v), 4)
J = {'object': OBJ, 'trkSub': trk, 'verdict': extra.get('_verdict'), 'status': 'Prepared from archive images by AI sessions; no astronomer has checked it; nothing was sent to the MPC.', 'code_difference_notes': extra.get('_notes'), 'orbit': {'epoch_jd_tdb': ep, 'elements_heliocentric_ecliptic_J2000': {k: [round(v[0], 6), float('%.3g' % v[1])] for k, v in E.items()}, 'elements_barycentric': {k: round(v[0], 6) for k, v in EB.items()}, 'state_barycentric_icrf_au_auday': [float(v) for v in x], 'cov': C.tolist(), 'chi2': round(c, 2), 'numbers': n, 'parameters': 6, 'probability': round(pr, 4), 'rms_arcsec': round(rms, 4), 'nights': len(N), 'arc_years': round(arc, 3), 'H_by_band_G015': H, 'errors': 'formal, from the reported position errors', 'leave_one_night_out': loo, 'TESS_check': T},
     'positions': [dict(image=p['image'], stn=p['stn'], utc_mid=p['utc_mid'], ra_deg=round(p['ra_deg'], 7), dec_deg=round(p['dec_deg'], 7), rms_ra=round(p['rms_ra'], 3), rms_dec=round(p['rms_dec'], 3), sn=round(p['sn'], 1), mag=f2(p.get('mag')), mag_err=f2(p.get('mag_err')), band=p.get('band'), exptime_s=p['exptime_s'], program=p.get('program'), expnum=p.get('expnum'), n_gaia=p['n_gaia'], centroid=[f2(p['centroid_ra']), f2(p['centroid_dec'])], tie=[f2(p['tie_ra']), f2(p['tie_dec'])], floor=p['floor'], code2_dra=f2(p['d2'][0]) if 'd2' in p else None, code2_ddec=f2(p['d2'][1]) if 'd2' in p else None, res_ra=f2(q[0]), res_dec=f2(q[1]), note=p.get('note')) for p, q in zip(P, r)], 'excluded': X, 'asteroids': A.get('asteroids')}
json.dump(J, open(f'mpc/{OBJ}.json', 'w'), indent=1)
TEL = {'W84': ('Cerro Tololo-DECam', 'Blanco 4m', 4.0, .263, 'DECam images, NOIRLab / Legacy Surveys'), 'V00': ('Kitt Peak-Bok', 'Bok 2.3m', 2.3, .454, '90Prime images (BASS), Legacy Surveys'), '695': ('Kitt Peak', 'Mayall 4m', 4.0, .26, 'Mosaic3 images (MzLS), Legacy Surveys'), 'T14': ('Canada-France-Hawaii Telescope, Maunakea', 'CFHT 3.6m', 3.6, .187, 'MegaCam images, CADC'), 'F51': ('Pan-STARRS 1, Haleakala', 'Pan-STARRS 1 1.8m', 1.8, .25, 'Pan-STARRS 1 single-epoch warps, MAST'), '645': ('Apache Point-Sloan Digital Sky Survey', 'SDSS 2.5m', 2.5, .396, 'SDSS imaging frames, DR17')}
for s in sorted(set(stn)):
    Q = [p for p in P if p['stn'] == s]; nm, tel, ap, px, src = TEL[s]; C_ = [f'Archival {src}, {Q[0]["utc_mid"][:4]} to {Q[-1]["utc_mid"][:4]}.', f'One orbit fits these and the positions of the other stations ({trk}).' if len(set(stn)) > 1 else 'One orbit fits all positions.', 'Times are mid-exposure. The search started from TESS images.', 'Archival images: single positions of a night cannot be repeated.', 'Search, measurements and checks were done with AI tools (Claude); no astronomer has checked them.']; assert max(map(len, C_)) <= 100, C_
    L = ['# version=2022', '# observatory', '! mpcCode ' + s, '! name ' + nm, '# submitter', '! name [submitter]', '# measurers', '! name [submitter]', '# telescope', '! name ' + tel, '! design Reflector', f'! aperture {ap}', '! detector CCD', f'! pixelScale {px}', '# comment'] + ['! line ' + c_ for c_ in C_] + ['permID|trkSub|obsSubID|mode|stn|obsTime|ra|dec|rmsRA|rmsDec|astCat|mag|rmsMag|band|photCat|exp|remarks']
    for p in Q: m = f"{p['mag']:.2f}|{p['mag_err']:.2f}|P{p['band'][-1]}|PS1_DR2" if p.get('mag') is not None else '|||'; sid = p['image'].replace(' camcol ', '-').replace(' field ', '-').replace(' band ', '-').replace('SDSS run ', 'SDSS_').replace(' ', '_').replace('(', '').replace(')', '')[:40]; rem = ' '.join(str(v) for v in (p.get('program') if p.get('program') != 'NOTBASS' else 'BASS survey', 'expnum' if p.get('expnum') else None, p.get('expnum')) if v).replace('|', ' ')[:150]; L.append(f"|{trk}|{sid}|{MODE.get(s, 'CCD')}|{s}|{p['utc_mid']}|{p['ra_deg']:.7f}|{p['dec_deg']:+.7f}|{p['rms_ra']:.3f}|{p['rms_dec']:.3f}|Gaia3|{m}|{p['exptime_s']:.0f}|{rem}"); assert L[-1].count('|') == 16
    open(f'mpc/{OBJ}_{s}.psv', 'w', newline='\n').write('\n'.join(L) + '\n')
json.dump(dict(x=[float(v) for v in x], ep=ep), open(f'/tmp/w/new_{OBJ}.json', 'w')); open(f'{W}{OBJ}_summary.txt', 'w').write('\n'.join(LOG) + '\n')
