"""Rule R3: summed image of my Sector 44 strip along the path of the a = 8.755 orbit; every pixel is one rigid shift."""
import sys,json,numpy as np,warnings,bottleneck as bn
warnings.filterwarnings('ignore')
sys.path.insert(0,'/home/user/tess-moving-objects/review/s2')
import eph
from astropy.io import fits
from astropy.wcs import WCS
from scipy.ndimage import median_filter,zoom,gaussian_filter,map_coordinates
R='/home/user/tess-moving-objects/review/s2/'; D='/home/user/work-r/s44/'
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
P={o['a']:pathpx(o) for o in L['orbits'] if o['a'] in (8.75,8.76,8.7,8.8)}
xy=(P[8.75][0]+P[8.76][0])/2; dist=(P[8.75][1]+P[8.76][1])/2
print('path shape check, a 8.70 and 8.80 minus the centre after removing the mean shift, rms px:',[np.round(np.std(P[k][0]-xy-(P[k][0]-xy).mean(0),axis=0),2).tolist() for k in (8.7,8.8)])
print('my path (trimmed px): start %.1f %.1f, end %.1f %.1f; distance from TESS %.2f au'%(xy[0,0]-44,xy[0,1],xy[-1,0]-44,xy[-1,1],dist.mean()))
HX,HY=40,200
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
zf,img,cov=summed(xy); np.save(D+'zf.npy',zf.astype('f4'))
gy,gx=np.mgrid[-HY:HY+1,-HX:HX+1]
# shift that puts my path on the lead's stated start and end
lead=np.array([[433,1650],[388,1293]]); mine=np.array([[xy[0,0]-44,xy[0,1]],[xy[-1,0]-44,xy[-1,1]]]); sh=lead-mine; print('lead minus my path: at start %+.1f %+.1f, at end %+.1f %+.1f px'%(*sh[0],*sh[1])); shm=sh.mean(0)
k=np.unravel_index(zf.argmax(),zf.shape); print('map: %d x %d shifts, %.0f%% covered; maximum %.1f at shift x %+d y %+d; distance from the lead-track shift (%+.1f, %+.1f): %.1f px'%(zf.shape[1],zf.shape[0],100*cov.mean(),zf[k],gx[k],gy[k],shm[0],shm[1],np.hypot(gx[k]-shm[0],gy[k]-shm[1])))
far=np.hypot(gx-gx[k],gy-gy[k])>6; k2=np.unravel_index(np.where(far,zf,-9).argmax(),zf.shape); print('second highest place: %.1f at %+d %+d; number of places above 5 away from the maximum: %d'%(zf[k2],gx[k2],gy[k2],int(((zf>5)&far).sum())))
near=np.hypot(gx-shm[0],gy-shm[1])<=3; print('highest value within 3 px of the lead-track shift: %.1f'%zf[near].max())
zr,_,_=summed(xy[::-1].copy()); kr=np.unravel_index(zr.argmax(),zr.shape); print('reversed time order: maximum %.1f at %+d %+d; at the forward maximum place %.1f'%(zr[kr],gx[kr],gy[kr],zr[k]))
q=np.array_split(np.arange(nT),4)
for j,idx in enumerate(q):
    sel=np.zeros(nT,bool); sel[idx]=True; zq,_,_=summed(xy,sel); print('  quarter %d (BTJD %.1f to %.1f): S/N at the maximum place %.1f; highest within 2 px %.1f'%(j+1,btjd[idx[0]],btjd[idx[-1]],zq[k],zq[max(k[0]-2,0):k[0]+3,max(k[1]-2,0):k[1]+3].max()))
# flux and expected S/N: Sector 2 flux 1.03 e/s at r 7.42, delta 6.44; here
flux=img[k]*2*np.pi*0.85**2; print('amplitude at maximum %.4f e/s per px -> flux about %.2f e/s (Sector 2: 1.03 e/s at 6.44 au from TESS)'%(img[k],flux))
for f_in in (0.5,1.0):
    zi,_,_=summed(xy,inj=(shm[0]+15,shm[1]+60,f_in)); iy,ix=int(round(shm[1]+60))+HY,int(round(shm[0]+15))+HX; print('  injected %.1f e/s at a shifted place: S/N %.1f'%(f_in,zi[iy-1:iy+2,ix-1:ix+2].max()))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(1,2,figsize=(7,9)); 
for a_,z_,ti in ((ax[0],zf,'forward'),(ax[1],zr,'reversed time order')):
    a_.imshow(z_,origin='lower',extent=[-HX,HX,-HY,HY],vmin=-3,vmax=7,cmap='gray',aspect='auto'); a_.plot(shm[0],shm[1],'o',mfc='none',mec='c',ms=14); a_.set_title('S44 1-4, '+ti); a_.set_xlabel('shift x (px)')
ax[0].set_ylabel('shift y (px)'); plt.tight_layout(); plt.savefig(R+'s44_map.png',dpi=70)
json.dump(dict(max=float(zf[k]),shift=[int(gx[k]),int(gy[k])],lead_shift=shm.tolist(),second=float(zf[k2]),reversed_max=float(zr[kr])),open(R+'s44_result.json','w'))
# ---- after the rule gave "no decision" (see rules.txt): part-limited statistic, as the lead's rule 5 uses, to stop single crossings by asteroids
NP=8; parts=np.array_split(np.arange(nT),NP); Z=[]
for idx in parts:
    sel=np.zeros(nT,bool); sel[idx]=True; Z.append(summed(xy,sel)[0])
Z=np.array(Z); cap=np.clip(Z,-4,4).sum(0)/np.sqrt(NP); s=1.4826*np.median(abs(cap-np.median(cap))); cap=(cap-np.median(cap))/s
kc=np.unravel_index(cap.argmax(),cap.shape); print('part-limited map (8 parts, each cut at +-4): maximum %.1f at shift %+d %+d, %.1f px from the lead-track shift; second (6 px away) %.1f; places above 5: %d'%(cap[kc],gx[kc],gy[kc],np.hypot(gx[kc]-shm[0],gy[kc]-shm[1]),np.where(np.hypot(gx-gx[kc],gy-gy[kc])>6,cap,-9).max(),int((cap>5).sum())))
nr=np.where(near,cap,-9); kn=np.unravel_index(nr.argmax(),nr.shape); print('within 3 px of the lead-track shift: %.1f at %+d %+d; its eight parts: %s; rank of that value in the whole map: %d of %d'%(cap[kn],gx[kn],gy[kn],np.round(Z[:,kn[0],kn[1]],1).tolist(),int((cap>cap[kn]).sum())+1,cap.size))
Zr=np.array([summed(xy[::-1].copy(),np.isin(np.arange(nT),idx))[0] for idx in parts]); capr=np.clip(Zr,-4,4).sum(0)/np.sqrt(NP); capr=(capr-np.median(capr))/(1.4826*np.median(abs(capr-np.median(capr)))); print('reversed, part-limited: maximum %.1f'%capr.max())
np.save(D+'cap.npy',cap.astype('f4'))
