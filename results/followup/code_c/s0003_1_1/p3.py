from pk import *
s=[d for f in ('res1_P.json','res2_P.json') for r in json.load(open(W+f)).values() for d in r['sources'] if d['ok']]; s.sort(key=lambda d:d['mjd'])
for f in sys.argv[1:]:
    s+=[d for r in json.load(open(W+f)).values() for d in r['sources'] if d['ok']]
G=[(d['mjd'],d['ra'],d['dec'],float(np.hypot(d['perr'],.05)),'decam') for d in s]; z=np.load(W+'fitP1.npz'); p,Cv,c2,r=fit(G,z['p'],lab='P track + Aug 12, Sep 3, 7, 8'); np.savez(W+'fitP2.npz',p=p,C=Cv); print(state(p)['el'])
C=cloud(G,n=400,rlim=(33,40)); np.save(W+'cloudP2.npy',C); json.dump([[g[0],g[1],g[2]] for g in G],open(W+'posP.json','w'))
