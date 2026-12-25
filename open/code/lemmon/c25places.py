"""C25: places of the lead's 3001 orbit members on the six Mt Lemmon nights of Prediction 4, at the times of the header keyword MJD (the list is one day late on 8 and 17 December 2021)."""
import os, json, numpy as np, cloud, glist
S = os.environ['S']; P = np.load(S + '/work/c25/draws1.npy'); z = np.load(S + '/work/c25/draw_places.npz', allow_pickle=True); C = cloud.Cloud('C25', n=4000, span=80); C.p = P; C.S = cloud.orbit.pack(C.fr, P, np.zeros(len(P))); C.span = 0; C.reach(100); L = []; R, D = [], []
for i, (nm, t) in enumerate(zip(z['product'], z['mjd'])):
    n = str(nm).split(':')[-1]; day = n.split('_')[1]; ra, de = C.places(t, 'g96'); e = np.hypot((ra - z['ra'][i]) * np.cos(np.radians(de)), de - z['dec'][i]).max() * 3600; tt = glist.fix(t, n)
    if n.endswith('0001.arch'): print(day, 'my places against the file at the listed time: max %.3f arcsec' % e, 'time moved by %.2f d' % (tt - t))
    if day not in ('20211118', '20211208', '20211217', '20220114', '20220122', '20220130'): continue
    ra, de = C.places(tt, 'g96'); L.append(dict(name=n, t=tt, listed=float(t), cut='https://uxzqjwo0ye.execute-api.us-west-1.amazonaws.com/api/images/' + str(nm), f='x')); R.append(ra); D.append(de)
R, D = np.array(R), np.array(D); np.savez(S + '/g96/c25_places.npz', ra=R, dec=D, t=[v['t'] for v in L]); json.dump(L, open(S + '/g96/c25_list.json', 'w'))
for i in range(0, len(L), 4): c = np.cos(np.radians(D[i].mean())); print('| %s | %.4f | %.5f, %.5f | %.1f x %.1f |' % (L[i]['name'].split('_')[1], L[i]['t'], np.median(R[i]), np.median(D[i]), R[i].std() * 3600 * c, D[i].std() * 3600))
