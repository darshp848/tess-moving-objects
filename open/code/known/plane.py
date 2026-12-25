"""Plane test for reported orbits without a published place: the whole curve against the track. plane.py KNOWNDIR TRACKS.json"""
import sys; from cloudfit import *
TR = {o['no']: o for o in json.load(open(sys.argv[2]))}; SUP = json.load(open(D / 'supp.json')); out = []
print('plane test: smallest distance of the curve of the orbit from the track in place and motion, anomaly free, both frames')
for no, nm in (('C47', 'NSC0004'), ('C10', 'GCT0013'), ('C48', 'NSC0689'), ('C9', 'GCT0301'), ('C69', 'GCT0044'), ('C45', 'D015'), ('C80', '2026 HS21'), ('C50', 'GCT0346'), ('C71', 'GCT0112')):
    o = TR[no]; F = Fit(cloud.Cloud(no, n=100, span=5, track=o)); e = [x for x in SUP if x['name'] == nm][0]
    for fr in ('helio', 'bary'):
        tref = F.t[4]; sb = np.r_[A.S[0, 10].compute(tref) / A.AU, (A.S[0, 10].compute(tref + .5) - A.S[0, 10].compute(tref - .5)) / A.AU] if fr == 'bary' else 0
        def g(M): return model(elements_to_state(e['a'] * (1 - e['e']), e['e'], *np.radians([e['i'], e['node'], e['peri']]), ((M + np.pi) % (2 * np.pi) - np.pi) / (np.sqrt(K2) / e['a']**1.5))[0] - sb, tref, F.t, F.O, T, gm, G0, 4.) - F.U
        M = np.linspace(-np.pi, np.pi, 3000); M0 = M[np.argmin([np.linalg.norm(g(m)[4]) for m in M])]
        from scipy.optimize import minimize_scalar
        r = minimize_scalar(lambda m: (g(m)**2).sum(), bounds=(M0 - 4e-3, M0 + 4e-3), method='bounded', options=dict(xatol=1e-7)); v = g(r.x) * AS; E, N = basis(F.U); x = np.c_[(v * E).sum(1), (v * N).sum(1)]; out.append(dict(signal=no, object=nm, frame=fr, offsets_arcsec=np.round(x[[0, 4, 8]], 0).tolist())); print(no, nm, fr, 'offset arcsec start mid end', np.round(x[[0, 4, 8]], 0).tolist(), flush=True)
json.dump(out, open(D / 'plane.json', 'w'), indent=0)
