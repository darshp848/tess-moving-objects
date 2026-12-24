from pk import *
R=json.load(open(W+'res1_P.json')); s=sorted([d for r in R.values() for d in r['sources'] if d['ok']],key=lambda d:d['mjd']); G=[(d['mjd'],d['ra'],d['dec'],float(np.hypot(d['perr'],.05)),'decam') for d in s]
C=np.load(W+'cloudP1.npy'); p,Cv,c2,r=fit(G,np.median(C,0),lab='S3 track + Sep 3, 7, 8'); n=len(G); print('residuals E',(r[4:4+n]*[g[3] for g in G]).round(2),'N',(r[4+n:4+2*n]*[g[3] for g in G]).round(2)); np.savez(W+'fitP1.npz',p=p,C=Cv); print(state(p)['el'])
# leave nights out: Sep 8 alone and the track predict Sep 3
for keep in (58369,58368):
    g=[x for x in G if int(x[0])==keep]; C2=cloud(g,n=300,rlim=(25,70),seed=2)
    for x,q in zip(G,pred(C2,[x[0] for x in G])):
        d=np.array([(x[1]-q[0])*np.cos(np.radians(x[2])),x[2]-q[1]])*3600; print('  from',keep,'and track to %.3f'%x[0],'meas-pred',d.round(1),'sd',np.sqrt(np.diag(q[2])).round(1),'chi2 %.2f'%(d@np.linalg.solve(q[2]+np.eye(2)*.01,d)))
