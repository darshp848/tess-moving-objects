from d0 import *; import pix; pix.D="/root/work/fu37/img/"; from scipy.ndimage import gaussian_filter,map_coordinates
STP=.3; TS=(1.2,2.5,4.); HX,HY=190.,300.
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
