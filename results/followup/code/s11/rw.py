import ap; ap.MK=(1.,1.25)
from mf import *
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter,median_filter
SC_=SC/'raw'; obj=['08:53:22.629','08:54:56.729']; sky=['08:47:05.458','08:48:39.738','08:50:14.019','08:51:48.289']
h,S=pickle.load(open(SC/'orbit_g3.pkl','rb')); C=f.Cloud(S,1200,-100,20,h=4.); mid=[58559.37069,58559.37178]; ra0,de0,_,_=C.middle(mid[0],'decam'); H=fits.open(SC_/f'{obj[0]}.fz'); ext=None
for k in range(1,len(H)):
    w=WCS(H[k].header); x,y=w.all_world2pix(ra0,de0,0); ny,nx=H[k].shape
    if -50<x<nx+50 and -50<y<ny+50: ext=k; print('extension',k,H[k].name,'raw WCS pixel',round(float(x)),round(float(y)),'shape',(ny,nx))
def red(n):
    a=fits.open(SC_/f'{n}.fz')[ext].data.astype(float); ov=np.median(a[:,:40],1) if True else 0; return a-median_filter(ov,51)[:,None]
sk=[red(n) for n in sky]; flat=np.median([s/np.median(s[300:-300,100:-100]) for s in sk],0); flat=np.clip(median_filter(flat[::4,::4],25),.3,3).repeat(4,0).repeat(4,1)[:flat.shape[0],:flat.shape[1]]; print('flat range',np.percentile(flat[300:-300,100:-100],[1,50,99]).round(3),'sky counts',[round(np.median(s)) for s in sk],flush=True)
fr=[]
for n,m in zip(obj,mid):
    a=red(n)/np.where(flat>.3,flat,np.nan); a=np.where(np.isfinite(a),a,0); w=WCS(H[ext].header if n==obj[0] else fits.open(SC_/f'{n}.fz')[ext].header); ra,de,_,_=C.middle(m,'decam'); T=cat(ra,de); b=T[(T[:,2]>3)&(T[:,2]<400)]; g=gaussian_filter(a-np.median(a),2.); sd=1.48*np.median(np.abs(g)); yy,xx=np.where((g==maximum_filter(g,11))&(g>15*sd)); bx,by=w.all_world2pix(b[:,0],b[:,1],0)
    # shift between raw WCS and DR10 by voting
    dx=(xx[:,None]-bx[None]).ravel(); dy=(yy[:,None]-by[None]).ravel(); print('   detections',len(xx),'DR10 stars',len(b),'x',xx.min(),xx.max(),'y',yy.min(),yy.max(),'DR10 px',bx.min().round(),bx.max().round(),by.min().round(),by.max().round()); k=(np.abs(dx)<400)&(np.abs(dy)<400); hh,ex,ey=np.histogram2d(dx[k],dy[k],bins=267,range=((-400,400),)*2); i,j=np.unravel_index(hh.argmax(),hh.shape); X0,Y0=ex[i]+1.5,ey[j]+1.5; P=np.c_[bx+X0,by+Y0]; tr=cKDTree(np.c_[xx,yy]); 
    for it in range(4):
        d,q=tr.query(P); m_=d<(6 if it==0 else 3); src=np.c_[np.ones(m_.sum()),bx[m_],by[m_]]
        # centroid refine
        cxy=[]
        for u,v in np.c_[xx,yy][q[m_]]: s=g[max(0,v-4):v+5,max(0,u-4):u+5]; Y_,X_=np.indices(s.shape); s=np.clip(s,0,None); cxy.append((u-4+(s*X_).sum()/s.sum(),v-4+(s*Y_).sum()/s.sum()) if s.shape==(9,9) else (u,v))
        cxy=np.array(cxy); co=np.linalg.lstsq(src,cxy,rcond=None)[0]; P=np.c_[np.ones(len(bx)),bx,by]@co
    rs=cxy-src@co; print(n,'votes',int(hh.max()),'shift',round(X0),round(Y0),'matched',m_.sum(),'of',len(b),'rms arcsec',np.round(1.48*np.median(np.abs(rs),0)*.214,2),flush=True)
    class W2:                                                       # raw WCS plus the fitted linear correction
        pixel_scale_matrix=w.pixel_scale_matrix
        def all_world2pix(s,r,d_,o): x,y=w.all_world2pix(r,d_,o); r_=np.stack([np.ones_like(x),x,y],-1)@co; return r_[...,0],r_[...,1]
    F=Frame([(a,W2())],ra,de,'g'); E,N=f.offsets(C.at(m,'decam'),ra,de); A=amp(F,3.,10**(-.4*(EXP['g']-22.5))); q=(np.abs(F.X)<110)&(np.abs(F.Y)<110)&np.isfinite(A); md=np.median(A[q]); fr.append((A-md,1.48*np.median(np.abs(A[q]-md)),E,N,F)); print('   zp stars',F.nz,'sky',round(F.sb,2),'A sigma',round(fr[-1][1],3),flush=True)
pickle.dump(fr,open(SC/'rw.pkl','wb'))
