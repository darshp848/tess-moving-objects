"""Exposures of all telescopes on the joint orbit of p4, 2012 to 2024. p4_exp.py [extra.json]"""
import sys, json, csv, io, pickle, numpy as np, joint as j, cloud as c, nbody, pix, link_ground as l
import archives as A
from astropy.time import Time
from search import orbit
g = json.load(open('/root/work/fu13/p4obs.json')) + (json.load(open(sys.argv[1])) if len(sys.argv) > 1 else []); m = j.J('p4', [j.T('s0039_1_4', 1292.0, 39)], g); f = m.fit(pickle.load(open('/root/work/fu13/p4three.pkl', 'rb'))['p']); j.show(f, m); pickle.dump({k: f[k] for k in ('p', 'C', 'chi', 'el')}, open('/root/work/fu13/p4now.pkl', 'wb'))
if __name__ == '__main__':
    R = {}
    for a in np.arange(57800, 60700, 365.):
        P, S = nbody.where(f, [a + 180], 1); Q = orbit.Orbits(S['bary'][:1], S['jd'][:1], 2456100, 2460900); jd = np.floor(a + 180 + 2400000.5); from search import known
        i = int(round((jd - Q.t[0]) / (Q.t[1] - Q.t[0]))); s, sv = known.sun_state(Q.t[i]); e = A.state_to_elements(Q.X[i, :, 0] - s[0], Q.V[i, :, 0] - sv[0], Q.t[i] - 2400000.5); d = lambda t: Time(t, format='mjd').to_datetime().strftime('%Y %m %d')
        q = dict(lang='en', search='orbel', epoch=f"{e['epoch'] + 2400000.5:.5f}", a=f"{e['a']:.7f}", e=f"{e['e']:.7f}", i=f"{e['i']:.6f}", longi=f"{e['node']:.6f}", peri=f"{e['peri']:.6f}", anom=f"{e['M']:.6f}", epoch1=d(a), epoch2=d(a + 365), eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
        try: s = A.get(A.SSOIS, q, timeout=90).text
        except Exception as x: print('list failed', a, str(x)[:80]); continue
        if s.startswith('Image'):  # raw duplicates (tu...) are skipped
            for x in csv.DictReader(io.StringIO(s), delimiter='\t'):
                if not x['Image'].startswith('tu') and any(t in x['Telescope/Instrument'] for t in ('DECam', 'MegaCam', 'HSC', 'OMEGACAM')): R.setdefault(x['Image'][:17], (float(x['MJD']), x['Filter'], float(x['Exptime'] or 0), x['Telescope/Instrument']))
    L = sorted(R.items(), key=lambda q: q[1][0]); P, _ = nbody.where(f, [q[1][0] for q in L], 200); out = []
    for (i, (mj, b, t, T)), (ra, de) in zip(L, P):
        cd = np.cos(np.radians(de[0])); V = np.cov(np.array([(ra - ra[0]) * cd, de - de[0]]) * 3600) + .01 * np.eye(2); w = np.sqrt(np.linalg.eigvalsh(V)); v = ''
        if 'DECam' in T and w[1] < 150:
            q = pix.lst(ra[0], de[0]); z = A.decam_sec(i); v = [(y, k) for n, (y, k, _) in q.items() if A.decam_sec(n)[0] == z[0] and abs(A.decam_sec(n)[1] - z[1]) < 5] if z else ''
        out.append(dict(im=i, mjd=mj, filt=b, exp=t, tel=T, ra=float(ra[0]), dec=float(de[0]), ax=[float(w[1]), float(w[0])], view=v)); print(T[:14], i, '%.4f' % mj, b, t, 'RA %.5f Dec %.5f err %.1f x %.1f' % (ra[0], de[0], w[1], w[0]), v, flush=True); json.dump(out, open('/root/work/fu13/more_p4.json', 'w'))
