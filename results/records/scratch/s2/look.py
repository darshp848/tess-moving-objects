from zstack import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import maximum_filter
x=np.load('x0.npy'); R,ep,S0,A,B=loadall(-16.5,16.5,x); day=np.array([r['day'] for r in R]); Z=A/np.sqrt(np.maximum(B,1e-9))
# nightly combos in reference frame
nt=np.round(day).astype(int); fig,ax=plt.subplots(4,6,figsize=(18,12)); ax=ax.ravel(); w=30; j=0
for d in np.unique(nt):
    k=np.where(nt==d)[0]; P=A[k].sum(0);Q=B[k].sum(0); z=(P/np.sqrt(np.maximum(Q,1e-9)))[HALF-w:HALF+w+1,HALF-w:HALF+w+1]; pk=(z==maximum_filter(z,5))&(z>3.8); yy,xx=np.where(pk); m5=25-2.5*np.log10(5/np.sqrt(np.median(Q)))
    print(d,len(k),'m5 %.2f'%m5,[(int(a-w),int(b-w),round(float(z[b,a]),1),round(25-2.5*np.log10(z[b,a]/np.sqrt(np.median(Q))),1)) for a,b in zip(xx,yy)])
    ax[j].imshow(z,origin='lower',vmin=-3,vmax=7,extent=(-w-.5,w+.5,-w-.5,w+.5)); ax[j].set_title(f'{d} n{len(k)} m5 {m5:.1f}'); ax[j].plot(0,0,'r+'); j+=1
plt.tight_layout(); plt.savefig('nights.png',dpi=55)
