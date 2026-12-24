"""predictions_e.json: boxes in the second-epoch CCDs, from 6000 orbits per peak. Written before anyone loads those CCDs."""
import json, datetime, numpy as np, cloud as c
from search import known, orbit
TG = {'p1': [(27, 1, 4)], 'p2': [(27, 1, 4)], 'p3': [(27, 1, 1), (27, 1, 4)], 'p4': [(39, 1, 4), (38, 1, 3)]}
q = lambda v, p: [round(float(x), 2) for x in np.percentile(v, p)]
late = {}
for f in ('pred1', 'pred2'):
    for k, v in json.load(open(f'/root/work/fu13/{f}.json')).items():
        for r in v['sectors']['all_bound']: late.setdefault(k, []).append({a: r[a] for a in ('sector', 'cam', 'ccd', 'btjd', 'frac', 'x', 'y', 'rate', 'V', 'len_deg', 'wid_px')})
out = dict(written_utc=datetime.datetime.utcnow().isoformat(timespec='seconds'), by='survey worker E follow-up', status='each peak is one sector only: a peak, nothing more',
    important='FIELDS.csv gives wrong sky positions for the second-epoch sectors. The image headers put S39 cam1 ccd3 at RA 264.9 Dec -34.9 (FIELDS.csv: 290.7 -33.8), S39 1-4 at 249.7 -33.8 (275.6 -35.0), S38 1-3 at 233.1 -31.0 (257.9 -34.7), S27 1-4 at 292.7 -33.5 (315.3 -29.1). The Sector 13 camera 1 sky comes again in Sector 27 camera 1, NOT in 38 or 39; the Sector 11 sky in Sector 38.',
    model='all bound orbits through the sky track (12 arcsec per point, 9 points); uniform velocity inside the escape sphere, flat in ln distance; N-body to the second epoch, seen from TESS. x, y in the trimmed 0-based pixels of the survey, at btjd (mid-sector, spacecraft TDB; the wcs is that of one mid-sector frame).',
    rule='A forward peak counts as a match if z >= 6.5 and, moved to btjd with its own speed: x inside x_box, |y - poly(x)| <= tol_px, vx and vy inside v_box. Then the joint fit (tools/c) must give LINK, and the expected number of chance links (reversed peaks and shifted boxes) must be under 0.05. Best at V 0.4 mag either side of the first sector. A miss counts against the peak only if injections of that V at that place are found.', peaks={})
for k in c.PEAKS:
    S, h = c.load(k, n=6000); e = S['el']; o = (e['e'] < .6) & (e['i'] < 60); B = []
    for t in TG[k]:
        f = known.field(*t); w = known.wcs_of(f); m = (f['t0'] + f['t1']) / 2; T = known.tess(t[0]); O = orbit.Orbits(S['bary'], S['jd'], S['jd'].min() - 3, m + 2457010)
        P = [np.array(known.sky2pix(w, *known.unit2sky(O.seen(m + a + 2457000, T(m + a))[0]))) for a in (-.5, 0, .5)]; x, y = P[1]; v = P[2] - P[0]; on = np.isfinite(v).all(0) & (x > -50) & (x < 2098) & (y > -50) & (y < 2098)
        if on.sum() < 30: continue
        C = np.polyfit(x[on], y[on], 2); res = y[on] - np.polyval(C, x[on]); tol = np.percentile(abs(res), 99) + 4
        r = dict(sector=t[0], cam=t[1], ccd=t[2], btjd=round(m, 3), share_on_ccd=round(float(((x > 0) & (x < 2047) & (y > 0) & (y < 2047)).mean()), 3), x_box=[round(a) for a in (np.percentile(x[on], .5) - 6, np.percentile(x[on], 99.5) + 6)], y_poly_in_x=[float('%.6g' % a) for a in C], tol_px=round(float(tol), 1), y_range=q(y[on], [.5, 50, 99.5]))
        r['v_box'] = dict(vx=[round(float(np.percentile(v[0][on], .5) - .5), 2), round(float(np.percentile(v[0][on], 99.5) + .5), 2)], vy=[round(float(np.percentile(v[1][on], .5) - .5), 2), round(float(np.percentile(v[1][on], 99.5) + .5), 2)])
        oo = on & o; r['ordinary_orbits_e_lt_0.6_i_lt_60'] = dict(share_of_cloud=round(float(o.mean()), 3), share_on_ccd=round(float(oo.sum() / o.sum()), 3), x=q(x[oo], [.5, 50, 99.5]), vx=q(v[0][oo], [.5, 50, 99.5]), vy=q(v[1][oo], [.5, 50, 99.5])) if oo.sum() > 20 else 'fewer than 20 of the orbits'
        b = [z for z in late[k] if (z['sector'], z['cam'], z['ccd']) == t]; r['V_cloud'] = b[0]['V'] if b else None
        B.append(r); print(k, json.dumps(r), flush=True)
    out['peaks'][k] = dict(id=h['id'], field=c.PEAKS[k][0], z=round(h['z'], 2), r_au=c.pc(e['r']), i_deg=c.pc(e['i']), r_au_ordinary=c.pc(e['r'][o]), i_deg_ordinary=c.pc(e['i'][o]), boxes=B, later_sectors_too_wide_to_search_alone=[z for z in late[k] if z['sector'] > 60 and z['cam'] == 1])
json.dump(out, open('/home/user/tess-moving-objects/results/followup/predictions_e.json', 'w'), indent=1)
