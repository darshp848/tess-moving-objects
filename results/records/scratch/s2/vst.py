import sys; sys.argv=['x','jf.npy']
from pred import *; import glob,warnings; warnings.filterwarnings('ignore'); from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import gaussian_filter,maximum_filter,shift,map_coordinates; from scipy.spatial import cKDTree; from scipy.signal import fftconvolve
SITE['paranal']=(-70.4033,-24.6253,2635)
F=sorted(glob.glob('vst/*.npz')); print('frames',len(F)); X0,X1,Y0,Y1=1150,2096,350,1650   # crop: chip x, and y counted from row 2300
def cen(a,x,y,r=4):
    i,j=int(round(x)),int(round(y)); s=a[j-r:j+r+1,i-r:i+r+1]
    if s.shape!=(2*r+1,)*2: return np.nan,np.nan
    s=np.clip(s,0,None); yy,xx=np.mgrid[-r:r+1,-r:r+1]; w=np.exp(-(xx**2+yy**2)/12.)*s; return i+(w*xx).sum()/w.sum(),j+(w*yy).sum()/w.sum()
A=[];T_=[];W_=[]; ref=None; info=[]
for f in F:
    z=np.load(f); a=z['a'].astype('f4'); o=np.median(a[:,2102:2140],1); a=a-gaussian_filter(o,20)[:,None]; im=a[Y0:Y1,X0:X1]; bg=np.median(im); im=im/bg-1; im=im-gaussian_filter(np.clip(im,-.1,.1),60)
    g=gaussian_filter(im,1.5); s=1.48*np.median(abs(g-np.median(g))); pk=(g==maximum_filter(g,15))&(g>25*s)&(gaussian_filter(im,.1)<np.percentile(im,99.97)); y,x=np.where(pk); P=np.array([cen(im-np.median(im),q,p) for p,q in zip(y,x)]); P=P[np.isfinite(P).all(1)]; info.append((z['mjd'],float(z['ra']),float(z['dec']),bg))
    if ref is None: ref=P; dx=np.zeros(2); hdr=WCS(fits.Header.fromstring(str(z['hdr']),sep='\n'))
    else:
        H=(P[:,None]-ref[None]).reshape(-1,2); H=H[(abs(H)<60).all(1)]; h,xe,ye=np.histogram2d(*H.T,bins=[np.arange(-60,61,2)]*2); k=np.unravel_index(gaussian_filter(h,1).argmax(),h.shape); c0=np.array([xe[k[0]]+1,ye[k[1]]+1]); d,i=cKDTree(ref).query(P-c0,distance_upper_bound=3); ok=np.isfinite(d); dx=np.median((P-c0-ref[np.minimum(i,len(ref)-1)])[ok],0)+c0
    A.append(shift(im,(-dx[1],-dx[0]),order=3,cval=np.nan,mode='constant')); T_.append(float(z['mjd'])+19.5/86400); W_.append(dx)
A=np.array(A,'f4'); T_=np.array(T_); print('pointing spread',np.ptp(np.array(info)[:,1:3],0),'background',np.array(info)[:,3].round(0)); print('shifts px',np.array(W_).round(1).tolist())
# widths and flux scales against the median
M=np.nanmedian(A,0); g=gaussian_filter(np.nan_to_num(M),1.2); s=1.48*np.median(abs(g-np.median(g))); y,x=np.where((g==maximum_filter(g,17))&(g>30*s)); ok=(x>15)&(x<A.shape[2]-15)&(y>15)&(y<A.shape[1]-15); x,y=x[ok],y[ok]; sc=[];wd=[]
for a in A:
    fl=[];w=[]
    for i,j in zip(x,y):
        s1=a[j-6:j+7,i-6:i+7]; s0=M[j-6:j+7,i-6:i+7]
        if not np.isfinite(s1).all(): continue
        b=np.median(np.r_[s1[0],s1[-1]]); b0=np.median(np.r_[s0[0],s0[-1]]); fl.append((s1-b).sum()/(s0-b0).sum()); yy,xx=np.mgrid[-6:7,-6:7]; q=np.clip(s1-b,0,None); q=q*np.exp(-(xx**2+yy**2)/32.); r2=(q*(xx**2+yy**2)).sum()/q.sum()/2; w.append(1/np.sqrt(max(1/r2-1/16.,.02)))
    sc.append(np.median(fl)); wd.append(np.median(w))
sc,wd=np.array(sc),np.array(wd); print('flux scale',sc.round(2),'sigma px',wd.round(2))
# tie to Gaia
K=np.genfromtxt('gaia_vst.csv',delimiter=',',skip_header=1); K=K[np.isfinite(K[:,3])]; ra=K[:,0]-2.58*K[:,3]/3.6e6/np.cos(np.radians(-28.3)); de=K[:,1]-2.58*K[:,4]/3.6e6; gx,gy=hdr.all_world2pix(ra,de,0); gx-=X0; gy-=2300+Y0; H=(ref[:,None]-np.c_[gx,gy][None]).reshape(-1,2); H=H[(abs(H)<80).all(1)]; h,xe,ye=np.histogram2d(*H.T,bins=[np.arange(-80,81,2)]*2); h=gaussian_filter(h,1); k=np.unravel_index(h.argmax(),h.shape); c0=np.array([xe[k[0]]+1,ye[k[1]]+1]); 
Q=np.c_[gx,gy]+c0; d,i=cKDTree(Q).query(ref,distance_upper_bound=4); ok=np.isfinite(d)
for _ in range(3):
    D=np.c_[np.ones(ok.sum()),gx[i[ok]]/1000,gy[i[ok]]/1000]; C0=np.linalg.lstsq(D,ref[ok],rcond=None)[0]; Q=np.c_[np.ones(len(gx)),gx/1000,gy/1000]@C0; d,i=cKDTree(Q).query(ref,distance_upper_bound=1.5); ok=np.isfinite(d)
zp=np.median([K[i[k],2] for k in np.where(ok)[0]]); print('Gaia tie: first shift',c0,'stars',ok.sum(),'scatter px',np.std(ref[ok]-Q[i[ok]],0).round(3),'arcsec per px .213')
def pix(r,d): u,v=hdr.all_world2pix(np.atleast_1d(r),np.atleast_1d(d),0); return np.c_[np.ones(len(u)),(u-X0)/1000,(v-2300-Y0)/1000]@C0
# g zero point from Gaia G of the tie stars (rough: g - G about 0.5 + 0.0; used only for depth)
fl=[]; 
for p,k in zip(ref[ok],i[ok]):
    a,b=map(int,np.rint(p)); 
    if 8<a<M.shape[1]-8 and 8<b<M.shape[0]-8: s0=M[b-7:b+8,a-7:a+8]; fl.append(K[k,2]+2.5*np.log10(max((s0-np.median(np.r_[s0[0],s0[-1]])).sum(),1e-9)))
ZP=np.median(fl)+.6; print('zero point (g, rough) %.2f scatter %.2f'%(ZP,1.48*np.median(abs(np.array(fl)-np.median(fl)))))
np.savez('vst_cube.npz',A=A,T=T_,sc=sc,wd=wd,ZP=ZP)
q=[at(m,'paranal')[0] for m in (T_[0],T_[-1])]; print('predicted px in crop (width %d, height %d):'%(A.shape[2],A.shape[1]),[pix(*a).round(1).tolist() for a in q],'west end of region',pix(q[1][0]-110/3600/.88,q[1][1]).round(1)); import pickle; pickle.dump((C0,X0,Y0,hdr.to_header_string(relax=True)),open('vst_wcs.pkl','wb'))
