"""Places of P1 from its two TESS sectors for DECam and Mt Lemmon exposures with a region of at most 60 arcsec. Opens no image, only headers for the time.
    python survey-p/follow/p1places.py"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from follow import *
from matplotlib.path import Path as Poly
P = json.load(open(out('P1r2') / 'cloud.json')); C = cloud_of(P, n=2000); L, U = [], {}; bad = []; W = 1.3
for a, b in (('2023-08-20', '2023-12-05'), ('2024-07-28', '2024-12-20')):
    D = np.arange(Time(a).jd, Time(b).jd, 3.); r, d, E, N = C.places(D, ['DECAM'] * len(D)); seen = set()
    for i in range(len(D)):
        c = (round(r[i] / .2) * .2, round(d[i] / .2) * .2)
        if c in seen: continue
        seen.add(c)
        try:
            for x in fi.get('https://www.legacysurvey.org/viewer/ccds/', dict(ralo=c[0] - .15, rahi=c[0] + .15, declo=c[1] - .15, dechi=c[1] + .15, layer='ls-dr11')).json()['polys']: U.setdefault(x['name'], (x['radecs'], []))[1].append((D[0], D[-1]))
        except Exception as e: bad.append([c, str(e)[:50]])
    for j in np.arange(Time(a).jd + 5, Time(b).jd + 5, 10.):
        r, d, _, _ = C.places([j], ['G96'])
        try: L += fi.catch(r[0], d[0], j - 5, j + 5)
        except IOError as e: bad.append(['G96', j, str(e)])
near = [n for n in U if n.startswith('decam') and any(a - 40 < decam_date(int(n.split()[1].split('-')[0])) + 2400000.5 < b + 40 for a, b in U[n][1])]; ex = {}
for n in near: ex.setdefault(n.split()[1].rsplit('-', 2)[0], []).append(n)
log('DECam exposures to check', len(ex))
for e, q in sorted(ex.items()):
    try: j, x = decam_time(dict(ccd=q[0], layer='ls-dr11'))
    except Exception as z: bad.append([e, str(z)[:50]]); continue
    r, d, E, N = C.places([j], ['DECAM']); a, dd = fi.off(r[0], d[0], E[:, 0], N[:, 0])
    for n in q:
        f = float(Poly(np.array(U[n][0])).contains_points(np.c_[a, dd]).mean())
        if f > .3: L.append(dict(archive='DECAM', layer='ls-dr11', ccd=n, image=n, jd=j, exptime=x, filt=n[-1], share=f)); log(Time(j, format='jd').iso[:16], n, round(f, 2))
seen = set(); rows = []
for v in sorted(L, key=lambda v: v['jd']):
    if v['image'] in seen: continue
    seen.add(v['image']); r, d, E, N = C.places([v['jd']], [v['archive']]); a, b, pa = ellipse(E[:, 0], N[:, 0])
    if W * a > 60: continue
    dep = 22.0 if v['archive'] == 'G96' else {'g': 23.9, 'r': 23.5, 'i': 23.2, 'z': 22.3}.get(v['filt'], 21.5) + 1.25 * np.log10(v['exptime'] / 90); rows.append(dict(v, utc=Time(v['jd'], format='jd').iso[:19], ra=round(float(r[0]), 6), dec=round(float(d[0]), 6), ellipse95_used=[round(W * a, 1), round(W * b, 1), round(pa)], usual_depth_G=round(float(dep), 1), usual_depth_is='one night of four images' if v['archive'] == 'G96' else 'one image'))
S = C.tess_form(P['V'])['el']; dump(out('P1r2') / 'places.json', dict(written=time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime()), note='Places from TESS Sectors 70 and 83 alone. Images of 9 and 24 September and 4 October 2024 were opened before, with the Sector 83 region; no other image was opened.', orbit={k: np.percentile(S[k], [2.5, 50, 97.5]).round(3).tolist() for k in ('a', 'e', 'i', 'q', 'node', 'peri', 'r')}, chi2=C.chi2, limits=dict(region_arcsec=60, expected_sn=6, G_expected=[21.0, 21.6], needed_depth_G=round(21.6 + 2.5 * np.log10(6 / 5), 2)), no_answer=bad, places=rows))
json.dump(dict(images=rows), open(out('P1r2') / 'list.json', 'w'), default=float, indent=0); g = {}
for q in rows: g.setdefault((q['archive'], q['image'][:12] if q['archive'] == 'G96' else q['image']), []).append(q)
for k, q in g.items(): log(k, len(q), q[0]['utc'], q[0]['ra'], q[0]['dec'], q[0]['ellipse95_used'])
