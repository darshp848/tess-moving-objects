from fit6 import *; from s3 import G
p0,f=start(); print({k:v for k,v in f.items() if k!='par'})
def rep(l,tr,g,p=p0):
    m=M(tr,g); p,C,c2=fit(m,p); d=draw(p,C); e=orb.els(d); b=orb.els(p[None]); print('**',l,'chi2 %.2f for %d numbers'%(c2,m.nd),{k:'%.3f +- %.3f'%(b[k][0],np.std(v)) for k,v in e.items()},flush=True); return p,C,c2
A=rep('two TESS sectors only',TR,[])
for g,o in zip(G,pr(A[0],A[1],[g[0] for g in G])): print('  predicts',g[0],'%.5f %.5f'%o[:2],'sd %.1f %.1f'%tuple(np.sqrt(np.diag(o[2]))),'cov',o[2].round(1).tolist(),'measured-predicted %s chi2 %.2f'%(off(o,*g[1:4])[0].round(1),off(o,*g[1:4])[1]))
B=rep('S3 + ground (no S30)',TR[:1],G); D2=link.Data(TR); r=D2.white(D2.pred(B[0])-D2.Y)
R=[D2.white(D2.pred(q)-D2.Y,1) for q in draw(B[0],B[1],300)]; r1=D2.white(D2.pred(B[0])-D2.Y,1); Cv=np.cov(np.array(R).T)+np.eye(4); print('  S30 residual in sigma (E,N pos; E,N rate)',r1.round(2),'orbit spread in sigma',np.std(R,0).round(1),'chi2 (4) %.2f'%(r1@np.linalg.solve(Cv,r1)))
Z=rep('all',TR,G); np.savez(orb.W+'fit_all0.npz',p=Z[0],C=Z[1])
for l,g in (('S3+S30+Oct',G[:1]),('S3+S30+Nov',G[1:])):
    q=rep(l,TR,g); h=[x for x in G if x not in g]
    for x,o in zip(h,pr(q[0],q[1],[y[0] for y in h])): print('  predicts',x[0],'sd',np.sqrt(np.diag(o[2])).round(2),'meas-pred',off(o,*x[1:4])[0].round(2),'chi2 %.2f'%off(o,*x[1:4])[1])
