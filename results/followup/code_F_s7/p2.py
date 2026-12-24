"""Session F, T8 (p2): DECam exposures at the places of worker E's ZTF orbit of p2 (survey-e: s0007_784_1742_ztf.json).
    p2.py list   exposure lists (NSC DR2, CADC SSOIS) and places   -> W/p2_exp.json
    p2.py pix    DR11 pixels, circle of R arcsec                   -> W/p2_pix.json
    p2.py nsc    NSC DR2 objects at the NSC nights                 -> W/p2_nsc.json"""
import sys, os, re, io, csv, json, time, numpy as np
import t8, epred, pix3, predict3 as p3
sys.path.insert(0, '/home/user/wt-s7/tools/b'); import archives as A
from search import known
from astropy.time import Time
W = t8.W; JS = W + 'e_p2_ztf.json'; WIN = dict(V=(21.3, 23.0), r=(21.3, 23.0), g=(21.9, 23.7), i=(21.0, 22.9), z=(20.7, 22.7)); LIM = dict(g=23.6, r=22.9, i=22.6, z=22.3, V=23.1)
R_of = lambda mjd: 1.0 if 58362 <= mjd <= 59395 else 4.0
cmd = sys.argv[1]
if cmd == 'list':
    st = json.load(open(JS))[-1]['fit']; x = np.array(st['barycentric_icrf_state']); jd = st['epoch_jd_tdb']; s, sv = known.sun_state(jd); el = A.state_to_elements(x[:3] - s[0], x[3:] - sv[0], jd - 2400000.5); print({k: round(float(v), 4) for k, v in el.items()}); d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d'); R = []; bad = []
    for a_, b_ in ((55200, 57400), (57400, 59200), (59200, 61400)):
        p = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=d(a_), epoch2=d(b_), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
        for t in range(4):
            try:
                tx = A.get(A.SSOIS, p, timeout=120).text
                if tx.startswith('Image'): R += [r for r in csv.DictReader(io.StringIO(tx), delimiter='\t') if r['Telescope/Instrument'] not in ('ZTF', 'WISE', 'Pan-STARRS1', 'ALMA')]; break
            except Exception as e: tx = str(e)
            time.sleep(5)
        else: bad.append((a_, b_))
    E = {}; T = {}
    for r in R:
        T[r['Telescope/Instrument']] = T.get(r['Telescope/Instrument'], 0) + 1; m = re.match(r'(c4d_\d{6}_\d{6})', r['Image'])
        if r['Telescope/Instrument'] == 'CTIO-4m/DECam' and m: E.setdefault(m.group(1), dict(exposure=m.group(1), mjd_mid=float(r['MJD']), filter=r['Filter'], exptime=float(r['Exptime'] or 0), depth5=None, src='ssois'))
    print('SSOIS', T, 'no answer', bad)
    from tap import q
    N = q("SELECT exposure,instrument,ra,dec,mjd,filter,exptime,depth95,depth10sig,fwhm FROM nsc_dr2.exposure WHERE ra BETWEEN 100 AND 123 AND dec BETWEEN -2 AND 13 ORDER BY mjd"); N = [e for e in N if e['instrument'] == 'c4d']; ex = [(e['exposure'][:17], float(e['mjd']) + float(e['exptime']) / 172800) for e in N]; P, _ = epred.epred(JS, ex)
    for e, p in zip(N, P):
        if np.hypot((p['ra'] - float(e['ra'])) * np.cos(np.radians(p['dec'])), p['dec'] - float(e['dec'])) < 1.2: E[e['exposure'][:17]] = dict(exposure=e['exposure'], mjd_mid=p['mjd_mid'], filter=e['filter'], exptime=float(e['exptime']), depth5=float(e['depth10sig']) + .75, src='nsc')
    L = sorted(E.values(), key=lambda e: e['mjd_mid']); P, _ = epred.epred(JS, [(e['exposure'][:17], e['mjd_mid']) for e in L])
    for e, p in zip(L, P): e.update(ra=p['ra'], dec=p['dec'], R=R_of(e['mjd_mid'])); print(e['exposure'][:17], round(e['mjd_mid'], 4), e['filter'], e['exptime'], e['depth5'] and round(e['depth5'], 2), e['src'], 'RA %.5f Dec %.5f R %.0f' % (e['ra'], e['dec'], e['R']))
    json.dump(L, open(W + 'p2_exp.json', 'w'))
if cmd == 'pix':
    L = json.load(open(W + 'p2_exp.json')); fn = W + 'p2_pix.json'; out = json.load(open(fn)) if os.path.exists(fn) else {}
    for e in L:
        k = e['exposure'][:17]
        if k in out or e['exptime'] < 25: continue
        r = dict(branch='E', exposure=k, mjd_mid=e['mjd_mid'], filter=e['filter'], ra=e['ra'], dec=e['dec'], cov=(np.eye(2) * e['R']**2 / 5.99).tolist()); o = pix3.one(r, half=1250, nshift=50); f = e['filter'][:1]; o['in_window'] = [p for p in o.get('candidates', []) if WIN.get(f, (0, 99))[0] <= p['mag'] <= WIN.get(f, (0, 99))[1]]; o['counts_p2'] = bool(o.get('depth5') is not None and o['depth5'] >= LIM.get(f, 99)); out[k] = o; json.dump(out, open(fn, 'w'))
        print(k, e['filter'], e['exptime'], o['status'], {q: o.get(q) for q in ('ccd', 'depth5', 'counts_p2', 'peaks_sn5', 'transient_starlike', 'shifted_with_candidate', 'centre_sn')}, 'others', len(o.get('other_nights') or []), flush=True)
        for p in o.get('inside', []): print('     inside R:', {q: p[q] for q in ('E', 'N', 'sn', 'others_max', 'others_n', 'fwhm_ratio', 'mag')}, 'RA %.5f Dec %.5f' % (p['ra'], p['dec']), 'CANDIDATE' if p in o['in_window'] else '', flush=True)
if cmd == 'nsc':
    from tap import q
    L = json.load(open(W + 'p2_exp.json')); fn = W + 'p2_nsc.json'; out = json.load(open(fn)) if os.path.exists(fn) else {}
    for e in L:
        k = e['exposure'][:10]
        if e['src'] != 'nsc' or k in out: continue
        m = q(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,ndetvr,ndetg,ndetr,ndeti,ndetz,vrmag,vrerr,gmag,rmag,imag,zmag,fwhm,class_star,flags FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{e['ra']},{e['dec']},0.09)"); out[k] = dict(exp=e, objects=m); json.dump(out, open(fn, 'w')); cd = np.cos(np.radians(e['dec'])); f = e['filter'][:1]; mk = dict(V='vrmag', g='gmag', r='rmag', i='imag', z='zmag')[f]
        E_ = np.array([(float(o['ra']) - e['ra']) * cd * 3600 for o in m]); N_ = np.array([(float(o['dec']) - e['dec']) * 3600 for o in m]); night = np.array([abs(float(o['mjd']) - e['mjd_mid']) < .3 and float(o['deltamjd']) < .3 for o in m]); mag = np.array([float(o[mk]) for o in m]); win = (mag >= WIN[f][0]) & (mag <= WIN[f][1]); here = np.array([abs(float(o['mjd']) - e['mjd_mid']) < 400 for o in m])
        c = night & win & (np.hypot(E_, N_) <= e['R']); rng = np.random.default_rng(2); cnt = 0; n = 0
        while n < 50:
            o_ = rng.uniform(-300, 300, 2)
            if not 20 <= np.hypot(*o_) <= 300: continue
            n += 1; cnt += bool((night & win & (np.hypot(E_ - o_[0], N_ - o_[1]) <= e['R'])).any())
        print(k, e['filter'], 'depth5', round(e['depth5'], 2), 'objects', len(m), 'single-night', int(night.sum()), 'in window', int((night & win).sum()), 'within R', int(c.sum()), 'shifted with one %d/50' % cnt, flush=True)
        for j in np.argsort(np.hypot(E_, N_))[:5]: print('    E %.1f N %.1f mjd %.4f dmjd %.3f ndet %s %s %.2f fwhm %s cs %s flags %s RA %s Dec %s %s' % (E_[j], N_[j], float(m[j]['mjd']), float(m[j]['deltamjd']), m[j]['ndet'], mk, mag[j], m[j]['fwhm'][:4], m[j]['class_star'][:4], m[j]['flags'], m[j]['ra'][:10], m[j]['dec'][:8], 'CANDIDATE' if c[j] else ''), flush=True)
