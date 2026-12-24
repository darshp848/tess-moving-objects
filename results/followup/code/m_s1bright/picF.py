"""Pixels at the predicted places (cloudF): 40 arcsec boxes, N up, E left, own night and the same sky place on another night. Forced aperture-free matched S/N at seeing width."""
import json,sys; from orb import *; import dec,det; from dlook import cat; from scipy.ndimage import map_coordinates,gaussian_filter
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, gc
J=json.load(open(D+'out/predF.json')); q0={x['image']:x for x in json.load(open(D+'out/pred_cloud2.json'))}; P=[(q['image'],q['band'],q['chips'][0],q['ra'],q['dec']) for q in J if q['chips']]
P+=[('c4d_170912_015544','r','decam-676755-N9',312.29473,-41.84347),('c4d_170923_005413','r','decam-680433-S18',311.89885,-41.74331)]; P.sort()
fig,ax=plt.subplots(3,4,figsize=(16,12.4)); ax=ax.ravel(); E,N=np.meshgrid(np.arange(20,-20,-.2),np.arange(-20,20,.2))
import os,glob
k=0
for im,b,c,ra0,de0 in P:
    try: a,w,h=dec.load(c)
    except Exception as e: print(im,c,'not loaded',type(e).__name__); continue
    fw=min(max(float(h.get('FWHM',4.5)),3.),9.); x0,y0=[int(round(float(v))) for v in w.all_world2pix(ra0,de0,0)]; R=400; x1,y1=max(0,x0-R),max(0,y0-R); s=a[y1:y0+R,x1:x0+R].astype('f4'); bad=~np.isfinite(s)|(s==0); t=np.where(bad,np.nan,s); t=t-np.nanmedian(t); t[bad]=0; sm=gaussian_filter(t,fw/2.355); n=1.48*np.median(abs(sm-np.median(sm))); sm=(sm-np.median(sm))/n
    x,y=w.all_world2pix(ra0+E/3600/np.cos(np.radians(de0)),de0+N/3600,0); m=map_coordinates(sm,[y-y1,x-x1],order=1,cval=np.nan); r=np.hypot(E,N)<5; j=np.nanargmax(np.where(r,m,np.nan)); print(im,b,c,'fwhm %.2f'%(fw*.262),'highest seeing-width S/N within 5 arcsec %.1f at E %.1f N %.1f'%(m.ravel()[j],E.ravel()[j],N.ravel()[j]))
    ax[k].imshow(m,origin='lower',extent=[20,-20,-20,20],vmin=-2,vmax=10,cmap='gray'); ax[k].add_patch(plt.Circle((0,0),5,fill=False,color='r',lw=.8)); ax[k].set_title(f'{im} {b}',fontsize=9); k+=1; del a,s,t,sm; gc.collect()
plt.tight_layout(); plt.savefig(D+'out/picF.png',dpi=50)
