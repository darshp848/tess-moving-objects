"""pf.py OUTFIT OUTCLOUD PREVFIT RES... : fit P to all passing sources"""
from pk import *
out,cl,prev,*fs=sys.argv[1:]; s=[d for f in ['res1_P.json','res2_P.json']+fs for r in json.load(open(W+f)).values() for d in r['sources'] if d['ok']]
s=[d for d in s if not(d['image']=='c4d_191009_035640' and d['mag']<21.2)]; s.sort(key=lambda d:d['mjd']); json.dump(s,open(W+'final_P.json','w')) if len(s)>12 else None
G=[(d['mjd'],d['ra'],d['dec'],float(np.hypot(d['perr'],.05)),'decam') for d in s]; z=np.load(W+prev); p,C,c2,r=fit(G,z['p'],lab='all'); n=len(G); np.savez(W+out,p=p,C=C); np.save(W+cl,draw(p,C,300)); json.dump([list(g[:3]) for g in G],open(W+'posP.json','w'))
sg=np.array([g[3] for g in G])
for d,a,b in zip(s,r[4:4+n]*sg,r[4+n:4+2*n]*sg): print('  ',d['image'],d['band'],'model-meas E %.2f N %.2f sigma %.2f'%(a,b,np.hypot(d['perr'],.05)))
print('TESS residual sigma',r[:4].round(2)); e=[state(q)['el'] for q in draw(p,C,200)]; q=state(p); print({k:'%.4f +- %.4f'%(q['el'][k],np.std([x[k] for x in e])) for k in q['el']}); print(q['bary'])
