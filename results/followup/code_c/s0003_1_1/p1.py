from pk import *
R=json.load(open(W+'res1_P.json')); s=[d for r in R.values() for d in r['sources'] if d['ok']]
for d in s: print(d['image'],d['band'],'%.5f'%d['mjd'],'%.6f %.6f'%(d['ra'],d['dec']),round(d['sn'],1),round(d['mag'],2),round(d['perr'],3))
G=[(d['mjd'],d['ra'],d['dec'],max(.08,float(np.hypot(d['perr'],.05))),'decam') for d in s]
C=cloud(G,n=500,rlim=(25,70)); np.save(W+'cloudP1.npy',C); e=els(C); print({k:np.percentile(v,[2.5,16,50,84,97.5]).round(2).tolist() for k,v in e.items()})
O=json.load(open(W+'cov1_P.json'))
for o,q in zip(O,pred(C,[o['mjd'] for o in O])): print(o['image'],o['band'],'%.5f %.5f'%q[:2],'sd %.1f %.1f'%(q[2][0,0]**.5,q[2][1,1]**.5))
