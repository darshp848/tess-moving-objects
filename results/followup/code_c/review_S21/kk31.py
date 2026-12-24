"""Identity check against 2009 KK31 (MPCORB nominal orbit passes within a few arcmin of the object in 2016 and 2018).
Compare the reviewer's orbit, taken back to 2009, with the two-body place of 2009 KK31 near its own observed arc, and the two paths 2009-2026."""
import gzip, json, numpy as np, eph, ident_fn as F
A = json.load(open('/home/user/work/fu_review2/orbit_all.json')); o = eph.Orbit(np.array(A['state']), A['epoch'], 2454800., 2461200.)
l = [x for x in gzip.open('/home/user/work/kd/mpc/MPCORB.DAT.gz', 'rt', errors='replace') if '2009 KK31' in x[160:]][0]
ep = F.unpack_epoch(l[20:25]); el = [float(l[92:103]), float(l[70:79]), float(l[59:68]), float(l[48:57]), float(l[37:46]), float(l[26:35])]
out = dict(mpcorb_line=l.rstrip(), epoch_jd=ep, rows=[])
for jd, lab in [(2454970.5, '2009-05-19'), (2454977.5, '2009-05-26'), (2454984.5, '2009-06-02'), (2457429.79, '2016-02-11'), (2458170.88, '2018-02-21'), (2458884.5, '2020-02-05'), (2461095.93, '2026-02-24')]:
    ob = eph.earth(jd) - eph.bpos(10, jd); ra, de, r = F.place2body(*el, ep, jd, ob); p = eph.place_from(o, jd, eph.earth(jd))
    sep = np.degrees(np.arccos(np.clip(np.sin(np.radians(de)) * np.sin(np.radians(p[1])) + np.cos(np.radians(de)) * np.cos(np.radians(p[1])) * np.cos(np.radians(ra - p[0])), -1, 1)))
    out['rows'].append(dict(date=lab, kk31_ra=ra, kk31_dec=de, kk31_dist=r, ours_ra=p[0], ours_dec=p[1], ours_dist=p[2], sep_deg=sep)); print(lab, 'KK31 %.4f %+.4f %.2f au | ours %.4f %+.4f %.2f au | sep %.3f deg' % (ra, de, r, p[0], p[1], p[2], sep))
json.dump(out, open('/home/user/work/fu_review2/kk31.json', 'w'), indent=1); print(l)
