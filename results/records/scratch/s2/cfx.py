exec(open('cfs.py').read().split("pk=(np.nan")[0]); import lsq
from scipy.signal import fftconvolve as fc; from scipy.ndimage import binary_dilation
K=np.genfromtxt('ls_cf.csv',delimiter=',',skip_header=1,usecols=(0,1,2)); p0=np.c_[(K[:,0]-ra0)*c,K[:,1]-de0]*3600+[.07,.11]; ks,kx=p0@u,p0@v; b=8; 
def bn(a): h=a.shape[0]//b*b; w=a.shape[1]//b*b; return np.nanmean(np.nanmean(a[:h,:w].reshape(h//b,b,w//b,b),3),1)
R0=[]
for h,(dE,dN) in zip(hd,mv): im=grid(h,dE,dN); R0.append(im-np.nanmedian(im))
M=np.nanmedian(np.array(R0),0); cntm=np.isfinite(np.array(R0)).sum(0); g=gaussian_filter(np.nan_to_num(M),1.5); sd=1.48*np.nanmedian(abs(g)); m=(g>4*sd)|(cntm<2)
for q,x,r in zip(ks,kx,K[:,2]):
    if abs(q)<298 and abs(x)<60:
        i=int((q-S_[0])/st); j=int((x-X_[0])/st); m[max(j-5,0):j+6,max(i-5,0):i+6]=True
m=binary_dilation(m,iterations=8); A=bn(np.where(m,np.nan,M)); W_=np.isfinite(A).astype(float)*bn((~m).astype(float)); A=np.nan_to_num(A); px=st*b; print('bin arcsec',px,'share unmasked',W_.mean().round(2))
def clean_(A,W_):
    for _ in range(2): bg=gaussian_filter(A*W_,25/px)/np.maximum(gaussian_filter(W_,25/px),1e-3); B=A-bg; s=1.48*np.median(abs(B[W_>0])); W_=np.where(abs(B)>5*s,0,W_)
    return B*(W_>0),W_
B,W_=clean_(A,W_); pa_u=np.degrees(np.arctan2(u[0],u[1])); x0=np.load('j44_x.npy'); s1=sky(np.array([x0]),[(ep[0][0]-0,ep[0][1]),(ep[0][0]+1,ep[0][1])],4.)[:,:,0]; mo=np.array([(s1[1,0]-s1[0,0])*c,s1[1,1]-s1[0,1]]); mo/=np.hypot(*mo); a=mo@u,mo@v; print('angle of orbital motion to the line, deg %.1f'%np.degrees(np.arctan2(a[1],a[0])))
n=np.arange(-30,31)*px; xx,yy=np.meshgrid(n,n); al=xx*a[0]+yy*a[1]; ac=-xx*a[1]+yy*a[0]; k=np.exp(-.5*(al/15)**2-.5*(ac/2)**2); z=fc(B*W_,k,'same')/np.sqrt(np.maximum(fc(W_,k*k,'same'),1e-6)); cov=fc(W_,k*k,'same')/(k*k).sum(); z[cov<.3]=np.nan; z=(z-np.nanmedian(z))/(1.4826*np.nanmedian(abs(z-np.nanmedian(z))))
sb=S_[:B.shape[1]*b].reshape(-1,b).mean(1); xb=X_[:B.shape[0]*b].reshape(-1,b).mean(1)
sel=abs(sb)<210
for o in (0,18,30,42,-18,-30,-42):
    q=np.where((abs(xb-o)<3)[:,None]&sel[None],z,np.nan); i=np.unravel_index(np.nanargmax(q),q.shape); print('line',o,'max S/N %.2f at along %.0f across %.1f'%(q[i],sb[i[1]],xb[i[0]]),'min %.2f'%np.nanmin(q))
# expected: r 20.65 total streak, zero point PHOT_C
zp=26.09+2.5*np.log10(60.); f_=10**(-.4*(20.65-zp)); mod=k/k.sum()*f_*(px**2)/(px**2); # ADU per bin area total; per-pixel (0.185") mean value in a bin
val=k/(k.sum()*px**2)*f_*.185**2; s=1.48*np.median(abs(B[W_>0])); print('expected S/N for r 20.65 (white noise) %.1f, in the map units %.1f'%(np.sqrt((val**2).sum())/s,(val*k).sum()/np.sqrt((k*k).sum())/(1.4826*np.nanmedian(abs(fc(B*W_,k,'same')/np.sqrt(np.maximum(fc(W_,k*k,'same'),1e-6)))))))
np.savez('cfx.npz',z=z,B=B,W=W_,sb=sb,xb=xb)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,1,figsize=(26,11)); ax[0].imshow(gaussian_filter(B*W_,1.2),origin='lower',extent=(sb[0],sb[-1],xb[0],xb[-1]),vmin=-2,vmax=4,cmap='gray_r'); ax[1].imshow(z,origin='lower',extent=(sb[0],sb[-1],xb[0],xb[-1]),vmin=-4,vmax=7); plt.tight_layout(); plt.savefig('cfx.png',dpi=50)
