"""pic.py IMAGE CHIP OTHERCHIP : region in the image (0.5 arcsec px, smoothed 1.5 arcsec), the DR10 coadd and another night, north up, east left."""
import sys,json; from orb import *; import dec,det; from scipy.ndimage import gaussian_filter,map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Ellipse
im,chip=sys.argv[1:3]; oth=sys.argv[3:]; q=[x for x in json.load(open(D+'out/pred_cloud2.json')) if x['image']==im][0]; r0,d0=q['ra'],q['dec']; cv=np.array(q['cov']); w_,v=np.linalg.eigh(cv); L=2.4477*np.sqrt(w_); hx=min(max(L[1]*abs(v[0,1])+30,60),280); hy=max(L[1]*abs(v[1,1])+40,60)
E,N=np.meshgrid(np.arange(hx,-hx,-.5),np.arange(-hy,hy,.5)); ra=r0+E/3600/np.cos(np.radians(d0)); de=d0+N/3600; P=[]
for c in [chip]+oth:
    a,w,h=dec.load(c); s=gaussian_filter(det.flat(np.where(a==0,np.nan,a)),2.); x,y=w.all_world2pix(ra,de,0); m=map_coordinates(s,[y,x],order=1,cval=np.nan); n=1.48*np.nanmedian(abs(m-np.nanmedian(m))); P.append((c,(m-np.nanmedian(m))/n))
co,cw,b=det.coadd(r0,d0,1100,.524); x,y=cw.all_world2pix(ra,de,0); m=map_coordinates(co[(b or 'griz').index('r')].astype(float),[y,x],order=1,cval=np.nan); n=1.48*np.nanmedian(abs(m-np.nanmedian(m))); P.append(('coadd r',(m-np.nanmedian(m))/n))
fig,ax=plt.subplots(len(P),1,figsize=(min(14,hx/12),len(P)*min(14,hx/12)*hy/hx+.5)); 
for k,(t,m) in zip(ax,P): k.imshow(m,origin='lower',extent=[hx,-hx,-hy,hy],vmin=-3,vmax=10,cmap='gray'); k.add_patch(Ellipse((0,0),2*L[1],2*L[0],angle=np.degrees(np.arctan2(v[1,1],v[0,1])),fill=False,color='r',lw=.7)); k.set_title(t,fontsize=8)
plt.tight_layout(); plt.savefig(D+f'out/pic_{im}.png',dpi=75); print([p[1].shape for p in P])
