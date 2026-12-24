"""Rule 6, search in the maps of vst.py. vsts.py inject|control|look"""
from vst import *
REFS=['c4d_150204_080728_ooi_-N3','c4d_150204_081026_ooi_-N3','c4d_210411_064943_ooi_N26','c4d_150607_013451_ooi_N18','c4d_210411_064943_ooi_N22','c4d_150204_080728_ooi_N10']
FW=1.48; SG=FW/2.355
def refs():
    out=[]
    for r in REFS: m=Im(r,crop=None); m.sn=m.sn.astype(np.float32); m.d=m.a=m.bad=m.sd=None; out.append(m)
    return out
def cat(F,S,R,why=None):
    ok=np.isfinite(F); w=np.where(ok,1/S**2,0); ws=w.sum(0); T=np.where(ok,F*w,0).sum(0)/np.maximum(ws,1e-12); E=1/np.sqrt(np.maximum(ws,1e-12)); n=ok.sum(0); sn=np.where(n>=3,T/E,-9.)
    p=np.argwhere((sn==maximum_filter(sn,7))&(sn>=5)); p=p[(p[:,0]>12)&(p[:,0]<NY-13)&(p[:,1]>12)&(p[:,1]<NX-13)]; y,x=p.T; z=sn; dx=.5*(z[y,x+1]-z[y,x-1])/np.maximum(2*z[y,x]-z[y,x+1]-z[y,x-1],1e-3); dy=.5*(z[y+1,x]-z[y-1,x])/np.maximum(2*z[y,x]-z[y+1,x]-z[y-1,x],1e-3); e=ge[x]+np.clip(dx,-.5,.5)*G_; nn=gn[y]+np.clip(dy,-.5,.5)*G_; mag=25-2.5*np.log10(T[y,x]); g=(mag>21.5)&(mag<22.9); each=np.where(ok[:,y,x],F[:,y,x]/S[:,y,x],99.).min(0); g&=each>=2; N0=len(y); y,x,e,nn,mag=[v[g] for v in (y,x,e,nn,mag)]; s0=sn[y,x]
    # older images
    ra=RA+e/3600/cd; de=DE+nn/3600; o=np.array([np.max([np.nan_to_num(r.sample(ra+a/3600/cd,de+b/3600),nan=-9.) for a in (-.3,0,.3) for b in (-.3,0,.3)],0) for r in R]); mx=o.max(0); see=(o>-8).sum(0)>=1; g=see&(mx<5); y,x,e,nn,mag,s0,mx=[v[g] for v in (y,x,e,nn,mag,s0,mx)]; out=[]
    for i in range(len(y)):
        c=T[y[i]-6:y[i]+7,x[i]-6:x[i]+7]; yy,xx=np.mgrid[-6:7,-6:7]*G_; r_=np.hypot(xx,yy)<1.6
        try: q=least_squares(lambda p:((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-c)[r_])/c.max(),[c.max(),0,0,.9,.9,0.]).x
        except Exception: continue
        wd=np.sqrt(np.maximum(q[3:5]**2-SG**2,1e-4))/SG
        # motion: place in each frame, offset from the moving place
        D_=[]; tt=[]; er=[]
        for k in range(4):
            Z=F[k,y[i]-4:y[i]+5,x[i]-4:x[i]+5]/S[k,y[i]-4:y[i]+5,x[i]-4:x[i]+5]
            if not np.isfinite(Z).all(): continue
            b_,a_=np.unravel_index(Z.argmax(),Z.shape); 
            if not(0<a_<8 and 0<b_<8): continue
            q1=np.array([a_-4+.5*(Z[b_,a_+1]-Z[b_,a_-1])/max(2*Z[b_,a_]-Z[b_,a_+1]-Z[b_,a_-1],1e-3),b_-4+.5*(Z[b_+1,a_]-Z[b_-1,a_])/max(2*Z[b_,a_]-Z[b_+1,a_]-Z[b_-1,a_],1e-3)])*G_; D_.append(q1); tt.append((TM[k]-TM[0])*24); er.append(np.hypot(.04,SG*1.1/max(Z.max(),1.)))
        if len(D_)<3: continue
        D_,tt,er=np.array(D_),np.array(tt),np.array(er); W_=1/er**2; tm=(W_*tt).sum()/W_.sum(); den=(W_*(tt-tm)**2).sum(); rt=(W_[:,None]*(tt-tm)[:,None]*D_).sum(0)/den; se=1/np.sqrt(den); vp=(MOV[3]-MOV[0])/((TM[3]-TM[0])*24)
        out.append(dict(e=float(e[i]),n=float(nn[i]),sn=float(s0[i]),mag=float(mag[i]),old=float(mx[i]),width=wd.round(2).tolist(),each=[round(float(v),1) for v in F[:,y[i],x[i]]/S[:,y[i],x[i]]],rate=(rt+vp).round(2).tolist(),rate_err=round(float(se),2),dev=round(float(np.hypot(*rt)/se),1),still=round(float(np.hypot(*(rt+vp))/se),1),yx=(int(y[i]),int(x[i]))))
    g=[o for o in out if all(.65<v<1.35 for v in o['width']) and o['dev']<3*1.2]      # two components: 3 sigma each way is a radius of about 3.6
    return g,out
def chi(e,n): return iC[0,0]*(e-mu[0])**2+2*iC[0,1]*(e-mu[0])*(n-mu[1])+iC[1,1]*(n-mu[1])**2
if __name__=='__main__':
    Z=np.load(D+'vst_maps.npz'); m_=sys.argv[1]; F,S=(None,None) if m_=='inject' else (Z['F'],Z['S']); R=refs()
    if m_=='inject':
        rng=np.random.default_rng(8)
        for mg in ((22.0,22.3,22.6) if len(sys.argv)<4 else [float(sys.argv[3])]):
            j=rng.choice(EN[0].shape[1],200,replace=False); d=chi(*EN[0][:,j]); j=j[d<9.21][:150]; e,n=EN[0][:,j]; keep=[0]
            for q in range(1,len(j)):
                if np.hypot(e[q]-e[keep],n[q]-n[keep]).min()>9: keep.append(q)
            j=j[keep]; A=[(EN[k][0][j],EN[k][1][j],np.full(len(j),mg)) for k in range(4)]; g,a=cat(*allframes(add=A,log=None),R); e,n=EN[0][:,j]; ok=np.array([any(np.hypot(o['e']-x,o['n']-y)<1 for o in g) for x,y in zip(e,n)]); print('made-up r',mg,'found',int(ok.sum()),'of',len(j),flush=True)
    if m_=='control':
        g,a=cat(F,S,R); rng=np.random.default_rng(3); n=[]; t=0
        while len(n)<200 and t<100000:
            t+=1; x,y=rng.uniform(-420,420),rng.uniform(-250,250)
            if chi(x+mu[0],y+mu[1])<4*9.21*.8: continue
            n.append(sum(chi(o['e']-x,o['n']-y)<9.21 for o in g))
        n=np.array(n); q=np.pi*9.21*np.sqrt(np.linalg.det(C2))/3600; out=[o for o in g if chi(o['e'],o['n'])>9.21]; print('shifted ellipses',len(n),'with a source',int((n>0).sum()),'; sources of the whole field outside the target ellipse',len(out),'in',round(NX*NY*G_**2/3600-q,1),'arcmin2, expected by chance in the ellipse of',round(q,1),':',round(len(out)*q/(NX*NY*G_**2/3600-q),3))
    if m_=='look':
        g,a=cat(F,S,R); k=[o for o in g if chi(o['e'],o['n'])<9.21]; print('sources that pass everything inside the 99% ellipse',len(k))
        for o in k: print('  chi2',round(float(chi(o['e'],o['n'])),2),'RA %.6f Dec %.6f'%(RA+o['e']/3600/cd,DE+o['n']/3600),{x:(round(v,2) if isinstance(v,float) else v) for x,v in o.items()})
        k2=[o for o in a if chi(o['e'],o['n'])<9.21 and o not in g and o['still']>4]; print('moving but failing width or speed',len(k2)); [print('  ',o) for o in k2[:8]]
        print('predicted rate "/h',((MOV[3]-MOV[0])/((TM[3]-TM[0])*24)).round(2))
