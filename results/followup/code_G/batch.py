"""Session G: worker E's two-night ground test (code_e) for a batch of peaks, without editing code_e.
batch.py list     : orbit cloud from the TESS track, exposure list (CADC SSOIS, 5 orbits across the cloud, +-40 days), predicted places -> /root/work/g_b/pred.txt
batch.py nsc      : NSC DR2 objects near each predicted place (0.14 deg)
batch.py link     : pairs of star-like single detections on two nights that fit one bound orbit with the TESS track; 40 shifted clouds as chance rate
Peaks and controls are in PEAKS below: key -> (file stem, x, sector). Tracks: /root/work/g_b/known/<stem>_known.json (copied from the survey branches)."""
import os, sys, json, csv, io, pickle, numpy as np
os.environ['TESS_KNOWN_CACHE'] = '/root/work/g_b/cache'
sys.path.insert(0, '../code_e'); sys.path.insert(0, '/root/work/fu13/b/tools/b'); sys.path.insert(0, '/home/user/tess-moving-objects')
import cloud as c
W = '/root/work/g_b/'; STAR = os.environ.get('STAR', '1') == '1'  # STAR=0: no width cut (dated rule change in batch_rules_G.txt)
PEAKS = {'b1': ('s0007_1_4', 301.0, 7), 'b2': ('s0007_1_4', 1659.2, 7), 'b3': ('s0007_1_3', 1868.2, 7), 'b4': ('s0008_1_4', 1531.8, 8), 'b5': ('s0008_1_4', 424.4, 8),
         'b6': ('s0001_1_4', 1122.7, 1), 'b7': ('s0009_1_3', 1667.5, 9), 'b8': ('s0002_1_3_slow', 1622.7, 2), 'c1': ('s0002_1_3', 1523.3, 2), 'c2': ('s0002_1_3', 1475.3, 2)}  # c1 2012 RQ22, c2 2018 PR175
c.PEAKS = PEAKS; c.R = W + 'known/'
import archives as A
from astropy.time import Time
from search import known
A.SITES['ctio'] = (-30.16606, -70.81489, 2215.)
def site(jd): m = jd - 2400000.5 - 69.184 / 86400; return known.eph()[0, 3].compute(jd) / known.AU + known.eph()[3, 399].compute(jd) / known.AU + A.topo('ctio', (float(m),))[0]
def rows(el, a, b):
    d = lambda m: Time(m, format='mjd').to_datetime().strftime('%Y %m %d')
    p = dict(lang='en', search='orbel', epoch=f"{el['epoch'] + 2400000.5:.5f}", a=f"{el['a']:.7f}", e=f"{el['e']:.7f}", i=f"{el['i']:.6f}", longi=f"{el['node']:.6f}", peri=f"{el['peri']:.6f}", anom=f"{el['M']:.6f}", epoch1=d(a), epoch2=d(b + 1), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
    s = A.get(A.SSOIS, p, timeout=90).text
    if not s.startswith('Image'): raise RuntimeError('SSOIS: ' + s[:200])
    return list(csv.DictReader(io.StringIO(s), delimiter='\t'))
def do_list(days=40.):
    out = open(W + 'pred.txt', 'w'); exp = {}
    for k, (n, x, s) in PEAKS.items():
        t, h = c.track(n, x); S = c.cloud(s, t, n=4000); m = S['t0'] + 56999.5; X = S['helio']; ok = np.where((S['el']['a'] > 0) & (S['el']['e'] < .97))[0]; e = S['el']
        pl = c.places(S, [m + 2400000.5 + days])[0]; o = ok[np.argsort(pl[0][ok])]; pick = o[np.linspace(.03 * len(o), .97 * len(o) - 1, 5).astype(int)]; R = {}
        for j in pick:
            el = A.state_to_elements(X[j, :3], X[j, 3:], S['jd'][j] - 2400000.5 - 0.0008)
            try:
                for r in rows(el, m - days, m + days):
                    if 'DECam' in r['Telescope/Instrument']: R.setdefault(r['Image'][:17], dict(image=r['Image'][:17], mjd=float(r['MJD']), filt=r['Filter'], exptime=float(r['Exptime'] or 0), n=0))['n'] += 1
            except Exception as ex: print(k, 'SSOIS failed', str(ex)[:120], flush=True)
        im = sorted(R.values(), key=lambda r: r['mjd']); exp[k] = im; print(k, h['id'], 'z %.1f' % h['z'], 'r', c.pc(e['r'])[1:4], 'i', c.pc(e['i'])[1:4], 'DECam exposures:', len(im), flush=True)
        if not im: pickle.dump((S, []), open(W + k + '.pkl', 'wb')); continue
        P = c.places(S, [r['mjd'] + 2400000.5 + 69.184 / 86400 for r in im], site); pickle.dump((S, [(r['image'], r['mjd'], r['filt'], p) for r, p in zip(im, P)]), open(W + k + '.pkl', 'wb'))
        for r, (ra, de) in zip(im, P):
            a, d = np.median(ra), np.median(de); Xs = np.array([(ra - a) * np.cos(np.radians(d)), de - d]) * 3600; C = np.cov(Xs) + 4 * np.eye(2); w = np.linalg.eigvalsh(C)**.5
            l = '%s %s %.5f %s RA %.5f Dec %.5f 1 sigma E %.1f N %.1f corr %.2f, axes %.1f x %.1f arcsec 95%% area %.0f sq arcsec exp %.0f s orbits %d' % (k, r['image'], r['mjd'], r['filt'], a, d, *np.sqrt(np.diag(C)), C[0, 1] / np.sqrt(C[0, 0] * C[1, 1]), w[1], w[0], np.pi * 5.99 * w[0] * w[1], r['exptime'], r['n']); out.write(l + '\n'); out.flush()
    json.dump(exp, open(W + 'exp.json', 'w'))
def do_nsc():
    from nsc import q; seen = set()
    for l in open(W + 'pred.txt'):
        f = l.split(); k, im, ra, de = f[0], f[1], float(f[5]), float(f[7]); o = f'{W}obj_{k}_{im}.pkl'
        if os.path.exists(o) or (k, im[:12]) in seen: continue
        seen.add((k, im[:12]))
        try: m = q(f"SELECT id,ra,dec,raerr,decerr,mjd,deltamjd,ndet,nphot,ndetg,ndetr,ndeti,ndetz,ndetvr,gmag,rmag,imag,zmag,vrmag,gerr,rerr,ierr,zerr,vrerr,fwhm,class_star,flags,asemi,bsemi FROM nsc_dr2.object WHERE 't'=Q3C_RADIAL_QUERY(ra,dec,{ra},{de},0.14)", tries=5)
        except Exception as e: print(k, im, 'failed', str(e)[:200], flush=True); continue
        pickle.dump(m, open(o, 'wb')); print(k, im, 'objects', len(m), 'one detection in this exposure', sum(int(x['ndet']) == 1 and abs(float(x['mjd']) - float(f[2])) < .002 for x in m), flush=True)
def do_link(keys):
    import link_ground as l
    l.D = W; l.ALL = PEAKS; l.FW = {}; rng = np.random.default_rng(1); l.B['VR'] = 'VR'; s0 = l.singles  # VR exposures count too (NSC columns vrmag, vrerr)
    def s1(k, im, band):
        m = s0(k, im, band)
        if m is not None:
            for x in m: x['VRmag'] = x.get('vrmag', ''); x['VRerr'] = x.get('vrerr', '')
        return m
    l.singles = s1
    for k in keys:
        if not pickle.load(open(W + k + '.pkl', 'rb'))[1]: print(k, 'no DECam exposure'); continue
        print(k, PEAKS[k]); N, o = l.run(k, star=STAR); c0 = []
        for _ in range(40): r, a = rng.uniform(80, 250), rng.uniform(0, 2 * np.pi); c0.append(len(l.run(k, (r * np.cos(a), r * np.sin(a)), False, STAR)[1]))
        print('   pairs that fit one orbit:', len(o), '; in 40 shifted places: mean %.2f, share with any %.2f' % (np.mean(c0), np.mean(np.array(c0) > 0)), flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'list': do_list()
    elif sys.argv[1] == 'nsc': do_nsc()
    else: do_link(sys.argv[2:] or list(PEAKS))
