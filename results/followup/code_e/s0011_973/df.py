from pr5 import *; import det2; from scipy.ndimage import gaussian_filter,map_coordinates,median_filter; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=load('free_8'); t=[59274.32833,59275.28211]; P,_=where(f,t,[l.site]*2,1500); C=[('ls-dr10','decam-970176-S3'),('ls-dr10','decam-970419-N24')]; ST=.3
cd=np.cos(np.radians(31.056)); ra0=(P[0][0][0]+P[1][0][0])/2; de0=-31.056; hx,hy=190,75; E,N=np.meshgrid(np.arange(-hx,hx,ST),np.arange(-hy,hy,ST)); RA=ra0+E/3600/cd; DE=de0+N/3600; I=[]; Mk=[]
for v in C:
    A,w,_=pix.ccd(*v); A=np.array(A,float); bad=~np.isfinite(A)|(A<=0); sg=pix.seeing(A); X,Y=w.all_world2pix(RA,DE,0); s=2.05; A=gaussian_filter(np.where(bad,np.median(A),A),np.sqrt(max(.01,s*s-sg*sg))); g=map_coordinates(A,[Y,X],order=1,mode='constant',cval=np.nan); I.append(g-np.nanmedian(g)); print(v,'seeing sigma px',sg)
ok=np.isfinite(I[0])&np.isfinite(I[1]); n=[1.48*np.nanmedian(abs(i)) for i in I]; b=ok&(I[0]>30*n[0])&(I[0]<1500*n[0]); k=np.median(I[1][b]/I[0][b]); Df=I[0]*k-I[1]; star=(I[0]*k>12*n[1])|(I[1]>12*n[1]); star=gaussian_filter(star.astype(float),2)>.08; print('scale',k,'common area',ok.mean(),'masked',star[ok].mean())
from scipy.ndimage import generic_filter
def bgsub(D):
    B=230; g=np.array([[np.median(D[i:i+B,j:j+B][(ok&~star)[i:i+B,j:j+B]]) if (ok&~star)[i:i+B,j:j+B].sum()>3000 else np.nan for j in range(0,D.shape[1],B)] for i in range(0,D.shape[0],B)]); g=np.where(np.isfinite(g),g,np.nanmedian(g)); iy,ix=np.indices(D.shape); return D-map_coordinates(g,[(iy-B/2)/B,(ix-B/2)/B],order=1,mode='nearest')
D=bgsub(Df); W=(ok&~star).astype(float); fig,ax=plt.subplots(3,1,figsize=(16,20)); off=np.random.default_rng(4).uniform(-1,1,(300,2))*[130,45]
for a_,sgm in zip(ax,(1.2,2.5,4.)):
    p=sgm/ST; z=gaussian_filter(np.where(W>0,D,0),p)/np.sqrt(np.maximum(gaussian_filter(W,p/1.414),1e-3)); z[gaussian_filter(W,p)<.35]=np.nan; q=np.nanpercentile(z,[16,50,84]); z=(z-q[1])/((q[2]-q[0])/2); a_.imshow(z,vmin=-6,vmax=6,cmap='RdBu_r',origin='lower',extent=(-hx,hx,-hy,hy)); T=[]
    for (ra,de),sgn,cl in zip(P,(1,-1),('k','k')):
        e=(ra-ra0)*cd*3600; nn=(de-de0)*3600; a_.plot(e[1:200],nn[1:200],cl+',',ms=1); T.append((e,nn,sgn))
    def sc(o): 
        v=[sgn*z[np.clip(np.rint((nn+o[1]+hy)/ST).astype(int),0,z.shape[0]-1),np.clip(np.rint((e+o[0]+hx)/ST).astype(int),0,z.shape[1]-1)] for e,nn,sgn in T]; m=np.fmin(v[0],v[1]); m=np.where(np.isfinite(v[0])&np.isfinite(v[1]),m,-9); j=np.argmax(m); return m[j],v[0][j],v[1][j],j
    r=sc((0,0)); ct=np.array([sc(o)[0] for o in off if np.hypot(*o)>20]); j=r[3]; print('filter sigma %.1f arcsec: best orbit, lower of the two S/N %.1f (1 March %.1f, 2 March %.1f); controls median %.1f, 99%% %.1f, max %.1f, p %.3f'%(sgm,*r[:3],np.median(ct),np.percentile(ct,99),ct.max(),(1+(ct>=r[0]).sum())/(1+len(ct))),[(round(float(p_[0][j]),5),round(float(p_[1][j]),5)) for p_ in P]); a_.set_title(f'1 March minus 2 March 2021, S/N map, filter sigma {sgm} arcsec; x east (arcsec), dots: predicted places',fontsize=11)
fig.tight_layout(); fig.savefig(D11+'df.png',dpi=55)
