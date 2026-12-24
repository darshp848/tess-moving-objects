"""Are our objects among the positions that OrbitSift (Cerati 2026, arXiv 2611.14330) published? Each orbit is carried to the time of every published position. The list itself is not copied here. python gctpos.py DIR_WITH_PSV OUT"""
import sys, glob, json, numpy as np, eph; from astropy.time import Time
L = []
for f in glob.glob(sys.argv[1] + '/*.psv'):
    h = None
    for l in open(f, errors='replace'):
        if l[0] in '#!' or '|' not in l: continue
        c = [x.strip() for x in l.split('|')]
        if 'obsTime' in c: h = c; continue
        v = dict(zip(h, c)); 
        try: L.append((v.get('trkSub') or v.get('permID') or v.get('provID'), v['stn'], v['obsTime'].rstrip('Z'), float(v['ra']), float(v['dec']), v.get('mag'), v.get('band')))
        except (KeyError, ValueError): pass
T = Time([v[2] for v in L]).jd; R, D = np.array([v[3:5] for v in L]).T; print('positions', len(L), 'objects', len({v[0] for v in L}), 'years', Time(T.min(), format='jd').iso[:4], Time(T.max(), format='jd').iso[:4]); O = {}
for n, f in (('S17 object', 's17_orbit8'), ('peak 4', 'peak4_orbit3'), ('peak 3', 'peak3_orbit')):
    o = json.load(open(f'../../results/archive/{f}.json')); F = eph.integrate(np.array(o['state']), o['epoch'], T.min() - 5, T.max() + 5); u, iv = np.unique(T, return_inverse=True); a, d = (np.ravel(x)[iv] for x in eph.sky(F, u, 'W84')); s = np.hypot(((R - a + 180) % 360 - 180) * np.cos(np.radians(D)), D - d); k = np.argsort(s)[:3]; O[n] = [(L[i][0], L[i][2][:10], round(float(s[i]), 3)) for i in k]; print(n, 'nearest (object, date, degrees):', O[n])
    # control of the code: our own measured places must come out at zero
    p = [q for q in json.load(open('../../results/archive/' + dict(s17_orbit8='s17', peak4_orbit3='p4').get(f, 'none') + '_positions.json'))] if f != 'peak3_orbit' else []
    if p: q = p[0]; a, d = (float(np.ravel(x)[0]) for x in eph.sky(F, [q['jd_mid']], q['site'])); print('   control: own position', round(np.hypot((q['ra'] - a) * np.cos(np.radians(d)), q['dec'] - d) * 3600, 2), '"')
json.dump(dict(source='arXiv 2611.14330v6, anc/', positions=len(L), nearest=O), open(sys.argv[2], 'w'), indent=0)
