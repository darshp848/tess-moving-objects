import net, csv, io, json, numpy as np, orb, sys
B = json.load(open('orbitB.json')); f = orb.integrate(np.array(B['state']), B['epoch_jd_tdb'], 2451500., 2461500.)
rows = []
for y in range(2001, 2027):
    t = 2451544.5 + 365.25 * (y - 2000) + np.arange(0, 366, 5.); ra, de, _ = orb.radec(f, t, '568')
    u = np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]).mean(1); u /= np.linalg.norm(u)
    c = (np.degrees(np.arctan2(u[1], u[0])) % 360, np.degrees(np.arcsin(u[2])))
    rad = np.degrees(np.arccos(np.clip(u @ np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra)), np.cos(np.radians(de)) * np.sin(np.radians(ra)), np.sin(np.radians(de))]), -1, 1))).max() + 0.8
    for coll in ("'CFHT'", "'SUBARU'", "'NOAO','NOIRLAB','DAO','GEMINI','GEM'"):
        q = f"SELECT obs_collection, obs_id, instrument_name, s_ra, s_dec, s_fov, t_min, t_max, t_exptime, em_min, em_max, calib_level, dataproduct_type, obs_release_date, target_name FROM ivoa.ObsCore WHERE obs_collection IN ({coll}) AND dataproduct_type='image' AND t_min > {t[0]-2400000.5} AND t_min <= {t[-1]-2400000.5+5} AND INTERSECTS(CIRCLE('ICRS', {c[0]:.3f}, {c[1]:.3f}, {rad:.2f}), s_region) = 1 AND calib_level <= 2"
        code, b = net.get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync', dict(LANG='ADQL', FORMAT='csv', QUERY=q), timeout=170)
        if code != 200: print('fail', y, coll, code, b[:300], flush=True); continue
        L = list(csv.DictReader(io.StringIO(b.decode('utf8', 'replace')))); rows += L; print(y, coll, round(rad, 1), len(L), flush=True)
json.dump(rows, open('cadc_rows.json', 'w'))
# exact: predicted place at mid-exposure against the pointing
keep = []
for x in rows:
    try: tm = (float(x['t_min']) + float(x['t_max'])) / 2 + 2400000.5; a0, d0, fov = float(x['s_ra']), float(x['s_dec']), float(x['s_fov'] or 1)
    except ValueError: continue
    ra, de, _ = orb.radec(f, [tm], '568'); sep = np.hypot((ra[0] - a0) * np.cos(np.radians(d0)), de[0] - d0)
    if sep < max(fov, 0.1) * 0.75: x['pra'] = float(ra[0]); x['pdec'] = float(de[0]); x['sep_deg'] = float(sep); keep.append(x)
json.dump(keep, open('cadc_keep.json', 'w')); print('rows', len(rows), 'holding the place', len(keep))
for x in keep: print(x['obs_collection'], x['obs_id'], x['instrument_name'], x['t_min'][:9], x['t_exptime'], x['em_min'][:6], x['sep_deg'], x['target_name'], x['obs_release_date'][:10])
