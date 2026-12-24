from maps import *; import glob; from scipy.ndimage import binary_erosion; from scipy.stats import chi2
import inspect; s_=inspect.getsource(l.G).replace('u - .97','u - 1.05'); exec(s_,l.__dict__)
c.SIG=10.; TT_=[t for t in T if glob.glob(D9+f'z_{t[0]}_*.npz')]; M={}
for t in TT_:
    Zs=[]
    for f in glob.glob(D9+f'z_{t[0]}_*.npz'):
        q=np.load(f); z=q['z'].astype(float); ok=binary_erosion(np.isfinite(z),iterations=2); D_=q['D']; good=np.isfinite(z)&(D_!=0); rows=np.zeros(z.shape,bool); rows[:14]=rows[-14:]=rows[:,:14]=rows[:,-14:]=True; z[~ok|rows]=np.nan
        rm=np.nanstd(z,1); z[rm>1.6]=np.nan; cm=np.nanstd(z,0); z[:,cm>1.6]=np.nan; Zs.append(z); a,d=float(q['ra']),float(q['de'])
    M[t[0]]=(np.nanmax(Zs,0),a,d,t[1],t[2])
def at(k,ra,de,r=1.):
    z,a,d,mj,b=M[k]; e=(ra-a)*3600*np.cos(np.radians(d)); n=(de-d)*3600; i=int(round((n+HY)/STP)); j=int(round((e+HX)/STP)); w=int(r/STP)
    if not(w<=i<z.shape[0]-w and w<=j<z.shape[1]-w): return np.nan
    s=z[i-w:i+w+1,j-w:j+w+1]; return np.nan if np.isfinite(s).mean()<.5 else float(np.nanmax(s))
def peaks(k,lim=3.):
    z,a,d,mj,b=M[k]; y=np.nan_to_num(z); i,j=np.where((y==maximum_filter(y,5))&(y>=lim)); return np.c_[a+E[i,j]/3600/np.cos(np.radians(d)),d+N[i,j]/3600,y[i,j]]
P0=c.places(S,[T0(t[1]) for t in TT_],l.site); PLc={t[0]:(np.array(p[0]),np.array(p[1])) for t,p in zip(TT_,P0)}; KF='c4d_190216_023302'; KJ=['c4d_190128_035636','c4d_190129_025055']; trk=tr(313.4); U2=lambda ra,de:known.sky2unit(ra,de)
GG={k:l.G(9,trk).ground([T0(M[k][3]),T0(M[KF][3])]) for k in KJ}
OTH={k:[q for q in M if q not in (k,KF)] for k in KJ}
def run(sh=(0,0),show=0):
    cd=np.cos(np.radians(16.47)); dx,dy=sh[0]/3600/cd,sh[1]/3600; best=[]
    B=peaks(KF)
    for k in KJ:
        A_=peaks(k); X=np.c_[(PLc[k][0]-M[k][1])*cd,PLc[k][1]-M[k][2]]*3600; Y=np.c_[(PLc[KF][0]-M[KF][1])*cd,PLc[KF][1]-M[KF][2]]*3600; Z=np.c_[X,Y]; iv=np.linalg.inv(np.cov(Z.T)+np.diag([4]*4)); m=Z.mean(0); va=np.c_[(A_[:,0]-dx-M[k][1])*cd,A_[:,1]-dy-M[k][2]]*3600; vb=np.c_[(B[:,0]-dx-M[KF][1])*cd,B[:,1]-dy-M[KF][2]]*3600; W=np.concatenate([np.repeat(va,len(vb),0),np.tile(vb,(len(va),1))],1); q=np.einsum('ni,ij,nj->n',W-m,iv,W-m); K=np.flatnonzero(q<16)
        if len(K)==0: continue
        st=np.array([((Z-W[u])**2/np.array([1,1,.3,.3])).sum(1).argmin() for u in K]); Yp=np.stack([GG[k].pl(np.array([U2(A_[u//len(vb),0]-dx,A_[u//len(vb),1]-dy),U2(B[u%len(vb),0]-dx,B[u%len(vb),1]-dy)])) for u in K]); p,ch,el=GG[k].fit(S['p'][st],Yp,.25); ok=ch<chi2.isf(.01,4)
        ku=K[ok]
        if len(ku)==0: continue
        g=GG[k]; fr={a:getattr(g,a) for a in ('R0','V0','n','e','q','t0')}; Sp=orbit.pack(fr,p[ok],np.zeros(ok.sum())); pl=c.places(Sp,[T0(M[o][3]) for o in OTH[k]],l.site)
        for t_,(u,h_,e_,i_,r_) in enumerate(zip(ku,ch[ok],el['e'][ok],el['i'][ok],el['r'][ok])):
            v={k:A_[u//len(vb),2],KF:B[u%len(vb),2]}
            for o,(ra,de) in zip(OTH[k],pl): v[o]=at(o,ra[t_]+dx,de[t_]+dy)
            w=np.array(list(v.values())); f=np.isfinite(w); best.append((float(w[f].sum()/np.sqrt(f.sum())),{a[4:]:round(float(b),1) for a,b in v.items()},round(float(h_),1),round(float(e_),2),round(float(i_)),round(float(r_),1),A_[u//len(vb),:2].round(5).tolist(),B[u%len(vb),:2].round(5).tolist()))
    best.sort(key=lambda b:-b[0]); return best
if __name__=='__main__':
    for k in M: print(k,M[k][4],'peaks>=3',len(peaks(k)),'finite %.2f'%np.isfinite(M[k][0]).mean())
    r=run(); print('pairs that fit',len(r)); [print('  %.2f'%x[0],*x[1:]) for x in r[:8]]; sys.stdout.flush(); g=np.random.default_rng(2); ct=[]
    for _ in range(60):
        d_,a_=g.uniform(60,200),g.uniform(0,2*np.pi); o=(d_*np.cos(a_),.35*d_*np.sin(a_)); q=run(o); ct.append(q[0][0] if q else 0.); print('c',round(ct[-1],2),end=' ',flush=True)
    ct=np.array(ct); print('controls: median %.2f, 95%% %.2f, max %.2f; p %.3f'%(np.median(ct),np.percentile(ct,95),ct.max(),(1+(ct>=(r[0][0] if r else 0)).sum())/61),flush=True)
