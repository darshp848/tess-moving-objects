"""Session F, T3 after amendment 2: the continuous family of orbits with the published a, e, i and a distance range.
    fam3.py pred PEAK [el.json]   places of 4,000 orbits per radial sign in every listed DECam exposure  -> W/fam_PEAK.pkl
    fam3.py nsc PEAK              NSC DR2 objects around the strips (NSC exposures)                      -> W/famnsc_PEAK.json
    fam3.py pix PEAK [prefix..]   DR11 pixels at the strips                                              -> W/fampix_PEAK.json
Region: within RREG arcsec of any sample place. Rules: results/followup/s0007_1_4_336_1813_rules_F.txt."""
import sys, os, re, json, pickle, time, numpy as np
import cloud as c, t8, predict3 as p3
from scipy.spatial import cKDTree
from search import orbit, known
W = t8.W; RREG = 2.5; NS = 4000
WIN = dict(V=(21.0, 22.7), r=(21.0, 22.7), g=(21.6, 23.4), i=(20.7, 22.6), z=(20.4, 22.4))
LIM = dict(g=23.3, r=22.6, i=22.3, z=22.0, V=22.8)


def family(T, el, rr=(41.60, 42.90), n=NS, sN=-1):
    out = {}; e2 = dict(el, r=(rr[0] + rr[1]) / 2); box = dict(t8.BOX, r=(rr[1] - rr[0]) / 2)
    for sR in (1, -1):
        s = T.sample(e2, sN, sR, 'A', n=3 * n, seed=7, box=box); w = np.exp(-(s['chi'] - s['chi'].min()) / 2); w[~np.isfinite(w)] = 0; k = np.random.default_rng(8).choice(len(w), n, p=w / w.sum())
        out[f"F N{'+' if sN > 0 else '-'} R{'+' if sR > 0 else '-'}"] = dict(bary=s['bary'][k], jd=s['jd'][k], el={a: v[k] for a, v in s['el'].items()}, dchi2=(s['chi'] - T.chi_lin)[k])
    return out


def exposure_list(pk, S):
    """DECam exposures: NSC DR2 (with depth) and CADC SSOIS (asked with 5 orbits per sign spread over the distance range)."""
    import csv, io
    sys.path.insert(0, '/home/user/wt-s7/tools/b'); import archives as A
    from astropy.time import Time
    f = W + f'famssois_{pk}.json'; X = json.load(open(f)) if os.path.exists(f) else {}; d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
    for b, s in S.items():
        o = np.argsort(s['el']['r7'])
        for j in o[np.linspace(0, len(o) - 1, 5).astype(int)]:
            key = f"{b}|{s['el']['r7'][j]:.3f}"
            if key in X: continue
            jd = s['jd'][j]; sun, sv = known.sun_state(jd); el = A.state_to_elements(s['bary'][j, :3] - sun[0], s['bary'][j, 3:] - sv[0], jd - 2400000.5); R = []; bad = []
            for a_, b_ in ((55200, 57400), (57400, 59200), (59200, 61400)):
                p = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=d(a_), epoch2=d(b_), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
                for t in range(4):
                    try:
                        tx = A.get(A.SSOIS, p, timeout=120).text
                        if tx.startswith('Image'): R += [r for r in csv.DictReader(io.StringIO(tx), delimiter='\t') if r['Telescope/Instrument'] not in ('ZTF', 'WISE', 'Pan-STARRS1', 'ALMA')]; break
                    except Exception as e: tx = str(e)
                    time.sleep(5)
                else: bad.append((a_, b_))
            X[key] = dict(rows=R, no_answer=bad); json.dump(X, open(f, 'w')); print('ssois', key, len(R), 'no answer', bad, flush=True)
    E = {}
    for v in X.values():
        for r in v['rows']:
            m = re.match(r'(c4d_\d{6}_\d{6})', r['Image'])
            if r['Telescope/Instrument'] == 'CTIO-4m/DECam' and m: E.setdefault(m.group(1), dict(exposure=m.group(1), mjd_mid=float(r['MJD']), filter=r['Filter'], exptime=float(r['Exptime'] or 0), depth5=None, src='ssois'))
            elif r['Telescope/Instrument'] != 'CTIO-4m/DECam': E.setdefault(r['Image'].split()[0], dict(exposure=r['Image'].split()[0], mjd_mid=float(r['MJD']), filter=r['Filter'], exptime=float(r['Exptime'] or 0), depth5=None, src='ssois ' + r['Telescope/Instrument']))
    for e in p3.exposures():
        if e['instrument'] == 'c4d': E[e['exposure'][:17]] = dict(exposure=e['exposure'], mjd_mid=float(e['mjd']) + float(e['exptime']) / 172800, filter=e['filter'], exptime=float(e['exptime']), depth5=float(e['depth10sig']) + .75, src='nsc', cra=float(e['ra']), cdec=float(e['dec']))
    return sorted(E.values(), key=lambda e: e['mjd_mid'])


def pred(pk, el=t8.TNO8, rr=(41.60, 42.90)):
    nm, x, sec = c.PEAKS[pk]; T = t8.Track(sec, c.track(nm, x)[0]); S = family(T, el, rr); E = exposure_list(pk, S); rows = []; P = {}
    for b, s in S.items():
        mj = np.array([e['mjd_mid'] for e in E]); O = orbit.Orbits(s['bary'], s['jd'], min(mj.min() + 2400000.5, s['jd'].min()) - 8, max(mj.max() + 2400000.5, s['jd'].max()) + 8, h=4.)
        for e in E:
            if not e['exposure'].startswith('c4d'): continue
            ob, jd = p3.site(e['mjd_mid']); ra, de = known.unit2sky(O.seen(jd, ob)[0]); a, d = float(np.median(ra)), float(np.median(de)); cd = np.cos(np.radians(d))
            if 'cra' in e and np.hypot((a - e['cra']) * cd, d - e['cdec']) > 1.2: continue
            X = np.c_[(ra - a) * cd, de - d] * 3600; L = np.percentile(np.hypot(*X.T), 99)
            rows.append(dict(e, branch=b, ra=a, dec=d, reach=float(L))); P[(b, e['exposure'][:17])] = X.astype('f4')
    rows.sort(key=lambda r: (r['mjd_mid'], r['branch'])); pickle.dump((S, P, rows), open(W + f'fam_{pk}.pkl', 'wb'))
    for r in rows: print(r['branch'], r['exposure'][:17], round(r['mjd_mid'], 4), r['filter'], r['exptime'], r['depth5'] and round(r['depth5'], 2), r['src'], 'RA %.5f Dec %.5f reach %.0f arcsec' % (r['ra'], r['dec'], r['reach']))
    return S, P, rows


def region_test(X, E, N, off=(0, 0)):
    """True for points (E, N arcsec from the strip centre) within RREG of any sample place shifted by off."""
    t = cKDTree(X + np.array(off)); return t.query(np.c_[E, N])[0] <= RREG


def nsc(pk):
    from tap import q
    S, P, rows = pickle.load(open(W + f'fam_{pk}.pkl', 'rb')); fn = W + f'famnsc_{pk}.json'; out = json.load(open(fn)) if os.path.exists(fn) else {}
    for r in rows:
        key = r['branch'] + '|' + r['exposure'][:10]
        if r['src'] != 'nsc' or key in out: continue
        rad = (r['reach'] + 330) / 3600
        m = q(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,nphot,ndetg,ndetr,ndeti,ndetz,ndetvr,gmag,rmag,imag,zmag,vrmag,gerr,rerr,ierr,zerr,vrerr,fwhm,class_star,flags,asemi,bsemi FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{r['ra']},{r['dec']},{rad:.4f})")
        out[key] = dict(ra=r['ra'], dec=r['dec'], mjd=r['mjd_mid'], rad=rad, objects=m); json.dump(out, open(fn, 'w')); print(key, len(m), 'objects', flush=True)


def nsc_eval(pk, nshift=50):
    """Single-night NSC objects in the strip of each NSC exposure night, brightness window applied, and the shifted places."""
    S, P, rows = pickle.load(open(W + f'fam_{pk}.pkl', 'rb')); N = json.load(open(W + f'famnsc_{pk}.json')); res = {}
    for key, v in N.items():
        b, night = key.split('|'); r = next(x for x in rows if x['branch'] == b and x['exposure'].startswith(night)); X = P[(b, r['exposure'][:17])]; cd = np.cos(np.radians(r['dec'])); f = r['filter'][:1]; mk = dict(V='vrmag', g='gmag', r='rmag', i='imag', z='zmag')[f]
        O = [o for o in v['objects'] if abs(float(o['mjd']) - r['mjd_mid']) < 0.3 and float(o['deltamjd']) < 0.3]
        E = np.array([(float(o['ra']) - r['ra']) * cd * 3600 for o in O]); Nn = np.array([(float(o['dec']) - r['dec']) * 3600 for o in O]); mag = np.array([float(o[mk]) for o in O]); win = (mag >= WIN[f][0]) & (mag <= WIN[f][1])
        ins = region_test(X, E, Nn) if len(O) else np.zeros(0, bool); rng = np.random.default_rng(3); cnt = 0; n = 0
        while n < nshift:
            o = rng.uniform(-300, 300, 2)
            if not 80 <= np.hypot(*o) <= 300: continue
            n += 1; cnt += bool((region_test(X, E, Nn, o) & win).any()) if len(O) else 0
        res[key] = dict(exposure=r['exposure'], depth5=r['depth5'], single_night=len(O), in_window=int(win.sum()), inside_any_mag=[dict(O[j], E=float(E[j]), N=float(Nn[j])) for j in np.where(ins)[0]], candidates=[dict(O[j], E=float(E[j]), N=float(Nn[j])) for j in np.where(ins & win)[0]], shifted_with_candidate=cnt, shifted_n=nshift)
        print(key, r['exposure'][:17], 'depth5', r['depth5'] and round(r['depth5'], 2), 'single-night objects', len(O), 'in window', int(win.sum()), 'inside strip (any mag)', int(ins.sum()), 'candidates', int((ins & win).sum()), 'shifted places with one:', cnt, '/', nshift)
        for o in res[key]['candidates']: print('    cand RA %.5f Dec %.5f mjd %.5f ndet %s %s %.2f fwhm %s class_star %s  E %.1f N %.1f' % (float(o['ra']), float(o['dec']), float(o['mjd']), o['ndet'], mk, float(o[mk]), o['fwhm'], o['class_star'], o['E'], o['N']))
    json.dump(res, open(W + f'famnsc_eval_{pk}.json', 'w')); return res


if __name__ == '__main__':
    cmd, pk = sys.argv[1:3]
    if cmd == 'pred':
        el = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else dict(t8.TNO8, rr=(41.60, 42.90)); rr = tuple(el.pop('rr')); pred(pk, el, rr)
    if cmd == 'nsc': nsc(pk); nsc_eval(pk)
    if cmd == 'nsceval': nsc_eval(pk)


# ------------------------------------------------------------------ pixels (DR11 CCD frames from the Legacy Surveys viewer)
_m = {}
def fmap(name):
    """Whole-CCD S/N map of the seeing-smoothed image. dict(sn, bad, w, zp, sd, sig, d5, meta) or None."""
    import pix3
    from scipy.ndimage import gaussian_filter, median_filter
    if name in _m: return _m[name]
    cc = pix3.ccd(name)
    if cc is None: _m[name] = None; return None
    a, w, m = cc; s = np.array(a, 'f8'); bad = ~np.isfinite(s) | (s == 0); med = np.nanmedian(s[~bad]) if (~bad).any() else 0.
    bg = median_filter(np.where(bad, med, s)[::4, ::4], 25); s = np.where(bad, 0, s - np.repeat(np.repeat(bg, 4, 0), 4, 1)[:s.shape[0], :s.shape[1]])
    sig = m['fwhm'] / 2.355; G = gaussian_filter(s, sig); g = G[~bad][::7]; sd = 1.4826 * np.median(np.abs(g - np.median(g))); zp = m['zp'] - 2.5 * np.log10(m['exptime'] or 1)       # pix3.ccd already takes off 0.10
    _m[name] = dict(sn=((G - np.median(g)) / sd).astype('f4'), im=s.astype('f4'), bad=bad, w=w, zp=float(zp), sd=float(sd), sig=float(sig), d5=float(zp - 2.5 * np.log10(5 * sd * 4 * np.pi * sig**2)), meta=m, x0=0, y0=0)
    pix3._c.clear(); return _m[name]


def pix(pk, pre=(), nshift=50):
    import pix3
    from scipy.ndimage import maximum_filter
    S, P, rows = pickle.load(open(W + f'fam_{pk}.pkl', 'rb')); fn = W + f'fampix_{pk}.json'; res = json.load(open(fn)) if os.path.exists(fn) else {}
    for r in rows:
        k = r['exposure'][:17]; key = r['branch'] + '|' + k
        if key in res or (pre and not any(k.startswith(p) for p in pre)) or r['exptime'] < 25: continue
        t0 = time.time(); X = P[(r['branch'], k)].astype('f8'); cd = np.cos(np.radians(r['dec'])); o = np.argsort(X[:, 0]); pts = X[o[np.linspace(0, len(o) - 1, 9).astype(int)]]; L = set(); na = 0
        for e, n in pts:
            l = pix3.listing(r['ra'] + e / 3600 / cd, r['dec'] + n / 3600)
            if l is None: na += 1
            else: L |= set(l)
        me = sorted(l for l in L if l[1] == k); out = dict(branch=r['branch'], exposure=k, mjd=r['mjd_mid'], filter=r['filter'], exptime=r['exptime'], list_no_answer=na, listed=sorted({l[1] + ' ' + l[2] for l in L}))
        if not me: res[key] = dict(out, status='strip not on a CCD of this exposure in DR11'); json.dump(res, open(fn, 'w')); print(key, res[key]['status'], 'listed:', out['listed'], flush=True); continue
        M = [(l[0], fmap(l[0])) for l in me]; M = [(n, q) for n, q in M if q is not None]; OT = [(l[1], l[2], fmap(l[0])) for l in sorted(L) if l[1][4:10] != k[4:10]]; OT = [x for x in OT if x[2] is not None]; f = r['filter'][:1]
        def onchip(E, N):
            ra, de = r['ra'] + np.asarray(E) / 3600 / cd, r['dec'] + np.asarray(N) / 3600; ok = np.zeros(len(ra), bool)
            for n, q in M:
                x, y = q['w'].all_world2pix(ra, de, 0); g = (x > 8) & (x < q['sn'].shape[1] - 8) & (y > 8) & (y < q['sn'].shape[0] - 8); g[g] &= ~q['bad'][np.round(y[g]).astype(int), np.round(x[g]).astype(int)]; ok |= g
            return ok
        cov = onchip(X[::10, 0], X[::10, 1]); Pk = []
        for n, q in M:
            sn = q['sn']; pkm = (sn == maximum_filter(sn, 9)) & (sn >= 5) & ~q['bad']; yy, xx = np.where(pkm); ra, de = q['w'].all_pix2world(xx, yy, 0); E, N = (ra - r['ra']) * cd * 3600, (de - r['dec']) * 3600; near = np.hypot(E, N) < r['reach'] + 320
            for a, b, e_, n_, ra_, de_ in zip(yy[near], xx[near], E[near], N[near], ra[near], de[near]):
                v = [x for x in (pix3.at(o_, ra_, de_) for _, _, o_ in OT) if x is not None]; wd = pix3.width(q, a, b); mag = q['zp'] - 2.5 * np.log10(sn[a, b] * q['sd'] * 4 * np.pi * q['sig']**2)
                Pk.append(dict(E=float(e_), N=float(n_), sn=float(sn[a, b]), others_max=max(v) if v else None, others_n=len(v), fwhm_ratio=float(wd / q['meta']['fwhm']) if np.isfinite(wd) else None, ra=float(ra_), dec=float(de_), mag=float(mag), ccd=n, x=int(b), y=int(a)))
        good = lambda p: p['others_n'] >= 2 and p['others_max'] < 3.5 and p['fwhm_ratio'] is not None and 0.7 <= p['fwhm_ratio'] <= 1.3 and WIN[f][0] <= p['mag'] <= WIN[f][1]
        tr = [p for p in Pk if good(p)]; E = np.array([p['E'] for p in Pk]); N = np.array([p['N'] for p in Pk]); ins = region_test(X, E, N) if len(Pk) else np.zeros(0, bool); gd = np.array([good(p) for p in Pk], bool)
        rng = np.random.default_rng(1); cnt = 0; n = 0; tries = 0
        while n < nshift and tries < 4000:
            o_ = rng.uniform(-300, 300, 2); tries += 1
            if not 80 <= np.hypot(*o_) <= 300 or onchip(X[::20, 0] + o_[0], X[::20, 1] + o_[1]).mean() < 0.9 * max(cov.mean(), .01) / 1.0 and cov.mean() >= .9: continue
            n += 1; cnt += bool((region_test(X, E, N, o_) & gd).any()) if len(Pk) else 0
        d5 = [q['d5'] for _, q in M]
        out.update(status='ok', ccds=[n_ for n_, _ in M], depth5=[round(x, 2) for x in d5], counts=bool(min(d5) >= LIM.get(f, 99)), strip_on_chip=round(float(cov.mean()), 3), other_nights=sorted({(a, b, round(q['d5'], 2)) for a, b, q in OT}), peaks_sn5=len(Pk), transient_starlike_in_window=len(tr),
                   inside_strip=[p for p, i_ in zip(Pk, ins) if i_ and p['others_n'] >= 2 and p['others_max'] < 3.5], candidates=[p for p, i_, g_ in zip(Pk, ins, gd) if i_ and g_], shifted_with_candidate=cnt, shifted_n=n, all_good=tr)
        res[key] = out; json.dump(res, open(fn, 'w'))
        print(key, r['filter'], r['exptime'], 'ccds', out['ccds'], 'depth5', out['depth5'], 'counts', out['counts'], 'strip on chip', out['strip_on_chip'], 'peaks', len(Pk), 'good transients', len(tr), 'candidates', len(out['candidates']), 'shifted with one %d/%d' % (cnt, n), 'other nights', [(a, b) for a, b, _ in out['other_nights']], round(time.time() - t0), 's', flush=True)
        for p in out['inside_strip']: print('     in strip, absent on other nights:', {k_: (round(v, 2) if isinstance(v, float) else v) for k_, v in p.items() if k_ in ('E', 'N', 'sn', 'others_max', 'others_n', 'fwhm_ratio', 'mag', 'ccd')}, 'RA %.5f Dec %.5f' % (p['ra'], p['dec']), 'CANDIDATE' if good(p) else '', flush=True)
        if len(_m) > 30: _m.clear()


if __name__ == '__main__' and sys.argv[1] == 'pix': pix(sys.argv[2], sys.argv[3:])
