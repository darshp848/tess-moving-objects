import sys; sys.argv=['x','j20.npy']
from pred import *; import requests,io,warnings; warnings.filterwarnings('ignore'); from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates,gaussian_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
P0=(14.79742,-5.38391); h_=22; st=.185; n=np.arange(-h_,h_+st/2,st); E,N=np.meshgrid(n,n); c=np.cos(np.radians(P0[1])); ims=[]
f=np.load('j20.npy')[:300]
for k in (2429596,2429597,2429598,2429599):
    h=fits.open(f'cf/{k}p.fits'); m=h[-1].header['MJD-OBS']+30/86400; p=np.median(sky(f,[obs(m,'cfht')],4.)[0],1); print(k,'predicted',p.round(5)); o=np.full(E.shape,np.nan)
    for x in h[1:]:
        a=x.data.astype(float); a[a<=0]=np.nan; X,Y=WCS(x.header).all_world2pix(P0[0]+(E+.07)/3600/c,P0[1]+(N+.11)/3600,0); ok=(X>1)&(X<a.shape[1]-2)&(Y>1)&(Y<a.shape[0]-2)
        if ok.any(): o[ok]=map_coordinates(np.nan_to_num(a-np.nanmedian(a)),[Y[ok],X[ok]],order=1)
    ims.append(o)
try:
    r=requests.get('https://www.legacysurvey.org/viewer/fits-cutout',params=dict(ra=P0[0],dec=P0[1],layer='ls-dr10',pixscale=.185,size=len(n),bands='r'),timeout=90); L=fits.open(io.BytesIO(r.content))[0].data; L=(L[0] if L.ndim==3 else L)[:,::-1]
except Exception as x: print(x); L=None
np.savez('cfl.npz',ims=np.array(ims),L=L if L is not None else 0,n=n)
K=np.genfromtxt('ls_cf.csv',delimiter=',',skip_header=1,usecols=(0,1,2)); kx=(K[:,0]-P0[0])*c*3600; ky=(K[:,1]-P0[1])*3600; g=(abs(kx)<8)&(abs(ky)<8); print('catalogue within 8": E N r',np.c_[kx,ky,K[:,2]][g].round(2).tolist())
fig,ax=plt.subplots(2,3,figsize=(18,12)); ax=ax.ravel()
for a,i,t in zip(ax,ims+[np.nanmedian(np.array(ims),0)]+([L] if L is not None else []),['2429596','597','598','599','CFHT median','Legacy r']):
    v=gaussian_filter(np.nan_to_num(i),1.2); s=1.48*np.median(abs(v-np.median(v))); a.imshow(v-np.median(v),origin='lower',extent=(-h_,h_,-h_,h_),vmin=-3*s,vmax=12*s,cmap='gray_r'); a.plot(kx,ky,'r+',ms=7,alpha=.5); th=np.linspace(0,6.3,50); a.plot(4*np.cos(th),4*np.sin(th),'b',lw=.8); a.set_title(t); a.set_xlim(-h_,h_); a.set_ylim(-h_,h_)
plt.tight_layout(); plt.savefig('cfl.png',dpi=55)
