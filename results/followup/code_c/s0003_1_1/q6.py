from pk import *
G=[tuple(g) for g in json.load(open(W+'gQ.json'))]; C=np.load(W+'cloudQ2.npy'); e=els(C); k=np.argsort(e['e'])[len(C)//4]; p,Cv,c2,r=fit(G,C[k],lab='Q light centre + track'); print('sigma',r.round(1))
np.savez(W+'fitQ.npz',p=p,C=Cv); print(state(p)); E=[state(q)['el'] for q in C]; print({k:np.percentile([x[k] for x in E],[2.5,50,97.5]).round(2).tolist() for k in ('a','e','i','node','peri')},'q',np.percentile(els(C)['q'],[2.5,50,97.5]).round(1))
for y in ('2020-09-24','2020-10-10','2023-09-30','2026-12-24','2027-10-15'): q=pred(C,[mj(y)],'geo')[0]; w=np.linalg.eigvalsh(q[2])**.5; print('Q geocentre',y,'%.4f %.4f sd %.0f x %.0f arcsec'%(*q[:2],w[1],w[0]))
