"""TEST G2, step 1: seeing-width S/N on a 0.5 arcsec grid round the TEST F place, one image; fixed sources of the coadd left out."""
import json,sys; from orb import *; import dec,det,dlook; from scipy.ndimage import map_coordinates,binary_dilation,gaussian_filter
im,c,ra0,de0=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); k=dlook.cat(c); E,N=np.meshgrid(np.arange(370,-370.1,-.5),np.arange(-85,85.1,.5)); ra=ra0+E/3600/np.cos(np.radians(de0)); de=de0+N/3600
x,y=k['w'].all_world2pix(ra,de,0); x=np.asarray(x); y=np.asarray(y); m=map_coordinates(k['sn'].astype('f4'),[y,x],order=1,cval=np.nan); bad=binary_dilation(k['bad'],iterations=5); b=map_coordinates(bad.astype('f4'),[y,x],order=0,cval=1); m[b>.5]=np.nan
co,cw,bd=det.coadd(ra0,de0,1500,.524); x,y=cw.all_world2pix(ra,de,0); fx=np.zeros(m.shape,bool); hole=np.ones(m.shape,bool)
for a in co:
    s=gaussian_filter(a.astype(float),1.2); v=s[a!=0]; 
    if v.size<1000: continue
    n=1.48*np.median(abs(v-np.median(v))); fx|=map_coordinates(((s-np.median(v))/n>5).astype('f4'),[y,x],order=0,cval=0)>.5; hole&=map_coordinates((a==0).astype('f4'),[y,x],order=0,cval=1)>.5
fx=binary_dilation(fx,iterations=3); print(im,'on good pixels %.2f'%np.isfinite(m).mean(),'left out as fixed %.2f'%fx.mean(),'coadd hole %.2f'%hole.mean(),flush=True); j,i=np.unravel_index(np.argmin(np.hypot(E-1.7,N+4.4)),E.shape); print('   at the found offset: S/N %.1f'%m[j,i],'left out' if fx[j-2:j+3,i-2:i+3].any() else 'kept'); np.savez(D+f'out/g2_{im}.npz',m=np.where(fx,np.nan,m).astype('f4'),raw=m.astype('f4'))
