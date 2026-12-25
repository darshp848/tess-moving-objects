"""The identified objects in the peak lists of all fields: orbit from published places and the one track, compared with every peak of KNOWN.csv (RA, Dec at its time). Also the place on given dates.
other_sectors.py KNOWNDIR TRACKS.json KNOWN.csv..."""
import sys; from cloudfit import *
sys_files = sys.argv[3:]; TR = {o['no']: o for o in json.load(open(sys.argv[2]))}; OZ = np.load(D / 'anchors_orb.npz'); PK = []
import csv
for f in sys_files: PK += [(r['field'], r['range'], float(r['x']), float(r['y']), float(r['z']), float(r['ra']), float(r['dec']), float(r['btjd']) + 2457000, float(r['speed_px_day']), float(r['pa_deg']), r['best_match']) for r in csv.DictReader(open(f)) if r['ra'] and r['btjd']]
print(len(PK), 'peaks'); out = {}
for no, nm in (('C9', 'GCT0301'), ('C48', 'NSC0689'), ('C69', 'GCT0044')):
    q = [(X, k) for X in (Z, OZ) for k in np.flatnonzero((X['name'] == nm) & np.isin(X['src'], ['GCT', 'GIORGI']))][0]; R_ = q[0]['P'][q[1]]; R_ = R_[np.isfinite(R_[:, 0])]
    o = TR[no]; cl = cloud.Cloud(no, n=300, span=5, track=o); F = Fit(cl)
    f = F.run(R_, [np.median(cl.p, 0), cl.p[0]]); p = f.pop('best'); X, V = cl.m.state(p[None]); y = np.r_[X[0], V[0]]; j = 2457000 + cl.m.t0 - np.linalg.norm(X[0] - cl.m.R0) / C; d = dict(object=nm, fit=f, helio_icrf_state_au_auday=y.tolist(), epoch_jd_tdb=float(j)); L = []
    for w in PK:
        t = w[7]
        if not TESS[0, 0] < t < TESS[-1, 0]: continue
        ob = np.array([np.interp(t, TESS[:, 0], TESS[:, i]) for i in (1, 2, 3)]) - A.S[0, 10].compute(t) / A.AU; m = model(y, j, np.array([t - 1, t + 1]), np.array([ob, ob]), T, gm, G0, 4.); c = m.mean(0); s = np.degrees(np.linalg.norm(c / np.linalg.norm(c) - A.uv(w[5], w[6])))
        if s < .3: L.append((round(float(s * 3600), 0), *w[:5], w[8], w[9], w[10]))
    L.sort(); d['peaks_near'] = L[:6]; e = []
    for sec, t in (('S2', 1367.8), ('S12', 1639.3), ('S29', 2101.3), ('S39', 2376.), ('S42', 2460.), ('S43', 2487.), ('S44', 2512.), ('S65', 3082.), ('S69', 3196.), ('S70', 3221.), ('S71', 3247.)):
        t += 2457000; ob = np.array([np.interp(t, TESS[:, 0], TESS[:, i]) for i in (1, 2, 3)]) - A.S[0, 10].compute(t) / A.AU; m = model(y, j, np.array([t]), ob[None], T, gm, G0, 4.)[0]; e.append((sec, t - 2457000, round(float(np.degrees(np.arctan2(m[1], m[0])) % 360), 4), round(float(np.degrees(np.arcsin(m[2]))), 4)))
    d['places_from_TESS'] = e; out[no] = d; print(no, json.dumps(d), flush=True)
json.dump(out, open(D / 'ident.json', 'w'), indent=0)
