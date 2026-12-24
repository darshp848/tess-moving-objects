from gc_ import *; from maps import *; import det2
f=pickle.load(open(D9+'a1.pkl','rb')); f['g']=c.M(37,tr(X0)); k='c4d_210725_233250'; mj=59420.9819; (ra,de,V,w),=pred(f,[mj],1.); cd=np.cos(np.radians(de)); iv=np.linalg.inv(V); q=A.decam_sec(k); vs={}
ev,U=np.linalg.eigh(V)
for s in np.linspace(-2.2,2.2,9):
    for t in (-1.5,0,1.5):
        o=s*ev[1]**.5*U[:,1]+t*ev[0]**.5*U[:,0]
        try: vs.update({v[1]:v for i,v in pix.lst(ra+o[0]/3600/cd,de+o[1]/3600).items() if A.decam_sec(i)[0]==q[0] and abs(A.decam_sec(i)[1]-q[1])<4})
        except Exception: pass
P=[]; cov=np.zeros(E.shape,bool); ch=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N
for v in vs.values():
    r=smap(v,ra,de,'210725',k)
    if r is None: continue
    Z=np.nan_to_num(r[0]); cov|=np.isfinite(r[0]); d=det2.detect(v[0],v[1]); pk=(Z==maximum_filter(Z,7))&(Z>=4.5)
    for i,j in zip(*np.where(pk)):
        a,b=ra+E[i,j]/3600/cd,de+N[i,j]/3600; h=np.hypot((d['ra']-a)*cd,d['dec']-b)*3600; n=h.argmin(); P.append((E[i,j],N[i,j],Z[i,j],ch[i,j],a,b,(round(float(h[n]),1),round(float(d['sn'][n]),1),round(float(d['sharp'][n]),2),round(float(d['wide'][n]),2))))
print('CCDs',list(vs),'usable %.2f of the region inside the map'%cov[ch<5.99].mean(),'peaks in the map',len(P))
G=[p for p in P if p[2]>=4.5 and p[6][0]<1 and .75<p[6][2]<1.25 and .75<p[6][3]<1.3]
for p in sorted(G,key=lambda p:p[3]):
    if p[3]<7: ff=fit(OBS+[(mj,p[4],p[5],.2)],f['p']); print('  S/N %.1f place chi2 %.1f RA %.5f Dec %.5f'%(p[2],p[3],p[4],p[5]),'raw',p[6],'orbit chi2 %.1f of 24'%ff['chi'],{k_:round(ff['el'][k_],2) for k_ in 'aeiqr'},flush=True)
g=np.random.default_rng(1); c_=0
for _ in range(50):
    o=(g.uniform(-60,60),g.choice([-1,1])*g.uniform(60,150)); c_+=any(np.array([p[0]-o[0],p[1]-o[1]])@iv@np.array([p[0]-o[0],p[1]-o[1]])<5.99 and p[2]>=5 for p in G)
print('shifted places passing',c_,'/50')
