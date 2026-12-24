from pr3 import *; import pix,det2; from scipy.ndimage import gaussian_filter; pix.D=D11+'img/'
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f=load(sys.argv[1] if len(sys.argv)>1 else 'free_8'); P,_=where(f,[e[1] for e in EXP[:4]],[l.site]*4); fig,ax=plt.subplots(2,4,figsize=(16,8)); H=200
for q,(e,(ra,de)) in enumerate(zip(EXP[:4],P)):
    V,w=ell(ra,de,.3); L=pix.lst(ra[0],de[0]); v=L.get(e[0]); print(e[0],e[2],v)
    if not v: continue
    A,wc,hd=pix.ccd(v[0],v[1]); a,bad=det2.prep(A); x,y=map(float,wc.all_world2pix(ra[0],de[0],0)); xi,yi=int(x),int(y); y0,x0=max(0,yi-900),max(0,xi-900); s=a[y0:yi+900,x0:xi+900]; b=bad[y0:yi+900,x0:xi+900]; cd=np.cos(np.radians(de[0])); iy,ix=np.indices(s.shape); no=1.48*np.median(abs(s-np.median(s)))
    # mask sources: anything above 4 sigma in a star filter that is in the NSC catalogue is found through other nights; here mask bright pixels of catalogued stars
    F=np.load(D11+'fix_%s.npy'%v[1]); fx,fy=wc.all_world2pix(F[:,0],F[:,1],0); mg=np.min(F[:,2:],1); M=b.copy()
    for u,z,g_ in zip(fx-x0,fy-y0,mg):
        r=4+max(0,(22-g_))*2.2+(2. if e[2]=='g' else 0); ui,zi=int(u),int(z); k=int(r)+2; sl=np.s_[max(0,zi-k):max(0,zi+k+1),max(0,ui-k):max(0,ui+k+1)]; M[sl]|=(ix[sl]-u)**2+(iy[sl]-z)**2<r*r
    d=det2.detect(v[0],v[1],F=F); cr=(d['sharp']>1.22)&(d['sn']>6)&(d['near']>.7)
    for u,z in zip(d['x'][cr]-x0,d['y'][cr]-y0):
        if -5<u<s.shape[1]+5 and -5<z<s.shape[0]+5: M|=(ix-u)**2+(iy-z)**2<(7 if e[2]=='g' else 5)**2
    C=wc.pixel_scale_matrix*3600; ex=C[0,0]*(ix+x0-x)+C[0,1]*(iy+y0-y); ny=C[1,0]*(ix+x0-x)+C[1,1]*(iy+y0-y); iv=np.linalg.inv(V); 
    sg=pix.seeing(A); W=(~M).astype(float); res=[]
    for t in (sg,1.2/.262,2./.262):
        num=gaussian_filter(np.where(M,0,s),t); den=gaussian_filter(W,t); G=np.where(den>.5,num/np.sqrt(np.maximum(gaussian_filter(W,t/1.414),1e-3)),np.nan); G/=1.48*np.nanmedian(abs(G-np.nanmedian(G))); res.append(G)
    G=np.nanmax(res,0); inside=np.einsum('...i,ij,...j->...',np.stack([ex,ny],-1),iv,np.stack([ex,ny],-1))<5.99
    def best(o):
        z=np.stack([ex-o[0],ny-o[1]],-1); near=(abs(ex-o[0])<3*w[1])&(abs(ny-o[1])<3*w[1]); k=near&(np.einsum('...i,ij,...j->...',z,iv,z)<5.99)&np.isfinite(G); 
        if k.sum()<20: return np.nan,None
        j=np.where(k,G,-9).argmax(); return G.ravel()[j],j
    b0,j=best((0,0)); rng=np.random.default_rng(1); ct=[]; lim=(min(200,900*.262-3*w[1]))
    while len(ct)<200:
        o=rng.uniform(-lim,lim,2)
        if o@iv@o<30: continue
        z=best(o)[0]; ct.append(z if np.isfinite(z) else -9)
    jy,jx=np.unravel_index(j,G.shape); R,D_=wc.all_pix2world(jx+x0,jy+y0,0); print('   place RA %.5f Dec %.5f axes %.1f x %.1f; masked share in ellipse %.2f; best S/N %.1f (star, 1.2, 2.0 arcsec filters: %s) at RA %.5f Dec %.5f, E %.1f N %.1f chi2 %.1f; controls median %.1f, 98%% %.1f, max %.1f, p %.3f'%(ra[0],de[0],w[1],w[0],M[inside].mean(),b0,[round(float(r[jy,jx]),1) for r in res],R,D_,ex[jy,jx],ny[jy,jx],np.array([ex[jy,jx],ny[jy,jx]])@iv@np.array([ex[jy,jx],ny[jy,jx]]),np.median(ct),np.percentile(ct,98),max(ct),(1+np.sum(np.array(ct)>=b0))/201),flush=True)
    for r,im in ((0,gaussian_filter(s,1)),(1,gaussian_filter(s,3.5))):
        n_=1.48*np.median(abs(im-np.median(im))); ax[r,q].imshow(im,vmin=-2*n_,vmax=6*n_,cmap='gray',origin='lower'); ax[r,q].contour(inside,[.5],colors='c',linewidths=.6); ax[r,q].plot(jx,jy,'ro',mfc='none',ms=18); ax[r,q].set_xlim(x-x0-H,x-x0+H); ax[r,q].set_ylim(y-y0-H,y-y0+H); ax[r,q].set_title(e[0][4:]+' '+e[2],fontsize=9)
fig.tight_layout(); fig.savefig(D11+'look3.png',dpi=60)
