"""Rule 8. scan8.py inject|control|look"""
import sys; MODE=sys.argv[1]; sys.argv=[sys.argv[0]]
from vst import *
import json
Z=np.load(D+'vst_diff.npz'); F,S=Z['F'],Z['S']; B=np.load(D+'vst_maps.npz')['F']-F; SG=1.5/2.355; SF_=[1.48/2.355,1.5/2.355,1.5/2.355,1.58/2.355]; vp=(MOV[3]-MOV[0])/((TM[3]-TM[0])*24); chi=lambda e,n:iC[0,0]*(e-mu[0])**2+2*iC[0,1]*(e-mu[0])*(n-mu[1])+iC[1,1]*(n-mu[1])**2
def check(y,x,F):
    s=np.s_[:,y-7:y+8,x-7:x+8]; f_,s_,b_=F[s],S[s],B[s]
    if f_.shape[1:]!=(15,15): return 'edge',None
    ok=np.isfinite(f_)&np.isfinite(s_); w=np.where(ok,1/s_**2,0); ws=w.sum(0); T=np.where(ok,f_*w,0).sum(0)/np.maximum(ws,1e-12); sn=T*np.sqrt(ws); n=int(ok[:,7,7].sum())
    if n<2: return 'fewer than 2 frames',None
    if sn[7,7]<5 or np.where(ok[:,7,7],f_[:,7,7]/s_[:,7,7],99).min()<2: return 'S/N',None
    mg=25-2.5*np.log10(T[7,7])
    if not 21.5<mg<22.9: return 'magnitude',None
    if np.nanmean(b_[:,7,7])>T[7,7]: return 'on a fixed source',None
    k=T[1:14,1:14]; yy,xx=np.mgrid[-6:7,-6:7]*G_; r_=np.hypot(yy,xx)<1.6; q=least_squares(lambda p:((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-k)[r_])/k.max(),[k.max(),0,0,.9,.9,0.]).x; wd=np.sqrt(np.maximum(q[3:5]**2-SG**2,1e-4))/SG
    if not ((wd>.4)&(wd<1.8)).all(): return 'width',None
    Q=[];tt=[];er=[]
    for i in range(4):
        z=f_[i,2:13,2:13]/s_[i,2:13,2:13]
        if not np.isfinite(z).all(): continue
        u,v=np.unravel_index(z.argmax(),z.shape)
        if not(0<u<10 and 0<v<10): return 'speed',None
        Q.append(np.array([v-5+.5*(z[u,v+1]-z[u,v-1])/max(2*z[u,v]-z[u,v+1]-z[u,v-1],1e-3),u-5+.5*(z[u+1,v]-z[u-1,v])/max(2*z[u,v]-z[u+1,v]-z[u-1,v],1e-3)])*G_); tt.append((TM[i]-TM[0])*24); er.append(np.hypot(.04,SG*1.41/max(z.max(),1.)))
    if len(Q)<2: return 'fewer than 2 frames',None
    dt=tt[-1]-tt[0]; r=(Q[-1]-Q[0])/dt; se=np.hypot(er[0],er[-1])/dt; d,t=float(np.hypot(*r)/se),float(np.hypot(*(r+vp))/se)
    if d>=3.6 or t<=3: return 'speed',None
    return 'found',dict(e=float(ge[x]+np.clip(q[1],-.5,.5)),n=float(gn[y]+np.clip(q[2],-.5,.5)),sn=round(float(sn[7,7]),1),mag=round(float(mg),2),each=(f_[:,7,7]/s_[:,7,7]).round(1).tolist(),width=wd.round(2).tolist(),rate=(r+vp).round(2).tolist(),rate_err=round(float(se),2),frames=n,fixed=round(float(np.nanmean(b_[:,7,7])/T[7,7]),2))
def scan():
    ok=np.isfinite(F)&np.isfinite(S); w=np.where(ok,1/S**2,0); ws=w.sum(0); sn=np.where(ok,F*w,0).sum(0)/np.sqrt(np.maximum(ws,1e-12)); p=np.argwhere((sn>=5)&(sn==maximum_filter(sn,5))&(ok.sum(0)>=2)); w=ok=None
    return [r for y,x in p for t,r in [check(y,x,F)] if t=='found']
if MODE=='inject':
    rng=np.random.default_rng(12); e,n=EN[0]
    for mg in (22.0,22.2,22.4,22.6):
        R={}
        for q in rng.choice(len(e),500):
            X,Y=e[q]/G_+2200,n[q]/G_+1400; x,y=int(round(X)),int(round(Y)); s=np.s_[:,y-14:y+15,x-14:x+15]; old=F[s].copy(); b,a=np.mgrid[y-14:y+15,x-14:x+15]
            for k in range(4): F[k][s[1:]]+=(10**(.4*(25-mg))*np.exp(-((a-X)**2+(b-Y)**2)*G_**2/4/SF_[k]**2)).astype(np.float32)
            f_,s_=F[s][:,11:18,11:18],S[s][:,11:18,11:18]; v=np.where(np.isfinite(f_),f_/s_**2,0).sum(0)/np.sqrt(np.maximum(np.where(np.isfinite(f_),1/s_**2,0).sum(0),1e-12)); j=np.unravel_index(v.argmax(),v.shape); t,_=check(y-3+j[0],x-3+j[1],F); R[t]=R.get(t,0)+1; F[s]=old
        print('made-up r',mg,{k:round(v/500,3) for k,v in sorted(R.items(),key=lambda t:-t[1])},flush=True)
else:
    g=scan(); I_=[o for o in g if chi(o['e'],o['n'])<9.21]; o_=[o for o in g if chi(o['e'],o['n'])>=9.21]
    if MODE=='control':
        rng=np.random.default_rng(3); n=[]
        while len(n)<200:
            x,y=rng.uniform(-420,420),rng.uniform(-250,250)
            if chi(x+mu[0],y+mu[1])>=4*9.21*.8: n.append(sum(chi(o['e']-x,o['n']-y)<9.21 for o in o_))
        print('sources outside the target ellipse',len(o_),'; shifted ellipses with a source',int((np.array(n)>0).sum()),'of 200'); [print('  ',o) for o in o_]
    if MODE=='look':
        print('sources inside the 99% ellipse',len(I_))
        for o in I_: print('  chi2',round(float(chi(o['e'],o['n'])),2),'RA %.6f Dec %.6f'%(RA+o['e']/3600/cd,DE+o['n']/3600),o)
        json.dump(I_,open('scan8.json','w'))
