"""Second set of places: reported orbits whose place along the orbit is known. anchors_orb.py KNOWNDIR -> anchors_orb.npz
 GIORGI  Zenodo 25157200, Table S1: barycentric state at the epoch, places on the dates of the first and last detection and half-way (error 1.5 arcsec)
 ORBIT   supp.json (SkyDex, JPL-only) with an anomaly: heliocentric elements, places at the epoch and 30 days before (2 arcsec)"""
import sys; from anchors import *
R = []
for q in csv.DictReader(open(D / 'supp/Table_S1_catalogue.csv')):
    try: ep = float(q['epoch_mjd_tdb']) + 2400000.5; y = np.array([float(q[k]) for k in ('x_au', 'y_au', 'z_au', 'vx_au_d', 'vy_au_d', 'vz_au_d')]); t = [dt.date.fromisoformat(q[k][:10]).toordinal() + 1721425. for k in ('first_date_utc', 'last_date_utc')]
    except (ValueError, KeyError): continue
    h = .5; sv = (S[0, 10].compute(ep + h) - S[0, 10].compute(ep - h)) / AU; y = y - np.r_[S[0, 10].compute(ep) / AU, sv]
    R.append((q['catalogue_name'], 'GIORGI', '%s nights, r %s, note %s' % (q['n_nights'], q['mag_r_est'], q['note'][:60]), ep, y, [t[0], (t[0] + t[1]) / 2, t[1]], 1.5, q))
n0 = len(R)
for o in json.load(open(D / 'supp.json')):
    if o['M'] is None or not o['epoch'] or 'Giorgi' in o['src'] or o['a'] < 4.5: continue
    y = elements_to_state(o['a'] * (1 - o['e']), o['e'], r(o['i']), r(o['node']), r(o['peri']), (r(o['M']) + np.pi) % (2 * np.pi) - np.pi)[0] * 0; M = (r(o['M']) + np.pi) % (2 * np.pi) - np.pi; y = elements_to_state(o['a'] * (1 - o['e']), o['e'], r(o['i']), r(o['node']), r(o['peri']), M / (np.sqrt(K2) / o['a']**1.5))[0]
    R.append((o['name'], 'ORBIT', '%s %s' % (o['src'], o['mpc']), o['epoch'], y, [o['epoch'] - 30, o['epoch']], 2., None))
LO = 2451179; HI = 2461800; T, gm = planets(LO, HI); g0 = LO + .5; P = []; keep = []
for k, x in enumerate(R):
    ep, y = x[3], x[4].copy(); of = np.round(ep - g0) - (ep - g0); drift(y, of); ti = np.round(np.array(x[5]) - g0).astype(int)
    if ti.min() < 5 or ti.max() > HI - LO - 5: continue
    u = np.unique(ti); O = propagate(y[None], np.array([ep + of]), g0, .5, T, gm, u, np.array([4])); row = np.full((6, 8), np.nan)
    for j, d in enumerate(u): t = g0 + d; z = O[j, 0].astype(float); o = earth(t); drift(z, -np.linalg.norm(z[:3] - o) / C); v = z[:3] - o; row[j] = [t, *(v / np.linalg.norm(v)), *o, x[6]]
    P.append(row); keep.append(x)
print('GIORGI', n0, 'all', len(R), 'used', len(P))
e = next(x for x in keep if x[0] == 'NSC0689'); print('NSC0689 at', (P[[x[0] for x in keep].index('NSC0689')][:3]).round(5).tolist())
np.savez(D / 'anchors_orb.npz', P=np.array(P), name=np.array([x[0] for x in keep]), src=np.array([x[1] for x in keep]), info=np.array([x[2] for x in keep]), dist=np.zeros(len(P)))
