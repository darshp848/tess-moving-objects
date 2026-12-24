"""Image lists only, no pixels: ZTF from IRSA within 45 days, SSOIS at CADC for a few allowed orbits, Legacy viewer along the cloud."""
import run, sys, json, pickle, csv, io, re, numpy as np
from zs import D0, f, orbit
import archives as A
from astropy.time import Time
h, S = pickle.load(open(D0 / 'orbit.pkl', 'rb')); C = f.Cloud(S, 1500, -420, 420); m0 = C.T0 - 2400000.5; o = {}
if 'ztf' in sys.argv:
    L, bad = f.ztf_list(C, 45); json.dump(dict(ztf=L), open(D0 / 'archives.json', 'w')); print('ZTF', len(L), 'no answer', bad, 'within 16 d', sum(abs(r['day']) <= 16 for r in L), 'within 32 d', sum(abs(r['day']) <= 32 for r in L)); print([(round(r['day'], 1), r['filt'], round(r['maglim'], 1)) for r in L])
if 'ssois' in sys.argv:
    el = S['el']; i, e = el['i'], el['e']; L = {}
    for g in ((i < 90) & (e < .5), (i < 90) & (e > .8), (i > 90)):
        j = int(np.where(g)[0][0]); a, ec = el['a'][j], e[j]; X, V = S['helio'][j][:3], S['helio'][j][3:]; r = np.linalg.norm(X); E = np.arctan2((X @ V) / np.sqrt(orbit.GM * a), 1 - r / a); M = np.degrees(E - ec * np.sin(E)) % 360
        p = dict(lang='en', search='orbel', epoch=f"{S['jd'][j]:.5f}", a=f'{a:.7f}', e=f'{ec:.7f}', i=f'{i[j]:.6f}', longi=f"{el['node'][j]:.6f}", peri=f"{el['peri'][j]:.6f}", anom=f'{M:.6f}', epoch1='2020 09 01', epoch2='2021 05 01', eellipse='', eunits='arcseconds', extres='no', xyres='no', format='tsv')
        try: s = A.get(A.SSOIS, p, timeout=90).text
        except Exception as x: print('SSOIS', str(x)[:200]); continue
        rows = list(csv.DictReader(io.StringIO(s), delimiter='\t')); print('orbit a %.1f e %.2f i %.0f' % (a, ec, i[j]), 'rows', len(rows), s[:100] if not rows else '')
        if rows: x = rows[len(rows) // 2]; print('  check of place, nearest orbit "', np.hypot(*f.offsets(C.at(float(x['MJD'])), float(x['Object_RA']), float(x['Object_Dec']))).min().round(1))
        for x in rows: L.setdefault((x['Telescope/Instrument'], x['Image'].split()[0]), dict(day=round(float(x['MJD']) - m0, 2), filt=x['Filter'], exp=x['Exptime'], n=0))['n'] += 1
    for k, v in sorted(L.items(), key=lambda t: (t[0][0], t[1]['day'])):
        if 'ZTF' not in k[0].upper(): print(k, v)
    json.dump([(*k, v) for k, v in L.items()], open(D0 / 'ssois.json', 'w'))
if 'legacy' in sys.argv:
    seen = {}; out = {}
    for d in np.arange(-70, 71, 5.):
        U = C.at(m0 + d); m = np.median(U, 1); ra0, de0 = [float(v) for v in f.known.unit2sky(m / np.linalg.norm(m))]; E, N = f.offsets(U, ra0, de0); n = max(1, int(np.ptp(E) / 600)) if abs(d) > 30 else 1
        for g in np.array_split(np.argsort(E), n):
            q = round((ra0 + np.median(E[g]) / 3600 / np.cos(np.radians(de0))) * 10) / 10, round((de0 + np.median(N[g]) / 3600) * 10) / 10
            for lay in ('ls-dr10', 'ls-dr9-north', 'ls-dr11'):
                if (lay, *q) not in seen:
                    try: seen[lay, *q] = f.legacy_at(*q, lay)
                    except Exception as x: seen[lay, *q] = []; print('no answer', lay, q, str(x)[:60])
                for ccd, ref in seen[lay, *q]:
                    t = Time(f'20{ref[4:6]}-{ref[6:8]}-{ref[8:10]}T{ref[11:13]}:{ref[13:15]}:{ref[15:17]}').mjd
                    if abs(t - m0 - d) <= 4: out[ref] = (lay, ccd, round(t - m0, 2))
    print('legacy places asked', len(seen), 'exposures near the date', out); print('nights in the area', sorted({r[1][:10] for v in seen.values() for r in v}))
