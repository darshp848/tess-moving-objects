"""spot.py CHIP RA DEC : 2 arcmin cutout smoothed to 2 arcsec, coadd r next to it, and the other night given."""
import sys; from orb import *; import dec,det; from scipy.ndimage import gaussian_filter,map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ra0,de0=float(sys.argv[1]),float(sys.argv[2]); E,N=np.meshgrid(np.arange(75,-75,-.5),np.arange(-75,75,.5)); ra=ra0+E/3600/np.cos(np.radians(de0)); de=de0+N/3600; P=[]
for c in sys.argv[4:]: a,w,h=dec.load(c); s=gaussian_filter(det.flat(np.where(a==0,np.nan,a)),4.); x,y=w.all_world2pix(ra,de,0); m=map_coordinates(s,[y,x],order=1,cval=np.nan); n=1.48*np.nanmedian(abs(m-np.nanmedian(m))); P.append((c,(m-np.nanmedian(m))/n))
co,cw,b=det.coadd(ra0,de0,400,.5); x,y=cw.all_world2pix(ra,de,0)
for bb in 'gz': m=map_coordinates(gaussian_filter(co[(b or 'griz').index(bb)].astype(float),2),[y,x],order=1,cval=np.nan); n=1.48*np.nanmedian(abs(m-np.nanmedian(m))); P.append(('coadd '+bb,(m-np.nanmedian(m))/n))
fig,ax=plt.subplots(1,len(P),figsize=(5*len(P),5)); [ (k.imshow(m,origin='lower',extent=[75,-75,-75,75],vmin=-3,vmax=10,cmap='gray'),k.set_title(t,fontsize=8)) for k,(t,m) in zip(ax,P)]; plt.tight_layout(); plt.savefig(D+'out/'+sys.argv[3],dpi=60)
