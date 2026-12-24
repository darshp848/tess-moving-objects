"""How often a made-up source on the allowed orbits passes the VST search when two frames are enough (rule 7c limits), and the magnitude change from 27 April to 28 June."""
from pair import *
Z=np.load(D+'vst_diff.npz'); F,S=Z['F'],Z['S']; B=np.load(D+'vst_maps.npz')['F']-F; SG=1.5/2.355; vp=(MOV[3]-MOV[0])/((TM[3]-TM[0])*24)
def test(y,x,F):
    """Same limits as pair.py at the peak nearest to one place."""
    s=np.s_[:,y-14:y+15,x-14:x+15]; f_,s_,b_=F[s],S[s],B[s]; ok=np.isfinite(f_)&np.isfinite(s_); w=np.where(ok,1/s_**2,0); ws=w.sum(0); T=np.where(ok,f_*w,0).sum(0)/np.maximum(ws,1e-12); sn=T*np.sqrt(ws); c=sn[11:18,11:18]; j=np.unravel_index(c.argmax(),c.shape); a,b=j[0]+11,j[1]+11; n=int(ok[:,a,b].sum())
    if n<2: return 'fewer than 2 frames'
    if sn[a,b]<5 or np.where(ok[:,a,b],f_[:,a,b]/s_[:,a,b],99).min()<2: return 'S/N'
    if not 21.5<25-2.5*np.log10(T[a,b])<22.9: return 'magnitude'
    if np.nanmean(b_[:,a,b])>T[a,b]: return 'on a fixed source'
    k=T[a-6:a+7,b-6:b+7]; yy,xx=np.mgrid[-6:7,-6:7]*G_; r_=np.hypot(yy,xx)<1.6; q=least_squares(lambda p:((p[0]*np.exp(-(xx-p[1])**2/2/p[3]**2-(yy-p[2])**2/2/p[4]**2)+p[5]-k)[r_])/k.max(),[k.max(),0,0,.9,.9,0.]).x; wd=np.sqrt(np.maximum(q[3:5]**2-SG**2,1e-4))/SG
    if not ((wd>.65)&(wd<1.35)).all(): return 'width'
    Q=[];tt=[];er=[]
    for i in range(4):
        z=f_[i,a-5:a+6,b-5:b+6]/s_[i,a-5:a+6,b-5:b+6]
        if not np.isfinite(z).all(): continue
        u,v=np.unravel_index(z.argmax(),z.shape)
        if not(0<u<10 and 0<v<10): return 'speed'
        Q.append(np.array([v-5+.5*(z[u,v+1]-z[u,v-1])/max(2*z[u,v]-z[u,v+1]-z[u,v-1],1e-3),u-5+.5*(z[u+1,v]-z[u-1,v])/max(2*z[u,v]-z[u+1,v]-z[u-1,v],1e-3)])*G_); tt.append((TM[i]-TM[0])*24); er.append(np.hypot(.04,SG*1.41/max(z.max(),1.)))
    if len(Q)<2: return 'fewer than 2 frames'
    dt=tt[-1]-tt[0]; r=(Q[-1]-Q[0])/dt; se=np.hypot(er[0],er[-1])/dt
    return 'found' if np.hypot(*r)/se<3.6 and np.hypot(*(r+vp))/se>3 else 'speed'
rng=np.random.default_rng(12); e,n=EN[0]
for mg in (21.8,22.0,22.2,22.4,22.6):
    R={}
    for q in rng.choice(len(e),500):
        X,Y=e[q]/G_+2200,n[q]/G_+1400; x,y=int(round(X)),int(round(Y)); s=np.s_[:,y-14:y+15,x-14:x+15]; old=F[s].copy(); b,a=np.mgrid[y-14:y+15,x-14:x+15]
        for k in range(4): F[k][s[1:]]+=(10**(.4*(25-mg))*np.exp(-((a-X)**2+(b-Y)**2)*G_**2/4/SF_[k]**2)).astype(np.float32) if (SF_:=[1.48/2.355,1.5/2.355,1.5/2.355,1.58/2.355]) else 0
        t=test(y,x,F); R[t]=R.get(t,0)+1; F[s]=old
    print('made-up r',mg,{k:round(v/500,3) for k,v in sorted(R.items(),key=lambda t:-t[1])},flush=True)
O,_=orbits(P[:400],[58600.267,TM[0]]); mm=[]
for t in (58600.267,TM[0]):
    jd,o=observer(t,'W84'); _,d,r=O.seen(jd,o); s=known.sun_state(jd)[0][0]; R_=np.linalg.norm(o-s); al=np.degrees(np.arccos((r*r+d*d-R_**2)/(2*r*d))); mm.append(5*np.log10(r*d)+.05*al); print('r',np.median(r).round(2),'delta',np.median(d).round(2),'phase',np.median(al).round(1))
print('fainter on 28 June by',np.percentile(mm[1]-mm[0],[2.5,50,97.5]).round(2))
