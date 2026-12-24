# posterior: TESS track (4") x ZTF streak stack
from rule2 import *; from orbfit import ZT,mc,tprior
def comb(sets,out,start='post0.npy',ts=4.,steps=1200,burn=400,L=15.):
    Z=[]
    for lo,hi,half in sets:
        o=setup(lo,hi,half,L=L); Z.append(ZT([q[0] for q in o],[q[1] for q in o],np.array([q[2] for q in o]),np.array([q[3] for q in o]),np.array([q[4] for q in o])))
    T=tprior(ts); rng=np.random.default_rng(1)
    def zz(p): 
        a=b=0
        for z in Z: u,v=z.pq(p); a=a+u.sum(0); b=b+v.sum(0)
        return a/np.sqrt(np.maximum(b,1e-9))
    def lp(p):
        o=T(p); g=np.isfinite(o)
        if g.any(): o[g]+=np.maximum(zz(p[g]),0)**2/2
        return o
    q=np.load(start); q=q[rng.choice(len(q),3000)]; l=lp(q); w=np.where(np.isfinite(l),l,-1e9); w=np.exp((w-w.max())/3); P=q[rng.choice(len(q),64,p=w/w.sum())]+rng.normal(size=(64,6))*SC*.02
    ch,lc=mc(lp,P,steps,burn,rng); np.save(out,ch[rng.choice(len(ch),3000,replace=False)]); b=ch[lc.argmax()]; np.save(out+'_best.npy',b); s=ch[rng.choice(len(ch),400)]; print('best z %.2f median %.2f'%(zz(b[None])[0],np.median(zz(s))),'sets',[round(float(z.z(b[None])[0]),2) for z in Z]); return s
def rep(s):
    for k_,v in el(s).items(): print(k_,np.percentile(v,[2.5,16,50,84,97.5]).round(3))
    for d in (-730,-365,-90,-60,-40,-25,25,40,60,90,130,300,397,730):
        q=sky(s[:300],[obs(J0-2400000.5+d,'geo')],4.)[0]; c=np.cos(np.radians(np.median(q[1]))); U_=np.c_[(q[0]-np.median(q[0]))*c,q[1]-np.median(q[1])]*3600; print(d,Time(J0+d,format='jd').iso[:10],'RA %.4f Dec %.4f'%(np.median(q[0]),np.median(q[1])),'1sig',np.sqrt(np.linalg.eigvalsh(np.cov(U_.T))).round(1))
if __name__=='__main__': rep(comb([(-16.5,16.5,145)],'post1'))
