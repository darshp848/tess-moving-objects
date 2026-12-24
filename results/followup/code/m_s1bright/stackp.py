import json,glob; from orb import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
u=np.arange(-20,20.01,.25); X,Y=np.meshgrid(u,u); rr=np.hypot(X,Y); T=[];S=[];names=[]
for f in sorted(glob.glob(D+'out/prof_*.npz')):
    if '170924' in f: continue
    z=np.load(f); t=z['t']; pk=np.nansum(np.where(rr<1.5,t,0)); T.append(t/pk); S.append(z['star']); names.append(f[-21:-4])
m=np.nanmedian(T,0); s=np.nanmedian(S,0); b=lambda q:q-np.nanmedian(q[(rr>13)&(rr<19)]); m=b(m); s=b(s); m/=np.nansum(m[rr<1.5]); s/=np.nansum(s[rr<1.5]); rows=[]
rng=np.random.default_rng(1); B=[]
for _ in range(200): q=b(np.nanmedian([T[i] for i in rng.integers(0,len(T),len(T))],0)); q/=np.nansum(q[rr<1.5]); B.append([np.nansum(q[rr<R]) for R in (3,5,8)])
B=np.std(B,0); print(len(T),'images, median stack; light inside radius R over light inside 1.5 arcsec')
for R,e in zip((3,5,8),B): print('  R %d arcsec: source %.2f +- %.2f, stars %.2f'%(R,np.nansum(m[rr<R]),e,np.nansum(s[rr<R])))
fig,ax=plt.subplots(1,3,figsize=(13,4.2)); 
for a,q,t in zip(ax,(m,s),('source, median of 9 images on the moving place','stars, same images')): q=gaussian_filter(np.nan_to_num(q),2); a.imshow(q[:,::1],origin='lower',extent=[-20,20,-20,20],vmin=-.1*np.nanmax(q),vmax=.6*np.nanmax(q),cmap='gray'); a.set_title(t,fontsize=9); a.set_xlabel('arcsec along chip x'); a.set_ylabel('arcsec along chip y')
R=np.arange(.25,13,.75); pr=lambda q:[np.nanmean(q[(rr>=x-.375)&(rr<x+.375)]) for x in R]; pm,ps=np.array(pr(m)),np.array(pr(s)); ax[2].semilogy(R,np.clip(pm/pm[0],1e-3,None),'o-',color='#b2182b',label='source'); ax[2].semilogy(R,np.clip(ps/ps[0],1e-3,None),'s-',color='#2166ac',label='stars'); ax[2].set_xlabel('radius, arcsec'); ax[2].set_ylabel('brightness, centre = 1'); ax[2].legend(); plt.tight_layout(); plt.savefig(D+'out/s1bright_stack.png',dpi=70)
