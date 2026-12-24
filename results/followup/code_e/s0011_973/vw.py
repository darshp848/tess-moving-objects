from pr5 import *; from scipy.ndimage import gaussian_filter; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=load('free_8'); t=[59274.32833,59275.28211]; P,_=where(f,t,[l.site]*2); C=[('ls-dr10','decam-970176-S3'),('ls-dr10','decam-970419-N24')]; fig,ax=plt.subplots(2,4,figsize=(18,9)); half=60
for r in range(2):
    ra,de=P[r]; V,w_=ell(ra,de,.2)
    for q,(nm,v,sm) in enumerate((('night',C[r],1.2),('night, smooth 1.3"',C[r],5),('same sky, other night',C[1-r],1.2),('same sky, other night smooth',C[1-r],5))):
        A,w,_=pix.ccd(*v); x,y=map(float,w.all_world2pix(ra[0],de[0],0)); h=int(half/.262); y0,x0=max(0,int(y)-h),max(0,int(x)-h); s=np.array(A[y0:int(y)+h,x0:int(x)+h],float); s-=np.median(s); s=gaussian_filter(s,sm); n=1.48*np.median(abs(s-np.median(s))); a_=ax[r,q]; a_.imshow(s,vmin=-2*n,vmax=6*n,cmap='gray',origin='lower'); X,Y=w.all_world2pix(ra[1:250],de[1:250],0); a_.plot(X-x0,Y-y0,'c.',ms=1.5); a_.set_title(f'{nm} {r} E {w.pixel_scale_matrix.round(6).tolist()[0]}',fontsize=8)
fig.tight_layout(); fig.savefig(D11+'vw.png',dpi=55)
