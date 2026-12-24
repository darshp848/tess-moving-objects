"""Rule R4: part-limited map of my Sector 43 strip along the path of the a = 8.76 orbit."""
import sys,json,numpy as np,warnings,bottleneck as bn
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
import eph
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter,zoom,gaussian_filter,map_coordinates
R='/home/user/tess-moving-objects/review/s2/'; D='/home/user/work-r/s43/'
m=json.load(open(D+'meta.json')); cube=np.load(D+'strip.npy'); Y0,X0=m['Y0'],m['X0']; btjd=np.array(m['btjd']); bc=np.array(m['bc']); t=2457000+btjd-bc; nT=len(t)
# cleaning
Wn=73; h=Wn//2; r=cube
for c0 in range(0,cube.shape[2],64):
    mm=bn.move_median(cube[:,:,c0:c0+64],Wn,min_count=20,axis=0); med=np.empty_like(mm); med[:-h]=mm[h:]; med[-h:]=mm[-1]; med[:h]=mm[Wn-1]; r[:,:,c0:c0+64]-=med
nb=20; F,Y,X=r.shape; blk=np.median(r[:,:Y//nb*nb,:X//nb*nb].reshape(F,Y//nb,nb,X//nb,nb).transpose(0,1,3,2,4).reshape(F,Y//nb,X//nb,nb*nb),axis=-1); blk=median_filter(blk,size=(1,3,3))
r-=np.stack([zoom(b,(Y/b.shape[0],X/b.shape[1]),order=1) for b in blk])
sd=1.4826*np.median(abs(r-np.median(r,0)),0); fs=1.4826*np.median(abs(r),axis=(1,2)); good=(sd<2.5*np.median(sd)).astype(float); okf=(fs<3*np.median(fs))&(fs>0.05)
print('bins',nT,'used',int(okf.sum()),'pixel noise',float(np.median(sd)),'e/s per 1 h bin; star pixels masked: %.0f%%'%(100*(1-good.mean())))
r=np.where(np.abs(r)>6*sd[None],0,r)          # single-bin spikes (asteroids, cosmic rays): cut at 6 sigma of the pixel
def mk(c):
    hd=fits.Header()
    for k,v in c.items():
        if k in('XTENSION','EXTNAME','CHECKSUM','INHERIT','SIMDATA','BACKAPP','DEADAPP','VIGNAPP') or k.endswith('P') and k[:5] in('CRPIX','CRVAL','CDELT','CTYPE','CUNIT','WCSNA','WCSAX'): continue
        try: hd[k]=int(v)
        except ValueError:
            try: hd[k]=float(v)
            except ValueError: hd[k]=v
    hd['NAXIS']=2; return WCS(hd)
Wc=[mk(c) for c in m['cards']]
L=json.load(open(R+'s44_orbits.json')); T0=L['T0']; S=eph.Sys(T0-30,t.max()+30); tess=eph.vectors('-95',t.min()-1,t.max()+1,'10m'); tess0=eph.vectors('-95',T0-1,T0+1,'10m'); Rt=tess(t)[:,:3]
def pathpx(o):
    ra,dec,d,ve,vq,vr=o['p']; a,b=np.radians([ra,dec]); n=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); e=np.array([-np.sin(a),np.cos(a),0]); q=np.cross(n,e)
    s=np.r_[tess0(T0)[:3]+d*n,ve*e+vq*q+vr*n]; ep=T0-d/eph.C; sol=S.prop(s,ep,(ep-1,t.max()+2)); rr,dd,D_=eph.observe(sol,t,Rt)
    return np.array([Wc[i].all_world2pix([[rr[i],dd[i]]],0,quiet=True)[0] for i in range(nT)]),D_
xy,dist=pathpx(next(o for o in L['orbits'] if o['a']==8.76))
HX,HY=40,60
def summed(xy,sel=None,inj=None):
    num=np.zeros((2*HY+1,2*HX+1)); den=np.zeros_like(num); gy,gx=np.mgrid[-HY:HY+1,-HX:HX+1]
    for i in range(nT):
        if not okf[i] or (sel is not None and not sel[i]): continue
        yy=xy[i,1]-Y0+gy; xx=xy[i,0]-X0+gx; fr=r[i]
        if inj is not None:
            fr=fr.copy(); cy,cx=xy[i,1]-Y0+inj[1],xy[i,0]-X0+inj[0]; iy,ix=int(round(cy)),int(round(cx))
            if 4<iy<fr.shape[0]-5 and 4<ix<fr.shape[1]-5:
                y2,x2=np.mgrid[iy-4:iy+5,ix-4:ix+5]; fr[iy-4:iy+5,ix-4:ix+5]+=inj[2]/(2*np.pi*0.85**2)*np.exp(-((y2-cy)**2+(x2-cx)**2)/2/0.85**2)
        v=map_coordinates(fr,[yy,xx],order=1,cval=np.nan); k=map_coordinates(good,[yy,xx],order=1,cval=0)>0.99; k&=np.isfinite(v); w=k/fs[i]**2; num+=np.where(k,v,0)*w; den+=w
    z=np.where(den>0,num/np.sqrt(np.maximum(den,1e-12)),0); zf=gaussian_filter(z,0.9); cov=den>0.3*np.median(den[den>0]); s=1.4826*np.median(abs(zf[cov]-np.median(zf[cov]))); zf=np.where(cov,(zf-np.median(zf[cov]))/s,0)
    return zf,num/np.maximum(den,1e-12),cov

gy,gx=np.mgrid[-HY:HY+1,-HX:HX+1]; im=np.argmin(abs(btjd-(btjd[0]+btjd[-1])/2)); shm=np.array([1545.2-(xy[im,0]-44),57.1-xy[im,1]])
print('my path (trimmed px): start %.1f %.1f, mid %.1f %.1f, end %.1f %.1f; shift to the lead place %+.1f %+.1f'%(xy[0,0]-44,xy[0,1],xy[im,0]-44,xy[im,1],xy[-1,0]-44,xy[-1,1],*shm))
NP=8; parts=np.array_split(np.arange(nT),NP)
def capmap(xy,inj=None):
    Z=np.array([summed(xy,np.isin(np.arange(nT),idx),inj)[0] for idx in parts]); c=np.clip(Z,-4,4).sum(0)/np.sqrt(NP); return (c-np.median(c))/(1.4826*np.median(abs(c-np.median(c)))),Z
cap,Z=capmap(xy); kc=np.unravel_index(cap.argmax(),cap.shape); far=np.hypot(gx-gx[kc],gy-gy[kc])>6
print('part-limited map: maximum %.1f at shift %+d %+d, %.1f px from the lead-place shift; next highest place %.1f; places above 5: %d of %d'%(cap[kc],gx[kc],gy[kc],np.hypot(gx[kc]-shm[0],gy[kc]-shm[1]),cap[far].max(),int((cap>5).sum()),cap.size))
near=np.hypot(gx-shm[0],gy-shm[1])<=4; nr=np.where(near,cap,-9); kn=np.unravel_index(nr.argmax(),nr.shape)
print('within 4 px of the lead-place shift: %.1f at %+d %+d; parts %s; rank %d'%(cap[kn],gx[kn],gy[kn],np.round(Z[:,kn[0],kn[1]],1).tolist(),int((cap>cap[kn]).sum())+1))
capr,_=capmap(xy[::-1].copy()); print('time-reversed map: maximum %.1f'%capr.max())
ci,_=capmap(xy,inj=(shm[0]+18,shm[1]-25,0.6)); iy,ix=int(round(shm[1]-25))+HY,int(round(shm[0]+18))+HX; print('injected 0.6 e/s at a shifted place: %.1f'%ci[iy-1:iy+2,ix-1:ix+2].max())
json.dump(dict(max=float(cap[kc]),shift=[int(gx[kc]),int(gy[kc])],lead_shift=shm.tolist(),next=float(cap[far].max()),reversed=float(capr.max())),open(R+'s43_result.json','w'))
