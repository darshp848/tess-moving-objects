from orb import *
ep=[obs(d[0],d[4]) for d in TR]; rng=np.random.default_rng(0)
# bound orbits: grid of vr, fit the rest
p0=np.zeros(6); p0[4]=np.log(6.4)
x,Cv,a,b,c=fit(TR,p0,fix=[5]); print('zero vr fit chi2 %.2f'%c,'res E',a.round(2),'N',b.round(2)); print({k:float(v[0].round(3)) for k,v in el(x[None]).items()},'delta',np.exp(x[4]))
def lp(p):
    X,V=helio(p); r=np.linalg.norm(X,axis=1); ve2=2*GM/r; o=np.full(len(p),-np.inf); g=((V**2).sum(1)<ve2)&(p[:,4]>0)&(p[:,4]<5)
    if g.any(): o[g]=-.5*(res(p[g],TR,ep,4.)**2).sum(0)+3*np.log(np.exp(p[g,4])/np.sqrt(ve2[g]))
    return o
W_=96; P=x+rng.normal(size=(W_,6))*np.r_[np.sqrt(np.diag(Cv))[:5],2e-4]*.7; l=lp(P)
while (~np.isfinite(l)).any(): b=~np.isfinite(l); P[b]=x+rng.normal(size=(b.sum(),6))*np.r_[np.sqrt(np.diag(Cv))[:5],1e-4]*.3; l[b]=lp(P[b])
ch=[]; 
for s in range(6000):
    for A,B in ((slice(0,48),slice(48,96)),(slice(48,96),slice(0,48))):
        a_,b_=P[A],P[B]; m=48
        if s%2: j=np.argsort(rng.random((m,m)),1)[:,:2]; N=a_+rng.choice([1.,.6,.3],(m,1))*(b_[j[:,0]]-b_[j[:,1]])+rng.normal(size=(m,6))*SC*1e-3; lq=0
        else: g=(rng.random(m)+1)**2/2; o=b_[rng.integers(m,size=m)]; N=o+g[:,None]*(a_-o); lq=5*np.log(g)
        nl=lp(N); y=np.log(rng.random(m))<nl+lq-l[A]; P[A]=np.where(y[:,None],N,a_); l[A]=np.where(y,nl,l[A])
    if s>=1500: ch.append(P.copy())
ch=np.array(ch); print('halves ln d',np.median(ch[:2250,:,4]),np.median(ch[2250:,:,4]),'tau',[round(orbit.autocorr(ch[...,i])) for i in range(6)]); f=ch.reshape(-1,6); f=f[rng.choice(len(f),6000,replace=False)]; np.save('post0.npy',f)
E_=el(f); 
for k_,v in E_.items(): print(k_,np.percentile(v,[2.5,16,50,84,97.5]).round(3))
print('delta',np.percentile(np.exp(f[:,4]),[2.5,16,50,84,97.5]).round(3))
for d in (-1000,-365,-90,-40,-25,-15,0,15,25,40,60,90,365):
    s=sky(f[:1500],[obs(J0-2400000.5+d,'geo')],4.)[0]; c=np.cos(np.radians(np.median(s[1]))); U_=np.c_[(s[0]-np.median(s[0]))*c,s[1]-np.median(s[1])]*3600; w=np.sqrt(np.linalg.eigvalsh(np.cov(U_.T))); print(d,Time(J0+d,format='jd').iso[:10],'RA %.4f Dec %.4f'%(np.median(s[0]),np.median(s[1])),'1sig axes arcsec',w.round(1))
