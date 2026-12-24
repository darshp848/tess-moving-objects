"""Rule 6b: older DECam r images, blurred to the VST star width, subtracted from each frame. vstd.py prep|inject|control|look"""
from vst import *
REFS=['c4d_150204_080728_ooi_-N3','c4d_150204_081026_ooi_-N3','c4d_210411_064943_ooi_N26','c4d_150607_013451_ooi_N18','c4d_210411_064943_ooi_N22','c4d_150204_080728_ooi_N10']; SG=1.5/2.355; SF=[1.48/2.355,1.5/2.355,1.5/2.355,1.58/2.355]
def prep():
    Z=np.load(D+'vst_maps.npz'); F,S=Z['F'],Z['S']; st=20; yy,xx=np.mgrid[0:NY+st:st,0:NX+st:st]; J_,I_=np.indices((NY,NX),dtype=np.float32); num=np.zeros((4,NY,NX),np.float32); den=np.zeros((4,NY,NX),np.float32)
    for r in REFS:
        m=Im(r,crop=None); a=m.a.astype(np.float32); bad=m.bad; sr=m.s*.2625; w_=m.w; m=None
        for k in range(4):
            sp=np.sqrt(2*SF[k]**2-sr**2)/.2625; w=gaussian_filter((~bad).astype(np.float32),sp); B=np.where(w>.7,gaussian_filter(a,sp)/np.maximum(w,.1),-1e6).astype(np.float32); E=(xx-2200)*G_+MOV[k,0]; N=(yy-1400)*G_+MOV[k,1]; u,v=w_.all_world2pix((RA+E/3600/cd).ravel(),(DE+N/3600).ravel(),0,quiet=True); X=map_coordinates(u.reshape(xx.shape).astype(np.float32),[J_/st,I_/st],order=1,mode='nearest'); Y=map_coordinates(v.reshape(xx.shape).astype(np.float32),[J_/st,I_/st],order=1,mode='nearest'); g=(X>8)&(X<a.shape[1]-9)&(Y>8)&(Y<a.shape[0]-9); b=np.full((NY,NX),np.nan,np.float32); q=map_coordinates(B,[Y[g],X[g]],order=1); b[g]=np.where(q<-1e3,np.nan,q)
            sn=F[k]/S[k]; t=np.isfinite(b)&np.isfinite(sn)&(sn>30)&(sn<300); t&=(maximum_filter(np.nan_to_num(sn,nan=-9.),9)==np.nan_to_num(sn,nan=-9.)); rt=F[k][t]/b[t]; sc=float(np.median(rt)); sca=float(1.48*np.median(np.abs(rt/sc-1))); ok=np.isfinite(b); num[k][ok]+=b[ok]*sc; den[k][ok]+=1; print(r,k+1,'stars',int(t.sum()),'scale',round(sc,4),'scatter',round(sca,3),'cover',round(float(ok.mean()),2),flush=True)
    B=np.where(den>0,num/np.maximum(den,1),np.nan); F=F-B; S=np.sqrt(S**2+(.1*np.maximum(B,0))**2); np.savez(D+'vst_diff.npz',F=F.astype(np.float32),S=S.astype(np.float32)); print('noise of the difference: spread of S/N where the fixed flux is low',[round(float(1.48*np.nanmedian(np.abs((F[k]/S[k])[np.abs(B[k])<S[k]]))),2) for k in range(4)])
def cat(F,S):
    ok=np.isfinite(F)&np.isfinite(S); w=np.where(ok,1/S**2,0); ws=w.sum(0); T=np.where(ok,F*w,0).sum(0)/np.maximum(ws,1e-12); n=ok.sum(0); sn=np.where(n>=3,T*np.sqrt(ws),-9.); p=np.argwhere((sn>=5)&(sn==maximum_filter(sn,7))); p=p[(p[:,0]>12)&(p[:,0]<NY-13)&(p[:,1]>12)&(p[:,1]<NX-13)]; y,x=p.T; mag=25-2.5*np.log10(T[y,x]); each=np.where(ok[:,y,x],F[:,y,x]/S[:,y,x],99.).min(0); g=(mag>21.5)&(mag<22.9)&(each>=2); out=[]; z=sn
    for yi,xi,mg in zip(y[g],x[g],mag[g]):
        c=T[yi-6:yi+7,xi-6:xi+7]; yy,xx=np.mgrid[-6:7,-6:7]*G_; r_=np.hypot(xx,yy)<1.6
        q=least_squares(lambda p:((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-c)[r_])/c.max(),[c.max(),0,0,.9,.9,0.]).x; wd=np.sqrt(np.maximum(q[3:5]**2-SG**2,1e-4))/SG; Q=[]; tt=[]; er=[]
        for k in range(4):
            Z=(F[k]/S[k])[yi-4:yi+5,xi-4:xi+5] if False else F[k,yi-4:yi+5,xi-4:xi+5]/S[k,yi-4:yi+5,xi-4:xi+5]
            if not np.isfinite(Z).all(): continue
            b_,a_=np.unravel_index(Z.argmax(),Z.shape)
            if not(0<a_<8 and 0<b_<8): continue
            Q.append(np.array([a_-4+.5*(Z[b_,a_+1]-Z[b_,a_-1])/max(2*Z[b_,a_]-Z[b_,a_+1]-Z[b_,a_-1],1e-3),b_-4+.5*(Z[b_+1,a_]-Z[b_-1,a_])/max(2*Z[b_,a_]-Z[b_+1,a_]-Z[b_-1,a_],1e-3)])*G_); tt.append((TM[k]-TM[0])*24); er.append(np.hypot(.04,SG*1.41/max(Z.max(),1.)))
        if len(Q)<3: continue
        Q,tt,er=np.array(Q),np.array(tt),np.array(er); W_=1/er**2; tm=(W_*tt).sum()/W_.sum(); dn=(W_*(tt-tm)**2).sum(); rt=(W_[:,None]*(tt-tm)[:,None]*Q).sum(0)/dn; se=1/np.sqrt(dn); vp=(MOV[3]-MOV[0])/((TM[3]-TM[0])*24)
        out.append(dict(e=float(ge[xi]+q[1]) if abs(q[1])<.6 else float(ge[xi]),n=float(gn[yi]+q[2]) if abs(q[2])<.6 else float(gn[yi]),sn=float(sn[yi,xi]),mag=float(mg),each=(F[:,yi,xi]/S[:,yi,xi]).round(1).tolist(),width=wd.round(2).tolist(),rate=(rt+vp).round(2).tolist(),rate_err=round(float(se),2),dev=round(float(np.hypot(*rt)/se),1),still=round(float(np.hypot(*(rt+vp))/se),1)))
    return [o for o in out if all(.65<v<1.35 for v in o['width']) and o['dev']<3.6 and o['still']>4],out
def chi(e,n): return iC[0,0]*(e-mu[0])**2+2*iC[0,1]*(e-mu[0])*(n-mu[1])+iC[1,1]*(n-mu[1])**2
if __name__=='__main__':
    m_=sys.argv[1]
    if m_=='prep': prep(); sys.exit()
    Z=np.load(D+'vst_diff.npz'); F,S=Z['F'],Z['S']
    if m_=='inject':
        rng=np.random.default_rng(8)
        for mg in (22.0,22.3,22.6):
            why={}; n=fnd=0
            for rep in range(2):
                j=rng.choice(EN[0].shape[1],400,replace=False); j=j[chi(*EN[0][:,j])<9.21]; e,nn=EN[0][:,j]; keep=[0]
                for q in range(1,len(j)):
                    if np.hypot(e[q]-e[keep],nn[q]-nn[keep]).min()>9: keep.append(q)
                j=j[keep]; K=F.copy()
                for q in j:
                    for k in range(4):
                        ex,ny_=(EN[k][0][q]-MOV[k,0])/G_+2200,(EN[k][1][q]-MOV[k,1])/G_+1400; X,Y=int(round(ex)),int(round(ny_)); s=np.s_[Y-14:Y+15,X-14:X+15]; b,a=np.mgrid[s]; K[k][s]+=(10**(.4*(25-mg))*np.exp(-((a-ex)**2+(b-ny_)**2)*G_**2/4/SF[k]**2)).astype(np.float32)
                g,a=cat(K,S)
                for x,y in zip(*EN[0][:,j]):
                    n+=1; near=[o for o in a if np.hypot(o['e']-x,o['n']-y)<1]
                    if any(np.hypot(o['e']-x,o['n']-y)<1 for o in g): fnd+=1; continue
                    u,v=int(round(x/G_+2200)),int(round(y/G_+1400)); w='fewer than 3 frames' if np.isfinite(F[:,v,u]).sum()<3 else 'width or speed' if near else 'S/N'; why[w]=why.get(w,0)+1
            print('made-up r',mg,'found',fnd,'of',n,'missed',why,flush=True)
    if m_=='control':
        g,a=cat(F,S); rng=np.random.default_rng(3); n=[]; t=0
        while len(n)<200 and t<100000:
            t+=1; x,y=rng.uniform(-420,420),rng.uniform(-250,250)
            if chi(x+mu[0],y+mu[1])<4*9.21*.8: continue
            n.append(sum(chi(o['e']-x,o['n']-y)<9.21 and chi(o['e'],o['n'])>9.21 for o in g))
        n=np.array(n); q=np.pi*9.21*np.sqrt(np.linalg.det(C2))/3600; o=[o for o in g if chi(o['e'],o['n'])>9.21]; print('shifted ellipses',len(n),'with a source',int((n>0).sum()),'; passing sources outside the target ellipse',len(o),'in',round(NX*NY*G_**2/3600-q),'arcmin2 before gaps'); [print('  ',x) for x in o[:6]]
    if m_=='look':
        g,a=cat(F,S); k=[o for o in g if chi(o['e'],o['n'])<9.21]; print('sources that pass everything inside the 99% ellipse',len(k))
        for o in k: print('  chi2',round(float(chi(o['e'],o['n'])),2),'RA %.6f Dec %.6f'%(RA+o['e']/3600/cd,DE+o['n']/3600),{x:(round(v,2) if isinstance(v,float) else v) for x,v in o.items()})
        k2=[o for o in a if o not in g and chi(o['e'],o['n'])<9.21 and o['still']>4]; print('moving, but failing width or speed',len(k2)); [print('  ',o) for o in k2[:8]]
