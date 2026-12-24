"""Orbit cloud pulled onto ground positions. TESS cloud = prior. In narrow cells of distance and radial speed the other four numbers are
close to Gaussian; each cell gets the exact linear update, and a weight from how well the place fits. Then places at other dates."""
import sys,pickle,numpy as np
sys.path[:0]=['/home/user/fu']
from search import followup as f,orbit; from astropy.time import Time
D='/home/user/data/fu/s0007_1_3_slow_1666_1976/'
def make(S,p): S2=dict(S,chain=p,chain_z=np.zeros(len(p))); return S2
def refine(S,obs,n=60000,seed=0,rounds=2):
    """obs: list of (mjd, ra, dec, sigma arcsec, site)."""
    r=np.random.default_rng(seed); p=S['chain'][r.integers(len(S['chain']),size=n)].copy(); y0=[]; M=orbit.Model.__new__(orbit.Model); M.__dict__.update(S['frame'])
    def H(q):
        C=f.Cloud(make(S,q),len(q),min(-5,min(o[0] for o in obs)-m0-5),max(20,max(o[0] for o in obs)-m0+5),seed=0,h=2.); k=np.random.default_rng(0).choice(len(q),len(q),replace=False); out=np.empty((len(q),2*len(obs)))
        for i,o in enumerate(obs): out[k,2*i],out[k,2*i+1]=f.offsets(C.at(o[0],o[4]),o[1],o[2])
        return out
    m0=2457000+S['t0']-2400000.5; Y=H(p); sg=np.repeat([o[3] for o in obs],2); g=np.c_[p[:,4],p[:,5]*np.exp(p[:,4])]; t=(g-g.mean(0))/g.std(0); F=np.c_[np.ones(n),t,t**2,t[:,:1]*t[:,1:],t**3,t[:,:1]**2*t[:,1:],t[:,:1]*t[:,1:]**2]
    # regression on distance and radial speed, separately for forward and backward motion
    fw=orbit.pack(S['frame'],p,np.zeros(n))['el']['i']<90; lw=np.empty(n); new=p.copy()
    for c in (fw,~fw):
        if c.sum()<500: lw[c]=-np.inf; continue
        A=F[c]; mp=A@np.linalg.lstsq(A,p[c][:,:4],rcond=None)[0]; mY=A@np.linalg.lstsq(A,Y[c],rcond=None)[0]; dp,dY=p[c][:,:4]-mp,Y[c]-mY; Cy=dY.T@dY/c.sum()+np.diag(sg**2); K=(dp.T@dY/c.sum())@np.linalg.inv(Cy); new[c,:4]=p[c][:,:4]-(Y[c]+r.normal(size=Y[c].shape)*sg)@K.T; lw[c]=-.5*np.einsum('ij,jk,ik->i',mY,np.linalg.inv(Cy),mY)
    w=np.exp(lw-lw.max()); k=r.choice(n,n//2,p=w/w.sum()); q=new[k]; X,V=M.state(q); q=q[(V*V).sum(1)<2*orbit.GM/np.linalg.norm(X,axis=1)]; R=H(q)
    for _ in range(rounds):       # clean the small non-linear rest with the first position numbers (place) only
        q=q.copy(); e=R[:,:2]-R[:,:2].mean(0)*0; bad=np.abs(R/sg).max(1)>4; q=q[~bad]; R=R[~bad]
    return make(S,q),dict(n_eff=float(w.sum()**2/(w**2).sum()),kept=len(q),forward=float((orbit.pack(S['frame'],q,np.zeros(len(q)))['el']['i']<90).mean()),residual_rms=np.sqrt((R**2).mean(0)).round(3).tolist(),evidence=float(np.log(w.mean())+lw.max()))
def curve(E,N):
    """length and width of the region along its main direction"""
    Y=np.c_[E-np.median(E),N-np.median(N)]; U=np.linalg.svd(Y-Y.mean(0),full_matrices=False)[2]; L,W=(Y@U.T).T; z=np.percentile(L,[2.5,97.5]); W=W-np.polyval(np.polyfit(L,W,4),L); return round(float(z[1]-z[0]),1),round(float(np.diff(np.percentile(W,[2.5,97.5]))[0]),1)
N1=(58510.18319,120.66728-1.46/3600/.99879,2.81379-3.98/3600,.30,'decam'); N2=(58511.21041,120.644677,2.817535,.10,'decam')
EXP=[('c4d_181015_085751','z',58406.37352,250),('c4d_181017_073736','g',58408.31779,200),('c4d_181017_084624','z',58408.36556,162),('c4d_181103_073354','z',58425.31522,141),('c4d_181104_061929','r',58426.26353,71),('c4d_181104_082600','z',58426.35139,80),('c4d_181105_061910','g',58427.26332,161),('c4d_181214_080542','z',58466.3373,80),('c4d_190306_005152','g',58548.03602,122),('c4d_190307_005429','r',58549.03784,83)]
if __name__=='__main__':
    h,S=pickle.load(open(D+'orbit.pkl','rb')); m0=2457000+S['t0']-2400000.5; Q={}
    for nm,ob in (('night 2 only',[N2]),('both nights',[N1,N2])):
        S2,info=refine(S,ob); el=orbit.pack(S['frame'],S2['chain'],np.zeros(len(S2['chain'])))['el']; print(nm,info); [print('  ',k,np.percentile(el[k],[2.5,16,50,84,97.5]).round(2)) for k in ('a','e','i','r')]; pickle.dump(S2,open(D+f'refined_{len(ob)}.pkl','wb')); C=f.Cloud(S2,4000,-110,60,h=2.)
        for x in EXP: t=x[2]+x[3]/2/86400; ra,de,L,W=C.middle(t,'decam'); E,N=f.offsets(C.at(t,'decam'),ra,de); print('  ',x[0],x[1],'%.4f %.4f'%(ra,de),'length, width "',curve(E,N))
