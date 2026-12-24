from maps import *; from scipy.stats import chi2; import glob
S=pickle.load(open(D9+'a_cloud.pkl','rb')); X=[('c4d_210301_080100',59274.33449,'i'),('c4d_210302_063613',59275.27572,'i')]
P=c.places(S,[T0(x[1]) for x in X],l.site); PK=[]
for t,(ra,de) in zip(X,P):
    a,d=float(np.median(ra)),float(np.median(de)); cd=np.cos(np.radians(d)); W=np.array([(ra-a)*cd,de-d])*3600; iv=np.linalg.inv(np.cov(W)+4*np.eye(2)); q=A.decam_sec(t[0]); vs={}
    for s in np.linspace(.03,.97,9):
        i=np.argsort(W[0])[int(len(ra)*s)]
        for k,v in pix.lst(ra[i],de[i]).items():
            if A.decam_sec(k)[0]==q[0] and abs(A.decam_sec(k)[1]-q[1])<4: vs[v[1]]=v
    o=[]; ch=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=ch<5.99; cov=np.zeros(E.shape,bool)
    for v in vs.values():
        r=smap(v,a,d,t[0][4:10],t[0])
        if r is None: continue
        z=r[0]; cov|=np.isfinite(z); Z=np.nan_to_num(z); wide=gaussian_filter(np.nan_to_num(r[1]),.9/STP); pk=(Z==maximum_filter(Z,7))&(Z>=5)
        for i,j in zip(*np.where(pk)): 
            row=((abs(np.argwhere(pk)[:,0]-i)<=2).sum(),(abs(np.argwhere(pk)[:,1]-j)<=2).sum()); o.append((a+E[i,j]/3600/cd,d+N[i,j]/3600,float(Z[i,j]),float(ch[i,j]),float(E[i,j]),float(N[i,j]),int(max(row)),v[1]))
    print(t[0],list(vs),'region usable %.2f'%cov[ins].mean(),'peaks in map',len(o),flush=True); [print('    RA %.5f Dec %.5f S/N %.1f chi2 %.1f E %.0f N %.0f same row/col %d %s'%x) for x in sorted(o,key=lambda x:x[3]) if x[3]<8 and x[6]<5]; PK.append((o,a,d,cd,iv))
pickle.dump(PK,open(D9+'ga.pkl','wb'))
