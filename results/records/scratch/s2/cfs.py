import sys; sys.argv=['x','j44.npy']
from pred import *; import requests,warnings; warnings.filterwarnings('ignore')
from astropy.io import fits; from astropy.wcs import WCS; from scipy.ndimage import map_coordinates,gaussian_filter,maximum_filter; from scipy.spatial import cKDTree
f=np.load('j44.npy')[:600]; NN=(2429596,2429597,2429598,2429599); hd=[fits.open(f'cf/{n}p.fits') for n in NN]; T_=[h[-1].header['MJD-OBS']+30/86400 for h in hd]; ep=[obs(m,'cfht') for m in T_]; q=sky(f,ep,4.); ra0,de0=np.median(q[0],1); c=np.cos(np.radians(de0)); mv=[((np.median(a[0])-ra0)*c*3600,(np.median(a[1])-de0)*3600) for a in q]; print('predicted motion arcsec E,N',np.round(mv,2).tolist())
e=np.c_[(q[0,0]-ra0)*c,q[0,1]-de0]*3600; cv=np.cov(e.T); iv=np.linalg.inv(cv+np.eye(2)); ev,U_=np.linalg.eigh(cv); u=U_[:,1]*np.sign(U_[0,1]); v=np.array([-u[1],u[0]]); st=.185; S_=np.arange(-300,300,st); X_=np.arange(-62,62,st); SS,XX=np.meshgrid(S_,X_)
def grid(h,dE,dN):
    E=SS*u[0]+XX*v[0]+dE; N=SS*u[1]+XX*v[1]+dN; r=ra0+E/3600/c; d_=de0+N/3600; im=np.full(SS.shape,np.nan)
    for x in h[1:]:
        w=WCS(x.header); a=x.data.astype(float); a[a<=0]=np.nan; med=np.nanmedian(a); 
        px,py=w.all_world2pix(r,d_,0); ok=(px>2)&(px<a.shape[1]-3)&(py>2)&(py<a.shape[0]-3); g=map_coordinates(np.nan_to_num(a-med),[py[ok],px[ok]],order=1); b=map_coordinates(np.isnan(a).astype(float),[py[ok],px[ok]],order=1)>0; g[b]=np.nan; im[ok]=g
    return im
def filt(im,sg=1.7):
    k=np.isfinite(im); a=np.where(k,im,0); bg=gaussian_filter(np.where(k,np.clip(a,-60,60),0),25)/np.maximum(gaussian_filter(k.astype(float),25),1e-3); a=np.where(k,a-bg,0); G=gaussian_filter(a,sg); G[gaussian_filter(k.astype(float),sg)<.8]=np.nan; return G/(1.4826*np.nanmedian(abs(G))),a,k
F=[]; raw=[]
for h,(dE,dN) in zip(hd,mv): im=grid(h,dE,dN); z,a,k=filt(im); F.append(z); raw.append(np.where(k,a,np.nan)); print('coverage of the strip',k.mean().round(2),'noise',np.nanstd(np.clip(a,-60,60)).round(1))
raw=np.array(raw); F=np.array(F); med=np.nanmean(raw,0); Z,_,_=filt(np.where(np.isfinite(raw).sum(0)>=2,med,np.nan)); np.savez('cfs.npz',Z=Z,F=F,raw=raw)
pk=(np.nan_to_num(Z,nan=-9)==maximum_filter(np.nan_to_num(Z,nan=-9),5))&(np.nan_to_num(Z,nan=-9)>5); y,x=np.where(pk); E=S_[x]*u[0]+X_[y]*v[0]; N=S_[x]*u[1]+X_[y]*v[1]
import lsq; R=lsq.q('ls_cf.csv',f"SELECT ra,dec,mag_r,type FROM ls_dr10.tractor WHERE ra BETWEEN {ra0-.12} AND {ra0+.12} AND dec BETWEEN {de0-.1} AND {de0+.1}"); C_=[l.split(',') for l in R.split('\n')[1:] if ',' in l]; K=np.array([[float(l[0]),float(l[1])] for l in C_]); print('Legacy sources',len(K),R[:60].replace('\n',' '))
kt=cKDTree(np.c_[(K[:,0]-ra0)*c,K[:,1]-de0]*3600); dd,ii=kt.query(np.c_[E,N]); print('matched offsets median',np.median(dd[dd<1]).round(2),'shift',np.round([np.median(E[dd<1]-kt.data[ii[dd<1],0]),np.median(N[dd<1]-kt.data[ii[dd<1],1])],2)); sh=np.array([np.median(E[dd<1]-kt.data[ii[dd<1],0]),np.median(N[dd<1]-kt.data[ii[dd<1],1])])
E-=sh[0];N-=sh[1]; dd,ii=kt.query(np.c_[E,N]); tr=dd>1.5; chi=np.array([np.array([a,b])@iv@np.array([a,b]) for a,b in zip(E,N)]); per=np.array([[F[i][b,a] for i in range(4)] for a,b in zip(x,y)]); good=(np.nan_to_num(per)>=2).sum(1)>=3; print('peaks>5',len(x),'not in catalogue',tr.sum(),'and in 3 images',(tr&good).sum())
for i in np.where(tr&good)[0]: print('  along %.1f across %.1f  S/N %.1f chi2 %.1f per image %s RA %.5f Dec %.5f nearest cat %.1f'%(S_[x[i]],X_[y[i]],Z[y[i],x[i]],chi[i],per[i].round(1),ra0+E[i]/3600/c,de0+N[i]/3600,dd[i]))
cnt=[]; rng=np.random.default_rng(0)
for _ in range(50):
    a=rng.uniform(8,55)*rng.choice([-1,1]); o=a*v; p=np.array([np.array([g-o[0],h-o[1]])@iv@np.array([g-o[0],h-o[1]]) for g,h in zip(E,N)]); cnt.append((tr&good&(p<5.99)).sum())
print('inside region:',(tr&good&(chi<5.99)).sum(),' 50 beside: total',sum(cnt),'places with any',sum(q>0 for q in cnt))
n=np.isfinite(raw).sum(0); l=abs(X_)<3; w1=np.exp(-.5*(S_/103)**2); cvg=(n[l]>=2).mean(0); print('share of the probability covered by 2+ images %.2f'%((cvg*w1).sum()/w1.sum()),'gaps',[ (round(float(a),0)) for a in S_[np.where(np.diff((cvg>.5).astype(int))!=0)[0]]])
cs=np.c_[kt.data+sh]; cs_s=cs@u; cs_x=cs@v
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(6,1,figsize=(26,20)); im=gaussian_filter(np.nan_to_num(np.nanmean(raw,0)),2.5); sd=1.48*np.median(abs(im))
for j,a in enumerate(ax):
    lo=-240+j*80; a.imshow(im/sd,origin='lower',extent=(S_[0],S_[-1],X_[0],X_[-1]),vmin=-2,vmax=8,cmap='gray_r'); a.set_xlim(lo,lo+80); a.set_ylim(-11,11); g=(abs(cs_x)<12); a.plot(cs_s[g],cs_x[g],'r+',ms=9)
plt.tight_layout(); plt.savefig('cfs.png',dpi=50)
