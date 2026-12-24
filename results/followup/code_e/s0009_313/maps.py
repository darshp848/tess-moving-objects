from nights import *; from scipy.ndimage import gaussian_filter,map_coordinates
STP=.3; TS=(1.2,2.5,4.); HX,HY=275.,110.
E,N=np.meshgrid(np.arange(-HX,HX,STP),np.arange(-HY,HY,STP)); BAND={'g':'g','r':'r','i':'i','z':'z'}
def samp(v,ra,de,sm=2.4):
    Ac,w,_=pix.ccd(*v[:2]); sg=pix.seeing(np.array(Ac,float)); cd=np.cos(np.radians(de)); x,y=map(float,w.all_world2pix(ra,de,0)); r=1250; y0,y1,x0,x1=max(0,int(y)-r),min(Ac.shape[0],int(y)+r),max(0,int(x)-r),min(Ac.shape[1],int(x)+r)
    if y1-y0<200 or x1-x0<200: return None
    a=np.array(Ac[y0:y1,x0:x1],float); bad=~np.isfinite(a)|(a<=0); a[bad]=np.median(a[~bad]); a=gaussian_filter(a,np.sqrt(max(.01,sm**2-sg**2))); e1=np.array([w.all_world2pix(ra+dx/3600/cd,de+dy/3600,0) for dx,dy in ((0,0),(100,0),(0,100))]); J_=np.c_[e1[1]-e1[0],e1[2]-e1[0]]/100; X=x-x0+J_[0,0]*E+J_[0,1]*N; Y=y-y0+J_[1,0]*E+J_[1,1]*N; g=map_coordinates(a,[Y,X],order=1,mode='constant',cval=np.nan); b=map_coordinates(bad.astype(float),[Y,X],order=1,mode='constant',cval=1.); g[b>.2]=np.nan; return g-np.nanmedian(g)
nmad=lambda z:1.48*np.nanmedian(abs(z-np.nanmedian(z)))
def diff(v,ra,de,day,nref=2,log=''):
    I=samp(v,ra,de)
    if I is None: return None
    L=pix.lst(ra,de); refs=[]
    for i,u in L.items():
        if u[2]!=v[2] or i[4:10]==day or len(refs)>=nref: continue
        try: q=samp(u,ra,de)
        except Exception: continue
        if q is None or np.isfinite(q).mean()<.5: continue
        b=(q>25*nmad(q))&(q<1500*nmad(q))&(I>25*nmad(I)); 
        if b.sum()<200: continue
        k=np.nanmedian(I[b]/q[b]); 
        if nmad(q)*k<2.5*nmad(I): refs.append((q*k,(nmad(q)*k)**2,i))
    n0=nmad(I); star=np.zeros(I.shape,bool); nm=0
    for i,u in sorted(L.items(),key=lambda q:'irzg'.find(q[1][2])):
        if i[4:10]==day or abs(int(i[4:10])-int(day))<2 or nm>=2: continue
        try: q=samp(u,ra,de)
        except Exception: continue
        if q is None or np.isfinite(q).mean()<.6: continue
        star|=np.nan_to_num(q)>(12 if refs else 5)*nmad(q); nm+=1
    log=log+' masks from %d other images'%nm
    if refs:
        W=[np.where(np.isfinite(q),1/s,0) for q,s,_ in refs]; ref=sum(np.nan_to_num(q)*w for (q,s,_),w in zip(refs,W))/np.maximum(sum(W),1e-12); g=(sum(W)>0); D=np.where(g,I-ref,np.nan); star|=ref>9*n0
    else: D=np.where(np.abs(I)<1e9,I,np.nan)
    m=(gaussian_filter(star.astype(float),1.5)>.12)|~np.isfinite(D); B=200; g=np.array([[np.median(D[a:a+B,b_:b_+B][~m[a:a+B,b_:b_+B]]) if (~m[a:a+B,b_:b_+B]).sum()>4000 else np.nan for b_ in range(0,D.shape[1],B)] for a in range(0,D.shape[0],B)]); g=np.where(np.isfinite(g),g,np.nanmedian(g)); iy,ix=np.indices(D.shape); D=D-map_coordinates(g,[(iy-B/2)/B,(ix-B/2)/B],order=1,mode='nearest'); print('   ',log,v[:3],'references',[r[2] for r in refs],'masked %.2f'%m.mean(),flush=True); s=nmad(D[~m]); return np.where(m,0,D/s),(~m).astype(float)

from scipy.ndimage import maximum_filter
def smap(v,ra,de,day,log):
    q=diff(v,ra,de,day,nref=3,log=log)
    if q is None: return None
    D,W=q; p=.35/STP; v_=gaussian_filter(W,p); z=gaussian_filter(D*W,p); z[v_<.6]=np.nan; H=gaussian_filter(D*W,.01); return (z-np.nanmedian(z))/nmad(z),D
if __name__=='__main__':
    P=c.places(S,[T0(t[1]) for t in T],l.site); out={}
    for t,(ra,de) in zip(T[:9],P):
        a,d=float(np.median(ra)),float(np.median(de)); cd=np.cos(np.radians(d)); X=np.array([(ra-a)*cd,de-d])*3600; iv=np.linalg.inv(np.cov(X)+4*np.eye(2)); q=A.decam_sec(t[0]); vs={}
        for s_ in (0,1,-1,2,-2):
            i=np.argsort(X[0])[int(len(ra)*(.5+.24*s_))-1]; L=pix.lst(ra[i],de[i])
            for k,v in L.items():
                if A.decam_sec(k)[0]==q[0] and abs(A.decam_sec(k)[1]-q[1])<4: vs[v[1]]=v
        o=[]
        for v in vs.values():
            try: r=smap(v,a,d,t[0][4:10],t[0])
            except Exception as e: print('  ',t[0],v,'error',repr(e)[:150]); continue
            if r is None: continue
            z,D=r; ch=iv[0,0]*E*E+2*iv[0,1]*E*N+iv[1,1]*N*N; ins=ch<5.99; print(t[0],t[2],v[1],'inside ellipse usable %.2f'%np.isfinite(z[ins]).mean(),flush=True); pk=ins&(np.nan_to_num(z)==maximum_filter(np.nan_to_num(z),7))&(np.nan_to_num(z)>4.2)
            for i,j in zip(*np.where(pk)): o.append((a+E[i,j]/3600/cd,d+N[i,j]/3600,float(z[i,j]),float(ch[i,j]),float(E[i,j]),float(N[i,j])))
            np.savez_compressed(D9+f'z_{t[0]}_{v[1]}.npz',z=z.astype('f4'),D=D.astype('f4'),ra=a,de=d)
        o.sort(key=lambda x:-x[2]); out[t[0]]=(t[1],t[2],o); print('  ',t[0],'peaks',len(o),[(round(x[0],5),round(x[1],5),round(x[2],1),'E %.0f N %.0f'%x[4:]) for x in o[:14]],flush=True); json.dump(out,open(D9+'peaks.json','w'))
